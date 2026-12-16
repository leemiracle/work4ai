<!-- source: DeepWiki mcp.deepwiki.com · repo upstash/context7 · page 4 MCP Tools Reference · fetched 2026-11-19 -->

# MCP Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [packages/mcp/src/index.ts](packages/mcp/src/index.ts)
- [packages/mcp/src/lib/encryption.ts](packages/mcp/src/lib/encryption.ts)
- [packages/mcp/src/lib/mcp-body-error-handler.ts](packages/mcp/src/lib/mcp-body-error-handler.ts)
- [packages/mcp/src/lib/subscriptions.ts](packages/mcp/src/lib/subscriptions.ts)
- [packages/mcp/test/encryption.test.ts](packages/mcp/test/encryption.test.ts)
- [packages/mcp/test/integration.test.ts](packages/mcp/test/integration.test.ts)
- [packages/mcp/test/subscriptions.test.ts](packages/mcp/test/subscriptions.test.ts)

</details>



Context7 MCP server exposes two tools that AI coding assistants can use to retrieve up-to-date library documentation and code examples. These tools implement the Model Context Protocol (MCP) standard and provide a structured interface for querying the Context7 documentation database [packages/mcp/src/index.ts:134-161]().

This page provides an overview of both tools. For detailed documentation including parameters, response formats, and usage examples, see the dedicated pages for [resolve-library-id](#4.1) and [query-docs](#4.2).

## Overview

The Context7 MCP server provides two complementary tools designed to be used in a two-phase workflow [README.md:39-43]():

| Tool | Purpose | When to Use |
|------|---------|-------------|
| `resolve-library-id` | Search for libraries by name and retrieve their Context7-compatible IDs | When you need to find a library or don't have its exact ID [README.md:108-110]() |
| `query-docs` | Fetch documentation for a specific library using its ID | When you have a library ID and want to retrieve its documentation [README.md:111-113]() |

## Tool Registration Architecture

Both tools are registered using the MCP SDK's `McpServer.registerTool()` method [packages/mcp/src/index.ts:134-275](). Each tool defines a title, a detailed description to guide the LLM, and a Zod-validated input schema [packages/mcp/src/index.ts:134-180]().

**Tool Registration and Entity Mapping**

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserQuery["User Query: 'How to use React hooks?'"]
        SystemPrompt["Instructions: Use context7 for library docs"]
    end

    subgraph "Code Entity Space (packages/mcp/src/index.ts)"
        MCPServer["McpServer Instance"]
        
        subgraph "Tool: resolve-library-id"
            ResolveTool["server.registerTool('resolve-library-id', ...)"]
            SearchFunc["searchLibraries()"]
        end
        
        subgraph "Tool: query-docs"
            QueryTool["server.registerTool('query-docs', ...)"]
            FetchFunc["fetchLibraryContext()"]
        end
    end

    UserQuery -.-> MCPServer
    SystemPrompt -.-> MCPServer
    MCPServer --> ResolveTool
    MCPServer --> QueryTool
    ResolveTool --> SearchFunc
    QueryTool --> FetchFunc
    
    SearchFunc --> API_V2_SEARCH["GET /v2/libs/search"]
    FetchFunc --> API_V2_CONTEXT["GET /v2/context"]
```

**Sources:** [packages/mcp/src/index.ts:134-165](), [packages/mcp/src/index.ts:193-195](), [packages/mcp/src/index.ts:278-280](), [packages/mcp/src/lib/api.ts:110-116](), [packages/mcp/src/lib/api.ts:144-149]()

## Tool Execution Flow

When an MCP client invokes a tool, the server uses `AsyncLocalStorage` to manage `ClientContext`, ensuring session information and API keys are available throughout the request lifecycle [packages/mcp/src/index.ts:84-110]().

**Complete Tool Invocation Sequence**

```mermaid
sequenceDiagram
    participant Client as "MCP Client (Cursor, Claude Code)"
    participant McpServer as "McpServer (packages/mcp/src/index.ts)"
    participant Handler as "Tool Handler"
    participant API as "API Wrapper (packages/mcp/src/lib/api.ts)"
    participant Backend as "Context7 Backend API"

    Client->>McpServer: Call Tool (resolve-library-id OR query-docs)
    McpServer->>McpServer: getClientContext()
    McpServer->>Handler: Execute with params
    Handler->>API: searchLibraries() / fetchLibraryContext()
    
    Note over API,Backend: Includes API Key & Client Info
    API->>Backend: fetch(CONTEXT7_API_BASE_URL)
    Backend-->>API: JSON / Text Response
    
    API-->>Handler: Result Data
    Handler-->>McpServer: Formatted MCP Content
    McpServer-->>Client: Return Result
```

**Sources:** [packages/mcp/src/index.ts:95-110](), [packages/mcp/src/index.ts:193-205](), [packages/mcp/src/index.ts:278-294](), [packages/mcp/src/lib/api.ts:120-122](), [packages/mcp/src/lib/api.ts:153-155]()

## Common Concepts

### Library ID Format
Context7 uses a standardized library ID format to ensure precision [packages/mcp/src/index.ts:142-149]():
- **Standard**: `/org/project` (e.g., `/supabase/supabase`) [README.md:70-73]()
- **Versioned**: `/org/project/version` (e.g., `/vercel/next.js/v14.0.0`) [README.md:79-83]()

### Request Context
The `ClientContext` interface tracks critical metadata for every tool call [packages/mcp/src/lib/types.ts:35-47]():
- `apiKey`: Authentication token (prefixed with `ctx7sk`) [packages/mcp/src/lib/api.ts:35]().
- `clientInfo`: Detects the IDE/Client (e.g., Cursor, Claude Code) [packages/mcp/src/lib/auth/auth-prompt.ts:4-13]().
- `transport`: Tracks whether the connection is `stdio` or `http` [packages/mcp/src/index.ts:60]().
- `sessionId`: A unique identifier for the current session, used for telemetry [packages/mcp/src/index.ts:141-142](), [packages/mcp/src/lib/encryption.ts:68-70]().
- `clientIp`: The IP address of the client, which can be asserted via encryption for hosted HTTP deployments [packages/mcp/src/lib/encryption.ts:58-67](), [packages/mcp/test/encryption.test.ts:17-22](). This is controlled by the `MCP_CLIENT_IP_ASSERTION_KEY` environment variable [packages/mcp/src/lib/encryption.ts:16-18](), [packages/mcp/test/encryption.test.ts:10-12]().

### Authentication & Elicitation
If a user is anonymous, the server can trigger an "elicitation" prompt, asking the user to sign in to unlock higher rate limits [packages/mcp/src/lib/auth/auth-prompt.ts:66-91](). This is triggered by a specific header `X-Context7-Auth-Prompt` from the backend [packages/mcp/src/lib/api.ts:97-101]().

### Argument Aliasing
The MCP server includes a preprocessing step to rewrite common LLM "hallucinations" of argument names to their canonical schema keys. This helps ensure that tools function correctly even if the LLM uses slightly different phrasing from the tool descriptions [packages/mcp/src/index.ts:145-180](). For example, `userQuery` or `question` might be aliased to `query` [packages/mcp/src/index.ts:150-152]().

### Subscriptions
Context7's tools and resources are static for the process lifetime, so notification subscriptions are disabled by default. The `MCP_MAX_SUBSCRIPTIONS` environment variable can override this, but it defaults to `0` [packages/mcp/src/lib/subscriptions.ts:1-4](), [packages/mcp/test/subscriptions.test.ts:9-11]().

**Sources:** [packages/mcp/src/index.ts:60](), [packages/mcp/src/index.ts:141-142](), [packages/mcp/src/index.ts:145-180](), [packages/mcp/src/lib/api.ts:35](), [packages/mcp/src/lib/api.ts:97-101](), [packages/mcp/src/lib/types.ts:35-47](), [packages/mcp/src/lib/auth/auth-prompt.ts:66-91](), [packages/mcp/src/lib/encryption.ts:16-18](), [packages/mcp/src/lib/encryption.ts:58-70](), [packages/mcp/src/lib/subscriptions.ts:1-4](), [packages/mcp/test/encryption.test.ts:10-12](), [packages/mcp/test/encryption.test.ts:17-22](), [packages/mcp/test/subscriptions.test.ts:9-11]()

## Tool Descriptions

### resolve-library-id
Resolves a general library name (e.g., "React") into a precise Context7 library ID (e.g., `/facebook/react`). This tool should be called first unless the library ID is already known [packages/mcp/src/index.ts:134-140]().

**Key Features:**
- **Relevance Ranking**: Uses the user's `query` to rank results by relevance [packages/mcp/src/index.ts:172-176]().
- **Metadata**: Returns snippet counts, source reputation, and benchmark scores to help the LLM choose the best source [packages/mcp/src/index.ts:143-149]().

For details, see [resolve-library-id](#4.1).

**Sources:** [packages/mcp/src/index.ts:134-187]()

### query-docs
Retrieves actual documentation content for a specific `libraryId`. It performs semantic search and reranking based on the user's specific question [packages/mcp/src/index.ts:251-260]().

**Key Features:**
- **Topic Focusing**: Filters the vast documentation of a library down to the most relevant snippets for the provided `query` [packages/mcp/src/index.ts:269-275]().
- **Reranked Context**: Returns intelligent, reranked context rather than just raw files [packages/mcp/src/lib/api.ts:139-143]().

For details, see [query-docs](#4.2).

**Sources:** [packages/mcp/src/index.ts:251-275](), [packages/mcp/src/lib/api.ts:139-143]()

---

