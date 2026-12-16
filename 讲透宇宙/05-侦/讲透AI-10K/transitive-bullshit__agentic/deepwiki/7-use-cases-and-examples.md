<!-- source: DeepWiki mcp.deepwiki.com · repo transitive-bullshit/agentic · page 7 Use Cases and Examples · fetched 2026-11-19 -->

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