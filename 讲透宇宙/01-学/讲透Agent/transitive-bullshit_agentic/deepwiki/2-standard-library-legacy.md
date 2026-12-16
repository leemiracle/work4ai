<!-- source: DeepWiki mcp.deepwiki.com · repo transitive-bullshit/agentic · page 2 Standard Library (Legacy) · fetched 2026-11-13 -->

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

