<!-- source: DeepWiki mcp.deepwiki.com · repo transitive-bullshit/agentic · page 5 Consuming Tools · fetched 2026-11-13 -->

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

