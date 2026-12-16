# Page: Overview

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

# Page: Standard Library (Legacy)

# Standard Library (Legacy)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legacy/docs/mint.json](legacy/docs/mint.json)
- [legacy/package.json](legacy/package.json)
- [legacy/packages/gravatar/package.json](legacy/packages/gravatar/package.json)
- [legacy/packages/stdlib/package.json](legacy/packages/stdlib/package.json)
- [legacy/packages/stdlib/src/index.ts](legacy/packages/stdlib/src/index.ts)
- [legacy/pnpm-lock.yaml](legacy/pnpm-lock.yaml)
- [legacy/pnpm-workspace.yaml](legacy/pnpm-workspace.yaml)
- [legacy/readme.md](legacy/readme.md)
- [legacy/tsup.config.ts](legacy/tsup.config.ts)

</details>



The Agentic Standard Library is the original system for providing AI tools and functions that work seamlessly with any LLM and TypeScript AI SDK. This legacy system forms the foundation of the Agentic ecosystem and continues to be maintained alongside the newer platform system.

The standard library provides a **dual-use approach** where the same tools can be used both as regular TypeScript functions and as LLM-compatible tools for AI function calling.

For detailed information about the underlying systems, see [AIFunction System](#2.1) and [Message System](#2.2).

## Architecture Overview

The Standard Library consists of several key components that work together to provide AI tools:

**Standard Library Architecture**
```mermaid
graph TB
    subgraph "Standard Library Package"
        STDLIB["@agentic/stdlib<br/>Main Package"]
    end
    
    subgraph "Core System"
        CORE["@agentic/core<br/>Core Abstractions"]
        MSG["Message System<br/>Msg Interface"]
        AF["AIFunction System<br/>Function Definitions"]
    end
    
    subgraph "Tool Packages"
        WEATHER["@agentic/weather<br/>Weather API"]
        CALC["@agentic/calculator<br/>Math Operations"]
        SEARCH["@agentic/serper<br/>Google Search"]
        WEB["@agentic/firecrawl<br/>Web Scraping"]
        DATA["@agentic/github<br/>GitHub API"]
        MORE["50+ More Tools"]
    end
    
    subgraph "SDK Adapters"
        AISDK["@agentic/ai-sdk<br/>Vercel AI SDK"]
        LANGCHAIN["@agentic/langchain<br/>LangChain"]
        LLAMAINDEX["@agentic/llamaindex<br/>LlamaIndex"]
        OPENAI["@agentic/openai<br/>OpenAI SDK"]
        GENKIT["@agentic/genkit<br/>Firebase Genkit"]
        MCP["@agentic/mcp<br/>Model Context Protocol"]
    end
    
    STDLIB --> CORE
    CORE --> AF
    CORE --> MSG
    
    STDLIB --> WEATHER
    STDLIB --> CALC
    STDLIB --> SEARCH
    STDLIB --> WEB
    STDLIB --> DATA
    STDLIB --> MORE
    
    WEATHER --> CORE
    CALC --> CORE
    SEARCH --> CORE
    WEB --> CORE
    DATA --> CORE
    MORE --> CORE
    
    AISDK --> CORE
    LANGCHAIN --> CORE
    LLAMAINDEX --> CORE
    OPENAI --> CORE
    GENKIT --> CORE
    MCP --> CORE
```

Sources: [legacy/packages/stdlib/package.json:32-80](), [legacy/packages/stdlib/src/index.ts:1-46](), [legacy/readme.md:41-83]()

## Dual-Use Capability

The standard library's key innovation is its dual-use design, allowing tools to function in two distinct contexts:

**Usage Pattern Comparison**
| Usage Type | Code Pattern | Use Case |
|------------|--------------|----------|
| **Direct TypeScript** | `const result = await weather.getCurrentWeather({ q: 'SF' })` | Regular application logic |
| **LLM Tool Calling** | `tools: createAISDKTools(weather)` | AI agent function calling |

```typescript
// Direct TypeScript usage
import { WeatherClient } from '@agentic/stdlib'

const weather = new WeatherClient()
const result = await weather.getCurrentWeather({
  q: 'San Francisco'
})

// LLM-based usage with Vercel AI SDK
import { createAISDKTools } from '@agentic/ai-sdk'
import { generateText } from 'ai'
import { openai } from '@ai-sdk/openai'

const result = await generateText({
  model: openai('gpt-4o-mini'),
  tools: createAISDKTools(weather),
  toolChoice: 'required',
  prompt: 'What is the weather in San Francisco?'
})
```

Sources: [legacy/readme.md:47-81]()

## Tool Organization

The standard library organizes tools into logical categories based on their functionality:

**Tool Categories**
```mermaid
graph TB
    subgraph "Search & Discovery"
        SEARCH_TOOLS["Web Search<br/>@agentic/serper<br/>@agentic/tavily<br/>@agentic/brave-search<br/>@agentic/bing<br/>@agentic/exa"]
    end
    
    subgraph "Data Access"
        DATA_TOOLS["APIs & Databases<br/>@agentic/github<br/>@agentic/notion<br/>@agentic/airtable<br/>@agentic/google-drive<br/>@agentic/google-docs"]
    end
    
    subgraph "Web Scraping"
        WEB_TOOLS["Content Extraction<br/>@agentic/firecrawl<br/>@agentic/jina<br/>@agentic/diffbot"]
    end
    
    subgraph "Enrichment"
        ENRICH_TOOLS["Data Enrichment<br/>@agentic/clearbit<br/>@agentic/apollo<br/>@agentic/zoominfo<br/>@agentic/proxycurl<br/>@agentic/hunter"]
    end
    
    subgraph "Utilities"
        UTIL_TOOLS["General Purpose<br/>@agentic/calculator<br/>@agentic/weather<br/>@agentic/e2b<br/>@agentic/wolfram-alpha"]
    end
    
    subgraph "Communication"
        COMM_TOOLS["Messaging & Notifications<br/>@agentic/slack<br/>@agentic/twilio<br/>@agentic/novu"]
    end
```

| Category | Tool Examples | Package Count |
|----------|---------------|---------------|
| **Search & Discovery** | Serper, Tavily, Brave Search, Bing, Exa | 5+ |
| **Data Access** | GitHub, Notion, Airtable, Google Drive | 10+ |
| **Web Scraping** | Firecrawl, Jina, Diffbot | 3+ |
| **Data Enrichment** | Clearbit, Apollo, ZoomInfo, Proxycurl | 8+ |
| **Utilities** | Calculator, Weather, E2B, Wolfram Alpha | 10+ |
| **Communication** | Slack, Twilio, Novu | 3+ |
| **Social & Media** | Twitter, Reddit, YouTube, HackerNews | 5+ |
| **Research** | ArXiv, Wikipedia, Wikidata | 3+ |

Sources: [legacy/readme.md:184-233](), [legacy/packages/stdlib/src/index.ts:1-46]()

## Multi-Tool Usage

The standard library supports flexible composition of multiple tools from different sources:

**Tool Composition Pattern**
```mermaid
graph LR
    subgraph "Tool Sources"
        CLIENT1["SerperClient<br/>Google Search"]
        CLIENT2["WikipediaClient<br/>Wikipedia Search"]
        CLIENT3["FirecrawlClient<br/>Web Scraping"]
        CUSTOM["createAIFunction()<br/>Custom Function"]
    end
    
    subgraph "Composition"
        ADAPTER["createAISDKTools()"]
    end
    
    subgraph "AI SDK"
        GENERATE["generateText()"]
    end
    
    CLIENT1 --> ADAPTER
    CLIENT2 --> ADAPTER
    CLIENT3 --> ADAPTER
    CUSTOM --> ADAPTER
    
    ADAPTER --> GENERATE
```

```typescript
import { SerperClient, WikipediaClient, FirecrawlClient } from '@agentic/stdlib'
import { createAIFunction } from '@agentic/core'
import { createAISDKTools } from '@agentic/ai-sdk'

const googleSearch = new SerperClient()
const wikipedia = new WikipediaClient()
const firecrawl = new FirecrawlClient()

const result = await generateText({
  model: openai('gpt-4o-mini'),
  tools: createAISDKTools(
    googleSearch,                          // Entire client
    wikipedia,                            // Entire client
    firecrawl.functions.pick('firecrawl_search'), // Single function
    createAIFunction({                    // Custom function
      name: 'think',
      description: 'Think about something complex',
      inputSchema: z.object({
        thought: z.string().describe('A thought to think about.')
      }),
      execute: ({ thought }) => thought
    })
  ),
  prompt: 'Research Jurassic Park movie and tell me what else happened that year'
})
```

Sources: [legacy/readme.md:85-123]()

## SDK Integration

The standard library provides adapters for all major TypeScript AI SDKs, enabling the same tools to work across different frameworks:

**SDK Adapter Ecosystem**
```mermaid
graph TB
    subgraph "Standard Library Tools"
        TOOLS["@agentic/stdlib<br/>All Tools"]
    end
    
    subgraph "SDK Adapters"
        AISDK_ADAPTER["@agentic/ai-sdk<br/>createAISDKTools()"]
        LC_ADAPTER["@agentic/langchain<br/>createLangChainTools()"]
        LI_ADAPTER["@agentic/llamaindex<br/>createLlamaIndexTools()"]
        OPENAI_ADAPTER["@agentic/openai<br/>Direct OpenAI Integration"]
        GENKIT_ADAPTER["@agentic/genkit<br/>createGenkitTools()"]
        DEXTER_ADAPTER["@agentic/dexter<br/>createDexterFunctions()"]
        MASTRA_ADAPTER["@agentic/mastra<br/>createMastraTools()"]
        XSAI_ADAPTER["@agentic/xsai<br/>createXSAITools()"]
        MCP_ADAPTER["@agentic/mcp<br/>createMcpTools()"]
    end
    
    subgraph "Target SDKs"
        VERCEL["Vercel AI SDK"]
        LANGCHAIN["LangChain"]  
        LLAMAINDEX["LlamaIndex"]
        OPENAI_SDK["OpenAI SDK"]
        GENKIT["Firebase Genkit"]
        DEXTER["Dexa Dexter"] 
        MASTRA["Mastra"]
        XSAI["xsAI SDK"]
        MCP["Model Context Protocol"]
    end
    
    TOOLS --> AISDK_ADAPTER
    TOOLS --> LC_ADAPTER
    TOOLS --> LI_ADAPTER  
    TOOLS --> OPENAI_ADAPTER
    TOOLS --> GENKIT_ADAPTER
    TOOLS --> DEXTER_ADAPTER
    TOOLS --> MASTRA_ADAPTER
    TOOLS --> XSAI_ADAPTER
    TOOLS --> MCP_ADAPTER
    
    AISDK_ADAPTER --> VERCEL
    LC_ADAPTER --> LANGCHAIN
    LI_ADAPTER --> LLAMAINDEX
    OPENAI_ADAPTER --> OPENAI_SDK
    GENKIT_ADAPTER --> GENKIT
    DEXTER_ADAPTER --> DEXTER
    MASTRA_ADAPTER --> MASTRA
    XSAI_ADAPTER --> XSAI
    MCP_ADAPTER --> MCP
```

**Supported AI SDKs**
| SDK | Adapter Package | Function | Documentation |
|-----|----------------|----------|---------------|
| **Vercel AI SDK** | `@agentic/ai-sdk` | `createAISDKTools()` | Most popular choice |
| **LangChain** | `@agentic/langchain` | `createLangChainTools()` | Enterprise framework |
| **LlamaIndex** | `@agentic/llamaindex` | `createLlamaIndexTools()` | RAG-focused |
| **OpenAI SDK** | Built-in | Direct integration | Native OpenAI support |
| **Firebase Genkit** | `@agentic/genkit` | `createGenkitTools()` | Google's framework |
| **Dexa Dexter** | `@agentic/dexter` | `createDexterFunctions()` | Research-focused |
| **Mastra** | `@agentic/mastra` | `createMastraTools()` | Workflow automation |
| **xsAI SDK** | `@agentic/xsai` | `createXSAITools()` | Grok integration |
| **MCP** | `@agentic/mcp` | `createMcpTools()` | Protocol standard |

Sources: [legacy/readme.md:144-181](), [legacy/pnpm-workspace.yaml:6-73]()

## Tool Extension

The standard library supports multiple approaches for adding new tools:

**Tool Extension Methods**
```mermaid
graph TB
    subgraph "Extension Approaches"
        OPENAPI["OpenAPI Spec<br/>@agentic/openapi-to-ts"]
        MCP_SERVER["MCP Server<br/>@agentic/mcp"]
        CUSTOM["Custom Tool<br/>createAIFunction()"]
        CLIENT["Tool Client<br/>AIFunctionsProvider"]
    end
    
    subgraph "Generated Tools"
        GENERATED["Auto-generated<br/>Tool Clients"]
    end
    
    subgraph "Standard Library"
        STDLIB["@agentic/stdlib"]
    end
    
    OPENAPI --> GENERATED
    MCP_SERVER --> GENERATED
    CUSTOM --> STDLIB
    CLIENT --> STDLIB
    GENERATED --> STDLIB
```

### OpenAPI Tool Generation

Generate tool clients from OpenAPI specifications:

```bash
npx @agentic/openapi-to-ts https://api.example.com/openapi.json
```

### MCP Server Integration

Connect to Model Context Protocol servers:

```typescript
import { createMcpTools } from '@agentic/mcp'

const mcpTools = await createMcpTools({
  command: 'npx',
  args: ['-y', '@modelcontextprotocol/server-filesystem', '/path/to/directory']
})
```

### Custom Function Creation

Create standalone AI functions:

```typescript
import { createAIFunction } from '@agentic/core'
import { z } from 'zod'

const customTool = createAIFunction({
  name: 'analyze_sentiment',
  description: 'Analyze sentiment of text',
  inputSchema: z.object({
    text: z.string().describe('Text to analyze')
  }),
  execute: async ({ text }) => {
    // Custom implementation
    return { sentiment: 'positive', confidence: 0.95 }
  }
})
```

Sources: [legacy/readme.md:136-138](), [legacy/readme.md:235-236]()

## Key Features

The standard library provides several important capabilities that make it production-ready:

**Standard Library Features**
| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Production Tested** | All tools tested in production environments | Extensive test suites |
| **Cross-SDK Compatibility** | Works with all major TypeScript AI SDKs | Adapter pattern |
| **Native Fetch** | Uses native `fetch` with `ky` wrapper | HTTP customization |
| **Rate Limiting** | Built-in throttling and retry logic | `p-throttle` integration |
| **Type Safety** | Full TypeScript support with Zod schemas | Type-safe parameters |
| **Minimal Dependencies** | Hand-coded, extremely lightweight | No unnecessary bloat |
| **Dual DX** | Good both for manual and LLM usage | `@aiFunction` decorator |
| **MCP Support** | Connect to any MCP server | Protocol compliance |
| **OpenAPI Generation** | Generate clients from specs | Auto-generation tools |

### HTTP Configuration

All tools use `ky` for HTTP requests, enabling easy customization:

```typescript
import { WeatherClient } from '@agentic/weather'

const weather = new WeatherClient({
  apiKey: process.env.WEATHER_API_KEY,
  // Customize HTTP behavior
  ky: {
    timeout: 30000,
    retry: 3,
    hooks: {
      beforeRequest: [
        request => console.log(`Making request to ${request.url}`)
      ]
    }
  }
})
```

### Rate Limiting

Tools include built-in rate limiting where appropriate:

```typescript
import { OpenAIClient } from '@agentic/openai'

// Automatic rate limiting for API compliance
const openai = new OpenAIClient({
  apiKey: process.env.OPENAI_API_KEY
  // Rate limiting handled automatically
})
```

Sources: [legacy/readme.md:129-139]()

## Package Structure

The standard library is organized as a monorepo with clear separation of concerns:

**Package Organization**
```mermaid
graph TB
    subgraph "Core Packages"
        CORE["@agentic/core<br/>Core abstractions"]
        STDLIB["@agentic/stdlib<br/>Re-exports all tools"]
    end
    
    subgraph "Tool Packages (50+)"
        WEATHER["@agentic/weather"]
        SERPER["@agentic/serper"] 
        CALC["@agentic/calculator"]
        GITHUB["@agentic/github"]
        MORE_TOOLS["...47 more packages"]
    end
    
    subgraph "SDK Adapters (9)"
        AI_SDK["@agentic/ai-sdk"]
        LANGCHAIN["@agentic/langchain"]
        LLAMAINDEX["@agentic/llamaindex"]
        MORE_ADAPTERS["...6 more adapters"]
    end
    
    subgraph "Utilities"
        OPENAPI["@agentic/openapi-to-ts<br/>Code generation"]
        MCP["@agentic/mcp<br/>Protocol support"]
    end
    
    STDLIB --> WEATHER
    STDLIB --> SERPER
    STDLIB --> CALC
    STDLIB --> GITHUB
    STDLIB --> MORE_TOOLS
    
    WEATHER --> CORE
    SERPER --> CORE
    CALC --> CORE
    GITHUB --> CORE
    MORE_TOOLS --> CORE
    
    AI_SDK --> CORE
    LANGCHAIN --> CORE
    LLAMAINDEX --> CORE
    MORE_ADAPTERS --> CORE
    
    OPENAPI --> CORE
    MCP --> CORE
```

### Installation Options

You can install the complete standard library or individual packages:

```bash
# Complete standard library (all 50+ tools)
npm install @agentic/stdlib

# Individual tools only
npm install @agentic/weather @agentic/calculator

# SDK adapter
npm install @agentic/ai-sdk

# Core system only
npm install @agentic/core
```

### Example Package Dependencies

From `@agentic/weather` package:
- `@agentic/core` - Core abstractions
- `ky` - HTTP client
- `zod` - Schema validation (peer dependency)

From `@agentic/stdlib` package:
- All 50+ individual tool packages
- `@agentic/core` - Core abstractions

Sources: [legacy/packages/stdlib/package.json:32-80](), [legacy/packages/gravatar/package.json:32-36](), [legacy/pnpm-workspace.yaml:1-3]()

## Legacy Status

The Standard Library system is marked as "legacy" because it represents the original architecture of the Agentic ecosystem. While it continues to be maintained and widely used, the ecosystem has evolved to include a newer platform-based approach.

**Evolution Timeline**
```mermaid
timeline
    title "Agentic System Evolution"
    
    section "Legacy Era"
        Standard Library : Direct tool distribution
                        : SDK adapter pattern
                        : npm package ecosystem
        
    section "Platform Era"  
        Marketplace : Centralized tool discovery
                   : Tool monetization
                   : API gateway architecture
                   : MCP + OpenAPI support
```

### Why Legacy?

1. **Distribution Model**: Tools distributed as npm packages vs centralized marketplace
2. **Architecture**: Direct SDK integration vs API gateway pattern  
3. **Monetization**: Open source only vs paid tool subscriptions
4. **Discovery**: Manual package installation vs marketplace browsing

### Continued Support

Despite being "legacy", the standard library remains:
- **Fully maintained** with regular updates
- **Production ready** for enterprise use
- **Feature complete** with 50+ tools
- **SDK compatible** with all major frameworks

The legacy system provides a stable foundation while the platform system offers enhanced capabilities for tool publishers and consumers.

Sources: [legacy/readme.md:1-2](), [legacy/readme.md:21-43]()


## Concept to Code Mapping

This diagram maps natural language concepts to their corresponding code entities:

```mermaid
flowchart TD
    subgraph "Natural Language Concepts"
        fn["AI Function"]
        schema["Schema/Validation"]
        coll["Function Collection"]
        provider["Function Provider"]
        adapt["SDK Adapter"]
    end
    
    subgraph "Code Entities"
        AIFunction["AIFunction<InputSchema, Output>"]
        AIFunctionInputSchema["AIFunctionInputSchema"]
        AgenticSchema["AgenticSchema<TData>"]
        ZodSchema["z.ZodObject<...>"]
        AIFunctionSet["AIFunctionSet"]
        AIFunctionsProvider["AIFunctionsProvider"]
        createAIFunction["createAIFunction()"]
        adapterFns["createAISDKTools(), createLangChainTools(), etc."]
    end
    
    fn --> AIFunction
    fn --> createAIFunction
    schema --> AIFunctionInputSchema
    schema --> AgenticSchema
    schema --> ZodSchema
    coll --> AIFunctionSet
    provider --> AIFunctionsProvider
    adapt --> adapterFns
```

Sources: [packages/core/src/types.ts:90-120](), [packages/core/src/schema.ts:20-54](), [packages/core/src/fns.ts:35-84](), [packages/ai-sdk/src/ai-sdk.ts:9-28]()

---

# Page: AIFunction System

# AIFunction System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.prettierignore](.prettierignore)
- [apps/web/package.json](apps/web/package.json)
- [eslint.config.js](eslint.config.js)
- [legacy/readme.md](legacy/readme.md)
- [package.json](package.json)
- [packages/cli/src/lib/utils.ts](packages/cli/src/lib/utils.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [stdlib/core/src/message.ts](stdlib/core/src/message.ts)

</details>



The AIFunction System is the core abstraction that enables AI tools in the legacy Agentic standard library to work seamlessly with both manual TypeScript usage and LLM-based function calling. This system provides a unified interface for defining, organizing, and executing functions that can be called by AI models while maintaining full type safety and developer experience.

For information about the new Agentic Platform's tool system, see [Architecture](#3.1). For details about specific available tools, see [Available Tools](#2.3).

## Purpose and Scope

The AIFunction System serves as the foundation that allows tool clients like `WeatherClient` or `SerperClient` to expose their functionality in two ways: as regular TypeScript methods for direct programmatic use, and as AI-callable functions for LLM integration. This dual-mode operation is achieved through the `@aiFunction` decorator and supporting type system that automatically generates function schemas and handles execution routing.

## Core Concepts

### AIFunction Abstraction

The `AIFunction` represents a single callable function that can be invoked by both developers and AI models. Each function includes metadata such as name, description, input schema (via Zod), and an execution handler.

```mermaid
graph TB
    subgraph "AIFunction Core"
        AIFunc[AIFunction]
        Name["name: string"]
        Desc["description: string"] 
        Schema["inputSchema: ZodSchema"]
        Execute["execute: Function"]
        
        AIFunc --> Name
        AIFunc --> Desc
        AIFunc --> Schema
        AIFunc --> Execute
    end
    
    subgraph "Usage Modes"
        Manual["Manual TypeScript Usage"]
        LLM["LLM Function Calling"]
    end
    
    AIFunc --> Manual
    AIFunc --> LLM
    
    subgraph "Integration Layer"
        SDKAdapters["SDK Adapters<br/>(createAISDKTools, etc.)"]
        MessageSystem["OpenAI Message System"]
    end
    
    LLM --> SDKAdapters
    SDKAdapters --> MessageSystem
```

**Sources:** [legacy/readme.md:41-84](), [stdlib/core/src/message.ts:1-472]()

### The @aiFunction Decorator

The `@aiFunction` decorator is applied to methods in tool client classes to mark them as AI-callable functions. This decorator automatically registers the method with the function registry and generates the necessary metadata for LLM integration.

```mermaid
graph LR
    subgraph "Tool Client Class"
        Method1[getCurrentWeather]
        Method2[getWeatherForecast]
        Decorator1["@aiFunction"]
        Decorator2["@aiFunction"]
        
        Decorator1 --> Method1
        Decorator2 --> Method2
    end
    
    subgraph "Generated Artifacts"
        FuncSet[AIFunctionSet]
        Schema1["Function Schema 1"]
        Schema2["Function Schema 2"]
        
        Method1 --> Schema1
        Method2 --> Schema2
        Schema1 --> FuncSet
        Schema2 --> FuncSet
    end
    
    subgraph "Access Points"
        DirectCall["weather.getCurrentWeather()"]
        SDKUsage["createAISDKTools(weather)"]
        
        Method1 --> DirectCall
        FuncSet --> SDKUsage
    end
```

**Sources:** [legacy/readme.md:133](), [legacy/readme.md:46-82]()

### AIFunctionLike and AIFunctionSet

The type system provides flexibility in how functions are organized and consumed:

- `AIFunctionLike`: A union type that can be a single `AIFunction`, a tool client instance, or an `AIFunctionSet`
- `AIFunctionSet`: A collection of `AIFunction` objects with methods for selection and manipulation

```mermaid
graph TB
    subgraph "Type Hierarchy"
        AIFunctionLike["AIFunctionLike"]
        SingleFunc["Single AIFunction"]
        ClientInstance["Tool Client Instance"]
        FunctionSet["AIFunctionSet"]
        
        AIFunctionLike --> SingleFunc
        AIFunctionLike --> ClientInstance  
        AIFunctionLike --> FunctionSet
    end
    
    subgraph "AIFunctionSet Operations"
        PickMethod["pick('function_name')"]
        AllFunctions["Iterate all functions"]
        
        FunctionSet --> PickMethod
        FunctionSet --> AllFunctions
    end
    
    subgraph "Usage Examples" 
        Example1["createAISDKTools(weather)"]
        Example2["weather.functions.pick('getCurrentWeather')"]
        Example3["createAIFunction({...})"]
        
        ClientInstance --> Example1
        PickMethod --> Example2
        SingleFunc --> Example3
    end
```

**Sources:** [legacy/readme.md:87-127](), [legacy/readme.md:124-126]()

## Function Definition and Usage

### Tool Client Integration

Tool clients expose their AI functions through a `.functions` property that contains an `AIFunctionSet`. This provides both programmatic access to individual functions and batch operations.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Client as "WeatherClient"
    participant FuncSet as ".functions (AIFunctionSet)"
    participant Method as "getCurrentWeather()"
    participant SDK as "AI SDK Adapter"
    
    Note over Dev,SDK: Manual Usage Flow
    Dev->>Client: new WeatherClient()
    Dev->>Method: getCurrentWeather({q: 'San Francisco'})
    Method->>Dev: Weather data
    
    Note over Dev,SDK: LLM Usage Flow  
    Dev->>Client: new WeatherClient()
    Dev->>SDK: createAISDKTools(client)
    SDK->>FuncSet: Extract function schemas
    SDK->>Dev: Tool definitions for LLM
    
    Note over Dev,SDK: Selective Usage
    Dev->>FuncSet: client.functions.pick('getCurrentWeather')
    FuncSet->>Dev: Single AIFunction
    Dev->>SDK: createAISDKTools(singleFunction)
```

**Sources:** [legacy/readme.md:87-127](), [legacy/readme.md:46-57]()

### Custom Function Creation

Developers can create custom AI functions using `createAIFunction` to supplement existing tool clients or create standalone functions.

```mermaid
graph LR
    subgraph "Function Sources"
        ToolClient["Tool Client<br/>(weather, wikipedia, etc.)"]
        CustomFunc["createAIFunction({<br/>name, description,<br/>inputSchema, execute<br/>})"]
        PickedFunc["client.functions.pick()"]
    end
    
    subgraph "Combination"
        SDKAdapter["createAISDKTools(<br/>weather,<br/>wikipedia,<br/>customFunc,<br/>pickedFunc<br/>)"]
    end
    
    subgraph "AI SDK Integration"
        VercelAI["Vercel AI SDK"]
        LangChain["LangChain"]
        OpenAI["OpenAI SDK"]
        Others["40+ other SDKs"]
    end
    
    ToolClient --> SDKAdapter
    CustomFunc --> SDKAdapter
    PickedFunc --> SDKAdapter
    
    SDKAdapter --> VercelAI
    SDKAdapter --> LangChain  
    SDKAdapter --> OpenAI
    SDKAdapter --> Others
```

**Sources:** [legacy/readme.md:92-122](), [legacy/readme.md:144-181]()

## SDK Integration Architecture

The AIFunction System integrates with multiple AI SDKs through adapter functions that transform the function definitions into SDK-specific formats while preserving execution semantics.

```mermaid
graph TB
    subgraph "Agentic Function Layer"
        Weather["WeatherClient"]
        Wikipedia["WikipediaClient"] 
        Custom["Custom AIFunction"]
        FuncSet["AIFunctionSet"]
        
        Weather --> FuncSet
        Wikipedia --> FuncSet
        Custom --> FuncSet
    end
    
    subgraph "SDK Adapters"
        AISDKAdapter["createAISDKTools"]
        LangChainAdapter["LangChain Adapter"]
        LlamaAdapter["LlamaIndex Adapter"]
        OpenAIAdapter["OpenAI Adapter"]
        
        FuncSet --> AISDKAdapter
        FuncSet --> LangChainAdapter
        FuncSet --> LlamaAdapter
        FuncSet --> OpenAIAdapter
    end
    
    subgraph "AI SDKs"
        VercelAI["Vercel AI SDK"]
        LangChain["LangChain"]
        LlamaIndex["LlamaIndex"]
        OpenAI["OpenAI SDK"]
        Firebase["Firebase Genkit"]
        Mastra["Mastra"]
        
        AISDKAdapter --> VercelAI
        LangChainAdapter --> LangChain
        LlamaAdapter --> LlamaIndex
        OpenAIAdapter --> OpenAI
        AISDKAdapter --> Firebase
        AISDKAdapter --> Mastra
    end
```

**Sources:** [legacy/readme.md:144-181](), [legacy/readme.md:59-84]()

## Message System Integration

The AIFunction System integrates with the OpenAI-compatible message format to handle function calls and responses in LLM conversations.

```mermaid
graph TB
    subgraph "Message Types"
        UserMsg["Msg.User<br/>'What is the weather?'"]
        ToolCallMsg["Msg.ToolCall<br/>tool_calls: [{function: {name, arguments}}]"]
        ToolResultMsg["Msg.ToolResult<br/>tool_call_id, content"]
        AssistantMsg["Msg.Assistant<br/>'The weather is...'"]
    end
    
    subgraph "AIFunction Execution"
        FuncRegistry["AIFunction Registry"]
        ExecuteFunc["execute(args)"]
        ResultFormat["stringifyForModel(result)"]
    end
    
    subgraph "LLM Flow"
        LLM["Language Model"]
        FuncCall["Function Call Decision"]
        FuncExec["Function Execution"]
        Response["Final Response"]
    end
    
    UserMsg --> LLM
    LLM --> FuncCall
    FuncCall --> ToolCallMsg
    ToolCallMsg --> FuncRegistry
    FuncRegistry --> ExecuteFunc
    ExecuteFunc --> ResultFormat
    ResultFormat --> ToolResultMsg
    ToolResultMsg --> LLM
    LLM --> Response
    Response --> AssistantMsg
```

**Sources:** [stdlib/core/src/message.ts:179-193](), [stdlib/core/src/message.ts:336-352](), [stdlib/core/src/message.ts:321-334]()

### Message Creation and Handling

The message system provides utilities for creating properly formatted function call messages and results:

| Message Type | Creation Method | Purpose |
|--------------|----------------|---------|
| Tool Call | `Msg.toolCall(toolCalls)` | Assistant requesting function execution |
| Tool Result | `Msg.toolResult(content, toolCallId)` | Function execution result |
| Function Call | `Msg.funcCall(funcCall)` | Legacy function call format |
| Function Result | `Msg.funcResult(content, name)` | Legacy function result format |

**Sources:** [stdlib/core/src/message.ts:320-352](), [stdlib/core/src/message.ts:290-318]()

The AIFunction System thus provides a complete abstraction layer that enables seamless integration between manually-written TypeScript tools and LLM-based function calling, with full type safety and support for all major AI development frameworks.

---

# Page: Message System

# Message System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.prettierignore](.prettierignore)
- [apps/web/package.json](apps/web/package.json)
- [eslint.config.js](eslint.config.js)
- [package.json](package.json)
- [packages/cli/src/lib/utils.ts](packages/cli/src/lib/utils.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [stdlib/core/src/message.ts](stdlib/core/src/message.ts)

</details>



## Purpose and Scope

The Message System provides OpenAI-compatible message handling within the legacy @agentic/stdlib system. It defines the core `Msg` interface and utilities for creating, validating, and narrowing message types used in AI conversations. This system handles all message roles including system, user, assistant, function calls, and tool interactions.

For information about AI functions that consume these messages, see [AIFunction System](#2.1). For details on the available tools in the stdlib, see [Available Tools](#2.3).

## Core Message Interface

The system centers around the `Msg` interface, which provides OpenAI-compatible message structure with support for various content types, function calls, and tool interactions.

### Message Structure

```mermaid
classDiagram
    class Msg {
        +Role role
        +string content
        +string refusal
        +Call.Function function_call
        +Call.Tool[] tool_calls
        +string tool_call_id
        +string name
    }
    
    class Role {
        <<enumeration>>
        system
        developer
        user
        assistant
        function
        tool
    }
    
    class CallFunction["Call.Function"] {
        +string arguments
        +string name
    }
    
    class CallTool["Call.Tool"] {
        +string id
        +string type
        +Call.Function function
    }
    
    Msg --> Role
    Msg --> CallFunction
    Msg --> CallTool
```

**Sources:** [stdlib/core/src/message.ts:8-51]()

The `Msg` interface supports multiple content types through the `ChatMessageContentPart` union, enabling multimodal interactions with text, images, and audio.

### Message Type Hierarchy

The system provides narrowed message types for specific use cases:

```mermaid
graph TD
    Msg["Msg (Generic)"] --> System["Msg.System"]
    Msg --> Developer["Msg.Developer"]
    Msg --> User["Msg.User"]
    Msg --> Assistant["Msg.Assistant"]
    Msg --> Refusal["Msg.Refusal"]
    Msg --> FuncCall["Msg.FuncCall"]
    Msg --> FuncResult["Msg.FuncResult"]
    Msg --> ToolCall["Msg.ToolCall"]
    Msg --> ToolResult["Msg.ToolResult"]
    
    System --> |"role: 'system'"| SystemProps["content: string"]
    User --> |"role: 'user'"| UserProps["content: string"]
    Assistant --> |"role: 'assistant'"| AssistantProps["content: string"]
    FuncCall --> |"role: 'assistant'"| FuncCallProps["function_call: Call.Function"]
    ToolCall --> |"role: 'assistant'"| ToolCallProps["tool_calls: Call.Tool[]"]
```

**Sources:** [stdlib/core/src/message.ts:90-193]()

## Message Types Reference

| Message Type | Role | Primary Field | Description |
|--------------|------|---------------|-------------|
| `Msg.System` | `system` | `content` | System instructions and context |
| `Msg.Developer` | `developer` | `content` | Developer-specific messages |
| `Msg.User` | `user` | `content` | User input messages |
| `Msg.Assistant` | `assistant` | `content` | Assistant text responses |
| `Msg.Refusal` | `assistant` | `refusal` | Model refusal explanations |
| `Msg.FuncCall` | `assistant` | `function_call` | Legacy function call requests |
| `Msg.FuncResult` | `function` | `content` | Function execution results |
| `Msg.ToolCall` | `assistant` | `tool_calls` | Tool call requests |
| `Msg.ToolResult` | `tool` | `content` | Tool execution results |

**Sources:** [stdlib/core/src/message.ts:129-193]()

## Factory Functions

The system provides factory functions for creating properly structured messages with content cleaning and validation:

### Basic Message Creation

```mermaid
flowchart LR
    Input["Raw Content"] --> Clean["cleanStringForModel()"]
    Clean --> Factory["Msg.system()/user()/assistant()"]
    Factory --> Output["Typed Message Object"]
    
    Options["Options"] --> Factory
    Options --> Name["name?: string"]
    Options --> CleanContent["cleanContent?: boolean"]
```

**Sources:** [stdlib/core/src/message.ts:197-267]()

### Function and Tool Messages

The system handles both legacy function calls and modern tool calls:

```mermaid
graph TD
    FunctionCall["Msg.funcCall()"] --> FuncCallMsg["Msg.FuncCall"]
    FunctionResult["Msg.funcResult()"] --> FuncResultMsg["Msg.FuncResult"]
    
    ToolCall["Msg.toolCall()"] --> ToolCallMsg["Msg.ToolCall"]
    ToolResult["Msg.toolResult()"] --> ToolResultMsg["Msg.ToolResult"]
    
    FuncCallMsg --> |"stringifyForModel()"| Serialization["JSON Serialization"]
    FuncResultMsg --> |"stringifyForModel()"| Serialization
    ToolCallMsg --> |"stringifyForModel()"| Serialization
    ToolResultMsg --> |"stringifyForModel()"| Serialization
```

**Sources:** [stdlib/core/src/message.ts:290-352]()

## Type Checking and Narrowing

The system provides comprehensive type checking utilities for runtime message validation:

### Type Guards

```mermaid
graph LR
    GenericMsg["Msg (Generic)"] --> TypeCheck{"Type Checking Functions"}
    
    TypeCheck --> |"isSystem()"| SystemCheck["Msg.System"]
    TypeCheck --> |"isDeveloper()"| DeveloperCheck["Msg.Developer"]
    TypeCheck --> |"isUser()"| UserCheck["Msg.User"]
    TypeCheck --> |"isAssistant()"| AssistantCheck["Msg.Assistant"]
    TypeCheck --> |"isRefusal()"| RefusalCheck["Msg.Refusal"]
    TypeCheck --> |"isFuncCall()"| FuncCallCheck["Msg.FuncCall"]
    TypeCheck --> |"isFuncResult()"| FuncResultCheck["Msg.FuncResult"]
    TypeCheck --> |"isToolCall()"| ToolCallCheck["Msg.ToolCall"]
    TypeCheck --> |"isToolResult()"| ToolResultCheck["Msg.ToolResult"]
```

**Sources:** [stdlib/core/src/message.ts:383-418]()

### Message Narrowing

The `narrow()` function provides type-safe message narrowing from generic to specific types:

```mermaid
flowchart TD
    Input["Msg (Generic)"] --> Narrow["Msg.narrow()"]
    Narrow --> TypeChecks{"Sequential Type Checks"}
    
    TypeChecks --> |"isSystem()"| System["Return Msg.System"]
    TypeChecks --> |"isDeveloper()"| Developer["Return Msg.Developer"]
    TypeChecks --> |"isUser()"| User["Return Msg.User"]
    TypeChecks --> |"isAssistant()"| Assistant["Return Msg.Assistant"]
    TypeChecks --> |"isRefusal()"| Refusal["Return Msg.Refusal"]
    TypeChecks --> |"isFuncCall()"| FuncCall["Return Msg.FuncCall"]
    TypeChecks --> |"isFuncResult()"| FuncResult["Return Msg.FuncResult"]
    TypeChecks --> |"isToolCall()"| ToolCall["Return Msg.ToolCall"]
    TypeChecks --> |"isToolResult()"| ToolResult["Return Msg.ToolResult"]
    
    TypeChecks --> |"No Match"| Error["Throw Error"]
```

**Sources:** [stdlib/core/src/message.ts:420-471]()

## Response Message Processing

The system handles API response messages through specialized processing functions:

### Response Narrowing

```mermaid
sequenceDiagram
    participant API as "LLM API Response"
    participant Processor as "narrowResponseMessage()"
    participant Factory as "Message Factories"
    participant Output as "Narrowed Message"
    
    API->>Processor: Raw Msg from response
    
    alt content is null and tool_calls exist
        Processor->>Factory: Msg.toolCall(tool_calls)
        Factory->>Output: Msg.ToolCall
    else content is null and function_call exists
        Processor->>Factory: Msg.funcCall(function_call)
        Factory->>Output: Msg.FuncCall
    else content is not null/undefined
        Processor->>Factory: Msg.assistant(content)
        Factory->>Output: Msg.Assistant
    else refusal exists
        Processor->>Factory: Msg.refusal(refusal)
        Factory->>Output: Msg.Refusal
    else Invalid message
        Processor->>Output: Error thrown
    end
```

**Sources:** [stdlib/core/src/message.ts:364-381]()

## Content Processing Utilities

The message system integrates with content processing utilities for proper formatting:

| Function | Purpose | Usage |
|----------|---------|-------|
| `cleanStringForModel()` | Removes extra whitespace and indentation | Used in factory functions when `cleanContent: true` |
| `stringifyForModel()` | Serializes objects for model consumption | Used in function/tool result messages |

**Sources:** [stdlib/core/src/message.ts:3](), [stdlib/core/src/message.ts:316](), [stdlib/core/src/message.ts:345]()

The message system provides a comprehensive foundation for OpenAI-compatible message handling with strong typing, validation, and content processing capabilities that integrate seamlessly with the broader @agentic/stdlib ecosystem.

---

# Page: Available Tools

# Available Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legacy/packages/calculator/package.json](legacy/packages/calculator/package.json)
- [legacy/packages/clearbit/package.json](legacy/packages/clearbit/package.json)
- [legacy/packages/diffbot/package.json](legacy/packages/diffbot/package.json)
- [legacy/packages/e2b/package.json](legacy/packages/e2b/package.json)
- [legacy/packages/firecrawl/package.json](legacy/packages/firecrawl/package.json)
- [legacy/packages/github/package.json](legacy/packages/github/package.json)
- [legacy/packages/jigsawstack/package.json](legacy/packages/jigsawstack/package.json)
- [legacy/packages/jina/package.json](legacy/packages/jina/package.json)
- [legacy/packages/people-data-labs/package.json](legacy/packages/people-data-labs/package.json)
- [legacy/packages/perigon/package.json](legacy/packages/perigon/package.json)
- [legacy/packages/predict-leads/package.json](legacy/packages/predict-leads/package.json)
- [legacy/packages/proxycurl/package.json](legacy/packages/proxycurl/package.json)
- [legacy/packages/social-data/package.json](legacy/packages/social-data/package.json)
- [legacy/packages/twitter/package.json](legacy/packages/twitter/package.json)
- [legacy/packages/weather/package.json](legacy/packages/weather/package.json)
- [legacy/packages/wikidata/package.json](legacy/packages/wikidata/package.json)
- [legacy/readme.md](legacy/readme.md)

</details>



This page provides a comprehensive catalog of all tools available in the Agentic Standard Library (`@agentic/stdlib`), organized by functional category. Each tool can be used both as a standard TypeScript client and as an AI function for LLM integration.

Sources: [readme.md:184-234](), [packages/stdlib/src/index.ts:1-47]()

## Tool Organization

**Tool Categories Overview**

```mermaid
graph TD
    StdLib["@agentic/stdlib"] --> SearchWeb["Search & Web Tools"]
    StdLib --> Research["Research & Knowledge"]
    StdLib --> DataPlatforms["Data & Content Platforms"]
    StdLib --> BusinessIntel["Business Intelligence"]
    StdLib --> Social["Social Media"]
    StdLib --> Communication["Communication"]
    StdLib --> Financial["Financial Data"]
    StdLib --> Weather["Weather Services"]
    StdLib --> Utility["Utility & Computation"]
    StdLib --> Identity["Identity & Profiles"]
    
    SearchWeb --> BingClient["BingClient"]
    SearchWeb --> TavilyClient["TavilyClient"]
    SearchWeb --> SerperClient["SerperClient"]
    
    Research --> ArxivClient["ArxivClient"]
    Research --> WikipediaClient["WikipediaClient"]
    Research --> WolframAlphaClient["WolframAlphaClient"]
    
    DataPlatforms --> AirtableClient["AirtableClient"]
    DataPlatforms --> NotionClient["NotionClient"]
    DataPlatforms --> GitHubClient["GitHubClient"]
    
    BusinessIntel --> ClearbitClient["ClearbitClient"]
    BusinessIntel --> ZoomInfoClient["ZoomInfoClient"]
    BusinessIntel --> ApolloClient["ApolloClient"]
```

All tools follow the pattern of exporting a client class (e.g., `WeatherClient`, `SerperClient`) that implements both direct TypeScript methods and AI functions via the `.functions` property.

Sources: [packages/stdlib/src/index.ts:1-47](), [readme.md:184-234]()

## Search & Web Tools

Tools for web search, content discovery, and online information retrieval.

| Package | Client Class | Description |
|---------|--------------|-------------|
| `@agentic/bing` | `BingClient` | Bing web search API |
| `@agentic/brave-search` | `BraveSearchClient` | Brave web search and local places search |
| `@agentic/duck-duck-go` | `DuckDuckGoClient` | Privacy-focused web search |
| `@agentic/exa` | `ExaClient` | Web search tailored for LLMs |
| `@agentic/google-custom-search` | `GoogleCustomSearchClient` | Official Google Custom Search API |
| `@agentic/jina` | `JinaClient` | URL scraper and web search |
| `@agentic/searxng` | `SearxngClient` | Meta search engine across multiple providers |
| `@agentic/serpapi` | `SerpAPIClient` | Google search via SerpAPI |
| `@agentic/serper` | `SerperClient` | Google search via Serper |
| `@agentic/tavily` | `TavilyClient` | Web search API tailored for LLMs |
| `@agentic/firecrawl` | `FirecrawlClient` | Website scraping and structured data extraction |

Sources: [readme.md:189-191](), [readme.md:197-199](), [readme.md:205](), [readme.md:219-221](), [readme.md:224]()

## Research & Knowledge Tools

Tools for accessing academic content, encyclopedic knowledge, and computational resources.

| Package | Client Class | Description |
|---------|--------------|-------------|
| `@agentic/arxiv` | `ArxivClient` | Search for research articles and papers |
| `@agentic/wikipedia` | `WikipediaClient` | Wikipedia page search and summaries |
| `@agentic/wikidata` | `WikidataClient` | Structured knowledge from Wikidata |
| `@agentic/wolfram-alpha` | `WolframAlphaClient` | Computational, mathematical, and scientific questions |

Sources: [readme.md:188](), [readme.md:229-231]()

## Data & Content Platforms

Tools for accessing structured data sources, content management systems, and online platforms.

| Package | Client Class | Description |
|---------|--------------|-------------|
| `@agentic/airtable` | `AirtableClient` | No-code spreadsheets, CRM, and database |
| `@agentic/github` | `GitHubClient` | GitHub repositories and code management |
| `@agentic/google-docs` | `GoogleDocsClient` | Simplified Google Docs API |
| `@agentic/google-drive` | `GoogleDriveClient` | Simplified Google Drive API |
| `@agentic/hacker-news` | `HackerNewsClient` | Official HackerNews API |
| `@agentic/notion` | `NotionClient` | Notion pages, databases, and content |
| `@agentic/reddit` | `RedditClient` | Basic readonly Reddit API |
| `@agentic/typeform` | `TypeformClient` | Typeform insights and responses |
| `@agentic/youtube` | `YouTubeClient` | YouTube data API v3 for videos and channels |

Sources: [readme.md:186](), [readme.md:200-201](), [readme.md:203](), [readme.md:209](), [readme.md:217](), [readme.md:227](), [readme.md:232]()

## Business Intelligence & Enrichment

Tools for B2B data enrichment, lead generation, and company/person information.

| Package | Client Class | Description |
|---------|--------------|-------------|
| `@agentic/apollo` | `ApolloClient` | B2B person and company enrichment API |
| `@agentic/clearbit` | `ClearbitClient` | People and company data enrichment |
| `@agentic/diffbot` | `DiffbotClient` | Web classification, scraping, and data enrichment |
| `@agentic/hunter` | `HunterClient` | Email finder, verifier, and enrichment |
| `@agentic/leadmagic` | `LeadMagicClient` | B2B person, company, and email enrichment |
| `@agentic/people-data-labs` | `PeopleDataLabsClient` | People & company data |
| `@agentic/predict-leads` | `PredictLeadsClient` | Company signals like fundraising, hiring, product launches |
| `@agentic/proxycurl` | `ProxycurlClient` | LinkedIn & Crunchbase data |
| `@agentic/rocketreach` | `RocketReachClient` | B2B person and company enrichment |
| `@agentic/zoominfo` | `ZoomInfoClient` | B2B person and company data enrichment |

Sources: [readme.md:187](), [readme.md:192](), [readme.md:194](), [readme.md:204](), [readme.md:206](), [readme.md:212](), [readme.md:215](), [readme.md:216](), [readme.md:218](), [readme.md:233]()

## Social Media & News

Tools for accessing social media platforms and news sources.

| Package | Client Class | Description |
|---------|--------------|-------------|
| `@agentic/perigon` | `PerigonClient` | Real-time news API from 140,000+ sources |
| `@agentic/social-data` | `SocialDataClient` | Unofficial Twitter/X client (readonly) |
| `@agentic/twitter` | `TwitterClient` | Official Twitter API with OAuth support |

Sources: [readme.md:213](), [readme.md:223](), [readme.md:226]()

## Communication & Notifications

Tools for sending messages, notifications, and managing communications.

| Package | Client Class | Description |
|---------|--------------|-------------|
| `@agentic/novu` | `NovuClient` | Multi-channel notifications (email, SMS, push, etc.) |
| `@agentic/slack` | `SlackClient` | Send and receive Slack messages |
| `@agentic/twilio` | `TwilioClient` | SMS messaging via Twilio Conversations API |

Sources: [readme.md:210](), [readme.md:222](), [readme.md:225]()

## Financial & Market Data

Tools for accessing financial and market information.

| Package | Client Class | Description |
|---------|--------------|-------------|
| `@agentic/polygon` | `PolygonClient` | Stock market and company financial data |

Sources: [readme.md:214]()

## Weather Services

Tools for weather data and forecasting.

| Package | Client Class | Description |
|---------|--------------|-------------|
| `@agentic/open-meteo` | `OpenMeteoClient` | Free weather API (no API key required) |
| `@agentic/weather` | `WeatherClient` | Current weather data based on location |

Sources: [readme.md:211](), [readme.md:228]()

## Utility & Computation Tools

Tools for calculations, code execution, and specialized utilities.

| Package | Client Class | Description |
|---------|--------------|-------------|
| `@agentic/calculator` | `CalculatorClient` | Mathematical expression evaluation |
| `@agentic/e2b` | `E2BClient` | Hosted Python code interpreter sandbox |
| `@agentic/midjourney` | `MidjourneyClient` | Generative image creation |

Sources: [readme.md:191](), [readme.md:196](), [readme.md:207]()

## Identity & Profile Tools

Tools for user identity, profiles, and form data.

| Package | Client Class | Description |
|---------|--------------|-------------|
| `@agentic/gravatar` | `GravatarClient` | Gravatar profile information |

Sources: [readme.md:202]()

## Usage Patterns

**Client Import and Usage Structure**

```mermaid
flowchart TD
    ImportTools["import { WeatherClient, SerperClient } from '@agentic/stdlib'"] --> CreateClients["const weather = new WeatherClient()
    const search = new SerperClient()"]
    
    CreateClients --> DirectUsage["Direct TypeScript Usage
    weather.getCurrentWeather()"]
    CreateClients --> AIUsage["AI Function Usage
    createAISDKTools(weather, search)"]
    
    DirectUsage --> Results["TypeScript Results"]
    AIUsage --> LLMTools["LLM Tool Calling"]
    
    LLMTools --> LLMResults["AI Assistant Results"]
```

### Basic Tool Usage

```typescript
// Import specific clients
import { WeatherClient, SerperClient } from '@agentic/stdlib'

// Direct usage
const weather = new WeatherClient()
const result = await weather.getCurrentWeather({ q: 'San Francisco' })

// AI function usage with Vercel AI SDK
import { createAISDKTools } from '@agentic/ai-sdk'
const tools = createAISDKTools(weather, new SerperClient())
```

### Tool Combination Patterns

**Selecting Specific Functions**

```mermaid
graph TD
    FullClient["FirecrawlClient"] --> Functions["client.functions"]
    Functions --> PickFunction["functions.pick('firecrawl_search')"]
    Functions --> FilterFunctions["functions.filter(predicate)"]
    
    PickFunction --> SingleFunction["Single AIFunction"]
    FilterFunctions --> FunctionSubset["AIFunctionSet"]
    
    SingleFunction --> CombinedTools["Combined Tool Set"]
    FunctionSubset --> CombinedTools
    OtherClients["Other Clients"] --> CombinedTools
```

Example of selective function usage:

```typescript
import { FirecrawlClient, WikipediaClient, SerperClient } from '@agentic/stdlib'

const firecrawl = new FirecrawlClient()
const wikipedia = new WikipediaClient()
const search = new SerperClient()

// Combine full clients with specific functions
const tools = createAISDKTools(
  wikipedia,                                    // All functions
  search,                                       // All functions  
  firecrawl.functions.pick('firecrawl_search')  // Single function
)
```

Sources: [readme.md:85-122](), [packages/stdlib/src/index.ts:1-47]()

## Integration with Agentic Ecosystem

The Standard Library integrates seamlessly with the rest of the Agentic ecosystem, particularly the AI SDK adapters:

```mermaid
graph TD
    subgraph "Agentic Ecosystem"
        Core["@agentic/core"]
        StdLib["@agentic/stdlib"]
        
        subgraph "AI SDK Adapters"
            AiSDK["@agentic/ai-sdk"]
            LangChain["@agentic/langchain"]
            LlamaIndex["@agentic/llamaindex"]
            OtherAdapters["Other SDK Adapters"]
        end
        
        Core --> StdLib
        Core --> AiSDK
        Core --> LangChain
        Core --> LlamaIndex
        Core --> OtherAdapters
        
        StdLib --> AiSDK
        StdLib --> LangChain
        StdLib --> LlamaIndex
        StdLib --> OtherAdapters
    end
    
    subgraph "External AI SDKs"
        VercelSDK["Vercel AI SDK"]
        LangChainSDK["LangChain"]
        LlamaIndexSDK["LlamaIndex"]
        OtherSDKs["Other AI SDKs"]
    end
    
    AiSDK --> VercelSDK
    LangChain --> LangChainSDK
    LlamaIndex --> LlamaIndexSDK
    OtherAdapters --> OtherSDKs
```

The Standard Library provides the tools, while the adapter packages translate these tools into the formats expected by the various AI SDKs. This architecture allows developers to use the same tools across different AI frameworks without having to rewrite code.

Sources: [readme.md:140-177](1), [docs/mint.json:36-107](1)

---

# Page: SDK Integration

# SDK Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legacy/readme.md](legacy/readme.md)
- [packages/platform-core/package.json](packages/platform-core/package.json)
- [stdlib/ai-sdk/package.json](stdlib/ai-sdk/package.json)
- [stdlib/core/package.json](stdlib/core/package.json)
- [stdlib/genkit/package.json](stdlib/genkit/package.json)
- [stdlib/langchain/package.json](stdlib/langchain/package.json)
- [stdlib/llamaindex/package.json](stdlib/llamaindex/package.json)
- [stdlib/mastra/package.json](stdlib/mastra/package.json)
- [stdlib/mcp/package.json](stdlib/mcp/package.json)
- [stdlib/serpapi/package.json](stdlib/serpapi/package.json)
- [stdlib/serper/package.json](stdlib/serper/package.json)

</details>



This document covers how to integrate Agentic stdlib tools with various TypeScript AI SDKs. The SDK integration system provides adapter packages that transform Agentic tools into SDK-specific formats while maintaining a consistent developer experience across all supported frameworks.

For information about the core AIFunction system that powers these integrations, see [AIFunction System](#2.1). For details about available tools in the stdlib, see [Available Tools](#2.3).

## Overview

The Agentic stdlib provides dedicated adapter packages for major TypeScript AI SDKs, enabling seamless integration of 40+ pre-built tools. Each adapter package transforms Agentic tools into the native format expected by the target SDK while preserving type safety and functionality.

## Architecture

### SDK Adapter System

The SDK integration architecture uses a common pattern where each adapter package provides transformation functions that convert `AIFunctionLike` objects into SDK-specific tool formats.

```mermaid
graph TB
    subgraph "Agentic Core"
        AIFunction["AIFunction<br/>@aiFunction decorator"]
        AIFunctionSet["AIFunctionSet<br/>.functions property"]
        AIFunctionLike["AIFunctionLike<br/>Union type"]
    end
    
    subgraph "Tool Clients"
        WeatherClient["WeatherClient<br/>@agentic/weather"]
        SerperClient["SerperClient<br/>@agentic/serper"]
        WikiClient["WikipediaClient<br/>@agentic/wikipedia"]
    end
    
    subgraph "SDK Adapters"
        AISDKAdapter["createAISDKTools<br/>@agentic/ai-sdk"]
        LangChainAdapter["createLangChainTools<br/>@agentic/langchain"]
        LlamaIndexAdapter["createLlamaIndexTools<br/>@agentic/llamaindex"]
        GenkitAdapter["createGenkitTools<br/>@agentic/genkit"]
        MastraAdapter["createMastraTools<br/>@agentic/mastra"]
    end
    
    subgraph "Target SDKs"
        VercelAI["Vercel AI SDK<br/>generateText()"]
        LangChain["LangChain<br/>ChatModel"]
        LlamaIndex["LlamaIndex<br/>OpenAI Agent"]
        Genkit["Firebase Genkit<br/>generate()"]
        MastraSDK["Mastra<br/>Agent"]
    end
    
    WeatherClient --> AIFunction
    SerperClient --> AIFunction
    WikiClient --> AIFunction
    
    AIFunction --> AIFunctionSet
    AIFunctionSet --> AIFunctionLike
    
    AIFunctionLike --> AISDKAdapter
    AIFunctionLike --> LangChainAdapter
    AIFunctionLike --> LlamaIndexAdapter
    AIFunctionLike --> GenkitAdapter
    AIFunctionLike --> MastraAdapter
    
    AISDKAdapter --> VercelAI
    LangChainAdapter --> LangChain
    LlamaIndexAdapter --> LlamaIndex
    GenkitAdapter --> Genkit
    MastraAdapter --> MastraSDK
```

**Sources:** [legacy/readme.md:27-36](), [legacy/readme.md:144-181](), [stdlib/core/package.json](), [stdlib/ai-sdk/package.json]()

### AIFunctionLike System

The integration system is built around the `AIFunctionLike` type, which provides flexibility in how tools are passed to adapter functions.

```mermaid
graph LR
    subgraph "AIFunctionLike Sources"
        ClientInstance["Tool Client Instance<br/>new WeatherClient()"]
        SingleFunction["Single AIFunction<br/>client.functions.pick('name')"]
        CustomFunction["Custom AIFunction<br/>createAIFunction()"]
    end
    
    subgraph "Adapter Function"
        AdapterFn["createAISDKTools(...tools)<br/>Variadic AIFunctionLike"]
    end
    
    subgraph "SDK Integration"
        SDKTools["SDK-specific Tools<br/>generateText({ tools })"]
    end
    
    ClientInstance --> AdapterFn
    SingleFunction --> AdapterFn  
    CustomFunction --> AdapterFn
    
    AdapterFn --> SDKTools
```

**Sources:** [legacy/readme.md:87-127](), [stdlib/core/package.json:33-44]()

## Available SDK Adapters

### Vercel AI SDK Adapter

The `@agentic/ai-sdk` package provides integration with the Vercel AI SDK through the `createAISDKTools` function.

| Package | Function | Target SDK |
|---------|----------|------------|
| `@agentic/ai-sdk` | `createAISDKTools()` | Vercel AI SDK |

**Key Features:**
- Transforms tools for use with `generateText()`, `streamText()`, and other AI SDK functions
- Maintains full type safety with Zod schema validation
- Supports both single and multiple tool usage

**Sources:** [stdlib/ai-sdk/package.json](), [legacy/readme.md:59-81](), [legacy/readme.md:146-148]()

### LangChain Adapter

The `@agentic/langchain` package enables integration with LangChain's TypeScript SDK.

| Package | Function | Target SDK |
|---------|----------|------------|
| `@agentic/langchain` | `createLangChainTools()` | LangChain |

**Sources:** [stdlib/langchain/package.json](), [legacy/readme.md:154-156]()

### LlamaIndex Adapter

The `@agentic/llamaindex` package provides LlamaIndex compatibility.

| Package | Function | Target SDK |
|---------|----------|------------|
| `@agentic/llamaindex` | `createLlamaIndexTools()` | LlamaIndex |

**Sources:** [stdlib/llamaindex/package.json](), [legacy/readme.md:158-160]()

### Firebase Genkit Adapter

The `@agentic/genkit` package integrates with Firebase Genkit.

| Package | Function | Target SDK |
|---------|----------|------------|
| `@agentic/genkit` | `createGenkitTools()` | Firebase Genkit |

**Sources:** [stdlib/genkit/package.json](), [legacy/readme.md:162-164]()

### Mastra Adapter

The `@agentic/mastra` package provides Mastra AI Agent framework integration.

| Package | Function | Target SDK |
|---------|----------|------------|
| `@agentic/mastra` | `createMastraTools()` | Mastra |

**Sources:** [stdlib/mastra/package.json](), [legacy/readme.md:150-152]()

## Usage Patterns

### Basic Tool Integration

All SDK adapters follow the same pattern for basic tool integration:

```typescript
// Example with Vercel AI SDK
import { WeatherClient } from '@agentic/stdlib'
import { createAISDKTools } from '@agentic/ai-sdk'

const weather = new WeatherClient()
const tools = createAISDKTools(weather)
```

**Sources:** [legacy/readme.md:59-81]()

### Multiple Tool Integration

Adapters accept multiple `AIFunctionLike` parameters using variadic arguments:

```typescript
import { SerperClient, WikipediaClient, FirecrawlClient } from '@agentic/stdlib'
import { createAIFunction } from '@agentic/core'

const tools = createAISDKTools(
  new SerperClient(),
  new WikipediaClient(), 
  firecrawl.functions.pick('firecrawl_search'),
  createAIFunction({
    name: 'custom_tool',
    // ... configuration
  })
)
```

**Sources:** [legacy/readme.md:92-122]()

### Tool Selection

Individual functions can be selected from tool clients using the `.functions.pick()` method:

```typescript
const firecrawl = new FirecrawlClient()
const searchTool = firecrawl.functions.pick('firecrawl_search')
```

**Sources:** [legacy/readme.md:107-108]()

## Integration Flow

### Tool to SDK Transformation

The following diagram shows how Agentic tools are transformed for use with specific AI SDKs:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Client as "Tool Client"
    participant Adapter as "SDK Adapter"
    participant SDK as "AI SDK"
    participant LLM as "LLM"
    
    Dev->>Client: "new WeatherClient()"
    Client->>Client: "Load @aiFunction metadata"
    Dev->>Adapter: "createAISDKTools(client)"
    Adapter->>Client: "Extract AIFunction definitions"
    Client->>Adapter: "Return function schemas + execute methods"
    Adapter->>Adapter: "Transform to SDK format"
    Adapter->>Dev: "Return SDK-compatible tools"
    Dev->>SDK: "generateText({ tools })"
    SDK->>LLM: "Send prompt with tool schemas"
    LLM->>SDK: "Return tool call"
    SDK->>Adapter: "Execute tool with parameters"
    Adapter->>Client: "Call original tool method"
    Client->>SDK: "Return tool result"
```

**Sources:** [legacy/readme.md:59-81](), [stdlib/core/package.json]()

## Package Dependencies

### Core Dependencies

All SDK adapter packages depend on `@agentic/core` for the foundational `AIFunction` system:

| Adapter Package | Core Dependencies |
|-----------------|-------------------|
| `@agentic/ai-sdk` | `@agentic/core`, `@agentic/platform-tool-client` |
| `@agentic/langchain` | `@agentic/core`, `@agentic/platform-tool-client` |
| `@agentic/llamaindex` | `@agentic/core`, `@agentic/platform-tool-client` |
| `@agentic/genkit` | `@agentic/core`, `@agentic/platform-tool-client` |
| `@agentic/mastra` | `@agentic/core`, `@agentic/platform-tool-client` |

### Peer Dependencies

Each adapter declares the target SDK as a peer dependency to avoid version conflicts:

| Adapter Package | Peer Dependency |
|-----------------|-----------------|
| `@agentic/ai-sdk` | `ai` |
| `@agentic/langchain` | `@langchain/core` |
| `@agentic/llamaindex` | `llamaindex` |
| `@agentic/genkit` | `genkit` |
| `@agentic/mastra` | `@mastra/core` |

**Sources:** [stdlib/ai-sdk/package.json:37-41](), [stdlib/langchain/package.json:37-41](), [stdlib/llamaindex/package.json:37-41](), [stdlib/genkit/package.json:37-41](), [stdlib/mastra/package.json:39-43]()

---

# Page: Agentic Platform

# Agentic Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.prettierignore](.prettierignore)
- [apps/api/package.json](apps/api/package.json)
- [apps/e2e/package.json](apps/e2e/package.json)
- [apps/gateway/package.json](apps/gateway/package.json)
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
- [package.json](package.json)
- [packages/api-client/package.json](packages/api-client/package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/lib/utils.ts](packages/cli/src/lib/utils.ts)
- [packages/emails/package.json](packages/emails/package.json)
- [packages/hono/package.json](packages/hono/package.json)
- [packages/json-schema/package.json](packages/json-schema/package.json)
- [packages/openapi-utils/package.json](packages/openapi-utils/package.json)
- [packages/platform/package.json](packages/platform/package.json)
- [packages/tool-client/package.json](packages/tool-client/package.json)
- [packages/types/package.json](packages/types/package.json)
- [packages/validators/package.json](packages/validators/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [stdlib/core/src/message.ts](stdlib/core/src/message.ts)
- [todo.md](todo.md)

</details>



The Agentic Platform is a marketplace and gateway system for publishing, monetizing, and consuming LLM tools. It enables tool publishers to deploy MCP servers or OpenAPI services as paid products that can be consumed by AI agents and LLM applications through both MCP clients and HTTP APIs.

This document covers the new marketplace platform architecture. For information about the legacy standard library of pre-built AI tools, see [Standard Library (Legacy)](#2).

## Architecture Overview

The Agentic Platform operates as a three-tier system with a Next.js frontend, Hono-based API backend, and Cloudflare Workers gateway for high-performance tool execution.

### Platform Architecture

```mermaid
graph TB
    subgraph "Frontend Layer"
        WebApp["@agentic/web<br/>Next.js Application"]
        Landing["Landing Pages"]
        Marketplace["Marketplace Browser"]
        Dashboard["User Dashboard"]
        Publishing["Publishing Interface"]
    end
    
    subgraph "API Layer"
        APIApp["@agentic/api<br/>Hono Server"]
        Auth["Authentication Middleware"]
        ProjectsAPI["Projects API (v1/projects)"]
        DeploymentsAPI["Deployments API (v1/deployments)"]
        ConsumersAPI["Consumers API (v1/consumers)"]
        StripeAPI["Stripe Integration (v1/webhooks/stripe)"]
    end
    
    subgraph "Gateway Layer"
        GatewayApp["@agentic/gateway<br/>Cloudflare Worker"]
        MCPProxy["MCP Proxy (@/{username}/{project}/mcp)"]
        HTTPProxy["HTTP Proxy (@/{username}/{project}/{tool})"]
        RateLimit["DurableObject Rate Limiter"]
        UsageTracker["Analytics Engine"]
    end
    
    subgraph "Data Layer"
        PostgresDB[("PostgreSQL<br/>Projects, Users, Deployments")]
        StripeDB[("Stripe<br/>Subscriptions, Usage")]
        CFAnalytics[("Cloudflare Analytics<br/>Request Metrics")]
    end
    
    subgraph "External Services"
        Publishers["Tool Publishers<br/>MCP Servers & OpenAPI"]
        Consumers["AI Agents<br/>MCP Clients & HTTP"]
    end
    
    WebApp --> APIApp
    APIApp --> PostgresDB
    APIApp --> StripeDB
    
    GatewayApp --> APIApp
    GatewayApp --> Publishers
    GatewayApp --> CFAnalytics
    GatewayApp --> RateLimit
    
    Consumers --> GatewayApp
    
    Landing --> WebApp
    Marketplace --> WebApp
    Dashboard --> WebApp
    Publishing --> WebApp
```

Sources: [apps/web/package.json:1-90](), [apps/api/package.json:1-68](), [apps/gateway/package.json:1-52](), [todo.md:1-138]()

### Request Lifecycle

```mermaid
sequenceDiagram
    participant Consumer as "AI Agent/LLM App"
    participant Gateway as "gateway.agentic.so"
    participant API as "api.agentic.so"
    participant Publisher as "Origin Tool Server"
    participant Stripe as "Stripe API"
    participant DB as "PostgreSQL"
    
    Note over Consumer, DB: Tool Consumption Flow
    Consumer->>Gateway: "POST /@username/project/tool-name<br/>Authorization: Bearer api_key"
    Gateway->>API: "Validate consumer & get config"
    API->>DB: "Query consumer, project, deployment"
    DB-->>API: "Consumer config & rate limits"
    API-->>Gateway: "Validation response"
    
    Gateway->>Gateway: "Check rate limits (DurableObject)"
    Gateway->>Gateway: "Check cache (EdgeCache)"
    
    alt Cache Miss
        Gateway->>Publisher: "Forward tool call"
        Publisher-->>Gateway: "Tool response"
        Gateway->>Gateway: "Cache response"
    end
    
    Gateway->>Stripe: "Record usage event"
    Gateway->>Gateway: "Analytics Engine tracking"
    Gateway-->>Consumer: "Tool response + _meta"
```

Sources: [todo.md:3-4](), [apps/gateway/package.json:27-44]()

## Core Components

### Web Application (`apps/web`)

The Next.js frontend provides the user interface for the marketplace, including tool discovery, project management, and publishing workflows.

**Key Routes:**
- `/` - Landing page describing platform as "The App Store for LLM Tools"
- `/marketplace` - Public tool discovery interface  
- `/publishing` - Publisher onboarding and documentation
- `/dashboard` - User project management
- `/[username]/[projectSlug]` - Public project pages

**Technology Stack:**
- Next.js 15 with React 19
- TailwindCSS for styling
- Radix UI components
- TanStack Query for data fetching
- Stripe integration for billing UI

Sources: [apps/web/src/app/page.tsx:1-140](), [apps/web/src/app/publishing/page.tsx:1-118](), [apps/web/package.json:23-76]()

### API Server (`apps/api`)

The Hono-based backend provides REST APIs for project management, user authentication, and integration with external services.

**Core API Endpoints:**
- `POST /v1/auth/*` - Authentication endpoints
- `GET|POST /v1/projects` - Project CRUD operations
- `GET|POST /v1/deployments` - Deployment management
- `GET|POST /v1/consumers` - Consumer API key management
- `POST /v1/webhooks/stripe` - Stripe webhook handling

**Key Features:**
- GitHub OAuth integration
- PostgreSQL with Drizzle ORM
- Stripe billing automation
- File upload to S3
- Email notifications via Resend

Sources: [apps/api/package.json:31-61](), [todo.md:19-26]()

### Gateway Service (`apps/gateway`) 

The Cloudflare Workers-based gateway handles high-performance tool execution with built-in caching, rate limiting, and usage tracking.

**Gateway Endpoints:**
- `GET|POST /@{username}/{project}/mcp` - MCP server proxy
- `GET|POST /@{username}/{project}/{tool}` - HTTP tool proxy

**Core Capabilities:**
- Durable Objects for stateful rate limiting
- Edge caching with cache-control headers
- Usage tracking via Analytics Engine
- Request/response transformation for MCP compatibility
- Stripe usage reporting

Sources: [apps/gateway/package.json:27-44](), [todo.md:3-4](), [todo.md:58-73]()

### CLI Tool (`packages/cli`)

The `@agentic/cli` package provides commands for tool publishers to deploy and manage their products.

**Core Commands:**
- `agentic login` - Authenticate with platform
- `agentic deploy` - Deploy MCP server or OpenAPI service
- `agentic publish` - Make deployment publicly available
- `agentic rollback` - Revert to previous deployment

Sources: [packages/cli/package.json:1-55]()

## Data Architecture

### Database Schema

```mermaid
erDiagram
    User {
        string id PK
        string email
        string name
        string avatarUrl
        timestamp createdAt
        timestamp updatedAt
    }
    
    Project {
        string id PK
        string userId FK
        string slug
        string name
        string description
        boolean private
        timestamp createdAt
        timestamp updatedAt
    }
    
    Deployment {
        string id PK
        string projectId FK
        string version
        string status
        json config
        json tools
        timestamp createdAt
    }
    
    Consumer {
        string id PK
        string projectId FK
        string apiKey
        string stripeCustomerId
        json rateLimit
        timestamp createdAt
    }
    
    User ||--o{ Project : owns
    Project ||--o{ Deployment : has
    Project ||--o{ Consumer : serves
```

**Key Tables:**
- `users` - Platform user accounts with GitHub OAuth
- `projects` - Tool collections with versioning
- `deployments` - Immutable deployment artifacts 
- `consumers` - API key holders with billing profiles

Sources: [todo.md:92-96](), [packages/types/package.json:23-25]()

### Configuration Schema

Projects are configured via `agentic.config.ts` files that define tool specifications, pricing, and deployment settings.

**Core Configuration Types:**
- `ProjectConfig` - Root configuration object
- `ToolConfig` - Individual tool definitions
- `PricingConfig` - Stripe pricing integration
- `AuthConfig` - Authentication requirements
- `RateLimitConfig` - Rate limiting policies

Sources: [packages/platform/package.json:29-37](), [packages/types/package.json:32-38]()

## Integration Points

### MCP Protocol Support

The platform implements the Model Context Protocol (MCP) specification for tool discovery and execution.

**MCP Features:**
- Server discovery via `list_tools`
- Tool schema validation
- Resource and prompt support
- Transport over HTTP with SSE fallbacks

**Gateway MCP Endpoints:**
- `GET /@{username}/{project}/mcp` - MCP server discovery
- `POST /@{username}/{project}/mcp` - MCP RPC calls

Sources: [apps/gateway/package.json:35](), [todo.md:71-88]()

### Stripe Billing Integration

Usage-based billing is implemented through Stripe's metered billing APIs.

**Billing Features:**
- Automatic usage tracking per tool call
- Flexible pricing models (per-call, per-token, custom metrics)
- Subscription management
- Webhook-based event processing

**Stripe Integration Points:**
- `apps/api` - Webhook handling and customer management
- `apps/gateway` - Usage event reporting
- `apps/web` - Billing UI and subscription flows

Sources: [todo.md:33-50](), [apps/api/package.json:59](), [apps/web/package.json:72]()

### OpenAPI Service Support

The platform can proxy existing OpenAPI services as MCP tools through automatic schema conversion.

**OpenAPI Features:**
- Automatic tool generation from OpenAPI specs
- Request/response transformation
- Authentication passthrough
- Schema validation

Sources: [packages/openapi-utils/package.json:1-59](), [todo.md:69-70]()

This architecture enables the platform to serve as a production-ready marketplace for LLM tools while maintaining compatibility with both legacy HTTP APIs and modern MCP clients.

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.prettierignore](.prettierignore)
- [apps/api/package.json](apps/api/package.json)
- [apps/e2e/package.json](apps/e2e/package.json)
- [apps/gateway/package.json](apps/gateway/package.json)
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
- [package.json](package.json)
- [packages/api-client/package.json](packages/api-client/package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/lib/utils.ts](packages/cli/src/lib/utils.ts)
- [packages/emails/package.json](packages/emails/package.json)
- [packages/hono/package.json](packages/hono/package.json)
- [packages/json-schema/package.json](packages/json-schema/package.json)
- [packages/openapi-utils/package.json](packages/openapi-utils/package.json)
- [packages/platform/package.json](packages/platform/package.json)
- [packages/tool-client/package.json](packages/tool-client/package.json)
- [packages/types/package.json](packages/types/package.json)
- [packages/validators/package.json](packages/validators/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [stdlib/core/src/message.ts](stdlib/core/src/message.ts)
- [todo.md](todo.md)

</details>



This document describes the high-level architecture of the Agentic platform, including the web application, API backend, and MCP gateway. This covers the new marketplace platform for publishing and consuming LLM tools.

For information about the legacy @agentic/stdlib system with 40+ pre-built tools, see [Standard Library (Legacy)](#2). For details about the CLI tool and deployment process, see [Publishing Tools](#4).

## System Overview

The Agentic platform operates as a three-tier architecture with a Next.js frontend, Hono-based API backend, and Cloudflare Workers gateway. The system enables publishers to deploy MCP servers and OpenAPI services as paid products, while consumers access these tools through multiple interfaces.

### High-Level System Architecture

```mermaid
graph TB
    subgraph "Frontend Layer"
        NextJS["Next.js Web App<br/>(apps/web)"]
        LandingPage["Landing Page"]
        Marketplace["Marketplace"]
        Dashboard["User Dashboard"]
        Publishing["Publishing Pages"]
    end
    
    subgraph "API Layer"
        HonoAPI["Hono API Server<br/>(apps/api)"]
        APIRoutes["API Routes<br/>(/v1/*)"]
        AuthMiddleware["Auth Middleware"]
        DatabaseLayer["Database Layer<br/>(Drizzle ORM)"]
    end
    
    subgraph "Gateway Layer"
        CFWorkers["Cloudflare Workers<br/>(apps/gateway)"]
        MCPGateway["MCP Gateway<br/>(/worker.ts)"]
        RateLimiter["Rate Limiter<br/>(Durable Objects)"]
        EdgeCache["Edge Cache"]
    end
    
    subgraph "Data Layer"
        PostgresDB["PostgreSQL Database"]
        StripeAPI["Stripe API"]
        GitHubAPI["GitHub API"]
    end
    
    subgraph "External Services"
        MCPServers["MCP Servers<br/>(Origin Tools)"]
        OpenAPIServices["OpenAPI Services<br/>(Origin APIs)"]
    end
    
    NextJS --> HonoAPI
    HonoAPI --> DatabaseLayer
    DatabaseLayer --> PostgresDB
    HonoAPI --> StripeAPI
    HonoAPI --> GitHubAPI
    
    CFWorkers --> HonoAPI
    CFWorkers --> MCPServers
    CFWorkers --> OpenAPIServices
    
    LandingPage -.-> NextJS
    Marketplace -.-> NextJS
    Dashboard -.-> NextJS
    Publishing -.-> NextJS
    
    APIRoutes -.-> HonoAPI
    AuthMiddleware -.-> HonoAPI
    MCPGateway -.-> CFWorkers
    RateLimiter -.-> CFWorkers
    EdgeCache -.-> CFWorkers
```

Sources: [apps/web/package.json:1-90](), [apps/api/package.json:1-68](), [apps/gateway/package.json:1-52](), [pnpm-workspace.yaml:1-204]()

## Application Layer

The frontend is built using Next.js 15 and serves multiple user interfaces for different personas in the ecosystem.

### Web Application Components

```mermaid
graph TB
    subgraph "Next.js Application (apps/web)"
        AppRouter["App Router<br/>(src/app/)"]
        HomePage["page.tsx<br/>(Landing Page)"]
        MarketplacePage["marketplace/page.tsx"]
        PublishingPage["publishing/page.tsx"]
        AboutPage["about/page.tsx"]
        
        subgraph "Components"
            SupplySideCTA["SupplySideCTA<br/>(supply-side-cta.tsx)"]
            DemandSideCTA["DemandSideCTA<br/>(demand-side-cta.tsx)"]
            MCPGatewayFeatures["MCPGatewayFeatures<br/>(mcp-gateway-features.tsx)"]
            DotsSection["DotsSection<br/>(dots-section.tsx)"]
        end
        
        subgraph "Platform Packages"
            PlatformTypes["@agentic/platform-types"]
            PlatformAPIClient["@agentic/platform-api-client"]
            PlatformCore["@agentic/platform-core"]
        end
    end
    
    AppRouter --> HomePage
    AppRouter --> MarketplacePage
    AppRouter --> PublishingPage
    AppRouter --> AboutPage
    
    HomePage --> SupplySideCTA
    HomePage --> DemandSideCTA
    PublishingPage --> MCPGatewayFeatures
    HomePage --> DotsSection
    
    HomePage --> PlatformAPIClient
    MarketplacePage --> PlatformTypes
```

The web application serves as the primary interface for both tool publishers and consumers. Key pages include:

- **Landing Page** (`apps/web/src/app/page.tsx`): Main entry point describing the platform as "The App Store for LLM Tools"
- **Publishing Page** (`apps/web/src/app/publishing/page.tsx`): Information for publishers about deploying MCP products
- **Marketplace**: Discovery interface for available tools
- **User Dashboard**: Project management for authenticated users

Sources: [apps/web/src/app/page.tsx:1-139](), [apps/web/src/app/publishing/page.tsx:1-117](), [apps/web/src/app/about/page.tsx:1-189](), [apps/web/package.json:23-76]()

## API Layer

The backend API is built using Hono framework and provides RESTful endpoints for platform operations.

### API Service Architecture

```mermaid
graph TB
    subgraph "Hono API Server (apps/api)"
        ServerEntry["server.ts<br/>(Entry Point)"]
        
        subgraph "Platform Packages"
            PlatformHono["@agentic/platform-hono<br/>(Hono utilities)"]
            PlatformCore["@agentic/platform-core<br/>(Core logic)"]
            PlatformEmails["@agentic/platform-emails<br/>(Email templates)"]
            PlatformValidators["@agentic/platform-validators<br/>(Validation)"]
        end
        
        subgraph "External Dependencies"
            DrizzleORM["@fisch0920/drizzle-orm<br/>(Database ORM)"]
            ZodOpenAPI["@hono/zod-openapi<br/>(API schemas)"]
            StripeSDK["stripe<br/>(Payment processing)"]
            NodeServer["@hono/node-server<br/>(HTTP server)"]
        end
        
        subgraph "Database Operations"
            UserOps["User Operations"]
            ProjectOps["Project Operations"]
            DeploymentOps["Deployment Operations"]
            ConsumerOps["Consumer Operations"]
        end
    end
    
    ServerEntry --> PlatformHono
    PlatformHono --> PlatformCore
    ServerEntry --> PlatformEmails
    ServerEntry --> DrizzleORM
    ServerEntry --> ZodOpenAPI
    ServerEntry --> StripeSDK
    ServerEntry --> NodeServer
    
    DrizzleORM --> UserOps
    DrizzleORM --> ProjectOps
    DrizzleORM --> DeploymentOps
    DrizzleORM --> ConsumerOps
```

The API layer handles:

- **Authentication**: User sessions, GitHub OAuth integration
- **Project Management**: CRUD operations for user projects and deployments
- **Billing Integration**: Stripe webhook handling and subscription management
- **Deployment Operations**: Managing MCP server and OpenAPI service deployments

Key technologies:
- **Hono Framework**: Lightweight web framework for TypeScript
- **Drizzle ORM**: Type-safe database operations with PostgreSQL
- **Zod + OpenAPI**: Schema validation and API documentation
- **Stripe SDK**: Payment processing and usage-based billing

Sources: [apps/api/package.json:31-61](), [packages/hono/package.json:25-33](), [packages/api-client/package.json:28-34]()

## Gateway Layer

The MCP Gateway runs on Cloudflare Workers and provides the high-performance edge layer for tool execution.

### Gateway Service Components

```mermaid
graph TB
    subgraph "Cloudflare Workers (apps/gateway)"
        WorkerEntry["worker.ts<br/>(Entry Point)"]
        
        subgraph "Core Services"
            MCPGateway["MCP Gateway<br/>(MCP protocol handler)"]
            HTTPGateway["HTTP Gateway<br/>(REST API handler)"]
            AuthValidator["Auth Validator<br/>(API key validation)"]
            UsageTracker["Usage Tracker<br/>(Analytics Engine)"]
        end
        
        subgraph "Edge Infrastructure"
            DurableObjects["Durable Objects<br/>(Rate Limiting)"]
            EdgeCache["Edge Cache<br/>(Response caching)"]
            KVStore["KV Store<br/>(Configuration cache)"]
        end
        
        subgraph "Platform Dependencies"
            PlatformAPIClient["@agentic/platform-api-client"]
            PlatformValidators["@agentic/platform-validators"]
            MCPProtocol["@modelcontextprotocol/sdk"]
            JSONSchema["@agentic/json-schema"]
        end
        
        subgraph "Origin Services"
            MCPServers["MCP Servers<br/>(Publisher tools)"]
            OpenAPIServices["OpenAPI Services<br/>(REST APIs)"]
        end
    end
    
    WorkerEntry --> MCPGateway
    WorkerEntry --> HTTPGateway
    WorkerEntry --> AuthValidator
    WorkerEntry --> UsageTracker
    
    MCPGateway --> DurableObjects
    HTTPGateway --> EdgeCache
    AuthValidator --> KVStore
    
    WorkerEntry --> PlatformAPIClient
    WorkerEntry --> PlatformValidators
    MCPGateway --> MCPProtocol
    HTTPGateway --> JSONSchema
    
    MCPGateway --> MCPServers
    HTTPGateway --> OpenAPIServices
```

The gateway provides:

- **Dual Protocol Support**: Both MCP and HTTP interfaces for all tools
- **Rate Limiting**: Durable Objects-based rate limiting with global consistency
- **Edge Caching**: Cloudflare's global cache for improved performance
- **Usage Tracking**: Real-time analytics for billing and monitoring
- **API Key Authentication**: Secure access control for consumers

Gateway URLs follow the pattern:
- **MCP**: `https://gateway.agentic.so/@{username}/{project-slug}/mcp`
- **HTTP**: `https://gateway.agentic.so/@{username}/{project-slug}/{tool-name}`

Sources: [apps/gateway/package.json:27-44](), [todo.md:1-5](), [packages/json-schema/package.json:1-61]()

## Data Layer

The platform uses PostgreSQL as the primary database with additional data services for specialized functionality.

### Database and External Services

```mermaid
graph TB
    subgraph "Primary Database"
        PostgresDB["PostgreSQL<br/>(Primary data store)"]
        
        subgraph "Core Tables"
            UsersTable["users<br/>(User accounts)"]
            ProjectsTable["projects<br/>(Publisher projects)"]
            DeploymentsTable["deployments<br/>(Tool deployments)"]
            ConsumersTable["consumers<br/>(API consumers)"]
        end
    end
    
    subgraph "External Data Services"
        StripeAPI["Stripe API<br/>(Billing data)"]
        GitHubAPI["GitHub API<br/>(OAuth & repositories)"]
        CloudflareAnalytics["Cloudflare Analytics<br/>(Usage metrics)"]
    end
    
    subgraph "Database Layer"
        DrizzleORM["Drizzle ORM<br/>(@fisch0920/drizzle-orm)"]
        DrizzleZod["Drizzle Zod<br/>(@fisch0920/drizzle-zod)"]
        DrizzleKit["drizzle-kit<br/>(Migrations)"]
    end
    
    PostgresDB --> UsersTable
    PostgresDB --> ProjectsTable
    PostgresDB --> DeploymentsTable
    PostgresDB --> ConsumersTable
    
    DrizzleORM --> PostgresDB
    DrizzleZod --> DrizzleORM
    DrizzleKit --> PostgresDB
```

Data architecture includes:

- **PostgreSQL**: Primary relational database for core platform data
- **Drizzle ORM**: Type-safe database operations with automatic migrations
- **Stripe**: External service for subscription and usage-based billing data
- **GitHub API**: OAuth authentication and repository access
- **Cloudflare Analytics**: Real-time usage metrics and performance data

The database schema supports multi-tenant architecture with proper isolation between users, projects, and consumers.

Sources: [apps/api/package.json:42-43](), [apps/api/package.json:64-66](), [apps/api/src/server.ts:24-25]()

## Request Flow Architecture

The platform handles two primary request flows: tool consumption and management operations.

### Tool Consumption Flow

```mermaid
sequenceDiagram
    participant Consumer as "AI Agent/LLM App"
    participant Gateway as "MCP Gateway<br/>(Cloudflare Workers)"
    participant API as "Hono API<br/>(Backend)"
    participant Origin as "Origin Tool<br/>(MCP/OpenAPI)"
    participant Stripe as "Stripe API"
    
    Consumer->>Gateway: "Tool call with API key"
    Gateway->>API: "Validate consumer & get config"
    API-->>Gateway: "Consumer config & rate limits"
    Gateway->>Gateway: "Apply rate limits & caching"
    Gateway->>Origin: "Forward to origin tool"
    Origin-->>Gateway: "Tool response"
    Gateway->>Stripe: "Record usage for billing"
    Gateway-->>Consumer: "Response with metadata"
```

### Management Operations Flow

```mermaid
sequenceDiagram
    participant Publisher as "Tool Publisher"
    participant WebApp as "Next.js App"
    participant API as "Hono API"
    participant Database as "PostgreSQL"
    participant GitHub as "GitHub API"
    
    Publisher->>WebApp: "Access dashboard"
    WebApp->>API: "Authentication request"
    API->>GitHub: "OAuth validation"
    GitHub-->>API: "User profile"
    API-->>WebApp: "Authenticated session"
    WebApp->>API: "Project operations"
    API->>Database: "CRUD operations"
    Database-->>API: "Data response"
    API-->>WebApp: "API response"
```

The architecture supports both real-time tool execution through the gateway and traditional web application interactions through the API layer. The gateway operates independently for high performance while coordinating with the API for configuration and billing.

Sources: [todo.md:21-36](), [apps/web/src/components/supply-side-cta.tsx:24-39](), [apps/web/src/components/demand-side-cta.tsx:6-22]()

---

# Page: Gateway Service

# Gateway Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/lib/external/sentry.ts](apps/api/src/lib/external/sentry.ts)
- [apps/gateway/src/app.ts](apps/gateway/src/app.ts)
- [apps/gateway/src/lib/agentic-client.ts](apps/gateway/src/lib/agentic-client.ts)
- [apps/gateway/src/lib/durable-mcp-server.ts](apps/gateway/src/lib/durable-mcp-server.ts)
- [apps/gateway/src/lib/get-tool.ts](apps/gateway/src/lib/get-tool.ts)
- [apps/gateway/src/lib/record-tool-call-usage.ts](apps/gateway/src/lib/record-tool-call-usage.ts)
- [apps/gateway/src/lib/resolve-edge-request.ts](apps/gateway/src/lib/resolve-edge-request.ts)
- [apps/gateway/src/lib/resolve-http-edge-request.ts](apps/gateway/src/lib/resolve-http-edge-request.ts)
- [apps/gateway/src/lib/resolve-mcp-edge-request.ts](apps/gateway/src/lib/resolve-mcp-edge-request.ts)
- [apps/gateway/src/lib/types.ts](apps/gateway/src/lib/types.ts)
- [apps/gateway/src/worker.ts](apps/gateway/src/worker.ts)
- [apps/gateway/wrangler.jsonc](apps/gateway/wrangler.jsonc)
- [apps/web/src/app/about/page.tsx](apps/web/src/app/about/page.tsx)
- [apps/web/src/app/page.tsx](apps/web/src/app/page.tsx)
- [apps/web/src/app/publishing/page.tsx](apps/web/src/app/publishing/page.tsx)
- [apps/web/src/components/demand-side-cta.tsx](apps/web/src/components/demand-side-cta.tsx)
- [apps/web/src/components/dots-section.tsx](apps/web/src/components/dots-section.tsx)
- [apps/web/src/components/mcp-gateway-features.tsx](apps/web/src/components/mcp-gateway-features.tsx)
- [apps/web/src/components/supply-side-cta.tsx](apps/web/src/components/supply-side-cta.tsx)
- [apps/web/src/lib/config.ts](apps/web/src/lib/config.ts)
- [readme.md](readme.md)
- [todo.md](todo.md)

</details>



The Gateway Service is the core infrastructure component of the Agentic Platform that provides a high-performance, production-ready MCP (Model Context Protocol) gateway built on Cloudflare Workers. It serves as the primary entry point for all tool consumption, handling both HTTP API calls and MCP protocol requests while providing authentication, rate limiting, caching, and usage tracking functionality.

This document covers the technical architecture, request handling flow, and key components of the gateway service. For information about the overall platform architecture, see [Architecture](#3.1). For details about publishing tools that the gateway serves, see [Publishing Tools](#4).

## Architecture Overview

The Gateway Service is deployed as a Cloudflare Worker with three types of Durable Objects for stateful operations. It acts as a reverse proxy that authenticates consumers, applies rate limits and caching policies, routes requests to origin tool implementations, and records usage data for billing.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Cloudflare Edge Network"
        Worker["Gateway Worker<br/>(apps/gateway/src/worker.ts)"]
        
        subgraph "Durable Objects"
            DurableMcpServer["DurableMcpServer<br/>(DO_MCP_SERVER)"]
            DurableMcpClient["DurableMcpClient<br/>(DO_MCP_CLIENT)"]
            DurableRateLimiter["DurableRateLimiter<br/>(DO_RATE_LIMITER)"]
        end
        
        EdgeCache["Cloudflare Cache<br/>(caches.default)"]
        AnalyticsEngine["Analytics Engine<br/>(AE_USAGE_DATASET)"]
    end
    
    subgraph "External Systems"
        AgenticAPI["Agentic API<br/>(AGENTIC_API_BASE_URL)"]
        OriginMCP["Origin MCP Servers"]
        OriginHTTP["Origin HTTP APIs"]
        Stripe["Stripe Billing"]
    end
    
    subgraph "Consumers"
        MCPClients["MCP Clients<br/>(Claude, Cursor, etc.)"]
        HTTPClients["HTTP Clients<br/>(AI SDKs, cURL, etc.)"]
    end
    
    MCPClients --> Worker
    HTTPClients --> Worker
    
    Worker --> DurableMcpServer
    Worker --> DurableRateLimiter
    Worker --> EdgeCache
    Worker --> AgenticAPI
    
    DurableMcpServer --> DurableMcpClient
    DurableMcpClient --> OriginMCP
    Worker --> OriginHTTP
    
    Worker --> AnalyticsEngine
    Worker --> Stripe
```

Sources: [apps/gateway/src/worker.ts:1-51](), [apps/gateway/wrangler.jsonc:30-44](), [apps/gateway/src/app.ts:1-176]()

### Request Flow Architecture

```mermaid
sequenceDiagram
    participant Client as "Consumer Client"
    participant Worker as "Gateway Worker<br/>(app.ts)"
    participant Resolver as "resolveEdgeRequest"
    participant MCP as "DurableMcpServer"
    participant HTTP as "HTTP Handler"
    participant Origin as "Origin Server"
    participant Usage as "recordToolCallUsage"
    
    Client->>Worker: "Request (HTTP/MCP)"
    Worker->>Resolver: "resolveEdgeRequest(ctx)"
    Resolver->>Worker: "ResolvedEdgeRequest"
    
    alt MCP Request
        Worker->>MCP: "DurableMcpServer.serve()"
        MCP->>Origin: "Tool call via MCP client"
        Origin->>MCP: "Tool response"
        MCP->>Usage: "recordToolCallUsage()"
        MCP->>Worker: "MCP response"
    else HTTP Request
        Worker->>HTTP: "resolveHttpEdgeRequest()"
        HTTP->>Origin: "HTTP request"
        Origin->>HTTP: "HTTP response"
        HTTP->>Usage: "recordToolCallUsage()"
        HTTP->>Worker: "HTTP response"
    end
    
    Worker->>Client: "Response with metadata"
```

Sources: [apps/gateway/src/app.ts:55-140](), [apps/gateway/src/lib/resolve-edge-request.ts:13-40](), [apps/gateway/src/lib/durable-mcp-server.ts:82-154]()

## Core Components

### Gateway Worker

The main worker entry point handles all incoming requests and routes them based on the request type (MCP vs HTTP). It provides common middleware for CORS, error handling, and response processing.

| Component | Purpose | Key Functions |
|-----------|---------|---------------|
| `worker.ts` | Main Cloudflare Worker entrypoint | `fetch()`, Sentry integration |
| `app.ts` | Hono application with request routing | `app.all()`, request resolution |
| Request resolvers | Parse and validate incoming requests | `resolveEdgeRequest()`, `resolveHttpEdgeRequest()` |

The worker uses a single catch-all route that dynamically determines the request type based on the URL path:

```
https://gateway.agentic.so/@{username}/{project-slug}/mcp       // MCP endpoint
https://gateway.agentic.so/@{username}/{project-slug}/{tool}    // HTTP endpoint
```

Sources: [apps/gateway/src/worker.ts:11-50](), [apps/gateway/src/app.ts:27-176](), [todo.md:1-5]()

### Durable Objects

The gateway uses three types of Durable Objects for stateful operations:

#### DurableMcpServer

Handles MCP protocol requests by implementing the MCP server specification. Each instance maintains a session with MCP clients and routes tool calls to origin servers.

```mermaid
graph TB
    subgraph "DurableMcpServer Instance"
        Server["MCP Server<br/>(@modelcontextprotocol/sdk)"]
        ListTools["ListToolsRequestSchema<br/>Handler"]
        CallTool["CallToolRequestSchema<br/>Handler"]
    end
    
    subgraph "Request Processing"
        ResolveOrigin["resolveOriginToolCall"]
        Transform["transformHttpResponseToMcpToolCallResponse"]
        RecordUsage["recordToolCallUsage"]
    end
    
    MCPClient["MCP Client"] --> Server
    Server --> ListTools
    Server --> CallTool
    CallTool --> ResolveOrigin
    ResolveOrigin --> Transform
    Transform --> RecordUsage
    RecordUsage --> MCPClient
```

Sources: [apps/gateway/src/lib/durable-mcp-server.ts:23-165](), [apps/gateway/wrangler.jsonc:37-39]()

#### DurableRateLimiter

Implements distributed rate limiting using the token bucket algorithm. Each rate limiter instance is identified by a combination of consumer ID, deployment ID, and rate limit configuration.

#### DurableMcpClient

Manages persistent connections to origin MCP servers, handling connection lifecycle and request forwarding.

Sources: [apps/gateway/src/worker.ts:7-10](), [apps/gateway/wrangler.jsonc:32-43]()

### Request Resolution Pipeline

The gateway processes requests through a multi-stage resolution pipeline:

#### Stage 1: Edge Request Resolution

```mermaid
graph LR
    URL["Request URL"] --> Parse["parseToolIdentifier"]
    Parse --> Mode["Determine Mode<br/>(MCP vs HTTP)"]
    Mode --> Deployment["getAdminDeployment"]
    Deployment --> Result["ResolvedEdgeRequest"]
```

The `resolveEdgeRequest` function parses the incoming URL to extract:
- Deployment identifier (`@username/project-slug`)
- Tool name (or `mcp` for MCP requests)
- Request mode determination

Sources: [apps/gateway/src/lib/resolve-edge-request.ts:17-40]()

#### Stage 2: Consumer Resolution

```mermaid
graph LR
    APIKey["API Key<br/>(Header/Query)"] --> Consumer["getAdminConsumer"]
    Consumer --> Subscription["Validate Subscription"]
    Subscription --> Plan["Find Pricing Plan"]
    Plan --> Result["Consumer + PricingPlan"]
```

Both HTTP and MCP requests go through consumer resolution to:
- Authenticate API keys
- Validate active subscriptions
- Match consumers to appropriate pricing plans
- Set up session tracking

Sources: [apps/gateway/src/lib/resolve-edge-request.ts:45-96](), [apps/gateway/src/lib/resolve-http-edge-request.ts:54-68](), [apps/gateway/src/lib/resolve-mcp-edge-request.ts:23-28]()

#### Stage 3: Tool Call Resolution

For HTTP requests, additional resolution extracts tool call arguments from the request body and applies tool-specific configuration.

Sources: [apps/gateway/src/lib/resolve-http-edge-request.ts:17-82]()

## Request Handling Modes

### HTTP Mode

HTTP requests follow a simpler request-response pattern:

1. Parse tool arguments from request body
2. Apply rate limiting and caching policies  
3. Forward request to origin HTTP API
4. Transform response and add metadata headers
5. Record usage for billing

Key functions: `resolveHttpEdgeRequest()`, `resolveOriginToolCall()`, `createHttpResponseFromMcpToolCallResponse()`

Sources: [apps/gateway/src/app.ts:84-126](), [apps/gateway/src/lib/resolve-http-edge-request.ts:17-82]()

### MCP Mode

MCP requests are handled by Durable Objects that maintain persistent sessions:

1. Delegate to `DurableMcpServer` via `serve()` method
2. Initialize MCP server with deployment tools
3. Handle `list_tools` and `call_tool` requests
4. Maintain session state across multiple tool calls
5. Apply pricing plan tool filtering

The MCP server dynamically filters available tools based on the consumer's pricing plan and tool-specific enablement settings.

Sources: [apps/gateway/src/app.ts:72-82](), [apps/gateway/src/lib/durable-mcp-server.ts:42-80]()

## Infrastructure Integration

### Cloudflare Services

| Service | Usage | Configuration |
|---------|-------|---------------|
| Workers | Main application runtime | `wrangler.jsonc` |
| Durable Objects | Stateful operations | 3 DO classes with SQLite storage |
| Analytics Engine | Usage tracking | `AE_USAGE_DATASET` binding |
| Cache API | Response caching | `caches.default` |
| KV | Future: Configuration storage | Not yet implemented |

Sources: [apps/gateway/wrangler.jsonc:1-89]()

### Backend API Integration

The gateway integrates with the Agentic API for:
- Deployment configuration retrieval
- Consumer authentication and validation
- Usage activation and billing events

The `AgenticApiClient` includes built-in caching using Cloudflare's Cache API to minimize backend API calls.

Sources: [apps/gateway/src/lib/agentic-client.ts:8-64]()

### Usage Tracking and Billing

All tool calls are recorded to Cloudflare Analytics Engine with detailed metrics:

```mermaid
graph LR
    ToolCall["Tool Call"] --> Metrics["Extract Metrics"]
    Metrics --> AE["Analytics Engine<br/>(writeDataPoint)"]
    Metrics --> Stripe["Stripe Billing<br/>(meterEvents.create)"]
    
    subgraph "Tracked Metrics"
        Blobs["String Dimensions<br/>Project ID, Tool Name, etc."]
        Doubles["Numeric Values<br/>Response Time, Bandwidth, etc."]
    end
    
    Metrics --> Blobs
    Metrics --> Doubles
```

The `recordToolCallUsage` function tracks:
- Request/response bandwidth
- Origin response time  
- Cache hit/miss status
- Rate limit results
- Consumer and pricing plan information

Sources: [apps/gateway/src/lib/record-tool-call-usage.ts:33-208]()

## Configuration and Deployment

### Environment Configuration

The gateway requires several environment variables and bindings:

| Variable | Purpose | Required |
|----------|---------|----------|
| `AGENTIC_API_BASE_URL` | Backend API endpoint | Yes |
| `AGENTIC_API_KEY` | Backend API authentication | Yes |
| `ENVIRONMENT` | Runtime environment | Yes |
| `SENTRY_DSN` | Error tracking | Optional |

Sources: [apps/gateway/wrangler.jsonc:26-29](), [apps/gateway/wrangler.jsonc:60-63]()

### Production Deployment

The production deployment uses custom domains and is configured for the `gateway.agentic.so` domain with full Cloudflare edge network distribution.

Sources: [apps/gateway/wrangler.jsonc:53-87]()

## Error Handling and Observability

The gateway includes comprehensive error handling and observability:

- **Sentry Integration**: Automatic error capture and performance monitoring
- **Structured Logging**: Request tracing with correlation IDs
- **Rate Limit Headers**: Standard HTTP rate limit headers on responses
- **Cache Status**: Cache hit/miss information in response headers
- **Origin Timing**: Response time from origin servers

All errors are transformed into appropriate HTTP status codes or MCP error responses depending on the request mode.

Sources: [apps/gateway/src/worker.ts:12-19](), [apps/gateway/src/app.ts:142-175](), [apps/gateway/src/lib/durable-mcp-server.ts:115-123]()

---

# Page: Database Schema

# Database Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/db/index.ts](apps/api/src/db/index.ts)
- [apps/api/src/db/schema/consumer.ts](apps/api/src/db/schema/consumer.ts)
- [apps/api/src/db/schema/deployment.ts](apps/api/src/db/schema/deployment.ts)
- [apps/api/src/db/schema/index.ts](apps/api/src/db/schema/index.ts)
- [apps/api/src/db/schema/log-entry.ts](apps/api/src/db/schema/log-entry.ts)
- [apps/api/src/db/schema/project.ts](apps/api/src/db/schema/project.ts)
- [apps/api/src/db/schema/team-member.ts](apps/api/src/db/schema/team-member.ts)
- [apps/api/src/db/schema/team.ts](apps/api/src/db/schema/team.ts)
- [apps/api/src/db/schema/user.ts](apps/api/src/db/schema/user.ts)
- [apps/api/src/db/types.test.ts](apps/api/src/db/types.test.ts)
- [apps/api/src/db/types.ts](apps/api/src/db/types.ts)
- [apps/api/src/lib/middleware/authenticate.ts](apps/api/src/lib/middleware/authenticate.ts)
- [apps/api/src/lib/middleware/team.ts](apps/api/src/lib/middleware/team.ts)
- [apps/api/src/lib/types.ts](apps/api/src/lib/types.ts)
- [apps/api/src/server.ts](apps/api/src/server.ts)

</details>



This document covers the PostgreSQL database schema for the Agentic platform, including all tables, relationships, and technical implementation details. The schema supports the platform's core functionality of publishing, discovering, and consuming AI tools through projects and deployments.

For API endpoint documentation that uses these schemas, see [API Reference](#3.4). For architectural context of how the database fits into the broader system, see [Architecture](#3.1).

## Architecture Overview

The Agentic platform uses PostgreSQL with Drizzle ORM for type-safe database operations. The schema is designed around a hierarchical model where users and teams publish projects containing immutable deployments, with consumers subscribing to specific deployments for billing and usage tracking.

**Database Schema Organization**
```mermaid
graph TB
    subgraph "Identity & Access"
        users["users"]
        teams["teams"] 
        team_members["team_members"]
    end
    
    subgraph "Content & Publishing"
        projects["projects"]
        deployments["deployments"]
    end
    
    subgraph "Billing & Usage"
        consumers["consumers"]
        log_entries["log_entries"]
    end
    
    users --> projects
    teams --> projects
    users --> team_members
    teams --> team_members
    projects --> deployments
    deployments --> consumers
    users --> consumers
```

Sources: [apps/api/src/db/schema/project.ts:65-182](), [apps/api/src/db/schema/deployment.ts:59-130](), [apps/api/src/db/schema/consumer.ts:51-126](), [apps/api/src/db/schema/user.ts:22-49](), [apps/api/src/db/schema/team.ts:23-40]()

## Core Database Tables

### Users Table

The `users` table stores individual user accounts with authentication and profile information.

| Field | Type | Description |
|-------|------|-------------|
| `id` | uuid | Primary key |
| `username` | text | Unique username for namespacing |
| `email` | text | Email address (unique) |
| `role` | enum | User role (user, admin) |
| `stripeCustomerId` | text | Stripe customer ID for billing |
| `name`, `bio`, `image` | text | Profile information |

**Key Constraints:**
- Unique index on `username` and `email`
- Timestamps for `createdAt`, `updatedAt`

Sources: [apps/api/src/db/schema/user.ts:22-49]()

### Teams Table

The `teams` table enables collaborative project ownership.

| Field | Type | Description |
|-------|------|-------------|
| `id` | uuid | Primary key |
| `slug` | text | Unique team identifier |
| `name` | text | Display name |
| `ownerId` | uuid | Foreign key to users |

**Team Membership:**
- Many-to-many relationship via `team_members` junction table
- Supports role-based permissions (owner, admin, user)
- Confirmation workflow for team invitations

Sources: [apps/api/src/db/schema/team.ts:23-40](), [apps/api/src/db/schema/team-member.ts:24-52]()

### Projects Table

The `projects` table represents publishable AI tool products with billing configuration.

**Core Project Schema**
```mermaid
erDiagram
    projects {
        uuid id PK
        text identifier "namespace/slug format"
        text name "display name"
        text namespace "username or team slug"
        text slug "project identifier"
        boolean private "marketplace visibility"
        uuid userId FK
        uuid teamId FK
        uuid lastPublishedDeploymentId FK
        jsonb _stripeProductIdMap "billing products"
        jsonb _stripePriceIdMap "billing prices"
        jsonb _stripeMeterIdMap "usage meters"
    }
    
    users {
        uuid id PK
        text username
        text email
    }
    
    teams {
        uuid id PK
        text slug
        text name
    }
    
    projects ||--o{ users : "owned by"
    projects ||--o{ teams : "owned by"
```

**Key Features:**
- **Identifier Format**: Uses `@namespace/slug` pattern (e.g., `@agentic/search`)
- **Ownership Model**: Can be owned by individual users or teams
- **Stripe Integration**: Manages billing resources across deployments
- **Marketplace Control**: `private` flag controls public visibility

Sources: [apps/api/src/db/schema/project.ts:65-182]()

### Deployments Table

The `deployments` table stores immutable versions of projects with complete configuration.

| Field | Type | Description |
|-------|------|-------------|
| `identifier` | text | Format: `@namespace/slug@hash` |
| `hash` | text | Content-based hash for versioning |
| `version` | text | Semantic version string |
| `published` | boolean | Whether deployment is live |
| `tools` | jsonb | Array of tool definitions |
| `pricingPlans` | jsonb | Billing plan configurations |
| `origin` | jsonb | Server configuration (MCP/OpenAPI) |
| `toolConfigs` | jsonb | Tool-specific configurations |

**Immutability Design:**
- Deployments are created but never modified (except soft delete)
- Projects reference `lastPublishedDeploymentId` for current version
- Content hash ensures integrity

Sources: [apps/api/src/db/schema/deployment.ts:59-130]()

### Consumers Table

The `consumers` table tracks user subscriptions to projects for billing and access control.

| Field | Type | Description |
|-------|------|-------------|
| `token` | text | API access token |
| `plan` | text | Subscribed pricing plan slug |
| `userId` | uuid | Subscriber user ID |
| `projectId` | uuid | Target project |
| `deploymentId` | uuid | Specific deployment version |
| `stripeStatus` | text | Subscription status |
| `_stripeSubscriptionId` | text | Stripe subscription ID |

**Billing Integration:**
- Links to Stripe customers and subscriptions
- Tracks usage activation and billing status
- Supports deployment-specific pricing

Sources: [apps/api/src/db/schema/consumer.ts:51-126]()

## Entity Relationships

**Complete Schema Relationships**
```mermaid
erDiagram
    users ||--o{ projects : "owns"
    users ||--o{ consumers : "subscribes"
    users ||--o{ team_members : "member"
    
    teams ||--o{ projects : "owns"
    teams ||--o{ team_members : "has"
    
    projects ||--o{ deployments : "contains"
    
    deployments ||--o{ consumers : "subscribed_to"
    
    consumers }o--|| users : "belongs_to"
    consumers }o--|| projects : "subscribes_to"
    consumers }o--|| deployments : "uses_version"
    
    log_entries }o--o{ users : "relates_to"
    log_entries }o--o{ projects : "relates_to"
    log_entries }o--o{ deployments : "relates_to"
    log_entries }o--o{ consumers : "relates_to"
```

**Key Relationship Patterns:**
- **Ownership**: Projects can be owned by users OR teams (exclusive)
- **Versioning**: Projects track latest published deployment
- **Subscriptions**: Consumers link users to specific deployment versions
- **Audit Trail**: Log entries can reference any entity type

Sources: [apps/api/src/db/schema/project.ts:184-209](), [apps/api/src/db/schema/deployment.ts:132-145](), [apps/api/src/db/schema/consumer.ts:128-141]()

## Schema Patterns

### Drizzle ORM Implementation

All tables follow consistent patterns using Drizzle ORM:

**Common Table Structure:**
```typescript
// Primary key and timestamps
...projectPrimaryId,    // uuid id field
...timestamps,          // createdAt, updatedAt, deletedAt

// Business fields
identifier: projectIdentifier().unique().notNull(),
name: projectName().notNull(),

// Relations
userId: userId().notNull().references(() => users.id),
teamId: teamId().references(() => teams.id),
```

**Schema Validation:**
- Zod schemas for runtime validation
- Separate insert/update/select schemas
- OpenAPI integration via `@hono/zod-openapi`

Sources: [apps/api/src/db/schema/common.ts](), [apps/api/src/db/schema/project.ts:211-228]()

### JSON Storage Strategy

Complex configuration data is stored as JSONB with typed schemas:

**Pricing Plans Example:**
```typescript
pricingPlans: jsonb().$type<PricingPlanList>().notNull(),
tools: jsonb().$type<Tool[]>().notNull(),
origin: jsonb().$type<OriginAdapter>().notNull(),
```

**Stripe Billing Maps:**
- `_stripeProductIdMap`: Maps plan slugs to Stripe product IDs
- `_stripePriceIdMap`: Maps price hashes to Stripe price IDs  
- `_stripeMeterIdMap`: Maps meter slugs to Stripe meter IDs

Sources: [apps/api/src/db/schema/project.ts:143-161](), [apps/api/src/db/schema/deployment.ts:86-109]()

### Indexing Strategy

Tables include comprehensive indexing for performance:

**Project Indexes:**
```sql
CREATE UNIQUE INDEX project_identifier_idx ON projects(identifier);
CREATE INDEX project_namespace_idx ON projects(namespace);
CREATE INDEX project_userId_idx ON projects(userId);
CREATE INDEX project_private_idx ON projects(private);
```

**Temporal Indexes:**
- All tables index `createdAt`, `updatedAt`, `deletedAt`
- Supports soft delete queries and audit trails

Sources: [apps/api/src/db/schema/project.ts:168-181](), [apps/api/src/db/schema/deployment.ts:119-129]()

### Soft Delete Pattern

All entities support soft deletion via `deletedAt` timestamp:

```typescript
// Common timestamp fields
createdAt: timestamp().defaultNow().notNull(),
updatedAt: timestamp().defaultNow().notNull(),
deletedAt: timestamp()
```

This enables:
- Data recovery and audit trails
- Referential integrity preservation
- Gradual cleanup processes

Sources: [apps/api/src/db/schema/common.ts]()

## Technical Implementation

### Type Safety

The schema leverages TypeScript and Zod for end-to-end type safety:

**Schema Generation:**
```typescript
export const projectSelectSchema = createSelectSchema(projects, {
  id: projectIdSchema,
  userId: userIdSchema,
  identifier: projectIdentifierSchema,
  // ... field-specific validations
})
```

**Virtual Fields:**
Projects and deployments include computed URL fields:
- `gatewayBaseUrl`: `https://gateway.agentic.so/@namespace/slug`
- `gatewayMcpUrl`: `https://gateway.agentic.so/@namespace/slug/mcp`
- `marketplaceUrl`: Public marketplace URL
- `adminUrl`: Private management URL

Sources: [apps/api/src/db/schema/project.ts:299-356](), [apps/api/src/db/schema/deployment.ts:217-283]()

### Environment Integration

Schema configuration adapts to environment:

```typescript
gatewayBaseUrl: `${env.AGENTIC_GATEWAY_BASE_URL}/${project.identifier}`,
marketplaceUrl: `${env.AGENTIC_WEB_BASE_URL}/marketplace/projects/${project.identifier}`,
```

**Environment Variables:**
- `AGENTIC_GATEWAY_BASE_URL`: Gateway service endpoint
- `AGENTIC_WEB_BASE_URL`: Web application base URL

Sources: [apps/api/src/db/schema/project.ts:352-355]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/api-v1/deployments/create-deployment.ts](apps/api/src/api-v1/deployments/create-deployment.ts)
- [apps/api/src/api-v1/index.ts](apps/api/src/api-v1/index.ts)
- [apps/api/src/api-v1/projects/create-project.ts](apps/api/src/api-v1/projects/create-project.ts)
- [apps/api/src/api-v1/projects/update-project.ts](apps/api/src/api-v1/projects/update-project.ts)
- [apps/api/src/lib/deployments/normalize-deployment-version.ts](apps/api/src/lib/deployments/normalize-deployment-version.ts)
- [apps/api/src/lib/deployments/publish-deployment.ts](apps/api/src/lib/deployments/publish-deployment.ts)
- [apps/web/public/schema.json](apps/web/public/schema.json)
- [docs/publishing/config/index.mdx](docs/publishing/config/index.mdx)
- [examples/mcp-servers/context7/agentic.config.ts](examples/mcp-servers/context7/agentic.config.ts)
- [examples/mcp-servers/context7/tsconfig.json](examples/mcp-servers/context7/tsconfig.json)
- [packages/api-client/src/agentic-api-client.ts](packages/api-client/src/agentic-api-client.ts)
- [packages/types/src/agentic-project-config.ts](packages/types/src/agentic-project-config.ts)
- [packages/types/src/openapi.d.ts](packages/types/src/openapi.d.ts)

</details>



This document provides comprehensive documentation for the Agentic Platform REST API. The API enables programmatic access to all platform functionality including project management, deployment operations, consumer subscriptions, and billing integration.

For information about the platform architecture, see [Architecture](#3.1). For details about consuming tools via the API, see [HTTP API Integration](#5.4).

## Overview

The Agentic Platform API is a RESTful HTTP API that serves as the primary interface for managing projects, deployments, and subscriptions. It supports both authenticated user operations and public marketplace access.

**Base URL**: `https://api.agentic.so`

**API Version**: v1 (all endpoints are prefixed with `/v1/`)

**Content Type**: `application/json` for all request and response bodies

## Authentication

The API supports two authentication methods:

### Bearer Token Authentication
Used for authenticated user operations and administrative access.

```http
Authorization: Bearer <jwt-token>
```

### API Key Authentication  
Used for service-to-service communication and admin operations.

```http
Authorization: Bearer <api-key>
```

Sources: [apps/api/src/api-v1/index.ts:59-63](), [packages/api-client/src/agentic-api-client.ts:58-62]()

## API Structure

### API Route Registration Architecture

```mermaid
graph TD
    apiV1["apiV1<br/>OpenAPIHono<DefaultHonoEnv>"] --> publicRouter["publicRouter<br/>OpenAPIHono<DefaultHonoEnv>"]
    apiV1 --> privateRouter["privateRouter<br/>OpenAPIHono<AuthenticatedHonoEnv>"]
    
    publicRouter --> healthRoute["registerHealthCheck"]
    publicRouter --> authRoutes["Auth Routes<br/>registerV1SignInWithPassword<br/>registerV1SignUpWithPassword<br/>registerV1GitHubOAuth*"]
    publicRouter --> publicProjectRoutes["Public Project Routes<br/>registerV1ListPublicProjects<br/>registerV1GetPublicProject*"]
    publicRouter --> publicDeploymentRoutes["Public Deployment Routes<br/>registerV1GetPublicDeploymentByIdentifier"]
    publicRouter --> webhookRoutes["Webhook Routes<br/>registerV1StripeWebhook"]
    
    privateRouter --> userRoutes["User Routes<br/>registerV1GetUser<br/>registerV1UpdateUser"]
    privateRouter --> teamRoutes["Team Routes<br/>registerV1CreateTeam<br/>registerV1ListTeams<br/>registerV1*Team*"]
    privateRouter --> projectRoutes["Project Routes<br/>registerV1CreateProject<br/>registerV1ListProjects<br/>registerV1*Project*"]
    privateRouter --> consumerRoutes["Consumer Routes<br/>registerV1CreateConsumer<br/>registerV1*Consumer*"]
    privateRouter --> deploymentRoutes["Deployment Routes<br/>registerV1CreateDeployment<br/>registerV1*Deployment*"]
    privateRouter --> adminRoutes["Admin Routes<br/>registerV1AdminGetConsumerByToken<br/>registerV1AdminActivateConsumer<br/>registerV1AdminGetDeploymentByIdentifier"]
    
    apiV1 --> middleware["Middleware Chain<br/>middleware.authenticate<br/>middleware.team<br/>middleware.me"]
    
    middleware --> privateRouter
```

Sources: [apps/api/src/api-v1/index.ts:57-144]()

### Client-Server Method Mapping

```mermaid
graph LR
    subgraph "AgenticApiClient Methods"
        clientAuth["signInWithPassword()<br/>signUpWithPassword()<br/>initAuthFlowWithGitHub()<br/>exchangeOAuthCodeWithGitHub()"]
        clientUsers["getMe()<br/>getUser()<br/>updateUser()"]
        clientTeams["listTeams()<br/>createTeam()<br/>getTeam()<br/>updateTeam()<br/>deleteTeam()"]
        clientProjects["listProjects()<br/>createProject()<br/>getProject()<br/>updateProject()<br/>listPublicProjects()<br/>getPublicProject()"]
        clientConsumers["createConsumer()<br/>getConsumer()<br/>updateConsumer()<br/>listConsumers()<br/>createConsumerCheckoutSession()"]
        clientDeployments["createDeployment()<br/>getDeployment()<br/>updateDeployment()<br/>listDeployments()<br/>publishDeployment()"]
    end
    
    subgraph "API Endpoints"
        serverAuth["POST /v1/auth/password/signin<br/>POST /v1/auth/password/signup<br/>GET /v1/auth/github/init<br/>POST /v1/auth/github/exchange"]
        serverUsers["GET /v1/users/{userId}<br/>POST /v1/users/{userId}"]
        serverTeams["GET /v1/teams<br/>POST /v1/teams<br/>GET /v1/teams/{teamId}<br/>POST /v1/teams/{teamId}<br/>DELETE /v1/teams/{teamId}"]
        serverProjects["GET /v1/projects<br/>POST /v1/projects<br/>GET /v1/projects/{projectId}<br/>POST /v1/projects/{projectId}<br/>GET /v1/projects/public<br/>GET /v1/projects/public/{projectId}"]
        serverConsumers["POST /v1/consumers<br/>GET /v1/consumers/{consumerId}<br/>POST /v1/consumers/{consumerId}<br/>GET /v1/consumers<br/>POST /v1/consumers/checkout"]
        serverDeployments["POST /v1/deployments<br/>GET /v1/deployments/{deploymentId}<br/>POST /v1/deployments/{deploymentId}<br/>GET /v1/deployments<br/>POST /v1/deployments/{deploymentId}/publish"]
    end
    
    clientAuth --> serverAuth
    clientUsers --> serverUsers
    clientTeams --> serverTeams
    clientProjects --> serverProjects
    clientConsumers --> serverConsumers
    clientDeployments --> serverDeployments
```

Sources: [packages/api-client/src/agentic-api-client.ts:174-746](), [apps/api/src/api-v1/index.ts:67-137]()

## Core Resources

### Users

Users represent authenticated platform users with role-based access control.

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Unique user identifier (e.g. "user_tz4a98xxat96iws9zmbrgj3a") |
| `username` | string | Unique username |
| `email` | string | User email address |
| `role` | enum | User role: "user" or "admin" |
| `isEmailVerified` | boolean | Whether email is verified |
| `name` | string | Display name (optional) |
| `bio` | string | User bio (optional) |
| `image` | string | Profile image URL (optional) |
| `stripeCustomerId` | string | Stripe customer ID (optional) |

### Projects

Projects are the primary organizational unit for AI tools. Each project contains multiple deployments and can be public or private.

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Unique project identifier (e.g. "proj_tz4a98xxat96iws9zmbrgj3a") |
| `identifier` | string | Human-readable identifier (`@namespace/slug`) |
| `name` | string | Display name (max 1024 characters) |
| `slug` | string | Unique project slug (kebab-case, 1-256 characters) |
| `namespace` | string | Project namespace (username or team slug) |
| `description` | string | Project description (optional) |
| `private` | boolean | Whether project is private |
| `tags` | string[] | Project tags (optional) |
| `userId` | string | Owner user ID |
| `teamId` | string | Owner team ID (if team-owned) |
| `lastPublishedDeploymentId` | string | ID of last published deployment |
| `lastDeploymentId` | string | ID of most recent deployment |
| `defaultPricingInterval` | enum | Default billing interval: "day", "week", "month", "year" |
| `pricingCurrency` | enum | Pricing currency: "usd" |

### Deployments

Deployments represent immutable versions of a project's configuration and tools.

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Unique deployment identifier (e.g. "depl_tz4a98xxat96iws9zmbrgj3a") |
| `identifier` | string | Deployment identifier (`@namespace/slug@hash`) |
| `hash` | string | Unique 8-character hash |
| `version` | string | Semantic version (optional) |
| `published` | boolean | Whether deployment is published |
| `name` | string | Display name (max 1024 characters) |
| `description` | string | Deployment description (optional) |
| `readme` | string | Markdown documentation (optional) |
| `iconUrl` | string | Logo image URL (optional) |
| `sourceUrl` | string | Source code URL (optional) |
| `homepageUrl` | string | Product homepage URL (optional) |
| `tools` | Tool[] | Tool definitions |
| `toolConfigs` | ToolConfig[] | Tool-specific configurations |
| `pricingPlans` | PricingPlan[] | Available pricing plans |
| `pricingIntervals` | enum[] | Supported billing intervals |
| `defaultRateLimit` | RateLimit | Default rate limiting configuration |
| `projectId` | string | Parent project ID |
| `userId` | string | Creator user ID |
| `teamId` | string | Creator team ID (optional) |

### Consumers

Consumers represent subscriptions to projects with associated billing and API access.

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Unique consumer identifier (e.g. "csmr_tz4a98xxat96iws9zmbrgj3a") |
| `token` | string | API access token |
| `plan` | string | Subscription plan slug (optional) |
| `activated` | boolean | Whether consumer has made API calls |
| `source` | string | Consumer source (optional) |
| `userId` | string | User ID |
| `projectId` | string | Project ID |
| `deploymentId` | string | Deployment ID |
| `stripeStatus` | string | Stripe subscription status |
| `isStripeSubscriptionActive` | boolean | Whether Stripe subscription is active |

### Teams

Teams enable collaborative project management with role-based access control.

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Unique team identifier (e.g. "team_tz4a98xxat96iws9zmbrgj3a") |
| `slug` | string | Unique team slug |
| `name` | string | Team display name |
| `description` | string | Team description (optional) |
| `members` | TeamMember[] | Team members with roles |

### Team Members

Team members represent user membership in teams with specific roles.

| Field | Type | Description |
|-------|------|-------------|
| `userId` | string | User ID |
| `teamId` | string | Team ID |
| `teamSlug` | string | Team slug |
| `role` | enum | Member role: "user" or "admin" |
| `confirmed` | boolean | Whether membership is confirmed |
| `confirmedAt` | string | Confirmation timestamp (optional) |

Sources: [apps/api/src/api-v1/deployments/create-deployment.ts:152-156](), [packages/api-client/src/agentic-api-client.ts:1-12]()

## Endpoint Categories

### Health Check

#### GET /v1/health
Health check endpoint for monitoring API availability.

**Response:**
```json
{
  "status": "ok",
  "timestamp": "2024-01-01T00:00:00.000Z"
}
```

### Authentication Endpoints

#### POST /v1/auth/password/signin
Signs in with email and password.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

**Response:**
```json
{
  "token": "jwt-token",
  "user": {
    "id": "user_tz4a98xxat96iws9zmbrgj3a",
    "email": "user@example.com",
    "username": "username",
    "role": "user",
    "isEmailVerified": true
  }
}
```

#### POST /v1/auth/password/signup
Signs up for a new account with email and password.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "password123",
  "username": "username"
}
```

#### GET /v1/auth/github/init
Starts a GitHub OAuth flow.

**Query Parameters:**
- `client_id` (string): GitHub OAuth client ID
- `scope` (string): OAuth scope (default: "user:email")
- `redirect_uri` (string): OAuth redirect URI

#### POST /v1/auth/github/exchange
Exchanges a GitHub OAuth code for an Agentic auth session.

**Request Body:**
```json
{
  "code": "github-oauth-code",
  "redirect_uri": "https://example.com/callback"
}
```

### User Management Endpoints

#### GET /v1/users/{userId}
Gets a user by ID.

**Response:**
```json
{
  "id": "user_tz4a98xxat96iws9zmbrgj3a",
  "username": "username",
  "email": "user@example.com",
  "role": "user",
  "name": "User Name",
  "bio": "User bio",
  "image": "https://example.com/avatar.jpg"
}
```

#### POST /v1/users/{userId}
Updates a user by ID.

**Request Body:**
```json
{
  "name": "Updated Name",
  "bio": "Updated bio",
  "image": "https://example.com/new-avatar.jpg"
}
```

### Team Management Endpoints

#### GET /v1/teams
Lists all teams the authenticated user belongs to.

**Query Parameters:**
- `populate` (string[]): Relations to include ("members")

#### POST /v1/teams
Creates a new team.

**Request Body:**
```json
{
  "name": "Team Name",
  "slug": "team-slug",
  "description": "Team description"
}
```

#### GET /v1/teams/{teamId}
Gets a team by ID.

#### POST /v1/teams/{teamId}
Updates a team.

#### DELETE /v1/teams/{teamId}
Deletes a team by ID.

#### POST /v1/teams/{teamId}/members
Creates a new team member.

#### POST /v1/teams/{teamId}/members/{userId}
Updates a team member.

#### DELETE /v1/teams/{teamId}/members/{userId}
Deletes a team member.

### Storage Endpoints

#### GET /v1/storage/signed-upload-url
Gets a signed URL for uploading a file to Agentic's blob storage.

**Query Parameters:**
- `projectIdentifier` (string): Project identifier (e.g. "@username/project-slug")
- `key` (string): File key (hash with extension)

**Response:**
```json
{
  "signedUploadUrl": "https://storage.example.com/upload-url",
  "publicObjectUrl": "https://storage.agentic.so/namespace/project/file.ext"
}
```

### Project Management Endpoints

#### GET /v1/projects/public
Lists projects that have been published publicly to the marketplace.

**Query Parameters:**
- `offset` (number): Pagination offset
- `limit` (number): Maximum results
- `sort` (string): Sort order ("asc" or "desc")
- `sortBy` (string): Sort field
- `populate` (string[]): Relations to include ("user", "team", "lastPublishedDeployment")

#### GET /v1/projects/public/by-identifier
Gets a public project by its public identifier.

**Query Parameters:**
- `identifier` (string): Project identifier (e.g. "@username/project-slug")
- `populate` (string[]): Relations to include

#### GET /v1/projects/public/{projectId}
Gets a public project by ID.

#### GET /v1/projects
Lists projects owned by the authenticated user or team.

#### POST /v1/projects
Creates a new project.

**Request Body:**
```json
{
  "name": "My AI Tool",
  "slug": "my-ai-tool",
  "description": "A useful AI tool",
  "private": true
}
```

#### GET /v1/projects/by-identifier
Gets a project by its public identifier (requires access).

#### GET /v1/projects/{projectId}
Gets a project by ID.

#### POST /v1/projects/{projectId}
Updates a project.

### Deployment Endpoints

#### GET /v1/deployments/public/by-identifier
Gets a public deployment by its identifier.

**Query Parameters:**
- `identifier` (string): Deployment identifier (e.g. "@username/project-slug@latest")
- `populate` (string[]): Relations to include

#### GET /v1/deployments/by-identifier
Gets a deployment by its identifier (requires access).

#### GET /v1/deployments/{deploymentId}
Gets a deployment by its ID.

#### POST /v1/deployments/{deploymentId}
Updates a deployment.

#### GET /v1/deployments
Lists deployments the user or team has access to.

**Query Parameters:**
- `projectId` (string): Filter by project ID
- `populate` (string[]): Relations to include

#### POST /v1/deployments
Creates a new deployment within a project.

**Query Parameters:**
- `publish` (boolean): Whether to publish immediately

**Request Body:**
```json
{
  "name": "My Tool v1.0",
  "version": "1.0.0",
  "description": "Tool description",
  "origin": {
    "type": "mcp",
    "url": "https://example.com/mcp"
  },
  "pricingPlans": [
    {
      "name": "Free",
      "slug": "free",
      "lineItems": [
        {
          "slug": "base",
          "usageType": "licensed",
          "amount": 0
        }
      ]
    }
  ]
}
```

#### POST /v1/deployments/{deploymentId}/publish
Publishes a deployment.

**Request Body:**
```json
{
  "version": "1.0.0"
}
```

### Consumer Management Endpoints

#### GET /v1/consumers/by-project-identifier
Gets a consumer for the authenticated user and the given project identifier.

**Query Parameters:**
- `projectIdentifier` (string): Project identifier
- `populate` (string[]): Relations to include

#### POST /v1/consumers/billing-portal
Creates a Stripe billing portal session for the authenticated user.

#### GET /v1/consumers/{consumerId}
Gets a consumer by ID.

#### POST /v1/consumers/{consumerId}
Updates a consumer's subscription to a different deployment or pricing plan.

**Request Body:**
```json
{
  "plan": "pro-monthly",
  "deploymentId": "depl_tz4a98xxat96iws9zmbrgj3a"
}
```

#### GET /v1/consumers
Lists all of the customer subscriptions for the current user.

#### POST /v1/consumers
Upserts a consumer by modifying a customer's subscription to a project.

#### POST /v1/consumers/checkout
Creates a Stripe checkout session for a consumer to modify their subscription.

**Request Body:**
```json
{
  "projectIdentifier": "@username/project-slug",
  "plan": "pro-monthly",
  "successUrl": "https://example.com/success",
  "cancelUrl": "https://example.com/cancel"
}
```

#### POST /v1/consumers/{consumerId}/billing-portal
Creates a Stripe billing portal session for a customer.

#### POST /v1/consumers/{consumerId}/refresh-api-key
Refreshes a consumer's API key.

#### GET /v1/projects/{projectId}/consumers
Lists all of the customers for a project.

### Admin Endpoints (Internal)

#### GET /v1/admin/consumers/api-keys/{apiKey}
Gets a consumer by API key. This route is admin-only.

#### PUT /v1/admin/consumers/{consumerId}/activate
Activates a consumer signifying that at least one API call has been made using the consumer's API token.

#### GET /v1/admin/deployments/by-identifier
Gets a deployment by its public identifier. This route is admin-only.

Sources: [packages/types/src/openapi.d.ts:6-578](), [apps/api/src/api-v1/index.ts:74-138](), [packages/api-client/src/agentic-api-client.ts:175-909]()

## Request/Response Patterns

### Pagination

List endpoints support pagination via query parameters:

```http
GET /v1/projects?offset=0&limit=10&sort=desc&sortBy=createdAt
```

### Population

Many endpoints support the `populate` parameter to include related data:

```http
GET /v1/projects/{projectId}?populate=user,team,lastPublishedDeployment
```

**Available Population Options:**

| Resource | Available Relations |
|----------|-------------------|
| Projects | `user`, `team`, `lastPublishedDeployment`, `lastDeployment` |
| Deployments | `user`, `team`, `project` |
| Consumers | `user`, `project`, `deployment` |
| Teams | `members` |

### Sorting and Filtering

List endpoints support sorting and filtering:

```http
GET /v1/projects?sort=desc&sortBy=createdAt&limit=20&offset=0
```

**Common Query Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `offset` | number | Pagination offset |
| `limit` | number | Maximum results per page |
| `sort` | string | Sort order: "asc" or "desc" |
| `sortBy` | string | Sort field (default: "createdAt") |
| `populate` | string[] | Relations to include |

### Error Responses

All endpoints return structured error responses:

```json
{
  "error": {
    "message": "Project not found",
    "code": 404,
    "type": "NOT_FOUND"
  }
}
```

**Common Error Codes:**
- `400` - Bad Request (validation errors)
- `401` - Unauthorized (authentication required)
- `403` - Forbidden (insufficient permissions)
- `404` - Not Found (resource doesn't exist)
- `409` - Conflict (resource already exists)
- `500` - Internal Server Error

Sources: [packages/types/src/openapi.d.ts:581-1009](), [apps/api/src/lib/openapi-utils.ts]()

## OpenAPI Integration

The API is fully documented using OpenAPI 3.0 specifications with automatic schema validation and documentation generation.

### Route Definition Pattern

```mermaid
graph TD
    createRoute["createRoute()"] --> routeConfig["Route Configuration<br/>description, tags, operationId<br/>method, path, security"]
    routeConfig --> requestSchema["Request Schema<br/>params, query, body"]
    routeConfig --> responseSchema["Response Schema<br/>200, 400, 404, 500"]
    
    routeConfig --> registerFunction["Register Function<br/>registerV1CreateProject()<br/>registerV1CreateDeployment()<br/>registerV1CreateConsumer()"]
    registerFunction --> honoHandler["Hono Handler<br/>app.openapi(route, handler)"]
    
    honoHandler --> validation["Request Validation<br/>c.req.valid('json')<br/>c.req.valid('param')<br/>c.req.valid('query')"]
    validation --> ensureAuthUser["ensureAuthUser(c)"]
    ensureAuthUser --> aclCheck["acl(c, resource, options)"]
    aclCheck --> businessLogic["Business Logic<br/>db.insert(schema.projects)<br/>resolveAgenticProjectConfig()<br/>publishDeployment()"]
    businessLogic --> responseFormat["Response Formatting<br/>parseZodSchema()<br/>c.json()"]
```

### Deployment Creation Flow

```mermaid
graph TD
    createDeploymentRequest["POST /v1/deployments"] --> validateInput["Validate Request Body<br/>schema.deploymentInsertSchema"]
    validateInput --> ensureAuth["ensureAuthUser(c)"]
    ensureAuth --> projectLookup["db.query.projects.findFirst()<br/>eq(schema.projects.identifier)"]
    
    projectLookup --> projectExists{"Project Exists?"}
    projectExists -->|No| createProject["db.insert(schema.projects)<br/>values with sha256() secret"]
    projectExists -->|Yes| aclCheck["acl(c, project)"]
    createProject --> aclCheck
    
    aclCheck --> generateHash["sha256().slice(0, 8)<br/>Create deployment hash"]
    generateHash --> validateConfig["resolveAgenticProjectConfig()<br/>Validate origin, tools, pricing"]
    validateConfig --> insertDeployment["db.insert(schema.deployments)<br/>Return deployment"]
    
    insertDeployment --> updateProject["db.update(schema.projects)<br/>Set lastDeploymentId"]
    updateProject --> shouldPublish{"publish=true?"}
    shouldPublish -->|Yes| publishFlow["publishDeployment(c, deployment)"]
    shouldPublish -->|No| returnDeployment["Return deployment"]
    publishFlow --> returnDeployment
```

Sources: [apps/api/src/api-v1/deployments/create-deployment.ts:26-200](), [apps/api/src/api-v1/projects/create-project.ts:14-92](), [apps/api/src/lib/deployments/publish-deployment.ts:9-72]()

## API Client Usage

The `AgenticApiClient` provides a TypeScript client for the API:

```typescript
import { AgenticApiClient } from '@agentic/api-client'

const client = new AgenticApiClient({
  apiBaseUrl: 'https://api.agentic.so',
  apiKey: 'your-api-key'
})

// Authentication
const session = await client.signInWithPassword({
  email: 'user@example.com',
  password: 'password'
})

// GitHub OAuth
const authUrl = await client.initAuthFlowWithGitHub({
  redirectUri: 'https://example.com/callback'
})
const session = await client.exchangeOAuthCodeWithGitHub({
  code: 'oauth-code',
  redirectUri: 'https://example.com/callback'
})

// User operations
const me = await client.getMe()
const user = await client.updateUser({
  name: 'New Name'
}, { userId: me.id })

// Team operations
const teams = await client.listTeams()
const team = await client.createTeam({
  name: 'My Team',
  slug: 'my-team'
})

// Project operations
const projects = await client.listProjects()
const publicProjects = await client.listPublicProjects({
  populate: ['user', 'lastPublishedDeployment']
})

const project = await client.createProject({
  name: 'My Tool',
  slug: 'my-tool',
  description: 'A useful AI tool'
})

// Deployment operations
const deployment = await client.createDeployment({
  name: 'My Tool v1.0',
  version: '1.0.0',
  origin: {
    type: 'mcp',
    url: 'https://example.com/mcp'
  },
  pricingPlans: [{
    name: 'Free',
    slug: 'free',
    lineItems: [{
      slug: 'base',
      usageType: 'licensed',
      amount: 0
    }]
  }]
})

const publishedDeployment = await client.publishDeployment({
  version: '1.0.0'
}, { deploymentId: deployment.id })

// Consumer operations
const consumer = await client.createConsumerCheckoutSession({
  projectIdentifier: '@username/project-slug',
  plan: 'pro-monthly',
  successUrl: 'https://example.com/success',
  cancelUrl: 'https://example.com/cancel'
})

const consumers = await client.listConsumers({
  populate: ['project', 'deployment']
})

// File upload
const publicUrl = await client.uploadFileUrlToStorage(
  'https://example.com/image.png',
  { projectIdentifier: '@username/project-slug' }
)
```

Sources: [packages/api-client/src/agentic-api-client.ts:19-82](), [packages/api-client/src/agentic-api-client.ts:174-746]()

---

# Page: Publishing Tools

# Publishing Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/api-v1/deployments/create-deployment.ts](apps/api/src/api-v1/deployments/create-deployment.ts)
- [apps/api/src/api-v1/projects/create-project.ts](apps/api/src/api-v1/projects/create-project.ts)
- [apps/api/src/api-v1/projects/update-project.ts](apps/api/src/api-v1/projects/update-project.ts)
- [apps/api/src/lib/deployments/normalize-deployment-version.ts](apps/api/src/lib/deployments/normalize-deployment-version.ts)
- [apps/api/src/lib/deployments/publish-deployment.ts](apps/api/src/lib/deployments/publish-deployment.ts)
- [docs/contact.mdx](docs/contact.mdx)
- [docs/media/example-usage.png](docs/media/example-usage.png)
- [docs/publishing/config/auth.mdx](docs/publishing/config/auth.mdx)
- [docs/publishing/config/caching.mdx](docs/publishing/config/caching.mdx)
- [docs/publishing/config/rate-limits.mdx](docs/publishing/config/rate-limits.mdx)
- [docs/publishing/config/tool-config.mdx](docs/publishing/config/tool-config.mdx)
- [docs/publishing/guides/existing-mcp-server.mdx](docs/publishing/guides/existing-mcp-server.mdx)
- [docs/publishing/guides/existing-openapi-service.mdx](docs/publishing/guides/existing-openapi-service.mdx)
- [docs/publishing/guides/py-fastmcp.mdx](docs/publishing/guides/py-fastmcp.mdx)
- [docs/publishing/guides/ts-fastmcp.mdx](docs/publishing/guides/ts-fastmcp.mdx)
- [docs/publishing/guides/ts-mcp-hono.mdx](docs/publishing/guides/ts-mcp-hono.mdx)
- [docs/publishing/guides/ts-openapi-hono.mdx](docs/publishing/guides/ts-openapi-hono.mdx)
- [docs/publishing/origin/index.mdx](docs/publishing/origin/index.mdx)

</details>



This guide covers the publishing system for deploying and monetizing LLM tools on the Agentic platform. It explains the core architecture, configuration system, and deployment workflow that enables developers to publish MCP servers and OpenAPI services as hosted, metered products.

For step-by-step implementation guides, see [Getting Started](#4.1), [MCP Server Development](#4.3), and [OpenAPI Service Development](#4.4). For billing configuration, see [Pricing and Billing](#4.5). For consuming published tools, see [Consuming Tools](#5).

## Publishing System Overview

The Agentic publishing system transforms standalone MCP servers and OpenAPI services into hosted, monetized products. Publishers use the `@agentic/cli` to deploy their tools, which are then proxied through Agentic's MCP Gateway with automatic billing, rate limiting, caching, and usage tracking.

The system supports two primary origin server types:
- **MCP Servers**: Tools implementing the Model Context Protocol with Streamable HTTP transport
- **OpenAPI Services**: REST APIs with OpenAPI 3.x specifications

## Core Publishing Workflow

```mermaid
sequenceDiagram
    participant P as "Publisher"
    participant CLI as "@agentic/cli"
    participant API as "Hono API Server"
    participant DB as "PostgreSQL"
    participant Gateway as "MCP Gateway"
    participant Consumer as "Tool Consumer"

    Note over P,Consumer: Publishing Phase
    P->>CLI: "agentic login"
    CLI->>API: "POST /auth/login"
    
    P->>CLI: "agentic deploy"
    CLI->>API: "POST /api/v1/deployments"
    API->>API: "resolveAgenticProjectConfig()"
    API->>DB: "Create project & deployment"
    API->>CLI: "Deployment created with hash"
    
    P->>CLI: "agentic publish --version 1.0.0"
    CLI->>API: "PUT /api/v1/deployments/{id}/publish"
    API->>API: "publishDeployment()"
    API->>DB: "Mark deployment as published"
    
    Note over P,Consumer: Consumption Phase
    Consumer->>Gateway: "Tool call via MCP/HTTP"
    Gateway->>API: "Validate consumer & pricing"
    Gateway->>P: "Forward to origin server"
    P->>Gateway: "Tool response"
    Gateway->>Consumer: "Response with usage metadata"
```

Sources: [apps/api/src/api-v1/deployments/create-deployment.ts:1-201](), [apps/api/src/lib/deployments/publish-deployment.ts:1-72](), [docs/publishing/guides/existing-mcp-server.mdx:125-145]()

## Configuration System

Publishers configure their tools using `agentic.config.ts` files with the `defineConfig` function from `@agentic/platform`. The configuration system validates and resolves project settings including origin server details, pricing plans, tool configurations, and gateway behavior.

### Configuration Resolution Flow

```mermaid
graph TD
    Config["agentic.config.ts"] --> Resolve["resolveAgenticProjectConfig()"]
    Resolve --> Validate["Validate origin specs"]
    Validate --> Upload["uploadFileUrlToStorage()"]
    Upload --> Tools["Extract tool definitions"]
    Tools --> Pricing["Apply pricing plans"]
    Pricing --> Store["Store in deployments table"]
    
    Validate --> MCP["MCP Server Validation"]
    Validate --> OpenAPI["OpenAPI Spec Validation"]
    
    MCP --> MCPTools["Extract MCP tools"]
    OpenAPI --> APITools["Extract operationId tools"]
    
    MCPTools --> Tools
    APITools --> Tools
```

Sources: [apps/api/src/api-v1/deployments/create-deployment.ts:148-162](), [docs/publishing/guides/existing-openapi-service.mdx:88-102]()

## Deployment Architecture

The publishing system creates immutable deployments that are proxied through the MCP Gateway. Each deployment receives a unique identifier with format `@namespace/project@hash` and can be promoted to published status with semantic versioning.

### Deployment Entity Relationships

```mermaid
erDiagram
    projects ||--o{ deployments : "has many"
    deployments ||--o| deployments : "lastPublishedDeployment"
    users ||--o{ projects : "owns"
    teams ||--o{ projects : "owns"
    
    projects {
        string identifier "e.g. @username/project"
        string namespace "@username or @team"
        string slug "project-name"
        boolean private "visibility flag"
        string _secret "gateway auth secret"
    }
    
    deployments {
        string identifier "e.g. @username/project@hash"
        string hash "8-char deployment hash"
        boolean published "publication status"
        string version "semver when published"
        json tools "extracted tool definitions"
        json pricingPlans "billing configuration"
    }
```

Sources: [apps/api/src/api-v1/deployments/create-deployment.ts:69-130](), [apps/api/src/api-v1/projects/create-project.ts:55-87]()

## Publishing vs Deployment

The system distinguishes between **deployments** (immutable previews) and **published products** (versioned releases):

- **`agentic deploy`**: Creates immutable preview deployments for testing via `createDeploymentQuerySchema`
- **`agentic publish`**: Promotes deployments to published status with semantic versioning via `publishDeployment()`

The `normalizeDeploymentVersion()` function enforces semantic versioning constraints, ensuring new versions are greater than the current published version.

### Version Management

```mermaid
stateDiagram-v2
    [*] --> Draft : "agentic deploy"
    Draft --> Published : "agentic publish --version X.Y.Z"
    Published --> Draft : "agentic deploy (new hash)"
    Draft --> Draft : "agentic deploy (same config)"
    
    state Draft {
        [*] --> Testing
        Testing --> Ready
    }
    
    state Published {
        [*] --> Live
        Live --> Monetized
    }
```

Sources: [apps/api/src/lib/deployments/publish-deployment.ts:28-37](), [apps/api/src/lib/deployments/normalize-deployment-version.ts:6-32]()

## Origin Server Integration

The publishing system supports two origin server types through adapter configurations:

### MCP Server Origins
- Must support Streamable HTTP transport
- Require `https` URLs for production
- Tools extracted from MCP server capabilities
- Example: `{ type: 'mcp', url: 'https://example.com/mcp' }`

### OpenAPI Service Origins  
- Must provide OpenAPI 3.x specifications
- Tools extracted from `operationId` fields
- Support both local specs and remote URLs
- Example: `{ type: 'openapi', url: 'https://api.example.com', spec: './openapi.json' }`

The `resolveAgenticProjectConfig()` function handles validation and tool extraction for both origin types, creating normalized tool definitions for the MCP Gateway.

Sources: [docs/publishing/guides/existing-mcp-server.mdx:88-101](), [docs/publishing/guides/existing-openapi-service.mdx:90-102](), [docs/publishing/origin/index.mdx:20-59]()

## Gateway Integration

Published tools are automatically deployed to the MCP Gateway at predictable URLs:
- **MCP Endpoint**: `https://gateway.agentic.so/@namespace/project@hash/mcp`  
- **HTTP Endpoint**: `https://gateway.agentic.so/@namespace/project@hash`
- **Admin Dashboard**: `https://agentic.so/app/projects/@namespace/project/deployments/hash`

The gateway handles authentication, rate limiting, caching, usage tracking, and billing integration automatically based on the deployment's configuration.

Sources: [docs/publishing/guides/existing-mcp-server.mdx:291-302](), [apps/api/src/api-v1/deployments/create-deployment.ts:184-200]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contact.mdx](docs/contact.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/media/example-usage.png](docs/media/example-usage.png)
- [docs/publishing/config/auth.mdx](docs/publishing/config/auth.mdx)
- [docs/publishing/config/caching.mdx](docs/publishing/config/caching.mdx)
- [docs/publishing/config/rate-limits.mdx](docs/publishing/config/rate-limits.mdx)
- [docs/publishing/config/tool-config.mdx](docs/publishing/config/tool-config.mdx)
- [docs/publishing/guides/existing-mcp-server.mdx](docs/publishing/guides/existing-mcp-server.mdx)
- [docs/publishing/guides/existing-openapi-service.mdx](docs/publishing/guides/existing-openapi-service.mdx)
- [docs/publishing/guides/py-fastmcp.mdx](docs/publishing/guides/py-fastmcp.mdx)
- [docs/publishing/guides/ts-fastmcp.mdx](docs/publishing/guides/ts-fastmcp.mdx)
- [docs/publishing/guides/ts-mcp-hono.mdx](docs/publishing/guides/ts-mcp-hono.mdx)
- [docs/publishing/guides/ts-modelfetch.mdx](docs/publishing/guides/ts-modelfetch.mdx)
- [docs/publishing/guides/ts-openapi-hono.mdx](docs/publishing/guides/ts-openapi-hono.mdx)
- [docs/publishing/guides/ts-xmcp.mdx](docs/publishing/guides/ts-xmcp.mdx)
- [docs/publishing/origin/index.mdx](docs/publishing/origin/index.mdx)
- [docs/publishing/quickstart.mdx](docs/publishing/quickstart.mdx)

</details>



This guide covers the essential steps to publish your first AI tool to the Agentic marketplace using the Agentic CLI. It provides a high-level overview of the publishing workflow and configuration basics.

For detailed implementation guides for specific frameworks, see [MCP Server Development](#4.3) and [OpenAPI Service Development](#4.4). For comprehensive configuration options, see [Configuration](#4.2).

## Overview

Publishing tools to Agentic involves creating a configuration file that describes your tool, then using the Agentic CLI to deploy and publish it. The platform supports two types of origin servers:

- **MCP Servers**: Model Context Protocol servers that expose tools via the MCP specification
- **OpenAPI Services**: REST APIs with OpenAPI 3.x specifications that get automatically converted to MCP tools

## Prerequisites

- Node.js 18 or later
- A publicly accessible HTTPS URL for your origin server
- For MCP servers: Must support Streamable HTTP transport
- For OpenAPI services: Must have a valid OpenAPI 3.x specification

## Publishing Workflow

The complete tool publishing process follows this sequence:

### Tool Publishing Flow

```mermaid
graph TD
    DEV["Developer"] --> INSTALL["Install @agentic/cli"]
    INSTALL --> LOGIN["agentic login"]
    LOGIN --> CONFIG["Create agentic.config.ts"]
    CONFIG --> DEPLOY["agentic deploy"]
    DEPLOY --> TEST["Test deployment"]
    TEST --> PUBLISH["agentic publish"]
    
    CONFIG --> MCP_CONFIG["MCP Origin Config"]
    CONFIG --> OPENAPI_CONFIG["OpenAPI Origin Config"]
    
    MCP_CONFIG --> MCP_SERVER["Remote MCP Server<br/>https://example.com/mcp"]
    OPENAPI_CONFIG --> OPENAPI_SERVER["Remote OpenAPI Service<br/>https://example.com/api"]
    OPENAPI_CONFIG --> SPEC["OpenAPI Spec<br/>openapi.json"]
    
    DEPLOY --> PREVIEW["Preview Deployment<br/>gateway.agentic.so/@user/project@hash"]
    PUBLISH --> LIVE["Live Product<br/>agentic.so/marketplace/projects/@user/project"]
    
    TEST --> ADMIN_DASH["Admin Dashboard<br/>Test tools & view usage"]
    PUBLISH --> MARKETPLACE["Public Marketplace<br/>Customer subscriptions"]
```

Sources: [docs/publishing/guides/existing-mcp-server.mdx:1-365](), [docs/publishing/guides/existing-openapi-service.mdx:1-373](), [packages/cli/package.json:1-56]()

## Step 1: Install the Agentic CLI

Install the `@agentic/cli` package globally:

```bash
npm i -g @agentic/cli
```

The CLI provides commands for authentication, deployment, and publishing tools to the Agentic platform.

Sources: [docs/publishing/guides/existing-mcp-server.mdx:11-31](), [packages/cli/package.json:1-56]()

## Step 2: Authentication

Authenticate with the Agentic platform using GitHub OAuth or email/password:

```bash
# GitHub OAuth (recommended)
agentic login

# Or email/password
agentic login -e <email> -p <password>
agentic signup -e <email> -p <password> -u <username>
```

Sources: [docs/publishing/guides/existing-mcp-server.mdx:33-54]()

## Step 3: Create Configuration File

Create an `agentic.config.ts` file in your project root. The configuration defines your project metadata and origin server details.

### Configuration Structure

```mermaid
graph TD
    CONFIG["agentic.config.ts"] --> DEFINE["defineConfig()"]
    DEFINE --> META["Project Metadata"]
    DEFINE --> ORIGIN["Origin Configuration"]
    DEFINE --> PRICING["Pricing Plans"]
    DEFINE --> TOOLS["Tool Configs"]
    
    META --> NAME["name: string"]
    META --> DESC["description: string"]
    META --> SLUG["slug?: string"]
    
    ORIGIN --> MCP["MCP Origin"]
    ORIGIN --> OPENAPI["OpenAPI Origin"]
    
    MCP --> MCP_URL["url: https://example.com/mcp"]
    OPENAPI --> API_URL["url: https://example.com/api"]
    OPENAPI --> SPEC_PATH["spec: ./openapi.json"]
    
    PRICING --> FREE_PLAN["Default Free Plan"]
    PRICING --> CUSTOM_PLANS["Custom Pricing Plans"]
    
    TOOLS --> RATE_LIMITS["Rate Limits"]
    TOOLS --> CACHING["Cache Settings"]
    TOOLS --> BILLING["Usage Reporting"]
```

Sources: [docs/publishing/config/index.mdx:1-180](), [packages/platform/package.json:1-56]()

### Basic MCP Configuration

```typescript
// agentic.config.ts
import { defineConfig } from '@agentic/platform'

export default defineConfig({
  name: 'My MCP Tool',
  description: 'A brief description of your tool',
  origin: {
    type: 'mcp',
    url: 'https://your-mcp-server.com/mcp'
  }
})
```

### Basic OpenAPI Configuration

```typescript
// agentic.config.ts
import { defineConfig } from '@agentic/platform'

export default defineConfig({
  name: 'My API Tool',
  description: 'A brief description of your API',
  origin: {
    type: 'openapi',
    url: 'https://your-api-server.com',
    spec: './openapi.json'
  }
})
```

The `defineConfig` function from `@agentic/platform` provides TypeScript autocomplete and validation for the configuration schema.

Sources: [docs/publishing/guides/existing-mcp-server.mdx:56-123](), [docs/publishing/guides/existing-openapi-service.mdx:56-125](), [packages/platform/package.json:29-37]()

## Step 4: Deploy Your Project

Deploy your configuration to create a preview deployment:

```bash
agentic deploy
```

This command:
- Validates your configuration
- Creates an immutable deployment with a unique hash
- Generates gateway URLs for testing
- Does not affect any published products

### Deployment Response Structure

```mermaid
graph TD
    DEPLOY_CMD["agentic deploy"] --> RESPONSE["Deployment Response"]
    
    RESPONSE --> ID["id: depl_xxx"]
    RESPONSE --> HASH["hash: 42ad78bf"]
    RESPONSE --> IDENTIFIER["identifier: @user/project@hash"]
    
    RESPONSE --> URLS["Gateway URLs"]
    URLS --> BASE_URL["gatewayBaseUrl"]
    URLS --> MCP_URL["gatewayMcpUrl"]
    URLS --> ADMIN_URL["adminUrl"]
    URLS --> MARKETPLACE_URL["marketplaceUrl"]
    
    RESPONSE --> TOOLS_ARRAY["tools[]"]
    TOOLS_ARRAY --> TOOL_NAME["name"]
    TOOLS_ARRAY --> INPUT_SCHEMA["inputSchema"]
    TOOLS_ARRAY --> OUTPUT_SCHEMA["outputSchema"]
    
    RESPONSE --> PRICING_PLANS["pricingPlans[]"]
    RESPONSE --> TOOL_CONFIGS["toolConfigs[]"]
```

The deployment includes parsed tool definitions, pricing plans, and gateway endpoints for testing.

Sources: [docs/publishing/guides/existing-mcp-server.mdx:125-146](), [docs/publishing/guides/existing-openapi-service.mdx:127-148]()

## Step 5: Test Your Deployment

Use the `adminUrl` from the deployment response to test your tools in the Agentic dashboard. The admin interface provides:

- Tool execution testing with various input formats
- Usage examples for MCP clients, AI SDKs, and HTTP
- Real-time request/response debugging
- Performance and caching insights

You can also test tools directly via HTTP:

```bash
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"query": "test input"}' \
  https://gateway.agentic.so/@user/project@hash/tool-name
```

Sources: [docs/publishing/guides/existing-mcp-server.mdx:300-334](), [docs/publishing/guides/existing-openapi-service.mdx:308-342]()

## Step 6: Publish Your Deployment

Make your tool publicly available:

```bash
agentic publish
```

This command:
- Prompts for a semantic version number
- Makes the deployment publicly accessible
- Enables Stripe subscription billing
- Creates a marketplace listing

After publishing, your tool is available at:
- Public marketplace: `https://agentic.so/marketplace/projects/@user/project`
- MCP endpoint: `https://gateway.agentic.so/@user/project/mcp`
- HTTP endpoints: `https://gateway.agentic.so/@user/project/tool-name`

Sources: [docs/publishing/guides/existing-mcp-server.mdx:336-364](), [docs/publishing/guides/existing-openapi-service.mdx:344-372]()

## Gateway Architecture

The Agentic gateway sits between consumers and your origin server, providing authentication, rate limiting, billing, and caching:

### Request Flow Through Gateway

```mermaid
sequenceDiagram
    participant Client as "MCP Client/AI SDK"
    participant Gateway as "gateway.agentic.so"
    participant Origin as "Origin Server"
    
    Client->>Gateway: "Tool call with API key"
    Gateway->>Gateway: "Authenticate & validate subscription"
    Gateway->>Gateway: "Check rate limits"
    Gateway->>Gateway: "Check cache"
    
    alt Cache miss
        Gateway->>Origin: "Forward request with metadata"
        Origin-->>Gateway: "Tool response"
    else Cache hit
        Gateway-->>Client: "Cached response"
    end
    
    Gateway->>Gateway: "Report usage for billing"
    Gateway-->>Client: "Tool response + metadata"
```

Sources: [apps/gateway/](), [docs/publishing/origin/metadata.mdx]()

## Next Steps

- **Configure Pricing**: Set up custom pricing plans and billing - see [Pricing and Billing](#4.5)
- **Customize Tools**: Configure rate limits, caching, and tool-specific settings - see [Configuration](#4.2)
- **Monitor Usage**: Track customer usage and revenue in your dashboard
- **Submit to Marketplace**: Request inclusion in the public marketplace directory

For framework-specific implementation guides:
- [MCP Server Development](#4.3) - FastMCP, Hono MCP, and other MCP frameworks  
- [OpenAPI Service Development](#4.4) - Hono OpenAPI, existing REST APIs

Sources: [docs/publishing/quickstart.mdx:1-68](), [docs/publishing/config/index.mdx:163-179]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/tsup.config.ts](apps/api/tsup.config.ts)
- [apps/e2e/bin/deploy-fixtures.ts](apps/e2e/bin/deploy-fixtures.ts)
- [apps/gateway/src/lib/utils.test.ts](apps/gateway/src/lib/utils.test.ts)
- [apps/gateway/src/lib/utils.ts](apps/gateway/src/lib/utils.ts)
- [docs/contact.mdx](docs/contact.mdx)
- [docs/media/example-usage.png](docs/media/example-usage.png)
- [docs/publishing/config/auth.mdx](docs/publishing/config/auth.mdx)
- [docs/publishing/config/caching.mdx](docs/publishing/config/caching.mdx)
- [docs/publishing/config/rate-limits.mdx](docs/publishing/config/rate-limits.mdx)
- [docs/publishing/config/tool-config.mdx](docs/publishing/config/tool-config.mdx)
- [docs/publishing/guides/existing-mcp-server.mdx](docs/publishing/guides/existing-mcp-server.mdx)
- [docs/publishing/guides/existing-openapi-service.mdx](docs/publishing/guides/existing-openapi-service.mdx)
- [docs/publishing/guides/py-fastmcp.mdx](docs/publishing/guides/py-fastmcp.mdx)
- [docs/publishing/guides/ts-fastmcp.mdx](docs/publishing/guides/ts-fastmcp.mdx)
- [docs/publishing/guides/ts-mcp-hono.mdx](docs/publishing/guides/ts-mcp-hono.mdx)
- [docs/publishing/guides/ts-openapi-hono.mdx](docs/publishing/guides/ts-openapi-hono.mdx)
- [docs/publishing/origin/index.mdx](docs/publishing/origin/index.mdx)
- [packages/openapi-utils/src/__snapshots__/get-tools-from-openapi-spec.test.ts.snap](packages/openapi-utils/src/__snapshots__/get-tools-from-openapi-spec.test.ts.snap)
- [packages/openapi-utils/src/__snapshots__/validate-openapi-spec.test.ts.snap](packages/openapi-utils/src/__snapshots__/validate-openapi-spec.test.ts.snap)
- [packages/platform/src/__snapshots__/load-agentic-config.test.ts.snap](packages/platform/src/__snapshots__/load-agentic-config.test.ts.snap)

</details>



The Agentic configuration system defines how tool publishers specify project settings, origin servers, pricing plans, and tool-specific behaviors. This configuration is the foundation for deploying and monetizing LLM tools through the Agentic marketplace platform.

This document covers the structure and options available in `agentic.config.ts` and `agentic.config.json` files. For information about CLI deployment commands, see [Getting Started](#4.1). For details about pricing and billing setup, see [Pricing and Billing](#4.5).

## Configuration File Format

The Agentic platform supports two configuration file formats: TypeScript and JSON. Both formats define the same configuration schema but offer different developer experiences.

### TypeScript Configuration

TypeScript configurations use the `defineConfig` function from `@agentic/platform` for type safety and autocompletion:

```typescript
import { defineConfig } from '@agentic/platform'

export default defineConfig({
  name: 'My Project',
  origin: {
    type: 'mcp',
    url: 'https://my-server.com/mcp'
  }
})
```

### JSON Configuration  

JSON configurations reference the platform schema for validation:

```json
{
  "$schema": "https://agentic.so/schema.json",
  "name": "My Project", 
  "origin": {
    "type": "mcp",
    "url": "https://my-server.com/mcp"
  }
}
```

**Sources**: [docs/publishing/guides/existing-openapi-service.mdx:88-102](), [docs/publishing/guides/existing-mcp-server.mdx:88-102]()

## Configuration Structure

The configuration system organizes settings into logical sections that control different aspects of project deployment and operation.

```mermaid
graph TB
    subgraph "Configuration Schema"
        Config[AgenticConfig]
        
        Config --> Basic[Basic Settings]
        Config --> Origin[Origin Configuration]
        Config --> Pricing[Pricing Configuration]
        Config --> Tools[Tool Configuration]
        Config --> Metadata[Metadata Configuration]
        
        Basic --> Name["name: string"]
        Basic --> Description["description?: string"]
        Basic --> Slug["slug?: string"]
        
        Origin --> OriginType["type: 'mcp' | 'openapi' | 'raw'"]
        Origin --> OriginURL["url: string"]
        Origin --> OriginSpec["spec?: string"]
        
        Pricing --> PricingPlans["pricingPlans: PricingPlan[]"]
        Pricing --> PricingIntervals["pricingIntervals: string[]"]
        Pricing --> DefaultRateLimit["defaultRateLimit: RateLimit"]
        
        Tools --> ToolConfigs["toolConfigs: ToolConfig[]"]
        
        Metadata --> Icon["icon?: string"]
        Metadata --> Readme["readme?: string"]
    end
```

**Sources**: [packages/platform/src/__snapshots__/load-agentic-config.test.ts.snap:3-42](), [packages/platform/src/__snapshots__/load-agentic-config.test.ts.snap:177-364]()

## Origin Configuration

The `origin` section defines the backend server that provides the actual tool implementations. The platform supports three origin types, each with specific configuration requirements.

### MCP Origin Servers

MCP (Model Context Protocol) servers expose tools through the MCP specification. The server must support the Streamable HTTP transport over HTTPS.

```typescript
origin: {
  type: 'mcp',
  url: 'https://my-mcp-server.com/mcp'
}
```

### OpenAPI Origin Services

OpenAPI services expose tools as REST API endpoints defined by an OpenAPI 3.x specification. The configuration requires both the service URL and the spec location.

```typescript
origin: {
  type: 'openapi', 
  url: 'https://my-api.com',
  spec: './openapi.json' // or 'https://my-api.com/openapi.json'
}
```

### Raw HTTP Origins

Raw HTTP origins provide basic HTTP endpoint proxying without specific protocol constraints.

```typescript
origin: {
  type: 'raw',
  url: 'https://my-service.com'
}
```

**Sources**: [packages/platform/src/__snapshots__/load-agentic-config.test.ts.snap:12-16](), [packages/platform/src/__snapshots__/load-agentic-config.test.ts.snap:54-58](), [packages/platform/src/__snapshots__/load-agentic-config.test.ts.snap:105-109]()

## Configuration Loading and Validation

The platform includes a comprehensive configuration loading system that validates settings and resolves relative paths and URLs.

```mermaid
graph TB
    subgraph "Configuration Loading Process"
        ConfigFile[agentic.config.ts/json]
        
        ConfigFile --> LoadAgenticConfig["loadAgenticConfig()"]
        
        LoadAgenticConfig --> ValidateSchema["Schema Validation"]
        LoadAgenticConfig --> ResolveSpec["Resolve OpenAPI Spec"]
        LoadAgenticConfig --> ValidateOrigin["Validate Origin URL"]
        LoadAgenticConfig --> ProcessMetadata["Process Metadata"]
        
        ValidateSchema --> ZodValidation["Zod Schema Validation"]
        ResolveSpec --> ValidateOpenAPISpec["validateOpenAPISpec()"]
        ProcessMetadata --> ResolveReadme["Resolve README files"]
        ProcessMetadata --> ResolveIcon["Resolve Icon files"]
        
        ValidateOrigin --> HTTPSCheck["HTTPS URL validation"]
        ValidateOrigin --> OriginTypeCheck["Origin type validation"]
        
        ZodValidation --> ValidatedConfig["Validated Configuration"]
        ValidateOpenAPISpec --> ValidatedConfig
        HTTPSCheck --> ValidatedConfig
        ResolveReadme --> ValidatedConfig
        ResolveIcon --> ValidatedConfig
    end
```

The configuration loader performs several validation steps:

| Validation Type | Description | Error Examples |
|----------------|-------------|----------------|
| Schema Validation | Validates against Zod schema | Invalid field types, missing required fields |
| Origin URL Validation | Ensures HTTPS URLs for origins | `Invalid originUrl: must be a valid https URL` |
| Slug Validation | Validates project slug format | `Invalid project slug` - must be kebab-case |
| Metadata Validation | Validates icon and README paths | `Invalid "readme" (must be a URL or a path to a local file)` |
| Pricing Validation | Validates pricing plan consistency | Duplicate pricing plan slugs, inconsistent line items |

**Sources**: [packages/platform/src/__snapshots__/load-agentic-config.test.ts.snap:367-407]()

## Tool Configuration

The `toolConfigs` array allows fine-grained control over individual tools, including caching, rate limiting, and pricing plan overrides.

```mermaid
graph TB
    subgraph "Tool Configuration Architecture"
        ToolConfig[ToolConfig]
        
        ToolConfig --> ToolName["name: string"]
        ToolConfig --> ToolEnabled["enabled?: boolean"]
        ToolConfig --> ToolPure["pure?: boolean"]
        ToolConfig --> ToolCache["cacheControl?: string"]
        ToolConfig --> ToolRateLimit["rateLimit?: RateLimit"]
        ToolConfig --> ToolReportUsage["reportUsage?: boolean"]
        ToolConfig --> ToolPricingOverrides["pricingPlanOverridesMap?: object"]
        ToolConfig --> ToolSchemaProps["inputSchemaAdditionalProperties?: boolean"]
        ToolConfig --> ToolExamples["examples?: ToolExample[]"]
        
        ToolPricingOverrides --> PlanOverride["PricingPlanToolOverride"]
        PlanOverride --> OverrideEnabled["enabled?: boolean"]
        PlanOverride --> OverrideUsage["reportUsage?: boolean"]
        PlanOverride --> OverrideRateLimit["rateLimit?: RateLimit"]
    end
```

### Tool Configuration Examples

The platform supports various tool configuration patterns:

| Configuration | Purpose | Example |
|--------------|---------|---------|
| Pure Tools | Enable aggressive caching | `{ name: 'get_user', pure: true }` |
| Disabled Tools | Hide tools from users | `{ name: 'admin_tool', enabled: false }` |
| Custom Rate Limits | Tool-specific rate limiting | `{ name: 'expensive_tool', rateLimit: { limit: 10, interval: 60 } }` |
| Plan Overrides | Different behavior per pricing plan | `{ name: 'premium_tool', pricingPlanOverridesMap: { free: { enabled: false } } }` |

**Sources**: [packages/platform/src/__snapshots__/load-agentic-config.test.ts.snap:273-363](), [docs/publishing/config/tool-config.mdx:96-113]()

## Pricing Configuration

The pricing system supports complex subscription models with multiple pricing plans, line items, and billing schemes.

```mermaid
graph TB
    subgraph "Pricing Configuration Structure"
        PricingConfig[Pricing Configuration]
        
        PricingConfig --> PricingPlans["pricingPlans[]"]
        PricingConfig --> PricingIntervals["pricingIntervals[]"]
        PricingConfig --> DefaultRateLimit["defaultRateLimit"]
        
        PricingPlans --> PricingPlan[PricingPlan]
        PricingPlan --> PlanName["name: string"]
        PricingPlan --> PlanSlug["slug: string"]
        PricingPlan --> PlanInterval["interval?: string"]
        PricingPlan --> PlanRateLimit["rateLimit?: RateLimit"]
        PricingPlan --> PlanLineItems["lineItems[]"]
        
        PlanLineItems --> LineItem[PricingPlanLineItem]
        LineItem --> ItemSlug["slug: string"]
        LineItem --> ItemUsageType["usageType: 'licensed' | 'metered'"]
        LineItem --> ItemAmount["amount?: number"]
        LineItem --> ItemBillingScheme["billingScheme?: string"]
        LineItem --> ItemTiers["tiers?: Tier[]"]
    end
```

### Pricing Plan Types

The platform supports different pricing models:

- **Licensed Line Items**: Fixed monthly/yearly fees (e.g., base subscription)
- **Metered Line Items**: Usage-based billing (e.g., per API request)
- **Tiered Billing**: Different rates based on usage volume
- **Free Plans**: Zero-cost plans with rate limiting

**Sources**: [packages/platform/src/__snapshots__/load-agentic-config.test.ts.snap:196-291](), [packages/platform/src/__snapshots__/load-agentic-config.test.ts.snap:395-407]()

## Rate Limiting Configuration

Rate limiting operates at multiple levels with different enforcement modes and scopes.

```mermaid
graph TB
    subgraph "Rate Limiting Architecture"
        RateLimitConfig[Rate Limit Configuration]
        
        RateLimitConfig --> GlobalDefault["defaultRateLimit"]
        RateLimitConfig --> PlanRateLimits["Pricing Plan Rate Limits"]
        RateLimitConfig --> ToolRateLimits["Tool-Specific Rate Limits"]
        
        GlobalDefault --> RateLimit[RateLimit]
        PlanRateLimits --> RateLimit
        ToolRateLimits --> RateLimit
        
        RateLimit --> RLEnabled["enabled: boolean"]
        RateLimit --> RLInterval["interval: number | string"]
        RateLimit --> RLLimit["limit: number"]
        RateLimit --> RLMode["mode?: 'strict' | 'approximate'"]
        
        RLMode --> StrictMode["Strict: Precise, slower"]
        RLMode --> ApproxMode["Approximate: Faster, less precise (default)"]
    end
```

### Rate Limit Hierarchy

Rate limits are applied in order of precedence:

1. **Tool-specific rate limits** (highest priority)
2. **Pricing plan rate limits** 
3. **Default rate limits** (lowest priority)

**Sources**: [packages/platform/src/__snapshots__/load-agentic-config.test.ts.snap:30-36](), [docs/publishing/config/rate-limits.mdx:10-37]()

## Metadata Configuration

The metadata section handles visual and documentation assets for projects in the marketplace.

### Icon Configuration

Icons can be specified as URLs or local file paths. Local files are automatically converted to data URLs during configuration loading:

```typescript
// URL reference
icon: 'https://example.com/icon.svg'

// Local file (converted to data URL)
icon: './assets/icon.svg'
```

### README Configuration  

README files support both local paths and remote URLs:

```typescript
// Local markdown file
readme: './README.md'

// Remote URL
readme: 'https://raw.githubusercontent.com/user/repo/main/README.md'
```

**Sources**: [packages/platform/src/__snapshots__/load-agentic-config.test.ts.snap:417-449](), [packages/platform/src/__snapshots__/load-agentic-config.test.ts.snap:460-492]()

## Configuration Validation Errors

The platform provides detailed error messages for common configuration issues:

| Error Category | Example Error | Resolution |
|---------------|---------------|------------|
| Schema Validation | `Expected string at "name"` | Ensure required fields have correct types |
| URL Validation | `Invalid originUrl: must be a valid https URL` | Use HTTPS URLs for origin servers |
| Slug Validation | `Invalid project slug` | Use kebab-case format (e.g., "my-project") |
| File Resolution | `Invalid "readme" (must be a URL or a path to a local file)` | Verify file paths exist |
| Pricing Consistency | `Invalid pricingPlans: duplicate PricingPlan slugs` | Ensure unique pricing plan identifiers |

**Sources**: [packages/platform/src/__snapshots__/load-agentic-config.test.ts.snap:367-407]()

---

# Page: MCP Server Development

# MCP Server Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/contact.mdx](docs/contact.mdx)
- [docs/media/example-usage.png](docs/media/example-usage.png)
- [docs/publishing/config/auth.mdx](docs/publishing/config/auth.mdx)
- [docs/publishing/config/caching.mdx](docs/publishing/config/caching.mdx)
- [docs/publishing/config/rate-limits.mdx](docs/publishing/config/rate-limits.mdx)
- [docs/publishing/config/tool-config.mdx](docs/publishing/config/tool-config.mdx)
- [docs/publishing/guides/existing-mcp-server.mdx](docs/publishing/guides/existing-mcp-server.mdx)
- [docs/publishing/guides/existing-openapi-service.mdx](docs/publishing/guides/existing-openapi-service.mdx)
- [docs/publishing/guides/py-fastmcp.mdx](docs/publishing/guides/py-fastmcp.mdx)
- [docs/publishing/guides/ts-fastmcp.mdx](docs/publishing/guides/ts-fastmcp.mdx)
- [docs/publishing/guides/ts-mcp-hono.mdx](docs/publishing/guides/ts-mcp-hono.mdx)
- [docs/publishing/guides/ts-openapi-hono.mdx](docs/publishing/guides/ts-openapi-hono.mdx)
- [docs/publishing/origin/index.mdx](docs/publishing/origin/index.mdx)
- [examples/mcp-servers/search/agentic.config.ts](examples/mcp-servers/search/agentic.config.ts)
- [examples/mcp-servers/xmcp/.gitignore](examples/mcp-servers/xmcp/.gitignore)
- [examples/mcp-servers/xmcp/agentic.config.ts](examples/mcp-servers/xmcp/agentic.config.ts)
- [examples/mcp-servers/xmcp/package.json](examples/mcp-servers/xmcp/package.json)
- [examples/mcp-servers/xmcp/src/tools/greet.ts](examples/mcp-servers/xmcp/src/tools/greet.ts)
- [examples/mcp-servers/xmcp/tsconfig.json](examples/mcp-servers/xmcp/tsconfig.json)
- [examples/mcp-servers/xmcp/vercel.json](examples/mcp-servers/xmcp/vercel.json)
- [examples/mcp-servers/xmcp/xmcp-env.d.ts](examples/mcp-servers/xmcp/xmcp-env.d.ts)
- [examples/mcp-servers/xmcp/xmcp.config.ts](examples/mcp-servers/xmcp/xmcp.config.ts)
- [examples/mcp-servers/xmcp/xmcp.svg](examples/mcp-servers/xmcp/xmcp.svg)

</details>



This document covers the development of Model Context Protocol (MCP) servers for deployment on the Agentic platform. MCP servers provide AI agents with tools and capabilities through the standardized MCP protocol. For information about publishing existing OpenAPI services, see [OpenAPI Service Development](#4.4). For general configuration options, see [Configuration](#4.2).

## MCP Server Overview

MCP servers in the Agentic platform provide tools that AI agents can invoke through the Model Context Protocol. Unlike OpenAPI services, MCP servers communicate using MCP's native protocol with support for tools, resources, and prompts.

```mermaid
graph TB
    subgraph "MCP Server Development Flow"
        Developer["Developer"]
        Framework["MCP Framework<br/>(Hono, FastMCP, XMCP)"]
        Server["MCP Server<br/>Tools + Resources"]
        Config["agentic.config.ts<br/>origin.type: 'mcp'"]
        Deploy["Remote Deployment<br/>HTTPS + Streamable HTTP"]
        Gateway["Agentic MCP Gateway"]
    end
    
    Developer --> Framework
    Framework --> Server
    Server --> Config
    Config --> Deploy
    Deploy --> Gateway
    
    subgraph "MCP Protocol"
        Tools["Tool Definitions<br/>inputSchema + execute"]
        Resources["Resources<br/>(optional)"]
        Prompts["Prompts<br/>(optional)"]
    end
    
    Server --> Tools
    Server --> Resources
    Server --> Prompts
```

**Sources:** [docs/publishing/guides/existing-mcp-server.mdx:1-365](), [docs/publishing/guides/ts-mcp-hono.mdx:1-103]()

## Framework Options

The Agentic platform supports multiple MCP server frameworks, each with different development approaches and deployment targets.

### Hono MCP Framework

Hono provides MCP support through the `@hono/mcp` middleware, offering flexibility for various deployment platforms.

```mermaid
graph LR
    subgraph "Hono MCP Stack"
        HonoFramework["Hono Framework"]
        MCPMiddleware["@hono/mcp"]
        MCPServer["McpServer"]
        Transport["StreamableHTTPTransport"]
    end
    
    HonoFramework --> MCPMiddleware
    MCPMiddleware --> MCPServer
    MCPServer --> Transport
    
    subgraph "Dependencies"
        HonoDeps["hono<br/>@hono/node-server<br/>@hono/mcp<br/>@modelcontextprotocol/sdk"]
    end
    
    subgraph "Deployment Targets"
        NodeJS["Node.js"]
        CloudflareWorkers["Cloudflare Workers"]
        Vercel["Vercel"]
        Other["Other Platforms"]
    end
    
    HonoFramework --> NodeJS
    HonoFramework --> CloudflareWorkers
    HonoFramework --> Vercel
    HonoFramework --> Other
```

Key components from the Hono approach:
- `McpServer` from `@modelcontextprotocol/sdk/server/mcp.js`
- `StreamableHTTPTransport` from `@hono/mcp`
- Tool registration via `mcpServer.registerTool(name, schema, handler)`

**Sources:** [docs/publishing/guides/ts-mcp-hono.mdx:35-81]()

### FastMCP Framework

FastMCP provides a simplified TypeScript framework specifically designed for MCP server development.

```mermaid
graph TB
    subgraph "FastMCP Architecture"
        FastMCPClass["FastMCP Class"]
        ToolDef["Tool Definition<br/>addTool()"]
        HTTPStream["HTTP Stream Transport<br/>transportType: 'httpStream'"]
    end
    
    FastMCPClass --> ToolDef
    ToolDef --> HTTPStream
    
    subgraph "Tool Structure"
        ToolName["name: string"]
        ToolDesc["description: string"]
        ToolParams["parameters: Schema"]
        ToolExecute["execute: async function"]
    end
    
    ToolDef --> ToolName
    ToolDef --> ToolDesc
    ToolDef --> ToolParams
    ToolDef --> ToolExecute
```

FastMCP server configuration requires the `transportType: 'httpStream'` option to use the Streamable HTTP transport compatible with Agentic's gateway.

**Sources:** [docs/publishing/guides/ts-fastmcp.mdx:35-64]()

### XMCP Framework

XMCP provides a file-based approach to MCP server development with automatic tool discovery.

```mermaid
graph TB
    subgraph "XMCP Structure"
        XMCPConfig["xmcp.config.ts<br/>XmcpConfig"]
        ToolsDir["src/tools/<br/>Tool Files"]
        AgentricConfig["agentic.config.ts<br/>Deployment Config"]
    end
    
    subgraph "Tool File Structure"
        Schema["schema: zod schema"]
        Metadata["metadata: tool info"]
        DefaultExport["default: async function"]
    end
    
    XMCPConfig --> ToolsDir
    ToolsDir --> Schema
    ToolsDir --> Metadata
    ToolsDir --> DefaultExport
    ToolsDir --> AgentricConfig
```

XMCP tools are defined in individual files under `src/tools/` with exported `schema`, `metadata`, and default function.

**Sources:** [examples/mcp-servers/xmcp/src/tools/greet.ts:1-29](), [examples/mcp-servers/xmcp/xmcp.config.ts:1-10]()

## Configuration Requirements

All MCP servers deployed to Agentic require specific configuration in `agentic.config.ts` regardless of the underlying framework.

### Basic MCP Configuration

```typescript
// agentic.config.ts structure for MCP servers
defineConfig({
  name: string,
  description: string,
  origin: {
    type: 'mcp',
    url: string  // Remote HTTPS URL
  }
})
```

### Complete Configuration Example

The search example demonstrates a production-ready MCP server configuration:

```mermaid
graph TB
    subgraph "Configuration Structure"
        BasicInfo["name, slug, description<br/>icon, sourceUrl, homepageUrl"]
        Origin["origin.type: 'mcp'<br/>origin.url: HTTPS endpoint"]
        ToolConfigs["toolConfigs[]<br/>cacheControl settings"]
        PricingPlans["pricingPlans[]<br/>Free + Standard tiers"]
    end
    
    subgraph "Tool Configuration"
        ToolName["name: 'search'"]
        CacheControl["cacheControl: HTTP headers"]
    end
    
    subgraph "Pricing Structure"
        FreeTier["Free: 10 requests/day<br/>unitAmount: 0"]
        StandardTier["Standard: Tiered pricing<br/>Rate limits: 100/second"]
    end
    
    BasicInfo --> Origin
    Origin --> ToolConfigs
    ToolConfigs --> ToolName
    ToolConfigs --> CacheControl
    ToolConfigs --> PricingPlans
    PricingPlans --> FreeTier
    PricingPlans --> StandardTier
```

**Sources:** [examples/mcp-servers/search/agentic.config.ts:1-87]()

## Development Workflow

The MCP server development process follows a consistent pattern across all supported frameworks.

### Development Steps

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Framework as MCP Framework
    participant Server as Local Server
    participant Agentic as Agentic Platform
    
    Dev->>Framework: Install dependencies
    Dev->>Framework: Create MCP server
    Dev->>Framework: Define tools + handlers
    Dev->>Server: Start local development
    Dev->>Server: Test MCP endpoints
    Dev->>Agentic: Deploy to remote host
    Dev->>Agentic: Configure agentic.config.ts
    Dev->>Agentic: agentic deploy
```

### Tool Definition Pattern

All MCP frameworks follow a similar pattern for defining tools:

```mermaid
graph LR
    subgraph "Tool Definition Components"
        ToolName["Tool Name<br/>(unique identifier)"]
        InputSchema["Input Schema<br/>(parameters validation)"]
        Description["Description<br/>(for AI understanding)"]
        Handler["Handler Function<br/>(execution logic)"]
    end
    
    ToolName --> InputSchema
    InputSchema --> Description
    Description --> Handler
    
    subgraph "Output Format"
        MCPResponse["MCP Response<br/>content: TextContent[]"]
    end
    
    Handler --> MCPResponse
```

**Sources:** [docs/publishing/guides/ts-mcp-hono.mdx:53-72](), [docs/publishing/guides/ts-fastmcp.mdx:46-56]()

## Deployment Process

MCP servers must be deployed to publicly accessible HTTPS endpoints before integration with Agentic.

### Remote Deployment Requirements

```mermaid
graph TB
    subgraph "Deployment Requirements"
        HTTPS["HTTPS URL Required<br/>(no HTTP allowed)"]
        StreamableHTTP["Streamable HTTP Transport<br/>(MCP over HTTP)"]
        PublicAccess["Public Internet Access<br/>(no localhost/private IPs)"]
    end
    
    subgraph "Supported Platforms"
        CloudflareWorkers["Cloudflare Workers"]
        Vercel["Vercel"]
        Render["Render"]
        Railway["Railway/Porter"]
        FlyIO["Fly.io"]
        CloudProviders["AWS/GCP/Azure"]
    end
    
    HTTPS --> CloudflareWorkers
    StreamableHTTP --> Vercel
    PublicAccess --> Render
    HTTPS --> Railway
    StreamableHTTP --> FlyIO
    PublicAccess --> CloudProviders
```

### Integration with Agentic

Once deployed, MCP servers integrate with Agentic through the deployment workflow:

```mermaid
sequenceDiagram
    participant CLI as Agentic CLI
    participant API as Agentic API
    participant Gateway as MCP Gateway
    participant Origin as Origin MCP Server
    
    CLI->>API: agentic deploy
    API->>Origin: Validate MCP endpoint
    API->>API: Extract tool definitions
    API->>Gateway: Configure routing
    Gateway->>Origin: Proxy MCP requests
    Origin->>Gateway: Return MCP responses
    Gateway->>API: Track usage metrics
```

The gateway handles request routing, rate limiting, caching, and usage tracking while maintaining MCP protocol compatibility.

**Sources:** [docs/publishing/guides/existing-mcp-server.mdx:125-298](), [docs/publishing/guides/ts-mcp-hono.mdx:89-102]()

---

# Page: OpenAPI Service Development

# OpenAPI Service Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contact.mdx](docs/contact.mdx)
- [docs/media/example-usage.png](docs/media/example-usage.png)
- [docs/publishing/config/auth.mdx](docs/publishing/config/auth.mdx)
- [docs/publishing/config/caching.mdx](docs/publishing/config/caching.mdx)
- [docs/publishing/config/rate-limits.mdx](docs/publishing/config/rate-limits.mdx)
- [docs/publishing/config/tool-config.mdx](docs/publishing/config/tool-config.mdx)
- [docs/publishing/guides/existing-mcp-server.mdx](docs/publishing/guides/existing-mcp-server.mdx)
- [docs/publishing/guides/existing-openapi-service.mdx](docs/publishing/guides/existing-openapi-service.mdx)
- [docs/publishing/guides/py-fastmcp.mdx](docs/publishing/guides/py-fastmcp.mdx)
- [docs/publishing/guides/ts-fastmcp.mdx](docs/publishing/guides/ts-fastmcp.mdx)
- [docs/publishing/guides/ts-mcp-hono.mdx](docs/publishing/guides/ts-mcp-hono.mdx)
- [docs/publishing/guides/ts-openapi-hono.mdx](docs/publishing/guides/ts-openapi-hono.mdx)
- [docs/publishing/origin/index.mdx](docs/publishing/origin/index.mdx)

</details>



This document covers how to develop and publish OpenAPI services to the Agentic platform. It explains the requirements, configuration, and workflow for exposing REST APIs as LLM tools through the Agentic gateway.

For information about publishing existing MCP servers, see [MCP Server Development](#4.3). For general configuration options, see [Configuration](#4.2).

## Overview

The Agentic platform supports publishing existing OpenAPI 3.x services as LLM tools. Each OpenAPI operation becomes an available tool, with the `operationId` serving as the tool name. The platform provides caching, rate limiting, authentication, and billing on top of your origin service.

### OpenAPI Service Flow

```mermaid
flowchart TD
    Dev["Developer"] --> Config["agentic.config.ts"]
    Config --> CLI["agentic deploy"]
    
    subgraph "Origin Server"
        API["OpenAPI Service"]
        Spec["openapi.json"]
        API --> Spec
    end
    
    CLI --> Gateway["Agentic Gateway"]
    Gateway --> |"Fetches spec"| Spec
    Gateway --> |"Proxies requests"| API
    
    subgraph "Generated Tools"
        Tool1["tool: operationId1"]
        Tool2["tool: operationId2"]
        Tool3["tool: operationId3"]
    end
    
    Gateway --> Tool1
    Gateway --> Tool2
    Gateway --> Tool3
    
    Consumer["LLM Applications"] --> Tool1
    Consumer --> Tool2
    Consumer --> Tool3
```

**Sources:** [docs/publishing/guides/existing-openapi-service.mdx:1-373]()

## Configuration Requirements

### Origin Server Configuration

OpenAPI services are configured in `agentic.config.ts` with the `openapi` origin type:

```typescript
import { defineConfig } from '@agentic/platform'

export default defineConfig({
  name: 'My API Service',
  description: 'REST API for data processing',
  origin: {
    type: 'openapi',
    url: 'https://api.example.com',
    spec: 'https://api.example.com/openapi.json'
  }
})
```

The configuration requires three key components:

| Field | Type | Description |
|-------|------|-------------|
| `type` | `"openapi"` | Identifies this as an OpenAPI service |
| `url` | `string` | Base URL of the deployed service (HTTPS required) |
| `spec` | `string` | Path or URL to the OpenAPI specification |

**Sources:** [docs/publishing/guides/existing-openapi-service.mdx:90-102](), [docs/publishing/guides/existing-openapi-service.mdx:110-121]()

### OpenAPI Specification Requirements

The OpenAPI specification must meet these requirements:

- **Version**: OpenAPI 3.0 or 3.1
- **OperationIds**: Each operation must have a unique `operationId`
- **HTTPS**: The service must be accessible via secure HTTP
- **Public Access**: The service must be publicly accessible from the internet

### Tool Generation from OperationIds

```mermaid
graph TB
    subgraph "OpenAPI Specification"
        Op1["POST /search<br/>operationId: 'search'"]
        Op2["GET /users/{id}<br/>operationId: 'getUser'"]
        Op3["POST /users<br/>operationId: 'createUser'"]
    end
    
    subgraph "Agentic Gateway Processing"
        Parser["OpenAPI Parser"]
        Validator["Schema Validator"]
        Generator["Tool Generator"]
        
        Parser --> Validator
        Validator --> Generator
    end
    
    subgraph "Generated Tools"
        Tool1["Tool: 'search'<br/>inputSchema: SearchParams<br/>outputSchema: SearchResults"]
        Tool2["Tool: 'getUser'<br/>inputSchema: {id: string}<br/>outputSchema: User"]
        Tool3["Tool: 'createUser'<br/>inputSchema: CreateUserParams<br/>outputSchema: User"]
    end
    
    Op1 --> Parser
    Op2 --> Parser
    Op3 --> Parser
    
    Generator --> Tool1
    Generator --> Tool2
    Generator --> Tool3
```

**Sources:** [docs/publishing/guides/existing-openapi-service.mdx:169-219]()

## Development Approaches

### Using Existing OpenAPI Services

For services that already have OpenAPI specifications, the process is straightforward:

1. Ensure the service is deployed with HTTPS
2. Verify the OpenAPI spec is accessible
3. Create the Agentic configuration
4. Deploy using the CLI

**Sources:** [docs/publishing/guides/existing-openapi-service.mdx:56-61]()

### Creating New Services with Hono

For new services, the platform recommends using Hono with OpenAPI support:

```mermaid
flowchart LR
    subgraph "Development Stack"
        Hono["Hono Framework"]
        ZodOpenAPI["@hono/zod-openapi"]
        Zod["Zod Validation"]
        
        Hono --> ZodOpenAPI
        ZodOpenAPI --> Zod
    end
    
    subgraph "Generated Artifacts"
        Routes["HTTP Routes"]
        Schema["JSON Schema"]
        Spec["OpenAPI Spec"]
        
        ZodOpenAPI --> Routes
        ZodOpenAPI --> Schema
        ZodOpenAPI --> Spec
    end
    
    subgraph "Deployment"
        NodeServer["@hono/node-server"]
        CloudflareWorkers["Cloudflare Workers"]
        Vercel["Vercel Functions"]
        
        Routes --> NodeServer
        Routes --> CloudflareWorkers
        Routes --> Vercel
    end
```

The Hono approach uses `createRoute` to define operations with automatic OpenAPI generation:

```typescript
const echoRoute = createRoute({
  description: 'Echoes the request body',
  operationId: 'echo', // This becomes the tool name
  method: 'post',
  path: '/echo',
  request: {
    body: {
      content: {
        'application/json': {
          schema: z.object({}).passthrough()
        }
      }
    }
  },
  responses: {
    200: {
      description: 'Echoed request body',
      content: {
        'application/json': {
          schema: z.object({}).passthrough()
        }
      }
    }
  }
})
```

**Sources:** [docs/publishing/guides/ts-openapi-hono.mdx:45-70]()

## Publishing Workflow

### Gateway Integration Architecture

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant CLI as "agentic CLI"
    participant Gateway as "Agentic Gateway"
    participant Origin as "Origin Server"
    participant Consumer as "LLM Consumer"
    
    Note over Dev, Consumer: Publishing Phase
    Dev->>CLI: agentic deploy
    CLI->>Gateway: Upload configuration
    Gateway->>Origin: Fetch OpenAPI spec
    Origin->>Gateway: Return specification
    Gateway->>Gateway: Generate tool definitions
    Gateway->>CLI: Return deployment info
    
    Note over Dev, Consumer: Consumption Phase
    Consumer->>Gateway: Call tool 'search'
    Gateway->>Gateway: Apply rate limits & caching
    Gateway->>Origin: Forward HTTP request
    Origin->>Gateway: Return response
    Gateway->>Gateway: Track usage for billing
    Gateway->>Consumer: Return tool result
```

### Deployment Process

The deployment process involves several steps handled by the `agentic` CLI:

1. **Configuration Validation**: Verify `agentic.config.ts` syntax and required fields
2. **Specification Fetching**: Download and validate the OpenAPI specification  
3. **Tool Generation**: Create tool definitions from `operationId` fields
4. **Gateway Registration**: Register the service with routing and middleware
5. **Deployment Creation**: Generate immutable deployment with unique hash

The CLI command `agentic deploy` creates preview deployments that don't affect published versions until explicitly published with `agentic publish`.

**Sources:** [docs/publishing/guides/existing-openapi-service.mdx:127-135]()

## Tool Configuration

### Advanced Tool Settings

OpenAPI tools can be customized using the `toolConfigs` array:

```typescript
export default defineConfig({
  // ... other config
  toolConfigs: [
    {
      name: 'search', // Must match operationId
      cacheControl: 'public, max-age=60, s-maxage=60 stale-while-revalidate=10',
      rateLimit: {
        enabled: true,
        interval: '1m',
        limit: 100
      },
      reportUsage: true
    }
  ]
})
```

### Schema Validation Options

The platform provides options to control JSON schema validation:

| Option | Default | Description |
|--------|---------|-------------|
| `inputSchemaAdditionalProperties` | `true` | Allow extra properties in tool inputs |
| `outputSchemaAdditionalProperties` | `true` | Allow extra properties in tool outputs |

**Sources:** [docs/publishing/config/tool-config.mdx:73-89]()

## Gateway Features

### Caching Integration

```mermaid
graph TD
    subgraph "Request Flow"
        Request["LLM Tool Call"] --> Cache["Edge Cache Check"]
        Cache --> |"Cache Miss"| Origin["Origin Server"]
        Cache --> |"Cache Hit"| Response["Cached Response"]
        Origin --> Store["Store in Cache"]
        Store --> Response
    end
    
    subgraph "Cache Configuration"
        Pure["pure: true<br/>(aggressive caching)"]
        Custom["cacheControl: 'max-age=60'<br/>(custom headers)"]
        Disabled["cacheControl: 'no-cache'<br/>(disabled)"]
    end
    
    Pure --> Cache
    Custom --> Cache
    Disabled --> Cache
```

The gateway provides Cloudflare-powered edge caching with tool-specific configuration. Cache keys are generated from normalized tool inputs, ensuring identical requests return cached responses.

**Sources:** [docs/publishing/config/caching.mdx:1-95]()

### Rate Limiting and Billing

The platform implements durable rate limiting and usage-based billing:

- **Rate Limits**: Configurable per tool and pricing plan
- **Usage Tracking**: Automatic metering for billing integration
- **Stripe Integration**: Seamless subscription management

**Sources:** [docs/publishing/config/rate-limits.mdx:1-83]()

## Testing and Validation

### Admin Dashboard Testing

After deployment, services can be tested through the admin dashboard at the `adminUrl` returned by `agentic deploy`. The dashboard provides:

- Interactive tool testing interface
- Code examples for multiple SDKs
- HTTP request/response inspection
- Usage analytics and monitoring

### HTTP Testing Examples

Tools can be tested directly via HTTP endpoints:

```bash
# Using cURL
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"query": "example search"}' \
  https://gateway.agentic.so/mcp/search/search

# Using HTTPie  
http https://gateway.agentic.so/mcp/search/search query='example search'
```

**Sources:** [docs/publishing/guides/existing-openapi-service.mdx:308-342]()

---

# Page: Pricing and Billing

# Pricing and Billing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/public/bg.png](apps/web/public/bg.png)
- [apps/web/src/app/app/app-dashboard.tsx](apps/web/src/app/app/app-dashboard.tsx)
- [apps/web/src/app/marketplace/projects/[namespace]/[project-slug]/marketplace-public-project-detail.tsx](apps/web/src/app/marketplace/projects/[namespace]/[project-slug]/marketplace-public-project-detail.tsx)
- [apps/web/src/components/app-consumers-list.tsx](apps/web/src/components/app-consumers-list.tsx)
- [apps/web/src/components/app-projects-list.tsx](apps/web/src/components/app-projects-list.tsx)
- [apps/web/src/components/footer/dynamic.tsx](apps/web/src/components/footer/dynamic.tsx)
- [apps/web/src/components/project-pricing-plans/index.tsx](apps/web/src/components/project-pricing-plans/index.tsx)
- [apps/web/src/components/project-pricing-plans/project-pricing-plan.tsx](apps/web/src/components/project-pricing-plans/project-pricing-plan.tsx)
- [apps/web/src/components/ui/collapsible.tsx](apps/web/src/components/ui/collapsible.tsx)
- [apps/web/src/lib/utils.test.ts](apps/web/src/lib/utils.test.ts)
- [apps/web/src/lib/utils.ts](apps/web/src/lib/utils.ts)
- [fixtures/valid/basic-mcp/agentic.config.ts](fixtures/valid/basic-mcp/agentic.config.ts)
- [packages/platform/src/validate-pricing.ts](packages/platform/src/validate-pricing.ts)
- [packages/types/src/agentic-project-config.test.ts](packages/types/src/agentic-project-config.test.ts)
- [packages/types/src/pricing.test.ts](packages/types/src/pricing.test.ts)
- [packages/types/src/pricing.ts](packages/types/src/pricing.ts)
- [packages/types/src/rate-limit.test.ts](packages/types/src/rate-limit.test.ts)
- [packages/types/src/utils.ts](packages/types/src/utils.ts)

</details>



This document covers how to configure pricing plans and set up Stripe integration for monetizing AI tools published to the Agentic marketplace. It explains the declarative pricing configuration system, Stripe subscription management, usage tracking, and billing workflows.

For information about deploying and publishing tools, see [Getting Started](#4.1). For details about tool-specific billing configuration, see [Tool Config](#4.4).

## Pricing Plan Configuration

Agentic uses a declarative pricing model defined in `agentic.config.ts` that supports both fixed and usage-based billing through Stripe subscriptions. Pricing plans consist of line items that can be either `licensed` (fixed recurring fees) or `metered` (usage-based charges).

### Pricing Plan Structure

```mermaid
graph TB
    Config["agentic.config.ts"] --> PricingPlans["pricingPlans[]"]
    PricingPlans --> Plan["PricingPlan"]
    Plan --> Meta["Plan Metadata<br/>(name, slug, interval)"]
    Plan --> LineItems["lineItems[]"]
    Plan --> RateLimit["rateLimit"]
    Plan --> Trial["trialPeriodDays"]
    Plan --> Features["features[]"]
    Plan --> Description["description"]
    
    LineItems --> Licensed["Licensed LineItem<br/>(Fixed Fee)"]
    LineItems --> Metered["Metered LineItem<br/>(Usage-Based)"]
    
    Licensed --> LicensedProps["usageType: 'licensed'<br/>amount: number"]
    Metered --> MeteredProps["usageType: 'metered'<br/>billingScheme: 'per_unit' | 'tiered'"]
    
    MeteredProps --> PerUnit["Per Unit<br/>unitAmount: number<br/>transformQuantity?"]
    MeteredProps --> Tiered["Tiered<br/>tiers[], tiersMode<br/>graduated | volume"]
```

### Pricing Display Components

The platform includes React components for displaying pricing plans in the marketplace:

- `ProjectPricingPlans`: Main container component that renders all pricing plans for a project
- `ProjectPricingPlan`: Individual pricing plan display with subscription buttons
- `pricingAmountToFixedString()`: Utility function that converts Stripe amounts (cents) to formatted dollar strings

The pricing display automatically handles different billing schemes, rate limits, trial periods, and subscription states.

Sources: [packages/types/src/pricing.ts:1-670](), [apps/web/src/components/project-pricing-plans/project-pricing-plan.tsx:1-254](), [apps/web/src/components/project-pricing-plans/index.tsx:1-76](), [apps/web/src/lib/utils.ts:15-31]()

### Line Item Types

Pricing plans contain line items with specific slugs that determine billing behavior:

| Slug | Type | Purpose | Validation Rules |
|------|------|---------|------------------|
| `base` | Licensed | Fixed subscription fee | Must use `licensed` usage type |
| `requests` | Metered | Usage-based billing per API request | Must use `metered` usage type |
| `custom-*` | Either | Tool-specific billing metrics | Must start with `custom-` prefix |

### Billing Schemes for Metered Line Items

Metered line items support two billing schemes:

**Per Unit Billing** (`billingScheme: 'per_unit'`):
- Fixed price per usage unit specified in `unitAmount`
- Optional `transformQuantity` to divide usage before billing
- Example: $0.50 per API request

**Tiered Billing** (`billingScheme: 'tiered'`):
- Multiple pricing tiers with different rates
- Supports `graduated` (successive pricing) or `volume` (tier-based) modes
- Tiers can use `unitAmount` (per-unit) or `flatAmount` (fixed fee) pricing

The `requests` line item automatically tracks tool usage for metered billing, while custom line items require manual usage reporting through the Stripe API.

Sources: [packages/types/src/pricing.ts:139-268](), [packages/platform/src/validate-pricing.ts:119-188]()

## Stripe Integration Architecture

The platform integrates with Stripe to handle subscription billing, customer management, and usage tracking through a webhook-driven architecture.

```mermaid
graph TB
    subgraph "Agentic Platform"
        Config["agentic.config.ts<br/>Pricing Configuration"]
        Deploy["agentic deploy<br/>Deployment Creation"]
        UpsertResources["upsertStripePricingResources()"]
        
        subgraph "Database"
            Projects["projects<br/>stripeProductIdMap<br/>stripePriceIdMap"]
            Consumers["consumers<br/>stripeSubscriptionId<br/>stripeStatus"]
            Users["users<br/>stripeCustomerId"]
        end
        
        subgraph "API Endpoints"
            CheckoutAPI["/api/v1/consumers/:id/checkout"]
            WebhookAPI["/api/v1/webhooks/stripe"]
        end
    end
    
    subgraph "Stripe"
        Products["Products"]
        Prices["Prices"] 
        Customers["Customers"]
        Subscriptions["Subscriptions"]
        Meters["Meters<br/>(for metered billing)"]
        Webhooks["Webhooks"]
    end
    
    Config --> Deploy
    Deploy --> UpsertResources
    UpsertResources --> Products
    UpsertResources --> Prices
    UpsertResources --> Meters
    
    CheckoutAPI --> Customers
    CheckoutAPI --> Subscriptions
    
    Webhooks --> WebhookAPI
    WebhookAPI --> Consumers
    WebhookAPI --> syncConsumerWithStripeSubscription
```

Sources: [apps/api/src/lib/billing/upsert-stripe-pricing-resources.ts](), [apps/api/src/api-v1/webhooks/stripe-webhook.ts:1-50]()

### Resource Management

When deployments are created, the platform automatically creates corresponding Stripe resources:

- **Products**: One per pricing plan line item
- **Prices**: Configured based on `usageType`, `billingScheme`, and `amount`/`unitAmount` 
- **Meters**: Created for metered line items to track usage
- **Customers**: Created when users sign up
- **Subscriptions**: Created when customers subscribe to pricing plans

Sources: [apps/api/src/db/lib/get-stripe-price-id-for-pricing-plan-line-item.ts]()

## Subscription Management Flow

The subscription lifecycle is managed through Stripe Checkout sessions and webhook events that synchronize subscription state with the Agentic database. The marketplace UI handles authentication, plan selection, and checkout redirection.

### Marketplace Subscription Flow

```mermaid
sequenceDiagram
    participant User
    participant MarketplaceUI as "marketplace-public-project-detail.tsx"
    participant API as "API Service"
    participant Stripe
    participant Gateway as "Gateway"
    
    User->>MarketplaceUI: Click "Subscribe to Plan"
    MarketplaceUI->>MarketplaceUI: onSubscribe(pricingPlanSlug)
    
    alt User not authenticated
        MarketplaceUI->>MarketplaceUI: router.push('/signup?next=...')
    else User authenticated
        MarketplaceUI->>API: createConsumerCheckoutSession()
        API->>API: createStripeCheckoutSession()
        API->>Stripe: Create Checkout Session
        Stripe-->>API: session.url
        API-->>MarketplaceUI: checkoutSession.url
        MarketplaceUI->>Stripe: router.push(checkoutSession.url)
    end
    
    User->>Stripe: Complete Payment
    Stripe->>API: checkout.session.completed webhook
    API->>API: syncConsumerWithStripeSubscription()
    API->>API: Update consumer.stripeStatus
    API->>API: Update consumer._stripeSubscriptionItemIdMap
    
    User->>Gateway: Make Tool Calls
    Gateway->>Gateway: Check consumer.isStripeSubscriptionActive
    Gateway->>Stripe: Report Usage (for metered items)
    
    Stripe->>API: customer.subscription.updated webhook
    API->>API: syncConsumerWithStripeSubscription()
```

### UI Subscription States

The marketplace pricing display handles different subscription states:

- **Not subscribed**: Shows subscription buttons for all plans
- **Currently subscribed**: Disables button for active plan, shows "Currently subscribed to..." 
- **Loading checkout**: Shows loading spinner during Stripe redirect
- **Checkout canceled**: Returns user to pricing page with cancellation message

Sources: [apps/web/src/app/marketplace/projects/[namespace]/[project-slug]/marketplace-public-project-detail.tsx:86-163](), [apps/web/src/components/project-pricing-plans/project-pricing-plan.tsx:233-249]()

### Pricing Plan Display Logic

The `ProjectPricingPlan` component handles complex pricing display logic including:

**Base Pricing Display**:
- Shows fixed subscription amount from `base` line item
- Formats amounts using `pricingAmountToFixedString()` utility
- Displays billing interval (monthly, yearly, etc.)

**Tiered Pricing Display**:
- Renders pricing tiers with `CornerDownRightIcon` indentation
- Handles both `graduated` and `volume` tier modes
- Shows free tiers with "FREE" labels
- Displays infinite tier limits as "infinite requests"

**Rate Limiting Information**:
- Shows rate limits with `ShieldCheckIcon` or `ShieldMinusIcon`
- Uses `getRateLimitIntervalLabel()` for human-readable intervals
- Differentiates between free plan limits and paid plan limits

### Webhook Event Handling

The platform handles several critical Stripe webhook events:

| Event | Handler | Purpose |
|-------|---------|---------|
| `checkout.session.completed` | `syncConsumerWithStripeSubscription()` | Initialize subscription after successful checkout |
| `customer.subscription.updated` | `syncConsumerWithStripeSubscription()` | Sync subscription changes |
| `customer.subscription.deleted` | `syncConsumerWithStripeSubscription()` | Handle cancellations |

Sources: [apps/web/src/components/project-pricing-plans/project-pricing-plan.tsx:67-231](), [apps/web/src/lib/utils.ts:15-67]()

## Usage Tracking and Billing

The gateway tracks tool usage and reports it to Stripe for metered billing through the subscription item mapping system.

```mermaid
graph TB
    subgraph "Tool Execution"
        Request["Tool Call Request"]
        Gateway["Gateway Service"]
        RateLimit["Rate Limit Check"]
        ToolCall["Execute Tool"]
        Response["Tool Response"]
    end
    
    subgraph "Usage Tracking"
        Consumer["Consumer Record"]
        SubItemMap["_stripeSubscriptionItemIdMap"]
        StripeReport["Report Usage to Stripe"]
    end
    
    subgraph "Billing Calculation"
        StripeMeter["Stripe Meter"]
        Invoice["Monthly Invoice"]
        LineItem["Line Item Charges"]
    end
    
    Request --> Gateway
    Gateway --> RateLimit
    RateLimit --> Consumer
    Consumer --> SubItemMap
    Gateway --> ToolCall
    ToolCall --> Response
    ToolCall --> StripeReport
    StripeReport --> StripeMeter
    StripeMeter --> Invoice
    Invoice --> LineItem
```

Sources: [apps/api/src/db/schema/consumers.ts](), [apps/gateway/src/lib/request-context.ts]()

### Usage Reporting Configuration

Tools can control usage reporting through their configuration:

- `reportUsage: true` (default): Tool calls count toward `requests` line item
- `reportUsage: false`: Tool calls are not billed
- Tool-specific rate limits can override plan defaults
- Pricing plan overrides allow disabling tools or changing billing per plan

Sources: [docs/publishing/config/tool-config.mdx:55-61](), [docs/publishing/config/tool-config.mdx:91-143]()

## Database Schema for Billing

The database maintains references to Stripe resources and subscription state across several key tables.

```mermaid
erDiagram
    users {
        string id PK
        string stripeCustomerId
        string email
        string username
    }
    
    projects {
        string id PK
        json stripeProductIdMap
        json stripePriceIdMap  
        json stripeMeterIdMap
        string _stripeAccountId
    }
    
    deployments {
        string id PK
        string projectId FK
        json pricingPlans
        json toolConfigs
        boolean published
    }
    
    consumers {
        string id PK
        string userId FK
        string projectId FK
        string deploymentId FK
        string plan
        string _stripeSubscriptionId
        json _stripeSubscriptionItemIdMap
        string stripeStatus
        boolean isStripeSubscriptionActive
        string _stripeCustomerId
    }
    
    users ||--o{ consumers : "subscribes"
    projects ||--o{ deployments : "contains"
    projects ||--o{ consumers : "subscribed_to"
    deployments ||--o{ consumers : "active_deployment"
```

Sources: [apps/api/src/db/schema/users.ts](), [apps/api/src/db/schema/projects.ts](), [apps/api/src/db/schema/deployments.ts](), [apps/api/src/db/schema/consumers.ts]()

### Key Billing Fields

- `stripeProductIdMap`: Maps line item slugs to Stripe Product IDs
- `stripePriceIdMap`: Maps pricing plan configurations to Stripe Price IDs  
- `_stripeSubscriptionItemIdMap`: Maps line item slugs to Stripe Subscription Item IDs for usage reporting
- `isStripeSubscriptionActive`: Computed field indicating if subscription allows tool access

The `setConsumerStripeSubscriptionStatus()` function updates the computed subscription status based on the Stripe subscription state.

Sources: [apps/api/src/lib/consumers/utils.ts](), [apps/api/src/api-v1/webhooks/stripe-webhook.ts:290-294]()

---

# Page: Consuming Tools

# Consuming Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/api-v1/projects/get-project.ts](apps/api/src/api-v1/projects/get-project.ts)
- [apps/api/src/api-v1/projects/list-projects.ts](apps/api/src/api-v1/projects/list-projects.ts)
- [apps/api/src/api-v1/projects/list-public-projects.ts](apps/api/src/api-v1/projects/list-public-projects.ts)
- [apps/api/src/api-v1/projects/schemas.ts](apps/api/src/api-v1/projects/schemas.ts)
- [apps/web/public/not-found.jpg](apps/web/public/not-found.jpg)
- [apps/web/src/app/marketplace/marketplace-index.tsx](apps/web/src/app/marketplace/marketplace-index.tsx)
- [apps/web/src/app/marketplace/page.tsx](apps/web/src/app/marketplace/page.tsx)
- [apps/web/src/app/marketplace/projects/[namespace]/[project-slug]/page.tsx](apps/web/src/app/marketplace/projects/[namespace]/[project-slug]/page.tsx)
- [apps/web/src/app/not-found.tsx](apps/web/src/app/not-found.tsx)
- [apps/web/src/app/providers.tsx](apps/web/src/app/providers.tsx)
- [apps/web/src/components/bootstrap.tsx](apps/web/src/components/bootstrap.tsx)
- [apps/web/src/components/dark-mode-toggle.tsx](apps/web/src/components/dark-mode-toggle.tsx)
- [apps/web/src/components/example-usage-section.tsx](apps/web/src/components/example-usage-section.tsx)
- [apps/web/src/components/example-usage.tsx](apps/web/src/components/example-usage.tsx)
- [apps/web/src/components/loading-indicator/index.tsx](apps/web/src/components/loading-indicator/index.tsx)
- [apps/web/src/components/loading-indicator/styles.module.css](apps/web/src/components/loading-indicator/styles.module.css)
- [apps/web/src/components/public-project.tsx](apps/web/src/components/public-project.tsx)
- [apps/web/src/lib/default-agentic-api-client.ts](apps/web/src/lib/default-agentic-api-client.ts)
- [apps/web/src/lib/developer-config.ts](apps/web/src/lib/developer-config.ts)
- [apps/web/src/lib/query-client.ts](apps/web/src/lib/query-client.ts)
- [apps/web/tsconfig.json](apps/web/tsconfig.json)
- [examples/ts-sdks/ai-sdk/bin/weather.ts](examples/ts-sdks/ai-sdk/bin/weather.ts)
- [examples/ts-sdks/mastra/bin/weather.ts](examples/ts-sdks/mastra/bin/weather.ts)
- [turbo.json](turbo.json)

</details>



This document covers how developers integrate published LLM tools from the Agentic platform into their AI applications. It explains the discovery process through the marketplace, the various integration methods available, and provides technical details for each consumption approach.

For information about publishing tools, see [Publishing Tools](#4). For details about the marketplace platform architecture, see [Agentic Platform](#3).

## Tool Discovery

The Agentic platform provides a web-based marketplace where developers can discover and evaluate published tools before integration.

```mermaid
graph TB
    subgraph "Tool Discovery Flow"
        Browser["Web Browser"]
        MarketplaceIndex["MarketplaceIndex Component"]
        PublicProject["PublicProject Component"]
        ProjectDetail["MarketplacePublicProjectDetail"]
        
        Browser --> MarketplaceIndex
        MarketplaceIndex --> PublicProject
        PublicProject --> ProjectDetail
    end
    
    subgraph "API Layer"
        ListPublicProjects["listPublicProjects API"]
        GetPublicProject["getPublicProjectByIdentifier API"]
        
        MarketplaceIndex --> ListPublicProjects
        ProjectDetail --> GetPublicProject
    end
    
    subgraph "Database"
        ProjectsTable["projects table"]
        DeploymentsTable["deployments table"]
        
        ListPublicProjects --> ProjectsTable
        GetPublicProject --> ProjectsTable
        GetPublicProject --> DeploymentsTable
    end
```

The marketplace displays tools in two categories: featured projects and general projects. Each tool shows its name, description, version, and last published date.

**Sources:** [apps/web/src/app/marketplace/marketplace-index.tsx:13-147](), [apps/web/src/components/public-project.tsx:6-58](), [apps/api/src/api-v1/projects/list-public-projects.ts:50-90]()

## Integration Architecture

The platform supports four primary integration methods, each targeting different use cases and developer preferences.

```mermaid
graph TB
    subgraph "Consumer Applications"
        MCPClients["MCP Clients<br/>(Claude, Cursor, VSCode)"]
        TSApps["TypeScript Applications<br/>(Vercel AI, OpenAI, LangChain)"]
        PyApps["Python Applications<br/>(OpenAI, LangChain, LlamaIndex)"]
        HTTPClients["HTTP Clients<br/>(cURL, Custom APIs)"]
    end
    
    subgraph "Agentic Gateway"
        MCPEndpoint["/PROJECT_ID/mcp"]
        ToolEndpoint["/PROJECT_ID/TOOL_NAME"]
        
        MCPClients --> MCPEndpoint
        TSApps --> MCPEndpoint
        PyApps --> MCPEndpoint
        HTTPClients --> ToolEndpoint
    end
    
    subgraph "Tool Publishers"
        MCPServers["MCP Servers"]
        OpenAPIServices["OpenAPI Services"]
        
        MCPEndpoint --> MCPServers
        ToolEndpoint --> OpenAPIServices
        ToolEndpoint --> MCPServers
    end
```

The `ExampleUsage` component dynamically generates code snippets for all supported integration methods based on the selected target configuration.

**Sources:** [apps/web/src/components/example-usage.tsx:37-123](), [apps/web/src/lib/developer-config.ts:8-167]()

## MCP Client Integration

MCP (Model Context Protocol) clients provide the most native integration experience for AI applications. The platform generates client-specific configurations for popular MCP clients.

### Supported MCP Clients

| Client | Configuration Type | Deep Link Support |
|--------|-------------------|-------------------|
| Claude Desktop | `mcp-remote` config | No |
| Cursor | Base64 encoded config | Yes (`cursor://` URL) |
| Raycast | Custom MCP config | Yes (`raycast://` URL) |
| VSCode | Standard MCP config | No |
| Windsurf | `mcp-remote` config | No |

```mermaid
graph LR
    subgraph "MCP Client Types"
        URL["MCP Server URL"]
        JSONConfig["mcp.json Configuration"]
        RemoteConfig["mcp-remote Configuration"]
        DeepLink["Deep Link Integration"]
    end
    
    subgraph "Generated Configurations"
        MCPUrl["`gatewayBaseUrl/PROJECT_ID/mcp`"]
        StandardConfig["Standard MCP JSON"]
        RemoteJSONConfig["mcp-remote JSON"]
        Base64Config["Base64 Encoded Config"]
    end
    
    URL --> MCPUrl
    JSONConfig --> StandardConfig
    RemoteConfig --> RemoteJSONConfig
    DeepLink --> Base64Config
```

The `getCodeForMCPClientConfig` function generates appropriate configurations based on the selected MCP client target.

**Sources:** [apps/web/src/lib/developer-config.ts:169-290](), [apps/web/src/lib/developer-config.ts:28-45]()

## AI SDK Integration

### TypeScript Framework Support

The platform provides native integration packages for major TypeScript AI frameworks:

```mermaid
graph TB
    subgraph "AI SDK Integrations"
        AgenticToolClient["AgenticToolClient.fromIdentifier()"]
        VercelAI["createAISDKTools()"]
        OpenAIChat["OpenAI Chat Completions"]
        OpenAIResponses["OpenAI Responses API"]
        LangChain["createLangChainTools()"]
        LlamaIndex["createLlamaIndexTools()"]
        Mastra["createMastraTools()"]
        Genkit["createGenkitTools()"]
    end
    
    subgraph "Core Tool Client"
        ToolSpecs["toolSpecs property"]
        ResponsesSpecs["responsesToolSpecs property"]
        CallTool["callTool() method"]
        Functions["functions property"]
    end
    
    AgenticToolClient --> ToolSpecs
    AgenticToolClient --> ResponsesSpecs
    AgenticToolClient --> CallTool
    AgenticToolClient --> Functions
    
    VercelAI --> Functions
    OpenAIChat --> ToolSpecs
    OpenAIResponses --> ResponsesSpecs
    LangChain --> Functions
    LlamaIndex --> Functions
    Mastra --> Functions
    Genkit --> Functions
```

Each framework integration follows a consistent pattern:
1. Initialize `AgenticToolClient` with project identifier
2. Convert to framework-specific tool format
3. Pass tools to LLM with framework-specific API

**Sources:** [apps/web/src/lib/developer-config.ts:292-533](), [apps/web/src/lib/developer-config.ts:47-64]()

### Python Framework Support

Python integrations use either direct MCP connections or OpenAI's native MCP support:

```mermaid
graph TB
    subgraph "Python Integrations"
        OpenAIPython["OpenAI Python SDK"]
        LangChainPython["LangChain Python"]
        LlamaIndexPython["LlamaIndex Python"]
    end
    
    subgraph "MCP Integration Methods"
        OpenAIMCP["OpenAI MCP Tools"]
        MultiServerMCP["MultiServerMCPClient"]
        LlamaIndexMCP["get_tools_from_mcp_url()"]
    end
    
    subgraph "Gateway Endpoints"
        MCPUrl["`gatewayBaseUrl/PROJECT_ID/mcp`"]
    end
    
    OpenAIPython --> OpenAIMCP
    LangChainPython --> MultiServerMCP
    LlamaIndexPython --> LlamaIndexMCP
    
    OpenAIMCP --> MCPUrl
    MultiServerMCP --> MCPUrl
    LlamaIndexMCP --> MCPUrl
```

**Sources:** [apps/web/src/lib/developer-config.ts:535-620](), [apps/web/src/lib/developer-config.ts:66-74]()

## HTTP API Integration

For direct HTTP access, tools are exposed as REST endpoints with JSON payloads:

```mermaid
graph LR
    subgraph "HTTP Clients"
        cURL["cURL Commands"]
        HTTPie["HTTPie Commands"]
        CustomClient["Custom HTTP Clients"]
    end
    
    subgraph "API Endpoints"
        ToolEndpoint["`/PROJECT_ID/TOOL_NAME`"]
        Headers["Authorization: Bearer API_KEY"]
        JSONPayload["JSON Request Body"]
    end
    
    cURL --> ToolEndpoint
    HTTPie --> ToolEndpoint
    CustomClient --> ToolEndpoint
    
    ToolEndpoint --> Headers
    ToolEndpoint --> JSONPayload
```

HTTP integration requires:
- Tool-specific endpoint: `gatewayBaseUrl/PROJECT_ID/TOOL_NAME`
- Optional Bearer token authentication
- JSON request body with tool arguments

**Sources:** [apps/web/src/lib/developer-config.ts:622-662](), [apps/web/src/lib/developer-config.ts:19-26]()

## Code Generation System

The platform dynamically generates integration code through the `DeveloperConfig` system:

```mermaid
graph TB
    subgraph "Configuration State"
        DeveloperConfig["DeveloperConfig Type"]
        DefaultConfig["defaultConfig Object"]
        LocalStorage["Browser LocalStorage"]
    end
    
    subgraph "Code Generation"
        GetCodeForDeveloperConfig["getCodeForDeveloperConfig()"]
        MCPConfig["getCodeForMCPClientConfig()"]
        TSConfig["getCodeForTSFrameworkConfig()"]
        PyConfig["getCodeForPythonFrameworkConfig()"]
        HTTPConfig["getCodeForHTTPConfig()"]
    end
    
    subgraph "Output"
        CodeSnippet["CodeSnippet Type"]
        SyntaxHighlighting["Syntax Highlighting"]
        ActionButtons["Deep Link Actions"]
    end
    
    DeveloperConfig --> GetCodeForDeveloperConfig
    GetCodeForDeveloperConfig --> MCPConfig
    GetCodeForDeveloperConfig --> TSConfig
    GetCodeForDeveloperConfig --> PyConfig
    GetCodeForDeveloperConfig --> HTTPConfig
    
    MCPConfig --> CodeSnippet
    TSConfig --> CodeSnippet
    PyConfig --> CodeSnippet
    HTTPConfig --> CodeSnippet
    
    CodeSnippet --> SyntaxHighlighting
    CodeSnippet --> ActionButtons
```

The system maintains user preferences in `localStorage` and generates contextual code examples with proper syntax highlighting and executable actions for supported clients.

**Sources:** [apps/web/src/lib/developer-config.ts:76-167](), [apps/web/src/components/example-usage.tsx:37-123](), [apps/web/src/lib/developer-config.ts:92-102]()

## Usage Examples

The platform includes working examples for each integration method:

### Vercel AI SDK Example
**Sources:** [examples/ts-sdks/ai-sdk/bin/weather.ts:1-24]()

### Mastra Framework Example  
**Sources:** [examples/ts-sdks/mastra/bin/weather.ts:1-25]()

These examples demonstrate the complete integration flow from tool client initialization to result processing, serving as reference implementations for developers.

---

# Page: Marketplace

# Marketplace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/api-v1/projects/get-project.ts](apps/api/src/api-v1/projects/get-project.ts)
- [apps/api/src/api-v1/projects/list-projects.ts](apps/api/src/api-v1/projects/list-projects.ts)
- [apps/api/src/api-v1/projects/list-public-projects.ts](apps/api/src/api-v1/projects/list-public-projects.ts)
- [apps/api/src/api-v1/projects/schemas.ts](apps/api/src/api-v1/projects/schemas.ts)
- [apps/web/src/app/app/consumers/[consumerId]/app-consumer-index.tsx](apps/web/src/app/app/consumers/[consumerId]/app-consumer-index.tsx)
- [apps/web/src/app/app/consumers/app-consumers-index.tsx](apps/web/src/app/app/consumers/app-consumers-index.tsx)
- [apps/web/src/app/app/projects/[namespace]/[project-slug]/app-project-index.tsx](apps/web/src/app/app/projects/[namespace]/[project-slug]/app-project-index.tsx)
- [apps/web/src/app/app/projects/app-projects-index.tsx](apps/web/src/app/app/projects/app-projects-index.tsx)
- [apps/web/src/app/layout.tsx](apps/web/src/app/layout.tsx)
- [apps/web/src/app/marketplace/marketplace-index.tsx](apps/web/src/app/marketplace/marketplace-index.tsx)
- [apps/web/src/app/marketplace/page.tsx](apps/web/src/app/marketplace/page.tsx)
- [apps/web/src/app/marketplace/projects/[namespace]/[project-slug]/marketplace-nav.tsx](apps/web/src/app/marketplace/projects/[namespace]/[project-slug]/marketplace-nav.tsx)
- [apps/web/src/app/marketplace/projects/[namespace]/[project-slug]/page.tsx](apps/web/src/app/marketplace/projects/[namespace]/[project-slug]/page.tsx)
- [apps/web/src/components/example-usage-section.tsx](apps/web/src/components/example-usage-section.tsx)
- [apps/web/src/components/page-container.tsx](apps/web/src/components/page-container.tsx)
- [apps/web/src/components/public-project.tsx](apps/web/src/components/public-project.tsx)
- [apps/web/src/components/ui/breadcrumb.tsx](apps/web/src/components/ui/breadcrumb.tsx)
- [apps/web/src/lib/default-agentic-api-client.ts](apps/web/src/lib/default-agentic-api-client.ts)

</details>



The Marketplace is the public-facing discovery interface where developers can browse, search, and learn about available LLM tools published on the Agentic platform. It serves as the primary entry point for consumers to find tools before integrating them into their applications.

This document covers the marketplace's user interface, project discovery mechanisms, and navigation structure. For information about publishing tools to the marketplace, see [Publishing Tools](#4). For direct API integration with discovered tools, see [HTTP API Integration](#5.4) and [MCP Client Integration](#5.2).

## Marketplace Architecture

The marketplace consists of a Next.js frontend that fetches public project data through the platform's API. It implements infinite scrolling for large project catalogs and separates featured projects from general listings.

```mermaid
graph TB
    subgraph "Frontend Components"
        MarketplaceIndex["MarketplaceIndex"]
        PublicProject["PublicProject"]
        MarketplaceDetailPage["MarketplacePublicProjectDetail"]
        MarketplaceNav["MarketplacePublicProjectDetailNav"]
    end
    
    subgraph "API Layer"
        ListPublicProjectsEndpoint["listPublicProjects"]
        GetPublicProjectEndpoint["getPublicProjectByIdentifier"]
        ProjectSchemas["listPublicProjectsQuerySchema"]
    end
    
    subgraph "Database"
        ProjectsTable["projects table"]
        DeploymentsTable["deployments table"]
        PublicProjectsFilter["private=false filter"]
    end
    
    subgraph "Query Management"
        TanStackQuery["@tanstack/react-query"]
        InfiniteScrollHook["useInfiniteScroll"]
        DefaultApiClient["defaultAgenticApiClient"]
    end
    
    MarketplaceIndex --> DefaultApiClient
    PublicProject --> MarketplaceDetailPage
    MarketplaceDetailPage --> MarketplaceNav
    
    DefaultApiClient --> ListPublicProjectsEndpoint
    DefaultApiClient --> GetPublicProjectEndpoint
    
    ListPublicProjectsEndpoint --> ProjectSchemas
    GetPublicProjectEndpoint --> ProjectSchemas
    
    ListPublicProjectsEndpoint --> PublicProjectsFilter
    PublicProjectsFilter --> ProjectsTable
    ProjectsTable --> DeploymentsTable
    
    MarketplaceIndex --> TanStackQuery
    MarketplaceIndex --> InfiniteScrollHook
    TanStackQuery --> DefaultApiClient
```

**Sources:** [apps/web/src/app/marketplace/marketplace-index.tsx:1-147](), [apps/web/src/components/public-project.tsx:1-58](), [apps/api/src/api-v1/projects/list-public-projects.ts:1-90](), [apps/api/src/api-v1/projects/schemas.ts:40-67]()

## Project Discovery Flow

The marketplace implements a two-tier discovery system with featured projects displayed prominently and general projects available through infinite scroll pagination.

```mermaid
sequenceDiagram
    participant User as "User Browser"
    participant MarketplaceIndex as "MarketplaceIndex"
    participant QueryClient as "TanStack Query"
    participant ApiClient as "defaultAgenticApiClient"
    participant API as "API /projects/public"
    participant DB as "PostgreSQL"
    
    User->>MarketplaceIndex: "Navigate to /marketplace"
    MarketplaceIndex->>QueryClient: "useQuery featured-public-projects"
    QueryClient->>ApiClient: "listPublicProjects({tag: 'featured', limit: 3})"
    ApiClient->>API: "GET /api/v1/projects/public?tag=featured"
    API->>DB: "SELECT * FROM projects WHERE tags @> ['featured']"
    DB->>API: "Return featured projects"
    API->>ApiClient: "JSON response"
    ApiClient->>QueryClient: "Featured projects data"
    QueryClient->>MarketplaceIndex: "Render featured section"
    
    MarketplaceIndex->>QueryClient: "useInfiniteQuery public-projects"
    QueryClient->>ApiClient: "listPublicProjects({notTag: 'featured', limit: 10})"
    ApiClient->>API: "GET /api/v1/projects/public?notTag=featured"
    API->>DB: "SELECT * FROM projects WHERE NOT tags @> ['featured']"
    DB->>API: "Return general projects"
    API->>ApiClient: "JSON response"
    ApiClient->>QueryClient: "General projects data"
    QueryClient->>MarketplaceIndex: "Render general section"
    
    User->>MarketplaceIndex: "Scroll to bottom"
    MarketplaceIndex->>QueryClient: "fetchNextPage()"
    Note over QueryClient,DB: "Repeat pagination flow with offset"
```

**Sources:** [apps/web/src/app/marketplace/marketplace-index.tsx:13-58](), [apps/api/src/api-v1/projects/list-public-projects.ts:50-89]()

## Project Listing Components

### MarketplaceIndex Component

The main marketplace page loads and displays projects using React Query for data fetching and infinite scroll for pagination:

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Featured Projects | `useQuery` with `tag: 'featured'` | Highlight curated tools |
| General Projects | `useInfiniteQuery` with `notTag: 'featured'` | Browse all other tools |
| Infinite Scroll | `useInfiniteScroll` hook | Handle large catalogs |
| Loading States | `LoadingIndicator` component | User experience |
| Error Handling | Conditional rendering | Graceful degradation |

**Sources:** [apps/web/src/app/marketplace/marketplace-index.tsx:13-147]()

### PublicProject Component

Individual project cards display essential information for tool discovery:

```mermaid
graph LR
    subgraph "PublicProject Card"
        ProjectIcon["project.iconUrl or user.image"]
        ProjectName["project.name"]
        ProjectIdentifier["project.identifier"]
        ProjectDescription["deployment.description"]
        ProjectVersion["deployment.version"]
        PublishedDate["formatDistanceToNow(deployment.createdAt)"]
    end
    
    subgraph "Data Sources"
        ProjectTable["projects table"]
        DeploymentTable["lastPublishedDeployment"]
        UserTable["project.user"]
    end
    
    ProjectIcon -.-> UserTable
    ProjectIcon -.-> DeploymentTable
    ProjectName -.-> ProjectTable  
    ProjectIdentifier -.-> ProjectTable
    ProjectDescription -.-> DeploymentTable
    ProjectVersion -.-> DeploymentTable
    PublishedDate -.-> DeploymentTable
```

**Sources:** [apps/web/src/components/public-project.tsx:6-57]()

## Project Detail Pages

Individual project pages provide comprehensive information about specific tools, including usage examples and integration options.

```mermaid
graph TB
    subgraph "URL Structure"
        MarketplaceRoot["/marketplace"]
        ProjectDetailURL["/marketplace/projects/{namespace}/{project-slug}"]
        ProjectIdentifierParsing["parseProjectIdentifier()"]
    end
    
    subgraph "Page Components"
        DetailPage["MarketplacePublicProjectDetailPage"]
        DetailComponent["MarketplacePublicProjectDetail"]
        NavigationComponent["MarketplacePublicProjectDetailNav"]
        BreadcrumbComponent["Breadcrumb UI"]
    end
    
    subgraph "Data Loading"
        QueryClientPrefetch["QueryClient.prefetchQuery()"]
        HydrationBoundary["HydrationBoundary"]
        GetPublicProjectAPI["getPublicProjectByIdentifier"]
    end
    
    MarketplaceRoot --> ProjectDetailURL
    ProjectDetailURL --> ProjectIdentifierParsing
    ProjectIdentifierParsing --> DetailPage
    
    DetailPage --> QueryClientPrefetch
    QueryClientPrefetch --> GetPublicProjectAPI
    DetailPage --> HydrationBoundary
    HydrationBoundary --> DetailComponent
    
    DetailComponent --> NavigationComponent
    NavigationComponent --> BreadcrumbComponent
```

**Sources:** [apps/web/src/app/marketplace/projects/[namespace]/[project-slug]/page.tsx:14-57](), [apps/web/src/app/marketplace/projects/[namespace]/[project-slug]/marketplace-nav.tsx:10-30]()

## API Integration Points

The marketplace interfaces with the backend through specific API endpoints designed for public project discovery:

### List Public Projects Endpoint

The `listPublicProjects` API supports filtering and pagination for marketplace browsing:

| Parameter | Type | Purpose | Example |
|-----------|------|---------|---------|
| `tag` | `string` | Filter by specific tag | `featured` |
| `notTag` | `string` | Exclude specific tag | `featured` |
| `limit` | `number` | Pagination limit | `10` |
| `offset` | `number` | Pagination offset | `0` |
| `populate` | `array` | Include related data | `['lastPublishedDeployment']` |
| `sortBy` | `string` | Sort field | `createdAt` |
| `sort` | `string` | Sort direction | `desc` |

**Sources:** [apps/api/src/api-v1/projects/list-public-projects.ts:50-89](), [apps/api/src/api-v1/projects/schemas.ts:63-67]()

### Database Query Logic

The public projects filter ensures only appropriate projects appear in the marketplace:

```mermaid
graph TB
    subgraph "Database Filtering Logic"
        ProjectsQuery["db.query.projects.findMany()"]
        PrivateFilter["eq(projects.private, false)"]
        PublishedFilter["isNotNull(projects.lastPublishedDeploymentId)"]
        TagFilter["arrayContains(projects.tags, [tag])"]
        NotTagFilter["not(arrayContains(projects.tags, [notTag]))"]
    end
    
    subgraph "Query Conditions"
        AndCondition["and() operator"]
        OrCondition["or() operator for notTag"]
    end
    
    ProjectsQuery --> AndCondition
    AndCondition --> PrivateFilter
    AndCondition --> PublishedFilter  
    AndCondition --> TagFilter
    AndCondition --> OrCondition
    OrCondition --> NotTagFilter
```

**Sources:** [apps/api/src/api-v1/projects/list-public-projects.ts:62-85]()

## Navigation and User Experience

The marketplace implements breadcrumb navigation and responsive design for optimal tool discovery:

### Breadcrumb Navigation

```mermaid
graph LR
    MarketplaceLink["Marketplace"]
    Separator["ChevronRight"]
    ProjectPage["project.identifier"]
    
    MarketplaceLink --> Separator
    Separator --> ProjectPage
    
    MarketplaceLink -.-> MarketplaceRoot["/marketplace"]
    ProjectPage -.-> CurrentPage["Current project page"]
```

**Sources:** [apps/web/src/app/marketplace/projects/[namespace]/[project-slug]/marketplace-nav.tsx:15-29](), [apps/web/src/components/ui/breadcrumb.tsx:7-109]()

### Responsive Grid Layout

Projects display in a responsive grid that adapts to different screen sizes:

- Mobile: 1 column (`grid-cols-1`)
- Tablet: 2 columns (`sm:grid-cols-2`) 
- Desktop: 3 columns (`xl:grid-cols-3`)

**Sources:** [apps/web/src/app/marketplace/marketplace-index.tsx:94-98](), [apps/web/src/app/marketplace/marketplace-index.tsx:115-118]()

---

# Page: MCP Client Integration

# MCP Client Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/public/not-found.jpg](apps/web/public/not-found.jpg)
- [apps/web/src/app/not-found.tsx](apps/web/src/app/not-found.tsx)
- [apps/web/src/app/providers.tsx](apps/web/src/app/providers.tsx)
- [apps/web/src/components/bootstrap.tsx](apps/web/src/components/bootstrap.tsx)
- [apps/web/src/components/dark-mode-toggle.tsx](apps/web/src/components/dark-mode-toggle.tsx)
- [apps/web/src/components/example-usage.tsx](apps/web/src/components/example-usage.tsx)
- [apps/web/src/components/loading-indicator/index.tsx](apps/web/src/components/loading-indicator/index.tsx)
- [apps/web/src/components/loading-indicator/styles.module.css](apps/web/src/components/loading-indicator/styles.module.css)
- [apps/web/src/lib/developer-config.ts](apps/web/src/lib/developer-config.ts)
- [apps/web/src/lib/query-client.ts](apps/web/src/lib/query-client.ts)
- [apps/web/tsconfig.json](apps/web/tsconfig.json)
- [examples/ts-sdks/ai-sdk/bin/weather.ts](examples/ts-sdks/ai-sdk/bin/weather.ts)
- [examples/ts-sdks/mastra/bin/weather.ts](examples/ts-sdks/mastra/bin/weather.ts)
- [turbo.json](turbo.json)

</details>



This document covers how to integrate published tools from the Agentic marketplace into MCP (Model Context Protocol) clients like Claude Desktop, Cursor, Raycast, and others. MCP clients can connect directly to tools published on the platform and use them in their AI workflows.

For information about publishing MCP servers to the marketplace, see [MCP Server Development](#4.3). For direct HTTP API integration, see [HTTP API Integration](#5.4).

## Overview

The Agentic platform provides native MCP support, allowing MCP clients to connect to published tools through standardized MCP server URLs. Each published project automatically gets an MCP endpoint that MCP clients can connect to.

```mermaid
graph TB
    subgraph "MCP Clients"
        CLAUDE["Claude Desktop"]
        CURSOR["Cursor"]
        RAYCAST["Raycast"]
        WINDSURF["Windsurf"]
        CLINE["Cline"]
        VSCODE["VSCode"]
        WARP["Warp"]
        TRAE["Trae"]
    end
    
    subgraph "Agentic Platform"
        GATEWAY["MCP Gateway<br/>gatewayBaseUrl"]
        PROJECTS["Published Projects<br/>/@user/project/mcp"]
    end
    
    subgraph "Published Tools"
        SEARCH["Search Tools"]
        WEATHER["Weather APIs"]
        CUSTOM["Custom Tools"]
    end
    
    CLAUDE --> GATEWAY
    CURSOR --> GATEWAY
    RAYCAST --> GATEWAY
    WINDSURF --> GATEWAY
    CLINE --> GATEWAY
    VSCODE --> GATEWAY
    WARP --> GATEWAY
    TRAE --> GATEWAY
    
    GATEWAY --> PROJECTS
    PROJECTS --> SEARCH
    PROJECTS --> WEATHER
    PROJECTS --> CUSTOM
```

**MCP Client Integration Overview**

Sources: [apps/web/src/lib/developer-config.ts:28-45](), [apps/web/src/components/example-usage.tsx:196-233]()

## MCP Server URLs

Each published project on Agentic gets an MCP server URL that clients can connect to:

| Pattern | Description |
|---------|-------------|
| `{gatewayBaseUrl}/{identifier}/mcp` | MCP endpoint for a project |
| `{gatewayBaseUrl}/{identifier}/mcp?apiKey={key}` | MCP endpoint with authentication |

Where:
- `{gatewayBaseUrl}` is the platform's gateway URL
- `{identifier}` is the project identifier (e.g., `@username/project-name`)
- `{apiKey}` is your consumer API key for paid or private tools

Sources: [apps/web/src/lib/developer-config.ts:175-177](), [apps/web/src/lib/developer-config.ts:198-290]()

## Supported MCP Clients

The platform supports integration with the following MCP clients:

```mermaid
graph TB
    subgraph "Direct URL Configuration"
        URL["MCP Server URL<br/>mcpClientTarget: 'url'"]
    end
    
    subgraph "JSON Configuration Files"
        JSON["mcp.json format<br/>mcpClientTarget: 'mcp-json'"]
        CLAUDE_DESKTOP["Claude Desktop<br/>mcpClientTarget: 'claude-desktop'"]
        WINDSURF["Windsurf<br/>mcpClientTarget: 'windsurf'"]
        VSCODE["VSCode settings<br/>mcpClientTarget: 'vscode'"]
    end
    
    subgraph "Command Line Integration" 
        CLAUDE_CODE["Claude Code CLI<br/>mcpClientTarget: 'claude-code'"]
    end
    
    subgraph "Deep Link Installation"
        CURSOR["Cursor IDE<br/>mcpClientTarget: 'cursor'"]
        RAYCAST["Raycast<br/>mcpClientTarget: 'raycast'"]
    end
    
    subgraph "Standard Configuration"
        CLINE["Cline<br/>mcpClientTarget: 'cline'"]
        TRAE["Trae<br/>mcpClientTarget: 'trae'"]
        WARP["Warp<br/>mcpClientTarget: 'warp'"]
    end
```

**MCP Client Configuration Types**

Sources: [apps/web/src/lib/developer-config.ts:28-45](), [apps/web/src/lib/developer-config.ts:198-290]()

## Configuration Examples

### Claude Desktop

Add the following to your Claude Desktop configuration file:

```json
{
  "mcpServers": {
    "project-name": {
      "command": "npx",
      "args": ["mcp-remote", "-y", "https://gateway.agentic.so/@user/project/mcp?apiKey=your-key"]
    }
  }
}
```

### Cursor IDE

Cursor supports one-click installation via deep links. The platform generates installation buttons that automatically configure the MCP server:

```json
{
  "url": "https://gateway.agentic.so/@user/project/mcp?apiKey=your-key"
}
```

### Raycast

Raycast provides direct MCP server installation through custom URLs:

```json
{
  "name": "project-name",
  "type": "http", 
  "url": "https://gateway.agentic.so/@user/project/mcp?apiKey=your-key",
  "description": "Project description"
}
```

### VSCode

Add to your VSCode settings.json:

```json
{
  "mcp": {
    "servers": {
      "project-name": {
        "type": "http",
        "url": "https://gateway.agentic.so/@user/project/mcp?apiKey=your-key"
      }
    }
  }
}
```

### Claude Code CLI

Use the `claude mcp add` command:

```bash
claude mcp add --transport http "project-name" "https://gateway.agentic.so/@user/project/mcp?apiKey=your-key"
```

Sources: [apps/web/src/lib/developer-config.ts:211-288](), [apps/web/src/components/example-usage.tsx:220-231]()

## Authentication

### API Keys

To access paid or private tools, you need a consumer API key:

1. **Subscribe to a Project**: Visit the project page on the marketplace
2. **Get API Key**: Copy your consumer API key from your subscription
3. **Add to URL**: Append `?apiKey=your-key` to the MCP server URL

### Public Tools

Some tools are available without authentication. For these, you can omit the API key:

```
https://gateway.agentic.so/@user/public-project/mcp
```

### Authentication Flow

```mermaid
flowchart TD
    MCPCLIENT["MCP Client"] --> GATEWAY["Gateway"]
    GATEWAY --> CHECKAPI["Check API Key"]
    
    CHECKAPI --> HASKEY["Has API Key?"]
    HASKEY -->|Yes| VALIDATEKEY["Validate Key"]
    HASKEY -->|No| PUBLICONLY["Public Tools Only"]
    
    VALIDATEKEY --> VALID["Valid Key?"]
    VALID -->|Yes| FULLACCESS["Full Tool Access"]
    VALID -->|No| ERROR["Authentication Error"]
    
    PUBLICONLY --> FILTERTOOLS["Filter Public Tools"]
    FULLACCESS --> ALLTOOLS["All Subscribed Tools"]
    FILTERTOOLS --> RESPONSE["Tool List Response"]
    ALLTOOLS --> RESPONSE
    ERROR --> ERRORRESPONSE["Error Response"]
```

**MCP Authentication Process**

Sources: [apps/web/src/lib/developer-config.ts:175-177]()

## Code Generation

The platform provides automated configuration generation for different MCP clients:

```mermaid
flowchart TD
    PROJECT["Published Project"] --> DEVCONFIG["getCodeForDeveloperConfig()"]
    
    DEVCONFIG --> MCPTARGET["config.mcpClientTarget"]
    
    MCPTARGET --> URL["'url': Direct URL"]
    MCPTARGET --> JSON["'mcp-json': JSON Config"]  
    MCPTARGET --> CURSOR["'cursor': Deep Link"]
    MCPTARGET --> RAYCAST["'raycast': Custom URL"]
    MCPTARGET --> CLAUDE["'claude-code': CLI Command"]
    MCPTARGET --> VSCODE["'vscode': Settings JSON"]
    
    URL --> URLCODE["MCP Server URL"]
    JSON --> JSONCODE["JSON Configuration"]
    CURSOR --> CURSORCODE["cursor:// Deep Link"]
    RAYCAST --> RAYCASTCODE["raycast:// URL"]
    CLAUDE --> CLAUDECODE["claude mcp add command"]
    VSCODE --> VSCODECODE["VSCode settings.json"]
```

**MCP Configuration Code Generation**

The `ExampleUsage` component automatically generates the correct configuration format based on the selected MCP client target.

Sources: [apps/web/src/lib/developer-config.ts:169-290](), [apps/web/src/components/example-usage.tsx:196-233]()

## Getting Started

### 1. Find a Project

Browse the marketplace to find published tools you want to use.

### 2. Subscribe (if needed)

For paid tools, subscribe to get access and obtain your API key.

### 3. Configure Your MCP Client

Use the appropriate configuration format for your MCP client:

| Client | Configuration Method |
|--------|---------------------|
| **Claude Desktop** | Edit `mcp.json` config file |
| **Cursor** | Use deep link installation button |
| **Raycast** | Use custom MCP server URL |
| **VSCode** | Add to `settings.json` |
| **Claude Code** | Use `claude mcp add` command |

### 4. Test the Connection

Once configured, your MCP client should automatically discover the available tools from the project.

### 5. Use the Tools

The tools will appear in your MCP client's interface and can be used in conversations or workflows.

Sources: [apps/web/src/components/example-usage.tsx:37-123]()

## Troubleshooting

### Connection Issues

**Problem**: MCP client can't connect to server
- Verify the project URL is correct
- Check if API key is required and properly formatted
- Confirm the project is published and accessible

**Problem**: Tools not appearing
- Ensure your subscription includes access to the tools  
- Check if tools are enabled in your pricing plan
- Verify MCP client supports the tool types

### Authentication Issues

**Problem**: Authentication errors
- Confirm API key is valid and not expired
- Check if API key has proper permissions for the project
- Ensure API key is properly URL-encoded in the query parameter

### Performance Issues

**Problem**: Slow responses
- Check if tools support caching
- Consider using tools with better rate limits
- Verify network connectivity to the gateway

Sources: [apps/web/src/lib/developer-config.ts:84-90](), [apps/web/src/components/example-usage.tsx:146-160]()

## Error Handling

The MCP server provides comprehensive error handling:

| Error Type | HTTP Status | MCP Error Code | Description |
|------------|-------------|----------------|-------------|
| **Tool Not Found** | 404 | -32601 | Tool doesn't exist in deployment |
| **Authentication** | 401 | -32600 | Invalid or missing API key |
| **Rate Limited** | 429 | -32000 | Consumer rate limit exceeded |
| **Origin Error** | 500 | -32603 | Error from origin server |

Error responses include:
- **Detailed Messages**: Clear error descriptions
- **Debugging Info**: Request IDs and trace information  
- **Rate Limit Headers**: Current usage and reset times

Sources: [apps/gateway/src/lib/handle-mcp-tool-call-error.ts](), [apps/gateway/src/lib/durable-mcp-server.ts:115-123]()

## Metadata and Debugging

MCP responses include custom metadata for debugging and monitoring:

```typescript
{
  "_meta": {
    "agentic": {
      "deploymentId": "deployment-123",
      "consumerId": "consumer-456", 
      "toolName": "get_weather",
      "cacheStatus": "HIT",
      "headers": {
        "x-ratelimit-limit": "1000",
        "x-ratelimit-remaining": "999"
      }
    }
  }
}
```

**MCP Response Metadata Structure**

This metadata provides:
- **Request Tracing**: Track requests across the system
- **Performance Metrics**: Cache hit rates and response times
- **Rate Limiting**: Current usage and limits
- **Debugging Context**: Deployment and consumer information

Sources: [apps/gateway/src/lib/durable-mcp-server.ts:130-141](), [apps/gateway/src/lib/utils.ts]()

---

# Page: AI SDK Integration

# AI SDK Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/public/not-found.jpg](apps/web/public/not-found.jpg)
- [apps/web/src/app/not-found.tsx](apps/web/src/app/not-found.tsx)
- [apps/web/src/app/providers.tsx](apps/web/src/app/providers.tsx)
- [apps/web/src/components/bootstrap.tsx](apps/web/src/components/bootstrap.tsx)
- [apps/web/src/components/dark-mode-toggle.tsx](apps/web/src/components/dark-mode-toggle.tsx)
- [apps/web/src/components/example-usage.tsx](apps/web/src/components/example-usage.tsx)
- [apps/web/src/components/loading-indicator/index.tsx](apps/web/src/components/loading-indicator/index.tsx)
- [apps/web/src/components/loading-indicator/styles.module.css](apps/web/src/components/loading-indicator/styles.module.css)
- [apps/web/src/lib/developer-config.ts](apps/web/src/lib/developer-config.ts)
- [apps/web/src/lib/query-client.ts](apps/web/src/lib/query-client.ts)
- [apps/web/tsconfig.json](apps/web/tsconfig.json)
- [examples/ts-sdks/ai-sdk/bin/weather.ts](examples/ts-sdks/ai-sdk/bin/weather.ts)
- [examples/ts-sdks/mastra/bin/weather.ts](examples/ts-sdks/mastra/bin/weather.ts)
- [turbo.json](turbo.json)

</details>



This document explains how to integrate marketplace tools from the Agentic platform with popular AI SDKs and frameworks. AI SDK integration allows developers to programmatically access and execute published tools through HTTP endpoints provided by the Agentic Gateway Service.

For information about integrating the legacy standard library with AI SDKs, see [SDK Integration](#2.4). For MCP client integration, see [MCP Client Integration](#5.2). For direct HTTP API usage, see [HTTP API Integration](#5.4).

## Overview

The Agentic platform provides HTTP endpoints for published tools that can be consumed by any AI SDK or framework. The Gateway Service handles authentication, rate limiting, billing, and tool execution, while AI SDKs make standard HTTP requests to invoke tools.

## Integration Architecture

```mermaid
graph TB
    subgraph "AI Applications"
        APP1["Vercel AI SDK App"]
        APP2["LangChain App"] 
        APP3["OpenAI App"]
        APP4["LlamaIndex App"]
        APP5["Genkit App"]
        APP6["Mastra App"]
    end
    
    subgraph "AI SDK Layer"
        VERCEL["@ai-sdk/core"]
        LANGCHAIN["@langchain/core"]
        OPENAI["openai"]
        LLAMAINDEX["llamaindex"]
        GENKIT["@genkit-ai/core"]
        MASTRA["@mastra/core"]
    end
    
    subgraph "Agentic Platform"
        GATEWAY["Gateway Service<br/>/@user/project/tool"]
        RATELIMIT["Rate Limiter<br/>Durable Objects"]
        BILLING["Usage Tracking<br/>Stripe Integration"]
    end
    
    subgraph "Tool Execution"
        CACHE["Cache Layer"]
        ORIGIN["Origin Servers<br/>MCP/OpenAPI"]
    end
    
    APP1 --> VERCEL
    APP2 --> LANGCHAIN
    APP3 --> OPENAI
    APP4 --> LLAMAINDEX
    APP5 --> GENKIT
    APP6 --> MASTRA
    
    VERCEL --> GATEWAY
    LANGCHAIN --> GATEWAY
    OPENAI --> GATEWAY
    LLAMAINDEX --> GATEWAY
    GENKIT --> GATEWAY
    MASTRA --> GATEWAY
    
    GATEWAY --> RATELIMIT
    GATEWAY --> BILLING
    GATEWAY --> CACHE
    CACHE --> ORIGIN
```

*Sources: [docs/marketplace/index.mdx:6-183]()*

## Supported AI SDKs

The Agentic platform supports integration with the following TypeScript AI SDKs and frameworks:

| SDK | Integration Method | Documentation |
|-----|-------------------|---------------|
| Vercel AI SDK | Tool calling via HTTP endpoints | `/marketplace/ts-sdks/ai-sdk` |
| LangChain | Custom tool integration | `/marketplace/ts-sdks/langchain` |
| OpenAI Chat Completions | Function calling | `/marketplace/ts-sdks/openai-chat` |
| OpenAI Responses | Response parsing | `/marketplace/ts-sdks/openai-responses` |
| LlamaIndex | Tool integration | `/marketplace/ts-sdks/llamaindex` |
| Firebase Genkit | Tool definition | `/marketplace/ts-sdks/genkit` |
| Mastra | Agent tool integration | `/marketplace/ts-sdks/mastra` |

*Sources: [docs/marketplace/index.mdx:8-182]()*

## Integration Flow

```mermaid
sequenceDiagram
    participant SDK as "AI SDK"
    participant Gateway as "Gateway Service"
    participant Auth as "Authentication"
    participant Rate as "Rate Limiter"
    participant Tool as "Tool Origin"
    participant Billing as "Usage Tracking"
    
    SDK->>Gateway: "POST /@user/project/tool"
    Gateway->>Auth: "Validate API Token"
    Auth-->>Gateway: "Consumer Info"
    
    Gateway->>Rate: "Check Rate Limits"
    Rate-->>Gateway: "Rate Status"
    
    alt Rate Limit OK
        Gateway->>Tool: "Execute Tool"
        Tool-->>Gateway: "Tool Response"
        Gateway->>Billing: "Record Usage"
        Gateway-->>SDK: "HTTP 200 + Tool Result"
    else Rate Limited
        Gateway-->>SDK: "HTTP 429 Rate Limited"
    end
```

*Sources: Based on system architecture diagrams*

## Authentication and Authorization

AI SDKs authenticate with the Agentic platform using API tokens associated with consumer subscriptions. Each consumer has access to specific deployments based on their subscription plan.

### API Token Format

AI SDKs include the API token in the `Authorization` header:

```
Authorization: Bearer <consumer-api-token>
```

The Gateway Service validates tokens and resolves the associated consumer, project, and deployment information for tool execution.

*Sources: Based on authentication flow from system architecture*

## Tool Endpoint Structure

Published tools are accessible via HTTP endpoints following this pattern:

```
POST https://gateway.agentic.so/@{username}/{project}/{tool}
```

Where:
- `{username}` - The publisher's username or team slug
- `{project}` - The project identifier
- `{tool}` - The specific tool name

### Request Format

Tool requests follow OpenAPI specifications with JSON payloads:

```json
{
  "parameters": {
    "param1": "value1",
    "param2": "value2"
  }
}
```

### Response Format

Tool responses return structured JSON with results and metadata:

```json
{
  "result": "tool execution result",
  "metadata": {
    "execution_time": 150,
    "usage_tokens": 42
  }
}
```

*Sources: Based on OpenAPI service patterns from system architecture*

## Rate Limiting and Billing

The Gateway Service implements rate limiting and usage tracking for all tool executions:

### Rate Limiting

- Enforced per consumer subscription
- Configurable limits based on pricing plans
- Returns HTTP 429 when limits exceeded
- Implements sliding window rate limiting

### Usage Tracking

- Records tool execution metrics
- Tracks API calls, execution time, and resource usage
- Integrates with Stripe for billing
- Supports usage-based pricing models

*Sources: Based on Gateway Service architecture*

## Error Handling

AI SDKs should handle common error scenarios:

| HTTP Status | Error Type | Description |
|-------------|------------|-------------|
| 401 | Unauthorized | Invalid or missing API token |
| 403 | Forbidden | Access denied to requested tool |
| 404 | Not Found | Tool or deployment not found |
| 429 | Rate Limited | Rate limit exceeded |
| 500 | Internal Error | Tool execution failure |

## Best Practices

### Connection Management

- Reuse HTTP connections when possible
- Implement connection pooling for high-volume applications
- Set appropriate timeouts for tool execution

### Error Handling

- Implement exponential backoff for rate limit errors
- Log tool execution failures for debugging
- Provide fallback behavior for unavailable tools

### Performance Optimization

- Cache tool responses when appropriate
- Batch tool calls when possible
- Monitor tool execution latency

*Sources: Based on standard HTTP integration patterns*

## Python SDK Support

Python AI SDK integration is planned for future releases. The HTTP API endpoints can be used directly with Python HTTP clients until dedicated SDK support is available.

*Sources: [docs/marketplace/index.mdx:189-191]()*

---

# Page: HTTP API Integration

# HTTP API Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/public/not-found.jpg](apps/web/public/not-found.jpg)
- [apps/web/src/app/not-found.tsx](apps/web/src/app/not-found.tsx)
- [apps/web/src/app/providers.tsx](apps/web/src/app/providers.tsx)
- [apps/web/src/components/bootstrap.tsx](apps/web/src/components/bootstrap.tsx)
- [apps/web/src/components/dark-mode-toggle.tsx](apps/web/src/components/dark-mode-toggle.tsx)
- [apps/web/src/components/example-usage.tsx](apps/web/src/components/example-usage.tsx)
- [apps/web/src/components/loading-indicator/index.tsx](apps/web/src/components/loading-indicator/index.tsx)
- [apps/web/src/components/loading-indicator/styles.module.css](apps/web/src/components/loading-indicator/styles.module.css)
- [apps/web/src/lib/developer-config.ts](apps/web/src/lib/developer-config.ts)
- [apps/web/src/lib/query-client.ts](apps/web/src/lib/query-client.ts)
- [apps/web/tsconfig.json](apps/web/tsconfig.json)
- [examples/ts-sdks/ai-sdk/bin/weather.ts](examples/ts-sdks/ai-sdk/bin/weather.ts)
- [examples/ts-sdks/mastra/bin/weather.ts](examples/ts-sdks/mastra/bin/weather.ts)
- [turbo.json](turbo.json)

</details>



This document covers how to consume published tools via direct HTTP API calls to the Agentic Gateway. This approach provides the most flexibility for integrating tools into any application or system that can make HTTP requests.

For information about consuming tools via MCP clients, see [MCP Client Integration](#5.2). For SDK-based integration, see [AI SDK Integration](#5.3).

## Overview

The Agentic Platform exposes all published tools through a REST API via the MCP Gateway. This allows you to call any tool using standard HTTP requests without requiring SDK integration or MCP client setup.

```mermaid
graph TB
    Client[HTTP Client] --> Gateway[MCP Gateway]
    Gateway --> Tool[Published Tool]
    Gateway --> Auth[Authentication]
    Gateway --> Cache[Response Cache]
    Gateway --> Limits[Rate Limiting]
    
    Tool --> Response[Tool Response]
    Response --> Gateway
    Gateway --> Client
```

**HTTP API Flow**
Sources: [apps/web/src/lib/developer-config.ts:622-662]()

## API Endpoint Structure

HTTP requests are made to the gateway with the following URL pattern:

```
POST https://gateway.agentic.so/{identifier}/{tool}
```

Where:
- `{identifier}` is the project identifier (e.g., `@agentic/search`)
- `{tool}` is the specific tool name within the project

Sources: [apps/web/src/lib/developer-config.ts:634]()

## Authentication

API requests can be authenticated using Bearer token authentication:

```http
Authorization: Bearer YOUR_API_KEY
```

Authentication is optional for public tools but required for private tools or to access higher rate limits.

Sources: [apps/web/src/lib/developer-config.ts:643]()

## Request Format

All HTTP requests must:
- Use the `POST` method
- Include `Content-Type: application/json` header
- Send tool arguments as JSON in the request body

```mermaid
graph LR
    Args[Tool Arguments] --> JSON[JSON Payload]
    JSON --> Request[HTTP POST Request]
    Request --> Gateway[MCP Gateway]
    
    Headers[Headers] --> Request
    Headers --> ContentType["Content-Type: application/json"]
    Headers --> Auth["Authorization: Bearer token"]
```

**HTTP Request Structure**
Sources: [apps/web/src/lib/developer-config.ts:642-644]()

## Example Usage with cURL

The platform generates cURL commands for easy testing and integration:

```bash
curl -X POST \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -d '{"query": "example search query"}' \
  https://gateway.agentic.so/project-identifier/tool-name
```

Sources: [apps/web/src/lib/developer-config.ts:637-646]()

## Example Usage with HTTPie

HTTPie provides a more user-friendly syntax for HTTP requests:

```bash
http POST gateway.agentic.so/project-identifier/tool-name \
  Authorization:"Bearer YOUR_API_KEY" \
  query="example search query"
```

Sources: [apps/web/src/lib/developer-config.ts:649-660]()

## Code Generation System

The platform automatically generates HTTP integration examples through the `getCodeForHTTPConfig` function:

```mermaid
graph TB
    Config[DeveloperConfig] --> Generator[getCodeForHTTPConfig]
    Project[Project] --> Generator
    Tool[Tool] --> Generator
    Args[Example Args] --> Generator
    
    Generator --> cURL[cURL Example]
    Generator --> HTTPie[HTTPie Example]
    
    cURL --> UI[Example Usage UI]
    HTTPie --> UI
```

**HTTP Code Generation Flow**
Sources: [apps/web/src/lib/developer-config.ts:622-662](), [apps/web/src/components/example-usage.tsx:313-350]()

## Integration in Web Interface

The HTTP examples are displayed in the web interface through a tabbed system:

| Component | Purpose |
|-----------|---------|
| `ExampleUsage` | Main component that renders integration examples |
| `getCodeForDeveloperConfig` | Routes to appropriate code generator |
| `getCodeForHTTPConfig` | Generates HTTP-specific examples |
| `CodeSnippetBlock` | Renders the final code examples |

Sources: [apps/web/src/components/example-usage.tsx:37-123](), [apps/web/src/lib/developer-config.ts:121-167]()

## HTTP Target Selection

The system supports multiple HTTP client formats:

```mermaid
graph LR
    HTTPTarget[HTTP Target] --> cURL[cURL Format]
    HTTPTarget --> HTTPie[HTTPie Format]
    
    cURL --> Bash[Bash Command]
    HTTPie --> Bash2[Bash Command]
```

**HTTP Target Types**
Sources: [apps/web/src/lib/developer-config.ts:19-26]()

## Response Handling

HTTP responses from the gateway contain:
- Tool execution results in JSON format
- HTTP status codes indicating success/failure
- Headers with metadata (rate limiting, caching info)

The gateway handles the complexity of:
- Tool execution
- Result formatting
- Error handling
- Response caching

Sources: [apps/web/src/lib/developer-config.ts:622-662]()

## Configuration System

The HTTP integration is configured through the `DeveloperConfig` type:

```typescript
type DeveloperConfig = {
  target: Target           // 'http' for HTTP integration
  httpTarget: HTTPTarget   // 'curl' or 'httpie'
  // ... other targets
}
```

This configuration drives the code generation and UI display for HTTP examples.

Sources: [apps/web/src/lib/developer-config.ts:76-82](), [apps/web/src/lib/developer-config.ts:84-90]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.prettierignore](.prettierignore)
- [apps/e2e/.env.example](apps/e2e/.env.example)
- [apps/e2e/bin/seed-db.ts](apps/e2e/bin/seed-db.ts)
- [apps/e2e/src/env.ts](apps/e2e/src/env.ts)
- [apps/e2e/tsconfig.json](apps/e2e/tsconfig.json)
- [apps/gateway/src/lib/update-origin-request.ts](apps/gateway/src/lib/update-origin-request.ts)
- [apps/web/package.json](apps/web/package.json)
- [eslint.config.js](eslint.config.js)
- [package.json](package.json)
- [packages/cli/src/lib/utils.ts](packages/cli/src/lib/utils.ts)
- [packages/json-schema/src/coercion.ts](packages/json-schema/src/coercion.ts)
- [packages/json-schema/src/validate.ts](packages/json-schema/src/validate.ts)
- [packages/json-schema/src/validator.ts](packages/json-schema/src/validator.ts)
- [packages/json-schema/test/coercion.test.ts](packages/json-schema/test/coercion.test.ts)
- [packages/json-schema/test/index.test.ts](packages/json-schema/test/index.test.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [stdlib/core/src/message.ts](stdlib/core/src/message.ts)

</details>



This page provides information for contributors and developers working on the Agentic platform itself. It covers the repository structure, development workflow, build system, and essential tools needed to contribute to the codebase.

For information about using the Agentic CLI to publish tools, see [Publishing Tools](#4). For deploying and consuming tools in the marketplace, see [Consuming Tools](#5).

## Repository Architecture

The Agentic repository is structured as a monorepo containing two major systems: the legacy standard library and the new marketplace platform.

### Monorepo Structure

```mermaid
graph TB
    subgraph "Root Directory"
        PackageJson["package.json<br/>Main workspace config"]
        PnpmWorkspace["pnpm-workspace.yaml<br/>Workspace definitions"]
        TurboJson["turbo.json<br/>Build orchestration"]
    end
    
    subgraph "Application Layer"
        WebApp["apps/web/<br/>Next.js Frontend"]
        APIApp["apps/api/<br/>Hono Backend API"]
        GatewayApp["apps/gateway/<br/>Cloudflare Workers Gateway"]
        E2EApp["apps/e2e/<br/>End-to-end tests"]
    end
    
    subgraph "Platform Packages"
        PlatformCore["packages/platform-core/<br/>Core utilities"]
        PlatformTypes["packages/types/<br/>TypeScript definitions"]  
        PlatformValidators["packages/validators/<br/>Zod schemas"]
        APIClient["packages/api-client/<br/>HTTP client"]
        CLI["packages/cli/<br/>agentic command"]
    end
    
    subgraph "Standard Library (Legacy)"
        StdlibCore["stdlib/core/<br/>Core abstractions"]
        StdlibPackages["stdlib/*/<br/>40+ tool packages"]
        StdlibMain["stdlib/stdlib/<br/>Main export package"]
    end
    
    subgraph "Supporting"
        Docs["docs/<br/>Mint.dev documentation"]
        Fixtures["fixtures/<br/>Test fixtures"]
        Examples["examples/<br/>Usage examples"]
    end
    
    PackageJson --> PnpmWorkspace
    PnpmWorkspace --> WebApp
    PnpmWorkspace --> APIApp
    PnpmWorkspace --> GatewayApp
    PnpmWorkspace --> PlatformCore
    PnpmWorkspace --> StdlibCore
```

Sources: [pnpm-workspace.yaml:1-10](), [package.json:1-67]()

### Development Toolchain

```mermaid
graph LR
    subgraph "Package Management"
        PNPM["pnpm@10.13.1<br/>Package manager"]
        Catalog["pnpm catalog<br/>Centralized dependencies"]
    end
    
    subgraph "Build System"
        Turbo["turbo@2.5.5<br/>Build orchestration"]
        TSUp["tsup@8.5.0<br/>TypeScript bundling"]
        TSC["tsc@5.8.3<br/>Type checking"]
    end
    
    subgraph "Code Quality"
        ESLint["eslint@9.31.0<br/>Linting"]
        Prettier["prettier@3.6.2<br/>Formatting"]
        LintStaged["lint-staged@16.1.2<br/>Pre-commit hooks"]
    end
    
    subgraph "Testing"
        Vitest["vitest@3.2.4<br/>Unit testing"]
        E2ETests["apps/e2e<br/>Integration tests"]
    end
    
    PNPM --> Catalog
    Turbo --> TSUp
    Turbo --> TSC
    ESLint --> Prettier
    LintStaged --> ESLint
```

Sources: [package.json:34-56](), [pnpm-lock.yaml:456-458]()

## Development Workflow

### Core Development Commands

The repository uses `pnpm` with Turborepo for efficient development workflows:

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `pnpm dev` | Start development servers | `turbo dev --continue --filter=!./examples/**/*` |
| `pnpm build` | Build all packages | `turbo build --filter=!web --concurrency=32` |
| `pnpm test` | Run all tests | `turbo test --concurrency=32` |
| `pnpm test:typecheck` | Type checking | `turbo test:typecheck --concurrency=32` |
| `pnpm clean` | Clean build artifacts | `turbo clean` |

Sources: [package.json:15-32]()

### Code Quality Pipeline

```mermaid
graph TD
    subgraph "Pre-commit Hooks"
        GitHook["simple-git-hooks<br/>Git integration"]
        LintStaged["lint-staged<br/>Staged file processing"]
    end
    
    subgraph "Code Processing"
        PrettierCheck["prettier --write<br/>Format code"]
        ESLintFix["eslint --cache --fix<br/>Lint and fix"]
    end
    
    subgraph "CI Pipeline"
        TypeCheck["tsc --noEmit<br/>Type validation"]
        TestRun["vitest run<br/>Unit tests"]
        BuildCheck["turbo build<br/>Build validation"]
    end
    
    GitHook --> LintStaged
    LintStaged --> PrettierCheck
    LintStaged --> ESLintFix
    PrettierCheck --> TypeCheck
    ESLintFix --> TestRun
    TypeCheck --> BuildCheck
```

Sources: [package.json:58-66](), [eslint.config.js:1-55]()

### ESLint Configuration Structure

The ESLint configuration uses different rules for different parts of the codebase:

```mermaid
graph TB
    subgraph "Base Configuration"
        BaseConfig["@fisch0920/config/eslint<br/>Shared ESLint base"]
        DrizzlePlugin["eslint-plugin-drizzle<br/>Database linting"]
    end
    
    subgraph "File-specific Rules"
        GeneralFiles["**/*.ts, **/*.tsx<br/>no-console: error"]
        CLIFiles["packages/cli/src/**/*.ts<br/>no-console: off"]
        TestFiles["**/*.test.ts<br/>no-process-env: off"]
        WebFiles["apps/web/src/**/*<br/>no-console: off"]
        APIFiles["apps/api/src/**/*.ts<br/>drizzle rules enabled"]
    end
    
    subgraph "Ignored Patterns"
        IgnoreOut["**/out/**<br/>Build outputs"]
        IgnoreWrangler["**/.wrangler/**<br/>Cloudflare artifacts"]
        IgnoreGenerated["**/*.gen.ts<br/>Generated files"]
    end
    
    BaseConfig --> GeneralFiles
    BaseConfig --> CLIFiles
    DrizzlePlugin --> APIFiles
    GeneralFiles --> IgnoreOut
```

Sources: [eslint.config.js:4-54]()

## Package Management System

### Workspace Dependencies

The monorepo uses pnpm workspaces with a centralized catalog system for dependency management:

```mermaid
graph LR
    subgraph "Dependency Management"
        Catalog["pnpm catalog<br/>Central version definitions"]
        Workspaces["pnpm-workspace.yaml<br/>Package locations"]
    end
    
    subgraph "Workspace Types"
        Apps["apps/*<br/>Application workspaces"]
        Packages["packages/*<br/>Library packages"]
        Stdlib["stdlib/*<br/>Tool packages"]
        Examples["examples/**/*<br/>Example projects"]
    end
    
    subgraph "Version Control"
        LockFile["pnpm-lock.yaml<br/>Dependency lock"]
        CatalogVersions["@ai-sdk/openai: ^1.3.23<br/>hono: ^4.8.4<br/>zod: ^3.25.67"]
    end
    
    Catalog --> CatalogVersions
    Workspaces --> Apps
    Workspaces --> Packages
    LockFile --> Catalog
```

Sources: [pnpm-workspace.yaml:11-189](), [pnpm-lock.yaml:7-488]()

### Key Development Dependencies

Critical development tools and their versions:

| Tool | Version | Purpose |
|------|---------|---------|
| `typescript` | `^5.8.3` | Type system |
| `turbo` | `^2.5.5` | Build orchestration |
| `vitest` | `^3.2.4` | Testing framework |
| `eslint` | `^9.31.0` | Code linting |
| `prettier` | `^3.6.2` | Code formatting |
| `tsup` | `^8.5.0` | TypeScript bundling |

Sources: [pnpm-workspace.yaml:178-183]()

## Environment Configuration

### Development Environment Setup

Each application has its own environment configuration pattern:

```mermaid
graph TB
    subgraph "API Environment"
        APIEnv[".env<br/>Database, Auth, Stripe"]
        APIExample[".env.example<br/>Template file"]
    end
    
    subgraph "Gateway Environment"  
        GatewayWrangler["wrangler.toml<br/>Cloudflare configuration"]
        GatewaySecrets["wrangler secret<br/>Runtime secrets"]
    end
    
    subgraph "E2E Environment"
        E2EEnv["apps/e2e/.env<br/>Test credentials"]
        E2ESchema["envSchema<br/>Zod validation"]
    end
    
    subgraph "Web Environment"
        WebEnv[".env.local<br/>Next.js environment"]
        WebPublic["NEXT_PUBLIC_*<br/>Client-side vars"]
    end
    
    APIExample --> APIEnv
    E2ESchema --> E2EEnv
    GatewayWrangler --> GatewaySecrets
```

Sources: [apps/e2e/.env.example:1-19](), [apps/e2e/src/env.ts:10-36]()

### E2E Test Environment Schema

The E2E testing environment uses Zod schemas for validation:

```typescript
// Environment variables required for E2E testing
const envSchema = z.object({
  ENVIRONMENT: z.enum(['development', 'test', 'production']).default('development'),
  AGENTIC_API_BASE_URL: z.string().url().optional(),
  AGENTIC_DEV_EMAIL: z.string().email(),
  AGENTIC_DEV_PASSWORD: z.string().nonempty(),
  AGENTIC_DEV_ACCESS_TOKEN: z.string().nonempty(),
  AGENTIC_GATEWAY_BASE_URL: z.string().url().optional().default('http://localhost:8787')
})
```

Sources: [apps/e2e/src/env.ts:10-29]()

## Testing Infrastructure

### Test Database Seeding

The E2E test setup includes automated database seeding with fixtures:

```mermaid
graph TD
    subgraph "Test Data Setup"
        SeedScript["bin/seed-db.ts<br/>Database seeding script"]
        DevUser["Create 'dev' user<br/>Test fixtures deployment"]
        AgenticUser["Create 'agentic' user<br/>Example projects deployment"]
    end
    
    subgraph "Fixture Management"
        DevFixtures["src/dev-fixtures<br/>Test fixture definitions"]
        Examples["src/agentic-examples<br/>Example project definitions"]
        DeployProjects["deployProjects()<br/>Deployment automation"]
    end
    
    subgraph "API Integration"
        APIClient["AgenticApiClient<br/>HTTP client instance"]
        SignUp["signUpWithPassword()<br/>User registration"]
        Deploy["Deploy and publish<br/>Automated workflow"]
    end
    
    SeedScript --> DevUser
    SeedScript --> AgenticUser
    DevUser --> DevFixtures
    AgenticUser --> Examples
    DeployProjects --> Deploy
    APIClient --> SignUp
```

Sources: [apps/e2e/bin/seed-db.ts:1-69]()

## Build System Architecture

### Turborepo Configuration

The build system uses Turborepo for efficient task orchestration across the monorepo:

```mermaid
graph LR
    subgraph "Build Targets"
        BuildFilter["--filter=!web<br/>Exclude web app"]
        Concurrency["--concurrency=32<br/>Parallel execution"]
    end
    
    subgraph "Development Targets"
        DevFilter["--filter=!./examples/**/*<br/>Exclude examples"]
        ContinueFlag["--continue<br/>Keep running on errors"]
    end
    
    subgraph "Test Targets"
        TestTypecheck["test:typecheck<br/>TypeScript validation"]
        TestUnit["test:unit<br/>Unit test execution"]
        TestLint["test:lint<br/>ESLint validation"]
    end
    
    BuildFilter --> Concurrency
    DevFilter --> ContinueFlag
    TestTypecheck --> TestUnit
```

Sources: [package.json:16-26]()

This development setup provides a robust foundation for contributing to the Agentic platform, with automated quality checks, comprehensive testing, and efficient build processes across the entire monorepo.

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.prettierignore](.prettierignore)
- [apps/api/package.json](apps/api/package.json)
- [apps/e2e/package.json](apps/e2e/package.json)
- [apps/gateway/package.json](apps/gateway/package.json)
- [apps/web/package.json](apps/web/package.json)
- [eslint.config.js](eslint.config.js)
- [package.json](package.json)
- [packages/api-client/package.json](packages/api-client/package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/lib/utils.ts](packages/cli/src/lib/utils.ts)
- [packages/emails/package.json](packages/emails/package.json)
- [packages/hono/package.json](packages/hono/package.json)
- [packages/json-schema/package.json](packages/json-schema/package.json)
- [packages/openapi-utils/package.json](packages/openapi-utils/package.json)
- [packages/platform/package.json](packages/platform/package.json)
- [packages/tool-client/package.json](packages/tool-client/package.json)
- [packages/types/package.json](packages/types/package.json)
- [packages/validators/package.json](packages/validators/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [stdlib/core/src/message.ts](stdlib/core/src/message.ts)

</details>



This document provides a comprehensive overview of the Agentic monorepo structure, explaining how the codebase is organized across applications, packages, and supporting libraries. The repository contains two major systems: the legacy `@agentic/stdlib` tool library and the new Agentic Platform marketplace.

For information about the build system and development workflow, see [Build System](#6.2). For details about testing strategies, see [Testing](#6.3).

## Monorepo Organization

The Agentic repository is structured as a pnpm workspace with Turborepo for build orchestration. The workspace is organized into distinct layers, each serving specific purposes in the overall architecture.

```mermaid
graph TB
    subgraph "Agentic Monorepo"
        subgraph "Apps Layer"
            WebApp["apps/web<br/>Next.js Frontend"]
            APIApp["apps/api<br/>Hono Backend"]
            GatewayApp["apps/gateway<br/>Cloudflare Workers"]
            E2EApp["apps/e2e<br/>E2E Tests"]
        end
        
        subgraph "Packages Layer"
            CLI["packages/cli<br/>@agentic/cli"]
            Platform["packages/platform<br/>@agentic/platform"]
            APIClient["packages/api-client<br/>@agentic/platform-api-client"]
            ToolClient["packages/tool-client<br/>@agentic/platform-tool-client"]
            Types["packages/types<br/>@agentic/platform-types"]
            Validators["packages/validators<br/>@agentic/platform-validators"]
            Emails["packages/emails<br/>@agentic/platform-emails"]
            Hono["packages/hono<br/>@agentic/platform-hono"]
            JSONSchema["packages/json-schema<br/>@agentic/json-schema"]
            OpenAPIUtils["packages/openapi-utils<br/>@agentic/platform-openapi-utils"]
        end
        
        subgraph "Stdlib Layer (Legacy)"
            Core["stdlib/core<br/>@agentic/core"]
            StdlibTools["stdlib/*<br/>40+ Tool Packages"]
            SDKAdapters["stdlib/ai-sdk, langchain, etc.<br/>SDK Adapters"]
        end
        
        subgraph "Supporting Directories"
            Examples["examples/<br/>MCP Servers & SDK Examples"]
            Fixtures["fixtures/<br/>Test Fixtures"]
            Docs["docs/<br/>Documentation"]
        end
    end
```

**Workspace Configuration**

Sources: [pnpm-workspace.yaml:1-10]()

## Applications Layer

The `apps/` directory contains the main applications that compose the Agentic Platform. Each application serves a distinct role in the overall system architecture.

```mermaid
graph LR
    subgraph "Frontend"
        WebApp["apps/web<br/>web<br/>Next.js 15 + React 19"]
    end
    
    subgraph "Backend Services"
        APIApp["apps/api<br/>api<br/>Hono + PostgreSQL"]
        GatewayApp["apps/gateway<br/>gateway<br/>Cloudflare Workers"]
    end
    
    subgraph "Testing"
        E2EApp["apps/e2e<br/>@agentic/platform-e2e-tests<br/>Vitest E2E Tests"]
    end
    
    WebApp --> APIApp
    WebApp --> GatewayApp
    E2EApp --> APIApp
    E2EApp --> GatewayApp
```

### Web Application (`apps/web`)

The web application is a Next.js 15 frontend that serves as the user interface for the Agentic Platform marketplace. It provides interfaces for discovering tools, managing projects, and handling user accounts.

**Key Dependencies:**
- `@agentic/platform` - Core platform SDK
- `@agentic/platform-api-client` - API communication
- `@tanstack/react-query` - Data fetching and caching
- `next-themes` - Theme management
- `@radix-ui/*` - UI component primitives

Sources: [apps/web/package.json:1-90]()

### API Service (`apps/api`)

The API service is a Hono-based backend that handles business logic, user management, project operations, and integrations with external services like Stripe and GitHub.

**Key Dependencies:**
- `@agentic/platform-*` packages for shared functionality  
- `@fisch0920/drizzle-orm` - Database ORM
- `@hono/zod-openapi` - OpenAPI schema validation
- `stripe` - Payment processing
- `postgres` - Database connectivity

**Scripts:**
- `dev:server` - Development server with hot reload
- `dev:stripe` - Stripe webhook listener for local development
- `drizzle-kit` - Database migration and schema management

Sources: [apps/api/package.json:1-68]()

### Gateway Service (`apps/gateway`)

The gateway is a Cloudflare Workers-based service that provides the MCP (Model Context Protocol) gateway functionality, including rate limiting, caching, and request routing to tool providers.

**Key Dependencies:**
- `@modelcontextprotocol/sdk` - MCP protocol implementation
- `@sentry/cloudflare` - Error tracking for edge workers
- `agents` - Agent framework integration
- `@agentic/platform-*` packages for shared types and validation

**Deployment:**
- Uses `wrangler` for Cloudflare Workers deployment
- Includes Sentry sourcemap upload for error tracking
- Supports both development and production environments

Sources: [apps/gateway/package.json:1-52]()

### E2E Testing (`apps/e2e`)

The E2E testing application contains comprehensive integration tests for both HTTP API endpoints and MCP protocol interactions.

**Test Categories:**
- HTTP E2E tests (`e2e-http`) - API endpoint testing
- MCP E2E tests (`e2e-mcp`) - Model Context Protocol testing  
- Fixture deployment and publishing utilities

Sources: [apps/e2e/package.json:1-47]()

## Packages Layer

The `packages/` directory contains reusable libraries and utilities that are shared across the applications and can be published independently.

```mermaid
graph TB
    subgraph "Public SDKs"
        CLI["@agentic/cli<br/>packages/cli<br/>Command Line Interface"]
        Platform["@agentic/platform<br/>packages/platform<br/>Public SDK"]
        ToolClient["@agentic/platform-tool-client<br/>packages/tool-client<br/>Tool Consumer SDK"]
    end
    
    subgraph "Core Libraries"
        Types["@agentic/platform-types<br/>packages/types<br/>Shared Types & Schemas"]
        Validators["@agentic/platform-validators<br/>packages/validators<br/>Validation Utilities"]
        APIClient["@agentic/platform-api-client<br/>packages/api-client<br/>HTTP API Client"]
        JSONSchema["@agentic/json-schema<br/>packages/json-schema<br/>JSON Schema Validator"]
    end
    
    subgraph "Internal Libraries"
        Emails["@agentic/platform-emails<br/>packages/emails<br/>Email Templates"]
        Hono["@agentic/platform-hono<br/>packages/hono<br/>Hono Utilities"]
        OpenAPIUtils["@agentic/platform-openapi-utils<br/>packages/openapi-utils<br/>OpenAPI Processing"]
    end
    
    CLI --> Platform
    CLI --> APIClient
    ToolClient --> APIClient
    Platform --> Types
    Platform --> Validators
    APIClient --> Types
```

### Public SDKs

**CLI Package (`@agentic/cli`)**
The command-line interface for publishing and managing tools on the Agentic Platform.

**Key Commands:**
- `agentic login` - Authentication
- `agentic deploy` - Deploy tool configurations
- `agentic publish` - Publish tools to marketplace

**Platform SDK (`@agentic/platform`)**
The main SDK for developers building on top of the Agentic platform, providing configuration utilities and deployment helpers.

**Tool Client (`@agentic/platform-tool-client`)**  
SDK for consumers who want to use published tools in their AI applications.

Sources: [packages/cli/package.json:1-55](), [packages/platform/package.json:1-56](), [packages/tool-client/package.json:1-51]()

### Core Libraries

**Types Package (`@agentic/platform-types`)**
Contains shared TypeScript types, Zod schemas, and OpenAPI type definitions used throughout the platform.

**Generation Scripts:**
- `generate:openapi` - Generate types from API schema
- `generate:json-schema` - Generate JSON schema for project configuration

**Validators Package (`@agentic/platform-validators`)**
Provides validation utilities for core platform identifiers and data formats.

**API Client (`@agentic/platform-api-client`)**
HTTP client for communicating with the Agentic Platform API, with built-in type safety and error handling.

Sources: [packages/types/package.json:1-60](), [packages/validators/package.json:1-49](), [packages/api-client/package.json:1-50]()

### Internal Libraries

**Emails Package (`@agentic/platform-emails`)**
React Email templates for platform notifications and user communications.

**Hono Utilities (`@agentic/platform-hono`)**
Shared utilities for Hono-based services, including middleware, error handling, and Sentry integration.

**OpenAPI Utils (`@agentic/platform-openapi-utils`)**
Utilities for processing and validating OpenAPI specifications for tool publishing.

Sources: [packages/emails/package.json:1-37](), [packages/hono/package.json:1-39](), [packages/openapi-utils/package.json:1-59]()

## Stdlib Layer (Legacy)

The `stdlib/` directory contains the legacy `@agentic/stdlib` system, which provides 40+ pre-built AI tools and SDK adapters for various AI frameworks.

```mermaid
graph TB
    subgraph "Legacy Stdlib System"
        Core["stdlib/core<br/>@agentic/core<br/>Core utilities, Msg interface"]
        
        subgraph "AI Tools (40+ packages)"
            SearchTools["Search Tools<br/>serper, bing, duckduckgo"]
            DataTools["Data Tools<br/>airtable, notion, github"]
            AITools["AI Tools<br/>openai, anthropic, midjourney"]
            UtilTools["Utility Tools<br/>calculator, weather, wikipedia"]
        end
        
        subgraph "SDK Adapters"
            AISDK["ai-sdk<br/>@agentic/ai-sdk"]
            LangChain["langchain<br/>@agentic/langchain"]
            LlamaIndex["llamaindex<br/>@agentic/llamaindex"]
            Genkit["genkit<br/>@agentic/genkit"]
            Mastra["mastra<br/>@agentic/mastra"]
        end
        
        Core --> SearchTools
        Core --> DataTools  
        Core --> AITools
        Core --> UtilTools
        
        AISDK --> Core
        LangChain --> Core
        LlamaIndex --> Core
        Genkit --> Core
        Mastra --> Core
    end
```

### Core Package (`@agentic/core`)

The core package provides fundamental utilities including the `Msg` interface for OpenAI-compatible message handling and the `AIFunction` decorator system.

**Key Exports:**
- `Msg` - Message interface and utility functions
- `@aiFunction` - Decorator for creating AI-callable functions
- Utility functions for string cleaning and model formatting

Sources: [stdlib/core/src/message.ts:1-472]()

### Tool Packages

The stdlib contains 40+ individual tool packages, each providing specific functionality:

- **Search Tools**: `@agentic/serper`, `@agentic/bing`, `@agentic/duckduckgo`, `@agentic/exa`
- **Data Sources**: `@agentic/airtable`, `@agentic/notion`, `@agentic/github`  
- **Communication**: `@agentic/twitter`, `@agentic/slack`, `@agentic/twilio`
- **AI Services**: `@agentic/openai`, `@agentic/anthropic`, `@agentic/midjourney`
- **Utilities**: `@agentic/calculator`, `@agentic/weather`, `@agentic/wikipedia`

### SDK Adapters

The stdlib provides adapters for major AI SDK frameworks, allowing tools to be used across different AI development environments.

Sources: Based on workspace structure and package dependencies visible in lock file

## Supporting Directories

### Examples (`examples/`)

The examples directory contains sample implementations and integration guides organized into two main categories:

```mermaid
graph LR
    subgraph "examples/"
        subgraph "MCP Servers"
            MCPContext7["mcp-servers/context7<br/>Context awareness example"]
            MCPGitHub["mcp-servers/github<br/>GitHub integration"]
            MCPSearch["mcp-servers/search<br/>Search functionality"]
            MCPXMCP["mcp-servers/xmcp<br/>Extended MCP example"]
        end
        
        subgraph "TypeScript SDK Examples"
            TSAISDK["ts-sdks/ai-sdk<br/>Vercel AI SDK integration"]
            TSGenkit["ts-sdks/genkit<br/>Firebase Genkit example"]
            TSLangChain["ts-sdks/langchain<br/>LangChain integration"]
            TSLlamaIndex["ts-sdks/llamaindex<br/>LlamaIndex example"]
            TSMastra["ts-sdks/mastra<br/>Mastra framework example"]
            TSOpenAI["ts-sdks/openai<br/>Direct OpenAI SDK usage"]
        end
    end
```

### Fixtures (`fixtures/`)

Test fixtures provide sample configurations and deployments for testing purposes:

- `fixtures/valid/basic-mcp` - Basic MCP server configuration
- `fixtures/valid/everything-openapi` - Comprehensive OpenAPI service example

### Documentation (`docs/`)

Contains documentation built with Mint, providing user guides and API references.

Sources: [pnpm-workspace.yaml:1-10](), [eslint.config.js:16-17]()

## Build System Integration

The monorepo uses several key configuration files to coordinate the build system:

**Package Management:**
- `pnpm-workspace.yaml` - Defines workspace packages and catalog dependencies
- `package.json` - Root configuration with Turborepo scripts

**Code Quality:**
- `eslint.config.js` - Shared ESLint configuration with package-specific rules
- `.prettierignore` - Excludes auto-generated files from formatting

**Build Orchestration:**
- Turborepo handles parallel builds and dependency resolution
- Individual packages use `tsup` for TypeScript compilation
- Apps use framework-specific build systems (Next.js, Wrangler)

Sources: [package.json:15-32](), [eslint.config.js:1-55](), [.prettierignore:1-6]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.prettierignore](.prettierignore)
- [apps/web/package.json](apps/web/package.json)
- [eslint.config.js](eslint.config.js)
- [package.json](package.json)
- [packages/cli/src/lib/utils.ts](packages/cli/src/lib/utils.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [stdlib/core/src/message.ts](stdlib/core/src/message.ts)

</details>



This page documents the build infrastructure used in the Agentic project, including the toolchain, configuration, build pipeline, and development workflows. It covers the technical aspects of how code is built, tested, and packaged in the monorepo. For information about the overall project organization, see [Project Structure](#5.1).

## Overview

The Agentic codebase uses a modern TypeScript build system based on several key technologies:

1. **pnpm**: Fast, disk-space efficient package manager that supports workspaces
2. **Turborepo**: High-performance build system for JavaScript/TypeScript monorepos
3. **tsup**: TypeScript bundler built on esbuild for fast compilation
4. **ESLint & Prettier**: Code linting and formatting tools
5. **GitHub Actions**: CI/CD automation

### Build System Architecture

```mermaid
flowchart TD
    subgraph "Build & Development System"
        PNPM["pnpm\nPackage Manager"]
        Turbo["Turborepo\nBuild Orchestrator"]
        TSUP["tsup\nTypeScript Bundler"]
        ESLint["ESLint\nCode Linting"]
        Prettier["Prettier\nCode Formatting"]
        TS["TypeScript\nType Checking"]
        
        PNPM -->|"orchestrates tasks"| Turbo
        Turbo -->|"compilation via"| TSUP
        Turbo -->|"runs"| ESLint
        Turbo -->|"runs"| Prettier
        Turbo -->|"runs"| TS
    end
    
    subgraph "Development Workflow"
        Dev["Development"] -.->|"pnpm dev"| Watch
        Watch["Watch Mode"] -->|"triggers"| FastBuild["Fast Incremental Build"]
        Code["Code Changes"] -->|"trigger"| Watch
        DevTest["Unit Tests"] -.->|"pnpm test:unit"| Watch
    end
    
    subgraph "Build Pipeline"
        Build["Build Process"] -->|"generates"| Dist["dist/"]
        Test["Test Suite"] -->|"validates"| Build
        TSUP -->|"bundles to"| Dist
        Dist -->|"used by"| Packages["Package Consumers"]
    end
    
    PNPM -->|"manages"| Dev
    Turbo -->|"controls"| Build
    Turbo -->|"runs"| Test
    
    CI["GitHub Actions\nCI/CD"] -->|"executes"| Build
    CI -->|"runs"| Test
```

Sources: [package.json:15-33](), [turbo.json:1-38](), [.github/workflows/main.yml:1-29]()

## Package Manager (pnpm)

Agentic uses pnpm as its package manager, which provides several advantages:

- Efficient disk usage through content-addressable storage
- Fast installation times
- Strict dependency management 
- First-class monorepo support through workspaces

### Workspace Configuration

```mermaid
flowchart TD
    Root["Root Project"] -->|"contains"| Apps["apps/*"]
    Root -->|"contains"| Packages["packages/*"]
    Root -->|"contains"| Stdlib["stdlib/*"]
    Root -->|"contains"| Examples["examples/*"]
    Root -->|"contains"| Docs["docs"]
    Root -->|"contains"| Fixtures["fixtures"]
    
    Apps -->|"defines"| ApiApp["apps/api\nAPI Service"]
    Apps -->|"defines"| WebApp["apps/web\nNext.js Frontend"] 
    Apps -->|"defines"| GatewayApp["apps/gateway\nCloudflare Worker"]
    Apps -->|"defines"| E2EApp["apps/e2e\nE2E Tests"]
    
    Packages -->|"defines"| PlatformPkgs["@agentic/platform-*\nPlatform Packages"]
    Packages -->|"defines"| CliPkg["@agentic/cli\nCLI Tool"]
    Packages -->|"defines"| JsonSchemaPkg["@agentic/json-schema"]
    
    Stdlib -->|"defines"| CorePkg["@agentic/core"]
    Stdlib -->|"defines"| AdapterPkgs["SDK Adapters\n(@agentic/ai-sdk, etc.)"]
    Stdlib -->|"defines"| ToolPkgs["Tool Packages\n(@agentic/serper, etc.)"]
    
    Examples -->|"contains"| McpExamples["examples/mcp-servers/*"]
    Examples -->|"contains"| SdkExamples["examples/ts-sdks/*"]
    
    Fixtures -->|"contains"| ValidFixtures["fixtures/valid/*"]
```

The workspace is configured in `pnpm-workspace.yaml`:

```yaml
packages:
  - packages/*
  - stdlib/*
  - apps/*
  - docs
  - fixtures
  - fixtures/valid/*
  - examples/mcp-servers/*
  - examples/ts-sdks/*
```

This defines a comprehensive monorepo structure with multiple workspace types. The `package.json` specifies `pnpm@10.13.1` as the required package manager.

Sources: [pnpm-workspace.yaml:1-10](), [package.json:10]()

## Build Orchestration with Turborepo

Turborepo manages the build process across all packages in the monorepo, handling:

- Task dependencies and execution order
- Intelligent caching for faster builds
- Parallel execution where possible
- Consistent logging and output

### Turbo Task Configuration

| Task | Description | Dependencies | Output | Concurrency |
|------|-------------|--------------|--------|-------------|
| `build` | Builds all packages excluding web | Dependent package builds | `dist/**`, `.next/**` | 32 |
| `dev` | Development mode (watch) | None | None (persistent) | N/A |
| `test` | Runs all test suites | Format, lint, typecheck, unit tests | Test results | 32 |
| `test:lint` | Runs ESLint | Root and dependent package linting | Lint results | N/A |
| `test:typecheck` | Runs TypeScript type checking | Dependent package typechecking | Type errors | N/A |
| `test:unit` | Runs unit tests | Dependent package unit tests | Test results | N/A |
| `test:format` | Checks code formatting | Root format check | Format errors | N/A |
| `clean` | Cleans build artifacts | Dependent package cleaning | None | N/A |
| `docs` | Runs documentation server | None | None (persistent) | N/A |

The `turbo.json` file configures these tasks:

```json
{
  "tasks": {
    "build": {
      "dependsOn": ["^build"],
      "outputs": ["dist/**", ".next/**", "!.next/cache/**"],
      "outputLogs": "new-only",
      "inputs": ["$TURBO_DEFAULT$", ".env", ".env.*"]
    },
    "test": {
      "dependsOn": ["test:format", "test:lint", "test:typecheck", "test:unit"]
    },
    "dev": {
      "cache": false,
      "persistent": true
    },
    "docs": {
      "cache": false,
      "persistent": true
    }
  }
}
```

In the root `package.json`, these tasks are invoked via npm scripts:

```json
"scripts": {
  "build": "turbo build --filter=!web --concurrency=32",
  "dev": "turbo dev --continue --filter=!./examples/*",
  "test": "turbo test --concurrency=32",
  "test:lint": "eslint --cache .",
  "test:typecheck": "turbo test:typecheck --concurrency=32",
  "test:unit": "turbo test:unit --concurrency=32"
}
```

Sources: [turbo.json:1-44](), [package.json:15-32]()

## Build Tools and Configuration

### TypeScript Bundling with tsup

Tsup is used to compile TypeScript code into JavaScript for distribution. It's built on esbuild, making it significantly faster than the standard TypeScript compiler. The `@fisch0920/config` package provides shared configuration across the monorepo.

Key build characteristics:
- Entry point: `src/index.ts` (the main entry file for each package)
- Output: ES modules in the `dist/` directory  
- Target: Node.js 18+
- TypeScript declarations are generated
- Source maps are enabled for debugging
- No minification to preserve readability

### Application-Specific Build Processes

Different applications in the monorepo use specialized build tools:

| Application | Build Tool | Target | Configuration |
|-------------|------------|--------|---------------|
| `apps/api` | `tsup` | Node.js server | Hono API with PostgreSQL |
| `apps/web` | Next.js | Static/SSR web app | React with Tailwind CSS |
| `apps/gateway` | Wrangler | Cloudflare Worker | Edge runtime with Hono |
| `apps/e2e` | `tsx` | Test runner | Vitest for E2E testing |

### Web Application Build

The web application uses Next.js with specific build configuration:

```json
"scripts": {
  "dev": "next dev",
  "build": "next build", 
  "start": "next start"
}
```

### Gateway Worker Build

The gateway uses Wrangler for Cloudflare Workers deployment:

```json
"scripts": {
  "dev": "wrangler dev",
  "deploy": "wrangler deploy --env production --outdir dist --upload-source-maps"
}
```

### API Service Build

The API service uses `tsup` with development and production modes:

```json
"scripts": {
  "build": "tsup",
  "dev": "run-p dev:*",
  "dev:server": "dotenvx run -- tsx src/server.ts"
}
```

Sources: [apps/web/package.json:14-21](), [apps/gateway/package.json:16-24](), [apps/api/package.json:16-28]()

## Code Quality Tools

The project uses several tools to ensure code quality:

### ESLint and Prettier

Code style and quality are enforced using ESLint for linting and Prettier for formatting. These configurations are in the root `package.json`:

```json
"prettier": "@fisch0920/config/prettier",
"lint-staged": {
  "*.{ts,tsx}": [
    "prettier --ignore-unknown --write",
    "eslint --fix"
  ]
}
```

### Pre-commit Hooks

Pre-commit hooks ensure code quality before commits:

```json
"simple-git-hooks": {
  "pre-commit": "pnpm lint-staged"
}
```

The lint-staged configuration processes TypeScript files:

```json
"lint-staged": {
  "*.{ts,tsx}": [
    "prettier --ignore-unknown --write",
    "eslint --cache --fix"
  ]
}
```

This runs Prettier formatting and ESLint fixing on staged TypeScript files before they're committed.

Sources: [eslint.config.js:1-55](), [package.json:57-66]()

## Package Management and Dependencies

### Dependency Catalog System

The project uses pnpm's catalog feature to centralize dependency versions across the monorepo. The catalog is defined in `pnpm-workspace.yaml` and includes over 180 shared dependencies:

```yaml
catalog:
  '@ai-sdk/openai': ^1.3.23
  'hono': ^4.8.4
  'typescript': ^5.8.3
  'turbo': ^2.5.5
  'zod': ^3.25.67
  # ... many more dependencies
```

Packages reference catalog dependencies using the `catalog:` specifier:

```json
"dependencies": {
  "@agentic/platform-core": "workspace:*",
  "hono": "catalog:",
  "zod": "catalog:"
}
```

### Workspace Dependencies

Internal packages use workspace dependencies with the `workspace:*` specifier to reference other packages in the monorepo. This ensures proper linking during development and accurate versioning during publication.

### Lock File Management

The project maintains a single `pnpm-lock.yaml` file at the root level, ensuring consistent dependency resolution across all packages. The lock file specifies:

- `lockfileVersion: '9.0'`
- `autoInstallPeers: true` 
- `excludeLinksFromLockfile: false`
- Specific settings for build dependencies and ignored packages

The lock file also includes configuration for `ignoredBuiltDependencies`, `onlyBuiltDependencies`, and `updateConfig` with dependency ignore rules.

Sources: [pnpm-workspace.yaml:11-190](), [pnpm-lock.yaml:1-6](), [pnpm-lock.yaml:8-488]()

## Development Workflow

### Common Development Commands

| Command | Description | Scope |
|---------|-------------|-------|
| `pnpm install` | Install all dependencies | All workspaces |
| `pnpm dev` | Start development mode (excludes examples) | All apps/packages |
| `pnpm build` | Build all packages (excludes web) | All packages |
| `pnpm test` | Run all tests with max concurrency | All packages |
| `pnpm test:lint` | Run ESLint with cache | Root + all packages |
| `pnpm test:typecheck` | Run TypeScript type checking | All packages |
| `pnpm test:unit` | Run unit tests | All packages |
| `pnpm fix` | Auto-fix linting and formatting issues | All files |
| `pnpm clean` | Clean build artifacts | All packages |
| `pnpm docs` | Start documentation server | docs package |
| `pnpm knip` | Run unused dependency analysis | Root |
| `pnpm release` | Publish packages after build | All packages |

### Development Process

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Code as "Source Code"
    participant PNPM as "pnpm"
    participant TS as "TypeScript"
    participant Turbo as "Turborepo"
    participant CI as "GitHub Actions"
    
    Dev->>PNPM: pnpm install
    PNPM->>Code: Install dependencies
    
    Dev->>PNPM: pnpm dev
    PNPM->>Turbo: Start watch mode
    Turbo->>Code: Monitor for changes
    
    Dev->>Code: Make changes
    Code->>Turbo: Trigger incremental build
    Turbo->>TS: Compile changes
    TS-->>Dev: Show errors/warnings
    
    Dev->>PNPM: pnpm test
    PNPM->>Turbo: Run test suite
    Turbo-->>Dev: Report test results
    
    Dev->>Code: Commit changes
    Code->>CI: Trigger CI workflow
    CI->>PNPM: Run full build & tests
    PNPM-->>CI: Report results
    CI-->>Dev: Status notification
```

The typical development workflow involves:

1. Install dependencies with `pnpm install`
2. Start development mode with `pnpm dev`
3. Make code changes (automatic incremental builds occur)
4. Run tests with `pnpm test` 
5. Fix any issues with `pnpm fix`
6. Commit changes (pre-commit hooks run automatically)
7. CI pipeline validates changes across multiple Node.js versions

Sources: [package.json:15-33](), [turbo.json:1-38]()

## Summary

Agentic's build system provides a solid foundation for TypeScript development in a monorepo structure. It leverages modern tools like pnpm, Turborepo, and tsup to enable efficient development workflows, consistent code quality, and reliable package distribution. The build pipeline ensures that all packages are properly compiled, tested, and ready for consumption by downstream dependencies.

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/e2e/.env.example](apps/e2e/.env.example)
- [apps/e2e/bin/seed-db.ts](apps/e2e/bin/seed-db.ts)
- [apps/e2e/src/__snapshots__/http-e2e.test.ts.snap](apps/e2e/src/__snapshots__/http-e2e.test.ts.snap)
- [apps/e2e/src/__snapshots__/mcp-e2e.test.ts.snap](apps/e2e/src/__snapshots__/mcp-e2e.test.ts.snap)
- [apps/e2e/src/env.ts](apps/e2e/src/env.ts)
- [apps/e2e/src/http-e2e.test.ts](apps/e2e/src/http-e2e.test.ts)
- [apps/e2e/src/http-fixtures.ts](apps/e2e/src/http-fixtures.ts)
- [apps/e2e/src/mcp-e2e.test.ts](apps/e2e/src/mcp-e2e.test.ts)
- [apps/e2e/src/mcp-fixtures.ts](apps/e2e/src/mcp-fixtures.ts)
- [apps/e2e/tsconfig.json](apps/e2e/tsconfig.json)
- [apps/gateway/src/lib/resolve-origin-tool-call.ts](apps/gateway/src/lib/resolve-origin-tool-call.ts)
- [apps/gateway/src/lib/update-origin-request.ts](apps/gateway/src/lib/update-origin-request.ts)
- [packages/json-schema/src/coercion.ts](packages/json-schema/src/coercion.ts)
- [packages/json-schema/src/validate.ts](packages/json-schema/src/validate.ts)
- [packages/json-schema/src/validator.ts](packages/json-schema/src/validator.ts)
- [packages/json-schema/test/coercion.test.ts](packages/json-schema/test/coercion.test.ts)
- [packages/json-schema/test/index.test.ts](packages/json-schema/test/index.test.ts)
- [packages/types/src/tools.ts](packages/types/src/tools.ts)

</details>



This page documents the comprehensive end-to-end testing strategy for the Agentic platform, focusing on testing the gateway service and its interactions with various tool origins. The testing system validates HTTP and MCP (Model Context Protocol) endpoints, caching behavior, rate limiting, authentication, and error handling across different deployment configurations.

For information about the gateway service architecture being tested, see [Gateway Service](#3.2). For details about tool publishing and deployment, see [Publishing Tools](#4).

## Test Architecture Overview

The Agentic testing system is built around comprehensive end-to-end tests that validate the entire gateway service functionality through both HTTP and MCP protocols.

```mermaid
graph TB
    subgraph "Test Runner Environment"
        TestRunner["Vitest Test Runner"]
        HTTPTests["HTTP E2E Tests<br/>http-e2e.test.ts"]
        MCPTests["MCP E2E Tests<br/>mcp-e2e.test.ts"]
    end
    
    subgraph "Test Fixtures"
        HTTPFixtures["HTTP Test Fixtures<br/>http-fixtures.ts"]
        MCPFixtures["MCP Test Fixtures<br/>mcp-fixtures.ts"]
        DevFixtures["Development Test Data<br/>dev-fixtures.ts"]
    end
    
    subgraph "Gateway Under Test"
        Gateway["MCP Gateway<br/>Cloudflare Workers"]
        API["Backend API<br/>Hono + PostgreSQL"]
    end
    
    subgraph "Test Origins"
        TestBasicOpenAPI["@dev/test-basic-openapi<br/>OpenAPI Origin"]
        TestEverythingOpenAPI["@dev/test-everything-openapi<br/>OpenAPI Origin"]
        TestBasicMCP["@dev/test-basic-mcp<br/>MCP Origin"]
    end
    
    subgraph "Test Infrastructure"
        SeedScript["Database Seeding<br/>seed-db.ts"]
        SnapShots["Test Snapshots<br/>__snapshots__/"]
        EnvConfig["Environment Config<br/>env.ts"]
    end
    
    TestRunner --> HTTPTests
    TestRunner --> MCPTests
    HTTPTests --> HTTPFixtures
    MCPTests --> MCPFixtures
    
    HTTPTests --> Gateway
    MCPTests --> Gateway
    Gateway --> API
    
    Gateway --> TestBasicOpenAPI
    Gateway --> TestEverythingOpenAPI  
    Gateway --> TestBasicMCP
    
    SeedScript --> API
    SeedScript --> DevFixtures
    
    HTTPTests --> SnapShots
    MCPTests --> SnapShots
    
    HTTPTests --> EnvConfig
    MCPTests --> EnvConfig
```

**Sources:** [apps/e2e/src/http-e2e.test.ts:1-193](), [apps/e2e/src/mcp-e2e.test.ts:1-240](), [apps/e2e/src/http-fixtures.ts:1-744](), [apps/e2e/src/mcp-fixtures.ts:1-681]()

## HTTP Testing System

The HTTP testing system validates gateway endpoints through direct HTTP requests, testing both OpenAPI and MCP tool origins through the gateway's HTTP interface.

### HTTP Test Execution Flow

```mermaid
sequenceDiagram
    participant Runner as "http-e2e.test.ts"
    participant Ky as "ky HTTP Client"
    participant Gateway as "Gateway Service"
    participant Origin as "Tool Origin"
    participant Snapshots as "Test Snapshots"
    
    Runner->>Runner: "Load fixtureSuites from http-fixtures.ts"
    
    loop "For each E2ETestFixtureSuite"
        Runner->>Runner: "Process fixture.request config"
        Runner->>Ky: "ky(fixture.path, request options)"
        Ky->>Gateway: "HTTP Request to tool endpoint"
        Gateway->>Origin: "Forward to origin (OpenAPI/MCP)"
        Origin->>Gateway: "Tool response"
        Gateway->>Ky: "HTTP Response with headers"
        Ky->>Runner: "Response with status, body, headers"
        
        Runner->>Runner: "Validate response.status"
        Runner->>Runner: "Validate response.headers"
        Runner->>Runner: "Parse response body (JSON/text)"
        
        alt "fixture.response.validate function"
            Runner->>Runner: "Execute custom validation"
        end
        
        alt "fixture.response.snapshot === true"
            Runner->>Snapshots: "expect(body).toMatchSnapshot()"
        end
        
        alt "compareResponseBodies === true"
            Runner->>Runner: "Compare with previous fixture response"
        end
    end
```

**Sources:** [apps/e2e/src/http-e2e.test.ts:74-177](), [apps/e2e/src/http-fixtures.ts:72-744]()

### HTTP Test Configuration Types

The HTTP testing system uses strongly-typed fixture definitions:

```mermaid
classDiagram
    class E2ETestFixture {
        +string path
        +number? timeout
        +boolean? only
        +boolean? debug
        +object? request
        +object? response
    }
    
    class E2ETestFixtureSuite {
        +string title
        +E2ETestFixture[] fixtures
        +boolean? only
        +boolean? sequential
        +boolean? compareResponseBodies
        +boolean? debug
        +boolean? snapshot
        +number? repeat
        +number? repeatConcurrency
        +function? repeatSuccessCriteria
    }
    
    class RequestConfig {
        +string method
        +Record searchParams
        +Record headers
        +Record json
        +any body
    }
    
    class ResponseConfig {
        +number status
        +string contentType
        +Record headers
        +any body
        +function validate
        +boolean snapshot
    }
    
    E2ETestFixtureSuite --> E2ETestFixture
    E2ETestFixture --> RequestConfig
    E2ETestFixture --> ResponseConfig
```

**Sources:** [apps/e2e/src/http-fixtures.ts:3-67]()

## MCP Testing System

The MCP testing system validates the gateway's MCP protocol implementation using the `@modelcontextprotocol/sdk` client library to test tool calls through the MCP interface.

### MCP Test Execution Flow

```mermaid
sequenceDiagram
    participant Runner as "mcp-e2e.test.ts"
    participant McpClient as "@modelcontextprotocol/sdk Client"
    participant Transport as "StreamableHTTPClientTransport"
    participant Gateway as "Gateway MCP Endpoint"
    participant Origin as "Tool Origin"
    
    Runner->>McpClient: "new McpClient(fixtureSuite.path)"
    Runner->>Transport: "new StreamableHTTPClientTransport(url)"
    Runner->>McpClient: "client.connect(transport)"
    Runner->>McpClient: "client.listTools()"
    McpClient->>Gateway: "MCP listTools request"
    Gateway->>Runner: "Available tools list"
    
    loop "For each MCPE2ETestFixture"
        Runner->>McpClient: "client.callTool(name, arguments, _meta)"
        McpClient->>Transport: "MCP tool call request"
        Transport->>Gateway: "HTTP POST with MCP payload"
        Gateway->>Origin: "Forward to origin server"
        Origin->>Gateway: "Tool execution result"
        Gateway->>Transport: "MCP response with _meta.agentic"
        Transport->>McpClient: "Parsed MCP response"
        McpClient->>Runner: "Tool call result"
        
        Runner->>Runner: "Validate result.isError"
        Runner->>Runner: "Validate result.content"
        Runner->>Runner: "Validate result.structuredContent"
        Runner->>Runner: "Validate result._meta.agentic metadata"
        
        alt "fixture.response.validate function"
            Runner->>Runner: "Execute custom validation"
        end
        
        alt "expectedStableSnapshot === true"
            Runner->>Runner: "expect(stableResult).toMatchSnapshot()"
        end
    end
    
    Runner->>McpClient: "client.close()"
```

**Sources:** [apps/e2e/src/mcp-e2e.test.ts:29-56](), [apps/e2e/src/mcp-e2e.test.ts:108-134]()

## Test Fixtures and Scenarios

The testing system covers comprehensive scenarios across multiple test origins and behaviors.

### Test Coverage Matrix

| Test Category | HTTP Tests | MCP Tests | Description |
|---------------|------------|-----------|-------------|
| **Basic Success Cases** | ✅ | ✅ | Standard tool calls with valid parameters |
| **Error Handling** | ✅ | ✅ | Invalid parameters, missing tools, type errors |
| **Caching Behavior** | ✅ | ✅ | BYPASS, HIT, MISS, DYNAMIC cache statuses |
| **Rate Limiting** | ✅ | ✅ | Custom rate limits, strict vs approximate modes |
| **Authentication** | ✅ | ✅ | Header injection, customer metadata |
| **Deployment Versions** | ✅ | ✅ | @latest, @dev, hash-based deployments |
| **Tool Configuration** | ✅ | ✅ | Pure tools, disabled tools, custom configs |

**Sources:** [apps/e2e/src/http-fixtures.ts:72-722](), [apps/e2e/src/mcp-fixtures.ts:80-679]()

### Key Test Origins

```mermaid
graph LR
    subgraph "Test Deployments"
        BasicOpenAPI["@dev/test-basic-openapi<br/>Basic OpenAPI origin<br/>getPost tool"]
        EverythingOpenAPI["@dev/test-everything-openapi<br/>Complex OpenAPI origin<br/>Multiple tool configurations"]
        BasicMCP["@dev/test-basic-mcp<br/>Basic MCP origin<br/>add, echo tools"]
    end
    
    subgraph "Test Behaviors"
        Caching["Caching Tests<br/>pure, unpure_marked_pure<br/>custom cache-control"]
        RateLimit["Rate Limiting<br/>custom_rate_limit_tool<br/>approximate vs strict"]
        Validation["Input Validation<br/>strict_additional_properties<br/>type coercion"]
        Headers["Header Injection<br/>echo_headers tool<br/>x-agentic-* metadata"]
    end
    
    BasicOpenAPI --> Caching
    EverythingOpenAPI --> RateLimit
    EverythingOpenAPI --> Validation
    EverythingOpenAPI --> Headers
    BasicMCP --> Caching
```

**Sources:** [apps/e2e/src/http-fixtures.ts:76-119](), [apps/e2e/src/mcp-fixtures.ts:82-434]()

## Cache Status Testing

The testing system extensively validates caching behavior across different scenarios:

### Cache Status Validation

```mermaid
graph TD
    subgraph "Cache Control Headers"
        NoCacheHeaders["Request Headers:<br/>pragma: no-cache<br/>cache-control: no-cache"]
        PublicCacheHeaders["Request Headers:<br/>cache-control: public, max-age=3600"]
    end
    
    subgraph "Tool Configuration"
        PureTool["Tool Config:<br/>pure: true"]
        CustomCacheControl["Tool Config:<br/>cacheControl: 'public, max-age=31560000'"]
        DefaultTool["Tool Config:<br/>No caching config"]
    end
    
    subgraph "Expected Cache Status"
        BYPASS["cf-cache-status: BYPASS"]
        HIT["cf-cache-status: HIT"]
        MISS["cf-cache-status: MISS"]
        DYNAMIC["cf-cache-status: DYNAMIC"]
    end
    
    NoCacheHeaders --> BYPASS
    DefaultTool --> BYPASS
    CustomCacheControl --> MISS
    CustomCacheControl --> HIT
    PureTool --> MISS
    PureTool --> HIT
    PublicCacheHeaders --> HIT
```

**Sources:** [apps/e2e/src/http-fixtures.ts:263-409](), [apps/e2e/src/mcp-fixtures.ts:278-352](), [apps/gateway/src/lib/resolve-origin-tool-call.ts:98-165]()

## Test Environment and Configuration

### Environment Variables

The test environment requires specific configuration for targeting different environments:

```mermaid
graph TB
    subgraph "Environment Configuration"
        EnvSchema["envSchema (env.ts)"]
        DevEnv[".env file"]
        ProcessEnv["process.env"]
    end
    
    subgraph "Required Variables"
        Environment["ENVIRONMENT<br/>development|test|production"]
        ApiUrl["AGENTIC_API_BASE_URL<br/>Backend API endpoint"]
        GatewayUrl["AGENTIC_GATEWAY_BASE_URL<br/>Gateway endpoint (default: localhost:8787)"]
        DevCreds["AGENTIC_DEV_*<br/>Test user credentials"]
        AgenticCreds["AGENTIC_AGENTIC_*<br/>Publisher user credentials"]
    end
    
    subgraph "Test Clients"
        HttpClient["ky HTTP Client<br/>for HTTP tests"]
        McpClient["@modelcontextprotocol/sdk<br/>for MCP tests"]
        ApiClient["AgenticApiClient<br/>for setup/seeding"]
    end
    
    EnvSchema --> Environment
    EnvSchema --> ApiUrl
    EnvSchema --> GatewayUrl
    EnvSchema --> DevCreds
    EnvSchema --> AgenticCreds
    
    DevEnv --> ProcessEnv
    ProcessEnv --> EnvSchema
    
    EnvSchema --> HttpClient
    EnvSchema --> McpClient
    EnvSchema --> ApiClient
```

**Sources:** [apps/e2e/src/env.ts:10-35](), [apps/e2e/.env.example:1-19]()

## Test Data Management

### Database Seeding Process

The test system uses a comprehensive seeding process to set up test deployments:

```mermaid
sequenceDiagram
    participant SeedScript as "seed-db.ts"
    participant ApiClient as "AgenticApiClient"
    participant DevFixtures as "dev-fixtures.ts"
    participant Examples as "agentic-examples.ts"
    participant Database as "PostgreSQL"
    
    SeedScript->>ApiClient: "signUpWithPassword('dev', credentials)"
    ApiClient->>Database: "Create dev user account"
    
    SeedScript->>SeedScript: "deployProjects(fixtures, { client })"
    SeedScript->>ApiClient: "Create projects and deployments"
    ApiClient->>Database: "Store deployment configurations"
    
    SeedScript->>SeedScript: "publishDeployments(deployments, { client })"
    SeedScript->>ApiClient: "Publish deployments to marketplace"
    ApiClient->>Database: "Update deployment visibility"
    
    SeedScript->>ApiClient: "signUpWithPassword('agentic', credentials)"
    ApiClient->>Database: "Create agentic user account"
    
    SeedScript->>SeedScript: "deployProjects(examples, { client })"
    SeedScript->>ApiClient: "Create example projects"
    
    SeedScript->>SeedScript: "publishDeployments(deployments, { client })"
    SeedScript->>ApiClient: "Publish example deployments"
```

**Sources:** [apps/e2e/bin/seed-db.ts:13-68]()

## JSON Schema Validation Testing

The platform includes comprehensive JSON schema validation testing that supports the gateway's request validation:

### Validation Features

```mermaid
graph TB
    subgraph "JSON Schema Validator"
        ValidatorClass["Validator class<br/>packages/json-schema/src/validator.ts"]
        ValidateFunction["validate() function<br/>packages/json-schema/src/validate.ts"]
        CoercionModule["Type Coercion<br/>packages/json-schema/src/coercion.ts"]
    end
    
    subgraph "Validation Options"
        StrictProps["strictAdditionalProperties<br/>Reject extra properties"]
        TypeCoercion["coerce: true<br/>Auto-convert types"]
        ShortCircuit["shortCircuit<br/>Stop on first error"]
    end
    
    subgraph "Gateway Integration"
        RequestValidation["cfValidateJsonSchema<br/>Tool input validation"]
        ToolConfig["inputSchemaAdditionalProperties<br/>Per-tool strictness"]
    end
    
    ValidatorClass --> StrictProps
    ValidatorClass --> TypeCoercion
    ValidatorClass --> ShortCircuit
    ValidateFunction --> CoercionModule
    
    ValidatorClass --> RequestValidation
    ToolConfig --> RequestValidation
```

**Sources:** [packages/json-schema/src/validator.ts:13-32](), [packages/json-schema/src/validate.ts:12-36](), [packages/json-schema/test/coercion.test.ts:108-146](), [apps/gateway/src/lib/resolve-origin-tool-call.ts:188-194]()

## Running Tests

Tests are executed using Vitest with specific configuration for E2E testing:

### Test Execution Commands

```bash
# Run all E2E tests
pnpm run test

# Run only HTTP tests  
pnpm run test http-e2e.test.ts

# Run only MCP tests
pnpm run test mcp-e2e.test.ts

# Run with debug output
pnpm run test --reporter=verbose

# Seed test database
pnpm run seed-db
```

### Test Output and Snapshots

The testing system generates and maintains snapshots for response validation, stored in `__snapshots__/` directories alongside test files. These snapshots capture expected response bodies for regression testing.

**Sources:** [apps/e2e/src/__snapshots__/http-e2e.test.ts.snap:1-258](), [apps/e2e/src/__snapshots__/mcp-e2e.test.ts.snap:1-196](), [apps/e2e/src/http-e2e.test.ts:158-160](), [apps/e2e/src/mcp-e2e.test.ts:196-209]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/e2e/.env.example](apps/e2e/.env.example)
- [apps/e2e/bin/seed-db.ts](apps/e2e/bin/seed-db.ts)
- [apps/e2e/src/env.ts](apps/e2e/src/env.ts)
- [apps/e2e/tsconfig.json](apps/e2e/tsconfig.json)
- [apps/gateway/src/lib/update-origin-request.ts](apps/gateway/src/lib/update-origin-request.ts)
- [legacy/.env.example](legacy/.env.example)
- [packages/json-schema/src/coercion.ts](packages/json-schema/src/coercion.ts)
- [packages/json-schema/src/validate.ts](packages/json-schema/src/validate.ts)
- [packages/json-schema/src/validator.ts](packages/json-schema/src/validator.ts)
- [packages/json-schema/test/coercion.test.ts](packages/json-schema/test/coercion.test.ts)
- [packages/json-schema/test/index.test.ts](packages/json-schema/test/index.test.ts)

</details>



This document covers the environment configuration system for the Agentic platform development and testing infrastructure. It focuses on setting up development environments, configuring test suites, and understanding the environment variable schemas used across different services.

For information about publishing tool configurations, see [Configuration](#4.2). For production deployment configuration, see [Gateway Service](#3.2).

## Environment Types

The Agentic platform supports three primary environment types: `development`, `test`, and `production`. Each environment has specific configuration requirements and service endpoints.

```mermaid
graph TB
    subgraph "Environment Types"
        DevEnv[development<br/>"Local Development"]
        TestEnv[test<br/>"E2E Testing"] 
        ProdEnv[production<br/>"Live Platform"]
    end
    
    subgraph "Service Endpoints"
        LocalAPI["localhost:3001<br/>API Server"]
        LocalGateway["localhost:8787<br/>Gateway Worker"]
        ProdAPI["api.agentic.so<br/>Production API"]
        ProdGateway["gateway.agentic.so<br/>Production Gateway"]
    end
    
    DevEnv --> LocalAPI
    DevEnv --> LocalGateway
    TestEnv --> LocalAPI
    TestEnv --> LocalGateway
    ProdEnv --> ProdAPI
    ProdEnv --> ProdGateway
```

Sources: [apps/e2e/src/env.ts:11-13](), [apps/e2e/.env.example:10-11]()

## Core Environment Variables

The platform uses a standardized set of environment variables across all services. The E2E testing system provides the most comprehensive example of the required configuration.

| Variable | Purpose | Default | Required |
|----------|---------|---------|----------|
| `ENVIRONMENT` | Environment type | `development` | No |
| `AGENTIC_API_BASE_URL` | Backend API endpoint | `http://localhost:3001` | Yes |
| `AGENTIC_GATEWAY_BASE_URL` | Gateway endpoint | `http://localhost:8787` | Yes |
| `AGENTIC_DEV_EMAIL` | Test user email | - | Yes (testing) |
| `AGENTIC_DEV_PASSWORD` | Test user password | - | Yes (testing) |
| `AGENTIC_DEV_ACCESS_TOKEN` | Test user token | - | Yes (testing) |

Sources: [apps/e2e/src/env.ts:10-29](), [apps/e2e/.env.example:8-18]()

## Environment Schema Validation

The platform uses Zod schemas to validate environment variables at runtime, ensuring type safety and providing clear error messages for misconfiguration.

```mermaid
graph LR
    EnvVars["Environment Variables<br/>process.env"] --> ZodSchema["envSchema<br/>z.object()"]
    ZodSchema --> ParseZod["parseZodSchema()<br/>@agentic/platform-core"]
    ParseZod --> ValidatedEnv["env<br/>Typed Environment"]
    ParseZod --> ValidationError["Error<br/>'Invalid environment variables'"]
```

The validation schema includes URL validation, email format checking, and non-empty string requirements:

```typescript
// Environment validation example from E2E tests
export const envSchema = z.object({
  ENVIRONMENT: z.enum(['development', 'test', 'production']).default('development'),
  AGENTIC_API_BASE_URL: z.string().url().optional(),
  AGENTIC_DEV_EMAIL: z.string().email(),
  AGENTIC_DEV_PASSWORD: z.string().nonempty(),
  AGENTIC_GATEWAY_BASE_URL: z.string().url().optional().default('http://localhost:8787')
})
```

Sources: [apps/e2e/src/env.ts:10-34](), [packages/json-schema/src/validator.ts:13-32]()

## Service Configuration Headers

The gateway service demonstrates how environment and deployment configuration is propagated through the system via HTTP headers. When processing requests, the gateway injects context about the current environment, user, and deployment.

```mermaid
graph TB
    IncomingRequest["Incoming Request"] --> UpdateOrigin["updateOriginRequest()<br/>update-origin-request.ts"]
    
    subgraph "Header Injection"
        DeploymentHeaders["x-agentic-deployment-id<br/>x-agentic-deployment-identifier<br/>x-agentic-proxy-secret"]
        UserHeaders["x-agentic-user-id<br/>x-agentic-user-email<br/>x-agentic-user-username"]
        SubscriptionHeaders["x-agentic-customer-subscription-status<br/>x-agentic-is-customer-subscription-active"]
    end
    
    UpdateOrigin --> DeploymentHeaders
    UpdateOrigin --> UserHeaders
    UpdateOrigin --> SubscriptionHeaders
    
    DeploymentHeaders --> OriginRequest["Modified Origin Request"]
    UserHeaders --> OriginRequest
    SubscriptionHeaders --> OriginRequest
```

The system also removes Cloudflare-specific headers to keep origin requests agnostic to the hosting provider:

Sources: [apps/gateway/src/lib/update-origin-request.ts:36-44](), [apps/gateway/src/lib/update-origin-request.ts:106-112]()

## Development Environment Setup

For local development, create a `.env` file in each application directory based on the corresponding `.env.example` file. The minimal development setup requires:

1. **API Server**: Start the backend API on `localhost:3001`
2. **Gateway Worker**: Start the Cloudflare Worker gateway on `localhost:8787`
3. **Database**: Configure PostgreSQL connection for the API
4. **Test Users**: Create development user accounts for testing

```mermaid
graph TB
    subgraph "Local Development Stack"
        DevEnvFile[".env<br/>Local Configuration"]
        APIServer["API Server<br/>localhost:3001"]
        GatewayWorker["Gateway Worker<br/>localhost:8787"]
        PostgresDB["PostgreSQL<br/>Database"]
        TestUsers["Dev Users<br/>Seeded Accounts"]
    end
    
    DevEnvFile --> APIServer
    DevEnvFile --> GatewayWorker
    APIServer --> PostgresDB
    APIServer --> TestUsers
```

Sources: [apps/e2e/.env.example:1-19](), [legacy/.env.example:1-7]()

## Testing Configuration

The E2E testing system requires additional configuration for automated testing scenarios. It creates test users and deploys example projects for comprehensive testing.

The `seed-db.ts` script demonstrates how environment configuration is used to:

1. Create test users with specific credentials
2. Deploy fixture projects for testing
3. Publish example deployments to the marketplace
4. Configure different API endpoints based on environment

```mermaid
sequenceDiagram
    participant SeedScript as "seed-db.ts"
    participant EnvConfig as "env.ts"
    participant APIClient as "AgenticApiClient"
    participant Database as "PostgreSQL"
    
    SeedScript->>EnvConfig: "Load environment variables"
    EnvConfig->>SeedScript: "Validated configuration"
    SeedScript->>APIClient: "Initialize with API base URL"
    SeedScript->>Database: "Create dev user account"
    SeedScript->>Database: "Deploy test fixtures"
    SeedScript->>Database: "Publish example projects"
```

The testing environment automatically switches configuration based on the `isProd` flag, updating token references and database seeding behavior accordingly.

Sources: [apps/e2e/bin/seed-db.ts:9-68](), [apps/e2e/src/env.ts:36]()

## Environment File Structure

Each service maintains its own environment configuration following a consistent pattern:

```
apps/
├── e2e/
│   ├── .env.example          # E2E testing configuration
│   └── src/env.ts           # Environment validation schema
├── gateway/
│   └── src/lib/
│       └── update-origin-request.ts  # Header propagation
└── web/
    └── .env.example         # Web application configuration

legacy/
└── .env.example            # Legacy stdlib configuration
```

Environment files use consistent naming conventions and include comprehensive comments explaining each variable's purpose and required format.

Sources: [legacy/.env.example:1-7](), [apps/e2e/.env.example:1-19](), [apps/e2e/src/env.ts:1-37]()

---

# Page: Web Application

# Web Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/lib/create-consumer-api-key.ts](apps/api/src/lib/create-consumer-api-key.ts)
- [apps/web/public/agentic-name-flat-dark.svg](apps/web/public/agentic-name-flat-dark.svg)
- [apps/web/public/agentic-name-flat-light.svg](apps/web/public/agentic-name-flat-light.svg)
- [apps/web/src/app/app/consumers/[consumerId]/app-consumer-index.tsx](apps/web/src/app/app/consumers/[consumerId]/app-consumer-index.tsx)
- [apps/web/src/app/app/consumers/app-consumers-index.tsx](apps/web/src/app/app/consumers/app-consumers-index.tsx)
- [apps/web/src/app/app/projects/[namespace]/[project-slug]/app-project-index.tsx](apps/web/src/app/app/projects/[namespace]/[project-slug]/app-project-index.tsx)
- [apps/web/src/app/app/projects/app-projects-index.tsx](apps/web/src/app/app/projects/app-projects-index.tsx)
- [apps/web/src/app/layout.tsx](apps/web/src/app/layout.tsx)
- [apps/web/src/app/marketplace/projects/[namespace]/[project-slug]/marketplace-nav.tsx](apps/web/src/app/marketplace/projects/[namespace]/[project-slug]/marketplace-nav.tsx)
- [apps/web/src/components/active-link.tsx](apps/web/src/components/active-link.tsx)
- [apps/web/src/components/header/authenticated-header.tsx](apps/web/src/components/header/authenticated-header.tsx)
- [apps/web/src/components/header/index.tsx](apps/web/src/components/header/index.tsx)
- [apps/web/src/components/header/styles.module.css](apps/web/src/components/header/styles.module.css)
- [apps/web/src/components/header/unauthenticated-header.tsx](apps/web/src/components/header/unauthenticated-header.tsx)
- [apps/web/src/components/page-container.tsx](apps/web/src/components/page-container.tsx)
- [apps/web/src/components/ui/avatar.tsx](apps/web/src/components/ui/avatar.tsx)
- [apps/web/src/components/ui/breadcrumb.tsx](apps/web/src/components/ui/breadcrumb.tsx)

</details>



The Web Application is the Next.js frontend that provides the user interface for the Agentic marketplace platform. It serves as the primary interaction point where users can discover tools, manage projects, handle subscriptions, and access publishing features. For information about the backend API that this application communicates with, see [API Reference](#3.4). For details about the CLI tool used for publishing, see [Publishing Tools](#4).

## Architecture Overview

The web application is built using Next.js 15 with React and follows a modern component-based architecture. It provides both public and authenticated user experiences, with different sections for marketplace browsing, project management, and tool publishing.

```mermaid
graph TB
    subgraph "Next.js Application Structure"
        RootLayout["RootLayout<br/>(app/layout.tsx)"]
        Providers["Providers<br/>(app/providers.tsx)"]
        Header["Header Component<br/>(components/header)"]
        Footer["Footer Component<br/>(components/footer)"]
        Bootstrap["Bootstrap<br/>(components/bootstrap)"]
    end
    
    subgraph "Public Pages"
        Landing["Landing Page<br/>(/)"]
        Marketplace["Marketplace<br/>(/marketplace)"]
        PublicProject["Public Project Detail<br/>(/marketplace/projects/[namespace]/[project-slug])"]
        Publishing["Publishing Pages<br/>(/publishing)"]
        Auth["Auth Pages<br/>(/login, /signup, /logout)"]
    end
    
    subgraph "Authenticated App Pages"
        AppDashboard["App Dashboard<br/>(/app)"]
        AppProjects["Projects List<br/>(/app/projects)"]
        AppProject["Project Detail<br/>(/app/projects/[namespace]/[project-slug])"]
        AppConsumers["Subscriptions<br/>(/app/consumers)"]
        AppConsumer["Subscription Detail<br/>(/app/consumers/[consumerId])"]
    end
    
    subgraph "UI Component System"
        RadixUI["Radix UI Primitives<br/>(components/ui)"]
        CustomComponents["Custom Components<br/>(components)"]
        Styling["Tailwind CSS<br/>(globals.css)"]
    end
    
    RootLayout --> Providers
    RootLayout --> Header
    RootLayout --> Footer
    RootLayout --> Bootstrap
    
    Providers --> Landing
    Providers --> Marketplace
    Providers --> AppDashboard
    
    Header --> Auth
    CustomComponents --> RadixUI
    CustomComponents --> Styling
```

Sources: [apps/web/src/app/layout.tsx:1-67](), [apps/web/src/components/header/index.tsx:1-68]()

## Component Hierarchy

The application follows a hierarchical component structure with shared layouts and reusable components.

```mermaid
graph TB
    subgraph "Layout Components"
        RootLayout["RootLayout"]
        PageContainer["PageContainer"]
        Header["Header"]
        Footer["Footer"]
    end
    
    subgraph "Header System"
        HeaderIndex["Header (index.tsx)"]
        AuthenticatedHeader["AuthenticatedHeader"]
        UnauthenticatedHeader["UnauthenticatedHeader"]
        DarkModeToggle["DarkModeToggle"]
        ActiveLink["ActiveLink"]
    end
    
    subgraph "Navigation Components"
        MarketplaceNav["MarketplacePublicProjectDetailNav"]
        Breadcrumb["Breadcrumb System"]
        BreadcrumbList["BreadcrumbList"]
        BreadcrumbItem["BreadcrumbItem"]
        BreadcrumbLink["BreadcrumbLink"]
    end
    
    subgraph "Page Components"
        AppProjectsIndex["AppProjectsIndex"]
        AppConsumersIndex["AppConsumersIndex"]
        AppConsumerIndex["AppConsumerIndex"]
        AppProjectIndex["AppProjectIndex"]
    end
    
    RootLayout --> Header
    RootLayout --> PageContainer
    HeaderIndex --> AuthenticatedHeader
    HeaderIndex --> UnauthenticatedHeader
    HeaderIndex --> DarkModeToggle
    HeaderIndex --> ActiveLink
    
    MarketplaceNav --> Breadcrumb
    Breadcrumb --> BreadcrumbList
    BreadcrumbList --> BreadcrumbItem
    BreadcrumbItem --> BreadcrumbLink
    
    PageContainer --> AppProjectsIndex
    PageContainer --> AppConsumersIndex
```

Sources: [apps/web/src/components/header/index.tsx:14-67](), [apps/web/src/components/page-container.tsx:3-31](), [apps/web/src/components/header/authenticated-header.tsx:16-76](), [apps/web/src/components/header/unauthenticated-header.tsx:7-29]()

## Navigation System

The application provides a comprehensive navigation system with different states for authenticated and unauthenticated users.

### Header Navigation

The main header contains the primary navigation elements and adapts based on user authentication status:

| Navigation Item | Route | Visibility | Component |
|----------------|-------|------------|-----------|
| Logo | `/` | Always | `ActiveLink` |
| MCP Marketplace | `/marketplace` | Hidden on mobile | `ActiveLink` |
| MCP Publishing | `/publishing` | Always | `ActiveLink` |
| Docs | `https://docs.agentic.so` | Always | External link |
| Login/Sign up | `/login`, `/signup` | Unauthenticated only | `UnauthenticatedHeader` |
| User Avatar | Dropdown menu | Authenticated only | `AuthenticatedHeader` |

### Authenticated User Menu

The authenticated user dropdown provides access to user-specific functionality:

```mermaid
graph TB
    subgraph "Authenticated Dropdown Menu"
        Avatar["User Avatar<br/>(AvatarImage + AvatarFallback)"]
        DropdownTrigger["DropdownMenuTrigger"]
        DropdownContent["DropdownMenuContent"]
    end
    
    subgraph "Menu Items"
        Dashboard["Dashboard<br/>(/app)"]
        MyProjects["My Projects<br/>(/app/projects)"]
        MySubscriptions["My Subscriptions<br/>(/app/consumers)"]
        Logout["Logout<br/>(/logout)"]
    end
    
    Avatar --> DropdownTrigger
    DropdownTrigger --> DropdownContent
    DropdownContent --> Dashboard
    DropdownContent --> MyProjects
    DropdownContent --> MySubscriptions
    DropdownContent --> Logout
```

Sources: [apps/web/src/components/header/authenticated-header.tsx:25-75](), [apps/web/src/components/ui/avatar.tsx:8-53]()

## Page Layout System

The application uses a consistent page layout system built around the `PageContainer` component.

### PageContainer Component

The `PageContainer` provides consistent styling and background handling across all pages:

- **Background Management**: Conditionally renders decorative background images
- **Responsive Layout**: Uses Flexbox with max-width constraints
- **Spacing**: Consistent gap and padding system
- **Z-index Management**: Proper layering for background elements

Key features from [apps/web/src/components/page-container.tsx:14-30]():
- `background` prop controls background image rendering
- `compact` prop adjusts top padding
- Maximum width of 1200px with centered alignment
- Responsive background sizing for different screen sizes

### Root Layout Structure

The root layout [apps/web/src/app/layout.tsx:42-66]() provides:

- **Font Loading**: Geist font with CSS variables
- **Providers**: Wraps application with necessary context providers
- **Fixed Elements**: Header, main content area, footer, and toast notifications
- **Metadata**: SEO and social media metadata configuration

Sources: [apps/web/src/components/page-container.tsx:3-31](), [apps/web/src/app/layout.tsx:1-67]()

## Authentication Integration

The web application integrates with the authentication system through context providers and conditional rendering.

### Authentication States

```mermaid
graph TB
    subgraph "Authentication Context"
        AgenticProvider["AgenticProvider"]
        AuthSession["AuthSession"]
        ApiClient["API Client"]
    end
    
    subgraph "Authentication States"
        Unauthenticated["Unauthenticated State"]
        Authenticated["Authenticated State"]
        Loading["Loading State"]
    end
    
    subgraph "UI Components"
        UnauthHeader["UnauthenticatedHeader<br/>(Login/Sign up buttons)"]
        AuthHeader["AuthenticatedHeader<br/>(User avatar dropdown)"]
        LoadingIndicator["LoadingIndicator"]
    end
    
    AgenticProvider --> AuthSession
    AuthSession --> Authenticated
    AuthSession --> Unauthenticated
    AuthSession --> Loading
    
    Unauthenticated --> UnauthHeader
    Authenticated --> AuthHeader
    Loading --> LoadingIndicator
```

### Consumer and Project Management

Authenticated users can manage their subscriptions and projects through dedicated pages:

- **Consumer Management** [apps/web/src/app/app/consumers/app-consumers-index.tsx:12-54](): Lists user subscriptions with Stripe billing portal integration
- **Project Management** [apps/web/src/app/app/projects/app-projects-index.tsx:4-14](): Displays user's published projects
- **Individual Consumer Detail** [apps/web/src/app/app/consumers/[consumerId]/app-consumer-index.tsx:16-135](): Manages specific subscription with billing portal access

Sources: [apps/web/src/components/header/authenticated-header.tsx:16-76](), [apps/web/src/components/header/unauthenticated-header.tsx:7-29](), [apps/web/src/app/app/consumers/app-consumers-index.tsx:12-54]()

## UI Component System

The application uses a component system built on Radix UI primitives with Tailwind CSS styling.

### Component Architecture

The UI components follow a consistent pattern:
- **Primitive Base**: Built on Radix UI primitives for accessibility
- **Styling**: Tailwind CSS classes with design system tokens
- **Customization**: Props for variant and size customization
- **Composition**: Components compose together for complex interfaces

### Key Component Examples

#### Avatar System
The avatar system [apps/web/src/components/ui/avatar.tsx:8-53]() provides:
- `Avatar` root component with size and overflow management
- `AvatarImage` for user profile images
- `AvatarFallback` for text-based fallbacks

#### Breadcrumb Navigation
The breadcrumb system [apps/web/src/components/ui/breadcrumb.tsx:7-109]() includes:
- `Breadcrumb` navigation container
- `BreadcrumbList` with responsive spacing
- `BreadcrumbItem`, `BreadcrumbLink`, and `BreadcrumbPage` components
- `BreadcrumbSeparator` with chevron icons

#### ActiveLink Component
The `ActiveLink` component [apps/web/src/components/active-link.tsx:22-89]() provides:
- Automatic disabled state for current page links
- Customizable comparison logic for URL matching
- Accessibility features with proper ARIA attributes

Sources: [apps/web/src/components/ui/avatar.tsx:8-53](), [apps/web/src/components/ui/breadcrumb.tsx:7-109](), [apps/web/src/components/active-link.tsx:22-89]()

## Styling and Theming

The application implements a comprehensive styling system with dark mode support.

### CSS Architecture

- **Global Styles** [apps/web/src/app/layout.tsx:1](): Imports global CSS and third-party styles
- **Tailwind CSS**: Utility-first CSS framework for component styling
- **CSS Modules**: Component-specific styles like header styles [apps/web/src/components/header/styles.module.css:1-52]()
- **Design Tokens**: Consistent spacing, colors, and typography

### Header Styling Features

The header styling [apps/web/src/components/header/styles.module.css:1-52]() includes:
- **Sticky Positioning**: Remains at top during scroll
- **Backdrop Filter**: Translucent background with blur effect
- **Dark Mode Support**: Different styling for dark theme
- **Responsive Layout**: Flexbox with proper spacing and alignment
- **Z-index Management**: Proper layering above page content

### Theme System

- **Dark Mode Toggle**: User-controlled theme switching
- **CSS Variables**: Consistent design tokens across components
- **Responsive Design**: Mobile-first approach with breakpoint-based styling

Sources: [apps/web/src/components/header/styles.module.css:1-52](), [apps/web/src/app/layout.tsx:1-3]()

---

# Page: Use Cases and Examples

# Use Cases and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [examples/mcp-servers/search/agentic.config.ts](examples/mcp-servers/search/agentic.config.ts)
- [examples/mcp-servers/xmcp/.gitignore](examples/mcp-servers/xmcp/.gitignore)
- [examples/mcp-servers/xmcp/agentic.config.ts](examples/mcp-servers/xmcp/agentic.config.ts)
- [examples/mcp-servers/xmcp/package.json](examples/mcp-servers/xmcp/package.json)
- [examples/mcp-servers/xmcp/src/tools/greet.ts](examples/mcp-servers/xmcp/src/tools/greet.ts)
- [examples/mcp-servers/xmcp/tsconfig.json](examples/mcp-servers/xmcp/tsconfig.json)
- [examples/mcp-servers/xmcp/vercel.json](examples/mcp-servers/xmcp/vercel.json)
- [examples/mcp-servers/xmcp/xmcp-env.d.ts](examples/mcp-servers/xmcp/xmcp-env.d.ts)
- [examples/mcp-servers/xmcp/xmcp.config.ts](examples/mcp-servers/xmcp/xmcp.config.ts)
- [examples/mcp-servers/xmcp/xmcp.svg](examples/mcp-servers/xmcp/xmcp.svg)
- [legacy/readme.md](legacy/readme.md)

</details>



This document presents practical use cases and real-world examples for both the legacy @agentic/stdlib system and the new Agentic marketplace platform. It demonstrates how developers can leverage these systems for different AI application scenarios, from simple tool integration to complex marketplace deployments.

For architectural details about the platform systems, see [Architecture](#3.1). For tool publishing workflows, see [Publishing Tools](#4). For consuming marketplace tools, see [Consuming Tools](#5).

## Legacy Stdlib Use Cases

The @agentic/stdlib system provides 40+ pre-built AI tools that work across multiple AI SDKs. These tools can be used directly as TypeScript classes or integrated with LLM-based agents.

### Direct Tool Usage

Tools can be used as standard TypeScript classes for programmatic access to external APIs:

```mermaid
graph LR
    App["Application Code"] --> WeatherClient["WeatherClient"]
    App --> SerperClient["SerperClient"] 
    App --> WikipediaClient["WikipediaClient"]
    
    WeatherClient --> WeatherAPI["WeatherAPI.com"]
    SerperClient --> GoogleSearch["Google Search API"]
    WikipediaClient --> WikipediaAPI["Wikipedia API"]
```

Sources: [legacy/readme.md:47-57]()

### AI SDK Integration Scenarios

The stdlib integrates with major AI SDKs through adapter functions:

```mermaid
graph TB
    subgraph "AI SDKs"
        VercelAI["@ai-sdk/openai"]
        LangChain["LangChain"]
        LlamaIndex["LlamaIndex"]
        OpenAISDK["OpenAI SDK"]
    end
    
    subgraph "Agentic Adapters"
        AISDKAdapter["createAISDKTools()"]
        LangChainAdapter["createLangChainTools()"]
        LlamaIndexAdapter["createLlamaIndexTools()"]
        OpenAIAdapter["createOpenAITools()"]
    end
    
    subgraph "Tool Clients"
        WeatherClient["WeatherClient"]
        SerperClient["SerperClient"]
        WikipediaClient["WikipediaClient"]
        FirecrawlClient["FirecrawlClient"]
    end
    
    VercelAI --> AISDKAdapter
    LangChain --> LangChainAdapter
    LlamaIndex --> LlamaIndexAdapter
    OpenAISDK --> OpenAIAdapter
    
    AISDKAdapter --> WeatherClient
    AISDKAdapter --> SerperClient
    LangChainAdapter --> WikipediaClient
    LangChainAdapter --> FirecrawlClient
```

Sources: [legacy/readme.md:59-81](), [legacy/readme.md:144-181]()

### Multi-Tool Research Agent

Complex agents can combine multiple tools for comprehensive research tasks:

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant SerperClient as "SerperClient"
    participant WikipediaClient as "WikipediaClient" 
    participant FirecrawlClient as "FirecrawlClient"
    participant CustomFunction as "createAIFunction()"
    
    Agent->>SerperClient: "search('Jurassic Park 1993')"
    SerperClient-->>Agent: "Search results"
    
    Agent->>WikipediaClient: "searchPages('Jurassic Park film')"
    WikipediaClient-->>Agent: "Wikipedia summary"
    
    Agent->>CustomFunction: "think('Need to find other 1993 events')"
    CustomFunction-->>Agent: "Reasoning cached"
    
    Agent->>FirecrawlClient: "firecrawl_search('1993 major events')"
    FirecrawlClient-->>Agent: "Scraped content"
```

Sources: [legacy/readme.md:92-122]()

## New Platform Use Cases

The Agentic platform enables tool publishers to monetize their services and consumers to access tools through a unified gateway.

### Tool Publishing Workflow

Publishers deploy tools using the `agentic` CLI and configure pricing through `agentic.config.ts`:

```mermaid
graph TD
    Developer["Tool Developer"] --> CLI["agentic CLI"]
    
    CLI --> Login["agentic login"]
    CLI --> Deploy["agentic deploy"]
    CLI --> Publish["agentic publish"]
    
    Deploy --> API["Backend API"]
    API --> PostgresDB[("PostgreSQL")]
    API --> Validation["Config Validation"]
    
    Publish --> Marketplace["Public Marketplace"]
    Marketplace --> Gateway["MCP Gateway"]
    Gateway --> CloudflareWorkers["Cloudflare Workers"]
```

Sources: [examples/mcp-servers/search/agentic.config.ts:1-86]()

### Search Tool Example Configuration

The Google Search tool demonstrates a real marketplace deployment:

```mermaid
graph LR
    subgraph "agentic.config.ts"
        ConfigName["name: 'Agentic Google Search'"]
        ConfigSlug["slug: 'search'"]
        ConfigOrigin["origin.type: 'mcp'"]
        ConfigPricing["pricingPlans[]"]
    end
    
    subgraph "Pricing Tiers"
        FreeTier["Free: 10 requests/day"]
        StandardTier["Standard: $10/month + usage"]
    end
    
    subgraph "Tool Configuration"
        CacheControl["cacheControl: 'public, max-age=60'"]
        RateLimit["rateLimit: interval, limit"]
    end
    
    ConfigPricing --> FreeTier
    ConfigPricing --> StandardTier
    ConfigOrigin --> CacheControl
    ConfigOrigin --> RateLimit
```

Sources: [examples/mcp-servers/search/agentic.config.ts:5-41](), [examples/mcp-servers/search/agentic.config.ts:42-84]()

### Consumer Integration Patterns

Consumers access published tools through various integration methods:

```mermaid
graph TB
    subgraph "Consumer Applications"
        MCPClient["MCP Clients (Claude, Cursor)"]
        HTTPClient["HTTP API Clients"]
        AISDKApp["Vercel AI SDK Apps"]
    end
    
    subgraph "Agentic Gateway"
        EdgeGateway["MCP Gateway"]
        RateLimit["Rate Limiting"]
        Caching["Response Caching"]
        UsageTracking["Usage Analytics"]
    end
    
    subgraph "Published Tools"
        SearchTool["Google Search Tool"]
        XMCPTool["XMCP Example Tool"]
        CustomTool["Custom MCP Servers"]
    end
    
    MCPClient --> EdgeGateway
    HTTPClient --> EdgeGateway
    AISDKApp --> EdgeGateway
    
    EdgeGateway --> RateLimit
    EdgeGateway --> Caching
    EdgeGateway --> UsageTracking
    
    EdgeGateway --> SearchTool
    EdgeGateway --> XMCPTool  
    EdgeGateway --> CustomTool
```

Sources: [examples/mcp-servers/search/agentic.config.ts:18-23](), [examples/mcp-servers/xmcp/agentic.config.ts:3-13]()

## Example Marketplace Deployments

### Search Tool Deployment

The search example demonstrates a production-ready tool configuration:

| Configuration | Value |
|---------------|-------|
| **Name** | `Agentic Google Search` |
| **Slug** | `search` |
| **Origin Type** | `mcp` |
| **Cache Control** | `public, max-age=60, s-maxage=60 stale-while-revalidate=10` |
| **Free Tier** | 10 requests/day, $0.00/request |
| **Standard Tier** | $10.00/month + tiered usage pricing |

Sources: [examples/mcp-servers/search/agentic.config.ts:6-9](), [examples/mcp-servers/search/agentic.config.ts:24-84]()

### XMCP Tool Example

The XMCP example shows a simpler tool configuration:

```mermaid
graph LR
    subgraph "XMCP Tool Structure"
        Config["agentic.config.ts"]
        GreetTool["src/tools/greet.ts"]
        XMCPConfig["xmcp.config.ts"]
    end
    
    subgraph "Tool Implementation"
        Schema["zod schema definition"]
        Metadata["tool metadata"]
        Handler["async greet() function"]
    end
    
    Config --> GreetTool
    GreetTool --> Schema
    GreetTool --> Metadata  
    GreetTool --> Handler
```

Sources: [examples/mcp-servers/xmcp/agentic.config.ts:3-13](), [examples/mcp-servers/xmcp/src/tools/greet.ts:4-28]()

### Pricing Strategy Examples

The search tool demonstrates sophisticated pricing models:

```mermaid
graph TD
    subgraph "Free Tier Strategy"
        FreeLimit["10 requests/day limit"]
        FreePrice["$0.00 per request"]
        FreeAcquisition["User acquisition focus"]
    end
    
    subgraph "Standard Tier Strategy"
        BasePrice["$10.00/month base"]
        TieredPricing["Volume-based pricing"]
        HighVolume["Up to 2.5M requests"]
    end
    
    subgraph "Tiered Pricing Structure"
        Tier1["0-1K: $0.00"]
        Tier2["1K-50K: $0.10"]
        Tier3["50K-500K: $0.08"]
        Tier4["500K-2.5M: $0.06"]
        Tier5["2.5M+: $0.05"]
    end
    
    TieredPricing --> Tier1
    TieredPricing --> Tier2
    TieredPricing --> Tier3
    TieredPricing --> Tier4
    TieredPricing --> Tier5
```

Sources: [examples/mcp-servers/search/agentic.config.ts:54-78]()

### Rate Limiting Configurations

Different tiers implement appropriate rate limiting:

| Tier | Interval | Limit | Purpose |
|------|----------|-------|---------|
| **Free** | `1d` | `10` | Prevent abuse, encourage upgrades |
| **Standard** | `1s` | `100` | High-performance production usage |

Sources: [examples/mcp-servers/search/agentic.config.ts:37-40](), [examples/mcp-servers/search/agentic.config.ts:80-83]()