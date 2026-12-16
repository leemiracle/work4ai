<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-Coding-Plan-MCP · page 1 Overview · fetched 2026-12-14 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-CN.md](README-CN.md)
- [README.md](README.md)
- [minimax_mcp/server.py](minimax_mcp/server.py)
- [pyproject.toml](pyproject.toml)

</details>



This document provides a comprehensive introduction to the `minimax-coding-plan-mcp` repository, explaining its purpose as an MCP (Model Context Protocol) server for coding-plan users, its relationship to the MiniMax API platform, and its high-level system architecture. For detailed installation and configuration instructions, see [Getting Started](#2). For in-depth technical documentation of individual tools, see [Tools](#4).

## What is minimax-coding-plan-mcp

The `minimax-coding-plan-mcp` repository implements a specialized MCP server that exposes MiniMax's coding-plan APIs to MCP-compatible clients. Unlike the standard `MiniMax-MCP` server, this implementation is tailored specifically for code development workflows, providing tools optimized for programming tasks such as web search and image understanding.

The server acts as middleware between MCP clients (Claude Desktop, Cursor, Windsurf, OpenAI Agents) and MiniMax's backend AI services. It translates MCP protocol requests into MiniMax API calls and returns structured responses that MCP clients can process.

**Sources:** [README.md:35-36](), [README-CN.md:36-38](), [pyproject.toml:1-4]()

## Primary Components

The system consists of three major layers:

| Layer | Components | Purpose |
|-------|-----------|---------|
| **Client Layer** | Claude Desktop, Cursor, Windsurf, OpenAI Agents | MCP-compatible applications that consume the server's tools |
| **Server Layer** | FastMCP instance, tool implementations (`web_search`, `understand_image`) | MCP protocol handling and business logic |
| **Backend Layer** | MinimaxAPIClient, MiniMax API endpoints | API communication and authentication |

**Sources:** [minimax_mcp/server.py:1-39]()

## System Architecture

The following diagram illustrates how the MCP server integrates with clients and backend services:

```mermaid
graph TB
    subgraph "MCP Clients"
        ClaudeDesktop["Claude Desktop"]
        Cursor["Cursor IDE"]
        Windsurf["Windsurf"]
        OpenAIAgents["OpenAI Agents"]
    end
    
    subgraph "minimax-coding-plan-mcp Server Process"
        ServerMain["minimax_mcp/server.py::main()"]
        FastMCPInstance["FastMCP('Minimax')"]
        
        subgraph "Tool Registry"
            WebSearchTool["@mcp.tool web_search()"]
            UnderstandImageTool["@mcp.tool understand_image()"]
        end
        
        APIClientInstance["MinimaxAPIClient(api_key, api_host)"]
        ProcessImageUtil["utils.process_image_url()"]
    end
    
    subgraph "MiniMax Backend Services"
        SearchEndpoint["/v1/coding_plan/search"]
        VLMEndpoint["/v1/coding_plan/vlm"]
    end
    
    subgraph "Configuration Sources"
        EnvFile[".env file"]
        ConfigJSON["claude_desktop_config.json"]
        EnvVars["Environment Variables:<br/>MINIMAX_API_KEY<br/>MINIMAX_API_HOST"]
    end
    
    ClaudeDesktop -->|"MCP stdio protocol"| FastMCPInstance
    Cursor -->|"MCP stdio protocol"| FastMCPInstance
    Windsurf -->|"MCP stdio protocol"| FastMCPInstance
    OpenAIAgents -->|"MCP stdio protocol"| FastMCPInstance
    
    ServerMain -->|"initializes"| FastMCPInstance
    ServerMain -->|"creates"| APIClientInstance
    
    FastMCPInstance -->|"registers"| WebSearchTool
    FastMCPInstance -->|"registers"| UnderstandImageTool
    
    WebSearchTool -->|"calls"| APIClientInstance
    UnderstandImageTool -->|"calls"| ProcessImageUtil
    UnderstandImageTool -->|"calls"| APIClientInstance
    
    APIClientInstance -->|"POST request"| SearchEndpoint
    APIClientInstance -->|"POST request"| VLMEndpoint
    
    EnvFile -.->|"loads via dotenv"| ServerMain
    ConfigJSON -.->|"spawns server with"| EnvVars
    EnvVars -.->|"configures"| ServerMain
```

**Key architectural characteristics:**

- **Protocol:** MCP (Model Context Protocol) over stdio transport for local client-server communication
- **Framework:** Built on FastMCP (`mcp.server.fastmcp.FastMCP`), which handles MCP protocol serialization
- **Authentication:** API key-based authentication via `Authorization` header managed by `MinimaxAPIClient`
- **Tools:** Two primary tools exposed via `@mcp.tool` decorator pattern

**Sources:** [minimax_mcp/server.py:14-39](), [README.md:54-73](), [README-CN.md:54-72]()

## Code Entity Map

This diagram maps the primary code constructs in the server implementation:

```mermaid
graph TB
    subgraph "minimax_mcp/server.py"
        LoadDotenv["dotenv.load_dotenv()"]
        GetAPIKey["os.getenv(ENV_MINIMAX_API_KEY)"]
        GetAPIHost["os.getenv(ENV_MINIMAX_API_HOST)"]
        ValidateConfig["Validation: raise ValueError if missing"]
        
        MCPInstance["mcp = FastMCP('Minimax', log_level=...)"]
        APIClient["api_client = MinimaxAPIClient(api_key, api_host)"]
        
        WebSearchFunc["@mcp.tool<br/>def web_search(query: str) -> TextContent"]
        UnderstandImageFunc["@mcp.tool<br/>def understand_image(prompt: str, image_source: str) -> TextContent"]
        
        MainFunc["def main():<br/>mcp.run()"]
    end
    
    subgraph "minimax_mcp/client.py"
        MinimaxAPIClientClass["class MinimaxAPIClient:<br/>__init__(api_key, api_host)<br/>post(endpoint, json)<br/>_handle_response(response)"]
        SessionObj["self.session = requests.Session()"]
        PostMethod["def post() -> dict"]
    end
    
    subgraph "minimax_mcp/utils.py"
        ProcessImageURLFunc["def process_image_url(image_source: str) -> str"]
        IsHTTPURL["checks if starts with http:// or https://"]
        ReadLocalFile["reads file, encodes base64"]
    end
    
    subgraph "minimax_mcp/exceptions.py"
        MinimaxAPIErrorClass["class MinimaxAPIError(Exception)"]
        MinimaxRequestErrorClass["class MinimaxRequestError(Exception)"]
        MinimaxAuthErrorClass["class MinimaxAuthError(MinimaxAPIError)"]
    end
    
    subgraph "minimax_mcp/const.py"
        ConstAPIKey["ENV_MINIMAX_API_KEY = 'MINIMAX_API_KEY'"]
        ConstAPIHost["ENV_MINIMAX_API_HOST = 'MINIMAX_API_HOST'"]
    end
    
    LoadDotenv --> GetAPIKey
    LoadDotenv --> GetAPIHost
    GetAPIKey --> ValidateConfig
    GetAPIHost --> ValidateConfig
    
    ValidateConfig --> MCPInstance
    ValidateConfig --> APIClient
    
    MCPInstance --> WebSearchFunc
    MCPInstance --> UnderstandImageFunc
    MCPInstance --> MainFunc
    
    WebSearchFunc -->|"api_client.post()"| PostMethod
    UnderstandImageFunc -->|"process_image_url()"| ProcessImageURLFunc
    UnderstandImageFunc -->|"api_client.post()"| PostMethod
    
    APIClient --> MinimaxAPIClientClass
    MinimaxAPIClientClass --> SessionObj
    MinimaxAPIClientClass --> PostMethod
    
    PostMethod -.->|"may raise"| MinimaxAPIErrorClass
    PostMethod -.->|"may raise"| MinimaxAuthErrorClass
    WebSearchFunc -.->|"may raise"| MinimaxRequestErrorClass
    UnderstandImageFunc -.->|"may raise"| MinimaxRequestErrorClass
```

**Core code entities:**

| Entity | Type | Location | Purpose |
|--------|------|----------|---------|
| `FastMCP` | Class instance | [minimax_mcp/server.py:37]() | MCP protocol handler and tool registry |
| `MinimaxAPIClient` | Class | minimax_mcp/client.py | HTTP client for MiniMax API communication |
| `web_search` | Function (tool) | [minimax_mcp/server.py:76-101]() | Web search tool implementation |
| `understand_image` | Function (tool) | [minimax_mcp/server.py:131-169]() | Image analysis tool implementation |
| `process_image_url` | Function | minimax_mcp/utils.py | Image format normalization utility |
| `main` | Function | [minimax_mcp/server.py:172-175]() | Server entry point |

**Sources:** [minimax_mcp/server.py:14-180]()

## Request Flow

The following diagram illustrates the complete request flow from client invocation to response delivery:

```mermaid
sequenceDiagram
    participant Client as "MCP Client<br/>(Claude/Cursor)"
    participant FastMCP as "FastMCP<br/>mcp.run()"
    participant Tool as "Tool Function<br/>web_search() or<br/>understand_image()"
    participant APIClient as "MinimaxAPIClient<br/>api_client.post()"
    participant Backend as "MiniMax API<br/>/v1/coding_plan/*"
    
    Client->>FastMCP: MCP tool invocation request<br/>(tool name + parameters)
    FastMCP->>FastMCP: Deserialize MCP request
    FastMCP->>Tool: Call decorated function<br/>with parsed arguments
    
    alt web_search flow
        Tool->>Tool: Validate query parameter
        Tool->>Tool: Build payload: {"q": query}
        Tool->>APIClient: post("/v1/coding_plan/search", json=payload)
        APIClient->>Backend: HTTP POST with Authorization header
        Backend-->>APIClient: JSON response (organic, related_searches)
        APIClient-->>Tool: Return dict
        Tool->>Tool: json.dumps(response_data)
        Tool-->>FastMCP: TextContent(type="text", text=json_string)
    else understand_image flow
        Tool->>Tool: Validate prompt and image_source
        Tool->>Tool: Strip @ prefix if present
        Tool->>Tool: process_image_url(image_source)
        Note over Tool: Converts URL/file to base64
        Tool->>Tool: Build payload: {"prompt": prompt, "image_url": processed}
        Tool->>APIClient: post("/v1/coding_plan/vlm", json=payload)
        APIClient->>Backend: HTTP POST with Authorization header
        Backend-->>APIClient: JSON response with content field
        APIClient-->>Tool: Return dict
        Tool->>Tool: Extract response["content"]
        Tool-->>FastMCP: TextContent(type="text", text=content)
    end
    
    FastMCP->>FastMCP: Serialize to MCP response
    FastMCP-->>Client: MCP response message
```

**Key flow characteristics:**

1. **Tool invocation:** Client sends MCP-formatted request; FastMCP routes to appropriate `@mcp.tool` decorated function
2. **Input processing:** Each tool validates inputs and transforms data (e.g., `process_image_url` for images)
3. **API communication:** All external API calls flow through `MinimaxAPIClient.post()` method
4. **Response normalization:** Tools extract relevant data and wrap in `TextContent` objects
5. **Error handling:** Exceptions (`MinimaxAPIError`, `MinimaxRequestError`) are caught and converted to error `TextContent` responses

**Sources:** [minimax_mcp/server.py:76-169]()

## Regional Architecture

MiniMax operates separate infrastructure for international and mainland China regions, which creates a critical constraint in the system:

| Region | API Key Source | API Host | Compatibility |
|--------|---------------|----------|---------------|
| **International** | [minimax.io/platform](https://www.minimax.io/platform/user-center/basic-information/interface-key) | `https://api.minimax.io` | Keys from `.io` only work with `.io` host |
| **Mainland China** | [platform.minimaxi.com](https://platform.minimaxi.com/user-center/basic-information/interface-key) | `https://api.minimaxi.com` | Keys from `.com` only work with `.com` host |

```mermaid
graph LR
    subgraph "International Region"
        IntlKeySource["minimax.io/platform<br/>API Key Issuance"]
        IntlConfig["MINIMAX_API_KEY=intl_***<br/>MINIMAX_API_HOST=api.minimax.io"]
        IntlBackend["api.minimax.io<br/>Backend Services"]
    end
    
    subgraph "Mainland Region"
        MainKeySource["platform.minimaxi.com<br/>API Key Issuance"]
        MainConfig["MINIMAX_API_KEY=main_***<br/>MINIMAX_API_HOST=api.minimaxi.com"]
        MainBackend["api.minimaxi.com<br/>Backend Services"]
    end
    
    IntlKeySource -.->|"issues"| IntlConfig
    IntlConfig -->|"authenticated to"| IntlBackend
    
    MainKeySource -.->|"issues"| MainConfig
    MainConfig -->|"authenticated to"| MainBackend
    
    IntlConfig -.->|"results in auth error"| MainBackend
    MainConfig -.->|"results in auth error"| IntlBackend
```

**Critical configuration requirement:** The environment variables `MINIMAX_API_KEY` and `MINIMAX_API_HOST` must be regionally aligned. Cross-regional configuration results in authentication errors. This is the most common configuration issue users encounter.

**Sources:** [README.md:45-50](), [README-CN.md:46-51](), [README.md:74-76](), [README-CN.md:75-77]()

## Technology Stack

The server is built using the following core dependencies:

| Technology | Version Constraint | Purpose |
|-----------|-------------------|---------|
| **FastMCP** | `mcp[cli]>=1.6.0` | MCP protocol implementation and server framework |
| **requests** | `>=2.31.0` | HTTP client for API communication |
| **python-dotenv** | `>=1.0.1` | Environment variable loading from `.env` files |
| **Python** | `>=3.10` | Runtime environment |

Development dependencies include `fastmcp` (for development mode with hot reload), `pytest` (testing), and `ruff` (linting/formatting).

**Sources:** [pyproject.toml:23-28](), [pyproject.toml:34-42]()

## Entry Point and Execution

The server can be launched in two ways:

1. **Production mode:** `uvx minimax-coding-plan-mcp` (invokes `minimax_mcp.server:main` via entry point)
2. **Development mode:** `fastmcp dev minimax_mcp/server.py` (enables hot reload)

Both methods execute the `main()` function at [minimax_mcp/server.py:172-175](), which calls `mcp.run()` to start the FastMCP server loop. The server communicates with clients via stdio transport by default, reading MCP requests from stdin and writing responses to stdout.

**Sources:** [minimax_mcp/server.py:172-180](), [pyproject.toml:30-31]()

## Available Tools

The server exposes two tools to MCP clients:

| Tool Name | Function | API Endpoint | Cost Warning |
|-----------|----------|--------------|--------------|
| `web_search` | [minimax_mcp/server.py:76]() | `/v1/coding_plan/search` | May incur API costs |
| `understand_image` | [minimax_mcp/server.py:131]() | `/v1/coding_plan/vlm` | May incur API costs |

Both tools are registered with the FastMCP instance using the `@mcp.tool` decorator pattern. For detailed tool documentation including parameters, return formats, and usage examples, see [web_search Tool](#4.1) and [understand_image Tool](#4.2).

**Sources:** [minimax_mcp/server.py:40-75](), [minimax_mcp/server.py:104-130](), [README.md:94-99]()

## Cost Considerations

The server includes explicit cost warnings in its module-level documentation at [minimax_mcp/server.py:1-12](). All API-calling tools (`web_search`, `understand_image`) incur costs charged by MiniMax. The documentation emphasizes:

1. Only use tools when users explicitly request them
2. Be mindful that text length affects costs (particularly relevant for potential future text-to-speech tools)
3. Some features (like voice cloning, not present in this coding-plan variant) are charged upon first use

These warnings are critical for users who may be unaware that tool invocations trigger billable API calls.

**Sources:** [minimax_mcp/server.py:1-12](), [README.md:131-132]()

---

