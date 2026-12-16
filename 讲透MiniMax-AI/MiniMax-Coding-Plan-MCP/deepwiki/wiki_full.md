# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README-CN.md](README-CN.md)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This page guides you through the initial setup of the `minimax-coding-plan-mcp` server, from obtaining API credentials to running your first MCP server instance and verifying connectivity with an MCP client. This covers prerequisites, a quick start workflow, and validation steps.

For detailed installation instructions including platform-specific considerations, see [Installation](#2.1). For comprehensive configuration options and environment variables, see [Configuration](#2.2). For client-specific setup details, see [MCP Client Setup](#2.3). For critical information about regional API endpoints, see [Regional API Setup](#2.4).

---

## Prerequisites

Before starting, ensure you have the following:

| Requirement | Description | How to Obtain |
|-------------|-------------|---------------|
| **MiniMax API Key** | Authentication credential for Minimax APIs | Obtain from [International Platform](https://www.minimax.io/platform/user-center/basic-information/interface-key) or [Mainland Platform](https://platform.minimaxi.com/user-center/basic-information/interface-key) |
| **uv Package Manager** | Python package manager for running `uvx` commands | Install via `curl -LsSf https://astral.sh/uv/install.sh \| sh` or see [uv repository](https://github.com/astral-sh/uv) |
| **MCP Client** | Application that supports MCP protocol | Claude Desktop, Cursor, Windsurf, or OpenAI Agents |
| **Python 3.10+** | Runtime environment | Pre-installed on most systems or via package manager |

**Critical Regional Requirement**: The API key and host endpoint must be from the same region. Mismatched configurations will result in authentication errors. See [Regional API Setup](#2.4) for details.

**Sources:** [README.md:42-50](), [README-CN.md:43-51](), [pyproject.toml:23]()

---

## Quick Start Workflow

The following diagram illustrates the complete setup workflow from obtaining credentials to running the MCP server:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Platform as "MiniMax Platform<br/>(minimax.io or minimaxi.com)"
    participant Terminal as "Terminal"
    participant UV as "uv Package Manager"
    participant ClientConfig as "MCP Client Config<br/>(claude_desktop_config.json)"
    participant Client as "MCP Client<br/>(Claude/Cursor)"
    participant Server as "minimax_mcp.server:main"
    
    User->>Platform: 1. Navigate to API key section
    Platform-->>User: Issue MINIMAX_API_KEY
    
    User->>Terminal: 2. Install uv package manager
    Terminal->>Terminal: curl -LsSf https://astral.sh/uv/install.sh | sh
    Terminal-->>User: uv installed
    
    User->>ClientConfig: 3. Edit configuration file
    Note over ClientConfig: Set command: "uvx"<br/>Set args: ["minimax-coding-plan-mcp"]<br/>Set env: MINIMAX_API_KEY, MINIMAX_API_HOST
    
    User->>Client: 4. Start/Restart MCP Client
    Client->>ClientConfig: Load mcpServers configuration
    Client->>UV: Execute: uvx minimax-coding-plan-mcp
    UV->>UV: Download package if needed
    UV->>Server: Launch server process
    
    Server->>Server: Load environment variables
    Server->>Server: Validate MINIMAX_API_KEY, MINIMAX_API_HOST
    Server->>Server: Initialize FastMCP instance
    Server->>Server: Register tools: web_search, understand_image
    Server-->>Client: MCP server ready (stdio/SSE)
    
    Client-->>User: Tools available in interface
```

**Sources:** [README.md:42-84](), [README-CN.md:43-83]()

---

## Step-by-Step Setup

### Step 1: Obtain API Credentials

Navigate to the appropriate MiniMax platform based on your region and obtain your API key:

| Region | Platform URL | API Host to Use |
|--------|-------------|-----------------|
| **International** | https://www.minimax.io/platform/user-center/basic-information/interface-key | `https://api.minimax.io` |
| **Mainland China** | https://platform.minimaxi.com/user-center/basic-information/interface-key | `https://api.minimaxi.com` |

⚠️ **Warning**: API keys from the international platform only work with `api.minimax.io`. Keys from the mainland platform only work with `api.minimaxi.com`. Cross-regional usage will fail with `invalid api key` errors.

**Sources:** [README.md:43-50](), [README-CN.md:44-51](), [.env.example:1-3]()

### Step 2: Install uv Package Manager

The `uvx` command is used by MCP clients to launch the server. Install `uv`:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Verify installation:

```bash
which uvx
# Output: /usr/local/bin/uvx (or similar)
```

If `uvx` is not found, you may need to add the installation directory to your `PATH` or specify the absolute path in the MCP client configuration.

**Sources:** [README.md:44](), [README-CN.md:45](), [README.md:121-125]()

### Step 3: Configure MCP Client

The MCP client configuration specifies how to launch the server and pass credentials. The configuration structure is:

```mermaid
graph TB
    Config["MCP Client Configuration<br/>(JSON file)"]
    ServerEntry["mcpServers.MiniMax"]
    Command["command: 'uvx'"]
    Args["args: ['minimax-coding-plan-mcp']"]
    Env["env object"]
    APIKey["MINIMAX_API_KEY: 'your-key'"]
    APIHost["MINIMAX_API_HOST: 'https://api.minimax.io'"]
    
    Config --> ServerEntry
    ServerEntry --> Command
    ServerEntry --> Args
    ServerEntry --> Env
    Env --> APIKey
    Env --> APIHost
    
    Command -.->|launches| UVX["uvx executable"]
    Args -.->|package name| PyPI["minimax-coding-plan-mcp<br/>from PyPI"]
    UVX -.->|downloads and runs| PyPI
    PyPI -.->|executes| MainFunc["minimax_mcp.server:main"]
```

**Sources:** [README.md:54-72](), [README-CN.md:55-72](), [pyproject.toml:30-31]()

#### Example: Claude Desktop Configuration

Edit the configuration file (location varies by platform):

**File path:** `claude_desktop_config.json`

```json
{
  "mcpServers": {
    "MiniMax": {
      "command": "uvx",
      "args": [
        "minimax-coding-plan-mcp"
      ],
      "env": {
        "MINIMAX_API_KEY": "your-actual-api-key-here",
        "MINIMAX_API_HOST": "https://api.minimax.io"
      }
    }
  }
}
```

**Navigation:** `Claude > Settings > Developer > Edit Config`

**Windows Users:** Enable "Developer Mode" in Claude Desktop via `Help > Enable Developer Mode` in the top-left menu.

**Sources:** [README.md:54-78](), [README-CN.md:55-79]()

#### Example: Cursor Configuration

**Navigation:** `Cursor → Preferences → Cursor Settings → MCP → Add new global MCP Server`

Use the same JSON configuration structure as shown above.

**Sources:** [README.md:82-83](), [README-CN.md:82-83]()

### Step 4: Launch and Verify

Restart your MCP client to load the new configuration. The following process occurs:

```mermaid
flowchart TD
    Start["Client Startup"]
    LoadConfig["Load configuration from<br/>claude_desktop_config.json"]
    SpawnProcess["Spawn child process:<br/>uvx minimax-coding-plan-mcp"]
    InjectEnv["Inject environment variables:<br/>MINIMAX_API_KEY, MINIMAX_API_HOST"]
    
    ServerInit["Server: minimax_mcp.server.main()"]
    LoadDotenv["Server: load_dotenv() from .env if present"]
    GetEnv["Server: os.getenv() for API credentials"]
    ValidateConfig["Server: Validate API key and host exist"]
    CreateFastMCP["Server: Initialize FastMCP instance"]
    RegisterTools["Server: Register @mcp.tool decorators<br/>web_search, understand_image"]
    
    ServerReady["Server: Listen on stdio/SSE transport"]
    MCPHandshake["MCP protocol handshake"]
    ToolsAvailable["Tools available in client interface"]
    
    Start --> LoadConfig
    LoadConfig --> SpawnProcess
    SpawnProcess --> InjectEnv
    InjectEnv --> ServerInit
    
    ServerInit --> LoadDotenv
    LoadDotenv --> GetEnv
    GetEnv --> ValidateConfig
    ValidateConfig -->|Success| CreateFastMCP
    ValidateConfig -->|Failure| Error["ValueError: Missing credentials"]
    
    CreateFastMCP --> RegisterTools
    RegisterTools --> ServerReady
    ServerReady --> MCPHandshake
    MCPHandshake --> ToolsAvailable
```

**Sources:** [minimax_mcp/server.py:1-167]() (complete server initialization flow)

**Verification Steps:**

1. **Check Server Initialization**: The MCP client typically shows server status. Look for "MiniMax" server as "connected" or "running"
2. **Check Available Tools**: In your MCP client interface, you should see two tools:
   - `web_search`: Performs web searches and returns organic results
   - `understand_image`: Analyzes images using AI based on text prompts
3. **Test Basic Functionality**: Try a simple command like "use web_search to find information about Python"

**Sources:** [README.md:94-99](), [README-CN.md:95-100]()

---

## Troubleshooting Initial Setup

Common issues encountered during setup:

### Issue: "invalid api key" Error

**Symptoms:** Server fails to authenticate with Minimax API

**Diagnosis:** Regional mismatch between API key and host

**Solution:** Verify your configuration matches:

| If your API key is from... | Your MINIMAX_API_HOST must be... |
|-----------------------------|-----------------------------------|
| `minimax.io/platform` | `https://api.minimax.io` |
| `platform.minimaxi.com` | `https://api.minimaxi.com` |

See [Regional API Setup](#2.4) for detailed information.

**Sources:** [README.md:74-76](), [README.md:113-119](), [README-CN.md:75-77](), [README-CN.md:114-120]()

### Issue: "spawn uvx ENOENT"

**Symptoms:** MCP client cannot find or execute `uvx` command

**Diagnosis:** `uvx` not in system PATH or incorrect path in configuration

**Solution:**
1. Verify `uvx` location: `which uvx`
2. If found at a specific path (e.g., `/usr/local/bin/uvx`), update your MCP client configuration:
   ```json
   {
     "command": "/usr/local/bin/uvx",
     ...
   }
   ```

**Sources:** [README.md:120-125](), [README-CN.md:121-127]()

### Issue: No Tools Available

**Symptoms:** Server connects but tools don't appear in client interface

**Diagnosis:** Server initialization failed after launch

**Solution:**
1. Check server logs (if available in your MCP client)
2. Verify all environment variables are set correctly
3. Ensure API key has appropriate permissions
4. Check for error messages in the validation stage

For detailed troubleshooting of all error types, see [Common Issues and Troubleshooting](#5.2).

---

## Environment Variable Reference

The server requires the following environment variables, which are typically set in the MCP client configuration:

| Variable | Required | Description | Example |
|----------|----------|-------------|---------|
| `MINIMAX_API_KEY` | Yes | Authentication key from MiniMax platform | `sk-xxx...` |
| `MINIMAX_API_HOST` | Yes | Base URL for Minimax API endpoints | `https://api.minimax.io` |
| `MINIMAX_API_RESOURCE_MODE` | No | Image handling mode: `url` (default) or `local` | `url` |

For comprehensive configuration details including optional variables and their effects, see [Configuration](#2.2).

**Sources:** [.env.example:1-5](), [minimax_mcp/server.py:155-167]()

---

## Transport Mechanisms

The server supports two transport mechanisms for MCP communication:

| Transport | Use Case | Communication | Input Support |
|-----------|----------|---------------|---------------|
| **stdio** | Local deployment (default) | Standard input/output | Local files and URLs |
| **SSE** | Local or cloud deployment | HTTP/Server-Sent Events | URLs recommended for cloud |

The transport mechanism is determined by how the MCP client launches the server. Most MCP clients (Claude Desktop, Cursor) use `stdio` by default. For advanced transport configuration, see [Transport Mechanisms](#8.1).

**Sources:** [README.md:86-93](), [README-CN.md:87-94]()

---

## Next Steps

After completing the initial setup:

1. **Explore Tools**: Try both `web_search` and `understand_image` tools to understand their capabilities. See [Tools](#4) for detailed documentation.
2. **Review Configuration Options**: Learn about optional environment variables and advanced settings in [Configuration](#2.2).
3. **Understand Cost Implications**: Both tools invoke paid APIs. Review usage warnings in [web_search Tool](#4.1) and [understand_image Tool](#4.2).
4. **Development Setup**: If you plan to modify or contribute to the codebase, see [Development Environment Setup](#6.1).

**Sources:** [README.md:129-143](), [README-CN.md:130-144]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [scripts/dev.sh](scripts/dev.sh)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document provides detailed installation instructions for the `minimax-coding-plan-mcp` package. It covers both end-user installation (for use with MCP clients like Claude Desktop, Cursor, and Windsurf) and development environment setup (for contributors and local development).

For configuration of API keys and environment variables after installation, see [Configuration](#2.2). For complete development environment setup including testing and code quality tools, see [Development Environment Setup](#6.1).

---

## Prerequisites

The following requirements must be met before installing the package:

| Requirement | Version/Details | Purpose |
|-------------|-----------------|---------|
| **Python** | ≥3.10 | Core runtime requirement |
| **uv** | Latest stable | Package manager and installer |
| **Operating System** | Windows, macOS, Linux | Cross-platform support |

### Installing uv

The `uv` package manager is required for all installation methods. Install it using one of the following methods:

**Unix/macOS:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Windows:**
```powershell
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**Alternative methods:**
```bash
# Using pip
pip install uv

# Using pipx
pipx install uv

# Using Homebrew (macOS)
brew install uv
```

Verify installation:
```bash
uv --version
```

**Sources:** [README.md:44]()

---

## Installation Methods Overview

```mermaid
flowchart TB
    Start["Installation Decision"]
    
    subgraph EndUser["End User Path"]
        ClientUse["Using with MCP Client?<br/>(Claude, Cursor, etc.)"]
        UVX["Install via uvx"]
        ClientConfig["Configure in MCP Client"]
        EndUserDone["Ready to Use"]
    end
    
    subgraph DevPath["Developer Path"]
        DevUse["Contributing or<br/>Local Development?"]
        CloneRepo["Clone Repository"]
        SetupScript["Run scripts/setup.sh"]
        VenvCreated["Virtual Environment Created"]
        DepsInstalled["Dependencies Installed"]
        DevDone["Development Ready"]
    end
    
    Start --> ClientUse
    Start --> DevUse
    
    ClientUse -->|"Yes"| UVX
    UVX --> ClientConfig
    ClientConfig --> EndUserDone
    
    DevUse -->|"Yes"| CloneRepo
    CloneRepo --> SetupScript
    SetupScript --> VenvCreated
    VenvCreated --> DepsInstalled
    DepsInstalled --> DevDone
```

**Diagram: Installation Path Decision Tree**

**Sources:** [README.md:42-78](), [scripts/setup.sh](), [pyproject.toml:1-52]()

---

## End User Installation

### Method 1: Direct uvx Invocation (Recommended)

This method allows MCP clients to automatically download and run the latest version of the package without manual installation. This is the recommended approach for end users.

The MCP client configuration directly specifies `uvx` as the command:

```json
{
  "mcpServers": {
    "MiniMax": {
      "command": "uvx",
      "args": [
        "minimax-coding-plan-mcp"
      ],
      "env": {
        "MINIMAX_API_KEY": "your-api-key-here",
        "MINIMAX_API_HOST": "https://api.minimax.io"
      }
    }
  }
}
```

**How it works:**
1. The MCP client invokes `uvx minimax-coding-plan-mcp`
2. `uvx` automatically downloads the package from PyPI if not cached
3. The package runs in an isolated environment
4. Environment variables are injected by the client
5. The server starts and registers tools

**Sources:** [README.md:56-73]()

### Method 2: Pre-installation for Offline Use

If you need offline access or want to verify the package before use:

```bash
# Install the package globally via uv
uv tool install minimax-coding-plan-mcp

# Verify installation
minimax-coding-plan-mcp --help
```

This creates a persistent installation that can be invoked without re-downloading.

**Sources:** [pyproject.toml:30-31]()

---

## Development Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/MiniMax-AI/MiniMax-Coding-Plan-MCP.git
cd MiniMax-Coding-Plan-MCP
```

### Step 2: Run Setup Script

The repository includes an automated setup script that creates the virtual environment and installs all dependencies:

```bash
./scripts/setup.sh
```

**What the setup script does:**

```mermaid
sequenceDiagram
    participant User
    participant SetupScript as "scripts/setup.sh"
    participant UV as "uv Package Manager"
    participant VEnv as ".venv/"
    participant PreCommit as "pre-commit"
    
    User->>SetupScript: Execute ./scripts/setup.sh
    SetupScript->>UV: Check uv availability
    
    alt uv not found
        UV-->>SetupScript: Error: uv not installed
        SetupScript-->>User: Exit with instructions
    end
    
    SetupScript->>VEnv: Create virtual environment
    VEnv-->>SetupScript: .venv/ created
    
    SetupScript->>UV: uv pip install -e ".[dev]"
    UV->>UV: Read pyproject.toml
    UV->>VEnv: Install core dependencies
    Note over UV,VEnv: mcp[cli], python-dotenv,<br/>requests
    UV->>VEnv: Install dev dependencies
    Note over UV,VEnv: pytest, ruff, pre-commit,<br/>fastmcp, twine, build
    UV-->>SetupScript: Installation complete
    
    SetupScript->>PreCommit: Install git hooks
    PreCommit->>PreCommit: Setup ruff linting hooks
    PreCommit-->>SetupScript: Hooks installed
    
    SetupScript-->>User: Environment ready
```

**Diagram: Development Setup Workflow**

**Sources:** [scripts/setup.sh](), [pyproject.toml:24-42]()

### Step 3: Activate Virtual Environment

```bash
# Unix/macOS
source .venv/bin/activate

# Windows
.venv\Scripts\activate
```

### Step 4: Verify Development Installation

```bash
# Check installed packages
uv pip list

# Verify entry point
which minimax-coding-plan-mcp

# Run in development mode
./scripts/dev.sh
```

**Sources:** [scripts/dev.sh:1-2](), [scripts/setup.sh]()

---

## Package Dependencies

### Core Dependencies

The following packages are required for basic operation:

```mermaid
graph TB
    MCP["minimax-coding-plan-mcp"]
    
    subgraph CoreDeps["Core Dependencies"]
        MCPLib["mcp[cli]>=1.6.0"]
        DotEnv["python-dotenv>=1.0.1"]
        Requests["requests>=2.31.0"]
    end
    
    subgraph MCPDeps["MCP Framework Dependencies"]
        Anyio["anyio"]
        Httpx["httpx"]
        HttpxSSE["httpx-sse"]
        Pydantic["pydantic"]
        PydanticSettings["pydantic-settings"]
        SSE["sse-starlette"]
        Starlette["starlette"]
        Uvicorn["uvicorn"]
        Typer["typer"]
    end
    
    MCP --> CoreDeps
    MCPLib --> MCPDeps
    
    style MCP fill:#f9f9f9
    style CoreDeps fill:#f9f9f9
    style MCPDeps fill:#f9f9f9
```

**Diagram: Dependency Tree**

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `mcp[cli]` | ≥1.6.0 | Model Context Protocol framework with CLI tools |
| `python-dotenv` | ≥1.0.1 | Environment variable loading from `.env` files |
| `requests` | ≥2.31.0 | HTTP client for Minimax API communication |

**Sources:** [pyproject.toml:24-28](), [uv.lock:526-548]()

### Development Dependencies

Additional packages for development and testing:

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `pre-commit` | ≥3.6.2 | Git hook management for code quality |
| `ruff` | ≥0.3.0 | Fast Python linter and formatter |
| `fastmcp` | ≥0.4.1 | FastMCP framework for development server |
| `pytest` | ≥8.0.0 | Testing framework |
| `pytest-cov` | ≥4.1.0 | Test coverage reporting |
| `twine` | ≥6.1.0 | Package upload to PyPI |
| `build` | ≥1.0.3 | PEP 517 package builder |

**Sources:** [pyproject.toml:34-42]()

---

## Installation Verification

### Basic Verification

After installation, verify that the package is properly installed and accessible:

```bash
# Check package installation
uv pip show minimax-coding-plan-mcp

# Verify entry point
minimax-coding-plan-mcp --version

# Check Python version compatibility
python --version  # Should be >=3.10
```

### Functional Verification

```mermaid
flowchart LR
    Start["Verify Installation"]
    
    subgraph Checks["Verification Steps"]
        Import["Import Package"]
        EntryPoint["Test Entry Point"]
        EnvLoad["Load Environment"]
        APIClient["Initialize API Client"]
    end
    
    subgraph Results["Expected Results"]
        NoErrors["No Import Errors"]
        HelpText["Help Text Displayed"]
        EnvVars["Variables Loaded"]
        ClientReady["Client Initialized"]
    end
    
    Start --> Checks
    Import --> NoErrors
    EntryPoint --> HelpText
    EnvLoad --> EnvVars
    APIClient --> ClientReady
    
    NoErrors --> Success["Installation Valid"]
    HelpText --> Success
    EnvVars --> Success
    ClientReady --> Success
```

**Diagram: Installation Verification Flow**

**Test the package programmatically:**

```python
# Verify package import
python -c "import minimax_mcp; print(minimax_mcp.__version__)"

# Verify MCP framework integration
python -c "from minimax_mcp.server import main; print('Server entry point accessible')"

# Verify API client
python -c "from minimax_mcp.client import MinimaxAPIClient; print('API client available')"
```

Expected output should show no errors and confirm module availability.

**Sources:** [minimax_mcp/__init__.py](), [minimax_mcp/server.py:1-50](), [minimax_mcp/client.py]()

---

## Platform-Specific Considerations

### Windows

**Developer Mode Requirement:**

Windows users must enable Developer Mode in Claude Desktop to use MCP servers:

1. Open Claude Desktop
2. Click the hamburger menu (top left)
3. Select **Help**
4. Click **Enable Developer Mode**

**Path Resolution:**

When configuring the MCP client, use absolute paths if `uvx` is not in PATH:

```bash
# Find uvx location
where uvx
```

Example configuration with absolute path:
```json
{
  "command": "C:\\Users\\YourName\\.cargo\\bin\\uvx.exe",
  "args": ["minimax-coding-plan-mcp"]
}
```

**Sources:** [README.md:78-79]()

### macOS/Linux

**Shell Profile Updates:**

After installing `uv`, you may need to restart your shell or source your profile:

```bash
# Bash
source ~/.bashrc

# Zsh
source ~/.zshrc

# Or simply restart terminal
```

**Permission Issues:**

If encountering permission errors with setup scripts:

```bash
# Make scripts executable
chmod +x scripts/setup.sh
chmod +x scripts/dev.sh
chmod +x scripts/test.sh
```

### Path Resolution Issues

If MCP clients report `spawn uvx ENOENT`:

```bash
# Locate uvx absolute path
which uvx

# Example output: /usr/local/bin/uvx
```

Update MCP client configuration to use absolute path:
```json
{
  "command": "/usr/local/bin/uvx",
  "args": ["minimax-coding-plan-mcp"]
}
```

**Sources:** [README.md:120-126]()

---

## Package Entry Points

The package registers a command-line entry point for the MCP server:

```mermaid
graph LR
    Command["minimax-coding-plan-mcp<br/>(CLI command)"]
    EntryPoint["pyproject.toml<br/>[project.scripts]"]
    MainFunc["minimax_mcp.server:main"]
    
    subgraph ServerModule["minimax_mcp/server.py"]
        MainFunction["main() function"]
        LoadEnv["load_dotenv()"]
        ValidateConfig["Validate API credentials"]
        CreateMCP["Create FastMCP instance"]
        RegisterTools["Register tools"]
        RunServer["mcp.run()"]
    end
    
    Command --> EntryPoint
    EntryPoint --> MainFunc
    MainFunc --> MainFunction
    MainFunction --> LoadEnv
    LoadEnv --> ValidateConfig
    ValidateConfig --> CreateMCP
    CreateMCP --> RegisterTools
    RegisterTools --> RunServer
```

**Diagram: Entry Point Execution Flow**

The entry point is defined in [pyproject.toml:30-31]():

```toml
[project.scripts]
minimax-coding-plan-mcp = "minimax_mcp.server:main"
```

This maps the command `minimax-coding-plan-mcp` to the `main()` function in `minimax_mcp/server.py`.

**Sources:** [pyproject.toml:30-31](), [minimax_mcp/server.py]()

---

## Troubleshooting Common Installation Issues

### Issue: `uv: command not found`

**Cause:** `uv` package manager not installed or not in PATH.

**Solution:**
```bash
# Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# Add to PATH if needed (Unix/macOS)
export PATH="$HOME/.cargo/bin:$PATH"

# Verify
uv --version
```

### Issue: Python Version Mismatch

**Cause:** Python version <3.10 detected.

**Solution:**
```bash
# Check Python version
python --version

# Install Python 3.10+ if needed
# Use pyenv, conda, or system package manager
```

### Issue: Package Not Found on PyPI

**Cause:** Network issues or incorrect package name.

**Solution:**
```bash
# Verify package exists
uvx --help  # Should show usage

# Try explicit version
uvx minimax-coding-plan-mcp@latest

# Check network connectivity
curl -I https://pypi.org/simple/minimax-coding-plan-mcp/
```

### Issue: Permission Denied on Scripts

**Cause:** Script files not executable.

**Solution:**
```bash
# Make scripts executable
chmod +x scripts/*.sh

# Or run with bash explicitly
bash scripts/setup.sh
```

**Sources:** [README.md:120-126](), [scripts/setup.sh]()

---

## Next Steps

After successful installation:

1. **Configure API Credentials** - Set up `MINIMAX_API_KEY` and `MINIMAX_API_HOST` environment variables (see [Configuration](#2.2))
2. **Configure MCP Client** - Add server configuration to your MCP client (see [MCP Client Setup](#2.3))
3. **Verify Regional Setup** - Ensure API key and host match your region (see [Regional API Setup](#2.4))
4. **Test Tools** - Try the `web_search` and `understand_image` tools (see [Tools](#4))

**Sources:** [README.md:42-99]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README-CN.md](README-CN.md)
- [README.md](README.md)
- [minimax_mcp/const.py](minimax_mcp/const.py)

</details>



This page explains all configuration options for the minimax-coding-plan-mcp server, including environment variables, regional API settings, and resource mode configuration. Configuration is primarily done through environment variables that can be set via `.env` files or MCP client configuration files.

For information about configuring specific MCP clients (Claude Desktop, Cursor, etc.), see [MCP Client Setup](#2.3). For troubleshooting regional API key/host mismatches, see [Regional API Setup](#2.4).

---

## Environment Variables

The server is configured entirely through environment variables. These can be provided via a `.env` file during development or through the `env` section of MCP client configuration files during production use.

**Configuration Variables**

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `MINIMAX_API_KEY` | **Yes** | None | API authentication key obtained from MiniMax platform |
| `MINIMAX_API_HOST` | **Yes** | None | API endpoint URL (region-specific) |
| `MINIMAX_API_RESOURCE_MODE` | No | `url` | Image resource handling mode: `url` or `local` |
| `FASTMCP_LOG_LEVEL` | No | `INFO` | Logging verbosity for FastMCP framework |

### MINIMAX_API_KEY

The API key authenticates all requests to MiniMax backend services. This key is region-specific and must match the corresponding `MINIMAX_API_HOST`.

**How to obtain:**
- **Global region**: [https://www.minimax.io/platform/user-center/basic-information/interface-key](https://www.minimax.io/platform/user-center/basic-information/interface-key)
- **Mainland region**: [https://platform.minimaxi.com/user-center/basic-information/interface-key](https://platform.minimaxi.com/user-center/basic-information/interface-key)

The key is validated during server initialization in [minimax_mcp/server.py:147-152]().

### MINIMAX_API_HOST

The API endpoint URL for making backend requests. This value is region-specific and must match the region where `MINIMAX_API_KEY` was obtained.

**Valid values:**
- `https://api.minimax.io` - Global region endpoint
- `https://api.minimaxi.com` - Mainland China region endpoint

⚠️ **Critical**: Mismatching the API key region with the API host will result in authentication errors. See [Regional API Setup](#2.4) for details.

### MINIMAX_API_RESOURCE_MODE

Controls how the `understand_image` tool handles image resources when deployed in different environments.

**Valid values:**
- `url` (default): Images are passed as URLs directly to the API. Recommended for cloud deployments.
- `local`: Local file paths are read and base64-encoded before sending to API. Recommended for stdio transport mode.

The resource mode affects image processing logic in [minimax_mcp/utils.py:12-29]().

### FASTMCP_LOG_LEVEL

Controls logging verbosity for the FastMCP framework. Standard Python logging levels apply.

**Valid values:** `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`

This variable is read by the FastMCP framework itself, not directly by server code.

**Sources:** [.env.example:1-5](), [minimax_mcp/const.py:1-4](), [README.md:43-51]()

---

## Configuration Loading Flow

The following diagram shows how configuration flows from various sources into the server initialization process:

```mermaid
flowchart TB
    subgraph "Configuration Sources"
        EnvFile[".env file<br/>(development)"]
        MCPConfig["MCP Client Config<br/>(claude_desktop_config.json)"]
        DirectEnv["Direct Environment Variables"]
    end
    
    subgraph "Server Initialization"
        LoadDotenv["dotenv.load_dotenv()"]
        GetEnv["os.getenv()"]
        ReadVars["Read Configuration:<br/>ENV_MINIMAX_API_KEY<br/>ENV_MINIMAX_API_HOST<br/>ENV_FASTMCP_LOG_LEVEL"]
    end
    
    subgraph "Validation"
        CheckKey{"API Key exists?"}
        CheckHost{"API Host exists?"}
        ValidateFormat["Validate URL format"]
        CreateClient["MinimaxAPIClient(api_key, api_host)"]
    end
    
    subgraph "Errors"
        KeyError["ValueError:<br/>'MINIMAX_API_KEY not set'"]
        HostError["ValueError:<br/>'MINIMAX_API_HOST not set'"]
    end
    
    EnvFile --> LoadDotenv
    MCPConfig --> DirectEnv
    DirectEnv --> GetEnv
    LoadDotenv --> ReadVars
    GetEnv --> ReadVars
    
    ReadVars --> CheckKey
    CheckKey -->|"No"| KeyError
    CheckKey -->|"Yes"| CheckHost
    CheckHost -->|"No"| HostError
    CheckHost -->|"Yes"| ValidateFormat
    ValidateFormat --> CreateClient
    
    CreateClient --> ServerReady["FastMCP Server Ready"]
```

**Sources:** [minimax_mcp/server.py:147-159](), [minimax_mcp/const.py:1-4]()

---

## Configuration Methods

There are three primary methods for providing configuration to the server, depending on your deployment scenario:

### Method 1: .env File (Development)

Create a `.env` file in the project root for local development:

```bash
MINIMAX_API_KEY=your_api_key_here
MINIMAX_API_HOST=https://api.minimax.io
MINIMAX_API_RESOURCE_MODE=local
```

The `.env` file is loaded automatically via `dotenv.load_dotenv()` at [minimax_mcp/server.py:148]().

**Use case:** Local development and testing with `scripts/dev.sh`

### Method 2: MCP Client Configuration (Production)

Configure environment variables through your MCP client's configuration file. Example for Claude Desktop:

```json
{
  "mcpServers": {
    "MiniMax": {
      "command": "uvx",
      "args": ["minimax-coding-plan-mcp"],
      "env": {
        "MINIMAX_API_KEY": "your_api_key_here",
        "MINIMAX_API_HOST": "https://api.minimax.io"
      }
    }
  }
}
```

The MCP client injects these environment variables when spawning the server process.

**Use case:** Production deployment with Claude Desktop, Cursor, Windsurf, or other MCP clients

### Method 3: Direct Environment Variables

Export environment variables directly in your shell:

```bash
export MINIMAX_API_KEY=your_api_key_here
export MINIMAX_API_HOST=https://api.minimax.io
uvx minimax-coding-plan-mcp
```

**Use case:** Custom deployment scripts or containerized environments

**Sources:** [.env.example:1-5](), [README.md:54-73]()

---

## Regional Configuration Architecture

The MiniMax platform operates separate infrastructures for different regions. Configuration must respect these regional boundaries:

```mermaid
graph TB
    subgraph "Global Region"
        GlobalPlatform["Platform:<br/>minimax.io/platform"]
        GlobalKey["MINIMAX_API_KEY<br/>(Global credentials)"]
        GlobalHost["MINIMAX_API_HOST<br/>https://api.minimax.io"]
        GlobalBackend["Backend API<br/>api.minimax.io"]
    end
    
    subgraph "Mainland Region"
        MainlandPlatform["Platform:<br/>platform.minimaxi.com"]
        MainlandKey["MINIMAX_API_KEY<br/>(Mainland credentials)"]
        MainlandHost["MINIMAX_API_HOST<br/>https://api.minimaxi.com"]
        MainlandBackend["Backend API<br/>api.minimaxi.com"]
    end
    
    subgraph "Server Instance"
        ServerConfig["Server Configuration"]
        APIClient["MinimaxAPIClient"]
    end
    
    GlobalPlatform -->|"Issues"| GlobalKey
    GlobalKey --> ServerConfig
    GlobalHost --> ServerConfig
    ServerConfig --> APIClient
    APIClient -->|"Authenticated Requests"| GlobalBackend
    
    MainlandPlatform -->|"Issues"| MainlandKey
    MainlandKey --> ServerConfig
    MainlandHost --> ServerConfig
    APIClient -->|"Authenticated Requests"| MainlandBackend
    
    GlobalKey -.->|"Cross-region mismatch"| MainlandBackend
    MainlandKey -.->|"Cross-region mismatch"| GlobalBackend
    MainlandBackend -.->|"401 Unauthorized"| Error["MinimaxAuthError:<br/>'invalid api key'"]
    GlobalBackend -.->|"401 Unauthorized"| Error
```

**Regional Matching Requirements:**

| Region | API Key Source | MINIMAX_API_HOST |
|--------|----------------|------------------|
| Global | [minimax.io/platform](https://www.minimax.io/platform/user-center/basic-information/interface-key) | `https://api.minimax.io` |
| Mainland | [platform.minimaxi.com](https://platform.minimaxi.com/user-center/basic-information/interface-key) | `https://api.minimaxi.com` |

⚠️ **Common Error**: Using a Global API key with Mainland host (or vice versa) results in `invalid api key` authentication errors.

**Sources:** [README.md:45-51](), [README-CN.md:46-51]()

---

## Configuration Validation Process

The server validates configuration during initialization using a fail-fast approach:

```mermaid
sequenceDiagram
    participant Main as main()
    participant Env as Environment
    participant Const as const.py
    participant Validation as Validation Logic
    participant Client as MinimaxAPIClient
    participant FastMCP as FastMCP Instance
    
    Main->>Env: dotenv.load_dotenv()
    Main->>Const: ENV_MINIMAX_API_KEY
    Main->>Env: os.getenv(ENV_MINIMAX_API_KEY)
    
    alt API Key missing
        Env-->>Main: None
        Main->>Main: raise ValueError("MINIMAX_API_KEY not set")
    end
    
    Main->>Const: ENV_MINIMAX_API_HOST
    Main->>Env: os.getenv(ENV_MINIMAX_API_HOST)
    
    alt API Host missing
        Env-->>Main: None
        Main->>Main: raise ValueError("MINIMAX_API_HOST not set")
    end
    
    Env-->>Main: api_key, api_host
    Main->>Client: MinimaxAPIClient(api_key, api_host)
    Client-->>Main: client instance
    
    Main->>FastMCP: FastMCP("Minimax")
    FastMCP-->>Main: mcp instance
    
    Main->>Main: Register tools (web_search, understand_image)
    Main->>Main: Server ready
```

The validation code is located at [minimax_mcp/server.py:149-159]() and follows this sequence:

1. **Load dotenv** - Imports variables from `.env` file if present
2. **Read API key** - Retrieves `MINIMAX_API_KEY` from environment
3. **Validate API key** - Raises `ValueError` if not set
4. **Read API host** - Retrieves `MINIMAX_API_HOST` from environment
5. **Validate API host** - Raises `ValueError` if not set
6. **Initialize client** - Creates `MinimaxAPIClient` instance with credentials
7. **Initialize FastMCP** - Creates server instance and registers tools

If validation fails at any step, the server exits with a clear error message indicating the missing or invalid configuration.

**Sources:** [minimax_mcp/server.py:147-159](), [minimax_mcp/const.py:1-4]()

---

## Resource Mode Configuration

The `MINIMAX_API_RESOURCE_MODE` variable controls how the `understand_image` tool handles image resources:

**Resource Mode Decision Tree:**

```mermaid
flowchart TB
    ImageInput["understand_image(prompt, image_source)"]
    CheckMode{"MINIMAX_API_RESOURCE_MODE"}
    
    ImageInput --> CheckMode
    
    CheckMode -->|"'url' (default)"| URLMode["URL Mode"]
    CheckMode -->|"'local'"| LocalMode["Local Mode"]
    
    subgraph URLMode["URL Mode Behavior"]
        URLCheck{"Is image_source<br/>HTTP/HTTPS URL?"}
        URLPass["Pass URL directly to API"]
        URLFail["Return error: local files<br/>not supported in URL mode"]
    end
    
    subgraph LocalMode["Local Mode Behavior"]
        LocalCheck{"Is image_source<br/>local file path?"}
        LocalRead["Read file from disk<br/>Base64 encode"]
        LocalPass["Pass base64 string to API"]
        LocalURL["Pass URL directly<br/>(URLs still work)"]
    end
    
    URLMode --> URLCheck
    URLCheck -->|"Yes"| URLPass
    URLCheck -->|"No"| URLFail
    
    LocalMode --> LocalCheck
    LocalCheck -->|"Yes"| LocalRead
    LocalCheck -->|"No (URL)"| LocalURL
    LocalRead --> LocalPass
    
    URLPass --> APICall["POST /v1/coding_plan/vlm"]
    LocalPass --> APICall
    LocalURL --> APICall
```

**Deployment Recommendations:**

| Deployment Type | Recommended Mode | Reason |
|----------------|------------------|---------|
| stdio transport (local) | `local` | Can access local filesystem for file uploads |
| SSE transport (cloud) | `url` | Cannot reliably access local client files |
| Claude Desktop | `local` | Desktop client provides local file access |
| Cursor IDE | `local` | IDE provides local file access |

The resource mode affects the `process_image_url()` utility function at [minimax_mcp/utils.py:12-29]().

**Sources:** [.env.example:4-5](), [minimax_mcp/utils.py:12-29]()

---

## Configuration Examples by Use Case

### Local Development

```bash
# .env file
MINIMAX_API_KEY=sk_your_development_key
MINIMAX_API_HOST=https://api.minimax.io
MINIMAX_API_RESOURCE_MODE=local
FASTMCP_LOG_LEVEL=DEBUG
```

Run with: `./scripts/dev.sh`

### Claude Desktop (Global Region)

```json
{
  "mcpServers": {
    "MiniMax": {
      "command": "uvx",
      "args": ["minimax-coding-plan-mcp"],
      "env": {
        "MINIMAX_API_KEY": "sk_global_region_key",
        "MINIMAX_API_HOST": "https://api.minimax.io"
      }
    }
  }
}
```

### Cursor IDE (Mainland Region)

```json
{
  "mcpServers": {
    "MiniMax": {
      "command": "uvx",
      "args": ["minimax-coding-plan-mcp"],
      "env": {
        "MINIMAX_API_KEY": "sk_mainland_region_key",
        "MINIMAX_API_HOST": "https://api.minimaxi.com",
        "MINIMAX_API_RESOURCE_MODE": "local"
      }
    }
  }
}
```

### Cloud Deployment (SSE Transport)

```bash
export MINIMAX_API_KEY=sk_production_key
export MINIMAX_API_HOST=https://api.minimax.io
export MINIMAX_API_RESOURCE_MODE=url
export FASTMCP_LOG_LEVEL=WARNING

uvx minimax-coding-plan-mcp
```

**Sources:** [README.md:54-83](), [README-CN.md:54-83](), [.env.example:1-5]()

---

# Page: MCP Client Setup

# MCP Client Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-CN.md](README-CN.md)
- [README.md](README.md)
- [mcp_server_config_demo.json](mcp_server_config_demo.json)
- [minimax_mcp/__main__.py](minimax_mcp/__main__.py)

</details>



## Purpose and Scope

This document guides you through configuring MCP clients to connect to the `minimax-coding-plan-mcp` server. It covers the client-side configuration files, platform-specific setup instructions, and the configuration generator utility.

For server-side environment variables and API credentials, see [Configuration](#2.2). For critical information about regional API key/host matching, see [Regional API Setup](#2.4). For details on transport mechanisms, see [Transport Mechanisms](#8.1).

---

## Overview

MCP clients discover and launch the `minimax-coding-plan-mcp` server through JSON configuration files that specify the server command, arguments, and environment variables. Each client (Claude Desktop, Cursor, Windsurf, etc.) maintains its own configuration file in a platform-specific location.

**Sources:** [README.md:42-84](), [README-CN.md:43-85]()

---

## Configuration File Structure

### JSON Schema

All MCP clients use a standardized JSON configuration format with the following structure:

```json
{
  "mcpServers": {
    "<server-name>": {
      "command": "<executable>",
      "args": ["<arg1>", "<arg2>"],
      "env": {
        "<ENV_VAR>": "<value>"
      }
    }
  }
}
```

### Required Fields

| Field | Type | Description |
|-------|------|-------------|
| `command` | string | Executable to launch the server (typically `uvx`) |
| `args` | array | Command-line arguments passed to the executable |
| `env` | object | Environment variables injected into the server process |

### Standard Configuration

The canonical configuration for `minimax-coding-plan-mcp` follows this pattern:

```json
{
  "mcpServers": {
    "MiniMax": {
      "command": "uvx",
      "args": [
        "minimax-coding-plan-mcp"
      ],
      "env": {
        "MINIMAX_API_KEY": "your-api-key-here",
        "MINIMAX_API_HOST": "https://api.minimax.io"
      }
    }
  }
}
```

**Sources:** [mcp_server_config_demo.json:1-14](), [README.md:56-72]()

---

## MCP Client Configuration Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant ConfigFile as "claude_desktop_config.json"
    participant Client as "MCP Client<br/>(Claude/Cursor/etc)"
    participant UV as "uvx"
    participant Server as "minimax_mcp/server.py"
    
    User->>ConfigFile: "Edit configuration file"
    User->>Client: "Start MCP client"
    Client->>ConfigFile: "Read mcpServers configuration"
    ConfigFile-->>Client: "Return server config"
    Client->>Client: "Extract command, args, env"
    Client->>UV: "Spawn: uvx minimax-coding-plan-mcp"
    Note over Client,UV: "Inject env vars:<br/>MINIMAX_API_KEY<br/>MINIMAX_API_HOST"
    UV->>Server: "Execute server.py with environment"
    Server->>Server: "load_dotenv()"
    Server->>Server: "Validate API credentials"
    Server->>Server: "Initialize FastMCP instance"
    Server-->>Client: "MCP protocol handshake"
    Client-->>User: "Server ready, tools available"
```

**Diagram:** MCP Client Server Initialization Flow

This diagram shows how MCP clients read configuration files, spawn the server process using `uvx`, inject environment variables, and establish the MCP protocol connection.

**Sources:** [README.md:54-84](), [mcp_server_config_demo.json:1-14]()

---

## Client-Specific Setup Instructions

### Claude Desktop

#### Configuration File Location

| Platform | Path |
|----------|------|
| macOS | `~/Library/Application Support/Claude/claude_desktop_config.json` |
| Windows | `%APPDATA%\Claude\claude_desktop_config.json` |
| Linux | `~/.config/Claude/claude_desktop_config.json` |

#### Setup Steps

1. Navigate to `Claude > Settings > Developer > Edit Config`
2. Add or modify `claude_desktop_config.json` with the following content:

```json
{
  "mcpServers": {
    "MiniMax": {
      "command": "uvx",
      "args": [
        "minimax-coding-plan-mcp",
        "-y"
      ],
      "env": {
        "MINIMAX_API_KEY": "insert-your-api-key-here",
        "MINIMAX_API_HOST": "https://api.minimax.io"
      }
    }
  }
}
```

3. Restart Claude Desktop
4. Verify the server appears in the MCP tools menu

#### Windows Developer Mode

On Windows, you must enable Developer Mode:
- Click `Help` in the hamburger menu (top left)
- Select `Enable Developer Mode`

**Sources:** [README.md:53-79](), [README-CN.md:54-80](), [minimax_mcp/__main__.py:11-26]()

---

### Cursor

#### Configuration Location

Navigate to: `Cursor → Preferences → Cursor Settings → MCP → Add new global MCP Server`

#### Setup Steps

1. Open Cursor Settings
2. Navigate to the MCP section
3. Click "Add new global MCP Server"
4. Paste the same JSON configuration used for Claude Desktop:

```json
{
  "command": "uvx",
  "args": [
    "minimax-coding-plan-mcp"
  ],
  "env": {
    "MINIMAX_API_KEY": "your-api-key-here",
    "MINIMAX_API_HOST": "https://api.minimax.io"
  }
}
```

5. Save the configuration
6. Restart Cursor

**Sources:** [README.md:82-83](), [README-CN.md:83-84]()

---

### Windsurf

Windsurf uses a similar MCP configuration mechanism to Cursor. The configuration format remains the same:

```json
{
  "mcpServers": {
    "MiniMax": {
      "command": "uvx",
      "args": [
        "minimax-coding-plan-mcp"
      ],
      "env": {
        "MINIMAX_API_KEY": "your-api-key-here",
        "MINIMAX_API_HOST": "https://api.minimax.io"
      }
    }
  }
}
```

Refer to Windsurf's documentation for the exact configuration file location on your platform.

**Sources:** [README.md:35-36]()

---

### OpenAI Agents

OpenAI Agents supports MCP protocol integration. Configure the server using the standard format in your OpenAI Agents configuration file:

```json
{
  "mcpServers": {
    "MiniMax": {
      "command": "uvx",
      "args": [
        "minimax-coding-plan-mcp"
      ],
      "env": {
        "MINIMAX_API_KEY": "your-api-key-here",
        "MINIMAX_API_HOST": "https://api.minimax.io"
      }
    }
  }
}
```

Consult the OpenAI Agents documentation for platform-specific configuration paths.

**Sources:** [README.md:35-36]()

---

## Configuration Generator Tool

The repository includes a configuration generator utility at [minimax_mcp/__main__.py]() that automatically creates client configuration files.

### Usage

#### Generate Config for Claude Desktop

```bash
python -m minimax_mcp
```

This command:
1. Reads `MINIMAX_API_KEY` from environment variables or `.env` file
2. Detects the platform-specific Claude config directory
3. Writes `claude_desktop_config.json` to the appropriate location

#### Print Config to Console

```bash
python -m minimax_mcp --print
```

#### Specify API Key Directly

```bash
python -m minimax_mcp --api-key sk-your-key-here
```

#### Custom Config Path

```bash
python -m minimax_mcp --config-path /path/to/claude/config
```

### Implementation Details

The generator implements platform detection logic:

```mermaid
flowchart TD
    Start["minimax_mcp.__main__"]
    LoadEnv["load_dotenv()"]
    ParseArgs["Parse command-line args"]
    DetectPlatform{"Detect Platform"}
    
    Windows["Windows:<br/>%APPDATA%/Claude"]
    MacOS["macOS:<br/>~/Library/Application Support/Claude"]
    Linux["Linux:<br/>~/.config/Claude"]
    
    CheckPath{"Path exists?"}
    GenerateConfig["generate_config()"]
    ReadAPIKey{"API Key<br/>source?"}
    
    ArgKey["Use --api-key"]
    EnvKey["Use MINIMAX_API_KEY"]
    
    BuildConfig["Build mcpServers JSON"]
    
    PrintMode{"--print flag?"}
    Print["Print to stdout"]
    Write["Write to<br/>claude_desktop_config.json"]
    
    Start --> LoadEnv
    LoadEnv --> ParseArgs
    ParseArgs --> ReadAPIKey
    ReadAPIKey -->|"--api-key"| ArgKey
    ReadAPIKey -->|"env var"| EnvKey
    ArgKey --> BuildConfig
    EnvKey --> BuildConfig
    
    BuildConfig --> PrintMode
    PrintMode -->|"yes"| Print
    PrintMode -->|"no"| DetectPlatform
    
    DetectPlatform -->|"win32"| Windows
    DetectPlatform -->|"darwin"| MacOS
    DetectPlatform -->|"linux"| Linux
    
    Windows --> CheckPath
    MacOS --> CheckPath
    Linux --> CheckPath
    
    CheckPath -->|"yes"| Write
    CheckPath -->|"no"| Error["Exit with error"]
```

**Diagram:** Configuration Generator Flow

**Sources:** [minimax_mcp/__main__.py:1-100]()

---

## Configuration Anatomy

```mermaid
graph TB
    Config["claude_desktop_config.json"]
    
    subgraph "Root Object"
        MCPServers["mcpServers"]
    end
    
    subgraph "Server Definition"
        ServerName["'MiniMax'<br/>(server identifier)"]
        Command["command: 'uvx'"]
        Args["args: ['minimax-coding-plan-mcp']"]
        Env["env: {...}"]
    end
    
    subgraph "Environment Variables"
        APIKey["MINIMAX_API_KEY"]
        APIHost["MINIMAX_API_HOST"]
    end
    
    subgraph "Process Execution"
        UVX["uvx executable"]
        Package["minimax-coding-plan-mcp<br/>(PyPI package)"]
        ServerPy["minimax_mcp/server.py"]
    end
    
    Config --> MCPServers
    MCPServers --> ServerName
    ServerName --> Command
    ServerName --> Args
    ServerName --> Env
    
    Env --> APIKey
    Env --> APIHost
    
    Command --> UVX
    Args --> Package
    UVX --> Package
    Package --> ServerPy
    
    APIKey -.->|"injected into"| ServerPy
    APIHost -.->|"injected into"| ServerPy
```

**Diagram:** MCP Configuration Structure Breakdown

This diagram maps the JSON configuration structure to the actual process execution, showing how `command` and `args` spawn the server process while `env` variables are injected.

**Sources:** [mcp_server_config_demo.json:1-14](), [minimax_mcp/__main__.py:47-61]()

---

## Command Variations

### Using Direct Python Path

If `uvx` is not in your PATH or you encounter `spawn uvx ENOENT` errors, use the absolute path:

```json
{
  "command": "/usr/local/bin/uvx",
  "args": ["minimax-coding-plan-mcp"]
}
```

Find your `uvx` path:
```bash
which uvx
```

### Using uv run

Alternative execution method using `uv run`:

```json
{
  "command": "uv",
  "args": ["run", "minimax-coding-plan-mcp"]
}
```

### Additional Arguments

The `-y` flag auto-confirms package installation:

```json
{
  "args": [
    "minimax-coding-plan-mcp",
    "-y"
  ]
}
```

**Sources:** [README.md:120-126](), [README-CN.md:121-127]()

---

## Multi-Client Architecture

```mermaid
graph TB
    subgraph "MCP Clients"
        Claude["Claude Desktop<br/>~/.../Claude/claude_desktop_config.json"]
        Cursor["Cursor IDE<br/>MCP Settings"]
        Windsurf["Windsurf<br/>MCP Config"]
        OpenAI["OpenAI Agents<br/>MCP Config"]
    end
    
    subgraph "Configuration Layer"
        ClaudeConfig["command: uvx<br/>args: [minimax-coding-plan-mcp]<br/>env: {MINIMAX_API_KEY, ...}"]
        CursorConfig["command: uvx<br/>args: [minimax-coding-plan-mcp]<br/>env: {MINIMAX_API_KEY, ...}"]
        WindsurfConfig["command: uvx<br/>args: [minimax-coding-plan-mcp]<br/>env: {MINIMAX_API_KEY, ...}"]
        OpenAIConfig["command: uvx<br/>args: [minimax-coding-plan-mcp]<br/>env: {MINIMAX_API_KEY, ...}"]
    end
    
    subgraph "Server Instances"
        ServerA["MCP Server Instance A"]
        ServerB["MCP Server Instance B"]
        ServerC["MCP Server Instance C"]
        ServerD["MCP Server Instance D"]
    end
    
    subgraph "Shared Resources"
        PyPI["PyPI<br/>minimax-coding-plan-mcp"]
        MinimaxAPI["Minimax API<br/>api.minimax.io"]
    end
    
    Claude --> ClaudeConfig
    Cursor --> CursorConfig
    Windsurf --> WindsurfConfig
    OpenAI --> OpenAIConfig
    
    ClaudeConfig --> ServerA
    CursorConfig --> ServerB
    WindsurfConfig --> ServerC
    OpenAIConfig --> ServerD
    
    ServerA --> PyPI
    ServerB --> PyPI
    ServerC --> PyPI
    ServerD --> PyPI
    
    ServerA --> MinimaxAPI
    ServerB --> MinimaxAPI
    ServerC --> MinimaxAPI
    ServerD --> MinimaxAPI
```

**Diagram:** Multiple MCP Clients Connecting to Independent Server Instances

Each MCP client spawns its own isolated server process. All instances share the same package from PyPI and connect to the same Minimax API endpoints using provided credentials.

**Sources:** [README.md:35-84](), [README-CN.md:36-85]()

---

## Environment Variable Injection

### Priority and Sources

Environment variables are injected by the MCP client into the server process. The server reads them in the following order:

1. **Client-injected env** (from `claude_desktop_config.json`)
2. **System environment variables** (if not overridden)
3. **`.env` file** (loaded via `python-dotenv`, if present)

### Required Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `MINIMAX_API_KEY` | Yes | Authentication credential from Minimax platform |
| `MINIMAX_API_HOST` | Yes | API endpoint (`https://api.minimax.io` or `https://api.minimaxi.com`) |

### Optional Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `MINIMAX_API_RESOURCE_MODE` | `url` | Image handling mode (`url` or `local`). See [Resource Mode Configuration](#8.2) |

**Sources:** [README.md:65-68](), [README-CN.md:66-69]()

---

## Troubleshooting

### spawn uvx ENOENT

**Problem:** Client cannot find the `uvx` executable.

**Solution:**
1. Verify `uvx` is installed: `which uvx`
2. Use absolute path in configuration:
   ```json
   {
     "command": "/usr/local/bin/uvx"
   }
   ```

**Sources:** [README.md:120-126](), [README-CN.md:121-127]()

---

### Invalid API Key Error

**Problem:** Server fails authentication with `MinimaxAuthError: invalid api key`.

**Solution:**
- Ensure `MINIMAX_API_KEY` and `MINIMAX_API_HOST` are regionally matched
- See [Regional API Setup](#2.4) for detailed troubleshooting

**Sources:** [README.md:74-76](), [README-CN.md:75-77]()

---

### Server Not Appearing in Client

**Problem:** MCP server doesn't appear in the client's tools menu.

**Checklist:**
1. Verify JSON syntax is valid (use a JSON validator)
2. Restart the MCP client application
3. Check client logs for startup errors
4. Ensure `MINIMAX_API_KEY` is set in the `env` object
5. Verify `uvx` can execute: `uvx --version`

**Sources:** [README.md:53-84]()

---

### Configuration Generator Errors

**Problem:** `python -m minimax_mcp` fails to find config path.

**Solution:**
Use the `--config-path` argument to specify the directory manually:

```bash
python -m minimax_mcp --config-path /path/to/Claude
```

The path should point to the directory containing `claude_desktop_config.json`, not the file itself.

**Sources:** [minimax_mcp/__main__.py:89-94]()

---

## Next Steps

After completing client setup:
- Verify regional API configuration: [Regional API Setup](#2.4)
- Understand available tools: [Tools](#4)
- Learn about transport mechanisms: [Transport Mechanisms](#8.1)

**Sources:** [README.md:42-84](), [README-CN.md:43-85]()

---

# Page: Regional API Setup

# Regional API Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README-CN.md](README-CN.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides critical information about MiniMax's regional API infrastructure and the mandatory configuration requirements for authentication. MiniMax operates separate backend systems for Global (International) and Mainland China regions, each with distinct credential platforms and API endpoints. **Mismatched API keys and hosts are the most common source of authentication failures.**

For general configuration of environment variables, see [Configuration](#2.2). For MCP client-specific setup instructions, see [MCP Client Setup](#2.3). For details on authentication error types, see [Exception Types](#5.1).

**Sources:** [README.md:45-50](), [README-CN.md:46-51]()

---

## Regional Infrastructure Overview

MiniMax maintains two completely separate infrastructures that do not share credentials or endpoints. This architectural decision requires users to ensure regional alignment between their API key source and the API host they configure.

```mermaid
graph TB
    subgraph GlobalRegion["Global Region Infrastructure"]
        GlobalPlatform["minimax.io/platform<br/>User Center"]
        GlobalHost["api.minimax.io<br/>API Endpoint"]
        GlobalKey["MINIMAX_API_KEY<br/>Global Key Format"]
    end
    
    subgraph MainlandRegion["Mainland Region Infrastructure"]
        MainlandPlatform["platform.minimaxi.com<br/>User Center"]
        MainlandHost["api.minimaxi.com<br/>API Endpoint"]
        MainlandKey["MINIMAX_API_KEY<br/>Mainland Key Format"]
    end
    
    subgraph ConfigLayer["Environment Configuration"]
        EnvFile[".env or ENV Variables"]
        APIKeyVar["MINIMAX_API_KEY"]
        APIHostVar["MINIMAX_API_HOST"]
    end
    
    subgraph ServerInit["Server Initialization"]
        ServerPy["minimax_mcp/server.py<br/>main() function"]
        Validation["Credential Validation"]
    end
    
    GlobalPlatform -.->|"issues"| GlobalKey
    MainlandPlatform -.->|"issues"| MainlandKey
    
    GlobalKey --> APIKeyVar
    MainlandKey --> APIKeyVar
    
    GlobalHost --> APIHostVar
    MainlandHost --> APIHostVar
    
    APIKeyVar --> EnvFile
    APIHostVar --> EnvFile
    
    EnvFile --> ServerPy
    ServerPy --> Validation
    
    Validation -->|"Global config"| GlobalHost
    Validation -->|"Mainland config"| MainlandHost
    
    Validation -.->|"Cross-region mismatch"| AuthError["MinimaxAuthError<br/>invalid api key"]
    
    style AuthError fill:#fee
    style GlobalRegion fill:#f9f9f9
    style MainlandRegion fill:#f9f9f9
```

**Sources:** [README.md:43-50](), [README-CN.md:44-51](), [.env.example:1-3]()

---

## Regional Configuration Requirements

The following table summarizes the exact configuration values required for each region. Both values **must** be obtained from and match the same region.

| Configuration | Global Region | Mainland Region |
|---------------|---------------|-----------------|
| **Platform URL** | [minimax.io/platform](https://www.minimax.io/platform/user-center/basic-information/interface-key) | [platform.minimaxi.com](https://platform.minimaxi.com/user-center/basic-information/interface-key) |
| **MINIMAX_API_KEY** | Obtain from Global platform user center | Obtain from Mainland platform user center |
| **MINIMAX_API_HOST** | `https://api.minimax.io` | `https://api.minimaxi.com` |
| **Domain Suffix** | `.io` | `.com` or `.minimaxi.com` |

⚠️ **Critical:** The API key obtained from one region will **only** authenticate with that region's API host. Cross-regional configuration will always fail with an authentication error.

**Sources:** [README.md:47-50](), [README-CN.md:48-51](), [.env.example:1-3]()

---

## Configuration Setup by Region

### Global Region Setup

For users accessing MiniMax services internationally:

1. **Obtain API Key:**
   - Navigate to [minimax.io/platform/user-center/basic-information/interface-key](https://www.minimax.io/platform/user-center/basic-information/interface-key)
   - Generate or copy your API key from the interface

2. **Configure Environment Variables:**
   ```bash
   MINIMAX_API_KEY=<your-global-api-key>
   MINIMAX_API_HOST=https://api.minimax.io
   ```

3. **Verify Domain Consistency:**
   - Platform domain: `*.minimax.io`
   - API host domain: `api.minimax.io`
   - Both use `.io` suffix

**Sources:** [README.md:43-50](), [.env.example:1-3]()

### Mainland Region Setup

For users accessing MiniMax services from Mainland China:

1. **Obtain API Key:**
   - Navigate to [platform.minimaxi.com/user-center/basic-information/interface-key](https://platform.minimaxi.com/user-center/basic-information/interface-key)
   - Generate or copy your API key from the interface

2. **Configure Environment Variables:**
   ```bash
   MINIMAX_API_KEY=<your-mainland-api-key>
   MINIMAX_API_HOST=https://api.minimaxi.com
   ```

3. **Verify Domain Consistency:**
   - Platform domain: `*.minimaxi.com`
   - API host domain: `api.minimaxi.com`
   - Both use `.com` or `.minimaxi.com` suffix

**Sources:** [README-CN.md:44-51](), [.env.example:1-3]()

---

## Authentication Flow and Validation

The server validates regional configuration during initialization before accepting any requests. This diagram shows how credentials flow through the system and where validation occurs.

```mermaid
sequenceDiagram
    participant User as "User/Developer"
    participant EnvFile as ".env File"
    participant ServerMain as "server.py:main()"
    participant DotEnv as "dotenv.load_dotenv()"
    participant Validation as "Credential Validation"
    participant APIClient as "MinimaxAPIClient"
    participant Backend as "Regional API Backend"
    
    User->>EnvFile: 1. Configure MINIMAX_API_KEY<br/>and MINIMAX_API_HOST
    
    User->>ServerMain: 2. Start MCP server
    ServerMain->>DotEnv: 3. Load environment
    DotEnv->>ServerMain: 4. Return env vars
    
    ServerMain->>Validation: 5. Check API_KEY exists
    
    alt API Key Missing
        Validation-->>ServerMain: ValueError
        ServerMain-->>User: Exit: "MINIMAX_API_KEY required"
    end
    
    Validation->>ServerMain: 6. Key exists, continue
    
    ServerMain->>APIClient: 7. Initialize with<br/>api_key, api_host
    
    APIClient->>APIClient: 8. Build auth headers<br/>Authorization: Bearer
    
    User->>ServerMain: 9. Invoke tool (web_search/understand_image)
    ServerMain->>APIClient: 10. Make API request
    APIClient->>Backend: 11. POST with headers
    
    alt Correct Regional Match
        Backend-->>APIClient: 200 OK + response data
        APIClient-->>ServerMain: Return data
        ServerMain-->>User: Tool response
    end
    
    alt Regional Mismatch
        Backend-->>APIClient: 401 Unauthorized<br/>"invalid api key"
        APIClient-->>ServerMain: MinimaxAuthError
        ServerMain-->>User: Error: "API Error: invalid api key"
    end
```

**Sources:** [minimax_mcp/server.py:1-100](), [README.md:74-76](), [README-CN.md:75-77]()

---

## Common Authentication Errors

### Error: "invalid api key"

This is the most common error and occurs when there is a regional mismatch between the API key and API host.

**Error Message Examples:**
```
API Error: invalid api key
MinimaxAuthError: Authentication failed - invalid api key
```

**Root Causes:**

| Configuration | API Key From | API Host Set To | Result |
|---------------|-------------|-----------------|---------|
| ❌ **Incorrect** | Global (`minimax.io`) | Mainland (`api.minimaxi.com`) | Authentication fails |
| ❌ **Incorrect** | Mainland (`minimaxi.com`) | Global (`api.minimax.io`) | Authentication fails |
| ✅ **Correct** | Global (`minimax.io`) | Global (`api.minimax.io`) | Authentication succeeds |
| ✅ **Correct** | Mainland (`minimaxi.com`) | Mainland (`api.minimaxi.com`) | Authentication succeeds |

**Sources:** [README.md:74-76, 112-118](), [README-CN.md:75-77, 114-119]()

---

## Troubleshooting Steps

### Step 1: Verify API Key Source

Identify which platform issued your API key by checking the URL where you obtained it:

```bash
# Check your browser history or platform URL
# Global: https://www.minimax.io/platform/...
# Mainland: https://platform.minimaxi.com/...
```

### Step 2: Verify Current Configuration

Check your current environment variable configuration:

```bash
# View current settings
echo $MINIMAX_API_KEY
echo $MINIMAX_API_HOST

# Or check .env file
cat .env
```

### Step 3: Verify Domain Alignment

Confirm that both the API key source and API host use the same regional domain:

```bash
# Global region - both should use .io
MINIMAX_API_HOST=https://api.minimax.io  # ✅ Correct for global keys

# Mainland region - both should use .com/.minimaxi.com
MINIMAX_API_HOST=https://api.minimaxi.com  # ✅ Correct for mainland keys
```

### Step 4: Correct Regional Mismatch

If you identify a mismatch, you have two options:

**Option A: Change API Host to Match Key**
```bash
# If key is from minimax.io
MINIMAX_API_HOST=https://api.minimax.io

# If key is from minimaxi.com
MINIMAX_API_HOST=https://api.minimaxi.com
```

**Option B: Obtain New Key from Matching Region**
- Visit the platform corresponding to your desired API host
- Generate a new API key
- Update `MINIMAX_API_KEY` environment variable

**Sources:** [README.md:112-118](), [README-CN.md:114-119](), [.env.example:1-3]()

---

## Configuration Validation Script

The server performs validation at startup through the `main()` function. Here is the validation flow:

```mermaid
flowchart TD
    Start["Server Startup"]
    LoadEnv["dotenv.load_dotenv()<br/>Load .env file"]
    GetKey["os.getenv('MINIMAX_API_KEY')"]
    CheckKey{"API Key<br/>exists?"}
    GetHost["os.getenv('MINIMAX_API_HOST')<br/>Default: 'https://api.minimax.chat'"]
    CreateClient["MinimaxAPIClient(api_key, api_host)"]
    InitFastMCP["Initialize FastMCP instance"]
    RegisterTools["Register tools:<br/>web_search, understand_image"]
    RunServer["mcp.run() - Server ready"]
    RaiseError["raise ValueError:<br/>'MINIMAX_API_KEY is required'"]
    
    Start --> LoadEnv
    LoadEnv --> GetKey
    GetKey --> CheckKey
    CheckKey -->|"No"| RaiseError
    CheckKey -->|"Yes"| GetHost
    GetHost --> CreateClient
    CreateClient --> InitFastMCP
    InitFastMCP --> RegisterTools
    RegisterTools --> RunServer
    
    style RaiseError fill:#fee
    style RunServer fill:#efe
```

**Key Validation Points:**
1. `MINIMAX_API_KEY` is **mandatory** - server will not start without it
2. `MINIMAX_API_HOST` is **optional** - defaults to `https://api.minimax.chat` if not set
3. No automatic detection of regional mismatch occurs - errors surface during first API call
4. The `MinimaxAPIClient` class in [minimax_mcp/client.py]() handles authentication headers

**Sources:** [minimax_mcp/server.py:1-50](), [.env.example:1-3]()

---

## Regional Configuration in MCP Clients

When configuring MCP clients (Claude Desktop, Cursor, etc.), ensure the `env` section contains the correct regional pairing:

### Claude Desktop Configuration Example

**Global Region:**
```json
{
  "mcpServers": {
    "MiniMax": {
      "command": "uvx",
      "args": ["minimax-coding-plan-mcp"],
      "env": {
        "MINIMAX_API_KEY": "your-global-api-key-from-minimax.io",
        "MINIMAX_API_HOST": "https://api.minimax.io"
      }
    }
  }
}
```

**Mainland Region:**
```json
{
  "mcpServers": {
    "MiniMax": {
      "command": "uvx",
      "args": ["minimax-coding-plan-mcp"],
      "env": {
        "MINIMAX_API_KEY": "your-mainland-api-key-from-minimaxi.com",
        "MINIMAX_API_HOST": "https://api.minimaxi.com"
      }
    }
  }
}
```

**Sources:** [README.md:54-72](), [README-CN.md:55-72]()

---

## Related Configuration

- **MINIMAX_API_RESOURCE_MODE**: While not region-specific, this variable affects how image resources are handled. See [Resource Mode Configuration](#8.2) for details.
- **Pre-configured Defaults**: The `.env.example` file uses `https://api.minimax.chat` as a default, which may need to be changed based on your region.

**Sources:** [.env.example:4-5]()

---

## Summary Checklist

Before starting the MCP server, verify:

- [ ] API key obtained from correct regional platform
- [ ] `MINIMAX_API_HOST` matches the region of your API key
- [ ] Both key and host use same domain suffix (`.io` or `.com`/`.minimaxi.com`)
- [ ] Environment variables set in `.env` file or MCP client configuration
- [ ] No typos in `MINIMAX_API_HOST` URL (common: missing `https://` or wrong domain)

**Sources:** [README.md:43-77](), [README-CN.md:44-78]()

---

# Page: Core Server Architecture

# Core Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minimax_mcp/__init__.py](minimax_mcp/__init__.py)
- [minimax_mcp/server.py](minimax_mcp/server.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of the `minimax-coding-plan-mcp` server's internal architecture, component organization, and execution model. It explains how the server integrates the FastMCP framework, manages API communication, and orchestrates tool execution flows.

For detailed information about specific aspects:
- Server startup sequence and environment configuration: see [Server Initialization](#3.1)
- FastMCP framework integration details: see [FastMCP Integration](#3.2)
- API client implementation and HTTP communication: see [API Client](#3.3)
- Tool-specific implementation details: see [Tools](#4)

## Architecture Overview

The server follows a layered architecture pattern with clear separation of concerns:

**Component Hierarchy Diagram**

```mermaid
graph TB
    subgraph "Entry Point Layer"
        main["main()<br/>[server.py:172-175]"]
        moduleInit["Module-level Initialization<br/>[server.py:27-38]"]
    end
    
    subgraph "Framework Layer"
        mcpInstance["FastMCP('Minimax')<br/>[server.py:37]"]
        toolRegistry["Tool Registry<br/>@mcp.tool decorators"]
    end
    
    subgraph "Tool Implementation Layer"
        webSearchTool["web_search()<br/>[server.py:76-101]"]
        understandImageTool["understand_image()<br/>[server.py:131-169]"]
    end
    
    subgraph "Business Logic Layer"
        payloadBuilder["Payload Construction"]
        imageProcessor["process_image_url()<br/>[utils.py]"]
    end
    
    subgraph "API Communication Layer"
        apiClient["MinimaxAPIClient<br/>[server.py:38]"]
        httpSession["requests.Session<br/>[client.py]"]
    end
    
    subgraph "External Services"
        searchAPI["/v1/coding_plan/search"]
        vlmAPI["/v1/coding_plan/vlm"]
    end
    
    main --> mcpInstance
    moduleInit --> mcpInstance
    moduleInit --> apiClient
    
    mcpInstance --> toolRegistry
    toolRegistry --> webSearchTool
    toolRegistry --> understandImageTool
    
    webSearchTool --> payloadBuilder
    understandImageTool --> imageProcessor
    understandImageTool --> payloadBuilder
    
    payloadBuilder --> apiClient
    imageProcessor --> understandImageTool
    
    apiClient --> httpSession
    httpSession --> searchAPI
    httpSession --> vlmAPI
```

**Sources:** [minimax_mcp/server.py:1-180]()

## Component Responsibilities

### Module-Level Components

The server initializes critical components at module load time, before any tool execution:

| Component | Code Location | Responsibility |
|-----------|---------------|----------------|
| `load_dotenv()` | [server.py:27]() | Loads environment variables from `.env` file |
| `api_key` | [server.py:28]() | Extracts `MINIMAX_API_KEY` from environment |
| `api_host` | [server.py:29]() | Extracts `MINIMAX_API_HOST` from environment |
| `fastmcp_log_level` | [server.py:30]() | Configures FastMCP logging verbosity |
| `mcp` | [server.py:37]() | FastMCP server instance named "Minimax" |
| `api_client` | [server.py:38]() | Shared `MinimaxAPIClient` for all API calls |

The module performs validation at initialization [server.py:32-35](), raising `ValueError` if required credentials are missing. This fail-fast approach prevents runtime errors during tool execution.

**Sources:** [minimax_mcp/server.py:27-38]()

### Tool Registration Architecture

Tools are registered using the `@mcp.tool` decorator pattern:

```mermaid
graph LR
    decorator["@mcp.tool(description=...)"]
    function["Tool Function"]
    registry["FastMCP Tool Registry"]
    
    decorator --> function
    function --> registry
    
    registry --> clientAccess["Exposed to MCP Clients"]
```

Each tool function receives typed parameters and returns `TextContent` objects [server.py:78, 134](). The decorator automatically handles:
- Parameter validation and type conversion
- MCP protocol serialization
- Tool metadata exposure to clients

**Sources:** [minimax_mcp/server.py:40-75, 104-129]()

## Initialization Flow

**Module Load Sequence Diagram**

```mermaid
sequenceDiagram
    participant Python
    participant Module as server.py
    participant dotenv
    participant FastMCP
    participant APIClient as MinimaxAPIClient
    
    Python->>Module: Import module
    Module->>dotenv: load_dotenv()
    dotenv-->>Module: Environment loaded
    
    Module->>Module: Read MINIMAX_API_KEY
    Module->>Module: Read MINIMAX_API_HOST
    Module->>Module: Read FASTMCP_LOG_LEVEL
    
    alt Missing api_key
        Module->>Module: raise ValueError
    end
    
    alt Missing api_host
        Module->>Module: raise ValueError
    end
    
    Module->>FastMCP: FastMCP("Minimax", log_level)
    FastMCP-->>Module: mcp instance
    
    Module->>APIClient: MinimaxAPIClient(api_key, api_host)
    APIClient-->>Module: api_client instance
    
    Module->>Module: Register @mcp.tool decorators
    
    Note over Module: Module ready for main()
```

The initialization flow is synchronous and blocking—if any validation fails, the module raises an exception before tools can be registered. This ensures the server never enters an inconsistent state.

When `main()` is called [server.py:172-175](), it delegates directly to `mcp.run()` [server.py:175](), which starts the FastMCP event loop and handles MCP protocol communication.

**Sources:** [minimax_mcp/server.py:27-38, 172-175]()

## Request-Response Lifecycle

**Tool Execution Flow Diagram**

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant FastMCP as FastMCP Instance
    participant Tool as Tool Function
    participant Logic as Business Logic
    participant APIClient as MinimaxAPIClient
    participant API as Minimax API
    
    Client->>FastMCP: Tool invocation request
    FastMCP->>FastMCP: Deserialize parameters
    FastMCP->>Tool: Call tool function(params)
    
    Tool->>Tool: Validate inputs
    
    alt Validation fails
        Tool->>Tool: raise MinimaxRequestError
        Tool->>FastMCP: return TextContent(error)
        FastMCP->>Client: Error response
    end
    
    Tool->>Logic: Process inputs
    Logic-->>Tool: Processed data
    
    Tool->>APIClient: post(endpoint, json=payload)
    APIClient->>API: HTTP POST request
    
    alt API error
        API-->>APIClient: Error response
        APIClient->>APIClient: raise MinimaxAPIError
        APIClient-->>Tool: Exception
        Tool->>FastMCP: return TextContent(error)
        FastMCP->>Client: Error response
    end
    
    API-->>APIClient: Success response
    APIClient-->>Tool: response_data dict
    
    Tool->>Tool: Extract/serialize response
    Tool->>FastMCP: return TextContent(result)
    FastMCP->>Client: Success response
```

### Response Processing Patterns

The two tools implement different response processing strategies:

| Tool | API Endpoint | Response Processing | Return Format |
|------|-------------|---------------------|---------------|
| `web_search` | `/v1/coding_plan/search` | Full JSON serialization via `json.dumps()` [server.py:92-95]() | Complete API response as JSON string |
| `understand_image` | `/v1/coding_plan/vlm` | Content extraction via `response_data.get("content")` [server.py:154]() | Extracted text analysis only |

This difference reflects the distinct use cases: `web_search` clients need structured data for parsing, while `understand_image` clients need natural language text.

**Sources:** [minimax_mcp/server.py:76-101, 131-169]()

## Error Handling Architecture

**Exception Flow Diagram**

```mermaid
graph TB
    toolExecution["Tool Execution"]
    
    validationCheck{"Input Validation"}
    reqError["raise MinimaxRequestError"]
    
    apiCall["api_client.post()"]
    apiCheck{"API Success?"}
    apiError["raise MinimaxAPIError"]
    
    processing["Response Processing"]
    successReturn["return TextContent(result)"]
    
    catchBlock["except MinimaxAPIError"]
    errorReturn["return TextContent(error_msg)"]
    
    toolExecution --> validationCheck
    validationCheck -->|Invalid| reqError
    validationCheck -->|Valid| apiCall
    reqError --> catchBlock
    
    apiCall --> apiCheck
    apiCheck -->|Error| apiError
    apiCheck -->|Success| processing
    apiError --> catchBlock
    
    processing --> successReturn
    catchBlock --> errorReturn
```

### Exception Handling Strategy

Both tools implement try-except blocks that catch `MinimaxAPIError` exceptions [server.py:97-101, 165-169](). The error handling follows a consistent pattern:

1. **Early validation**: Check required parameters before API calls [server.py:80-81, 136-139]()
2. **Raise descriptive errors**: Use `MinimaxRequestError` for client-side validation failures
3. **Catch API errors**: Handle `MinimaxAPIError` from `api_client.post()`
4. **Convert to TextContent**: Always return `TextContent` objects, even for errors

This ensures the MCP protocol contract is maintained—tools never throw exceptions to clients, always returning serializable `TextContent` responses.

**Error Message Format:**
- Success: Tool-specific formatted data
- Request validation failure: `"<Field> is required"` [server.py:81, 137, 139]()
- API failure: `"Failed to perform <operation>: <error details>"` [server.py:100, 168]()
- Missing response data: `"No content returned from VLM API"` [server.py:157]()

**Sources:** [minimax_mcp/server.py:79-101, 135-169]()

## Shared State and Thread Safety

The server uses module-level singleton instances for `mcp` and `api_client` [server.py:37-38](). These are shared across all tool invocations.

**Shared State Diagram**

```mermaid
graph TB
    subgraph "Shared Instances"
        mcpSingleton["mcp: FastMCP<br/>(single instance)"]
        apiClientSingleton["api_client: MinimaxAPIClient<br/>(single instance)"]
    end
    
    subgraph "Tool Invocations"
        call1["web_search() call #1"]
        call2["web_search() call #2"]
        call3["understand_image() call #1"]
        call4["understand_image() call #2"]
    end
    
    call1 --> apiClientSingleton
    call2 --> apiClientSingleton
    call3 --> apiClientSingleton
    call4 --> apiClientSingleton
    
    mcpSingleton --> call1
    mcpSingleton --> call2
    mcpSingleton --> call3
    mcpSingleton --> call4
```

The `MinimaxAPIClient` internally uses `requests.Session` for connection pooling (see [API Client](#3.3)). While `Session` objects are not thread-safe by default, the MCP server architecture uses stdio transport, which processes requests sequentially in a single thread, eliminating concurrency concerns.

**Sources:** [minimax_mcp/server.py:37-38]()

## Dependency Injection Pattern

The server demonstrates implicit dependency injection through module-level initialization:

```
Environment Variables
    ↓
Module-level variables (api_key, api_host)
    ↓
MinimaxAPIClient instance
    ↓
Tool functions
    ↓
MCP client responses
```

This pattern simplifies tool implementation by eliminating the need to pass credentials through function parameters. Tools access the shared `api_client` directly [server.py:89, 151](), which encapsulates authentication and base URL configuration.

**Alternative approaches not used:**
- ❌ Passing `api_client` as tool parameter (would complicate MCP protocol)
- ❌ Creating new `MinimaxAPIClient` per request (would lose connection pooling)
- ✅ Module-level singleton with validated credentials

**Sources:** [minimax_mcp/server.py:27-38, 89, 151]()

---

# Page: Server Initialization

# Server Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [minimax_mcp/const.py](minimax_mcp/const.py)
- [minimax_mcp/server.py](minimax_mcp/server.py)

</details>



## Purpose and Scope

This document explains the server startup sequence in the `minimax-coding-plan-mcp` server, covering environment variable loading, configuration validation, and component instantiation. The initialization process prepares the server to accept MCP protocol connections and handle tool invocations.

For information about configuring environment variables, see [Configuration](#2.2). For details on how the FastMCP framework is integrated after initialization, see [FastMCP Integration](#3.2). For the API client's internal implementation, see [API Client](#3.3).

## Initialization Sequence Overview

The server initialization follows a sequential validation pattern where each step must succeed before proceeding to the next. This fail-fast approach ensures the server never starts in an invalid configuration state.

**Initialization Sequence Diagram**

```mermaid
sequenceDiagram
    participant Module as server.py module
    participant DotEnv as dotenv.load_dotenv()
    participant OS as os.getenv()
    participant Validator as Configuration Validator
    participant FastMCP as FastMCP("Minimax")
    participant APIClient as MinimaxAPIClient

    Module->>DotEnv: Import-time call
    DotEnv->>DotEnv: Load .env file
    DotEnv-->>Module: Environment ready
    
    Module->>OS: Get MINIMAX_API_KEY
    OS-->>Module: api_key value or None
    
    Module->>OS: Get MINIMAX_API_HOST
    OS-->>Module: api_host value or None
    
    Module->>OS: Get FASTMCP_LOG_LEVEL
    OS-->>Module: log_level or "WARNING"
    
    alt api_key is None
        Module->>Module: raise ValueError("MINIMAX_API_KEY required")
    end
    
    alt api_host is None
        Module->>Module: raise ValueError("MINIMAX_API_HOST required")
    end
    
    Module->>FastMCP: Create instance(name, log_level)
    FastMCP-->>Module: mcp instance
    
    Module->>APIClient: Create instance(api_key, api_host)
    APIClient-->>Module: api_client instance
    
    Note over Module: Tool decorators register with mcp
    Note over Module: Server ready for main() call
```

**Sources:** [minimax_mcp/server.py:1-38]()

## Environment Variable Loading

The server loads environment variables at module import time using `python-dotenv`. This occurs before any other initialization logic executes.

| Step | Code Location | Description |
|------|---------------|-------------|
| 1. Import dotenv | [minimax_mcp/server.py:16]() | Import `load_dotenv` function |
| 2. Call load_dotenv() | [minimax_mcp/server.py:27]() | Reads `.env` file and populates `os.environ` |
| 3. Extract variables | [minimax_mcp/server.py:28-30]() | Retrieve configuration values |

### Environment Variables Read

The initialization process reads three environment variables:

```python
# Required variables
api_key = os.getenv(ENV_MINIMAX_API_KEY)    # "MINIMAX_API_KEY"
api_host = os.getenv(ENV_MINIMAX_API_HOST)  # "MINIMAX_API_HOST"

# Optional variable with default
fastmcp_log_level = os.getenv(ENV_FASTMCP_LOG_LEVEL) or "WARNING"
```

The constant names are defined in [minimax_mcp/const.py:1-4]() and used to ensure consistent environment variable naming across the codebase.

**Sources:** [minimax_mcp/server.py:27-30](), [minimax_mcp/const.py:1-4]()

## Configuration Validation

After loading environment variables, the server validates that required configuration is present. Validation uses a simple presence check followed by immediate failure.

**Validation Logic Diagram**

```mermaid
flowchart TD
    Start["Module Import Begins"]
    LoadEnv["load_dotenv()"]
    GetAPIKey["api_key = os.getenv(ENV_MINIMAX_API_KEY)"]
    GetAPIHost["api_host = os.getenv(ENV_MINIMAX_API_HOST)"]
    GetLogLevel["fastmcp_log_level = os.getenv(...) or 'WARNING'"]
    
    CheckAPIKey{"api_key is None?"}
    CheckAPIHost{"api_host is None?"}
    
    ErrorAPIKey["raise ValueError('MINIMAX_API_KEY required')"]
    ErrorAPIHost["raise ValueError('MINIMAX_API_HOST required')"]
    
    CreateMCP["mcp = FastMCP('Minimax', log_level)"]
    CreateClient["api_client = MinimaxAPIClient(api_key, api_host)"]
    
    Ready["Initialization Complete"]
    
    Start --> LoadEnv
    LoadEnv --> GetAPIKey
    GetAPIKey --> GetAPIHost
    GetAPIHost --> GetLogLevel
    GetLogLevel --> CheckAPIKey
    
    CheckAPIKey -->|"Yes"| ErrorAPIKey
    CheckAPIKey -->|"No"| CheckAPIHost
    CheckAPIHost -->|"Yes"| ErrorAPIHost
    CheckAPIHost -->|"No"| CreateMCP
    
    CreateMCP --> CreateClient
    CreateClient --> Ready
    
    ErrorAPIKey --> End["Process Exits"]
    ErrorAPIHost --> End
```

### Validation Rules

| Variable | Validation | Failure Behavior | Code Location |
|----------|-----------|------------------|---------------|
| `MINIMAX_API_KEY` | Must not be `None` | `ValueError` raised | [minimax_mcp/server.py:32-33]() |
| `MINIMAX_API_HOST` | Must not be `None` | `ValueError` raised | [minimax_mcp/server.py:34-35]() |
| `FASTMCP_LOG_LEVEL` | Optional | Defaults to `"WARNING"` | [minimax_mcp/server.py:30]() |

When validation fails, the Python process terminates with a `ValueError` containing a descriptive message. This prevents the server from starting with incomplete configuration.

**Sources:** [minimax_mcp/server.py:32-35]()

## Component Instantiation

After successful validation, the server creates two primary components in sequence:

### 1. FastMCP Instance

The FastMCP framework instance is created with a display name and log level:

```python
mcp = FastMCP("Minimax", log_level=fastmcp_log_level)
```

**Parameters:**
- `name`: `"Minimax"` - Display name for the MCP server
- `log_level`: Value from `FASTMCP_LOG_LEVEL` environment variable, defaults to `"WARNING"`

The `mcp` instance serves as the decorator registry for tools. All `@mcp.tool()` decorators defined later in the module register with this instance.

**Code Location:** [minimax_mcp/server.py:37]()

### 2. MinimaxAPIClient Instance

The API client is created with authentication credentials:

```python
api_client = MinimaxAPIClient(api_key, api_host)
```

**Parameters:**
- `api_key`: API key extracted from `MINIMAX_API_KEY`
- `api_host`: API host URL extracted from `MINIMAX_API_HOST`

This client instance is shared by all tools (`web_search`, `understand_image`) to communicate with Minimax backend services. See [API Client](#3.3) for internal implementation details.

**Code Location:** [minimax_mcp/server.py:38]()

**Component Dependency Diagram**

```mermaid
graph TB
    subgraph "Module-Level Variables"
        api_key["api_key<br/>(from ENV_MINIMAX_API_KEY)"]
        api_host["api_host<br/>(from ENV_MINIMAX_API_HOST)"]
        fastmcp_log_level["fastmcp_log_level<br/>(from ENV_FASTMCP_LOG_LEVEL)"]
    end
    
    subgraph "Component Instances"
        mcp["mcp<br/>FastMCP('Minimax')"]
        api_client["api_client<br/>MinimaxAPIClient"]
    end
    
    subgraph "Tool Functions"
        web_search["@mcp.tool<br/>web_search()"]
        understand_image["@mcp.tool<br/>understand_image()"]
    end
    
    api_key -->|"constructor arg"| api_client
    api_host -->|"constructor arg"| api_client
    fastmcp_log_level -->|"log_level kwarg"| mcp
    
    mcp -->|"decorator registration"| web_search
    mcp -->|"decorator registration"| understand_image
    
    api_client -->|"used by"| web_search
    api_client -->|"used by"| understand_image
```

**Sources:** [minimax_mcp/server.py:37-38]()

## Server Startup Flow

After module-level initialization completes, the server waits for the `main()` function to be invoked. This typically occurs when:
- The module is executed directly (`python -m minimax_mcp.server`)
- An MCP client spawns the server process via `uvx minimax-coding-plan-mcp`

### main() Function

```python
def main():
    print("Starting Minimax MCP server")
    """Run the Minimax MCP server"""
    mcp.run()
```

The `main()` function performs two actions:
1. Prints a startup message to stdout
2. Calls `mcp.run()` to start the FastMCP server event loop

The `mcp.run()` call blocks indefinitely, processing MCP protocol messages over stdin/stdout (stdio transport) or HTTP (SSE transport, if configured). See [FastMCP Integration](#3.2) for transport mechanism details.

**Code Locations:** [minimax_mcp/server.py:172-175](), [minimax_mcp/server.py:178-179]()

**Startup Execution Path**

```mermaid
flowchart LR
    subgraph "Entry Points"
        DirectExec["python -m minimax_mcp.server"]
        UVXExec["uvx minimax-coding-plan-mcp"]
        MCPClient["MCP Client Spawn"]
    end
    
    subgraph "Module Execution"
        CheckMain["if __name__ == '__main__'"]
        CallMain["main()"]
        PrintMsg["print('Starting...')"]
        MCPRun["mcp.run()"]
    end
    
    subgraph "Runtime State"
        EventLoop["FastMCP Event Loop"]
        ToolDispatch["Tool Dispatch Ready"]
    end
    
    DirectExec --> CheckMain
    UVXExec --> CheckMain
    MCPClient --> CheckMain
    
    CheckMain -->|"True"| CallMain
    CallMain --> PrintMsg
    PrintMsg --> MCPRun
    MCPRun --> EventLoop
    EventLoop --> ToolDispatch
```

**Sources:** [minimax_mcp/server.py:172-179]()

## Initialization States Summary

The server progresses through the following states during initialization:

| State | Description | Success Condition | Failure Condition |
|-------|-------------|-------------------|-------------------|
| **Not Started** | Module not yet imported | - | - |
| **Loading Env** | `load_dotenv()` executing | `.env` file parsed (if present) | Malformed `.env` file |
| **Extracting Config** | Reading `os.environ` | Variables extracted | - (None values allowed) |
| **Validating Config** | Checking required variables | All required vars present | Missing `MINIMAX_API_KEY` or `MINIMAX_API_HOST` |
| **Creating Components** | Instantiating `FastMCP` and `MinimaxAPIClient` | Both instances created | Constructor exceptions |
| **Registering Tools** | `@mcp.tool` decorators executing | Tools registered with FastMCP | Decorator exceptions |
| **Initialized** | Module import complete, awaiting `main()` | Ready to run | - |
| **Running** | `mcp.run()` event loop active | Processing MCP messages | Runtime exceptions |

The server can only reach the **Running** state if all previous states complete successfully. Any validation failure in earlier states causes immediate process termination.

**Sources:** [minimax_mcp/server.py:14-179]()

## Error Scenarios

### Missing API Key

```
ValueError: MINIMAX_API_KEY environment variable is required
```

**Cause:** `os.getenv(ENV_MINIMAX_API_KEY)` returns `None`  
**Location:** [minimax_mcp/server.py:32-33]()  
**Resolution:** Set `MINIMAX_API_KEY` in `.env` file or environment

### Missing API Host

```
ValueError: MINIMAX_API_HOST environment variable is required
```

**Cause:** `os.getenv(ENV_MINIMAX_API_HOST)` returns `None`  
**Location:** [minimax_mcp/server.py:34-35]()  
**Resolution:** Set `MINIMAX_API_HOST` in `.env` file or environment

For comprehensive error handling documentation, see [Error Handling](#5) and [Common Issues and Troubleshooting](#5.2).

**Sources:** [minimax_mcp/server.py:32-35]()

## Module-Level Execution Model

The initialization logic in `server.py` uses Python's module-level execution model, where all top-level statements execute at import time. This design has important implications:

**Initialization Timing Diagram**

```mermaid
sequenceDiagram
    participant Python as Python Interpreter
    participant Module as server.py Module
    participant Globals as Module Globals
    
    Note over Python,Globals: Module Import Phase
    Python->>Module: import minimax_mcp.server
    Module->>Module: Execute line 27: load_dotenv()
    Module->>Module: Execute line 28: api_key = os.getenv(...)
    Module->>Module: Execute line 29: api_host = os.getenv(...)
    Module->>Module: Execute line 30: fastmcp_log_level = ...
    Module->>Module: Execute lines 32-35: Validation checks
    Module->>Globals: Store validated config variables
    Module->>Module: Execute line 37: mcp = FastMCP(...)
    Module->>Module: Execute line 38: api_client = MinimaxAPIClient(...)
    Module->>Globals: Store component instances
    Module->>Module: Execute decorators @mcp.tool
    Module->>Module: Define main() function
    Module-->>Python: Import complete
    
    Note over Python,Globals: Execution Phase
    Python->>Module: Call __main__ block
    Module->>Module: Call main()
    Module->>Globals: Access mcp instance
    Module->>Module: Call mcp.run()
    Note over Module: Server running...
```

This means:
- Configuration validation happens once per process lifetime
- `mcp` and `api_client` are singleton instances at module scope
- Re-importing the module reuses cached instances
- Environment changes require process restart

**Sources:** [minimax_mcp/server.py:27-38]()

---

# Page: FastMCP Integration

# FastMCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minimax_mcp/server.py](minimax_mcp/server.py)
- [pyproject.toml](pyproject.toml)
- [scripts/dev.sh](scripts/dev.sh)
- [uv.lock](uv.lock)

</details>



## Overview

This document describes how the `minimax-coding-plan-mcp` server integrates the FastMCP framework to implement the Model Context Protocol (MCP). FastMCP provides a Python framework for building MCP servers with minimal boilerplate, handling protocol details, transport layers, and tool registration through a decorator-based API.

For information about server initialization and configuration loading, see [Server Initialization](#3.1). For details about the API client used by tools, see [API Client](#3.3). For tool implementation details, see [Tools](#4).

**Sources:** [minimax_mcp/server.py:1-180](), [pyproject.toml:1-52]()

---

## FastMCP Instance Creation

The server creates a single `FastMCP` instance that serves as the central orchestrator for all MCP operations. This instance is instantiated at module load time and configured with server metadata and logging preferences.

```mermaid
graph TB
    ModuleLoad["Module Load<br/>minimax_mcp/server.py"]
    LoadEnv["load_dotenv()<br/>Load environment variables"]
    GetVars["Retrieve ENV_MINIMAX_API_KEY<br/>ENV_MINIMAX_API_HOST<br/>ENV_FASTMCP_LOG_LEVEL"]
    Validate["Validate required<br/>api_key and api_host"]
    CreateFastMCP["FastMCP('Minimax',<br/>log_level=fastmcp_log_level)"]
    CreateAPIClient["MinimaxAPIClient<br/>(api_key, api_host)"]
    MCPInstance["mcp instance<br/>(global variable)"]
    APIClientInstance["api_client instance<br/>(global variable)"]
    
    ModuleLoad --> LoadEnv
    LoadEnv --> GetVars
    GetVars --> Validate
    Validate --> CreateFastMCP
    Validate --> CreateAPIClient
    CreateFastMCP --> MCPInstance
    CreateAPIClient --> APIClientInstance
    
    MCPInstance -.->|"used by"| ToolDecorators["@mcp.tool() decorators"]
    MCPInstance -.->|"used by"| MainFunction["main() function"]
```

**Initialization Sequence:**
The FastMCP instance is created with the following parameters:

| Parameter | Value | Source | Purpose |
|-----------|-------|--------|---------|
| `name` | `"Minimax"` | Hardcoded | Server identifier in MCP protocol |
| `log_level` | `ENV_FASTMCP_LOG_LEVEL` or `"WARNING"` | Environment variable | Controls FastMCP logging verbosity |

The instance is stored in the module-level variable `mcp` [minimax_mcp/server.py:37](), which is then used throughout the module for tool registration and server execution.

**Sources:** [minimax_mcp/server.py:14-38](), [minimax_mcp/const.py]()

---

## Decorator-Based Tool Registration

FastMCP uses Python decorators to register tools that are exposed to MCP clients. The decorator pattern allows tool definitions to be declarative and self-contained, with automatic schema generation from function signatures and docstrings.

```mermaid
graph LR
    subgraph "Tool Definition Pattern"
        Decorator["@mcp.tool(description=...)"]
        Function["def tool_name(param1, param2)"]
        DocString["Type hints and docstring"]
        Implementation["Tool implementation<br/>using api_client"]
        Return["return TextContent(...)"]
    end
    
    subgraph "FastMCP Processing"
        SchemaGen["Schema Generation<br/>from signature"]
        Registry["Tool Registry<br/>in FastMCP instance"]
        MCPExpose["MCP Protocol<br/>tools/list endpoint"]
    end
    
    Decorator --> Function
    Function --> DocString
    DocString --> Implementation
    Implementation --> Return
    
    Function --> SchemaGen
    DocString --> SchemaGen
    SchemaGen --> Registry
    Registry --> MCPExpose
```

### Tool Registration Mechanism

The server registers two tools using the `@mcp.tool()` decorator:

**1. `web_search` Tool Registration** [minimax_mcp/server.py:40-75]()
```python
@mcp.tool(description="...")
def web_search(query: str) -> TextContent:
```
- **Decorator parameters:** Long-form description explaining usage, parameters, and return format
- **Function signature:** Single `query` parameter with type hint `str`
- **Return type:** `TextContent` object containing JSON response

**2. `understand_image` Tool Registration** [minimax_mcp/server.py:104-130]()
```python
@mcp.tool(description="...")
def understand_image(prompt: str, image_source: str) -> TextContent:
```
- **Decorator parameters:** Detailed description including format requirements and path handling
- **Function signature:** Two parameters (`prompt`, `image_source`) both typed as `str`
- **Return type:** `TextContent` object containing analysis result

### Schema Generation Process

FastMCP automatically generates JSON schemas for each tool based on:

| Schema Element | Derived From | Example |
|---------------|--------------|---------|
| Tool name | Function name | `"web_search"`, `"understand_image"` |
| Description | Decorator `description` parameter | Full description text |
| Parameters | Function signature with type hints | `{"query": {"type": "string"}}` |
| Required fields | Non-optional parameters | `["query"]`, `["prompt", "image_source"]` |
| Return type | Return type annotation | `TextContent` schema |

**Sources:** [minimax_mcp/server.py:40-170]()

---

## MCP Protocol Abstraction

FastMCP abstracts the Model Context Protocol (MCP) implementation details, handling JSON-RPC communication, capability negotiation, and request routing automatically.

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant FastMCP as FastMCP Framework
    participant Router as Tool Router
    participant Tool as Tool Function
    participant API as MinimaxAPIClient
    
    Client->>FastMCP: JSON-RPC Request<br/>initialize
    FastMCP->>FastMCP: Capability Negotiation
    FastMCP-->>Client: Server Capabilities<br/>(tools available)
    
    Client->>FastMCP: JSON-RPC Request<br/>tools/list
    FastMCP->>FastMCP: Query Tool Registry
    FastMCP-->>Client: Tool Schemas<br/>(web_search, understand_image)
    
    Client->>FastMCP: JSON-RPC Request<br/>tools/call<br/>name="web_search"<br/>args={"query": "..."}
    FastMCP->>Router: Route to tool handler
    Router->>Tool: web_search(query="...")
    Tool->>API: api_client.post(...)
    API-->>Tool: Response data
    Tool-->>Router: TextContent(text=json.dumps(...))
    Router-->>FastMCP: Tool result
    FastMCP-->>Client: JSON-RPC Response<br/>result.content
```

### Protocol Components Handled by FastMCP

**1. JSON-RPC Message Format**
FastMCP handles the JSON-RPC 2.0 protocol wrapping, including:
- Request parsing and validation
- Response serialization
- Error formatting
- Message ID tracking

**2. MCP Methods Implemented**
FastMCP automatically implements core MCP methods:
- `initialize`: Capability negotiation
- `tools/list`: Enumerate available tools with schemas
- `tools/call`: Execute a specific tool
- Standard error responses

**3. Type Conversion**
FastMCP bridges Python types to MCP protocol types:
- `TextContent` objects → MCP content format
- Python exceptions → MCP error responses
- Function parameters → MCP argument schemas

**Sources:** [minimax_mcp/server.py:17-18](), [pyproject.toml:25]()

---

## Transport Layer Configuration

FastMCP supports multiple transport mechanisms for MCP communication. The transport layer determines how JSON-RPC messages are exchanged between the MCP server and clients.

```mermaid
graph TB
    subgraph "Production Mode"
        ProdEntry["Entry Point:<br/>minimax-coding-plan-mcp<br/>command"]
        ProdMain["main() function<br/>minimax_mcp/server.py:172-175"]
        MCPRun["mcp.run()"]
        StdioTransport["stdio Transport"]
        StdinRead["Read from stdin<br/>JSON-RPC messages"]
        StdoutWrite["Write to stdout<br/>JSON-RPC responses"]
    end
    
    subgraph "Development Mode"
        DevEntry["Entry Point:<br/>fastmcp dev<br/>minimax_mcp/server.py"]
        DevScript["scripts/dev.sh:<br/>uv run --extra dev<br/>fastmcp dev"]
        SSETransport["SSE Transport<br/>(Server-Sent Events)"]
        HTTPServer["HTTP Server<br/>with live reload"]
        WebSocket["Browser connection"]
    end
    
    ProdEntry --> ProdMain
    ProdMain --> MCPRun
    MCPRun --> StdioTransport
    StdioTransport --> StdinRead
    StdioTransport --> StdoutWrite
    
    DevEntry --> DevScript
    DevScript --> SSETransport
    SSETransport --> HTTPServer
    HTTPServer --> WebSocket
```

### stdio Transport (Production)

The default transport for production deployments uses standard input/output streams for JSON-RPC communication.

**Characteristics:**
- **Invocation:** `mcp.run()` without arguments [minimax_mcp/server.py:175]()
- **Communication:** Bidirectional over stdin/stdout
- **Format:** Line-delimited JSON-RPC messages
- **Use case:** Integration with MCP clients (Claude Desktop, Cursor, etc.)

**Client Configuration:**
MCP clients spawn the server as a subprocess and communicate via stdio. Example from `claude_desktop_config.json`:
```json
{
  "mcpServers": {
    "minimax": {
      "command": "uvx",
      "args": ["minimax-coding-plan-mcp"],
      "env": {
        "MINIMAX_API_KEY": "...",
        "MINIMAX_API_HOST": "..."
      }
    }
  }
}
```

### SSE Transport (Development)

The Server-Sent Events transport provides an HTTP-based interface with live reload for development.

**Characteristics:**
- **Invocation:** `fastmcp dev minimax_mcp/server.py` [scripts/dev.sh:2]()
- **Communication:** HTTP + SSE for server-to-client streaming
- **Port:** Default 5173 (configurable)
- **Use case:** Interactive development with hot reload

**Development Workflow:**
```bash
# Start development server
uv run --extra dev fastmcp dev minimax_mcp/server.py

# Server watches for file changes
# Automatic reload on code modifications
# Web interface available at http://localhost:5173
```

### Transport Selection Decision Matrix

| Scenario | Transport | Command | Configuration |
|----------|-----------|---------|---------------|
| Production deployment | stdio | `minimax-coding-plan-mcp` | Client config file |
| Claude Desktop integration | stdio | `uvx minimax-coding-plan-mcp` | `claude_desktop_config.json` |
| Cursor integration | stdio | `uvx minimax-coding-plan-mcp` | Cursor MCP settings |
| Local development | SSE | `fastmcp dev minimax_mcp/server.py` | Command line |
| Testing with hot reload | SSE | `scripts/dev.sh` | Command line |

**Sources:** [minimax_mcp/server.py:172-175](), [scripts/dev.sh:1-2](), [pyproject.toml:30-31](), [pyproject.toml:37]()

---

## Runtime Execution Flow

The server's runtime behavior is orchestrated by FastMCP through the `mcp.run()` method, which initializes the transport layer and enters the main event loop.

```mermaid
sequenceDiagram
    participant Entry as Entry Point
    participant Main as main()
    participant FastMCP as FastMCP.run()
    participant Transport as Transport Layer
    participant EventLoop as Event Loop
    participant Handler as Tool Handlers
    
    Entry->>Main: Invoke<br/>minimax-coding-plan-mcp
    Main->>Main: Print startup message
    Note over Main: "Starting Minimax MCP server"
    Main->>FastMCP: mcp.run()
    
    FastMCP->>Transport: Initialize transport<br/>(stdio or SSE)
    Transport->>EventLoop: Start event loop
    
    loop Message Processing
        EventLoop->>EventLoop: Wait for client message
        EventLoop->>Handler: Route request to tool
        Handler->>Handler: Execute tool logic
        Handler->>EventLoop: Return result
        EventLoop->>Transport: Send response
    end
    
    EventLoop->>EventLoop: Continue until shutdown signal
```

### Startup Sequence

The server startup follows these steps:

**1. Module Import** [minimax_mcp/server.py:14-26]()
- Import dependencies (`dotenv`, `FastMCP`, `MinimaxAPIClient`)
- Execute module-level initialization code

**2. Environment Loading** [minimax_mcp/server.py:27-35]()
- `load_dotenv()`: Load `.env` file
- Retrieve `MINIMAX_API_KEY`, `MINIMAX_API_HOST`, `FASTMCP_LOG_LEVEL`
- Validate required variables (raise `ValueError` if missing)

**3. Instance Creation** [minimax_mcp/server.py:37-38]()
- Create `FastMCP("Minimax", log_level=...)` instance
- Create `MinimaxAPIClient(api_key, api_host)` instance

**4. Tool Registration** [minimax_mcp/server.py:40-170]()
- `@mcp.tool()` decorators execute during module import
- Tools are registered in FastMCP's internal registry

**5. Entry Point Execution** [minimax_mcp/server.py:172-175]()
```python
def main():
    print("Starting Minimax MCP server")
    """Run the Minimax MCP server"""
    mcp.run()
```
- Entry point defined in `pyproject.toml` [pyproject.toml:31]()
- `mcp.run()` starts the server event loop

### Event Loop Behavior

Once `mcp.run()` is called, FastMCP:

**1. Transport Initialization**
- Opens stdin/stdout streams (stdio mode)
- Or starts HTTP server (SSE mode)

**2. Protocol Handshake**
- Waits for `initialize` request from client
- Responds with server capabilities

**3. Request Processing Loop**
```
while running:
    1. Read JSON-RPC message from transport
    2. Parse and validate message
    3. Route to appropriate handler:
       - tools/list → return tool schemas
       - tools/call → invoke registered tool function
    4. Serialize response
    5. Write to transport
```

**4. Error Handling**
- Exceptions in tools are caught and converted to MCP error responses
- Transport errors trigger graceful shutdown

**Sources:** [minimax_mcp/server.py:172-180](), [pyproject.toml:30-31]()

---

## Development vs Production Modes

FastMCP supports different operational modes optimized for development and production use cases.

### Production Mode Characteristics

**Execution:**
```bash
# Direct invocation
minimax-coding-plan-mcp

# Or via uvx (recommended in client configs)
uvx minimax-coding-plan-mcp
```

**Features:**
- stdio transport for client integration
- Log level defaults to `WARNING` [minimax_mcp/server.py:30]()
- Single process, no hot reload
- Optimized for stability

**Client Integration:**
Clients launch the server as a subprocess:
```json
{
  "command": "uvx",
  "args": ["minimax-coding-plan-mcp"],
  "env": { ... }
}
```

### Development Mode Characteristics

**Execution:**
```bash
# Via development script
./scripts/dev.sh

# Or directly
uv run --extra dev fastmcp dev minimax_mcp/server.py
```

**Features:**
- SSE transport with HTTP interface
- File watching and hot reload
- Web-based testing UI
- Detailed logging enabled
- `fastmcp` dev dependency required [pyproject.toml:37]()

**Workflow Benefits:**
- Code changes trigger automatic reload
- No need to restart MCP client
- Interactive testing without full client setup
- Detailed debug output

### Mode Comparison Table

| Aspect | Production Mode | Development Mode |
|--------|----------------|------------------|
| **Transport** | stdio | SSE (HTTP) |
| **Entry Command** | `minimax-coding-plan-mcp` | `fastmcp dev minimax_mcp/server.py` |
| **Hot Reload** | No | Yes |
| **Client Required** | Yes (Claude, Cursor, etc.) | No (browser-based) |
| **Log Level Default** | `WARNING` | More verbose |
| **Dependencies** | `mcp[cli]` | `mcp[cli]` + `fastmcp` |
| **Use Case** | Integration with AI assistants | Testing and debugging |

**Sources:** [minimax_mcp/server.py:172-180](), [scripts/dev.sh:1-2](), [pyproject.toml:24-42]()

---

## FastMCP Dependency Management

FastMCP is distributed as part of the broader MCP Python SDK ecosystem, with different components for runtime and development.

```mermaid
graph TB
    subgraph "Runtime Dependencies"
        MCP["mcp[cli]>=1.6.0"]
        MCPCore["Core MCP protocol<br/>implementation"]
        MCPCLI["CLI tools for<br/>MCP operations"]
    end
    
    subgraph "Development Dependencies"
        FastMCP["fastmcp>=0.4.1"]
        DevServer["Development server<br/>with SSE transport"]
        HotReload["File watching<br/>and hot reload"]
        WebUI["Web-based test UI"]
    end
    
    subgraph "Server Implementation"
        ServerPy["minimax_mcp/server.py"]
        ToolImpl["Tool implementations"]
    end
    
    MCP --> MCPCore
    MCP --> MCPCLI
    MCPCore --> ServerPy
    
    FastMCP --> DevServer
    FastMCP --> HotReload
    FastMCP --> WebUI
    DevServer --> ServerPy
    
    ServerPy --> ToolImpl
```

### Dependency Specifications

**Production Dependencies** [pyproject.toml:24-28]()
```toml
dependencies = [
    "mcp[cli]>=1.6.0",
    "python-dotenv>=1.0.1",
    "requests>=2.31.0",
]
```

**Development Dependencies** [pyproject.toml:34-42]()
```toml
[project.optional-dependencies]
dev = [
    "pre-commit>=3.6.2",
    "ruff>=0.3.0",
    "fastmcp>=0.4.1",  # Development server
    "pytest>=8.0.0",
    "pytest-cov>=4.1.0",
    "twine>=6.1.0",
    "build>=1.0.3",
]
```

### Import Strategy

The server imports only from the core `mcp` package for production use:

```python
from mcp.server.fastmcp import FastMCP  # Runtime framework
from mcp.types import TextContent        # Protocol types
```

The `fastmcp` CLI tool is invoked separately for development:
```bash
fastmcp dev minimax_mcp/server.py
```

This separation ensures:
- Minimal production dependencies
- Optional development tooling
- Clear distinction between runtime and development modes

**Sources:** [pyproject.toml:24-42](), [minimax_mcp/server.py:14-18](), [scripts/dev.sh:1-2]()

---

# Page: API Client

# API Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minimax_mcp/client.py](minimax_mcp/client.py)
- [minimax_mcp/exceptions.py](minimax_mcp/exceptions.py)
- [minimax_mcp/server.py](minimax_mcp/server.py)

</details>



This document describes the `MinimaxAPIClient` class, which serves as the centralized HTTP client for all communication between the MCP server and Minimax backend services. The client handles session management, authentication headers, request/response processing, and comprehensive error handling for API interactions.

For information about how tools use this client, see [Tools](#4). For details on specific error types and troubleshooting, see [Error Handling](#5).

---

## Overview

The `MinimaxAPIClient` is a wrapper around the `requests` library that provides a consistent interface for making authenticated HTTP requests to Minimax API endpoints. It is instantiated once during server initialization and shared across all tool implementations.

**Key Responsibilities:**
- Manage persistent HTTP session with connection pooling
- Inject authentication headers (`Authorization` and `MM-API-Source`)
- Handle Content-Type headers based on request payload type
- Parse and validate API responses
- Map API error codes to custom exception types
- Provide clean HTTP method interfaces (`get()`, `post()`)

**Sources:** [minimax_mcp/client.py:1-95](), [minimax_mcp/server.py:25-38]()

---

## Class Architecture

### MinimaxAPIClient Class Structure

```mermaid
classDiagram
    class MinimaxAPIClient {
        -str api_key
        -str api_host
        -requests.Session session
        +__init__(api_key, api_host)
        +_make_request(method, endpoint, **kwargs) Dict
        +get(endpoint, **kwargs) Dict
        +post(endpoint, **kwargs) Dict
    }
    
    class Session {
        +headers: dict
        +request(method, url, **kwargs)
    }
    
    class MinimaxAPIError {
        <<exception>>
    }
    
    class MinimaxAuthError {
        <<exception>>
    }
    
    class MinimaxRequestError {
        <<exception>>
    }
    
    MinimaxAPIClient --> Session : manages
    MinimaxAPIClient ..> MinimaxAPIError : raises
    MinimaxAPIClient ..> MinimaxAuthError : raises
    MinimaxAPIClient ..> MinimaxRequestError : raises
    MinimaxAuthError --|> MinimaxAPIError : inherits
    MinimaxRequestError --|> MinimaxAPIError : inherits
```

**Sources:** [minimax_mcp/client.py:7-95](), [minimax_mcp/exceptions.py:1-25]()

---

## Initialization

The client is initialized in [minimax_mcp/server.py:38]() during server startup, immediately after environment variable validation:

```python
api_client = MinimaxAPIClient(api_key, api_host)
```

### Constructor Parameters

| Parameter | Type | Source | Purpose |
|-----------|------|--------|---------|
| `api_key` | `str` | `MINIMAX_API_KEY` environment variable | Bearer token for authentication |
| `api_host` | `str` | `MINIMAX_API_HOST` environment variable | Base URL for API endpoints (e.g., `https://api.minimax.io`) |

### Initialization Flow

```mermaid
sequenceDiagram
    participant Server as server.py
    participant Env as Environment Variables
    participant Client as MinimaxAPIClient
    participant Session as requests.Session
    
    Server->>Env: Read MINIMAX_API_KEY
    Server->>Env: Read MINIMAX_API_HOST
    Server->>Client: __init__(api_key, api_host)
    Client->>Client: Store api_key, api_host
    Client->>Session: Create Session()
    Client->>Session: Set Authorization header
    Client->>Session: Set MM-API-Source header
    Session-->>Client: Session ready
    Client-->>Server: Client initialized
```

**Sources:** [minimax_mcp/client.py:10-23](), [minimax_mcp/server.py:28-38]()

---

## Session Management

The client maintains a persistent `requests.Session` object for connection pooling and header management.

### Session Headers

Headers are configured during initialization in [minimax_mcp/client.py:20-23]():

| Header | Value | Purpose |
|--------|-------|---------|
| `Authorization` | `Bearer {api_key}` | API authentication token |
| `MM-API-Source` | `Minimax-MCP` | Identifies requests originating from this MCP server |
| `Content-Type` | `application/json` (dynamic) | Set automatically based on request type |

### Content-Type Handling

The client dynamically manages the `Content-Type` header in [minimax_mcp/client.py:47-54]():

- **JSON requests**: Explicitly sets `Content-Type: application/json`
- **Multipart uploads**: Removes `Content-Type` header to allow `requests` library to set it with proper boundary

```mermaid
flowchart TD
    Request["_make_request() called"]
    CheckFiles{"kwargs contains<br/>'files'?"}
    SetJSON["Set Content-Type:<br/>application/json"]
    RemoveHeader["Remove Content-Type header<br/>(requests sets multipart boundary)"]
    MakeRequest["session.request()"]
    
    Request --> CheckFiles
    CheckFiles -->|No| SetJSON
    CheckFiles -->|Yes| RemoveHeader
    SetJSON --> MakeRequest
    RemoveHeader --> MakeRequest
```

**Sources:** [minimax_mcp/client.py:47-54]()

---

## Request Processing Flow

The `_make_request()` method is the core request handler, called by both `get()` and `post()` wrappers.

### Request Execution Sequence

```mermaid
sequenceDiagram
    participant Tool as Tool Function
    participant Client as MinimaxAPIClient
    participant Method as _make_request()
    participant Session as requests.Session
    participant API as Minimax API
    participant Validator as Response Validator
    
    Tool->>Client: post(endpoint, json=payload)
    Client->>Method: _make_request("POST", endpoint, **kwargs)
    Method->>Method: Build full URL: api_host + endpoint
    Method->>Method: Manage Content-Type header
    Method->>Session: session.request(method, url, **kwargs)
    Session->>API: HTTP Request
    API-->>Session: HTTP Response
    Session-->>Method: response object
    Method->>Method: response.raise_for_status()
    Method->>Method: data = response.json()
    Method->>Validator: Check base_resp.status_code
    
    alt status_code == 0
        Validator-->>Tool: Return data dict
    else status_code == 1004
        Validator-->>Tool: Raise MinimaxAuthError
    else status_code == 2038
        Validator-->>Tool: Raise MinimaxRequestError (verification)
    else Other error
        Validator-->>Tool: Raise MinimaxRequestError
    end
```

**Sources:** [minimax_mcp/client.py:25-88]()

### URL Construction

Full API URLs are constructed in [minimax_mcp/client.py:45]():

```
url = f"{self.api_host}{endpoint}"
```

**Examples:**
- Endpoint: `/v1/coding_plan/search`
- api_host: `https://api.minimax.io`
- Result: `https://api.minimax.io/v1/coding_plan/search`

**Sources:** [minimax_mcp/client.py:45]()

---

## Error Handling

The client implements multi-layered error detection and mapping to custom exception types.

### Error Detection Flow

```mermaid
flowchart TB
    Response["Response received"]
    HTTPCheck{"HTTP status<br/>raises exception?"}
    HTTPError["requests.exceptions.RequestException"]
    WrapHTTPError["Raise MinimaxRequestError<br/>'Request failed'"]
    
    ParseJSON["Parse response.json()"]
    CheckBaseResp["Extract base_resp"]
    CheckCode{"base_resp.status_code<br/>== 0?"}
    
    Success["Return data dict"]
    
    CheckErrorCode{"Which error code?"}
    Auth1004["Raise MinimaxAuthError<br/>Invalid API key/host"]
    Verify2038["Raise MinimaxRequestError<br/>Real-name verification needed"]
    OtherError["Raise MinimaxRequestError<br/>Generic API error"]
    
    Response --> HTTPCheck
    HTTPCheck -->|Yes| HTTPError
    HTTPCheck -->|No| ParseJSON
    HTTPError --> WrapHTTPError
    
    ParseJSON --> CheckBaseResp
    CheckBaseResp --> CheckCode
    CheckCode -->|Yes| Success
    CheckCode -->|No| CheckErrorCode
    
    CheckErrorCode -->|1004| Auth1004
    CheckErrorCode -->|2038| Verify2038
    CheckErrorCode -->|Other| OtherError
```

**Sources:** [minimax_mcp/client.py:56-87]()

### Error Code Mapping

The client maps Minimax API error codes to specific exception types in [minimax_mcp/client.py:64-82]():

| status_code | Exception Type | Meaning | Trace-Id Included |
|-------------|----------------|---------|-------------------|
| `0` | None (success) | Request succeeded | N/A |
| `1004` | `MinimaxAuthError` | Invalid API key or incorrect API host | Yes |
| `2038` | `MinimaxRequestError` | Real-name verification required | Yes |
| Other non-zero | `MinimaxRequestError` | Generic API error | Yes |

All error messages include the `Trace-Id` response header for debugging purposes.

**Sources:** [minimax_mcp/client.py:64-82]()

### Exception Hierarchy

```mermaid
classDiagram
    class MinimaxAPIError {
        <<Base Exception>>
    }
    
    class MinimaxAuthError {
        "Authentication failures"
        "status_code: 1004"
    }
    
    class MinimaxRequestError {
        "Request failures"
        "status_code: 2038, others"
        "Network errors"
    }
    
    class MinimaxTimeoutError {
        "Timeout failures"
    }
    
    class MinimaxValidationError {
        "Input validation"
    }
    
    class MinimaxMcpError {
        "MCP-specific errors"
    }
    
    MinimaxAuthError --|> MinimaxAPIError
    MinimaxRequestError --|> MinimaxAPIError
    MinimaxTimeoutError --|> MinimaxAPIError
    MinimaxValidationError --|> MinimaxAPIError
    MinimaxMcpError --|> MinimaxAPIError
```

**Sources:** [minimax_mcp/exceptions.py:1-25]()

---

## HTTP Method Interface

The client provides convenience methods for HTTP verbs, wrapping `_make_request()`.

### get() Method

```python
def get(self, endpoint: str, **kwargs) -> Dict[str, Any]:
    """Make a GET request."""
    return self._make_request("GET", endpoint, **kwargs)
```

**Parameters:**
- `endpoint`: API path (e.g., `/v1/coding_plan/resource`)
- `**kwargs`: Additional arguments passed to `requests` (params, headers, etc.)

**Sources:** [minimax_mcp/client.py:89-91]()

### post() Method

```python
def post(self, endpoint: str, **kwargs) -> Dict[str, Any]:
    """Make a POST request."""
    return self._make_request("POST", endpoint, **kwargs)
```

**Parameters:**
- `endpoint`: API path (e.g., `/v1/coding_plan/search`)
- `**kwargs`: Additional arguments passed to `requests` (json, data, files, etc.)

**Sources:** [minimax_mcp/client.py:93-95]()

### Usage in Tools

Both tools in the server use the `post()` method:

**web_search tool:**
```python
response_data = api_client.post("/v1/coding_plan/search", json=payload)
```
[minimax_mcp/server.py:89]()

**understand_image tool:**
```python
response_data = api_client.post("/v1/coding_plan/vlm", json=payload)
```
[minimax_mcp/server.py:151]()

**Sources:** [minimax_mcp/server.py:89](), [minimax_mcp/server.py:151]()

---

## Integration with Server

### Client Lifecycle

```mermaid
flowchart LR
    subgraph "Server Initialization"
        LoadEnv["load_dotenv()"]
        GetKey["api_key = os.getenv()"]
        GetHost["api_host = os.getenv()"]
        Validate["Validate credentials"]
        CreateClient["api_client = MinimaxAPIClient()"]
    end
    
    subgraph "Tool Registration"
        RegisterWS["@mcp.tool web_search"]
        RegisterIM["@mcp.tool understand_image"]
    end
    
    subgraph "Runtime"
        WSCall["web_search() calls<br/>api_client.post()"]
        IMCall["understand_image() calls<br/>api_client.post()"]
    end
    
    LoadEnv --> GetKey
    GetKey --> GetHost
    GetHost --> Validate
    Validate --> CreateClient
    
    CreateClient --> RegisterWS
    CreateClient --> RegisterIM
    
    RegisterWS --> WSCall
    RegisterIM --> IMCall
```

**Sources:** [minimax_mcp/server.py:27-38](), [minimax_mcp/server.py:76-101](), [minimax_mcp/server.py:131-169]()

### Shared Client Instance

The server creates a single `MinimaxAPIClient` instance at module level in [minimax_mcp/server.py:38](), which is then shared by all tool implementations. This design provides:

- **Connection pooling**: Single `requests.Session` reuses TCP connections
- **Consistent authentication**: All requests use same credentials
- **Centralized error handling**: Uniform exception mapping across tools
- **Resource efficiency**: Avoids creating multiple session objects

**Sources:** [minimax_mcp/server.py:38]()

---

## Response Format

All successful API calls return a dictionary with the following structure:

```json
{
  "base_resp": {
    "status_code": 0,
    "status_msg": "Success"
  },
  ...additional response fields...
}
```

Tools extract specific fields from this response:
- **web_search**: Returns entire response as JSON string ([minimax_mcp/server.py:92-95]())
- **understand_image**: Extracts `content` field ([minimax_mcp/server.py:154]())

**Sources:** [minimax_mcp/client.py:62-84](), [minimax_mcp/server.py:89-95](), [minimax_mcp/server.py:151-154]()

---

## Regional API Considerations

The `api_host` parameter enables support for Minimax's regional infrastructure:

| Region | api_host | API Key Source |
|--------|----------|----------------|
| International | `https://api.minimax.io` | minimax.io/platform |
| Mainland China | `https://api.minimaxi.com` | platform.minimaxi.com |

**Critical**: API keys and hosts must match regions. Cross-regional configuration triggers `MinimaxAuthError` with status code `1004`.

For detailed regional setup instructions, see [Regional API Setup](#2.4).

**Sources:** [minimax_mcp/client.py:10-18](), [minimax_mcp/server.py:28-35]()

---

# Page: Tools

# Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-CN.md](README-CN.md)
- [README.md](README.md)
- [minimax_mcp/server.py](minimax_mcp/server.py)

</details>



This document provides an overview of the two primary tools exposed by the minimax-coding-plan-mcp server: `web_search` and `understand_image`. These tools are registered with the FastMCP framework and made available to MCP clients for performing AI-powered web searches and image analysis. For detailed documentation of each tool's parameters, return formats, and usage examples, see [web_search Tool](#4.1) and [understand_image Tool](#4.2). For information on server architecture and initialization, see [Core Server Architecture](#3).

## Tool Registration Architecture

The minimax-coding-plan-mcp server uses the FastMCP framework to register and expose tools to MCP clients. Tools are Python functions decorated with `@mcp.tool()` that accept typed parameters and return `TextContent` objects.

```mermaid
graph TB
    subgraph "Server Initialization"
        LoadEnv["load_dotenv()<br/>[server.py:27]"]
        CreateMCP["mcp = FastMCP('Minimax')<br/>[server.py:37]"]
        CreateClient["api_client = MinimaxAPIClient<br/>[server.py:38]"]
    end
    
    subgraph "Tool Registration"
        Decorator1["@mcp.tool(description=...)<br/>[server.py:40-75]"]
        Decorator2["@mcp.tool(description=...)<br/>[server.py:104-129]"]
        WebSearchFunc["def web_search(query: str)<br/>[server.py:76-101]"]
        UnderstandImageFunc["def understand_image(prompt, image_source)<br/>[server.py:131-169]"]
    end
    
    subgraph "FastMCP Framework"
        ToolRegistry["Tool Registry"]
        MCPProtocol["MCP Protocol Handler"]
    end
    
    subgraph "MCP Clients"
        Claude["Claude Desktop"]
        Cursor["Cursor IDE"]
        Other["Other MCP Clients"]
    end
    
    LoadEnv --> CreateMCP
    CreateMCP --> CreateClient
    
    Decorator1 --> WebSearchFunc
    Decorator2 --> UnderstandImageFunc
    
    WebSearchFunc --> ToolRegistry
    UnderstandImageFunc --> ToolRegistry
    
    CreateMCP --> ToolRegistry
    ToolRegistry --> MCPProtocol
    
    MCPProtocol --> Claude
    MCPProtocol --> Cursor
    MCPProtocol --> Other
    
    WebSearchFunc -.->|uses| CreateClient
    UnderstandImageFunc -.->|uses| CreateClient
```

**Tool Registration Flow**: The FastMCP instance is created at module initialization, and tools are registered via the `@mcp.tool()` decorator. Each tool function is automatically registered in the FastMCP tool registry and exposed to connected MCP clients via the MCP protocol.

**Sources**: [minimax_mcp/server.py:27-38](), [minimax_mcp/server.py:40-75](), [minimax_mcp/server.py:104-129]()

## Available Tools

The server provides two tools, each targeting specific AI capabilities required for coding workflows:

| Tool | Endpoint | Purpose | Input Types |
|------|----------|---------|-------------|
| `web_search` | `/v1/coding_plan/search` | Perform real-time web searches for external information | Search query string |
| `understand_image` | `/v1/coding_plan/vlm` | Analyze and extract information from images using vision AI | Text prompt + image source (URL or local file) |

### web_search

The `web_search` tool enables MCP clients to perform Google-like web searches and retrieve structured results including organic search results and related query suggestions.

**Function Signature**: [minimax_mcp/server.py:76-78]()
```python
def web_search(query: str) -> TextContent
```

**Key Characteristics**:
- Returns JSON-formatted search results containing `organic` results and `related_searches`
- Validates that query parameter is not empty
- Serializes complete API response using `json.dumps()`

**Sources**: [minimax_mcp/server.py:76-101](), [README.md:95-98]()

### understand_image

The `understand_image` tool provides AI-powered image analysis capabilities, allowing clients to extract information from images based on natural language prompts.

**Function Signature**: [minimax_mcp/server.py:131-134]()
```python
def understand_image(prompt: str, image_source: str) -> TextContent
```

**Key Characteristics**:
- Accepts images from HTTP/HTTPS URLs or local file paths
- Supports JPEG, PNG, and WebP formats
- Handles `@` prefix stripping for file paths (common in some MCP clients)
- Processes images using `process_image_url()` utility before sending to API
- Returns extracted text content from vision analysis

**Sources**: [minimax_mcp/server.py:131-169](), [minimax_mcp/server.py:19-21](), [README.md:95-98]()

## Tool Architecture and API Integration

```mermaid
graph LR
    subgraph "MCP Client Layer"
        ClientRequest["Client Tool Invocation"]
    end
    
    subgraph "Tool Layer [server.py]"
        WebSearchTool["web_search()<br/>[server.py:76]"]
        UnderstandImageTool["understand_image()<br/>[server.py:131]"]
    end
    
    subgraph "Processing Layer"
        ProcessImage["process_image_url()<br/>[utils.py]"]
        ValidateInput["Input Validation"]
        BuildPayload["Payload Construction"]
    end
    
    subgraph "API Client Layer [client.py]"
        APIClient["MinimaxAPIClient.post()"]
        Session["requests.Session"]
    end
    
    subgraph "External API Endpoints"
        SearchAPI["/v1/coding_plan/search"]
        VLMAPI["/v1/coding_plan/vlm"]
    end
    
    subgraph "Response Processing"
        ExtractContent["Extract/Serialize Response"]
        CreateTextContent["TextContent(type='text', text=...)"]
    end
    
    ClientRequest --> WebSearchTool
    ClientRequest --> UnderstandImageTool
    
    WebSearchTool --> ValidateInput
    UnderstandImageTool --> ValidateInput
    
    ValidateInput --> BuildPayload
    UnderstandImageTool --> ProcessImage
    ProcessImage --> BuildPayload
    
    BuildPayload --> APIClient
    APIClient --> Session
    
    WebSearchTool --> SearchAPI
    UnderstandImageTool --> VLMAPI
    
    Session --> SearchAPI
    Session --> VLMAPI
    
    SearchAPI --> ExtractContent
    VLMAPI --> ExtractContent
    
    ExtractContent --> CreateTextContent
    CreateTextContent --> ClientRequest
```

**Tool Execution Architecture**: Tools follow a consistent execution pattern: validate inputs, process/transform data as needed, construct API payload, call external API via `MinimaxAPIClient`, process response, and return `TextContent` to client. The `understand_image` tool includes an additional image processing step via `process_image_url()` to normalize image sources.

**Sources**: [minimax_mcp/server.py:76-169](), [minimax_mcp/client.py](), [minimax_mcp/utils.py]()

## Common Tool Patterns

All tools in the minimax-coding-plan-mcp server follow consistent design patterns:

### Input Validation Pattern

Both tools validate required parameters before processing:

```python
# web_search validation [server.py:80-81]
if not query:
    raise MinimaxRequestError("Query is required")

# understand_image validation [server.py:136-139]
if not prompt:
    raise MinimaxRequestError("Prompt is required")
if not image_source:
    raise MinimaxRequestError("Image source is required")
```

**Sources**: [minimax_mcp/server.py:80-81](), [minimax_mcp/server.py:136-139]()

### API Communication Pattern

All tools use the centralized `MinimaxAPIClient` for external API calls:

```python
# API client usage pattern [server.py:38]
api_client = MinimaxAPIClient(api_key, api_host)

# Tool makes POST request via client
response_data = api_client.post(endpoint, json=payload)
```

**Sources**: [minimax_mcp/server.py:38](), [minimax_mcp/server.py:89](), [minimax_mcp/server.py:151]()

### Error Handling Pattern

Tools implement consistent error handling using try-except blocks:

```mermaid
flowchart TD
    ToolInvoked["Tool Function Invoked"]
    TryBlock["try:<br/>Validate inputs<br/>Build payload<br/>Call API"]
    Success["Return TextContent<br/>with result data"]
    CatchError["except MinimaxAPIError as e"]
    ErrorResponse["Return TextContent<br/>with error message"]
    ClientReceives["Client Receives TextContent"]
    
    ToolInvoked --> TryBlock
    TryBlock -->|Success| Success
    TryBlock -->|API Error| CatchError
    CatchError --> ErrorResponse
    Success --> ClientReceives
    ErrorResponse --> ClientReceives
```

**Error Handling**: All tools catch `MinimaxAPIError` exceptions and convert them to `TextContent` error responses, ensuring the MCP protocol contract is maintained even during failures.

**Sources**: [minimax_mcp/server.py:97-101](), [minimax_mcp/server.py:165-169]()

### Return Type Pattern

All tools return `TextContent` objects conforming to the MCP protocol:

| Tool | Content Format | Source Lines |
|------|----------------|--------------|
| `web_search` | JSON string (full response serialized) | [server.py:92-95]() |
| `understand_image` | Plain text (extracted content field) | [server.py:160-163]() |

**Sources**: [minimax_mcp/server.py:92-95](), [minimax_mcp/server.py:160-163]()

## Tool Descriptions and Client Visibility

Each tool includes a comprehensive description in the `@mcp.tool()` decorator that is exposed to MCP clients:

```mermaid
graph TB
    subgraph "Tool Decorator Metadata"
        WSDesc["@mcp.tool(description=...)<br/>[server.py:40-75]"]
        IMGDesc["@mcp.tool(description=...)<br/>[server.py:104-129]"]
    end
    
    subgraph "Description Contents"
        WSPurpose["Purpose: When to use tool"]
        WSParams["Parameters: query format"]
        WSReturn["Return Structure: JSON schema"]
        WSStrategy["Usage Strategy: search tips"]
        
        IMGPurpose["Purpose: When to use tool"]
        IMGParams["Parameters: prompt, image_source"]
        IMGFormats["Supported Formats: JPEG/PNG/WebP"]
        IMGPaths["Path Handling: URLs, local files, @ prefix"]
    end
    
    subgraph "MCP Client Display"
        ToolList["Available Tools List"]
        ToolHelp["Tool Usage Instructions"]
    end
    
    WSDesc --> WSPurpose
    WSDesc --> WSParams
    WSDesc --> WSReturn
    WSDesc --> WSStrategy
    
    IMGDesc --> IMGPurpose
    IMGDesc --> IMGParams
    IMGDesc --> IMGFormats
    IMGDesc --> IMGPaths
    
    WSDesc --> ToolList
    IMGDesc --> ToolList
    
    ToolList --> ToolHelp
```

**Tool Metadata**: Descriptions include comprehensive information about tool purpose, parameter requirements, return formats, and usage guidelines. The `web_search` description includes search strategy tips, while the `understand_image` description details supported image formats and path handling conventions.

**Sources**: [minimax_mcp/server.py:40-75](), [minimax_mcp/server.py:104-129]()

## Cost and Usage Warnings

The server includes prominent cost warnings in the module docstring [minimax_mcp/server.py:1-12]():

```
⚠️ IMPORTANT: This server connects to Minimax API endpoints which may involve costs.
Any tool that makes an API call is clearly marked with a cost warning.
```

Both `web_search` and `understand_image` make API calls to external Minimax endpoints and may incur costs. Users should be aware that:

- Each tool invocation makes a billable API request
- Costs are determined by the Minimax API pricing for the respective endpoints
- Tools should only be used when users specifically request them

**Sources**: [minimax_mcp/server.py:1-12](), [README.md:131-143]()

---

# Page: web_search Tool

# web_search Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-CN.md](README-CN.md)
- [README.md](README.md)
- [minimax_mcp/server.py](minimax_mcp/server.py)

</details>



The `web_search` tool is one of two primary tools provided by the MCP server, enabling AI clients to perform real-time web searches through the Minimax Search API. It returns structured search results including organic results, related search queries, and metadata. For implementation details of the API communication layer, see [web_search API Call Flow](#4.1.1). For information about the image analysis tool, see [understand_image Tool](#4.2).

## Overview

The `web_search` tool functions as a Google-like search interface, accepting text queries and returning structured JSON responses. It is implemented as a FastMCP tool in [minimax_mcp/server.py:40-101]() and communicates with the Minimax Search API endpoint at `/v1/coding_plan/search`.

**Sources:** [minimax_mcp/server.py:40-101](), [README.md:95-98]()

## Architecture Context

```mermaid
graph TB
    subgraph "MCP Client Layer"
        Client["MCP Client<br/>(Claude/Cursor)"]
    end
    
    subgraph "FastMCP Framework"
        Dispatcher["FastMCP Tool Dispatcher"]
        ToolRegistry["Tool Registry"]
    end
    
    subgraph "Tool Implementation"
        WebSearchFunc["web_search()<br/>@mcp.tool decorator<br/>Line 40-101"]
        ValidateQuery["Input Validation<br/>Line 80-81"]
        BuildPayload["Payload Construction<br/>Line 84-86"]
    end
    
    subgraph "API Communication"
        APIClient["MinimaxAPIClient<br/>api_client.post()"]
        SearchEndpoint["/v1/coding_plan/search"]
    end
    
    subgraph "Response Processing"
        JSONSerialization["json.dumps()<br/>Line 94"]
        TextContentOutput["TextContent Object<br/>Line 92-95"]
    end
    
    Client -->|"MCP Protocol"| Dispatcher
    Dispatcher -->|"Route to tool"| ToolRegistry
    ToolRegistry -->|"Call"| WebSearchFunc
    WebSearchFunc --> ValidateQuery
    ValidateQuery -->|"Valid"| BuildPayload
    BuildPayload --> APIClient
    APIClient -->|"POST"| SearchEndpoint
    SearchEndpoint -->|"Response Data"| JSONSerialization
    JSONSerialization --> TextContentOutput
    TextContentOutput -->|"Return"| Client
    
    ValidateQuery -->|"Invalid"| MinimaxRequestError["MinimaxRequestError<br/>Line 81"]
    APIClient -->|"Error"| MinimaxAPIError["MinimaxAPIError<br/>Line 97-101"]
    MinimaxRequestError --> TextContentOutput
    MinimaxAPIError --> TextContentOutput
```

**Sources:** [minimax_mcp/server.py:40-101](), [minimax_mcp/server.py:37-38]()

## Function Signature

The tool is defined in [minimax_mcp/server.py:76-78]() with the following signature:

```python
def web_search(query: str) -> TextContent
```

### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `query` | `str` | Yes | The search query string. Recommended format: 3-5 keywords for optimal results. For time-sensitive topics, include the current date (e.g., "latest iPhone 2025"). |

### Return Value

Returns a `TextContent` object (from `mcp.types`) containing a JSON-serialized string of the search results.

**Sources:** [minimax_mcp/server.py:76-78](), [minimax_mcp/server.py:40-74]()

## Response Structure

```mermaid
graph LR
    subgraph "TextContent Response"
        Root["TextContent Object"]
        Type["type: 'text'"]
        Text["text: JSON string"]
    end
    
    subgraph "JSON Response Schema"
        Organic["organic: array"]
        Related["related_searches: array"]
        BaseResp["base_resp: object"]
    end
    
    subgraph "Organic Result Fields"
        Title["title: string"]
        Link["link: string"]
        Snippet["snippet: string"]
        Date["date: string"]
    end
    
    subgraph "Related Search Fields"
        Query["query: string"]
    end
    
    subgraph "Base Response Fields"
        StatusCode["status_code: int"]
        StatusMsg["status_msg: string"]
    end
    
    Root --> Type
    Root --> Text
    Text --> Organic
    Text --> Related
    Text --> BaseResp
    
    Organic --> Title
    Organic --> Link
    Organic --> Snippet
    Organic --> Date
    
    Related --> Query
    
    BaseResp --> StatusCode
    BaseResp --> StatusMsg
```

**Sources:** [minimax_mcp/server.py:54-73]()

### Response Schema

The JSON response follows this structure:

```json
{
  "organic": [
    {
      "title": "string - The title of the search result",
      "link": "string - The URL link to the result",
      "snippet": "string - A brief description or excerpt",
      "date": "string - The date of the result"
    }
  ],
  "related_searches": [
    {
      "query": "string - A related search query suggestion"
    }
  ],
  "base_resp": {
    "status_code": "int - Response status code",
    "status_msg": "string - Response status message"
  }
}
```

**Sources:** [minimax_mcp/server.py:54-73]()

## Usage Guidelines

The tool description at [minimax_mcp/server.py:41-74]() specifies important usage patterns:

### When to Use

- **MUST use** whenever the AI client needs to search for real-time or external information on the web
- Works identically to Google Search functionality
- Suitable for fact-checking, research, and information retrieval tasks

### Query Optimization

| Strategy | Description |
|----------|-------------|
| **Keyword Count** | Aim for 3-5 keywords for best results |
| **Time Sensitivity** | Include the current date for time-sensitive topics (e.g., "latest iPhone 2025") |
| **Query Rephrasing** | If no useful results are returned, rephrase with different keywords |

### Cost Warning

⚠️ **IMPORTANT**: This tool connects to the Minimax Search API endpoint which **may involve costs**. The server module header at [minimax_mcp/server.py:1-12]() explicitly warns about API costs. Users should be mindful of usage frequency.

**Sources:** [minimax_mcp/server.py:41-74](), [minimax_mcp/server.py:1-12]()

## Implementation Details

### Code Entity Mapping

```mermaid
graph TB
    subgraph "Function Entry Point"
        EntryPoint["web_search()<br/>minimax_mcp/server.py:76"]
    end
    
    subgraph "Dependencies"
        MCPImport["from mcp.server.fastmcp import FastMCP<br/>Line 17"]
        TypesImport["from mcp.types import TextContent<br/>Line 18"]
        ExceptionsImport["from minimax_mcp.exceptions import<br/>MinimaxAPIError, MinimaxRequestError<br/>Line 24"]
        JSONModule["import json<br/>Line 15"]
    end
    
    subgraph "Global Instances"
        MCPInstance["mcp = FastMCP('Minimax')<br/>Line 37"]
        APIClientInstance["api_client = MinimaxAPIClient<br/>Line 38"]
    end
    
    subgraph "Decorator"
        ToolDecorator["@mcp.tool(description=...)<br/>Line 40-75"]
    end
    
    subgraph "Key Variables"
        QueryParam["query: str<br/>Line 77"]
        PayloadDict["payload = {'q': query}<br/>Line 84-86"]
        ResponseData["response_data<br/>Line 89"]
    end
    
    EntryPoint --> MCPImport
    EntryPoint --> TypesImport
    EntryPoint --> ExceptionsImport
    EntryPoint --> JSONModule
    EntryPoint --> MCPInstance
    EntryPoint --> APIClientInstance
    
    ToolDecorator --> EntryPoint
    EntryPoint --> QueryParam
    QueryParam --> PayloadDict
    PayloadDict --> ResponseData
```

**Sources:** [minimax_mcp/server.py:15-101]()

### Execution Flow

The tool follows a straightforward pipeline documented in [minimax_mcp/server.py:79-101]():

1. **Validation** (Line 80-81): Checks if `query` is empty, raises `MinimaxRequestError` if invalid
2. **Payload Construction** (Line 84-86): Builds a dictionary with key `"q"` containing the query string
3. **API Call** (Line 89): Invokes `api_client.post("/v1/coding_plan/search", json=payload)`
4. **Serialization** (Line 92-95): Uses `json.dumps()` with `ensure_ascii=False` and `indent=2` for human-readable output
5. **Response Wrapping** (Line 92-95): Wraps the JSON string in a `TextContent` object with `type="text"`

**Sources:** [minimax_mcp/server.py:79-95]()

### Error Handling

```mermaid
graph TB
    Start["web_search() invoked"]
    
    ValidateQuery{"query empty?"}
    RaiseRequest["Raise MinimaxRequestError<br/>Line 81"]
    BuildPayload["Build payload<br/>Line 84-86"]
    
    APICall["api_client.post()<br/>Line 89"]
    APISuccess{"API Success?"}
    
    SerializeJSON["json.dumps(response_data)<br/>Line 94"]
    ReturnSuccess["Return TextContent<br/>with JSON string<br/>Line 92-95"]
    
    CatchAPIError["Catch MinimaxAPIError<br/>Line 97"]
    ReturnError["Return TextContent<br/>with error message<br/>Line 98-101"]
    
    Start --> ValidateQuery
    ValidateQuery -->|"Yes"| RaiseRequest
    ValidateQuery -->|"No"| BuildPayload
    RaiseRequest --> ReturnError
    
    BuildPayload --> APICall
    APICall --> APISuccess
    
    APISuccess -->|"Yes"| SerializeJSON
    APISuccess -->|"No"| CatchAPIError
    
    SerializeJSON --> ReturnSuccess
    CatchAPIError --> ReturnError
```

The implementation at [minimax_mcp/server.py:79-101]() handles two error scenarios:

| Error Type | Line | Trigger | Response |
|------------|------|---------|----------|
| `MinimaxRequestError` | 81 | Empty query string | Raised immediately, caught by FastMCP framework |
| `MinimaxAPIError` | 97-101 | API communication failure | Caught and converted to `TextContent` with error message |

Both error types result in a `TextContent` object being returned with `type="text"` and a human-readable error message in the `text` field. For detailed information about exception types, see [Exception Types](#5.1).

**Sources:** [minimax_mcp/server.py:79-101]()

## Configuration Requirements

The tool requires the following environment variables to be configured (see [Configuration](#2.2) for setup details):

| Variable | Purpose | Example Values |
|----------|---------|----------------|
| `MINIMAX_API_KEY` | Authentication credential | Retrieved from platform |
| `MINIMAX_API_HOST` | API endpoint base URL | `https://api.minimax.io` or `https://api.minimaxi.com` |

These are loaded at [minimax_mcp/server.py:27-35]() during server initialization. Regional API key/host matching is critical—see [Regional API Setup](#2.4) for troubleshooting authentication errors.

**Sources:** [minimax_mcp/server.py:27-35](), [README.md:46-51]()

## Integration with API Client

The tool uses the `MinimaxAPIClient` instance created at [minimax_mcp/server.py:38](). The client handles:

- Session management
- Authorization header injection (`MINIMAX_API_KEY`)
- Custom header `X-MiniMax-Source` set to `"mcp-server"`
- HTTP POST request execution
- Response parsing and error handling

For comprehensive details about the API client implementation, see [API Client](#3.3). For the specific request/response flow of this tool, see [web_search API Call Flow](#4.1.1).

**Sources:** [minimax_mcp/server.py:38](), [minimax_mcp/server.py:89]()

## Example Usage

The README files demonstrate typical usage patterns:

### From Claude Desktop

Users can ask questions that require web search, such as:
- "What are the latest features in iPhone 2025?"
- "Search for Python best practices 2025"
- "Find information about FastMCP framework"

The AI client automatically invokes the `web_search` tool when it determines that real-time or external information is needed.

### Response Example

A successful search returns structured data like:

```json
{
  "organic": [
    {
      "title": "Python Best Practices 2025",
      "link": "https://example.com/python-practices",
      "snippet": "Modern Python development guidelines...",
      "date": "2025-01-15"
    }
  ],
  "related_searches": [
    {
      "query": "Python coding standards"
    },
    {
      "query": "Python style guide PEP 8"
    }
  ],
  "base_resp": {
    "status_code": 0,
    "status_msg": "success"
  }
}
```

**Sources:** [README.md:129-137](), [README-CN.md:130-138]()

## Related Tools

The `web_search` tool is one of two core tools in the server. The companion tool is:

- **understand_image** ([#4.2](#4.2)): For analyzing image content using vision AI

Both tools share similar architectural patterns (FastMCP decoration, API client usage, TextContent responses) but serve different purposes in the coding workflow.

**Sources:** [minimax_mcp/server.py:104-169](), [README.md:95-99]()

---

# Page: web_search API Call Flow

# web_search API Call Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minimax_mcp/client.py](minimax_mcp/client.py)
- [minimax_mcp/server.py](minimax_mcp/server.py)

</details>



## Purpose and Scope

This document provides technical details on how the `web_search` tool processes search queries, constructs API payloads, communicates with the Minimax search API, and transforms responses into MCP-compatible formats. This covers the internal implementation flow from query validation through response serialization.

For general usage information about the `web_search` tool, including parameters and return formats, see [web_search Tool](#4.1). For error types and exception handling strategies, see [Exception Types](#5.1).

---

## Overview

The `web_search` tool implements a request-response pipeline that transforms a simple query string into a structured JSON search result. The flow consists of four distinct phases: input validation, payload construction, API communication, and response serialization.

**Flow Diagram: web_search Execution Path**

```mermaid
graph TB
    Input["Query String Input"]
    Validate{"query empty?"}
    BuildPayload["Build Payload<br/>{q: query}"]
    APICall["api_client.post()<br/>/v1/coding_plan/search"]
    Serialize["json.dumps()<br/>ensure_ascii=False, indent=2"]
    Success["Return TextContent<br/>with JSON string"]
    ValidationError["Raise MinimaxRequestError<br/>'Query is required'"]
    APIError["Catch MinimaxAPIError"]
    ErrorResponse["Return TextContent<br/>with error message"]
    
    Input --> Validate
    Validate -->|"Yes"| ValidationError
    Validate -->|"No"| BuildPayload
    ValidationError --> ErrorResponse
    BuildPayload --> APICall
    APICall -->|"Success"| Serialize
    APICall -->|"Exception"| APIError
    Serialize --> Success
    APIError --> ErrorResponse
```

**Sources:** [minimax_mcp/server.py:76-101]()

---

## Input Validation

The function begins by validating that the query parameter is non-empty. This check occurs at [minimax_mcp/server.py:80-81]() immediately after entering the try block.

| Validation Check | Condition | Exception Raised | Error Message |
|-----------------|-----------|------------------|---------------|
| Query presence | `not query` | `MinimaxRequestError` | "Query is required" |

If validation fails, the exception is caught by the outer error handler and converted to a `TextContent` response rather than propagating to the MCP framework.

**Sources:** [minimax_mcp/server.py:80-81](), [minimax_mcp/server.py:97-101]()

---

## Payload Construction

After validation passes, the function constructs a minimal payload dictionary at [minimax_mcp/server.py:84-86](). The payload structure is intentionally simple, containing only the search query.

**Payload Structure:**

```mermaid
graph LR
    QueryString["query: str<br/>(function parameter)"]
    PayloadDict["payload: dict"]
    QField["'q': query"]
    
    QueryString --> PayloadDict
    PayloadDict --> QField
```

The payload is a Python dictionary with a single key-value pair:

```python
{
    "q": query  # The search query string from the function parameter
}
```

This dictionary will be automatically serialized to JSON by the `requests` library when passed to `api_client.post()` with the `json=` parameter.

**Sources:** [minimax_mcp/server.py:84-86]()

---

## API Communication

The actual HTTP request is delegated to the `MinimaxAPIClient` instance created during server initialization. The communication flow involves three components:

**Communication Components Diagram:**

```mermaid
graph TB
    WebSearchFunc["web_search()<br/>server.py:76-101"]
    APIClient["api_client<br/>MinimaxAPIClient instance<br/>server.py:38"]
    PostMethod["api_client.post()<br/>client.py:93-95"]
    MakeRequest["_make_request()<br/>client.py:25-88"]
    Session["requests.Session<br/>client.py:19"]
    
    WebSearchFunc -->|"calls"| PostMethod
    PostMethod --> MakeRequest
    MakeRequest -->|"uses"| Session
    
    Headers["Headers:<br/>Authorization: Bearer {api_key}<br/>MM-API-Source: Minimax-MCP<br/>Content-Type: application/json"]
    
    MakeRequest -->|"sets"| Headers
    
    Endpoint["/v1/coding_plan/search"]
    URL["url = api_host + endpoint"]
    
    MakeRequest -->|"constructs"| URL
```

### Request Details

The API call is made at [minimax_mcp/server.py:89]() using the pattern:

```python
response_data = api_client.post("/v1/coding_plan/search", json=payload)
```

The `MinimaxAPIClient.post()` method [minimax_mcp/client.py:93-95]() delegates to `_make_request()` [minimax_mcp/client.py:25-88](), which:

1. Constructs the full URL by concatenating `api_host` and the endpoint path
2. Sets the `Content-Type` header to `application/json` [minimax_mcp/client.py:50]()
3. Includes authentication headers set during client initialization [minimax_mcp/client.py:20-23]()
4. Executes the HTTP POST request using the session's `request()` method
5. Validates the HTTP status code with `raise_for_status()` [minimax_mcp/client.py:60]()
6. Parses the JSON response [minimax_mcp/client.py:62]()
7. Checks the `base_resp.status_code` field for API-level errors [minimax_mcp/client.py:65-82]()

**Sources:** [minimax_mcp/server.py:89](), [minimax_mcp/client.py:25-95]()

---

## Response Processing

Upon successful API response, the `web_search` function performs minimal processing—it serializes the entire response dictionary to a formatted JSON string.

**Response Processing Flow:**

```mermaid
graph LR
    ResponseData["response_data: dict<br/>from api_client.post()"]
    JSONDumps["json.dumps()<br/>ensure_ascii=False<br/>indent=2"]
    JSONString["JSON string"]
    TextContent["TextContent object<br/>type='text'<br/>text=JSON string"]
    
    ResponseData --> JSONDumps
    JSONDumps --> JSONString
    JSONString --> TextContent
```

The serialization at [minimax_mcp/server.py:92-95]() uses specific parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `ensure_ascii` | `False` | Preserves non-ASCII characters (e.g., Chinese, emoji) in output |
| `indent` | `2` | Formats JSON with 2-space indentation for readability |

The formatted JSON string is then wrapped in a `TextContent` object [minimax_mcp/server.py:92-95](), which is the standard MCP protocol type for returning text-based tool results.

### Expected Response Structure

The API returns a dictionary with the following structure (as documented in the tool's description):

```json
{
  "organic": [
    {
      "title": "string",
      "link": "string",
      "snippet": "string",
      "date": "string"
    }
  ],
  "related_searches": [
    {
      "query": "string"
    }
  ],
  "base_resp": {
    "status_code": 0,
    "status_msg": "string"
  }
}
```

This entire structure is preserved in the JSON string returned to the MCP client.

**Sources:** [minimax_mcp/server.py:92-95](), [minimax_mcp/server.py:54-73]()

---

## Error Handling

The `web_search` function implements a two-tier error handling strategy that distinguishes between validation errors and API communication errors.

**Error Handling Flow:**

```mermaid
graph TB
    TryBlock["try block<br/>server.py:79"]
    ValidationCheck{"Input validation"}
    APICall["api_client.post()"]
    NormalReturn["Return TextContent<br/>with search results"]
    
    RaiseRequestError["raise MinimaxRequestError<br/>'Query is required'"]
    APIException["MinimaxAPIError raised<br/>from client._make_request()"]
    
    CatchBlock["except MinimaxAPIError<br/>server.py:97"]
    ErrorReturn["Return TextContent<br/>'Failed to perform search: {error}'"]
    
    TryBlock --> ValidationCheck
    ValidationCheck -->|"Invalid"| RaiseRequestError
    ValidationCheck -->|"Valid"| APICall
    RaiseRequestError --> CatchBlock
    APICall -->|"Success"| NormalReturn
    APICall -->|"API Error"| APIException
    APIException --> CatchBlock
    CatchBlock --> ErrorReturn
```

### Error Types and Handling

The function catches `MinimaxAPIError` exceptions [minimax_mcp/server.py:97](), which can be raised by the API client for various reasons:

1. **Authentication failures** (`MinimaxAuthError` - status code 1004) - Invalid API key or regional mismatch
2. **Verification requirements** (status code 2038) - Real-name verification needed
3. **Generic API errors** - Other API-level failures
4. **Network failures** - HTTP request exceptions wrapped in `MinimaxAPIError`

All errors are converted to `TextContent` responses with descriptive error messages [minimax_mcp/server.py:98-101]():

```python
return TextContent(
    type="text",
    text=f"Failed to perform search: {str(e)}"
)
```

This ensures that errors are presented to the user through the MCP client interface rather than causing the tool call to fail at the protocol level.

**Sources:** [minimax_mcp/server.py:79-101](), [minimax_mcp/client.py:66-82]()

---

## Complete Execution Flow

The following diagram shows the complete flow from MCP client request to response, mapping natural language concepts to specific code entities:

```mermaid
sequenceDiagram
    participant Client as "MCP Client<br/>(Claude, Cursor, etc.)"
    participant FastMCP as "FastMCP Framework<br/>mcp instance"
    participant WebSearch as "web_search()<br/>server.py:76"
    participant APIClient as "api_client<br/>MinimaxAPIClient"
    participant Session as "requests.Session<br/>client.py:19"
    participant API as "Minimax Search API<br/>{api_host}/v1/coding_plan/search"
    
    Client->>FastMCP: "Tool call: web_search<br/>query='Python tutorials'"
    FastMCP->>WebSearch: "web_search(query='Python tutorials')"
    
    WebSearch->>WebSearch: "Validate: not query?"
    
    WebSearch->>WebSearch: "Build payload:<br/>{q: 'Python tutorials'}"
    
    WebSearch->>APIClient: "api_client.post(<br/>/v1/coding_plan/search,<br/>json=payload)"
    
    APIClient->>APIClient: "_make_request('POST', endpoint, kwargs)"
    
    APIClient->>Session: "session.request(<br/>'POST', url,<br/>headers={Authorization, MM-API-Source},<br/>json=payload)"
    
    Session->>API: "HTTP POST<br/>Content-Type: application/json<br/>Authorization: Bearer {key}"
    
    API-->>Session: "200 OK<br/>JSON response"
    
    Session-->>APIClient: "response"
    
    APIClient->>APIClient: "response.raise_for_status()"
    APIClient->>APIClient: "data = response.json()"
    APIClient->>APIClient: "Check base_resp.status_code"
    
    APIClient-->>WebSearch: "return data"
    
    WebSearch->>WebSearch: "json.dumps(response_data,<br/>ensure_ascii=False,<br/>indent=2)"
    
    WebSearch->>WebSearch: "TextContent(<br/>type='text',<br/>text=json_string)"
    
    WebSearch-->>FastMCP: "return TextContent"
    FastMCP-->>Client: "Tool response:<br/>formatted JSON results"
```

### Key Code References

| Component | Location | Purpose |
|-----------|----------|---------|
| `web_search` function | [minimax_mcp/server.py:76-101]() | Main tool implementation |
| Payload construction | [minimax_mcp/server.py:84-86]() | Creates `{q: query}` dictionary |
| API call | [minimax_mcp/server.py:89]() | Invokes `api_client.post()` |
| Response serialization | [minimax_mcp/server.py:92-95]() | Converts to formatted JSON string |
| Error handling | [minimax_mcp/server.py:97-101]() | Catches and formats exceptions |
| API client POST | [minimax_mcp/client.py:93-95]() | Wrapper for `_make_request()` |
| Request execution | [minimax_mcp/client.py:25-88]() | HTTP communication and validation |
| Session creation | [minimax_mcp/server.py:38]() | API client initialization |

**Sources:** [minimax_mcp/server.py:76-101](), [minimax_mcp/client.py:25-95]()

---

# Page: understand_image Tool

# understand_image Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-CN.md](README-CN.md)
- [README.md](README.md)
- [minimax_mcp/server.py](minimax_mcp/server.py)

</details>



## Purpose and Scope

This page documents the `understand_image` tool, which provides AI-powered vision analysis capabilities to MCP clients. The tool accepts a text prompt and an image (from a URL or local file) and returns a natural language description or analysis of the image content.

For technical implementation details of image preprocessing and format detection, see [Image Processing Pipeline](#4.2.1). For details on the API communication flow and payload structure, see [understand_image API Call Flow](#4.2.2). For general tool architecture concepts, see [Tools](#4).

**Sources:** [minimax_mcp/server.py:104-169](), [README.md:94-143]()

---

## Overview

The `understand_image` tool is one of two primary tools provided by the minimax-coding-plan-mcp server. It leverages MiniMax's Vision Language Model (VLM) API to analyze image content based on user-provided text prompts. The tool is designed to work seamlessly within coding workflows, enabling AI assistants to interpret screenshots, diagrams, error messages, and other visual content.

**Key Characteristics:**

| Characteristic | Details |
|---|---|
| **Tool Name** | `understand_image` |
| **API Endpoint** | `/v1/coding_plan/vlm` |
| **Registration Method** | `@mcp.tool` decorator via FastMCP |
| **Input Types** | Text prompt + Image (URL or local file) |
| **Output Type** | `TextContent` with analysis text |
| **Supported Formats** | JPEG, PNG, WebP |
| **Cost Impact** | ⚠️ Incurs API costs per request |

**Sources:** [minimax_mcp/server.py:104-130](), [README.md:98-99]()

---

## Tool Registration Architecture

The `understand_image` tool is registered with the FastMCP framework during server initialization, making it discoverable to all connected MCP clients.

```mermaid
graph TB
    subgraph "Server Initialization"
        ServerPy["server.py<br/>main()"]
        LoadEnv["load_dotenv()"]
        FastMCPInit["FastMCP('Minimax')"]
    end
    
    subgraph "Tool Registration"
        Decorator["@mcp.tool decorator"]
        UnderstandImageFunc["understand_image()<br/>function"]
        ToolRegistry["FastMCP Tool Registry"]
    end
    
    subgraph "MCP Protocol Layer"
        MCPClient["MCP Client<br/>(Claude/Cursor)"]
        ListTools["tools/list request"]
        ToolMetadata["Tool Metadata:<br/>name, description,<br/>parameters"]
    end
    
    ServerPy --> LoadEnv
    LoadEnv --> FastMCPInit
    
    Decorator --> UnderstandImageFunc
    UnderstandImageFunc --> ToolRegistry
    FastMCPInit --> ToolRegistry
    
    MCPClient --> ListTools
    ListTools --> ToolRegistry
    ToolRegistry --> ToolMetadata
    ToolMetadata --> MCPClient
    
    style Decorator fill:#f9f9f9
    style UnderstandImageFunc fill:#f9f9f9
    style ToolRegistry fill:#e9e9e9
```

**Registration Flow:**

1. The `@mcp.tool` decorator at [minimax_mcp/server.py:104]() marks the `understand_image` function as an MCP tool
2. The decorator includes a comprehensive `description` parameter that defines tool behavior and parameters
3. FastMCP automatically registers the tool during initialization at [minimax_mcp/server.py:37]()
4. When an MCP client connects, it receives tool metadata through the `tools/list` protocol method

**Sources:** [minimax_mcp/server.py:37-38](), [minimax_mcp/server.py:104-130]()

---

## Parameters

The `understand_image` tool accepts two required string parameters:

### Parameter Specification Table

| Parameter | Type | Required | Description |
|---|---|---|---|
| `prompt` | `str` | Yes | Text instruction describing what to analyze or extract from the image |
| `image_source` | `str` | Yes | Location of the image (URL or file path) |

### prompt Parameter

The `prompt` parameter provides natural language instructions to the VLM model. It describes what information should be extracted or how the image should be analyzed.

**Examples:**
- `"Describe what you see in this image"`
- `"Extract all text from this screenshot"`
- `"What programming language is shown in this code screenshot?"`
- `"Identify any error messages in this image"`

**Validation:** Empty prompt strings trigger a `MinimaxRequestError` at [minimax_mcp/server.py:136-137]()

### image_source Parameter

The `image_source` parameter specifies the location of the image to analyze. It supports multiple input formats:

```mermaid
graph LR
    ImageSource["image_source parameter"]
    
    subgraph "Supported Input Types"
        HTTPURL["HTTP/HTTPS URL<br/>https://example.com/image.jpg"]
        RelPath["Relative File Path<br/>images/photo.png"]
        AbsPath["Absolute File Path<br/>/Users/username/Documents/image.jpg"]
    end
    
    subgraph "Special Handling"
        AtPrefix["@ Prefix Detection<br/>@Documents/photo.jpg"]
        StripPrefix["Strip @ Symbol<br/>Documents/photo.jpg"]
    end
    
    subgraph "Format Validation"
        SupportedFmt["JPEG, PNG, WebP"]
        UnsupportedFmt["❌ PDF, GIF, PSD, SVG"]
    end
    
    ImageSource --> HTTPURL
    ImageSource --> RelPath
    ImageSource --> AbsPath
    
    ImageSource --> AtPrefix
    AtPrefix --> StripPrefix
    
    HTTPURL --> SupportedFmt
    RelPath --> SupportedFmt
    AbsPath --> SupportedFmt
    
    SupportedFmt -.->|rejected| UnsupportedFmt
```

**URL Format:**
- Must use `http://` or `https://` protocol
- Example: `"https://example.com/screenshot.png"`

**Local File Path Format:**
- Relative paths: `"images/diagram.jpg"`, `"./screenshots/error.png"`
- Absolute paths: `"/Users/username/Documents/photo.jpg"`, `"C:\Users\username\image.png"`

**@ Prefix Handling:**

Some MCP clients (notably Claude Desktop) prefix file paths with an `@` symbol. The tool documentation explicitly instructs clients to strip this prefix before invoking the tool:

- Input: `"@Documents/photo.jpg"` → Expected: `"Documents/photo.jpg"`
- Input: `"@/Users/username/image.png"` → Expected: `"/Users/username/image.png"`

This is a client-side responsibility documented at [minimax_mcp/server.py:121-124]()

**Validation:** Empty `image_source` strings trigger a `MinimaxRequestError` at [minimax_mcp/server.py:138-139]()

**Sources:** [minimax_mcp/server.py:113-126](), [minimax_mcp/server.py:136-139]()

---

## Image Format Support

The `understand_image` tool supports a limited set of image formats based on the capabilities of the MiniMax VLM API.

### Supported Formats

| Format | File Extensions | Color Support | Notes |
|---|---|---|---|
| **JPEG** | `.jpg`, `.jpeg` | Full RGB | Most common format, good compression |
| **PNG** | `.png` | Full RGBA (transparency supported) | Lossless compression, larger files |
| **WebP** | `.webp` | Full RGBA | Modern format, efficient compression |

### Unsupported Formats

The following formats are explicitly **not supported** and will result in errors if used:

- **PDF** - Document format, not raster images
- **GIF** - Animated/multi-frame format
- **PSD** - Adobe Photoshop format
- **SVG** - Vector graphics format
- **TIFF** - High-resolution format
- **BMP** - Uncompressed bitmap format

**Format Validation:** Format support is enforced during image processing by the `process_image_url` utility function. See [Image Processing Pipeline](#4.2.1) for technical details on format detection and validation.

**Sources:** [minimax_mcp/server.py:111](), [minimax_mcp/server.py:125]()

---

## Return Value Structure

The `understand_image` tool returns a `TextContent` object containing the VLM analysis result or error message.

### Success Response

On successful analysis, the tool returns:

```python
TextContent(
    type="text",
    text=content  # Analysis result from VLM API
)
```

**Response Structure:**

| Field | Type | Description |
|---|---|---|
| `type` | `str` | Always `"text"` |
| `text` | `str` | Natural language analysis from VLM model |

The `text` field contains the actual content extracted from the VLM API response at [minimax_mcp/server.py:154]().

### Error Response

On error, the tool returns a `TextContent` object with a formatted error message:

```python
TextContent(
    type="text",
    text=f"Failed to perform VLM analysis: {str(e)}"
)
```

This ensures that errors are communicated gracefully to the MCP client without breaking the protocol contract. Error details are discussed in [Error Handling](#error-handling) below.

**Sources:** [minimax_mcp/server.py:160-163](), [minimax_mcp/server.py:166-169]()

---

## Execution Flow Diagram

```mermaid
flowchart TD
    ClientCall["MCP Client Invokes<br/>understand_image()"]
    
    ValidatePrompt{"Validate<br/>prompt parameter"}
    ValidateImage{"Validate<br/>image_source parameter"}
    
    ProcessImage["process_image_url()<br/>Convert to appropriate format"]
    
    BuildPayload["Build API Payload:<br/>{prompt, image_url}"]
    
    APICall["api_client.post()<br/>/v1/coding_plan/vlm"]
    
    ExtractContent{"Extract 'content'<br/>from response"}
    
    CheckContent{"Content<br/>exists?"}
    
    ReturnSuccess["Return TextContent<br/>with analysis text"]
    
    ErrorPrompt["MinimaxRequestError:<br/>Prompt is required"]
    ErrorImage["MinimaxRequestError:<br/>Image source is required"]
    ErrorNoContent["MinimaxRequestError:<br/>No content returned"]
    ErrorAPI["MinimaxAPIError:<br/>API communication failed"]
    
    ReturnError["Return TextContent<br/>with error message"]
    
    ClientCall --> ValidatePrompt
    ValidatePrompt -->|Empty| ErrorPrompt
    ValidatePrompt -->|Valid| ValidateImage
    ValidateImage -->|Empty| ErrorImage
    ValidateImage -->|Valid| ProcessImage
    
    ProcessImage --> BuildPayload
    BuildPayload --> APICall
    
    APICall -->|Success| ExtractContent
    APICall -->|Error| ErrorAPI
    
    ExtractContent --> CheckContent
    CheckContent -->|Yes| ReturnSuccess
    CheckContent -->|No| ErrorNoContent
    
    ErrorPrompt --> ReturnError
    ErrorImage --> ReturnError
    ErrorNoContent --> ReturnError
    ErrorAPI --> ReturnError
    
    ReturnSuccess --> ClientCall
    ReturnError --> ClientCall
```

**Execution Stages:**

1. **Parameter Validation** ([minimax_mcp/server.py:136-139]()): Verify both `prompt` and `image_source` are non-empty
2. **Image Processing** ([minimax_mcp/server.py:142]()): Call `process_image_url()` to normalize the image source
3. **Payload Construction** ([minimax_mcp/server.py:145-148]()): Build JSON payload with prompt and processed image URL
4. **API Communication** ([minimax_mcp/server.py:151]()): POST request to `/v1/coding_plan/vlm` endpoint
5. **Content Extraction** ([minimax_mcp/server.py:154]()): Extract `content` field from API response
6. **Result Validation** ([minimax_mcp/server.py:156-157]()): Ensure content was returned
7. **Response Formation** ([minimax_mcp/server.py:160-163]()): Wrap content in `TextContent` object

**Sources:** [minimax_mcp/server.py:131-169]()

---

## Cost Considerations

⚠️ **IMPORTANT:** Using the `understand_image` tool incurs costs through the MiniMax API.

### Cost Structure

Each invocation of `understand_image` makes a request to the `/v1/coding_plan/vlm` endpoint, which is a paid API service. Costs are incurred based on:

- **Per-request basis:** Each image analysis counts as one API call
- **Image size:** Larger images may consume more processing resources
- **Prompt complexity:** More complex analysis prompts may require additional processing

### Best Practices

To manage costs effectively:

1. **Use intentionally:** Only invoke this tool when image analysis is specifically required by the user
2. **Avoid unnecessary calls:** Don't automatically analyze every image in a conversation
3. **Clear prompts:** Provide specific, focused prompts to get targeted results
4. **Batch analysis:** When analyzing multiple related images, consider whether all analyses are necessary

### Developer Guidance

The tool's description explicitly instructs AI assistants: `"You MUST use this tool whenever you need to analyze, describe, or extract information from an image"` at [minimax_mcp/server.py:107-108](). This ensures the tool is used appropriately while preventing unnecessary invocations.

The server file header at [minimax_mcp/server.py:4-9]() contains a general warning about API costs for all tools.

**Sources:** [minimax_mcp/server.py:4-10](), [README.md:131]()

---

## Integration with Server Components

The `understand_image` tool integrates with multiple server components to provide its functionality:

```mermaid
graph TB
    subgraph "Tool Layer"
        UnderstandImageTool["understand_image()<br/>@mcp.tool function"]
    end
    
    subgraph "Utility Layer"
        ProcessImageURL["process_image_url()<br/>minimax_mcp/utils.py"]
    end
    
    subgraph "API Client Layer"
        APIClient["MinimaxAPIClient<br/>minimax_mcp/client.py"]
        RequestsSession["requests.Session"]
    end
    
    subgraph "Configuration"
        EnvAPIKey["MINIMAX_API_KEY"]
        EnvAPIHost["MINIMAX_API_HOST"]
    end
    
    subgraph "External API"
        VLMEndpoint["/v1/coding_plan/vlm<br/>MiniMax VLM API"]
    end
    
    subgraph "Protocol Layer"
        TextContentType["TextContent<br/>mcp.types"]
    end
    
    UnderstandImageTool -->|"validates parameters"| UnderstandImageTool
    UnderstandImageTool -->|"calls"| ProcessImageURL
    UnderstandImageTool -->|"calls"| APIClient
    UnderstandImageTool -->|"returns"| TextContentType
    
    ProcessImageURL -->|"reads local files<br/>base64 encodes"| ProcessImageURL
    
    APIClient -->|"uses"| RequestsSession
    APIClient -->|"authenticated with"| EnvAPIKey
    APIClient -->|"connects to"| EnvAPIHost
    
    APIClient -->|"POST request"| VLMEndpoint
    VLMEndpoint -->|"JSON response"| APIClient
    
    EnvAPIHost -->|"determines region"| VLMEndpoint
```

### Component Interactions

**process_image_url Utility:**
- Called at [minimax_mcp/server.py:142]()
- Handles format detection, URL validation, local file reading, and base64 encoding
- See [Image Processing Pipeline](#4.2.1) for detailed implementation

**MinimaxAPIClient:**
- Instantiated at [minimax_mcp/server.py:38]() during server initialization
- Provides the `post()` method used at [minimax_mcp/server.py:151]()
- Manages authentication headers and session pooling
- See [API Client](#3.3) for detailed documentation

**Environment Configuration:**
- `MINIMAX_API_KEY` loaded at [minimax_mcp/server.py:28]()
- `MINIMAX_API_HOST` loaded at [minimax_mcp/server.py:29]()
- See [Configuration](#2.2) for setup details

**TextContent Type:**
- Imported from `mcp.types` at [minimax_mcp/server.py:18]()
- Used for both success responses at [minimax_mcp/server.py:160-163]() and error responses at [minimax_mcp/server.py:166-169]()

**Sources:** [minimax_mcp/server.py:14-26](), [minimax_mcp/server.py:28-38](), [minimax_mcp/server.py:131-169]()

---

## Error Handling

The `understand_image` tool implements comprehensive error handling to ensure robust operation and clear error communication.

### Exception Types

```mermaid
graph TB
    TryCatch["try/except block<br/>lines 135-169"]
    
    subgraph "Input Validation Errors"
        EmptyPrompt["Empty prompt<br/>MinimaxRequestError"]
        EmptyImage["Empty image_source<br/>MinimaxRequestError"]
    end
    
    subgraph "Processing Errors"
        ImageProcessError["Image processing failure<br/>in process_image_url()"]
        PayloadError["Payload construction error"]
    end
    
    subgraph "API Communication Errors"
        APIError["API call failure<br/>MinimaxAPIError"]
        NetworkError["Network timeout/connection"]
        AuthError["Authentication failure"]
    end
    
    subgraph "Response Errors"
        NoContent["No content in response<br/>MinimaxRequestError"]
        MalformedResp["Malformed API response"]
    end
    
    subgraph "Error Response"
        TextContentError["TextContent with<br/>error message"]
    end
    
    TryCatch --> EmptyPrompt
    TryCatch --> EmptyImage
    TryCatch --> ImageProcessError
    TryCatch --> PayloadError
    TryCatch --> APIError
    TryCatch --> NetworkError
    TryCatch --> AuthError
    TryCatch --> NoContent
    TryCatch --> MalformedResp
    
    EmptyPrompt --> TextContentError
    EmptyImage --> TextContentError
    ImageProcessError --> TextContentError
    PayloadError --> TextContentError
    APIError --> TextContentError
    NetworkError --> TextContentError
    AuthError --> TextContentError
    NoContent --> TextContentError
    MalformedResp --> TextContentError
```

### Error Scenarios and Messages

| Error Scenario | Exception Type | Error Message | Code Reference |
|---|---|---|---|
| Empty prompt parameter | `MinimaxRequestError` | `"Prompt is required"` | [minimax_mcp/server.py:136-137]() |
| Empty image_source parameter | `MinimaxRequestError` | `"Image source is required"` | [minimax_mcp/server.py:138-139]() |
| Image processing failure | Propagated from `process_image_url` | Various (file not found, invalid format, etc.) | [minimax_mcp/server.py:142]() |
| API communication failure | `MinimaxAPIError` | `"Failed to perform VLM analysis: {error}"` | [minimax_mcp/server.py:165-169]() |
| Empty API response | `MinimaxRequestError` | `"No content returned from VLM API"` | [minimax_mcp/server.py:156-157]() |

### Error Handling Strategy

All errors are caught by the `except MinimaxAPIError` clause at [minimax_mcp/server.py:165](). This includes:

1. **MinimaxAPIError:** Raised for API communication failures (network errors, HTTP errors, authentication failures)
2. **MinimaxRequestError:** Raised for client-side validation failures (inherits from `MinimaxAPIError`)
3. **Other exceptions:** Any unexpected errors are implicitly caught and converted to error responses

The error handling ensures:
- **Protocol compliance:** All errors return valid `TextContent` objects, maintaining MCP protocol compatibility
- **User-friendly messages:** Error text clearly indicates what went wrong
- **No crashes:** The tool never raises unhandled exceptions to the MCP framework

For detailed exception hierarchy and handling strategies, see [Exception Types](#5.1).

**Sources:** [minimax_mcp/server.py:135-169](), [minimax_mcp/exceptions.py]()

---

## Example Usage Scenarios

### Scenario 1: Analyzing a Screenshot from URL

**User Request:** "What does this error message say?"

**Tool Invocation:**
```
understand_image(
    prompt="Extract and explain the error message shown in this screenshot",
    image_source="https://example.com/error-screenshot.png"
)
```

**Expected Flow:**
1. Tool validates both parameters are non-empty
2. `process_image_url()` detects URL format, passes it through directly
3. API payload: `{"prompt": "Extract and explain...", "image_url": "https://example.com/error-screenshot.png"}`
4. VLM API analyzes the image and returns text description
5. Tool returns `TextContent` with the explanation

### Scenario 2: Analyzing a Local File

**User Request:** "Describe what's in this diagram"

**Tool Invocation:**
```
understand_image(
    prompt="Describe the architecture shown in this diagram",
    image_source="/Users/developer/Downloads/architecture-diagram.jpg"
)
```

**Expected Flow:**
1. Tool validates parameters
2. `process_image_url()` reads the local file and base64-encodes it
3. API payload includes base64-encoded image data
4. VLM API processes the encoded image
5. Tool returns architectural description

### Scenario 3: Extracting Code from Screenshot

**User Request:** "What programming language is this code?"

**Tool Invocation:**
```
understand_image(
    prompt="Identify the programming language and describe what this code does",
    image_source="./screenshots/code-snippet.png"
)
```

**Expected Flow:**
1. Relative path is resolved
2. Image is read and encoded
3. VLM analyzes the code screenshot
4. Returns language identification and code explanation

### Scenario 4: Error - Invalid Image Format

**Tool Invocation:**
```
understand_image(
    prompt="Analyze this document",
    image_source="document.pdf"
)
```

**Expected Flow:**
1. Parameters validated successfully
2. `process_image_url()` attempts to read PDF file
3. Format detection fails (PDF not supported)
4. Error propagates to `except` clause
5. Returns `TextContent` with error message

**Sources:** [README.md:139-143](), [README-CN.md:140-144]()

---

## Related Components

For deeper understanding of the `understand_image` tool implementation:

- **[Image Processing Pipeline](#4.2.1):** Technical details of the `process_image_url()` utility function, including format detection, base64 encoding, and file reading logic
- **[understand_image API Call Flow](#4.2.2):** Detailed documentation of payload construction, API request/response format, and content extraction logic
- **[API Client](#3.3):** Documentation of the `MinimaxAPIClient` class used for HTTP communication
- **[Exception Types](#5.1):** Complete reference for `MinimaxAPIError`, `MinimaxRequestError`, and error handling patterns
- **[web_search Tool](#4.1):** Documentation of the companion web search tool

**Sources:** [minimax_mcp/server.py:1-180](), [README.md:1-144]()

---

# Page: Image Processing Pipeline

# Image Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minimax_mcp/server.py](minimax_mcp/server.py)
- [minimax_mcp/utils.py](minimax_mcp/utils.py)

</details>



## Purpose and Scope

This document describes the image processing pipeline used by the `understand_image` tool to prepare images for analysis by the Minimax VLM API. The pipeline handles input normalization, format detection, and base64 encoding to ensure that images from various sources (HTTP URLs, local files, or pre-encoded data) are converted to a standardized format.

For information about the overall `understand_image` tool functionality and API call flow, see [understand_image Tool](#4.2) and [understand_image API Call Flow](#4.2.2).

**Sources:** [minimax_mcp/server.py:131-169](), [minimax_mcp/utils.py:9-84]()

---

## Pipeline Overview

The image processing pipeline is implemented primarily in the `process_image_url` function and is invoked by the `understand_image` tool before making VLM API calls. The pipeline performs three main functions:

1. **Input Normalization**: Strips special prefixes and validates input format
2. **Source Detection**: Determines whether the input is a URL, local file, or base64 data URL
3. **Base64 Encoding**: Converts images to standardized `data:image/{format};base64,{data}` format

**Diagram: Image Processing Pipeline Flow**

```mermaid
flowchart TB
    Input["image_source parameter<br/>(from understand_image call)"]
    
    StripPrefix["Strip @ prefix<br/>utils.py:28-29"]
    
    CheckFormat{"Input format?<br/>utils.py:32-36"}
    
    DataURL["data: prefix detected"]
    Passthrough["Return as-is<br/>utils.py:33"]
    
    HttpURL["http:// or https:// detected"]
    DownloadImage["requests.get(image_url)<br/>utils.py:38-39"]
    DetectHTTP["Detect format from<br/>Content-Type header<br/>utils.py:43-52"]
    EncodeHTTP["base64.b64encode<br/>utils.py:55"]
    FormatHTTP["Build data URL<br/>utils.py:56"]
    
    LocalFile["Local file path"]
    CheckExists["os.path.exists check<br/>utils.py:63-64"]
    ReadFile["Read file binary<br/>utils.py:67-68"]
    DetectLocal["Detect format from<br/>file extension<br/>utils.py:70-77"]
    EncodeLocal["base64.b64encode<br/>utils.py:79"]
    FormatLocal["Build data URL<br/>utils.py:80"]
    
    Output["Return base64 data URL<br/>data:image/{format};base64,{data}"]
    
    Input --> StripPrefix
    StripPrefix --> CheckFormat
    
    CheckFormat -->|"startswith('data:')"| DataURL
    DataURL --> Passthrough
    Passthrough --> Output
    
    CheckFormat -->|"startswith('http://', 'https://')"| HttpURL
    HttpURL --> DownloadImage
    DownloadImage --> DetectHTTP
    DetectHTTP --> EncodeHTTP
    EncodeHTTP --> FormatHTTP
    FormatHTTP --> Output
    
    CheckFormat -->|"else"| LocalFile
    LocalFile --> CheckExists
    CheckExists --> ReadFile
    ReadFile --> DetectLocal
    DetectLocal --> EncodeLocal
    EncodeLocal --> FormatLocal
    FormatLocal --> Output
```

**Sources:** [minimax_mcp/utils.py:9-84](), [minimax_mcp/server.py:141-142]()

---

## Input Types and Handling

The pipeline accepts three distinct input types, each requiring different processing strategies:

| Input Type | Format | Example | Processing Method |
|------------|--------|---------|-------------------|
| HTTP/HTTPS URL | `http://` or `https://` prefix | `https://example.com/image.jpg` | Download via `requests.get`, convert to base64 |
| Base64 Data URL | `data:` prefix | `data:image/png;base64,iVBORw0KGgo...` | Pass through without modification |
| Local File Path | No prefix or filesystem path | `/Users/name/photo.png` or `images/pic.jpg` | Read file, convert to base64 |

### Special Prefix Handling

The pipeline automatically strips the `@` prefix if present at the beginning of the input. This prefix is commonly added by certain MCP clients when referencing file paths.

```
Input:  "@/Users/username/image.png"
After:  "/Users/username/image.png"
```

**Implementation:** [minimax_mcp/utils.py:28-29]()

**Sources:** [minimax_mcp/utils.py:27-29](), [minimax_mcp/server.py:121-124]()

---

## Format Detection Mechanisms

The pipeline employs two different strategies for detecting image format, depending on the input source:

**Diagram: Format Detection Strategy**

```mermaid
flowchart LR
    subgraph "HTTP/HTTPS Source"
        HTTPInput["HTTP URL"]
        ContentType["Read Content-Type<br/>response header"]
        ParseCT["Parse MIME type<br/>utils.py:43-49"]
        HTTPFormat["Set image_format<br/>jpeg, png, or webp"]
    end
    
    subgraph "Local File Source"
        LocalInput["Local file path"]
        Extension["Extract file extension"]
        ParseExt["Check extension<br/>utils.py:72-77"]
        LocalFormat["Set image_format<br/>jpeg, png, or webp"]
    end
    
    HTTPInput --> ContentType
    ContentType --> ParseCT
    ParseCT --> HTTPFormat
    
    LocalInput --> Extension
    Extension --> ParseExt
    ParseExt --> LocalFormat
    
    HTTPFormat --> DefaultJPEG["Default to 'jpeg'<br/>if unrecognized"]
    LocalFormat --> DefaultJPEG
```

### HTTP/HTTPS Format Detection

For remote images, the pipeline inspects the `Content-Type` header from the HTTP response:

**Detection Logic:** [minimax_mcp/utils.py:43-52]()

```
Content-Type: image/jpeg  → format = 'jpeg'
Content-Type: image/png   → format = 'png'
Content-Type: image/webp  → format = 'webp'
Content-Type: (other)     → format = 'jpeg' (default)
```

### Local File Format Detection

For local files, the pipeline examines the file extension:

**Detection Logic:** [minimax_mcp/utils.py:71-77]()

```
.png           → format = 'png'
.webp          → format = 'webp'
.jpg or .jpeg  → format = 'jpeg'
(other)        → format = 'jpeg' (default)
```

**Supported Formats:** Only JPEG, PNG, and WebP are officially supported by the Minimax VLM API.

**Sources:** [minimax_mcp/utils.py:43-77](), [minimax_mcp/server.py:111]()

---

## Base64 Encoding Process

All images, regardless of source, are converted to a standardized base64 data URL format before being sent to the VLM API.

**Diagram: Base64 Encoding Components**

```mermaid
flowchart TB
    subgraph "Input: Binary Image Data"
        HTTPData["image_response.content<br/>utils.py:40"]
        FileData["open(image_url, 'rb').read()<br/>utils.py:67-68"]
    end
    
    subgraph "Encoding Process"
        Binary["Raw binary bytes"]
        B64Encode["base64.b64encode(image_data)<br/>utils.py:55, 79"]
        Decode["decode('utf-8')<br/>Convert bytes to string"]
        B64String["Base64 string"]
    end
    
    subgraph "Data URL Construction"
        Format["image_format variable<br/>(jpeg, png, or webp)"]
        Template["f-string template<br/>data:image/{format};base64,{data}"]
        DataURL["Complete data URL<br/>utils.py:56, 80"]
    end
    
    HTTPData --> Binary
    FileData --> Binary
    
    Binary --> B64Encode
    B64Encode --> Decode
    Decode --> B64String
    
    B64String --> Template
    Format --> Template
    Template --> DataURL
```

### Encoding Implementation

The base64 encoding follows a consistent pattern for both HTTP and local file sources:

1. **Read binary data**: Image content as raw bytes
2. **Encode to base64**: `base64.b64encode(image_data)` produces base64-encoded bytes
3. **Decode to string**: `.decode('utf-8')` converts bytes to UTF-8 string
4. **Format as data URL**: Combine with format and prefix

**Example Output Format:**
```
data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==
```

**Sources:** [minimax_mcp/utils.py:55-56](), [minimax_mcp/utils.py:79-80]()

---

## Error Handling

The pipeline implements comprehensive error handling for each input type:

| Error Condition | Exception Type | Trigger Location | Error Message |
|----------------|----------------|------------------|---------------|
| HTTP download failure | `MinimaxRequestError` | [utils.py:58-59]() | `"Failed to download image from URL: {error}"` |
| Local file not found | `MinimaxRequestError` | [utils.py:63-64]() | `"Local image file does not exist: {path}"` |
| File read failure | `MinimaxRequestError` | [utils.py:82-83]() | `"Failed to read local image file: {error}"` |

**Diagram: Error Handling Flow**

```mermaid
flowchart TB
    HTTPDownload["requests.get(image_url)"]
    HTTPCheck{"Success?"}
    HTTPError["raise MinimaxRequestError<br/>utils.py:59"]
    
    FileCheck["os.path.exists(image_url)"]
    ExistsCheck{"File exists?"}
    NotFoundError["raise MinimaxRequestError<br/>utils.py:64"]
    
    FileRead["open(image_url, 'rb')"]
    ReadCheck{"Success?"}
    IOError["raise MinimaxRequestError<br/>utils.py:83"]
    
    Success["Return base64 data URL"]
    
    HTTPDownload --> HTTPCheck
    HTTPCheck -->|"No"| HTTPError
    HTTPCheck -->|"Yes"| Success
    
    FileCheck --> ExistsCheck
    ExistsCheck -->|"No"| NotFoundError
    ExistsCheck -->|"Yes"| FileRead
    
    FileRead --> ReadCheck
    ReadCheck -->|"No"| IOError
    ReadCheck -->|"Yes"| Success
```

### Error Propagation

Errors raised by `process_image_url` are caught by the `understand_image` tool and converted to `TextContent` responses:

**Error Handling:** [minimax_mcp/server.py:165-169]()

```
try:
    processed_image_url = process_image_url(image_source)
    # ... API call ...
except MinimaxAPIError as e:
    return TextContent(type="text", text=f"Failed to perform VLM analysis: {str(e)}")
```

**Sources:** [minimax_mcp/utils.py:58-83](), [minimax_mcp/server.py:165-169]()

---

## Integration with understand_image Tool

The `process_image_url` function is invoked as a preprocessing step within the `understand_image` tool implementation:

**Diagram: Integration Points**

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Tool as "understand_image tool<br/>server.py:131-169"
    participant Utils as "process_image_url<br/>utils.py:9-84"
    participant API as "MinimaxAPIClient"
    participant VLM as "Minimax VLM API"
    
    Client->>Tool: "Call with prompt + image_source"
    
    Tool->>Tool: "Validate inputs<br/>server.py:136-139"
    
    Tool->>Utils: "process_image_url(image_source)<br/>server.py:142"
    
    Utils->>Utils: "Strip @ prefix"
    Utils->>Utils: "Detect input type"
    
    alt "HTTP/HTTPS URL"
        Utils->>Utils: "Download image"
        Utils->>Utils: "Detect format from Content-Type"
    else "Local file"
        Utils->>Utils: "Read file"
        Utils->>Utils: "Detect format from extension"
    else "Base64 data URL"
        Utils->>Utils: "Pass through"
    end
    
    Utils->>Utils: "Base64 encode (if needed)"
    Utils-->>Tool: "Return data URL"
    
    Tool->>Tool: "Build payload<br/>server.py:145-148"
    Tool->>API: "post('/v1/coding_plan/vlm', json=payload)<br/>server.py:151"
    API->>VLM: "HTTP POST with image_url field"
    VLM-->>API: "Response with content field"
    API-->>Tool: "response_data"
    
    Tool->>Tool: "Extract content<br/>server.py:154"
    Tool-->>Client: "TextContent with analysis"
```

### Payload Construction

The output from `process_image_url` is used directly in the VLM API payload:

**Payload Structure:** [minimax_mcp/server.py:145-148]()

```python
payload = {
    "prompt": prompt,                      # User-provided analysis prompt
    "image_url": processed_image_url       # Base64 data URL from pipeline
}
```

The `image_url` field always contains a base64 data URL in the format `data:image/{format};base64,{data}`, regardless of the original input source.

**Sources:** [minimax_mcp/server.py:141-151](), [minimax_mcp/utils.py:9-84]()

---

## Pipeline Characteristics

### Performance Considerations

| Input Type | Processing Cost | Network Latency | Memory Usage |
|------------|----------------|-----------------|--------------|
| Base64 Data URL | Minimal (pass-through) | None | Low |
| HTTP/HTTPS URL | Moderate (download + encode) | Variable | Moderate |
| Local File | Low (read + encode) | None | Moderate |

### Design Decisions

1. **Standardization**: All images are converted to base64 data URLs to provide a consistent API contract
2. **Format Detection**: Two-strategy approach (header vs extension) handles diverse input sources
3. **Error Isolation**: `MinimaxRequestError` exceptions clearly distinguish client-side processing errors from API errors
4. **Prefix Stripping**: Automatic `@` removal handles quirks from specific MCP client implementations

**Sources:** [minimax_mcp/utils.py:9-84](), [minimax_mcp/server.py:131-169]()

---

# Page: understand_image API Call Flow

# understand_image API Call Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minimax_mcp/client.py](minimax_mcp/client.py)
- [minimax_mcp/server.py](minimax_mcp/server.py)

</details>



This document provides technical details of how the `understand_image` tool constructs Vision Language Model (VLM) API payloads, invokes the Minimax VLM API endpoint, processes responses, and extracts content for return to the MCP client.

For information about image preprocessing and format conversion, see [Image Processing Pipeline](#4.2.1). For general tool parameters and usage examples, see [understand_image Tool](#4.2).

## Scope and Purpose

This page focuses exclusively on the API communication layer of the `understand_image` tool, covering:
- Payload structure and construction
- MinimaxAPIClient integration and HTTP transport
- VLM API endpoint interaction
- Response parsing and content extraction
- Error handling and exception propagation

---

## Complete API Call Flow

The following diagram shows the end-to-end flow from tool invocation through API response processing.

```mermaid
sequenceDiagram
    participant MCP as MCP Client
    participant Tool as understand_image<br/>function
    participant Utils as process_image_url
    participant Client as MinimaxAPIClient
    participant API as Minimax VLM API<br/>/v1/coding_plan/vlm
    
    MCP->>Tool: invoke(prompt, image_source)
    
    rect rgb(240, 240, 240)
        Note over Tool: Input Validation Phase
        Tool->>Tool: validate prompt not empty
        Tool->>Tool: validate image_source not empty
    end
    
    Tool->>Utils: process_image_url(image_source)
    Utils-->>Tool: processed_image_url<br/>(URL or base64 data URI)
    
    rect rgb(240, 240, 240)
        Note over Tool: Payload Construction Phase
        Tool->>Tool: build payload dict:<br/>{prompt, image_url}
    end
    
    Tool->>Client: post("/v1/coding_plan/vlm", json=payload)
    
    rect rgb(240, 240, 240)
        Note over Client,API: HTTP Request Phase
        Client->>Client: construct URL from api_host + endpoint
        Client->>Client: inject Authorization header<br/>inject MM-API-Source header
        Client->>API: POST https://{api_host}/v1/coding_plan/vlm<br/>Content-Type: application/json
        
        alt Success Response
            API-->>Client: HTTP 200<br/>{content: "...", base_resp: {...}}
            Client->>Client: parse JSON response
            Client->>Client: validate base_resp.status_code == 0
            Client-->>Tool: return response_data dict
        else Error Response
            API-->>Client: HTTP 4xx/5xx or API error
            Client->>Client: raise MinimaxAuthError or MinimaxRequestError
            Client-->>Tool: exception propagated
        end
    end
    
    rect rgb(240, 240, 240)
        Note over Tool: Content Extraction Phase
        Tool->>Tool: content = response_data.get("content", "")
        Tool->>Tool: validate content not empty
        Tool->>Tool: create TextContent(text=content)
    end
    
    Tool-->>MCP: TextContent with VLM analysis result
```

**Sources:**
- [minimax_mcp/server.py:131-169]()
- [minimax_mcp/client.py:25-95]()

---

## Payload Construction

The `understand_image` tool builds a minimal JSON payload for the VLM API after image preprocessing.

### Payload Structure

| Field | Type | Required | Description | Source |
|-------|------|----------|-------------|--------|
| `prompt` | string | Yes | User's analysis instruction | Direct parameter |
| `image_url` | string | Yes | Processed image URL or base64 data URI | Output of `process_image_url()` |

### Construction Process

```mermaid
flowchart TD
    Start["understand_image invoked"] --> ValidatePrompt{"prompt empty?"}
    ValidatePrompt -->|Yes| ErrorPrompt["raise MinimaxRequestError"]
    ValidatePrompt -->|No| ValidateImage{"image_source empty?"}
    ValidateImage -->|Yes| ErrorImage["raise MinimaxRequestError"]
    ValidateImage -->|No| ProcessImage["processed_image_url =<br/>process_image_url(image_source)"]
    
    ProcessImage --> BuildPayload["payload = {<br/>&nbsp;&nbsp;'prompt': prompt,<br/>&nbsp;&nbsp;'image_url': processed_image_url<br/>}"]
    
    BuildPayload --> APICall["api_client.post(<br/>&nbsp;&nbsp;'/v1/coding_plan/vlm',<br/>&nbsp;&nbsp;json=payload<br/>)"]
    
    ErrorPrompt --> End["Return error TextContent"]
    ErrorImage --> End
    APICall --> ResponseHandling["Response Processing"]
    
    ResponseHandling --> End
```

The payload construction occurs at [minimax_mcp/server.py:144-148]():

```python
payload = {
    "prompt": prompt,
    "image_url": processed_image_url
}
```

**Key Implementation Details:**

- **No Additional Parameters**: Unlike some vision APIs, the Minimax VLM endpoint uses a minimal payload with only prompt and image URL
- **Image URL Processing**: The `image_url` field receives the output of `process_image_url()`, which may be:
  - An HTTP/HTTPS URL (passed through unchanged)
  - A base64-encoded data URI (for local files)
- **Direct Parameter Mapping**: The `prompt` parameter is passed directly to the API without preprocessing

**Sources:**
- [minimax_mcp/server.py:136-148]()

---

## MinimaxAPIClient Integration

The `understand_image` tool delegates all HTTP communication to the `MinimaxAPIClient` class, which provides session management, authentication, and error handling.

### Client Architecture

```mermaid
graph TB
    Tool["understand_image<br/>function"] --> Post["api_client.post()"]
    
    subgraph MinimaxAPIClient["MinimaxAPIClient Instance"]
        Post --> MakeRequest["_make_request(method, endpoint, **kwargs)"]
        
        Session["requests.Session<br/>+ Authorization header<br/>+ MM-API-Source header"]
        
        MakeRequest --> URLConstruct["url = api_host + endpoint<br/>https://api.minimax.io/v1/coding_plan/vlm"]
        URLConstruct --> Headers["Set Content-Type:<br/>application/json"]
        Headers --> Execute["session.request(POST, url, json=payload)"]
        
        Execute --> RaiseStatus["response.raise_for_status()"]
        RaiseStatus --> ParseJSON["data = response.json()"]
        ParseJSON --> ValidateStatus["validate base_resp.status_code"]
        
        ValidateStatus -->|status_code == 0| Return["return data"]
        ValidateStatus -->|status_code == 1004| AuthError["raise MinimaxAuthError"]
        ValidateStatus -->|status_code == 2038| VerifyError["raise MinimaxRequestError<br/>(verification required)"]
        ValidateStatus -->|other error| RequestError["raise MinimaxRequestError"]
    end
    
    Return --> Tool
    AuthError --> Tool
    VerifyError --> Tool
    RequestError --> Tool
```

**Sources:**
- [minimax_mcp/client.py:7-95]()
- [minimax_mcp/server.py:38]() (client initialization)
- [minimax_mcp/server.py:151]() (API call invocation)

### Authentication Headers

The `MinimaxAPIClient` automatically injects two headers with every request:

| Header | Value | Purpose |
|--------|-------|---------|
| `Authorization` | `Bearer {api_key}` | API authentication |
| `MM-API-Source` | `Minimax-MCP` | Request source identification |

These headers are set during client initialization at [minimax_mcp/client.py:20-23]():

```python
self.session.headers.update({
    'Authorization': f'Bearer {api_key}',
    'MM-API-Source': 'Minimax-MCP'
})
```

**Sources:**
- [minimax_mcp/client.py:10-23]()

---

## Response Processing and Content Extraction

The VLM API returns a structured JSON response containing the analysis result and metadata. The `understand_image` tool extracts only the content field for return to the MCP client.

### Response Structure

```mermaid
graph TB
    APIResponse["VLM API Response<br/>(JSON)"] --> DataDict["response_data dict"]
    
    DataDict --> Content["content field<br/>(string)"]
    DataDict --> BaseResp["base_resp field<br/>(object)"]
    
    BaseResp --> StatusCode["status_code<br/>(int, expected: 0)"]
    BaseResp --> StatusMsg["status_msg<br/>(string)"]
    
    Content --> Extract["Tool extracts:<br/>content = response_data.get('content', '')"]
    Extract --> Validate{"content empty?"}
    
    Validate -->|Yes| ErrorEmpty["raise MinimaxRequestError:<br/>'No content returned from VLM API'"]
    Validate -->|No| Return["return TextContent(text=content)"]
    
    StatusCode --> Checked["Checked by MinimaxAPIClient<br/>during _make_request()"]
```

**Sources:**
- [minimax_mcp/server.py:153-162]()
- [minimax_mcp/client.py:62-84]()

### Content Extraction Logic

The content extraction occurs at [minimax_mcp/server.py:153-162]():

```python
# Extract content from response
content = response_data.get("content", "")

if not content:
    raise MinimaxRequestError("No content returned from VLM API")

# Return the content
return TextContent(
    type="text",
    text=content
)
```

**Key Behaviors:**

- **Safe Dictionary Access**: Uses `.get("content", "")` to avoid KeyError if field is missing
- **Empty Content Validation**: Raises `MinimaxRequestError` if content is empty, treating it as an API failure
- **Direct Text Return**: Unlike `web_search` which returns JSON-serialized data, `understand_image` returns raw text content
- **TextContent Wrapping**: Content is wrapped in MCP's `TextContent` type for protocol compliance

**Sources:**
- [minimax_mcp/server.py:153-163]()

---

## Error Handling Flow

The `understand_image` tool implements multi-layer error handling covering input validation, API communication, and response processing.

```mermaid
flowchart TD
    Start["Tool Invocation"] --> Phase1["Input Validation"]
    
    subgraph Phase1["Input Validation Phase"]
        Check1{"prompt<br/>provided?"}
        Check2{"image_source<br/>provided?"}
        
        Check1 -->|No| Error1["raise MinimaxRequestError:<br/>'Prompt is required'"]
        Check1 -->|Yes| Check2
        Check2 -->|No| Error2["raise MinimaxRequestError:<br/>'Image source is required'"]
        Check2 -->|Yes| Phase2
    end
    
    subgraph Phase2["Image Processing Phase"]
        Process["process_image_url(image_source)"]
        Process -->|FileNotFoundError| Error3["MinimaxRequestError propagated"]
        Process -->|ValueError| Error4["MinimaxRequestError propagated"]
        Process -->|Success| Phase3
    end
    
    subgraph Phase3["API Call Phase"]
        APICall["api_client.post()"]
        APICall -->|HTTP Error| Error5["MinimaxRequestError<br/>(connection/timeout)"]
        APICall -->|Auth Error 1004| Error6["MinimaxAuthError<br/>(invalid API key)"]
        APICall -->|Error 2038| Error7["MinimaxRequestError<br/>(verification needed)"]
        APICall -->|Other API Error| Error8["MinimaxRequestError<br/>(API error code/msg)"]
        APICall -->|Success| Phase4
    end
    
    subgraph Phase4["Response Processing Phase"]
        Extract["Extract content field"]
        Extract -->|Empty content| Error9["raise MinimaxRequestError:<br/>'No content returned'"]
        Extract -->|Content exists| Success["return TextContent(text=content)"]
    end
    
    Error1 --> Catch["try/except MinimaxAPIError"]
    Error2 --> Catch
    Error3 --> Catch
    Error4 --> Catch
    Error5 --> Catch
    Error6 --> Catch
    Error7 --> Catch
    Error8 --> Catch
    Error9 --> Catch
    
    Catch --> ErrorResponse["return TextContent(text=<br/>'Failed to perform VLM analysis: {error}')"]
    
    Success --> End["MCP Client receives result"]
    ErrorResponse --> End
```

### Exception Hierarchy

The error handling relies on catching `MinimaxAPIError`, which is the base class for all Minimax-specific exceptions:

| Exception Type | Raised When | Handled By |
|----------------|-------------|------------|
| `MinimaxRequestError` | Input validation failure, empty response, client-side errors | `try/except` at [minimax_mcp/server.py:165-169]() |
| `MinimaxAuthError` | Authentication failure (status_code 1004) | Subclass of `MinimaxAPIError`, caught by same handler |
| `MinimaxAPIError` (base) | Any API communication error | Explicit catch at [minimax_mcp/server.py:165]() |

**Sources:**
- [minimax_mcp/server.py:135-169]()
- [minimax_mcp/client.py:66-82]()
- [minimax_mcp/exceptions.py]() (exception definitions)

### Error Response Format

All errors are converted to `TextContent` responses with descriptive messages at [minimax_mcp/server.py:166-169]():

```python
except MinimaxAPIError as e:
    return TextContent(
        type="text",
        text=f"Failed to perform VLM analysis: {str(e)}"
    )
```

This ensures that:
- Errors don't crash the MCP server process
- MCP clients receive parseable error messages
- Exception details are preserved in the error string
- The MCP protocol contract (returning `TextContent`) is maintained

**Sources:**
- [minimax_mcp/server.py:165-169]()

---

## API Endpoint Details

### Endpoint Specification

| Property | Value |
|----------|-------|
| **Endpoint Path** | `/v1/coding_plan/vlm` |
| **HTTP Method** | POST |
| **Content-Type** | `application/json` |
| **Full URL** | `{api_host}/v1/coding_plan/vlm` |

Where `api_host` is configured via the `MINIMAX_API_HOST` environment variable and defaults to:
- International: `https://api.minimax.io`
- Mainland China: `https://api.minimaxi.com`

### Request/Response Contract

**Request:**
```json
{
  "prompt": "Describe the contents of this image",
  "image_url": "https://example.com/image.jpg"
}
```

**Successful Response:**
```json
{
  "content": "The image shows...",
  "base_resp": {
    "status_code": 0,
    "status_msg": "success"
  }
}
```

**Error Response:**
```json
{
  "content": "",
  "base_resp": {
    "status_code": 1004,
    "status_msg": "invalid api key"
  }
}
```

**Sources:**
- [minimax_mcp/server.py:151]() (endpoint invocation)
- [minimax_mcp/client.py:45-84]() (request/response handling)

---

## Data Flow Summary

The complete data flow from tool invocation to response can be summarized as follows:

```mermaid
graph LR
    Input["MCP Client<br/>prompt + image_source"] --> Validate["Input Validation"]
    Validate --> Process["Image Processing<br/>process_image_url()"]
    Process --> Payload["Payload Construction<br/>{prompt, image_url}"]
    Payload --> HTTP["HTTP POST Request<br/>MinimaxAPIClient"]
    HTTP --> API["Minimax VLM API<br/>/v1/coding_plan/vlm"]
    API --> Response["JSON Response<br/>{content, base_resp}"]
    Response --> Extract["Content Extraction<br/>response_data.get('content')"]
    Extract --> Wrap["TextContent Wrapping"]
    Wrap --> Output["MCP Client<br/>analysis result"]
    
    HTTP -.->|error| ErrorHandler["Exception Handler"]
    Extract -.->|empty| ErrorHandler
    ErrorHandler -.-> ErrorOutput["Error TextContent"]
    ErrorOutput -.-> Output
```

**Sources:**
- [minimax_mcp/server.py:131-169]() (complete flow implementation)

---

## Performance Considerations

### Synchronous Execution

The `understand_image` tool executes synchronously:
- Blocks until API response is received
- No timeout configuration (relies on `requests` library defaults)
- No retry logic for failed requests

### Cost Implications

As noted in the tool description at [minimax_mcp/server.py:105-109](), the VLM API incurs costs per invocation. The tool decorator includes a cost warning that instructs the MCP client to only invoke this tool when explicitly needed.

**Sources:**
- [minimax_mcp/server.py:104-130]() (tool definition with cost warning)

---

# Page: Error Handling

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minimax_mcp/client.py](minimax_mcp/client.py)
- [minimax_mcp/exceptions.py](minimax_mcp/exceptions.py)
- [minimax_mcp/server.py](minimax_mcp/server.py)

</details>



## Purpose and Scope

This page documents the error handling architecture of the minimax-coding-plan-mcp server. It covers the custom exception hierarchy, error detection and propagation strategies across different system layers, and how errors are ultimately formatted for MCP clients. For detailed information about specific exception types and their meanings, see [Exception Types](#5.1). For practical troubleshooting guidance and common error scenarios, see [Common Issues and Troubleshooting](#5.2).

The error handling system ensures that failures at any layer—startup validation, API communication, or tool execution—are properly captured, categorized, and reported to MCP clients in a consistent format.

---

## Error Handling Philosophy

The system employs a multi-layered error handling strategy:

1. **Early Validation**: Critical configuration errors are detected at startup before the server begins accepting requests
2. **Type-Safe Exceptions**: Custom exception hierarchy provides semantic clarity about error sources
3. **API Error Translation**: HTTP and API-specific errors are translated to domain exceptions
4. **Protocol Compliance**: All errors are converted to `TextContent` responses to maintain MCP protocol contracts

This approach ensures that errors are caught as early as possible and always result in actionable feedback to the client.

---

## Exception Hierarchy

The system defines a custom exception hierarchy rooted at `MinimaxAPIError`:

**Exception Class Diagram**

```mermaid
classDiagram
    class Exception {
        <<builtin>>
    }
    
    class MinimaxAPIError {
        +str message
        Base exception for all API errors
    }
    
    class MinimaxAuthError {
        +str message
        Authentication failures
    }
    
    class MinimaxRequestError {
        +str message
        Request validation and API errors
    }
    
    class MinimaxTimeoutError {
        +str message
        Timeout errors
    }
    
    class MinimaxValidationError {
        +str message
        Input validation errors
    }
    
    class MinimaxMcpError {
        +str message
        MCP-specific errors
    }
    
    Exception <|-- MinimaxAPIError
    MinimaxAPIError <|-- MinimaxAuthError
    MinimaxAPIError <|-- MinimaxRequestError
    MinimaxAPIError <|-- MinimaxTimeoutError
    MinimaxAPIError <|-- MinimaxValidationError
    MinimaxAPIError <|-- MinimaxMcpError
```

**Sources:** [minimax_mcp/exceptions.py:1-25]()

| Exception Class | Purpose | Typical Causes |
|----------------|---------|----------------|
| `MinimaxAPIError` | Base class for all custom exceptions | Never raised directly |
| `MinimaxAuthError` | Authentication and authorization failures | Invalid API key, regional mismatch, expired credentials |
| `MinimaxRequestError` | Request validation and API errors | Missing parameters, invalid formats, API error responses |
| `MinimaxTimeoutError` | Network or API timeouts | Slow network, API overload |
| `MinimaxValidationError` | Input validation failures | Type errors, format violations |
| `MinimaxMcpError` | MCP protocol violations | Internal server errors |

---

## Error Handling Layers

The system implements error handling at three distinct layers, each with specific responsibilities:

**Error Handling Layer Architecture**

```mermaid
graph TB
    subgraph "Layer 1: Startup Validation"
        StartupCheck["Startup Validation<br/>(server.py:28-35)"]
        EnvCheck{"API Key & Host<br/>Present?"}
        ValueError["ValueError<br/>Server exits"]
    end
    
    subgraph "Layer 2: API Client Layer"
        APIRequest["MinimaxAPIClient._make_request<br/>(client.py:25-88)"]
        HTTPCheck{"HTTP<br/>Status OK?"}
        StatusCheck{"base_resp<br/>status_code?"}
        AuthError["MinimaxAuthError<br/>(1004)"]
        ReqError["MinimaxRequestError<br/>(other codes)"]
        NetError["requests.RequestException"]
        NetErrorConvert["MinimaxRequestError"]
    end
    
    subgraph "Layer 3: Tool Layer"
        ToolExec["Tool Execution<br/>(web_search/understand_image)"]
        InputValidation{"Input<br/>Valid?"}
        APICall["api_client.post()"]
        CatchError["except MinimaxAPIError"]
        TextResponse["TextContent<br/>(error message)"]
    end
    
    subgraph "MCP Client"
        Client["MCP Client"]
    end
    
    StartupCheck --> EnvCheck
    EnvCheck -->|No| ValueError
    EnvCheck -->|Yes| Client
    
    Client -->|Tool Call| ToolExec
    ToolExec --> InputValidation
    InputValidation -->|No| ReqError
    InputValidation -->|Yes| APICall
    
    APICall --> APIRequest
    APIRequest --> HTTPCheck
    HTTPCheck -->|No| NetError
    NetError --> NetErrorConvert
    NetErrorConvert --> CatchError
    
    HTTPCheck -->|Yes| StatusCheck
    StatusCheck -->|1004| AuthError
    StatusCheck -->|Other| ReqError
    StatusCheck -->|0| ToolExec
    
    AuthError --> CatchError
    ReqError --> CatchError
    CatchError --> TextResponse
    TextResponse --> Client
```

**Sources:** [minimax_mcp/server.py:28-35](), [minimax_mcp/client.py:25-88](), [minimax_mcp/server.py:79-101](), [minimax_mcp/server.py:135-169]()

---

## Layer 1: Startup Validation

The server performs critical validation during initialization before entering the main event loop. This prevents the server from starting in an invalid state.

**Validation Checks:**

```python
# Environment variable validation
api_key = os.getenv(ENV_MINIMAX_API_KEY)
api_host = os.getenv(ENV_MINIMAX_API_HOST)

if not api_key:
    raise ValueError("MINIMAX_API_KEY environment variable is required")
if not api_host:
    raise ValueError("MINIMAX_API_HOST environment variable is required")
```

**Behavior:** If validation fails, a `ValueError` is raised, the Python interpreter prints the error message, and the process exits with a non-zero status code. The MCP client typically detects this as a server startup failure.

**Sources:** [minimax_mcp/server.py:28-35]()

---

## Layer 2: API Client Error Translation

The `MinimaxAPIClient` class handles all communication with Minimax backend APIs and translates various failure modes into typed exceptions.

**API Error Code Mapping**

```mermaid
graph LR
    subgraph "HTTP Layer"
        HTTPReq["HTTP Request"]
        HTTPSuccess{"Status<br/>2xx?"}
        HTTPError["requests.HTTPError"]
    end
    
    subgraph "API Response Layer"
        ParseJSON["Parse JSON"]
        CheckStatus{"base_resp<br/>status_code"}
        Success["status_code=0<br/>Return data"]
    end
    
    subgraph "Exception Mapping"
        Code1004["1004: Invalid API Key"]
        Code2038["2038: Real-name verification"]
        OtherCodes["Other codes"]
        
        AuthEx["MinimaxAuthError"]
        ReqEx1["MinimaxRequestError<br/>(verification)"]
        ReqEx2["MinimaxRequestError<br/>(generic)"]
    end
    
    HTTPReq --> HTTPSuccess
    HTTPSuccess -->|Yes| ParseJSON
    HTTPSuccess -->|No| HTTPError
    HTTPError --> ReqEx2
    
    ParseJSON --> CheckStatus
    CheckStatus -->|0| Success
    CheckStatus -->|1004| Code1004
    CheckStatus -->|2038| Code2038
    CheckStatus -->|Other| OtherCodes
    
    Code1004 --> AuthEx
    Code2038 --> ReqEx1
    OtherCodes --> ReqEx2
```

**Sources:** [minimax_mcp/client.py:56-87]()

**Error Code Translation Table:**

| Status Code | Error Type | Exception | Message Content |
|------------|-----------|-----------|-----------------|
| `0` | Success | None | Returns data normally |
| `1004` | Authentication failure | `MinimaxAuthError` | "API Error: {msg}, please check your API key and API host. Trace-Id: {id}" |
| `2038` | Real-name verification required | `MinimaxRequestError` | "API Error: {msg}, should complete real-name verification..." |
| Other | API error | `MinimaxRequestError` | "API Error: {code}-{msg} Trace-Id: {id}" |
| N/A | HTTP/Network error | `MinimaxRequestError` | "Request failed: {error}" |

**Implementation Details:**

The `_make_request` method [minimax_mcp/client.py:25-88]() implements a three-stage error detection process:

1. **HTTP Status Check** [minimax_mcp/client.py:60](): Uses `response.raise_for_status()` to detect HTTP-level errors
2. **API Status Code Check** [minimax_mcp/client.py:66](): Examines `base_resp.status_code` in response JSON
3. **Network Exception Handling** [minimax_mcp/client.py:86-87](): Catches `requests.exceptions.RequestException`

**Sources:** [minimax_mcp/client.py:25-88]()

---

## Layer 3: Tool-Level Error Handling

MCP tools catch all `MinimaxAPIError` exceptions and convert them to `TextContent` responses. This ensures the MCP protocol contract is maintained—tools always return `TextContent`, never raise exceptions to the MCP framework.

**Tool Error Handling Pattern**

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Tool as web_search/understand_image
    participant Validation as Input Validation
    participant APIClient as MinimaxAPIClient
    participant API as Minimax API
    
    Client->>Tool: Call tool with parameters
    
    Tool->>Validation: Check required parameters
    alt Invalid input
        Validation->>Validation: raise MinimaxRequestError
        Note over Validation: "Query is required"<br/>"Prompt is required"
    end
    
    Tool->>APIClient: api_client.post(endpoint, payload)
    APIClient->>API: HTTP POST
    
    alt API Error
        API-->>APIClient: Error response
        APIClient->>APIClient: raise MinimaxAuthError/RequestError
    else Network Error
        APIClient->>APIClient: catch RequestException<br/>raise MinimaxRequestError
    end
    
    APIClient-->>Tool: Exception propagated
    Tool->>Tool: except MinimaxAPIError as e
    Tool->>Client: TextContent(text="Failed to perform...: {e}")
```

**Sources:** [minimax_mcp/server.py:79-101](), [minimax_mcp/server.py:135-169]()

**Error Handling Code Examples:**

### web_search Tool

```python
try:
    if not query:
        raise MinimaxRequestError("Query is required")
    
    payload = {"q": query}
    response_data = api_client.post("/v1/coding_plan/search", json=payload)
    return TextContent(type="text", text=json.dumps(response_data, ...))
    
except MinimaxAPIError as e:
    return TextContent(type="text", text=f"Failed to perform search: {str(e)}")
```

**Sources:** [minimax_mcp/server.py:79-101]()

### understand_image Tool

```python
try:
    if not prompt:
        raise MinimaxRequestError("Prompt is required")
    if not image_source:
        raise MinimaxRequestError("Image source is required")
    
    processed_image_url = process_image_url(image_source)
    payload = {"prompt": prompt, "image_url": processed_image_url}
    response_data = api_client.post("/v1/coding_plan/vlm", json=payload)
    
    content = response_data.get("content", "")
    if not content:
        raise MinimaxRequestError("No content returned from VLM API")
    
    return TextContent(type="text", text=content)
    
except MinimaxAPIError as e:
    return TextContent(type="text", text=f"Failed to perform VLM analysis: {str(e)}")
```

**Sources:** [minimax_mcp/server.py:135-169]()

---

## Error Response Format

All errors returned to MCP clients follow a consistent `TextContent` structure:

**TextContent Error Response Structure**

```json
{
  "type": "text",
  "text": "Failed to perform <operation>: <error message>"
}
```

**Error Message Patterns:**

| Operation | Error Message Format | Example |
|-----------|---------------------|---------|
| Web Search | `"Failed to perform search: {error}"` | `"Failed to perform search: API Error: 1004-Invalid API Key Trace-Id: abc123"` |
| Image Understanding | `"Failed to perform VLM analysis: {error}"` | `"Failed to perform VLM analysis: Request failed: Connection timeout"` |
| Startup | Process exits before client connection | N/A - Client sees server startup failure |

**Sources:** [minimax_mcp/server.py:97-101](), [minimax_mcp/server.py:165-169]()

---

## Error Propagation Flow

**Complete Error Propagation Diagram**

```mermaid
graph TB
    subgraph "Error Sources"
        EnvMissing["Missing ENV vars"]
        InvalidInput["Invalid tool input"]
        HTTPError["HTTP errors"]
        APIError["API error codes"]
        NetworkError["Network failures"]
    end
    
    subgraph "Detection Points"
        StartupVal["Startup Validation<br/>(server.py:32-35)"]
        ToolVal["Tool Input Validation<br/>(server.py:80-81, 136-139)"]
        HTTPHandler["HTTP Status Check<br/>(client.py:60)"]
        StatusHandler["API Status Check<br/>(client.py:66-82)"]
        NetHandler["Network Exception Catch<br/>(client.py:86-87)"]
    end
    
    subgraph "Exception Types"
        VE["ValueError"]
        MRE["MinimaxRequestError"]
        MAE["MinimaxAuthError"]
        MRE2["MinimaxRequestError"]
    end
    
    subgraph "Response Layer"
        ProcessExit["Process Exit"]
        ToolCatch["Tool Exception Handler<br/>(server.py:97-101, 165-169)"]
        TextResp["TextContent<br/>error message"]
    end
    
    subgraph "MCP Client"
        ClientError["Client Receives Error"]
    end
    
    EnvMissing --> StartupVal --> VE --> ProcessExit --> ClientError
    InvalidInput --> ToolVal --> MRE --> ToolCatch
    HTTPError --> HTTPHandler --> MRE2 --> ToolCatch
    APIError --> StatusHandler --> MAE --> ToolCatch
    APIError --> StatusHandler --> MRE2 --> ToolCatch
    NetworkError --> NetHandler --> MRE2 --> ToolCatch
    ToolCatch --> TextResp --> ClientError
```

**Sources:** [minimax_mcp/server.py:28-35](), [minimax_mcp/server.py:79-101](), [minimax_mcp/server.py:135-169](), [minimax_mcp/client.py:56-87]()

---

## Error Context Enrichment

The system enriches error messages with contextual information to aid debugging:

**Trace ID Inclusion**

All API errors include the `Trace-Id` header from the Minimax API response, which can be used for support inquiries:

```python
raise MinimaxAuthError(
    f"API Error: {base_resp.get('status_msg')}, "
    f"please check your API key and API host. "
    f"Trace-Id: {response.headers.get('Trace-Id')}"
)
```

**Sources:** [minimax_mcp/client.py:69-72]()

**Error Message Components:**

| Component | Example | Purpose |
|-----------|---------|---------|
| Error prefix | `"Failed to perform search:"` | Identifies failing operation |
| Error type | `"API Error: 1004-Invalid API Key"` | Categorizes the error |
| Guidance | `"please check your API key and API host"` | Suggests remediation |
| Trace ID | `"Trace-Id: a1b2c3d4"` | Enables support debugging |

---

## Error Handling Best Practices

The codebase follows these error handling principles:

1. **Fail Fast**: Startup validation catches configuration errors before accepting requests
2. **Type Safety**: Custom exception types provide semantic clarity
3. **Context Preservation**: Original error messages and trace IDs are preserved
4. **Protocol Compliance**: All tool errors return `TextContent`, never propagate exceptions
5. **Graceful Degradation**: Errors are informative but never expose sensitive data

**Error Handling Anti-Patterns Avoided:**

- ❌ Silent failures (all errors produce visible feedback)
- ❌ Generic exception catching (specific exception types are used)
- ❌ Error swallowing (errors are always reported to the client)
- ❌ Sensitive data exposure (API keys are never included in error messages)

**Sources:** [minimax_mcp/server.py:1-180](), [minimax_mcp/client.py:1-95]()

---

# Page: Exception Types

# Exception Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minimax_mcp/client.py](minimax_mcp/client.py)
- [minimax_mcp/exceptions.py](minimax_mcp/exceptions.py)
- [minimax_mcp/server.py](minimax_mcp/server.py)

</details>



This document catalogs all custom exception classes defined in the `minimax-coding-plan-mcp` codebase, their inheritance hierarchy, the specific conditions that trigger each exception type, and how they propagate through the system. This is a technical reference for understanding error conditions in the API client and server components.

For guidance on resolving common errors and troubleshooting specific failure scenarios, see [Common Issues and Troubleshooting](#5.2).

---

## Exception Hierarchy

The codebase defines a hierarchical exception structure rooted at `MinimaxAPIError`, which serves as the base exception for all Minimax API-related errors. All custom exceptions inherit from this base class, enabling broad exception catching when needed.

```mermaid
graph TB
    Exception["Exception<br/>(Python built-in)"]
    MinimaxAPIError["MinimaxAPIError<br/>minimax_mcp/exceptions.py:3-5"]
    MinimaxAuthError["MinimaxAuthError<br/>minimax_mcp/exceptions.py:7-9"]
    MinimaxRequestError["MinimaxRequestError<br/>minimax_mcp/exceptions.py:11-13"]
    MinimaxTimeoutError["MinimaxTimeoutError<br/>minimax_mcp/exceptions.py:15-17"]
    MinimaxValidationError["MinimaxValidationError<br/>minimax_mcp/exceptions.py:19-21"]
    MinimaxMcpError["MinimaxMcpError<br/>minimax_mcp/exceptions.py:23-24"]
    
    Exception --> MinimaxAPIError
    MinimaxAPIError --> MinimaxAuthError
    MinimaxAPIError --> MinimaxRequestError
    MinimaxAPIError --> MinimaxTimeoutError
    MinimaxAPIError --> MinimaxValidationError
    MinimaxAPIError --> MinimaxMcpError
```

**Sources:** [minimax_mcp/exceptions.py:1-25]()

---

## Exception Type Definitions

### MinimaxAPIError

**Purpose:** Base exception class for all Minimax API-related errors.

**Location:** [minimax_mcp/exceptions.py:3-5]()

**Inheritance:** Inherits from Python's built-in `Exception` class.

**Usage Pattern:** This exception is typically caught in broad exception handlers to intercept any Minimax API error, regardless of specific type. In the server implementation, tool functions catch `MinimaxAPIError` to provide unified error responses.

```python
# Exception handler in server.py
except MinimaxAPIError as e:
    return TextContent(type="text", text=f"Failed to perform search: {str(e)}")
```

**Sources:** [minimax_mcp/exceptions.py:3-5](), [minimax_mcp/server.py:97-101]()

---

### MinimaxAuthError

**Purpose:** Represents authentication and authorization failures when communicating with the Minimax API.

**Location:** [minimax_mcp/exceptions.py:7-9]()

**Inheritance:** `MinimaxAPIError` → `Exception`

**Trigger Conditions:**

| Condition | Status Code | Raised At | Description |
|-----------|-------------|-----------|-------------|
| Invalid API Key | 1004 | [minimax_mcp/client.py:68-72]() | API key is invalid or does not match the API host region |
| Authentication Failure | 1004 | [minimax_mcp/client.py:68-72]() | Bearer token authentication failed |

**Error Message Format:**
```
API Error: {status_msg}, please check your API key and API host.
Trace-Id: {trace_id}
```

The error message includes the Minimax API's `status_msg` field and the `Trace-Id` response header for debugging purposes.

**Sources:** [minimax_mcp/exceptions.py:7-9](), [minimax_mcp/client.py:68-72]()

---

### MinimaxRequestError

**Purpose:** Represents errors related to malformed requests, validation failures, API-level errors (excluding authentication), and network failures.

**Location:** [minimax_mcp/exceptions.py:11-13]()

**Inheritance:** `MinimaxAPIError` → `Exception`

**Trigger Conditions:**

| Condition | Raised At | Description |
|-----------|-----------|-------------|
| Missing Query Parameter | [minimax_mcp/server.py:81]() | Empty or missing `query` parameter in `web_search` tool |
| Missing Prompt Parameter | [minimax_mcp/server.py:137]() | Empty or missing `prompt` parameter in `understand_image` tool |
| Missing Image Source | [minimax_mcp/server.py:139]() | Empty or missing `image_source` parameter in `understand_image` tool |
| No VLM Content Returned | [minimax_mcp/server.py:157]() | VLM API response contains empty `content` field |
| Real-Name Verification Required | [minimax_mcp/client.py:74-77]() | API status code 2038, user must complete verification on platform |
| Generic API Error | [minimax_mcp/client.py:79-82]() | Any non-zero status code other than 1004 or 2038 |
| Network Request Failure | [minimax_mcp/client.py:86-87]() | Underlying `requests.exceptions.RequestException` caught |

**Error Message Formats:**

For validation errors:
```
Query is required
Prompt is required
Image source is required
No content returned from VLM API
```

For API errors:
```
API Error: {status_code}-{status_msg} Trace-Id: {trace_id}
API Error: {status_msg}, should complete real-name verification on the open-platform(https://platform.minimaxi.com/user-center/basic-information).Trace-Id: {trace_id}
```

For network errors:
```
Request failed: {exception_message}
```

**Sources:** [minimax_mcp/exceptions.py:11-13](), [minimax_mcp/server.py:81,137,139,157](), [minimax_mcp/client.py:74-77,79-82,86-87]()

---

### MinimaxTimeoutError

**Purpose:** Represents timeout errors during API communication.

**Location:** [minimax_mcp/exceptions.py:15-17]()

**Inheritance:** `MinimaxAPIError` → `Exception`

**Current Usage:** This exception is defined but not currently raised anywhere in the codebase. It is reserved for future timeout handling implementation.

**Sources:** [minimax_mcp/exceptions.py:15-17]()

---

### MinimaxValidationError

**Purpose:** Represents validation errors for input data or configuration.

**Location:** [minimax_mcp/exceptions.py:19-21]()

**Inheritance:** `MinimaxAPIError` → `Exception`

**Current Usage:** This exception is defined but not currently raised anywhere in the codebase. Parameter validation errors currently raise `MinimaxRequestError` instead. This exception type is reserved for potential future use for more specific validation error handling.

**Sources:** [minimax_mcp/exceptions.py:19-21]()

---

### MinimaxMcpError

**Purpose:** MCP-specific errors that don't fit other categories.

**Location:** [minimax_mcp/exceptions.py:23-24]()

**Inheritance:** `MinimaxAPIError` → `Exception`

**Current Usage:** This exception is defined but not currently raised anywhere in the codebase. It is reserved for future MCP protocol-specific error conditions.

**Sources:** [minimax_mcp/exceptions.py:23-24]()

---

## Exception Raising Sites

The following diagram maps exception types to the specific code locations where they are instantiated and raised:

```mermaid
graph LR
    subgraph "minimax_mcp/server.py"
        web_search_tool["web_search()<br/>lines 76-101"]
        understand_image_tool["understand_image()<br/>lines 131-169"]
        
        web_search_validation["Query validation<br/>line 81"]
        image_validation["Input validation<br/>lines 137-139"]
        image_content_check["VLM content check<br/>line 157"]
    end
    
    subgraph "minimax_mcp/client.py"
        make_request["_make_request()<br/>lines 25-87"]
        
        status_1004["status_code == 1004<br/>lines 68-72"]
        status_2038["status_code == 2038<br/>lines 74-77"]
        status_other["status_code != 0<br/>lines 79-82"]
        request_exception["RequestException<br/>lines 86-87"]
    end
    
    subgraph "Exception Types"
        MinimaxRequestError["MinimaxRequestError"]
        MinimaxAuthError["MinimaxAuthError"]
    end
    
    web_search_validation -->|"raises"| MinimaxRequestError
    image_validation -->|"raises"| MinimaxRequestError
    image_content_check -->|"raises"| MinimaxRequestError
    
    status_1004 -->|"raises"| MinimaxAuthError
    status_2038 -->|"raises"| MinimaxRequestError
    status_other -->|"raises"| MinimaxRequestError
    request_exception -->|"raises"| MinimaxRequestError
    
    web_search_tool -.->|"validates input"| web_search_validation
    understand_image_tool -.->|"validates input"| image_validation
    understand_image_tool -.->|"checks response"| image_content_check
    
    web_search_tool -->|"calls"| make_request
    understand_image_tool -->|"calls"| make_request
```

**Sources:** [minimax_mcp/server.py:76-101,131-169](), [minimax_mcp/client.py:25-87]()

---

## Exception Propagation and Handling

The system implements a consistent exception handling pattern across both tools (`web_search` and `understand_image`):

### Exception Flow Pattern

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Tool as "Tool Function<br/>(web_search/understand_image)"
    participant Validation as "Input Validation"
    participant APIClient as "MinimaxAPIClient"
    participant API as "Minimax API"
    
    Client->>Tool: "Invoke tool with parameters"
    
    Tool->>Validation: "Validate parameters"
    
    alt Validation Failure
        Validation-->>Validation: "raise MinimaxRequestError"
        Validation-->>Tool: "Exception propagates"
        Tool-->>Tool: "except MinimaxAPIError"
        Tool-->>Client: "TextContent(error message)"
    end
    
    alt Validation Success
        Tool->>APIClient: "post(endpoint, payload)"
        APIClient->>API: "HTTP POST request"
        
        alt Authentication Error
            API-->>APIClient: "status_code: 1004"
            APIClient-->>APIClient: "raise MinimaxAuthError"
            APIClient-->>Tool: "Exception propagates"
            Tool-->>Tool: "except MinimaxAPIError"
            Tool-->>Client: "TextContent(error message)"
        end
        
        alt Request Error
            API-->>APIClient: "status_code: 2038 or other"
            APIClient-->>APIClient: "raise MinimaxRequestError"
            APIClient-->>Tool: "Exception propagates"
            Tool-->>Tool: "except MinimaxAPIError"
            Tool-->>Client: "TextContent(error message)"
        end
        
        alt Network Error
            API--XAPIClient: "Network failure"
            APIClient-->>APIClient: "raise MinimaxRequestError"
            APIClient-->>Tool: "Exception propagates"
            Tool-->>Tool: "except MinimaxAPIError"
            Tool-->>Client: "TextContent(error message)"
        end
        
        alt Success
            API-->>APIClient: "status_code: 0"
            APIClient-->>Tool: "Return data dict"
            Tool-->>Client: "TextContent(success data)"
        end
    end
```

**Sources:** [minimax_mcp/server.py:76-101,131-169](), [minimax_mcp/client.py:25-87]()

---

## Exception Handling Implementation

### Tool-Level Exception Handling

Both tools implement identical exception handling patterns at [minimax_mcp/server.py:97-101]() and [minimax_mcp/server.py:165-169]():

```python
try:
    # Tool logic
    ...
except MinimaxAPIError as e:
    return TextContent(
        type="text",
        text=f"Failed to perform {operation}: {str(e)}"
    )
```

This pattern catches all `MinimaxAPIError` subclasses, ensuring that authentication errors (`MinimaxAuthError`), request errors (`MinimaxRequestError`), and any future exception types are uniformly converted to `TextContent` responses that MCP clients can display to users.

**Key Design Decision:** The handler catches the base `MinimaxAPIError` class rather than specific subclasses. This design provides forward compatibility—if new exception types are added later, they will automatically be handled by existing exception handlers.

**Sources:** [minimax_mcp/server.py:97-101,165-169]()

---

## Exception Usage Summary

| Exception Type | Currently Raised | Primary Use Case |
|----------------|------------------|------------------|
| `MinimaxAPIError` | No (base class) | Caught in exception handlers to intercept all API errors |
| `MinimaxAuthError` | Yes | Status code 1004 from API (invalid credentials) |
| `MinimaxRequestError` | Yes | Input validation, API errors (2038, other), network failures |
| `MinimaxTimeoutError` | No | Reserved for future timeout handling |
| `MinimaxValidationError` | No | Reserved for future validation-specific errors |
| `MinimaxMcpError` | No | Reserved for future MCP protocol errors |

**Sources:** [minimax_mcp/exceptions.py:1-25](), [minimax_mcp/client.py:1-95](), [minimax_mcp/server.py:1-180]()

---

# Page: Common Issues and Troubleshooting

# Common Issues and Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-CN.md](README-CN.md)
- [README.md](README.md)
- [minimax_mcp/server.py](minimax_mcp/server.py)

</details>



This page provides practical solutions to frequently encountered issues when deploying and operating the minimax-coding-plan-mcp server. It covers configuration errors, authentication failures, runtime exceptions, and environment-specific problems. For detailed information about the exception hierarchy and error types raised by the system, see [Exception Types](#5.1). For general configuration guidance, refer to [Configuration](#2.2) and [Regional API Setup](#2.4).

---

## Regional API Key/Host Mismatch

The most common issue encountered by users is regional misalignment between `MINIMAX_API_KEY` and `MINIMAX_API_HOST`. MiniMax operates two completely separate infrastructures with incompatible credentials.

### Symptom

```
API Error: invalid api key
```

Or in server logs:

```
MinimaxAuthError: Invalid API key
```

### Root Cause

API keys issued by one regional platform are cryptographically bound to that region's backend infrastructure. Cross-regional authentication is rejected by design.

### Regional Configuration Matrix

| Region | API Key Source | Required Host | Compatibility |
|--------|---------------|---------------|---------------|
| **International** | [minimax.io/platform](https://www.minimax.io/platform/user-center/basic-information/interface-key) | `https://api.minimax.io` | ❌ NOT compatible with `api.minimaxi.com` |
| **Mainland China** | [platform.minimaxi.com](https://platform.minimaxi.com/user-center/basic-information/interface-key) | `https://api.minimaxi.com` | ❌ NOT compatible with `api.minimax.io` |

### Regional Matching Validation Flow

```mermaid
flowchart TD
    Start["Server Startup"]
    LoadKey["Load MINIMAX_API_KEY<br/>from environment"]
    LoadHost["Load MINIMAX_API_HOST<br/>from environment"]
    
    CreateClient["MinimaxAPIClient<br/>initialization"]
    FirstRequest["First API Request<br/>(web_search or understand_image)"]
    
    ValidateRegion{"Does key region<br/>match host region?"}
    
    Success["✓ Successful API Call<br/>Tools operational"]
    AuthError["✗ MinimaxAuthError<br/>'invalid api key'"]
    
    CheckKey["Check key prefix/format<br/>against platform source"]
    CheckHost["Verify host domain<br/>matches key origin"]
    
    FixConfig["Update .env or<br/>client config JSON"]
    Restart["Restart MCP server"]
    
    Start --> LoadKey
    LoadKey --> LoadHost
    LoadHost --> CreateClient
    CreateClient --> FirstRequest
    FirstRequest --> ValidateRegion
    
    ValidateRegion -->|Yes| Success
    ValidateRegion -->|No| AuthError
    
    AuthError --> CheckKey
    CheckKey --> CheckHost
    CheckHost --> FixConfig
    FixConfig --> Restart
    Restart --> Start
```

**Sources:** [README.md:46-51](), [README-CN.md:46-51](), [README.md:74-76](), [README-CN.md:75-77]()

### Solution Steps

1. **Identify Your Key Source Platform**
   - International keys: Issued from `minimax.io/platform` interface
   - Mainland keys: Issued from `platform.minimaxi.com` interface

2. **Update Configuration File**
   
   For Claude Desktop, edit `claude_desktop_config.json`:
   ```json
   {
     "mcpServers": {
       "MiniMax": {
         "env": {
           "MINIMAX_API_KEY": "your_key_here",
           "MINIMAX_API_HOST": "https://api.minimax.io"
         }
       }
     }
   }
   ```

3. **Verify in Environment Variables**
   
   If using `.env` file:
   ```bash
   MINIMAX_API_KEY=eyJhbGc...
   MINIMAX_API_HOST=https://api.minimax.io
   ```

4. **Restart MCP Server**
   
   The server loads environment variables at startup ([server.py:27-29]()), so configuration changes require a restart.

**Sources:** [minimax_mcp/server.py:27-35](), [README.md:112-119](), [README-CN.md:114-120]()

---

## Server Startup Failures

### Issue: `spawn uvx ENOENT`

#### Symptom

MCP client logs show:
```
Error: spawn uvx ENOENT
```

Server fails to start and tools are unavailable in client.

#### Root Cause

The MCP client cannot locate the `uvx` executable in its PATH. This occurs when:
1. `uv` package manager is not installed
2. `uvx` is installed but not in the client's environment PATH
3. The client process uses a different shell environment than the terminal

#### Diagnostic Steps

```mermaid
flowchart LR
    Error["spawn uvx ENOENT"]
    CheckInstall{"Is uv installed?"}
    CheckPath{"Is uvx in PATH?"}
    FindPath["Find absolute path:<br/>which uvx"]
    
    InstallUV["Install uv:<br/>curl -LsSf astral.sh/uv/install.sh | sh"]
    UpdateConfig["Update config<br/>with absolute path"]
    RestartClient["Restart MCP client"]
    
    Error --> CheckInstall
    CheckInstall -->|No| InstallUV
    CheckInstall -->|Yes| CheckPath
    
    CheckPath -->|No| FindPath
    CheckPath -->|Yes| UpdateConfig
    
    InstallUV --> CheckPath
    FindPath --> UpdateConfig
    UpdateConfig --> RestartClient
```

**Sources:** [README.md:120-126](), [README-CN.md:122-127]()

#### Solution 1: Find Absolute Path

Run in terminal:
```bash
which uvx
```

Expected output:
```
/usr/local/bin/uvx
# or
/home/username/.local/bin/uvx
# or
/Users/username/.cargo/bin/uvx
```

Update MCP client configuration with absolute path:
```json
{
  "mcpServers": {
    "MiniMax": {
      "command": "/usr/local/bin/uvx",
      "args": ["minimax-coding-plan-mcp"]
    }
  }
}
```

#### Solution 2: Install uv if Missing

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

After installation, verify:
```bash
uvx --version
```

**Sources:** [README.md:44-45](), [README.md:120-126]()

---

### Issue: Missing Environment Variables

#### Symptom

Server crashes at startup with:
```
ValueError: MINIMAX_API_KEY environment variable is required
```
or
```
ValueError: MINIMAX_API_HOST environment variable is required
```

#### Root Cause

The server performs validation at module load time in [server.py:32-35](). If either `ENV_MINIMAX_API_KEY` or `ENV_MINIMAX_API_HOST` environment variables are missing, the server raises `ValueError` before reaching the `main()` function.

#### Code Reference

```python
# minimax_mcp/server.py:28-35
api_key = os.getenv(ENV_MINIMAX_API_KEY)
api_host = os.getenv(ENV_MINIMAX_API_HOST)

if not api_key:
    raise ValueError("MINIMAX_API_KEY environment variable is required")
if not api_host:
    raise ValueError("MINIMAX_API_HOST environment variable is required")
```

#### Solution

Ensure the MCP client configuration includes both environment variables in the `env` section:

```json
{
  "mcpServers": {
    "MiniMax": {
      "command": "uvx",
      "args": ["minimax-coding-plan-mcp"],
      "env": {
        "MINIMAX_API_KEY": "your_key_here",
        "MINIMAX_API_HOST": "https://api.minimax.io"
      }
    }
  }
}
```

**Sources:** [minimax_mcp/server.py:28-35]()

---

## Tool Execution Errors

### Web Search Tool Failures

#### Issue: Empty Query Validation

**Symptom:**
```
Failed to perform search: Query is required
```

**Cause:** The `web_search` tool validates input at [server.py:80-81]() and raises `MinimaxRequestError` if query is empty or None.

**Solution:** Ensure query parameter contains non-empty string when invoking tool.

---

#### Issue: API Response Processing

**Symptom:**
```
Failed to perform search: <API error message>
```

**Cause:** The `MinimaxAPIClient.post()` method raised `MinimaxAPIError`, which is caught at [server.py:97-101]() and converted to error text.

**Debugging:** Enable verbose logging to inspect API response:
```bash
MINIMAX_API_KEY=... MINIMAX_API_HOST=... FASTMCP_LOG_LEVEL=DEBUG uvx minimax-coding-plan-mcp
```

The `FASTMCP_LOG_LEVEL` environment variable is read at [server.py:30]() and passed to FastMCP initialization at [server.py:37]().

**Sources:** [minimax_mcp/server.py:76-101]()

---

### Image Understanding Tool Failures

```mermaid
flowchart TD
    ToolCall["understand_image<br/>invocation"]
    
    ValidateInputs{"Validate prompt<br/>and image_source"}
    
    StripPrefix["Strip @ prefix<br/>if present"]
    
    ProcessImage["process_image_url()<br/>from utils.py"]
    
    DetectType{"Image source type?"}
    
    HTTPPass["Pass HTTP/HTTPS URL<br/>directly"]
    DataURIPass["Pass data: URI<br/>directly"]
    LocalFile["Read local file<br/>Base64 encode"]
    
    APICall["POST /v1/coding_plan/vlm"]
    
    ExtractContent["Extract 'content'<br/>from response"]
    
    ValidateContent{"Content present?"}
    
    Success["Return TextContent<br/>with analysis"]
    
    ErrorEmpty["MinimaxRequestError:<br/>No content returned"]
    ErrorValidation["MinimaxRequestError:<br/>Missing input"]
    ErrorFile["OSError or FileNotFoundError"]
    ErrorAPI["MinimaxAPIError:<br/>API failure"]
    
    ToolCall --> ValidateInputs
    ValidateInputs -->|Invalid| ErrorValidation
    ValidateInputs -->|Valid| StripPrefix
    
    StripPrefix --> ProcessImage
    ProcessImage --> DetectType
    
    DetectType -->|HTTP/HTTPS| HTTPPass
    DetectType -->|"data: URI"| DataURIPass
    DetectType -->|Local path| LocalFile
    
    HTTPPass --> APICall
    DataURIPass --> APICall
    LocalFile -->|Success| APICall
    LocalFile -->|File error| ErrorFile
    
    APICall -->|Success| ExtractContent
    APICall -->|Failure| ErrorAPI
    
    ExtractContent --> ValidateContent
    ValidateContent -->|Yes| Success
    ValidateContent -->|No| ErrorEmpty
```

**Sources:** [minimax_mcp/server.py:131-169](), [minimax_mcp/utils.py]()

---

#### Issue: Unsupported Image Format

**Symptom:**
```
Failed to perform VLM analysis: Unsupported image format
```

**Cause:** The API only supports JPEG, PNG, and WebP formats. Other formats (PDF, GIF, PSD, SVG, BMP) are rejected.

**Solution:** Convert image to supported format before passing to tool. The tool description explicitly documents this constraint at [server.py:111]().

---

#### Issue: Local File Not Found

**Symptom:**
```
Failed to perform VLM analysis: [Errno 2] No such file or directory: 'path/to/image.jpg'
```

**Cause:** The `process_image_url()` utility attempts to read local file and cannot locate it. This occurs when:
1. File path is incorrect or relative path is resolved from wrong directory
2. File permissions prevent reading
3. File was moved or deleted

**Solution:**
1. Use absolute paths when possible: `/Users/username/Documents/image.jpg`
2. Verify file exists: `ls -l path/to/image.jpg`
3. Check read permissions: `chmod +r path/to/image.jpg`

**Sources:** [minimax_mcp/utils.py]()

---

#### Issue: @ Prefix Not Stripped

**Symptom:** Tool fails to process image when path starts with `@` symbol.

**Cause:** Some MCP clients (particularly Claude Desktop) prefix file paths with `@` to indicate local files. The tool documentation at [server.py:121-124]() instructs to strip this prefix before passing to the function.

**Solution:** If programmatically invoking the tool, strip `@` prefix:
```python
image_source = "@/Users/username/photo.jpg"
# Strip @ before calling tool
image_source = image_source.lstrip("@")
```

Note: The `process_image_url()` utility does NOT automatically strip `@` prefix - this must be done by the caller or the MCP client before invocation.

**Sources:** [minimax_mcp/server.py:121-124]()

---

## Network and API Communication Issues

### API Timeout

**Symptom:** Tool execution hangs or times out without response.

**Cause:** Network latency or API backend overload. The `MinimaxAPIClient` uses `requests.Session` without explicit timeout configuration.

**Workaround:** Currently, no timeout configuration is exposed. This is a limitation of the current implementation.

---

### Connection Refused

**Symptom:**
```
Failed to perform search: Connection refused
```

**Cause:** 
1. Incorrect `MINIMAX_API_HOST` (typo in domain)
2. Firewall blocking outbound HTTPS connections
3. Network proxy configuration required but not set

**Diagnostic:**
```bash
# Test connectivity directly
curl -v https://api.minimax.io/v1/coding_plan/search

# Check proxy settings
echo $HTTP_PROXY
echo $HTTPS_PROXY
```

**Solution:** Verify host spelling and network connectivity. If behind corporate proxy, ensure proxy environment variables are set in MCP client configuration.

**Sources:** [minimax_mcp/client.py]()

---

### SSL Certificate Verification Failure

**Symptom:**
```
SSLError: certificate verify failed
```

**Cause:** 
1. System CA certificates outdated
2. Man-in-the-middle proxy with self-signed certificate
3. Corporate network with custom CA

**Solution:**
1. Update system CA certificates
2. If necessary, set `REQUESTS_CA_BUNDLE` environment variable to custom CA bundle path
3. As last resort for development only, disable SSL verification (NOT RECOMMENDED for production)

---

## Configuration Issues

### Issue: Windows Developer Mode Required

**Symptom:** On Windows, Claude Desktop does not load MCP server.

**Cause:** Windows version of Claude Desktop requires "Developer Mode" to be explicitly enabled for MCP support.

**Solution:**
1. Open Claude Desktop
2. Click hamburger menu (top left)
3. Click "Help"
4. Select "Enable Developer Mode"
5. Restart Claude Desktop

**Sources:** [README.md:78-79](), [README-CN.md:79-80]()

---

### Issue: FastMCP Log Level

**Symptom:** Too much or too little logging output in server console.

**Solution:** Set `FASTMCP_LOG_LEVEL` environment variable:

| Level | Description | Use Case |
|-------|-------------|----------|
| `ERROR` | Only critical errors | Production |
| `WARNING` | Warnings and errors (default) | Normal operation |
| `INFO` | Informational messages | Monitoring |
| `DEBUG` | Verbose diagnostic output | Development/debugging |

Example configuration:
```json
{
  "mcpServers": {
    "MiniMax": {
      "env": {
        "MINIMAX_API_KEY": "...",
        "MINIMAX_API_HOST": "...",
        "FASTMCP_LOG_LEVEL": "DEBUG"
      }
    }
  }
}
```

**Sources:** [minimax_mcp/server.py:30](), [minimax_mcp/server.py:37]()

---

## Debugging Techniques

### Enable Verbose Server Logging

Run server directly with debug logging:
```bash
export MINIMAX_API_KEY="your_key"
export MINIMAX_API_HOST="https://api.minimax.io"
export FASTMCP_LOG_LEVEL="DEBUG"
uvx minimax-coding-plan-mcp
```

This exposes:
- FastMCP tool registration
- Incoming tool invocation requests
- API request/response payloads
- Exception stack traces

---

### Verify Tool Registration

After server starts, check logs for:
```
Registered tool: web_search
Registered tool: understand_image
```

If tools are not registered, the FastMCP `@mcp.tool()` decorators at [server.py:40]() and [server.py:104]() may have failed to execute.

---

### Test API Connectivity Directly

Bypass MCP layer and test API directly:
```bash
curl -X POST https://api.minimax.io/v1/coding_plan/search \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"q": "test query"}'
```

If this fails, the issue is with API credentials or network, not the MCP server.

---

### Inspect MCP Client Logs

Most MCP clients provide diagnostic logs:

**Claude Desktop:**
- macOS: `~/Library/Logs/Claude/mcp*.log`
- Windows: `%APPDATA%\Claude\logs\mcp*.log`

**Cursor:**
- Check Output panel → MCP Servers

These logs show:
- Server spawn command and arguments
- Environment variables passed to server
- stdio communication between client and server
- Tool invocation payloads and responses

---

### Common Error Pattern Recognition

```mermaid
flowchart TD
    Error["Error Message"]
    
    CheckPattern{"Error pattern?"}
    
    InvalidKey["'invalid api key'"]
    SpawnError["'spawn uvx ENOENT'"]
    ValueError["'ValueError: MINIMAX_*<br/>environment variable is required'"]
    ToolError["'Failed to perform<br/>search/VLM analysis'"]
    
    FixRegional["Fix regional mismatch<br/>See Regional API section"]
    FixUVX["Fix uvx path<br/>See Server Startup section"]
    FixEnv["Add missing env vars<br/>See Configuration section"]
    FixTool["Check tool-specific issues<br/>See Tool Execution section"]
    
    Error --> CheckPattern
    
    CheckPattern --> InvalidKey
    CheckPattern --> SpawnError
    CheckPattern --> ValueError
    CheckPattern --> ToolError
    
    InvalidKey --> FixRegional
    SpawnError --> FixUVX
    ValueError --> FixEnv
    ToolError --> FixTool
```

**Sources:** [README.md:112-126](), [README-CN.md:114-129](), [minimax_mcp/server.py:32-35]()

---

## Quick Reference Checklist

When troubleshooting any issue, verify in order:

- [ ] **Regional Alignment**: API key from `minimax.io` → use `api.minimax.io` host
- [ ] **Regional Alignment**: API key from `minimaxi.com` → use `api.minimaxi.com` host  
- [ ] **Environment Variables**: Both `MINIMAX_API_KEY` and `MINIMAX_API_HOST` set
- [ ] **UVX Installation**: Run `which uvx` and verify executable exists
- [ ] **Client Configuration**: MCP client config JSON is valid and properly formatted
- [ ] **Server Restart**: Changes to configuration require full server restart
- [ ] **Network Connectivity**: Can reach API host via `curl` or browser
- [ ] **Log Level**: Set `FASTMCP_LOG_LEVEL=DEBUG` for detailed diagnostics
- [ ] **Tool Inputs**: Query/prompt parameters are non-empty strings
- [ ] **Image Format**: For `understand_image`, file is JPEG/PNG/WebP format
- [ ] **File Paths**: Use absolute paths or verify relative paths resolve correctly

**Sources:** [README.md:42-51](), [README-CN.md:43-52](), [minimax_mcp/server.py:27-38]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pyproject.toml](pyproject.toml)
- [scripts/dev.sh](scripts/dev.sh)
- [uv.lock](uv.lock)

</details>



This page provides a comprehensive guide for developers who want to contribute to or modify the `minimax-coding-plan-mcp` project. It covers local development environment setup, running the server in development mode, testing strategies, code quality tooling, and the build/deployment process.

For information about configuring the MCP server for end users, see [Configuration](#2.2). For details on the internal server architecture, see [Core Server Architecture](#3).

---

## Overview

The `minimax-coding-plan-mcp` project uses modern Python development tooling centered around the `uv` package manager. The development workflow emphasizes code quality through automated linting, formatting, and testing, with minimal setup required for contributors.

**Key Development Components:**

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `uv` | Fast Python package manager | [pyproject.toml:1-52]() |
| `fastmcp` | Development server with hot reload | [pyproject.toml:37]() |
| `pytest` | Testing framework | [pyproject.toml:38-39](), [pyproject.toml:48-51]() |
| `ruff` | Linting and formatting | [pyproject.toml:36]() |
| `pre-commit` | Git hooks for quality checks | [pyproject.toml:35]() |
| `twine` | PyPI package upload | [pyproject.toml:40]() |
| `build` | Package building | [pyproject.toml:41]() |

**Sources:** [pyproject.toml:1-52](), [uv.lock:1-1000]()

---

## Development Workflow

```mermaid
flowchart TB
    subgraph "Initial Setup"
        Clone["Clone Repository"]
        SetupEnv["Run scripts/setup.sh"]
        InstallDeps["uv installs dependencies<br/>from pyproject.toml"]
        PreCommit["Install pre-commit hooks"]
    end
    
    subgraph "Development Loop"
        CodeChange["Modify Source Code<br/>minimax_mcp/*.py"]
        DevServer["Run scripts/dev.sh<br/>uvx --extra dev fastmcp dev"]
        HotReload["fastmcp auto-reloads<br/>on file changes"]
        Test["Run scripts/test.sh<br/>pytest with coverage"]
    end
    
    subgraph "Quality Checks"
        GitCommit["git commit"]
        PreCommitRun["pre-commit runs<br/>ruff check & format"]
        PassFail{Checks Pass?}
        FixIssues["Fix linting issues"]
    end
    
    subgraph "Build & Deploy"
        BuildPkg["scripts/build.sh<br/>uv build"]
        DistPkg["dist/ artifacts created"]
        DeployTest["scripts/deploy.sh<br/>twine upload --repository testpypi"]
        DeployProd["twine upload --repository pypi"]
    end
    
    Clone --> SetupEnv
    SetupEnv --> InstallDeps
    InstallDeps --> PreCommit
    PreCommit --> CodeChange
    
    CodeChange --> DevServer
    DevServer --> HotReload
    HotReload --> Test
    Test --> CodeChange
    
    CodeChange --> GitCommit
    GitCommit --> PreCommitRun
    PreCommitRun --> PassFail
    PassFail -->|No| FixIssues
    FixIssues --> GitCommit
    PassFail -->|Yes| BuildPkg
    
    BuildPkg --> DistPkg
    DistPkg --> DeployTest
    DeployTest --> DeployProd
    
    style DevServer fill:#e1f5ff
    style PreCommitRun fill:#fff3cd
    style BuildPkg fill:#d4edda
```

This diagram illustrates the complete developer journey from initial repository clone through quality checks to package deployment.

**Sources:** [pyproject.toml:1-52](), [scripts/dev.sh:1-2]()

---

## Development Environment Setup

Detailed setup instructions are covered in [Development Environment Setup](#6.1). The setup process involves:

1. **Installing `uv` Package Manager** - The project uses `uv` for fast dependency resolution
2. **Creating Virtual Environment** - Isolated Python environment via `.venv`
3. **Installing Dependencies** - Both runtime and development dependencies from `pyproject.toml`
4. **Pre-commit Hook Installation** - Automated quality checks on commits

### Dependency Graph

```mermaid
graph TB
    subgraph "Runtime Dependencies"
        MCP["mcp[cli]>=1.6.0"]
        Dotenv["python-dotenv>=1.0.1"]
        Requests["requests>=2.31.0"]
    end
    
    subgraph "Development Dependencies"
        PreCommitPkg["pre-commit>=3.6.2"]
        Ruff["ruff>=0.3.0"]
        FastMCPDev["fastmcp>=0.4.1"]
        Pytest["pytest>=8.0.0"]
        PytestCov["pytest-cov>=4.1.0"]
        Twine["twine>=6.1.0"]
        Build["build>=1.0.3"]
    end
    
    subgraph "Server Runtime"
        ServerPy["minimax_mcp/server.py"]
        ClientPy["minimax_mcp/client.py"]
        UtilsPy["minimax_mcp/utils.py"]
    end
    
    ServerPy --> MCP
    ServerPy --> Dotenv
    ClientPy --> Requests
    
    FastMCPDev -.-> MCP
    PreCommitPkg -.-> Ruff
    Pytest -.-> PytestCov
    
    style FastMCPDev fill:#e1f5ff
    style Pytest fill:#e1f5ff
    style Ruff fill:#fff3cd
```

The project separates runtime dependencies (required for server operation) from development dependencies (optional, for contributors).

**Sources:** [pyproject.toml:24-42]()

---

## Running in Development Mode

Full details in [Running in Development Mode](#6.2). The development server is launched via:

```bash
scripts/dev.sh
```

This script executes: [scripts/dev.sh:2]()
```bash
uv run --extra dev fastmcp dev minimax_mcp/server.py
```

### Development Server Architecture

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Script as scripts/dev.sh
    participant UV as uv Package Manager
    participant FastMCP as fastmcp dev Command
    participant Watcher as File Watcher
    participant Server as minimax_mcp/server.py
    
    Dev->>Script: Execute ./scripts/dev.sh
    Script->>UV: uv run --extra dev
    UV->>UV: Load dev dependencies<br/>from pyproject.toml
    UV->>FastMCP: Launch fastmcp dev
    FastMCP->>Watcher: Start file monitoring<br/>watch minimax_mcp/**/*.py
    FastMCP->>Server: Initial server load
    Server-->>FastMCP: Server ready (stdio transport)
    FastMCP-->>Dev: Development server running
    
    Dev->>Server: Modify source file
    Watcher->>Watcher: Detect file change
    Watcher->>Server: Trigger reload
    Server->>Server: Re-import modules
    Server-->>Dev: Updated server ready
    
    Note over Dev,Server: Hot reload continues<br/>for all code changes
```

The `fastmcp dev` command provides automatic hot-reloading when source files change, eliminating the need to manually restart the server during development.

**Key Features:**
- **Hot Reload**: Automatically restarts server on file changes
- **stdio Transport**: Uses standard input/output for MCP protocol communication
- **Error Display**: Shows detailed error messages and stack traces in development mode

**Sources:** [scripts/dev.sh:1-2](), [pyproject.toml:37]()

---

## Testing

Testing documentation is available at [Testing](#6.3). The project uses `pytest` with coverage reporting:

### Test Configuration

```mermaid
graph LR
    subgraph "pytest Configuration"
        PyProjectToml["pyproject.toml<br/>[tool.pytest.ini_options]"]
        TestPaths["testpaths=['tests']"]
        PythonFiles["python_files=['test_*.py']"]
        Addopts["addopts='-v --cov=minimax_mcp<br/>--cov-report=term-missing'"]
    end
    
    subgraph "Test Execution"
        PytestCmd["pytest command"]
        TestDiscovery["Discover test_*.py<br/>in tests/ directory"]
        RunTests["Execute test functions"]
        Coverage["Generate coverage report"]
    end
    
    subgraph "Coverage Output"
        TermReport["Terminal report<br/>with missing lines"]
        CoverageXML["coverage.xml<br/>(optional)"]
        CoverageFile[".coverage file"]
    end
    
    PyProjectToml --> TestPaths
    PyProjectToml --> PythonFiles
    PyProjectToml --> Addopts
    
    TestPaths --> PytestCmd
    PythonFiles --> PytestCmd
    Addopts --> PytestCmd
    
    PytestCmd --> TestDiscovery
    TestDiscovery --> RunTests
    RunTests --> Coverage
    
    Coverage --> TermReport
    Coverage --> CoverageXML
    Coverage --> CoverageFile
    
    style PytestCmd fill:#e1f5ff
    style Coverage fill:#d4edda
```

**Configuration Details:**

| Setting | Value | Purpose |
|---------|-------|---------|
| `testpaths` | `["tests"]` | Directory containing test files |
| `python_files` | `["test_*.py"]` | Test file naming pattern |
| `addopts` | `-v --cov=minimax_mcp --cov-report=term-missing` | Verbose output, coverage on `minimax_mcp` package, show missing lines |

**Sources:** [pyproject.toml:48-51](), [.gitignore:14-15]()

---

## Code Quality Tools

See [Code Quality Tools](#6.4) for comprehensive documentation. The project enforces code quality through:

### Ruff Linter and Formatter

`ruff` is a fast Python linter and formatter that replaces multiple tools (flake8, isort, black). It is configured in `pyproject.toml` and runs automatically via pre-commit hooks.

```mermaid
graph TB
    subgraph "Ruff Configuration"
        PyProject["pyproject.toml<br/>ruff>=0.3.0"]
        RuffConfig["Ruff config<br/>(if present in pyproject.toml)"]
    end
    
    subgraph "Pre-commit Integration"
        PreCommitConfig[".pre-commit-config.yaml<br/>(generated by setup)"]
        RuffHook["Ruff hook<br/>check & format"]
    end
    
    subgraph "Manual Execution"
        RuffCheck["ruff check .<br/>(find issues)"]
        RuffFormat["ruff format .<br/>(auto-fix formatting)"]
        RuffFix["ruff check --fix .<br/>(auto-fix issues)"]
    end
    
    subgraph "Git Workflow"
        GitAdd["git add files"]
        GitCommit["git commit"]
        PreCommitRun["pre-commit runs"]
        RuffExecute["Ruff checks code"]
        Result{Pass?}
        CommitSuccess["Commit created"]
        CommitFail["Commit blocked<br/>Fix issues"]
    end
    
    PyProject --> PreCommitConfig
    RuffConfig --> PreCommitConfig
    PreCommitConfig --> RuffHook
    
    PyProject --> RuffCheck
    PyProject --> RuffFormat
    PyProject --> RuffFix
    
    GitAdd --> GitCommit
    GitCommit --> PreCommitRun
    PreCommitRun --> RuffExecute
    RuffExecute --> Result
    Result -->|Yes| CommitSuccess
    Result -->|No| CommitFail
    CommitFail --> RuffFix
    
    style RuffExecute fill:#fff3cd
    style CommitSuccess fill:#d4edda
    style CommitFail fill:#f8d7da
```

**Sources:** [pyproject.toml:36]()

### Pre-commit Hooks

Pre-commit hooks automatically run quality checks before each commit. They are installed during environment setup and execute Ruff checks on staged files.

**Hook Execution Flow:**
1. Developer runs `git commit`
2. Pre-commit intercepts the commit
3. Ruff checks all staged Python files
4. If checks pass, commit proceeds
5. If checks fail, commit is blocked until issues are fixed

**Sources:** [pyproject.toml:35]()

---

## Building and Deployment

Full documentation at [Building and Deployment](#6.5). The project uses `uv build` for package creation and `twine` for PyPI uploads.

### Build Pipeline

```mermaid
flowchart TB
    subgraph "Build Process"
        BuildScript["scripts/build.sh"]
        UVBuild["uv build"]
        PyProjectMeta["Read metadata from<br/>pyproject.toml"]
        SourceDist["Create source distribution<br/>.tar.gz"]
        Wheel["Create wheel<br/>.whl"]
        DistDir["Output to dist/"]
    end
    
    subgraph "Deployment Process"
        DeployScript["scripts/deploy.sh"]
        TwineCheck["twine check dist/*"]
        UploadChoice{"Target?"}
        TestPyPI["twine upload<br/>--repository testpypi"]
        PyPI["twine upload<br/>--repository pypi"]
    end
    
    subgraph "Package Metadata"
        Name["name='minimax-coding-plan-mcp'"]
        Version["version='0.0.4'"]
        Description["description=..."]
        Authors["authors=[...]"]
        License["license={file='LICENSE'}"]
        Dependencies["dependencies=[...]"]
    end
    
    BuildScript --> UVBuild
    UVBuild --> PyProjectMeta
    PyProjectMeta --> Name
    PyProjectMeta --> Version
    PyProjectMeta --> Description
    PyProjectMeta --> Authors
    PyProjectMeta --> License
    PyProjectMeta --> Dependencies
    
    UVBuild --> SourceDist
    UVBuild --> Wheel
    SourceDist --> DistDir
    Wheel --> DistDir
    
    DistDir --> DeployScript
    DeployScript --> TwineCheck
    TwineCheck --> UploadChoice
    UploadChoice -->|Test| TestPyPI
    UploadChoice -->|Production| PyPI
    
    style UVBuild fill:#d4edda
    style TestPyPI fill:#fff3cd
    style PyPI fill:#f8d7da
```

**Package Artifacts:**
- **Source Distribution** (`minimax-coding-plan-mcp-0.0.4.tar.gz`): Contains all source code and metadata
- **Wheel** (`minimax_coding_plan_mcp-0.0.4-py3-none-any.whl`): Pre-built binary package for faster installation

**Deployment Targets:**
- **TestPyPI** (`--repository testpypi`): Test repository for validating packages before production release
- **PyPI** (`--repository pypi`): Production Python Package Index for public distribution

**Sources:** [pyproject.toml:1-16](), [pyproject.toml:44-46]()

---

## Key Development Files

```mermaid
graph TB
    subgraph "Configuration Files"
        PyProject["pyproject.toml<br/>Project metadata & dependencies"]
        UVLock["uv.lock<br/>Locked dependency versions"]
        GitIgnore[".gitignore<br/>Excluded files"]
        EnvExample[".env.example<br/>Environment variable template"]
    end
    
    subgraph "Development Scripts"
        SetupSh["scripts/setup.sh<br/>Initial environment setup"]
        DevSh["scripts/dev.sh<br/>Run development server"]
        TestSh["scripts/test.sh<br/>Execute test suite"]
        BuildSh["scripts/build.sh<br/>Build distribution packages"]
        DeploySh["scripts/deploy.sh<br/>Upload to PyPI"]
    end
    
    subgraph "Source Code"
        ServerPy["minimax_mcp/server.py<br/>Main server implementation"]
        ClientPy["minimax_mcp/client.py<br/>API client"]
        UtilsPy["minimax_mcp/utils.py<br/>Image processing utilities"]
        ConstPy["minimax_mcp/const.py<br/>Constants"]
        InitPy["minimax_mcp/__init__.py<br/>Package initialization"]
        MainPy["minimax_mcp/__main__.py<br/>Config generator"]
    end
    
    subgraph "Generated Artifacts"
        VenvDir[".venv/<br/>Virtual environment"]
        DistDir["dist/<br/>Built packages"]
        CoverageDir[".coverage<br/>Coverage data"]
        BuildDir["build/<br/>Build artifacts"]
        EggInfo["*.egg-info/<br/>Package metadata"]
    end
    
    PyProject --> UVLock
    PyProject --> SetupSh
    PyProject --> DevSh
    PyProject --> BuildSh
    
    SetupSh --> VenvDir
    BuildSh --> DistDir
    TestSh --> CoverageDir
    BuildSh --> BuildDir
    BuildSh --> EggInfo
    
    DevSh --> ServerPy
    
    GitIgnore -.-> VenvDir
    GitIgnore -.-> DistDir
    GitIgnore -.-> CoverageDir
    GitIgnore -.-> BuildDir
    GitIgnore -.-> EggInfo
    
    style PyProject fill:#fff3cd
    style ServerPy fill:#e1f5ff
    style VenvDir fill:#e9ecef
```

**Ignored Patterns (from `.gitignore`):**
- Python bytecode: `*.pyc`, `*.pyo`, `*.pyd`
- Environment files: `.env`, `.venv`
- Build artifacts: `build/`, `dist/`, `*.egg-info/`
- Coverage reports: `.coverage`, `coverage.xml`
- IDE files: `.cursor`, `.cursorignore`

**Sources:** [.gitignore:1-15](), [pyproject.toml:1-52]()

---

## Summary

The development workflow for `minimax-coding-plan-mcp` follows modern Python best practices:

1. **Fast Setup**: `uv` provides rapid dependency installation
2. **Quality-First**: Pre-commit hooks and Ruff ensure consistent code quality
3. **Developer-Friendly**: Hot reload via `fastmcp dev` accelerates iteration
4. **Test Coverage**: Pytest with coverage reporting validates changes
5. **Simple Deployment**: Automated build and upload scripts streamline releases

For environment-specific setup details, see [Development Environment Setup](#6.1). For running the server in development, see [Running in Development Mode](#6.2). For testing strategies, see [Testing](#6.3).

**Sources:** [pyproject.toml:1-52](), [scripts/dev.sh:1-2](), [uv.lock:1-1000]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [scripts/dev.sh](scripts/dev.sh)
- [scripts/setup.sh](scripts/setup.sh)
- [uv.lock](uv.lock)

</details>



This document provides instructions for setting up a local development environment for contributing to the `minimax-coding-plan-mcp` project. It covers installing required tools, configuring the virtual environment, installing dependencies, and setting up code quality tools.

For information about running the server in development mode, see [Running in Development Mode](#6.2). For testing procedures, see [Testing](#6.3). For deployment and package building, see [Building and Deployment](#6.5).

---

## Overview

The `minimax-coding-plan-mcp` project uses modern Python development tooling centered around the `uv` package manager. The development environment includes:

- **Python 3.10+** as the minimum required version
- **uv** for fast dependency resolution and virtual environment management
- **pre-commit** for automated code quality checks
- **ruff** for linting and formatting
- **pytest** with coverage for testing
- **fastmcp** CLI for development server execution

---

## Prerequisites

### Python Version Requirement

The project requires Python 3.10 or higher, as specified in [pyproject.toml:23]():

```toml
requires-python = ">=3.10"
```

### Installing uv

The `uv` package manager is the primary tool for managing dependencies and virtual environments. The setup script [scripts/setup.sh:3-8]() verifies its availability:

```bash
if ! command -v uv &> /dev/null; then
    echo "Error: uv is not installed. Please install it first:"
    echo "pip install uv"
    exit 1
fi
```

Install `uv` using pip:

```bash
pip install uv
```

**Sources:** [pyproject.toml:23](), [scripts/setup.sh:3-8]()

---

## Setup Workflow

```mermaid
flowchart TB
    Start["Developer Starts Setup"]
    CheckUV{"uv installed?"}
    InstallUV["Install uv:<br/>pip install uv"]
    RunSetup["Execute scripts/setup.sh"]
    
    subgraph "setup.sh Execution"
        CreateVenv["uv venv .venv"]
        ActivateVenv["Activate .venv"]
        InstallDeps["uv pip install -e .[dev]"]
        InstallHooks["pre-commit install"]
    end
    
    VerifyEnv["Verify Environment"]
    Ready["Development Environment Ready"]
    
    Start --> CheckUV
    CheckUV -->|No| InstallUV
    CheckUV -->|Yes| RunSetup
    InstallUV --> RunSetup
    
    RunSetup --> CreateVenv
    CreateVenv --> ActivateVenv
    ActivateVenv --> InstallDeps
    InstallDeps --> InstallHooks
    InstallHooks --> VerifyEnv
    VerifyEnv --> Ready
    
    style Ready fill:#90EE90
    style InstallUV fill:#FFB6C6
```

**Sources:** [scripts/setup.sh:1-32]()

---

## Automated Setup Script

The project provides [scripts/setup.sh]() for automated environment setup.

### Script Execution

```bash
chmod +x scripts/setup.sh
./scripts/setup.sh
```

### Setup Steps

The script performs the following operations:

| Step | Command | Description |
|------|---------|-------------|
| 1. Verify `uv` | `command -v uv` | Checks if `uv` is installed |
| 2. Create venv | `uv venv .venv` | Creates virtual environment in `.venv/` |
| 3. Activate venv | `source .venv/bin/activate` | Activates based on shell (bash/zsh) |
| 4. Install deps | `uv pip install -e ".[dev]"` | Installs package in editable mode with dev dependencies |
| 5. Setup hooks | `pre-commit install` | Configures pre-commit hooks |

**Sources:** [scripts/setup.sh:10-30]()

---

## Manual Setup

If you prefer manual setup or need to troubleshoot:

### 1. Create Virtual Environment

```bash
uv venv .venv
```

This creates a `.venv` directory in the project root. [scripts/setup.sh:12]()

### 2. Activate Virtual Environment

**Bash/Zsh:**
```bash
source .venv/bin/activate
```

**Windows (PowerShell):**
```powershell
.venv\Scripts\Activate.ps1
```

**Sources:** [scripts/setup.sh:14-22]()

### 3. Install Dependencies

Install the package in editable mode with development dependencies:

```bash
uv pip install -e ".[dev]"
```

The `-e` flag installs in editable mode, allowing code changes to take effect immediately without reinstallation. The `.[dev]` specifier includes optional development dependencies.

**Sources:** [scripts/setup.sh:26]()

---

## Dependency Configuration

```mermaid
graph TB
    subgraph "pyproject.toml"
        CoreDeps["Core Dependencies<br/>[project.dependencies]"]
        DevDeps["Development Dependencies<br/>[project.optional-dependencies.dev]"]
    end
    
    subgraph "Core Runtime"
        MCP["mcp[cli]>=1.6.0"]
        DotEnv["python-dotenv>=1.0.1"]
        Requests["requests>=2.31.0"]
    end
    
    subgraph "Development Tools"
        PreCommit["pre-commit>=3.6.2"]
        Ruff["ruff>=0.3.0"]
        FastMCP["fastmcp>=0.4.1"]
        Pytest["pytest>=8.0.0"]
        PytestCov["pytest-cov>=4.1.0"]
        Twine["twine>=6.1.0"]
        Build["build>=1.0.3"]
    end
    
    subgraph "Lock File"
        UVLock["uv.lock<br/>Locked dependency versions"]
    end
    
    CoreDeps --> MCP
    CoreDeps --> DotEnv
    CoreDeps --> Requests
    
    DevDeps --> PreCommit
    DevDeps --> Ruff
    DevDeps --> FastMCP
    DevDeps --> Pytest
    DevDeps --> PytestCov
    DevDeps --> Twine
    DevDeps --> Build
    
    CoreDeps -.->|"resolves to"| UVLock
    DevDeps -.->|"resolves to"| UVLock
```

### Core Dependencies

Defined in [pyproject.toml:24-28]():

| Package | Version | Purpose |
|---------|---------|---------|
| `mcp[cli]` | >=1.6.0 | MCP protocol implementation with CLI tools |
| `python-dotenv` | >=1.0.1 | Environment variable loading from `.env` files |
| `requests` | >=2.31.0 | HTTP client for API communication |

### Development Dependencies

Defined in [pyproject.toml:33-42]():

| Package | Version | Purpose |
|---------|---------|---------|
| `pre-commit` | >=3.6.2 | Git hook management for code quality |
| `ruff` | >=0.3.0 | Fast Python linter and formatter |
| `fastmcp` | >=0.4.1 | Development server with hot reload |
| `pytest` | >=8.0.0 | Testing framework |
| `pytest-cov` | >=4.1.0 | Coverage reporting for pytest |
| `twine` | >=6.1.0 | PyPI package upload tool |
| `build` | >=1.0.3 | PEP 517 build frontend |

**Sources:** [pyproject.toml:24-42]()

---

## Pre-commit Hooks Setup

### Installation

Pre-commit hooks are automatically installed by [scripts/setup.sh:29-30]():

```bash
pre-commit install
```

To manually install:

```bash
pre-commit install
```

### Hook Configuration

Pre-commit hooks are configured in the repository's `.pre-commit-config.yaml` (not shown in provided files). These hooks run automatically before each commit to enforce code quality standards.

### Manual Hook Execution

Run hooks on all files without committing:

```bash
pre-commit run --all-files
```

**Sources:** [scripts/setup.sh:29-30](), [pyproject.toml:35]()

---

## Development Tools Architecture

```mermaid
graph TB
    subgraph "Developer Workflow"
        DevEdit["Code Editing"]
        DevCommit["Git Commit"]
        DevTest["Run Tests"]
        DevRun["Run Dev Server"]
    end
    
    subgraph "Quality Tools"
        PreCommitHooks["pre-commit"]
        RuffLint["ruff check"]
        RuffFormat["ruff format"]
    end
    
    subgraph "Testing Tools"
        PytestRunner["pytest"]
        CoverageReport["pytest-cov"]
        TestConfig["pyproject.toml<br/>[tool.pytest.ini_options]"]
    end
    
    subgraph "Development Server"
        FastMCPDev["fastmcp dev"]
        ServerModule["minimax_mcp/server.py"]
        HotReload["Auto-reload on changes"]
    end
    
    DevEdit --> DevCommit
    DevCommit --> PreCommitHooks
    PreCommitHooks --> RuffLint
    PreCommitHooks --> RuffFormat
    
    DevEdit --> DevTest
    DevTest --> PytestRunner
    PytestRunner --> CoverageReport
    TestConfig -.->|"configures"| PytestRunner
    
    DevEdit --> DevRun
    DevRun --> FastMCPDev
    FastMCPDev --> ServerModule
    FastMCPDev --> HotReload
    HotReload -.->|"watches"| DevEdit
```

**Sources:** [pyproject.toml:33-42](), [scripts/dev.sh:1-2](), [pyproject.toml:48-51]()

---

## Virtual Environment Structure

After setup, the project structure includes:

```
minimax-coding-plan-mcp/
├── .venv/                    # Virtual environment (created by uv venv)
│   ├── bin/                  # Executables (activate, python, etc.)
│   ├── lib/                  # Installed packages
│   └── pyvenv.cfg           # Virtual environment configuration
├── minimax_mcp/              # Source code package
├── scripts/
│   ├── setup.sh             # Automated setup script
│   └── dev.sh               # Development server launcher
├── pyproject.toml           # Project metadata and dependencies
├── uv.lock                  # Locked dependency versions
└── .env                     # Environment variables (user-created)
```

**Sources:** [scripts/setup.sh:12]()

---

## Verification Steps

After completing setup, verify the environment:

### 1. Check Python Version

```bash
python --version
# Should be >= 3.10
```

### 2. Verify Package Installation

```bash
python -c "import minimax_mcp; print(minimax_mcp.__version__)"
```

This imports the package and prints the version defined in [minimax_mcp/__init__.py]().

### 3. Verify Development Dependencies

```bash
pre-commit --version
ruff --version
pytest --version
fastmcp --version
```

All commands should execute successfully, indicating proper installation.

### 4. Test Pre-commit Hooks

```bash
pre-commit run --all-files
```

Should execute without errors on a fresh checkout.

**Sources:** [pyproject.toml:23](), [pyproject.toml:33-42]()

---

## Common Setup Issues

### uv Not Found

**Problem:** `uv` command not recognized after installation.

**Solution:** Ensure pip installation directory is in PATH, or use:
```bash
python -m pip install uv
```

### Permission Denied on setup.sh

**Problem:** Cannot execute `./scripts/setup.sh`

**Solution:** Make the script executable:
```bash
chmod +x scripts/setup.sh
```

**Sources:** [scripts/setup.sh:1]()

### Virtual Environment Activation Fails

**Problem:** Shell-specific activation script not found.

**Solution:** The setup script [scripts/setup.sh:14-22]() detects shell type (bash/zsh). For other shells, manually activate:
```bash
source .venv/bin/activate  # Unix
.venv\Scripts\activate     # Windows CMD
```

---

## Next Steps

After successfully setting up the development environment:

1. **Configure API credentials:** See [Configuration](#2.2) for setting up `.env` file
2. **Run development server:** See [Running in Development Mode](#6.2)
3. **Run tests:** See [Testing](#6.3)
4. **Review code quality tools:** See [Code Quality Tools](#6.4)

**Sources:** [scripts/setup.sh:1-32](), [pyproject.toml:1-52]()

---

# Page: Running in Development Mode

# Running in Development Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minimax_mcp/server.py](minimax_mcp/server.py)
- [pyproject.toml](pyproject.toml)
- [scripts/dev.sh](scripts/dev.sh)
- [uv.lock](uv.lock)

</details>



This document explains how to run the minimax-coding-plan-mcp server in development mode with hot reloading and enhanced logging. Development mode is designed for active development, allowing you to modify server code and see changes immediately without manual restarts.

**Scope:** This page covers the development server execution workflow. For initial development environment setup, see [Development Environment Setup](#6.1). For testing the server, see [Testing](#6.3).

---

## Overview

Development mode runs the MCP server using the `fastmcp` development server, which provides automatic code reloading when source files change. This eliminates the need to manually restart the server during development cycles.

**Sources:** [scripts/dev.sh:1-2](), [pyproject.toml:34-42]()

---

## Development Script Architecture

The development workflow centers around a simple shell script that orchestrates the `uv` package manager and `fastmcp` development server:

```mermaid
graph TB
    DevScript["scripts/dev.sh"]
    UVRun["uv run command"]
    ExtraDev["--extra dev flag"]
    FastMCPDev["fastmcp dev"]
    ServerPy["minimax_mcp/server.py"]
    
    DevScript -->|executes| UVRun
    UVRun -->|activates| ExtraDev
    ExtraDev -->|includes| DevDeps["dev dependencies:<br/>fastmcp>=0.4.1<br/>ruff>=0.3.0<br/>pytest>=8.0.0"]
    UVRun -->|runs| FastMCPDev
    FastMCPDev -->|loads| ServerPy
    FastMCPDev -->|watches for changes| ServerPy
    
    subgraph "Runtime Behavior"
        FileChange["File modification detected"]
        AutoReload["Automatic server reload"]
        FileChange --> AutoReload
        AutoReload --> ServerPy
    end
```

**Sources:** [scripts/dev.sh:1-2](), [pyproject.toml:33-42]()

---

## Running the Development Server

### Basic Execution

To start the server in development mode, execute the development script from the repository root:

```bash
./scripts/dev.sh
```

This command performs the following operations:

| Step | Component | Action |
|------|-----------|--------|
| 1 | `uv run` | Activates project environment with dependencies |
| 2 | `--extra dev` | Includes optional development dependencies |
| 3 | `fastmcp dev` | Launches FastMCP development server |
| 4 | Target | Loads and monitors `minimax_mcp/server.py` |

**Sources:** [scripts/dev.sh:1-2]()

### Command Breakdown

The development script [scripts/dev.sh:2]() executes:

```bash
uv run --extra dev fastmcp dev minimax_mcp/server.py
```

- **`uv run`**: Executes commands in the project's virtual environment
- **`--extra dev`**: Installs and activates the `[dev]` optional dependency group
- **`fastmcp dev`**: Invokes the FastMCP CLI development mode
- **`minimax_mcp/server.py`**: Target server module to run and watch

**Sources:** [scripts/dev.sh:2]()

---

## Development Dependencies

The development mode requires additional dependencies beyond the production runtime. These are defined in the `[project.optional-dependencies]` section:

```mermaid
graph LR
    subgraph "pyproject.toml dev dependencies"
        FastMCP["fastmcp>=0.4.1"]
        PreCommit["pre-commit>=3.6.2"]
        Ruff["ruff>=0.3.0"]
        Pytest["pytest>=8.0.0"]
        PytestCov["pytest-cov>=4.1.0"]
        Build["build>=1.0.3"]
        Twine["twine>=6.1.0"]
    end
    
    DevMode["Development Mode"]
    
    DevMode -->|requires| FastMCP
    DevMode -->|optional| PreCommit
    DevMode -->|optional| Ruff
    DevMode -->|optional| Pytest
    DevMode -->|optional| PytestCov
```

| Dependency | Version | Purpose in Development Mode |
|------------|---------|----------------------------|
| `fastmcp` | >=0.4.1 | Development server with hot reloading |
| `pre-commit` | >=3.6.2 | Git hook management (see [Code Quality Tools](#6.4)) |
| `ruff` | >=0.3.0 | Linting and formatting (see [Code Quality Tools](#6.4)) |
| `pytest` | >=8.0.0 | Test execution (see [Testing](#6.3)) |
| `pytest-cov` | >=4.1.0 | Coverage reporting (see [Testing](#6.3)) |
| `build` | >=1.0.3 | Package building (see [Building and Deployment](#6.5)) |
| `twine` | >=6.1.0 | PyPI uploading (see [Building and Deployment](#6.5)) |

**Sources:** [pyproject.toml:33-42]()

---

## Server Initialization Flow in Development Mode

When `fastmcp dev` starts the server, it follows this initialization sequence:

```mermaid
sequenceDiagram
    participant DevScript as scripts/dev.sh
    participant UVRun as uv run
    participant FastMCP as fastmcp dev
    participant ServerModule as minimax_mcp/server.py
    participant DotEnv as dotenv.load_dotenv
    participant FastMCPInst as FastMCP("Minimax")
    participant APIClient as MinimaxAPIClient
    participant Tools as Tool Registry
    
    DevScript->>UVRun: Execute with --extra dev
    UVRun->>FastMCP: Start development server
    FastMCP->>ServerModule: Import module
    ServerModule->>DotEnv: Load .env file
    Note over DotEnv: Reads MINIMAX_API_KEY<br/>MINIMAX_API_HOST<br/>FASTMCP_LOG_LEVEL
    
    ServerModule->>ServerModule: Validate api_key (line 32-33)
    ServerModule->>ServerModule: Validate api_host (line 34-35)
    
    ServerModule->>FastMCPInst: Create instance (line 37)
    Note over FastMCPInst: log_level from ENV
    
    ServerModule->>APIClient: Initialize (line 38)
    
    ServerModule->>Tools: Register @mcp.tool decorators
    Note over Tools: web_search (line 40-102)<br/>understand_image (line 104-169)
    
    FastMCP->>ServerModule: Call main() (line 172-175)
    ServerModule->>FastMCPInst: mcp.run()
    FastMCPInst-->>FastMCP: Server ready
    FastMCP-->>DevScript: Watching for changes...
```

**Sources:** [scripts/dev.sh:2](), [minimax_mcp/server.py:14-38](), [minimax_mcp/server.py:172-175]()

---

## Hot Reloading Behavior

The `fastmcp dev` command monitors the filesystem for changes to Python files and automatically reloads the server when modifications are detected.

### Watched Files

FastMCP monitors all Python modules imported by the server, including:

| Module Path | Components Monitored |
|-------------|---------------------|
| `minimax_mcp/server.py` | Main server, tool definitions, initialization |
| `minimax_mcp/client.py` | `MinimaxAPIClient` class |
| `minimax_mcp/utils.py` | `process_image_url` and utility functions |
| `minimax_mcp/const.py` | Constants and environment variable names |
| `minimax_mcp/exceptions.py` | Custom exception classes |
| `.env` | Environment variables (requires manual restart) |

### Reload Trigger Events

```mermaid
flowchart TD
    FileModified["Python file modified"]
    FastMCPDetect["fastmcp detects change"]
    GracefulShutdown["Shutdown current server instance"]
    ClearImports["Clear module import cache"]
    ReimportModule["Re-import minimax_mcp.server"]
    ReinitServer["Re-execute initialization"]
    RegisterTools["Re-register tools"]
    ServerReady["Server ready"]
    
    FileModified --> FastMCPDetect
    FastMCPDetect --> GracefulShutdown
    GracefulShutdown --> ClearImports
    ClearImports --> ReimportModule
    ReimportModule --> ReinitServer
    ReinitServer --> RegisterTools
    RegisterTools --> ServerReady
```

**Note:** Changes to the `.env` file require a manual server restart, as environment variables are loaded only during module import [minimax_mcp/server.py:27]().

**Sources:** [minimax_mcp/server.py:16-27]()

---

## Logging and Debugging

### Log Level Configuration

The server's log verbosity is controlled by the `FASTMCP_LOG_LEVEL` environment variable, which is read during server initialization:

[minimax_mcp/server.py:30-37]()

```python
fastmcp_log_level = os.getenv(ENV_FASTMCP_LOG_LEVEL) or "WARNING"
...
mcp = FastMCP("Minimax",log_level=fastmcp_log_level)
```

### Available Log Levels

| Level | Value | When to Use |
|-------|-------|-------------|
| `DEBUG` | `"DEBUG"` | Detailed tracing of all operations, including API requests/responses |
| `INFO` | `"INFO"` | General operational messages, server startup, tool invocations |
| `WARNING` | `"WARNING"` | Default level; warnings and errors only |
| `ERROR` | `"ERROR"` | Only error messages |
| `CRITICAL` | `"CRITICAL"` | Only critical failures |

### Setting Debug Logging

To enable debug logging during development, add to your `.env` file:

```bash
FASTMCP_LOG_LEVEL=DEBUG
```

Then restart the development server. You will see detailed logs including:
- FastMCP server initialization
- Tool registration
- MCP protocol messages
- HTTP requests to Minimax APIs
- Error stack traces

**Sources:** [minimax_mcp/server.py:30](), [minimax_mcp/const.py]()

---

## Development Workflow

### Typical Development Cycle

```mermaid
flowchart TD
    Start["Start development server<br/>./scripts/dev.sh"]
    EditCode["Edit Python source files"]
    AutoReload["FastMCP auto-reloads server"]
    TestMCP["Test via MCP client<br/>(Claude Desktop, etc.)"]
    CheckLogs["Review server logs"]
    MoreChanges{"More changes<br/>needed?"}
    Stop["Stop server (Ctrl+C)"]
    
    Start --> EditCode
    EditCode --> AutoReload
    AutoReload --> TestMCP
    TestMCP --> CheckLogs
    CheckLogs --> MoreChanges
    MoreChanges -->|Yes| EditCode
    MoreChanges -->|No| Stop
```

### Code Modification Example

When modifying tool implementations, the workflow is:

1. **Edit tool function** in [minimax_mcp/server.py:76-101]() (e.g., `web_search`)
2. **Save file** - FastMCP detects change
3. **Server auto-reloads** - new implementation active
4. **Test tool** via MCP client
5. **Check logs** for errors or debug output
6. **Repeat** as needed

### Environment Variable Changes

When modifying environment variables in `.env`:

1. **Edit `.env` file** - change `MINIMAX_API_KEY`, `MINIMAX_API_HOST`, or `FASTMCP_LOG_LEVEL`
2. **Stop server** - `Ctrl+C` in terminal
3. **Restart server** - `./scripts/dev.sh`
4. **Variables reloaded** - [minimax_mcp/server.py:27]() executes `load_dotenv()`

**Sources:** [scripts/dev.sh:1-2](), [minimax_mcp/server.py:16-38]()

---

## Common Development Scenarios

### Scenario 1: Modifying Tool Implementations

```mermaid
graph LR
    subgraph "Code Entities Modified"
        ToolFunc["@mcp.tool function<br/>web_search or understand_image"]
        Utils["minimax_mcp/utils.py<br/>process_image_url"]
        APIClient["minimax_mcp/client.py<br/>MinimaxAPIClient.post"]
    end
    
    subgraph "Auto-Reload Cycle"
        Save["Save file"]
        Detect["FastMCP detects"]
        Reload["Server reloads"]
        Test["Test tool"]
    end
    
    ToolFunc --> Save
    Utils --> Save
    APIClient --> Save
    Save --> Detect
    Detect --> Reload
    Reload --> Test
```

**Sources:** [minimax_mcp/server.py:40-169](), [minimax_mcp/utils.py](), [minimax_mcp/client.py]()

### Scenario 2: Adding New Environment Variables

When adding new configuration variables:

1. **Define constant** in [minimax_mcp/const.py]()
2. **Read variable** in [minimax_mcp/server.py:28-35]() initialization section
3. **Add to `.env.example`** for documentation
4. **Update `.env`** with actual value
5. **Restart server** manually (env changes not auto-reloaded)

**Sources:** [minimax_mcp/const.py](), [minimax_mcp/server.py:27-35]()

### Scenario 3: Debugging API Calls

To debug Minimax API communication:

1. **Set log level to DEBUG** in `.env`:
   ```
   FASTMCP_LOG_LEVEL=DEBUG
   ```
2. **Restart server** to load new log level
3. **Invoke tool** via MCP client
4. **Review logs** showing:
   - Request payload sent to Minimax API
   - Response data received
   - Error details if API call fails

**Sources:** [minimax_mcp/server.py:30](), [minimax_mcp/client.py]()

---

## Stopping the Development Server

To stop the development server:

1. **Send interrupt signal**: `Ctrl+C` in the terminal
2. **FastMCP graceful shutdown**: Server completes current requests
3. **Process exits**: Returns to shell prompt

The server does not persist any state between runs. All configuration is reloaded from environment variables on each startup [minimax_mcp/server.py:27-35]().

**Sources:** [scripts/dev.sh:1-2]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [scripts/dev.sh](scripts/dev.sh)
- [scripts/test.sh](scripts/test.sh)
- [uv.lock](uv.lock)

</details>



This page provides guidance on running tests with pytest, understanding coverage reports, and writing new tests for the minimax-coding-plan-mcp codebase. For information about setting up your development environment, see [Development Environment Setup](#6.1). For code quality tools like linting and formatting, see [Code Quality Tools](#6.4).

## Test Framework Overview

The project uses **pytest** as its testing framework with **pytest-cov** for code coverage measurement. Tests are configured to run against the `minimax_mcp` package with automatic coverage reporting.

**Test Dependencies:**
- `pytest>=8.0.0` - Testing framework
- `pytest-cov>=4.1.0` - Coverage plugin for pytest
- `coverage>=7.8.0` - Underlying coverage measurement library

**Sources:** [pyproject.toml:34-39](), [uv.lock:1-253]()

## Test Configuration

The test configuration is defined in `pyproject.toml` under the `[tool.pytest.ini_options]` section:

| Configuration Key | Value | Purpose |
|------------------|-------|---------|
| `testpaths` | `["tests"]` | Specifies the directory containing test files |
| `python_files` | `["test_*.py"]` | Patterns for test file discovery |
| `addopts` | `"-v --cov=minimax_mcp --cov-report=term-missing"` | Default pytest options: verbose mode, coverage for `minimax_mcp`, and terminal report with missing lines |

**Sources:** [pyproject.toml:48-51]()

## Running Tests

### Basic Test Execution

To run all tests with default configuration:

```bash
python -m pytest
```

This executes pytest with the options defined in `pyproject.toml`:
- Verbose output (`-v`)
- Coverage measurement for `minimax_mcp` package (`--cov=minimax_mcp`)
- Terminal report showing missing coverage lines (`--cov-report=term-missing`)

**Sources:** [pyproject.toml:48-51]()

### Using the Test Script

The project provides a convenience script at [scripts/test.sh:1-48]() with additional options:

```bash
# Run tests with default settings (coverage enabled, normal verbosity)
./scripts/test.sh

# Run tests without coverage measurement
./scripts/test.sh --no-coverage

# Run tests with verbose output
./scripts/test.sh --verbose
# or
./scripts/test.sh -v

# Stop on first test failure
./scripts/test.sh --fail-fast
# or
./scripts/test.sh -f

# Combine multiple options
./scripts/test.sh --verbose --fail-fast --no-coverage
```

**Sources:** [scripts/test.sh:1-48]()

### Test Execution Flow

```mermaid
flowchart TB
    User["Developer"]
    
    subgraph "Test Invocation"
        Script["scripts/test.sh"]
        Direct["python -m pytest"]
    end
    
    subgraph "Argument Processing"
        ArgParse["Parse Arguments<br/>--no-coverage<br/>--verbose/-v<br/>--fail-fast/-f"]
        BuildCmd["Build CMD Variable<br/>python -m pytest"]
    end
    
    subgraph "Pytest Configuration"
        PyprojectToml["pyproject.toml<br/>[tool.pytest.ini_options]"]
        Testpaths["testpaths = [tests]"]
        PythonFiles["python_files = [test_*.py]"]
        Addopts["addopts = -v --cov=minimax_mcp<br/>--cov-report=term-missing"]
    end
    
    subgraph "Test Discovery"
        ScanTests["Scan tests/ directory"]
        MatchPattern["Match test_*.py files"]
        CollectTests["Collect test functions"]
    end
    
    subgraph "Test Execution"
        RunTests["Execute collected tests"]
        Coverage["pytest-cov<br/>Track code coverage"]
    end
    
    subgraph "Reporting"
        VerboseOut["Verbose test output"]
        CovReport["Coverage report<br/>term-missing format"]
        ExitCode["Return exit code<br/>0 = success, 1+ = failure"]
    end
    
    User -->|Option 1| Script
    User -->|Option 2| Direct
    
    Script --> ArgParse
    ArgParse --> BuildCmd
    BuildCmd --> PyprojectToml
    Direct --> PyprojectToml
    
    PyprojectToml --> Testpaths
    PyprojectToml --> PythonFiles
    PyprojectToml --> Addopts
    
    Testpaths --> ScanTests
    PythonFiles --> MatchPattern
    ScanTests --> MatchPattern
    MatchPattern --> CollectTests
    
    CollectTests --> RunTests
    Addopts --> Coverage
    RunTests --> Coverage
    
    Coverage --> VerboseOut
    Coverage --> CovReport
    VerboseOut --> ExitCode
    CovReport --> ExitCode
    
    ExitCode --> User
```

**Sources:** [scripts/test.sh:1-48](), [pyproject.toml:48-51]()

## Test Script Options

The [scripts/test.sh:1-48]() script processes command-line arguments to customize test execution:

### Option Processing Logic

```mermaid
flowchart TB
    Start["Start test.sh"]
    
    subgraph "Default Variables"
        DefCov["COVERAGE=true"]
        DefVerbose["VERBOSE=false"]
        DefFail["FAIL_FAST=false"]
    end
    
    subgraph "Argument Processing Loop"
        CheckArg{{"Process $1"}}
        NoCov["--no-coverage?"]
        Verbose["--verbose or -v?"]
        FailFast["--fail-fast or -f?"]
        Unknown["Unknown option"]
    end
    
    subgraph "Command Building"
        BaseCmd["CMD=python -m pytest"]
        AddCov{{"COVERAGE=true?"}}
        AddCovFlag["CMD += --cov=minimax_mcp"]
        AddVerb{{"VERBOSE=true?"}}
        AddVerbFlag["CMD += -v"]
        AddFail{{"FAIL_FAST=true?"}}
        AddFailFlag["CMD += -x"]
    end
    
    Execute["Execute $CMD"]
    
    Start --> DefCov
    DefCov --> DefVerbose
    DefVerbose --> DefFail
    DefFail --> CheckArg
    
    CheckArg --> NoCov
    CheckArg --> Verbose
    CheckArg --> FailFast
    CheckArg --> Unknown
    
    NoCov -->|Yes| SetCovFalse["COVERAGE=false"]
    Verbose -->|Yes| SetVerbTrue["VERBOSE=true"]
    FailFast -->|Yes| SetFailTrue["FAIL_FAST=true"]
    Unknown -->|Yes| ShowUsage["Show usage and exit 1"]
    
    SetCovFalse --> CheckArg
    SetVerbTrue --> CheckArg
    SetFailTrue --> CheckArg
    
    CheckArg -->|No more args| BaseCmd
    
    BaseCmd --> AddCov
    AddCov -->|Yes| AddCovFlag
    AddCov -->|No| AddVerb
    AddCovFlag --> AddVerb
    
    AddVerb -->|Yes| AddVerbFlag
    AddVerb -->|No| AddFail
    AddVerbFlag --> AddFail
    
    AddFail -->|Yes| AddFailFlag
    AddFail -->|No| Execute
    AddFailFlag --> Execute
```

**Sources:** [scripts/test.sh:3-48]()

## Coverage Reports

When coverage is enabled (default behavior), pytest-cov generates a terminal report showing:

1. **Coverage Summary**: Percentage of code covered by tests per file
2. **Missing Lines**: Specific line numbers not executed during tests (via `--cov-report=term-missing`)

### Coverage Output Format

The terminal coverage report includes:

```
Name                         Stmts   Miss  Cover   Missing
----------------------------------------------------------
minimax_mcp/__init__.py         5      0   100%
minimax_mcp/server.py          87     12    86%   45-52, 78-81
minimax_mcp/client.py          42      8    81%   67-74
minimax_mcp/utils.py           28      3    89%   41-43
----------------------------------------------------------
TOTAL                         162     23    86%
```

- **Stmts**: Total executable statements
- **Miss**: Statements not executed during tests
- **Cover**: Coverage percentage
- **Missing**: Line numbers or ranges not covered

**Sources:** [pyproject.toml:51]()

### Coverage Configuration Flow

```mermaid
flowchart LR
    subgraph "Configuration Source"
        Pyproject["pyproject.toml<br/>addopts"]
    end
    
    subgraph "Coverage Flags"
        CovFlag["--cov=minimax_mcp"]
        ReportFlag["--cov-report=term-missing"]
    end
    
    subgraph "pytest-cov Plugin"
        Plugin["pytest_cov plugin"]
        Measure["Coverage measurement<br/>during test execution"]
    end
    
    subgraph "Coverage Library"
        CovLib["coverage library"]
        Trace["Trace execution"]
        Analyze["Analyze covered lines"]
    end
    
    subgraph "Output"
        Terminal["Terminal report<br/>with missing lines"]
    end
    
    Pyproject --> CovFlag
    Pyproject --> ReportFlag
    
    CovFlag --> Plugin
    ReportFlag --> Plugin
    
    Plugin --> Measure
    Measure --> CovLib
    
    CovLib --> Trace
    Trace --> Analyze
    Analyze --> Terminal
```

**Sources:** [pyproject.toml:48-51](), [uv.lock:196-253]()

## Test Discovery

Pytest discovers tests based on the configuration in `pyproject.toml`:

1. **Directory Scanning**: Searches the `tests/` directory (configured via `testpaths`)
2. **File Pattern Matching**: Identifies files matching `test_*.py` (configured via `python_files`)
3. **Function Collection**: Collects functions and methods matching `test_*` naming convention

### Test File Structure

```mermaid
flowchart TB
    subgraph "Project Root"
        Tests["tests/"]
        Source["minimax_mcp/"]
    end
    
    subgraph "Test Files (test_*.py)"
        TestServer["test_server.py"]
        TestClient["test_client.py"]
        TestUtils["test_utils.py"]
    end
    
    subgraph "Test Functions"
        TF1["test_function_1()"]
        TF2["test_function_2()"]
        TF3["test_class_method()"]
    end
    
    subgraph "Source Code"
        Server["server.py"]
        Client["client.py"]
        Utils["utils.py"]
    end
    
    Tests --> TestServer
    Tests --> TestClient
    Tests --> TestUtils
    
    TestServer --> TF1
    TestClient --> TF2
    TestUtils --> TF3
    
    TF1 -.->|tests| Server
    TF2 -.->|tests| Client
    TF3 -.->|tests| Utils
    
    Source --> Server
    Source --> Client
    Source --> Utils
```

**Sources:** [pyproject.toml:49-50]()

## Writing Tests

When writing new tests for the codebase:

### Test File Naming

- Place test files in the `tests/` directory
- Name files with `test_` prefix: `test_module_name.py`
- Follow the pattern configured in [pyproject.toml:50]()

### Test Function Naming

- Test functions must start with `test_` prefix
- Use descriptive names: `test_web_search_with_empty_query()`
- Test methods in classes must also start with `test_`

### Example Test Structure

```python
# tests/test_server.py
import pytest
from minimax_mcp.server import main, web_search

def test_web_search_valid_query():
    """Test web_search with a valid query"""
    # Arrange
    query = "python programming"
    
    # Act
    result = web_search(query)
    
    # Assert
    assert result is not None
    assert "organic" in result

def test_web_search_empty_query():
    """Test web_search raises error with empty query"""
    # Arrange
    query = ""
    
    # Act & Assert
    with pytest.raises(ValueError):
        web_search(query)

class TestAPIClient:
    """Group related tests in classes"""
    
    def test_client_initialization(self):
        """Test API client initialization"""
        # Test implementation
        pass
```

### Test Execution and Coverage Mapping

```mermaid
flowchart TB
    subgraph "Test Files"
        TestFile["test_server.py"]
        TestFunc["test_web_search()"]
    end
    
    subgraph "Source Code Under Test"
        ServerPy["minimax_mcp/server.py"]
        WebSearchFunc["web_search() function"]
        APICall["MinimaxAPIClient"]
    end
    
    subgraph "Coverage Tracking"
        CovPlugin["pytest-cov plugin"]
        TraceExec["Trace execution paths"]
        LineCov["Line coverage data"]
    end
    
    subgraph "Coverage Report"
        Statements["Total statements"]
        Executed["Executed statements"]
        Missing["Missing line numbers"]
        Percentage["Coverage %"]
    end
    
    TestFile --> TestFunc
    TestFunc -->|calls| WebSearchFunc
    WebSearchFunc -->|uses| APICall
    
    ServerPy --> WebSearchFunc
    ServerPy --> APICall
    
    TestFunc --> CovPlugin
    CovPlugin --> TraceExec
    
    TraceExec -->|monitors| WebSearchFunc
    TraceExec -->|monitors| APICall
    
    TraceExec --> LineCov
    
    LineCov --> Statements
    LineCov --> Executed
    LineCov --> Missing
    
    Statements --> Percentage
    Executed --> Percentage
```

**Sources:** [pyproject.toml:48-51]()

## Integration with Development Workflow

Tests integrate with other development tools configured in the project:

### Development Mode Testing

While running the server in development mode with [scripts/dev.sh:1-2](), you can run tests in a separate terminal:

```bash
# Terminal 1: Development server
./scripts/dev.sh

# Terminal 2: Run tests
./scripts/test.sh
```

**Sources:** [scripts/dev.sh:1-2](), [scripts/test.sh:1-48]()

### Pre-commit Integration

Tests can be run automatically before commits using pre-commit hooks. See [Code Quality Tools](#6.4) for pre-commit configuration.

**Sources:** [pyproject.toml:35]()

---

# Page: Code Quality Tools

# Code Quality Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pyproject.toml](pyproject.toml)
- [scripts/dev.sh](scripts/dev.sh)
- [uv.lock](uv.lock)

</details>



This page documents the linting, formatting, and code quality enforcement tools used in the minimax-coding-plan-mcp project. These tools ensure consistent code style, catch common errors, and maintain high code quality standards across the codebase.

For information about running tests and understanding test coverage, see [Testing](#6.3). For instructions on setting up your development environment to use these tools, see [Development Environment Setup](#6.1).

---

## Overview

The project uses a modern Python development toolchain centered around **Ruff** for fast linting and formatting, and **pre-commit** hooks for automated quality checks before commits. This combination provides comprehensive code quality enforcement with minimal performance overhead.

```mermaid
graph LR
    Developer["Developer<br/>Edits Code"]
    PreCommit["pre-commit<br/>Hooks"]
    Ruff["ruff<br/>Linter/Formatter"]
    Git["git commit"]
    CI["CI Pipeline"]
    
    Developer -->|"git commit"| PreCommit
    PreCommit -->|"runs"| Ruff
    Ruff -->|"passes"| Git
    Ruff -->|"fails"| Developer
    Git --> CI
    CI -->|"runs"| Ruff
    
    style PreCommit fill:#f9f9f9
    style Ruff fill:#f9f9f9
```

**Sources:** [pyproject.toml:34-36](), [pyproject.toml:48-51]()

---

## Tool Configuration

All code quality tools are configured as optional development dependencies in the project's `pyproject.toml` file. This ensures consistent tool versions across all development environments.

### Development Dependencies

| Tool | Version | Purpose |
|------|---------|---------|
| `ruff` | >=0.3.0 | Fast Python linter and formatter |
| `pre-commit` | >=3.6.2 | Git hook management framework |
| `pytest` | >=8.0.0 | Testing framework |
| `pytest-cov` | >=4.1.0 | Coverage reporting for pytest |

**Sources:** [pyproject.toml:33-42]()

---

## Ruff: Linting and Formatting

Ruff is an extremely fast Python linter and code formatter written in Rust. It serves as a drop-in replacement for multiple traditional Python tools (Flake8, isort, Black, etc.) with significantly better performance.

### Installation

Ruff is automatically installed when you install the project with development dependencies:

```bash
uv pip install -e ".[dev]"
```

**Sources:** [pyproject.toml:33-42]()

### Usage

#### Running the Linter

To check your code for linting issues:

```bash
ruff check .
```

To automatically fix issues that can be auto-corrected:

```bash
ruff check --fix .
```

#### Running the Formatter

To format your code according to project standards:

```bash
ruff format .
```

To check formatting without making changes:

```bash
ruff format --check .
```

### Configuration

Ruff configuration is stored in `pyproject.toml` under the `[tool.ruff]` section. While the specific configuration details are not visible in the provided files, the tool is integrated into the development workflow through pre-commit hooks.

**Sources:** [pyproject.toml:34-42]()

---

## Pre-commit Hooks

Pre-commit hooks automatically run code quality checks before each git commit, preventing low-quality code from entering the repository.

### Installation

Pre-commit hooks are installed as part of the development environment setup:

```bash
# Install pre-commit package
uv pip install -e ".[dev]"

# Install the git hooks
pre-commit install
```

The `scripts/setup.sh` script typically handles this installation automatically during environment setup.

**Sources:** [pyproject.toml:35]()

### Hook Execution Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as git commit
    participant PreCommit as pre-commit
    participant Ruff as ruff check
    participant Format as ruff format
    participant Repo as Repository
    
    Dev->>Git: git commit -m "message"
    Git->>PreCommit: Trigger hooks
    PreCommit->>Ruff: Run linting
    
    alt Linting Fails
        Ruff-->>PreCommit: Exit 1
        PreCommit-->>Dev: ❌ Commit blocked
        Dev->>Dev: Fix issues
    else Linting Passes
        Ruff-->>PreCommit: Exit 0
        PreCommit->>Format: Run formatting check
        
        alt Format Issues
            Format-->>PreCommit: Exit 1
            PreCommit-->>Dev: ❌ Commit blocked<br/>Auto-formatted files
            Dev->>Dev: Review changes<br/>Stage formatted files
        else Format OK
            Format-->>PreCommit: Exit 0
            PreCommit-->>Git: All checks passed
            Git->>Repo: Commit created
            Repo-->>Dev: ✅ Success
        end
    end
```

**Sources:** [pyproject.toml:35]()

### Manual Hook Execution

You can run pre-commit hooks manually without making a commit:

```bash
# Run hooks on all files
pre-commit run --all-files

# Run hooks on staged files only
pre-commit run

# Run a specific hook
pre-commit run ruff
```

### Bypassing Hooks

In rare cases where you need to bypass pre-commit hooks (not recommended):

```bash
git commit --no-verify -m "message"
```

**Warning:** Bypassing hooks should only be done in exceptional circumstances, as it defeats the purpose of automated quality checks.

---

## Integration with Development Workflow

### Development Mode

The `scripts/dev.sh` script runs the MCP server with all development dependencies loaded, including code quality tools:

```bash
#!/bin/bash
uv run --extra dev fastmcp dev minimax_mcp/server.py
```

This ensures that when developing with hot-reload capabilities, all quality tools are available.

**Sources:** [scripts/dev.sh:1-2]()

### Quality Enforcement Pipeline

```mermaid
graph TB
    subgraph "Local Development"
        Edit["Edit Code"]
        PreCommit["pre-commit<br/>Auto-checks"]
        Commit["git commit"]
    end
    
    subgraph "Code Quality Tools"
        Ruff["ruff check<br/>Linting"]
        Format["ruff format<br/>Formatting"]
        Tests["pytest<br/>Testing"]
    end
    
    subgraph "Repository"
        Push["git push"]
        CI["CI Pipeline"]
    end
    
    Edit --> PreCommit
    PreCommit -->|"triggers"| Ruff
    PreCommit -->|"triggers"| Format
    Ruff -->|"passes"| Commit
    Format -->|"passes"| Commit
    Commit --> Push
    Push --> CI
    CI -->|"runs"| Ruff
    CI -->|"runs"| Format
    CI -->|"runs"| Tests
    
    style Ruff fill:#f9f9f9
    style Format fill:#f9f9f9
    style Tests fill:#f9f9f9
```

**Sources:** [scripts/dev.sh:1-2](), [pyproject.toml:34-42]()

---

## Coverage Configuration

While test coverage analysis is primarily documented in the [Testing](#6.3) section, the coverage tool configuration is defined in `pyproject.toml`:

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
addopts = "-v --cov=minimax_mcp --cov-report=term-missing"
```

This configuration:
- Defines `tests/` as the test directory
- Looks for test files matching `test_*.py` pattern
- Enables verbose output (`-v`)
- Measures coverage for the `minimax_mcp` package
- Shows missing lines in coverage reports (`--cov-report=term-missing`)

Coverage artifacts (`.coverage`, `coverage.xml`) are excluded from version control via `.gitignore`.

**Sources:** [pyproject.toml:48-51](), [.gitignore:15-16]()

---

## Best Practices

### For Contributors

1. **Always install pre-commit hooks** after cloning the repository:
   ```bash
   pre-commit install
   ```

2. **Run quality checks before pushing** to catch issues early:
   ```bash
   pre-commit run --all-files
   ```

3. **Let Ruff auto-fix issues** when possible:
   ```bash
   ruff check --fix .
   ruff format .
   ```

4. **Check coverage locally** before submitting PRs:
   ```bash
   pytest --cov=minimax_mcp --cov-report=term-missing
   ```

### For Maintainers

1. **Keep tool versions updated** in `pyproject.toml` to benefit from the latest improvements

2. **Review pre-commit hook failures** in PRs to understand what quality issues exist

3. **Consider adding new hooks** as the project grows (e.g., type checking with mypy, security scanning)

**Sources:** [pyproject.toml:33-51]()

---

## Troubleshooting

### Hook Installation Issues

If pre-commit hooks aren't running:

```bash
# Reinstall hooks
pre-commit uninstall
pre-commit install

# Verify installation
pre-commit run --all-files
```

### Ruff Version Conflicts

If you encounter Ruff-related errors, ensure you're using the correct version:

```bash
# Check installed version
ruff --version

# Reinstall with correct version
uv pip install -e ".[dev]" --force-reinstall
```

### Performance Issues

Ruff is designed to be extremely fast. If you experience slow hook execution:

1. Check that you're running the latest version of Ruff
2. Consider running hooks only on changed files (default behavior)
3. Use `--no-verify` sparingly for emergency commits only

**Sources:** [pyproject.toml:34-42]()

---

# Page: Building and Deployment

# Building and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [scripts/build.sh](scripts/build.sh)
- [scripts/deploy.sh](scripts/deploy.sh)

</details>



This page documents the process of building distribution packages for `minimax-coding-plan-mcp` and deploying them to Python Package Index (PyPI) repositories. It covers the build pipeline, deployment scripts, version management, and package distribution workflow.

For information about setting up a local development environment, see [Development Environment Setup](#6.1). For instructions on running tests before building, see [Testing](#6.3).

---

## Overview

The `minimax-coding-plan-mcp` project uses a modern Python packaging workflow based on:
- **Build tool**: `uv` package manager for creating distribution artifacts
- **Build backend**: `setuptools` as defined in [pyproject.toml:44-46]()
- **Upload tool**: `twine` for secure package uploads to PyPI
- **Distribution formats**: Source distribution (`.tar.gz`) and wheel (`.whl`)

The project supports deployment to two environments:
- **TestPyPI**: Testing environment at `https://test.pypi.org` for validation
- **PyPI**: Production environment at `https://pypi.org` for public releases

**Sources**: [pyproject.toml:1-52](), [scripts/build.sh:1-3](), [scripts/deploy.sh:1-22]()

---

## Build Pipeline Architecture

```mermaid
graph TB
    subgraph "Source Code"
        Source["minimax_mcp/"]
        PyProject["pyproject.toml"]
        License["LICENSE"]
        Readme["README.md"]
    end
    
    subgraph "Build Script"
        BuildSh["scripts/build.sh"]
        CleanCmd["rm -rf dist/ build/ *.egg-info/"]
        UVBuild["uv build"]
    end
    
    subgraph "Build System"
        Setuptools["setuptools.build_meta"]
        SetuptoolsReq["setuptools>=45"]
        Wheel["wheel"]
    end
    
    subgraph "Build Artifacts"
        DistDir["dist/"]
        SourceDist["minimax-coding-plan-mcp-X.Y.Z.tar.gz"]
        WheelDist["minimax_coding_plan_mcp-X.Y.Z-py3-none-any.whl"]
    end
    
    BuildSh --> CleanCmd
    CleanCmd --> UVBuild
    
    PyProject --> UVBuild
    Source --> UVBuild
    License --> UVBuild
    Readme --> UVBuild
    
    UVBuild --> Setuptools
    Setuptools --> SetuptoolsReq
    Setuptools --> Wheel
    
    Setuptools --> DistDir
    DistDir --> SourceDist
    DistDir --> WheelDist
```

**Build Pipeline Flow**: The build process starts with [scripts/build.sh:1-3](), which cleans previous build artifacts and invokes `uv build`. The `uv` tool reads configuration from [pyproject.toml:44-46]() specifying `setuptools.build_meta` as the build backend. Setuptools packages the source code along with `LICENSE` and `README.md` files into distribution artifacts stored in the `dist/` directory.

**Sources**: [scripts/build.sh:1-3](), [pyproject.toml:44-46]()

---

## Prerequisites

Before building and deploying packages, ensure the following:

### Development Dependencies

Install the `dev` extra dependencies that include build and deployment tools:

```bash
uv pip install -e ".[dev]"
```

This installs:
- `twine>=6.1.0` for PyPI uploads [pyproject.toml:40]()
- `build>=1.0.3` for package building [pyproject.toml:41]()

### PyPI Authentication

Configure authentication credentials for package uploads:

| Repository | Configuration File | Token Variable |
|------------|-------------------|----------------|
| TestPyPI | `~/.pypirc` | `pypi-test-token` |
| PyPI | `~/.pypirc` | `pypi-prod-token` |

Example `~/.pypirc` configuration:

```ini
[distutils]
index-servers =
    pypi
    testpypi

[pypi]
username = __token__
password = pypi-YOUR_PRODUCTION_TOKEN

[testpypi]
repository = https://test.pypi.org/legacy/
username = __token__
password = pypi-YOUR_TEST_TOKEN
```

**Sources**: [scripts/deploy.sh:1-22](), [pyproject.toml:34-42]()

---

## Building Distribution Packages

### Using build.sh Script

Execute the build script from the repository root:

```bash
./scripts/build.sh
```

This script performs the following operations defined in [scripts/build.sh:1-3]():

1. **Clean previous builds**: Removes `dist/`, `build/`, and `*.egg-info/` directories
2. **Build packages**: Executes `uv build` to create distribution artifacts

### Manual Build Process

Alternatively, build manually:

```bash
# Clean previous artifacts
rm -rf dist/ build/ *.egg-info/

# Create distribution packages
uv build
```

### Build Artifacts

The build process generates two distribution formats in the `dist/` directory:

```
dist/
├── minimax-coding-plan-mcp-0.0.4.tar.gz          # Source distribution
└── minimax_coding_plan_mcp-0.0.4-py3-none-any.whl  # Wheel distribution
```

- **Source distribution** (`.tar.gz`): Contains source code and can be installed on any platform
- **Wheel distribution** (`.whl`): Pre-built binary format for faster installation

**Sources**: [scripts/build.sh:1-3]()

---

## Deployment Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant BuildSh as "scripts/build.sh"
    participant DeploySh as "scripts/deploy.sh"
    participant UV as "uv build"
    participant Twine as "twine upload"
    participant TestPyPI as "test.pypi.org"
    participant PyPI as "pypi.org"
    
    Dev->>BuildSh: "./scripts/build.sh"
    BuildSh->>BuildSh: "rm -rf dist/ build/ *.egg-info/"
    BuildSh->>UV: Execute
    UV-->>BuildSh: "dist/*.tar.gz, dist/*.whl"
    
    Dev->>DeploySh: "./scripts/deploy.sh test"
    DeploySh->>DeploySh: "rm -rf dist/ build/ *.egg-info/"
    DeploySh->>UV: Execute
    UV-->>DeploySh: "dist/*.tar.gz, dist/*.whl"
    DeploySh->>Twine: "twine upload --repository testpypi dist/*"
    Twine->>TestPyPI: Upload packages
    TestPyPI-->>Dev: "Package available for testing"
    
    Dev->>Dev: "Test installation from TestPyPI"
    Dev->>Dev: "Verify package works"
    
    Dev->>DeploySh: "./scripts/deploy.sh prod"
    DeploySh->>DeploySh: "rm -rf dist/ build/ *.egg-info/"
    DeploySh->>UV: Execute
    UV-->>DeploySh: "dist/*.tar.gz, dist/*.whl"
    DeploySh->>Twine: "twine upload --repository pypi dist/*"
    Twine->>PyPI: Upload packages
    PyPI-->>Dev: "Package published"
```

**Deployment Sequence**: The deployment process defined in [scripts/deploy.sh:1-22]() follows a two-stage approach. First, packages are deployed to TestPyPI for validation. After confirming functionality, the same build is deployed to production PyPI. Each deployment starts with a clean build to ensure consistency.

**Sources**: [scripts/deploy.sh:1-22]()

---

## Deploying to TestPyPI

Deploy to the test repository for validation before production release:

```bash
./scripts/deploy.sh test
```

This command executes the following workflow defined in [scripts/deploy.sh:15-16]():

1. Cleans previous build artifacts
2. Builds fresh distribution packages using `uv build`
3. Uploads to TestPyPI using `twine upload --repository testpypi dist/* --verbose`

### Testing Installation from TestPyPI

After deployment, verify the package installation:

```bash
# Install from TestPyPI
pip install --index-url https://test.pypi.org/simple/ minimax-coding-plan-mcp

# Verify installation
minimax-coding-plan-mcp --version
```

### TestPyPI Deployment Output

Successful deployment produces output similar to:

```
Uploading distributions to https://test.pypi.org/legacy/
Uploading minimax_coding_plan_mcp-0.0.4-py3-none-any.whl
Uploading minimax-coding-plan-mcp-0.0.4.tar.gz
View at: https://test.pypi.org/project/minimax-coding-plan-mcp/0.0.4/
```

**Sources**: [scripts/deploy.sh:15-16]()

---

## Deploying to PyPI (Production)

After validating on TestPyPI, deploy to production PyPI:

```bash
./scripts/deploy.sh prod
```

This command executes the production workflow defined in [scripts/deploy.sh:17-18]():

1. Cleans previous build artifacts
2. Builds fresh distribution packages using `uv build`
3. Uploads to PyPI using `twine upload --repository pypi dist/*`

### Production Deployment Checklist

Before deploying to production, verify:

- [ ] All tests pass (see [Testing](#6.3))
- [ ] Package tested from TestPyPI installation
- [ ] Version number updated in [pyproject.toml:3]()
- [ ] CHANGELOG or release notes updated (if applicable)
- [ ] Git tag created for the version: `git tag v0.0.4`

### Version Management

The package version is defined in [pyproject.toml:3]():

```toml
version = "0.0.4"
```

To release a new version:

1. Update the version number in `pyproject.toml`
2. Commit the change: `git commit -am "Bump version to 0.0.5"`
3. Create a git tag: `git tag v0.0.5`
4. Push changes and tags: `git push && git push --tags`
5. Deploy to PyPI: `./scripts/deploy.sh prod`

**Sources**: [scripts/deploy.sh:17-18](), [pyproject.toml:3]()

---

## Package Configuration

### Project Metadata

The [pyproject.toml:1-28]() file defines all package metadata:

| Field | Value | Description |
|-------|-------|-------------|
| `name` | `minimax-coding-plan-mcp` | PyPI package name |
| `version` | `0.0.4` | Current package version |
| `requires-python` | `>=3.10` | Minimum Python version |
| `dependencies` | `mcp[cli]>=1.6.0`, `python-dotenv>=1.0.1`, `requests>=2.31.0` | Runtime dependencies |

### Entry Point

The package defines a console script entry point in [pyproject.toml:30-31]():

```toml
[project.scripts]
minimax-coding-plan-mcp = "minimax_mcp.server:main"
```

This creates the `minimax-coding-plan-mcp` command that invokes the `main` function from [minimax_mcp/server.py]().

### Build System Configuration

The build system is configured in [pyproject.toml:44-46]():

```toml
[build-system]
requires = ["setuptools>=45", "wheel"]
build-backend = "setuptools.build_meta"
```

This specifies:
- **Build backend**: `setuptools.build_meta` for package building
- **Build requirements**: `setuptools>=45` and `wheel` for creating distributions

**Sources**: [pyproject.toml:1-52]()

---

## Build and Deployment Script Reference

### build.sh Script

```bash
#!/bin/bash
rm -rf dist/ build/ *.egg-info/
uv build
```

**Purpose**: Clean build environment and create distribution packages.

**Location**: [scripts/build.sh:1-3]()

### deploy.sh Script Structure

```mermaid
flowchart TD
    Start["scripts/deploy.sh"]
    CheckArg{"Check argument count"}
    ArgError["echo 'Usage: $0 [test|prod]'<br/>exit 1"]
    Clean["rm -rf dist/ build/ *.egg-info/"]
    Build["uv build"]
    CheckEnv{"Environment argument"}
    TestDeploy["uv run twine upload<br/>--repository testpypi dist/* --verbose"]
    ProdDeploy["uv run twine upload<br/>--repository pypi dist/*"]
    InvalidEnv["echo 'Please specify test or prod'<br/>exit 1"]
    End["Deployment complete"]
    
    Start --> CheckArg
    CheckArg -->|"$# < 1"| ArgError
    CheckArg -->|"$# >= 1"| Clean
    Clean --> Build
    Build --> CheckEnv
    CheckEnv -->|"$1 = test"| TestDeploy
    CheckEnv -->|"$1 = prod"| ProdDeploy
    CheckEnv -->|"other"| InvalidEnv
    TestDeploy --> End
    ProdDeploy --> End
```

**Script Logic**: The [scripts/deploy.sh:1-22]() script implements argument validation, clean build, and conditional deployment. It requires either `test` or `prod` as an argument to prevent accidental production deployments.

**Sources**: [scripts/deploy.sh:1-22]()

---

## Troubleshooting

### Build Failures

**Issue**: `uv build` fails with missing dependencies

**Solution**: Ensure build dependencies are installed:
```bash
pip install setuptools>=45 wheel
```

---

### Upload Authentication Errors

**Issue**: `twine upload` fails with 403 Forbidden

**Solution**: Verify PyPI token configuration in `~/.pypirc`:
- Ensure token starts with `pypi-`
- Confirm username is set to `__token__`
- Check token has upload permissions for the package

---

### Version Conflict Errors

**Issue**: Upload fails with "File already exists"

**Solution**: Version [pyproject.toml:3]() must be incremented for each upload. PyPI does not allow overwriting existing versions. Update version number and rebuild:

```bash
# Edit pyproject.toml to increment version
# Then rebuild and redeploy
./scripts/build.sh
./scripts/deploy.sh prod
```

---

### TestPyPI Dependency Resolution

**Issue**: Installing from TestPyPI fails to resolve dependencies

**Solution**: TestPyPI may not have all dependencies. Install dependencies from main PyPI first:

```bash
pip install mcp python-dotenv requests
pip install --index-url https://test.pypi.org/simple/ --no-deps minimax-coding-plan-mcp
```

**Sources**: [pyproject.toml:24-28]()

---

## Post-Deployment Verification

After successful deployment to PyPI, perform the following verifications:

### Package Installation Test

```bash
# Create clean virtual environment
python -m venv test-env
source test-env/bin/activate  # or test-env\Scripts\activate on Windows

# Install from PyPI
pip install minimax-coding-plan-mcp

# Verify command availability
minimax-coding-plan-mcp --help

# Test basic functionality
export MINIMAX_API_KEY="your-key"
export MINIMAX_API_HOST="api.minimax.io"
minimax-coding-plan-mcp
```

### Package Metadata Verification

Verify package appears correctly on PyPI at:
```
https://pypi.org/project/minimax-coding-plan-mcp/
```

Check that metadata matches [pyproject.toml:1-28]():
- Package name and version
- Description and keywords
- License (MIT)
- Python version requirement (>=3.10)

**Sources**: [pyproject.toml:1-28](), [pyproject.toml:30-31]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minimax_mcp/client.py](minimax_mcp/client.py)
- [minimax_mcp/server.py](minimax_mcp/server.py)
- [minimax_mcp/utils.py](minimax_mcp/utils.py)

</details>



This page provides technical reference documentation for the internal APIs, classes, and data structures used within the `minimax-coding-plan-mcp` codebase. It covers the programmatic interfaces that developers working on the server implementation will interact with, including the API client, exception types, tool registration mechanisms, and response formats.

For detailed documentation of the exposed MCP tools (`web_search` and `understand_image`), see [Tools](#4). For utility function reference, see [Utility Functions](#7.1). For configuration constants, see [Constants and Configuration](#7.2).

---

## MinimaxAPIClient

The `MinimaxAPIClient` class is the core HTTP client that manages all communication with Minimax backend services. It handles authentication, session management, and error processing for API requests.

### Class Overview

**Class Diagram: MinimaxAPIClient Architecture**

```mermaid
classDiagram
    class MinimaxAPIClient {
        -str api_key
        -str api_host
        -Session session
        +__init__(api_key, api_host)
        +get(endpoint, **kwargs) Dict
        +post(endpoint, **kwargs) Dict
        -_make_request(method, endpoint, **kwargs) Dict
    }
    
    class Session {
        +headers
        +request(method, url, **kwargs)
    }
    
    class MinimaxAuthError {
        +message: str
    }
    
    class MinimaxRequestError {
        +message: str
    }
    
    MinimaxAPIClient --> Session : manages
    MinimaxAPIClient ..> MinimaxAuthError : raises
    MinimaxAPIClient ..> MinimaxRequestError : raises
```

**Sources:** [minimax_mcp/client.py:1-95]()

### Initialization

The client is initialized with API credentials and immediately configures a persistent session with authentication headers.

| Parameter | Type | Description |
|-----------|------|-------------|
| `api_key` | `str` | Bearer token for API authentication |
| `api_host` | `str` | Base URL for API endpoints (e.g., `https://api.minimax.io`) |

**Implementation Details:**

```python
# From minimax_mcp/client.py:10-23
self.session = requests.Session()
self.session.headers.update({
    'Authorization': f'Bearer {api_key}',
    'MM-API-Source': 'Minimax-MCP'
})
```

The `MM-API-Source` header identifies requests as originating from the MCP server for analytics and debugging purposes.

**Sources:** [minimax_mcp/client.py:10-23]()

### HTTP Methods

The client exposes convenience methods for HTTP operations:

| Method | Signature | Description |
|--------|-----------|-------------|
| `get()` | `get(endpoint: str, **kwargs) -> Dict[str, Any]` | Execute GET request |
| `post()` | `post(endpoint: str, **kwargs) -> Dict[str, Any]` | Execute POST request |

Both methods delegate to the internal `_make_request()` method, which implements the core request/response handling logic.

**Sources:** [minimax_mcp/client.py:89-95]()

### Request Processing Flow

**Diagram: API Request Lifecycle**

```mermaid
sequenceDiagram
    participant Tool as "Tool Function"
    participant Client as "MinimaxAPIClient"
    participant Session as "requests.Session"
    participant API as "Minimax API"
    
    Tool->>Client: post("/v1/coding_plan/search", json=payload)
    Client->>Client: _make_request("POST", endpoint, **kwargs)
    
    alt Has files parameter
        Client->>Session: Remove Content-Type header
    else No files
        Client->>Session: Set Content-Type: application/json
    end
    
    Client->>Session: request(method, url, **kwargs)
    Session->>API: HTTP POST with Bearer token
    
    alt Success (status_code=0)
        API-->>Session: JSON response
        Session-->>Client: response.json()
        Client-->>Tool: Dict[str, Any]
    else Auth Error (status_code=1004)
        API-->>Session: Error response
        Session-->>Client: response.json()
        Client->>Client: Raise MinimaxAuthError
        Client-->>Tool: Exception
    else Request Error (status_code=2038 or other)
        API-->>Session: Error response
        Session-->>Client: response.json()
        Client->>Client: Raise MinimaxRequestError
        Client-->>Tool: Exception
    end
```

**Sources:** [minimax_mcp/client.py:25-87]()

### Content-Type Handling

The client automatically manages the `Content-Type` header based on request payload type:

- **JSON requests:** Sets `Content-Type: application/json` [minimax_mcp/client.py:50]()
- **Multipart requests:** Removes the header, allowing `requests` to set appropriate boundary [minimax_mcp/client.py:52-54]()

**Sources:** [minimax_mcp/client.py:48-54]()

### Error Code Processing

The client inspects the `base_resp.status_code` field in API responses and maps specific error codes to appropriate exception types:

| Status Code | Exception Type | Description |
|-------------|----------------|-------------|
| `0` | None (success) | Request completed successfully |
| `1004` | `MinimaxAuthError` | Authentication failure - invalid API key or key/host mismatch |
| `2038` | `MinimaxRequestError` | Real-name verification required on platform |
| Other | `MinimaxRequestError` | Generic API error with status code and message |

All exceptions include the `Trace-Id` response header for debugging purposes.

**Sources:** [minimax_mcp/client.py:64-82]()

---

## Exception Hierarchy

The codebase defines a custom exception hierarchy for precise error handling across different failure modes.

**Diagram: Exception Type Hierarchy**

```mermaid
classDiagram
    class Exception {
        <<builtin>>
    }
    
    class MinimaxAPIError {
        +message: str
        +__init__(message)
    }
    
    class MinimaxAuthError {
        +message: str
        +__init__(message)
    }
    
    class MinimaxRequestError {
        +message: str
        +__init__(message)
    }
    
    Exception <|-- MinimaxAPIError
    MinimaxAPIError <|-- MinimaxAuthError
    MinimaxAPIError <|-- MinimaxRequestError
```

**Sources:** [minimax_mcp/server.py:24](), [minimax_mcp/client.py:5](), [minimax_mcp/utils.py:5]()

### Exception Types

| Exception | Parent | Usage Context | Raised By |
|-----------|--------|---------------|-----------|
| `MinimaxAPIError` | `Exception` | Base exception for all Minimax API errors | N/A (base class) |
| `MinimaxAuthError` | `MinimaxAPIError` | Authentication failures (status code 1004) | `MinimaxAPIClient._make_request()` |
| `MinimaxRequestError` | `MinimaxAPIError` | Request validation errors, API errors, I/O failures | `MinimaxAPIClient._make_request()`, tool functions, utility functions |

### Exception Handling Pattern

All tool functions implement consistent exception handling that converts errors to `TextContent` responses:

```python
# Pattern from minimax_mcp/server.py:97-101, 165-169
try:
    # ... tool logic ...
except MinimaxAPIError as e:
    return TextContent(
        type="text",
        text=f"Failed to perform operation: {str(e)}"
    )
```

This ensures that all errors are returned to the MCP client as structured text rather than causing server crashes.

**Sources:** [minimax_mcp/server.py:97-101](), [minimax_mcp/server.py:165-169]()

---

## Tool Registration System

Tools are registered with the FastMCP framework using the `@mcp.tool()` decorator pattern. This declarative approach automatically handles MCP protocol serialization and routing.

**Diagram: Tool Registration and Invocation Flow**

```mermaid
graph TB
    subgraph "Server Initialization"
        ServerPy["minimax_mcp/server.py:37"]
        FastMCPInit["mcp = FastMCP('Minimax')"]
        APIClientInit["api_client = MinimaxAPIClient()"]
    end
    
    subgraph "Tool Definition Layer"
        WebSearchDef["@mcp.tool(description=...)"]
        WebSearchFunc["def web_search(query: str)"]
        
        ImageDef["@mcp.tool(description=...)"]
        ImageFunc["def understand_image(prompt, image_source)"]
    end
    
    subgraph "Tool Registry"
        ToolRegistry["FastMCP Tool Registry"]
        WebSearchEntry["web_search -> Callable"]
        ImageEntry["understand_image -> Callable"]
    end
    
    subgraph "Runtime Invocation"
        MCPClient["MCP Client Request"]
        Dispatcher["FastMCP Dispatcher"]
        ToolExec["Tool Function Execution"]
        ResponseSer["TextContent Serialization"]
    end
    
    ServerPy --> FastMCPInit
    ServerPy --> APIClientInit
    
    FastMCPInit --> WebSearchDef
    FastMCPInit --> ImageDef
    
    WebSearchDef --> WebSearchFunc
    ImageDef --> ImageFunc
    
    WebSearchFunc -.->|registers| ToolRegistry
    ImageFunc -.->|registers| ToolRegistry
    
    ToolRegistry --> WebSearchEntry
    ToolRegistry --> ImageEntry
    
    MCPClient --> Dispatcher
    Dispatcher --> ToolRegistry
    ToolRegistry --> ToolExec
    ToolExec --> ResponseSer
    ResponseSer --> MCPClient
```

**Sources:** [minimax_mcp/server.py:37-38](), [minimax_mcp/server.py:40-75](), [minimax_mcp/server.py:104-129]()

### Decorator Usage

The `@mcp.tool()` decorator accepts a `description` parameter that serves as the tool's schema documentation for MCP clients:

```python
# From minimax_mcp/server.py:40-75
@mcp.tool(
    description="""
    A web search API that works just like Google Search.
    
    Args:
        query (str): The search query...
    
    Returns:
        A JSON object containing the search results...
    """
)
def web_search(query: str) -> TextContent:
    # Implementation
```

The description field is critical - it's presented to LLM clients to guide tool selection and parameter construction.

**Sources:** [minimax_mcp/server.py:40-75](), [minimax_mcp/server.py:104-129]()

### Function Signatures

All tool functions must conform to this signature pattern:

| Component | Type | Purpose |
|-----------|------|---------|
| Parameters | Typed arguments | Input schema for the tool |
| Return type | `TextContent` | MCP-compatible response wrapper |

**Example:**
```python
def web_search(query: str) -> TextContent
def understand_image(prompt: str, image_source: str) -> TextContent
```

**Sources:** [minimax_mcp/server.py:76-78](), [minimax_mcp/server.py:131-134]()

---

## Response Data Structures

### TextContent

The `TextContent` type from `mcp.types` is the standard response wrapper for all tool functions. It encapsulates text responses in a structure compatible with the MCP protocol.

**Structure:**

| Field | Type | Value | Description |
|-------|------|-------|-------------|
| `type` | `str` | `"text"` | Indicates text content type |
| `text` | `str` | Variable | The actual response content |

**Usage Patterns:**

```python
# Success response with JSON data
return TextContent(
    type="text",
    text=json.dumps(response_data, ensure_ascii=False, indent=2)
)

# Success response with extracted text
return TextContent(
    type="text",
    text=content
)

# Error response
return TextContent(
    type="text",
    text=f"Failed to perform operation: {str(e)}"
)
```

**Sources:** [minimax_mcp/server.py:18](), [minimax_mcp/server.py:92-95](), [minimax_mcp/server.py:160-163]()

### API Response Formats

#### web_search Response

The `web_search` tool returns the raw API response as JSON-serialized text with the following structure:

```json
{
  "organic": [
    {
      "title": "string",
      "link": "string",
      "snippet": "string",
      "date": "string"
    }
  ],
  "related_searches": [
    {
      "query": "string"
    }
  ],
  "base_resp": {
    "status_code": 0,
    "status_msg": "string"
  }
}
```

**Sources:** [minimax_mcp/server.py:54-73]()

#### understand_image Response

The `understand_image` tool extracts the `content` field from the API response and returns it as plain text:

```python
# From minimax_mcp/server.py:154
content = response_data.get("content", "")
```

The tool does not expose the full API response structure - only the analyzed content text.

**Sources:** [minimax_mcp/server.py:151-163]()

---

## Internal API Patterns

### Request Payload Construction

All tools follow a consistent pattern for building API request payloads:

**web_search Payload:**
```python
# From minimax_mcp/server.py:84-86
payload = {
    "q": query
}
```

**understand_image Payload:**
```python
# From minimax_mcp/server.py:145-148
payload = {
    "prompt": prompt,
    "image_url": processed_image_url
}
```

Both payloads are passed to `api_client.post()` via the `json` parameter for automatic JSON serialization.

**Sources:** [minimax_mcp/server.py:84-86](), [minimax_mcp/server.py:145-148]()

### Validation Pattern

Tools perform client-side validation before making API calls:

```python
# From minimax_mcp/server.py:80-81, 136-139
if not query:
    raise MinimaxRequestError("Query is required")

if not prompt:
    raise MinimaxRequestError("Prompt is required")
if not image_source:
    raise MinimaxRequestError("Image source is required")
```

These validations prevent unnecessary API calls and provide immediate feedback for invalid inputs.

**Sources:** [minimax_mcp/server.py:80-81](), [minimax_mcp/server.py:136-139]()

---

## Module Initialization

### Environment Variable Loading

The server module uses `dotenv` to load environment variables at import time:

```python
# From minimax_mcp/server.py:27-30
load_dotenv()
api_key = os.getenv(ENV_MINIMAX_API_KEY)
api_host = os.getenv(ENV_MINIMAX_API_HOST)
fastmcp_log_level = os.getenv(ENV_FASTMCP_LOG_LEVEL) or "WARNING"
```

**Required Variables:**
- `MINIMAX_API_KEY` - API authentication token
- `MINIMAX_API_HOST` - Base URL for API endpoints

**Optional Variables:**
- `FASTMCP_LOG_LEVEL` - Log verbosity (default: `"WARNING"`)

For the complete list of constants, see [Constants and Configuration](#7.2).

**Sources:** [minimax_mcp/server.py:14-30]()

### Validation

The module performs startup validation to ensure required configuration is present:

```python
# From minimax_mcp/server.py:32-35
if not api_key:
    raise ValueError("MINIMAX_API_KEY environment variable is required")
if not api_host:
    raise ValueError("MINIMAX_API_HOST environment variable is required")
```

Missing configuration causes immediate startup failure with a clear error message.

**Sources:** [minimax_mcp/server.py:32-35]()

### Global Instances

The module creates singleton instances of the FastMCP server and API client:

```python
# From minimax_mcp/server.py:37-38
mcp = FastMCP("Minimax", log_level=fastmcp_log_level)
api_client = MinimaxAPIClient(api_key, api_host)
```

These instances are shared across all tool functions to maintain connection pooling and configuration consistency.

**Sources:** [minimax_mcp/server.py:37-38]()

---

## Entry Point

### main Function

The `main()` function serves as the entry point for server execution:

```python
# From minimax_mcp/server.py:172-175
def main():
    print("Starting Minimax MCP server")
    """Run the Minimax MCP server"""
    mcp.run()
```

This function is invoked by:
- Direct execution: `python -m minimax_mcp.server`
- Package entry point: `uvx minimax-coding-plan-mcp`
- Script execution: `if __name__ == "__main__"`

The `mcp.run()` call starts the FastMCP server's event loop, which handles MCP protocol communication over stdio or SSE transport.

**Sources:** [minimax_mcp/server.py:172-179]()

---

## Import Dependencies

### External Dependencies

| Module | Purpose | Usage |
|--------|---------|-------|
| `dotenv` | Environment variable loading | Load `.env` file at startup |
| `mcp.server.fastmcp` | FastMCP framework | Server instance and tool decorators |
| `mcp.types` | MCP protocol types | `TextContent` response wrapper |
| `requests` | HTTP client | Session management in `MinimaxAPIClient` |

### Internal Modules

| Module | Exports | Purpose |
|--------|---------|---------|
| `minimax_mcp.utils` | `process_image_url()` | Image format conversion (see [Utility Functions](#7.1)) |
| `minimax_mcp.const` | Constants | Environment variable names, configuration values (see [Constants and Configuration](#7.2)) |
| `minimax_mcp.exceptions` | Exception classes | Error type definitions |
| `minimax_mcp.client` | `MinimaxAPIClient` | API communication layer |

**Sources:** [minimax_mcp/server.py:14-25](), [minimax_mcp/client.py:3-5](), [minimax_mcp/utils.py:1-5]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minimax_mcp/server.py](minimax_mcp/server.py)
- [minimax_mcp/utils.py](minimax_mcp/utils.py)

</details>



This document provides technical reference documentation for utility functions in the `minimax_mcp` package. The primary utility function is `process_image_url()`, which handles image preprocessing for the `understand_image` tool. This function normalizes various image input formats (URLs, local files, base64 data URLs) into a consistent base64 data URL format required by the Minimax VLM API.

For information about how these utilities are used in tool implementations, see [Image Processing Pipeline](#4.2.1). For error handling behavior, see [Exception Types](#5.1).

---

## Overview

The `minimax_mcp/utils.py` module provides image processing utilities used by the MCP server. Currently, the module contains one primary function:

| Function | Purpose | Used By |
|----------|---------|---------|
| `process_image_url()` | Normalizes image inputs to base64 data URL format | `understand_image` tool |

**Sources:** [minimax_mcp/utils.py:1-86]()

---

## process_image_url Function

### Function Signature

```python
def process_image_url(image_url: str) -> str
```

The `process_image_url()` function is the core image preprocessing utility in the codebase. It accepts image inputs in multiple formats and converts them to a standardized base64 data URL format suitable for API transmission.

**Sources:** [minimax_mcp/utils.py:9-84]()

### Input Format Support

The function handles three distinct input types:

| Input Type | Example | Processing |
|------------|---------|------------|
| HTTP/HTTPS URL | `https://example.com/image.jpg` | Downloads image, encodes to base64 |
| Base64 Data URL | `data:image/jpeg;base64,/9j/4AAQ...` | Passes through unchanged |
| Local File Path | `/path/to/image.png` or `images/photo.jpg` | Reads file, encodes to base64 |

**Sources:** [minimax_mcp/utils.py:13-22]()

### Special Prefix Handling

The function strips the `@` prefix if present in the input. This prefix is used by some MCP clients to indicate file paths and must be removed before processing:

```
Input:  @Documents/photo.jpg
Output: Documents/photo.jpg → processed
```

**Sources:** [minimax_mcp/utils.py:27-29](), [minimax_mcp/server.py:121-124]()

---

## Image Processing Flow

The following diagram illustrates the complete decision flow and processing logic within `process_image_url()`:

**process_image_url Processing Flow**

```mermaid
flowchart TD
    Start["process_image_url(image_url)"]
    StripPrefix{"Starts with '@'?"}
    RemovePrefix["image_url = image_url[1:]<br/>Strip @ prefix"]
    
    CheckDataURL{"Starts with 'data:'?"}
    PassThrough["return image_url<br/>Pass through unchanged"]
    
    CheckHTTP{"Starts with 'http://' or 'https://'?"}
    
    subgraph HTTPFlow["HTTP/HTTPS URL Processing"]
        Download["requests.get(image_url)"]
        CheckStatus["image_response.raise_for_status()"]
        GetContent["image_data = response.content"]
        GetContentType["content_type = headers.get('content-type')"]
        DetectFormatHTTP{"Format detection<br/>from content-type"}
        FormatJPEG1["image_format = 'jpeg'"]
        FormatPNG1["image_format = 'png'"]
        FormatWEBP1["image_format = 'webp'"]
        DefaultJPEG1["image_format = 'jpeg'<br/>(default)"]
        EncodeB641["base64.b64encode(image_data)"]
        ReturnDataURL1["return f'data:image/{format};base64,{b64}'"]
    end
    
    subgraph LocalFlow["Local File Path Processing"]
        CheckExists{"os.path.exists()?"}
        RaiseNotFound["raise MinimaxRequestError<br/>'file does not exist'"]
        OpenFile["open(image_url, 'rb')"]
        ReadFile["image_data = f.read()"]
        DetectFormatExt{"Format detection<br/>from file extension"}
        FormatPNG2["image_format = 'png'"]
        FormatWEBP2["image_format = 'webp'"]
        FormatJPEG2["image_format = 'jpeg'"]
        DefaultJPEG2["image_format = 'jpeg'<br/>(default)"]
        EncodeB642["base64.b64encode(image_data)"]
        ReturnDataURL2["return f'data:image/{format};base64,{b64}'"]
    end
    
    ErrorHTTP["raise MinimaxRequestError<br/>'Failed to download image'"]
    ErrorIO["raise MinimaxRequestError<br/>'Failed to read local file'"]
    
    Start --> StripPrefix
    StripPrefix -->|Yes| RemovePrefix
    StripPrefix -->|No| CheckDataURL
    RemovePrefix --> CheckDataURL
    
    CheckDataURL -->|Yes| PassThrough
    CheckDataURL -->|No| CheckHTTP
    
    CheckHTTP -->|Yes| Download
    CheckHTTP -->|No| CheckExists
    
    Download --> CheckStatus
    CheckStatus -->|Success| GetContent
    CheckStatus -->|Error| ErrorHTTP
    GetContent --> GetContentType
    GetContentType --> DetectFormatHTTP
    DetectFormatHTTP -->|"'jpeg' in type"| FormatJPEG1
    DetectFormatHTTP -->|"'png' in type"| FormatPNG1
    DetectFormatHTTP -->|"'webp' in type"| FormatWEBP1
    DetectFormatHTTP -->|Cannot detect| DefaultJPEG1
    FormatJPEG1 --> EncodeB641
    FormatPNG1 --> EncodeB641
    FormatWEBP1 --> EncodeB641
    DefaultJPEG1 --> EncodeB641
    EncodeB641 --> ReturnDataURL1
    
    CheckExists -->|No| RaiseNotFound
    CheckExists -->|Yes| OpenFile
    OpenFile --> ReadFile
    ReadFile --> DetectFormatExt
    DetectFormatExt -->|".png"| FormatPNG2
    DetectFormatExt -->|".webp"| FormatWEBP2
    DetectFormatExt -->|".jpg/.jpeg"| FormatJPEG2
    DetectFormatExt -->|Other| DefaultJPEG2
    FormatPNG2 --> EncodeB642
    FormatWEBP2 --> EncodeB642
    FormatJPEG2 --> EncodeB642
    DefaultJPEG2 --> EncodeB642
    EncodeB642 --> ReturnDataURL2
```

**Sources:** [minimax_mcp/utils.py:9-84]()

---

## Format Detection Logic

The function uses different strategies to detect image format depending on input type:

### HTTP/HTTPS URLs - Content-Type Based Detection

For remote images, format detection relies on the `Content-Type` HTTP response header:

| Content-Type Pattern | Detected Format | Code Reference |
|---------------------|----------------|----------------|
| Contains `'jpeg'` or `'jpg'` | `'jpeg'` | [minimax_mcp/utils.py:44-45]() |
| Contains `'png'` | `'png'` | [minimax_mcp/utils.py:46-47]() |
| Contains `'webp'` | `'webp'` | [minimax_mcp/utils.py:48-49]() |
| Other / Cannot detect | `'jpeg'` (default) | [minimax_mcp/utils.py:50-52]() |

**Sources:** [minimax_mcp/utils.py:36-56]()

### Local Files - Extension Based Detection

For local files, format detection uses file extension matching:

| File Extension | Detected Format | Code Reference |
|---------------|----------------|----------------|
| `.png` | `'png'` | [minimax_mcp/utils.py:72-73]() |
| `.webp` | `'webp'` | [minimax_mcp/utils.py:74-75]() |
| `.jpg`, `.jpeg` | `'jpeg'` | [minimax_mcp/utils.py:76-77]() |
| Other | `'jpeg'` (default) | [minimax_mcp/utils.py:71]() |

Extension matching is case-insensitive via `.lower()` normalization.

**Sources:** [minimax_mcp/utils.py:62-80]()

---

## Supported Image Formats

The following table summarizes format support across the image processing pipeline:

| Format | Extension | MIME Type | Supported | Notes |
|--------|-----------|-----------|-----------|-------|
| JPEG | `.jpg`, `.jpeg` | `image/jpeg` | ✅ Yes | Default fallback format |
| PNG | `.png` | `image/png` | ✅ Yes | Fully supported |
| WebP | `.webp` | `image/webp` | ✅ Yes | Modern format support |
| GIF | `.gif` | `image/gif` | ❌ No | Not supported by VLM API |
| PDF | `.pdf` | `application/pdf` | ❌ No | Not an image format |
| SVG | `.svg` | `image/svg+xml` | ❌ No | Not supported by VLM API |
| PSD | `.psd` | `image/vnd.adobe.photoshop` | ❌ No | Not supported by VLM API |

**Sources:** [minimax_mcp/server.py:111](), [minimax_mcp/utils.py:44-52](), [minimax_mcp/utils.py:72-77]()

---

## Output Format

The function always returns a base64 data URL in the following standardized format:

```
data:image/{format};base64,{base64_encoded_data}
```

**Components:**

| Component | Description | Example |
|-----------|-------------|---------|
| `data:` | Data URL scheme identifier | `data:` |
| `image/{format}` | MIME type with detected format | `image/jpeg`, `image/png`, `image/webp` |
| `;base64,` | Encoding specification | `;base64,` |
| `{base64_data}` | Base64-encoded image bytes | `/9j/4AAQSkZJRgABA...` |

**Sources:** [minimax_mcp/utils.py:21-22](), [minimax_mcp/utils.py:56](), [minimax_mcp/utils.py:80]()

---

## Error Handling

The function raises `MinimaxRequestError` exceptions for various failure conditions:

### Error Conditions Table

| Error Condition | Exception Message | Trigger | Code Reference |
|----------------|-------------------|---------|----------------|
| HTTP download failure | `Failed to download image from URL: {error}` | `requests.RequestException` | [minimax_mcp/utils.py:58-59]() |
| Local file not found | `Local image file does not exist: {path}` | `not os.path.exists()` | [minimax_mcp/utils.py:63-64]() |
| File read failure | `Failed to read local image file: {error}` | `IOError` | [minimax_mcp/utils.py:82-83]() |

**Sources:** [minimax_mcp/utils.py:24-25](), [minimax_mcp/utils.py:58-64](), [minimax_mcp/utils.py:82-83]()

---

## Dependencies and Imports

The utility module depends on the following standard library and third-party modules:

**Dependency Mapping**

```mermaid
graph LR
    utils["minimax_mcp/utils.py"]
    
    subgraph stdlib["Python Standard Library"]
        os["os"]
        base64["base64"]
    end
    
    subgraph thirdparty["Third-Party Libraries"]
        requests["requests"]
    end
    
    subgraph internal["Internal Modules"]
        const["minimax_mcp.const"]
        exceptions["minimax_mcp.exceptions"]
    end
    
    utils --> os
    utils --> base64
    utils --> requests
    utils --> const
    utils --> exceptions
    
    os -.->|"os.path.exists()"| utils
    base64 -.->|"base64.b64encode()"| utils
    requests -.->|"requests.get()"| utils
    const -.->|Constants| utils
    exceptions -.->|"MinimaxRequestError"| utils
```

**Sources:** [minimax_mcp/utils.py:1-5]()

---

## Integration with Server Tools

The `process_image_url()` function is called by the `understand_image` tool in the server:

**Tool Integration Flow**

```mermaid
sequenceDiagram
    participant Tool as understand_image
    participant Utils as process_image_url
    participant API as MinimaxAPIClient
    
    Tool->>Tool: Validate inputs<br/>(prompt, image_source)
    Tool->>Utils: process_image_url(image_source)
    
    alt HTTP/HTTPS URL
        Utils->>Utils: requests.get(url)
        Utils->>Utils: Detect format from content-type
        Utils->>Utils: base64.b64encode(content)
    else Local File
        Utils->>Utils: Check file exists
        Utils->>Utils: open(file, 'rb')
        Utils->>Utils: Detect format from extension
        Utils->>Utils: base64.b64encode(data)
    else Data URL
        Utils->>Utils: Pass through unchanged
    end
    
    Utils-->>Tool: Return data URL
    Tool->>Tool: Build payload<br/>{prompt, image_url}
    Tool->>API: post('/v1/coding_plan/vlm')
    API-->>Tool: response_data
    Tool->>Tool: Extract content
    Tool-->>Tool: Return TextContent
```

The processed image URL is included in the VLM API payload at [minimax_mcp/server.py:145-148]().

**Sources:** [minimax_mcp/server.py:142](), [minimax_mcp/server.py:145-148]()

---

## Usage Examples

### Example 1: HTTP URL Processing

```python
# Input: HTTP URL
image_url = "https://example.com/photo.jpg"
result = process_image_url(image_url)
# Output: "data:image/jpeg;base64,/9j/4AAQSkZJRg..."
```

### Example 2: Local File Processing

```python
# Input: Local file path
image_url = "/Users/username/Documents/image.png"
result = process_image_url(image_url)
# Output: "data:image/png;base64,iVBORw0KGgoAAAANS..."
```

### Example 3: @ Prefix Stripping

```python
# Input: Path with @ prefix (from MCP client)
image_url = "@Documents/photo.jpg"
result = process_image_url(image_url)
# @ is stripped, file is processed: "data:image/jpeg;base64,..."
```

### Example 4: Data URL Pass-through

```python
# Input: Already encoded data URL
image_url = "data:image/webp;base64,UklGRiQAAABXRUJQVlA4..."
result = process_image_url(image_url)
# Output: Same as input (unchanged)
```

**Sources:** [minimax_mcp/utils.py:9-84]()

---

## Code Entity Reference

The following table maps conceptual operations to specific code entities:

| Operation | Function/Method | Module | Lines |
|-----------|----------------|--------|-------|
| Main image processing | `process_image_url()` | `minimax_mcp.utils` | [9-84]() |
| Prefix stripping | N/A (inline logic) | `minimax_mcp.utils` | [27-29]() |
| Data URL detection | N/A (inline logic) | `minimax_mcp.utils` | [32-33]() |
| HTTP download | `requests.get()` | `requests` library | [38]() |
| Content-type parsing | N/A (inline logic) | `minimax_mcp.utils` | [43-52]() |
| File existence check | `os.path.exists()` | `os.path` | [63]() |
| File reading | `open(path, 'rb')` | Built-in | [67]() |
| Extension parsing | `str.lower()`, `str.endswith()` | Built-in | [72-77]() |
| Base64 encoding | `base64.b64encode()` | `base64` | [55, 79]() |
| Error raising | `raise MinimaxRequestError()` | `minimax_mcp.exceptions` | [59, 64, 83]() |

**Sources:** [minimax_mcp/utils.py:1-86]()

---

# Page: Constants and Configuration

# Constants and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [minimax_mcp/const.py](minimax_mcp/const.py)
- [minimax_mcp/server.py](minimax_mcp/server.py)

</details>



## Purpose and Scope

This page provides a technical reference for all constants and configuration variables defined in the `minimax-coding-plan-mcp` codebase. It documents the constants in `const.py`, the environment variables they represent, and how these values are consumed during server initialization.

For instructions on how to set up these configuration values during initial setup, see [Configuration](#2.2). For information about regional API configuration requirements, see [Regional API Setup](#2.4).

---

## Environment Variable Name Constants

The [`minimax_mcp/const.py`](minimax_mcp/const.py:1-4)() module defines string constants for environment variable names. These constants are used throughout the codebase to avoid hardcoding environment variable names and ensure consistency.

### Constant Definitions

| Constant Name | String Value | Purpose |
|---------------|--------------|---------|
| `ENV_MINIMAX_API_KEY` | `"MINIMAX_API_KEY"` | Name of environment variable containing Minimax API authentication key |
| `ENV_MINIMAX_API_HOST` | `"MINIMAX_API_HOST"` | Name of environment variable containing Minimax API base URL |
| `ENV_FASTMCP_LOG_LEVEL` | `"FASTMCP_LOG_LEVEL"` | Name of environment variable controlling FastMCP logging verbosity |

**Sources:** [minimax_mcp/const.py:1-4]()

---

## Environment Variables

The server reads configuration from environment variables at startup. These variables can be set via `.env` files (loaded by `python-dotenv`) or system environment variables.

### Required Variables

#### `MINIMAX_API_KEY`

- **Type:** String
- **Required:** Yes
- **Purpose:** API key for authenticating with Minimax backend services
- **Validation:** Server raises `ValueError` if not present at startup [minimax_mcp/server.py:32-33]()
- **Usage:** Passed to `MinimaxAPIClient` constructor [minimax_mcp/server.py:38]()

#### `MINIMAX_API_HOST`

- **Type:** String  
- **Required:** Yes
- **Purpose:** Base URL for Minimax API endpoints (e.g., `https://api.minimax.io` or `https://api.minimaxi.com`)
- **Validation:** Server raises `ValueError` if not present at startup [minimax_mcp/server.py:34-35]()
- **Usage:** Passed to `MinimaxAPIClient` constructor [minimax_mcp/server.py:38]()
- **Regional Note:** Must match the region where API key was issued (see [Regional API Setup](#2.4))

### Optional Variables

#### `FASTMCP_LOG_LEVEL`

- **Type:** String
- **Required:** No
- **Default:** `"WARNING"` [minimax_mcp/server.py:30]()
- **Purpose:** Controls FastMCP framework logging verbosity
- **Valid Values:** `"DEBUG"`, `"INFO"`, `"WARNING"`, `"ERROR"`, `"CRITICAL"` (standard Python logging levels)
- **Usage:** Passed to `FastMCP` constructor [minimax_mcp/server.py:37]()

#### `MINIMAX_API_RESOURCE_MODE`

- **Type:** String
- **Required:** No
- **Default:** `"url"`
- **Purpose:** Controls image processing behavior (documented in `.env.example` but not defined in `const.py`)
- **Valid Values:** `"url"`, `"local"`
- **Status:** Mentioned in [.env.example:4-5]() but not currently used in active codebase

**Sources:** [minimax_mcp/server.py:28-30](), [.env.example:1-5]()

---

## Configuration Loading Flow

The following diagram shows how constants and configuration values flow from definition through initialization:

**Diagram: Configuration Loading and Usage**

```mermaid
graph TB
    subgraph "Constant Definitions"
        ConstFile["const.py"]
        ENV_KEY["ENV_MINIMAX_API_KEY<br/>'MINIMAX_API_KEY'"]
        ENV_HOST["ENV_MINIMAX_API_HOST<br/>'MINIMAX_API_HOST'"]
        ENV_LOG["ENV_FASTMCP_LOG_LEVEL<br/>'FASTMCP_LOG_LEVEL'"]
    end
    
    subgraph "Environment Sources"
        DotEnv[".env file"]
        SysEnv["System Environment"]
    end
    
    subgraph "Loading Phase"
        LoadDotEnv["load_dotenv()"]
        GetEnvKey["os.getenv(ENV_MINIMAX_API_KEY)"]
        GetEnvHost["os.getenv(ENV_MINIMAX_API_HOST)"]
        GetEnvLog["os.getenv(ENV_FASTMCP_LOG_LEVEL)"]
    end
    
    subgraph "Validation Phase"
        ValidateKey{"api_key?"}
        ValidateHost{"api_host?"}
        ErrorKey["ValueError:<br/>MINIMAX_API_KEY required"]
        ErrorHost["ValueError:<br/>MINIMAX_API_HOST required"]
        SetDefault["Default: 'WARNING'"]
    end
    
    subgraph "Initialization Phase"
        FastMCPInit["FastMCP('Minimax',<br/>log_level=fastmcp_log_level)"]
        APIClientInit["MinimaxAPIClient(<br/>api_key, api_host)"]
    end
    
    ConstFile --> ENV_KEY
    ConstFile --> ENV_HOST
    ConstFile --> ENV_LOG
    
    DotEnv --> LoadDotEnv
    SysEnv --> LoadDotEnv
    
    LoadDotEnv --> GetEnvKey
    LoadDotEnv --> GetEnvHost
    LoadDotEnv --> GetEnvLog
    
    ENV_KEY --> GetEnvKey
    ENV_HOST --> GetEnvHost
    ENV_LOG --> GetEnvLog
    
    GetEnvKey --> ValidateKey
    GetEnvHost --> ValidateHost
    GetEnvLog --> SetDefault
    
    ValidateKey -->|"None"| ErrorKey
    ValidateKey -->|"Value exists"| APIClientInit
    ValidateHost -->|"None"| ErrorHost
    ValidateHost -->|"Value exists"| APIClientInit
    
    SetDefault --> FastMCPInit
    
    APIClientInit --> ServerReady["Server Ready"]
    FastMCPInit --> ServerReady
```

**Sources:** [minimax_mcp/server.py:14-38](), [minimax_mcp/const.py:1-4]()

---

## Usage Patterns in Server Initialization

The server initialization sequence demonstrates the canonical usage pattern for these constants:

**Diagram: Constant Usage in server.py**

```mermaid
graph LR
    subgraph "Imports"
        Import["from minimax_mcp.const import *"]
    end
    
    subgraph "Environment Loading"
        LoadEnv["load_dotenv()"]
        ReadKey["api_key = os.getenv(ENV_MINIMAX_API_KEY)"]
        ReadHost["api_host = os.getenv(ENV_MINIMAX_API_HOST)"]
        ReadLog["fastmcp_log_level = os.getenv(ENV_FASTMCP_LOG_LEVEL)"]
    end
    
    subgraph "Validation"
        CheckKey["if not api_key:<br/>raise ValueError"]
        CheckHost["if not api_host:<br/>raise ValueError"]
    end
    
    subgraph "Component Creation"
        CreateFastMCP["mcp = FastMCP('Minimax',<br/>log_level=fastmcp_log_level)"]
        CreateClient["api_client = MinimaxAPIClient(<br/>api_key, api_host)"]
    end
    
    subgraph "Tool Registration"
        WebSearch["@mcp.tool<br/>web_search()"]
        UnderstandImg["@mcp.tool<br/>understand_image()"]
    end
    
    Import --> LoadEnv
    LoadEnv --> ReadKey
    LoadEnv --> ReadHost
    LoadEnv --> ReadLog
    
    ReadKey --> CheckKey
    ReadHost --> CheckHost
    
    CheckKey --> CreateClient
    CheckHost --> CreateClient
    ReadLog --> CreateFastMCP
    
    CreateFastMCP --> WebSearch
    CreateFastMCP --> UnderstandImg
    CreateClient --> WebSearch
    CreateClient --> UnderstandImg
```

**Sources:** [minimax_mcp/server.py:14-38]()

### Code Example

The initialization code in [`minimax_mcp/server.py:14-38`](minimax_mcp/server.py:14-38)() demonstrates the standard pattern:

```python
# Import all constants from const.py
from minimax_mcp.const import *

# Load environment variables from .env file
load_dotenv()

# Read configuration using constant names
api_key = os.getenv(ENV_MINIMAX_API_KEY)
api_host = os.getenv(ENV_MINIMAX_API_HOST)
fastmcp_log_level = os.getenv(ENV_FASTMCP_LOG_LEVEL) or "WARNING"

# Validate required variables
if not api_key:
    raise ValueError("MINIMAX_API_KEY environment variable is required")
if not api_host:
    raise ValueError("MINIMAX_API_HOST environment variable is required")

# Initialize components with configuration
mcp = FastMCP("Minimax", log_level=fastmcp_log_level)
api_client = MinimaxAPIClient(api_key, api_host)
```

**Sources:** [minimax_mcp/server.py:14-38]()

---

## Configuration File Template

The `.env.example` file provides a template for local configuration. Users should copy this to `.env` and fill in their values:

| Variable | Example Value | Notes |
|----------|---------------|-------|
| `MINIMAX_API_KEY` | `PUT_YOUR_KEY_HERE` | Replace with actual API key from Minimax platform |
| `MINIMAX_API_HOST` | `https://api.minimax.chat` | Update to match your API key region |
| `MINIMAX_API_RESOURCE_MODE` | `local` (commented) | Optional; defaults to `url` if not set |

**Sources:** [.env.example:1-5]()

---

## Default Values and Fallbacks

The codebase implements the following default value strategy:

| Configuration | Has Default? | Default Value | Behavior if Missing |
|--------------|--------------|---------------|---------------------|
| `MINIMAX_API_KEY` | No | N/A | Server raises `ValueError` and exits |
| `MINIMAX_API_HOST` | No | N/A | Server raises `ValueError` and exits |
| `FASTMCP_LOG_LEVEL` | Yes | `"WARNING"` | Uses default, server continues |
| `MINIMAX_API_RESOURCE_MODE` | Yes | `"url"` | Uses default (implied by `.env.example`) |

The use of the `or` operator in [`minimax_mcp/server.py:30`](minimax_mcp/server.py:30)() provides the fallback mechanism:

```python
fastmcp_log_level = os.getenv(ENV_FASTMCP_LOG_LEVEL) or "WARNING"
```

This pattern returns `"WARNING"` when the environment variable is either `None` (not set) or an empty string.

**Sources:** [minimax_mcp/server.py:28-35]()

---

## Import Pattern

The wildcard import pattern [`from minimax_mcp.const import *`](minimax_mcp/server.py:23)() makes all constants available in the `server.py` namespace. This is the only file in the codebase that currently imports from `const.py`.

**Advantages of this pattern:**
- Constants can be used directly without prefix (e.g., `ENV_MINIMAX_API_KEY` instead of `const.ENV_MINIMAX_API_KEY`)
- Clear separation of configuration concerns into dedicated module
- Easy to extend with new constants

**Current consumers:**
- [`minimax_mcp/server.py`](minimax_mcp/server.py:23)() - primary consumer

**Sources:** [minimax_mcp/server.py:23](), [minimax_mcp/const.py:1-4]()

---

## Extension Points

To add new configuration variables to the system:

1. **Define constant in `const.py`:**
   ```python
   ENV_NEW_SETTING = "NEW_SETTING"
   ```

2. **Read in `server.py` initialization:**
   ```python
   new_setting = os.getenv(ENV_NEW_SETTING) or "default_value"
   ```

3. **Document in `.env.example`:**
   ```bash
   # NEW_SETTING=default_value
   ```

4. **Add validation if required:**
   ```python
   if not new_setting:
       raise ValueError("NEW_SETTING environment variable is required")
   ```

**Sources:** [minimax_mcp/const.py:1-4](), [minimax_mcp/server.py:14-38](), [.env.example:1-5]()

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minimax_mcp/__init__.py](minimax_mcp/__init__.py)
- [minimax_mcp/server.py](minimax_mcp/server.py)
- [pyproject.toml](pyproject.toml)

</details>



This document provides an overview of the `minimax_mcp` Python package structure, including module organization, versioning mechanisms, and distribution configuration. This is a technical reference for understanding how the codebase is organized for both development and distribution.

For information about development workflow and building the package, see [Building and Deployment](#6.5). For API reference of individual modules, see [API Reference](#7).

---

## Package Overview

The `minimax-coding-plan-mcp` project uses a naming convention that distinguishes between the PyPI distribution name (hyphenated) and the Python import name (underscored):

| Context | Name |
|---------|------|
| PyPI Package Name | `minimax-coding-plan-mcp` |
| Python Import Name | `minimax_mcp` |
| CLI Command | `minimax-coding-plan-mcp` |

The package is structured as a standard Python package with entry points defined in `pyproject.toml` for command-line execution.

**Sources:** [pyproject.toml:1-31]()

---

## Directory Structure

The repository follows a standard Python package layout:

```
minimax-coding-plan-mcp/
├── minimax_mcp/              # Main package directory
│   ├── __init__.py           # Package initialization and version
│   ├── __main__.py           # Config generator entry point
│   ├── server.py             # FastMCP server and tool definitions
│   ├── client.py             # MinimaxAPIClient implementation
│   ├── utils.py              # Image processing utilities
│   ├── const.py              # Constants and environment variable names
│   └── exceptions.py         # Custom exception classes
├── scripts/                  # Development and deployment scripts
├── tests/                    # Test suite (pytest)
├── pyproject.toml            # Package metadata and dependencies
├── uv.lock                   # Locked dependency versions
├── README.md                 # Documentation
└── LICENSE                   # MIT License
```

### Module Relationships Diagram

```mermaid
graph TB
    subgraph "minimax_mcp Package"
        Init["__init__.py<br/>Version: __version__"]
        Main["__main__.py<br/>Config Generator"]
        Server["server.py<br/>FastMCP + Tools"]
        Client["client.py<br/>MinimaxAPIClient"]
        Utils["utils.py<br/>process_image_url()"]
        Const["const.py<br/>ENV_* Constants"]
        Exceptions["exceptions.py<br/>Error Classes"]
    end
    
    subgraph "External Entry Points"
        CLI["CLI Command:<br/>minimax-coding-plan-mcp"]
        ConfigGen["Python Module:<br/>python -m minimax_mcp"]
    end
    
    subgraph "Configuration"
        PyProject["pyproject.toml<br/>version = 0.0.4"]
    end
    
    CLI -->|"[project.scripts]"| Server
    ConfigGen -->|"python -m"| Main
    
    Server -->|imports| Client
    Server -->|imports| Utils
    Server -->|imports| Const
    Server -->|imports| Exceptions
    
    Client -->|imports| Const
    Client -->|imports| Exceptions
    
    Utils -->|imports| Const
    
    PyProject -.->|"defines version"| Init
    PyProject -.->|"defines entry point"| CLI
```

**Sources:** [pyproject.toml:1-31](), [minimax_mcp/__init__.py:1-4](), [minimax_mcp/server.py:1-27]()

---

## Module Organization

### Core Modules

| Module | Purpose | Key Exports |
|--------|---------|-------------|
| `__init__.py` | Package initialization | `__version__` |
| `server.py` | MCP server implementation | `main()`, `web_search()`, `understand_image()` |
| `client.py` | API client abstraction | `MinimaxAPIClient` |
| `utils.py` | Helper functions | `process_image_url()` |
| `const.py` | Constants and configuration | `ENV_MINIMAX_API_KEY`, `ENV_MINIMAX_API_HOST`, etc. |
| `exceptions.py` | Custom exception types | `MinimaxAPIError`, `MinimaxRequestError`, `MinimaxAuthError` |
| `__main__.py` | Config file generator | MCP client configuration generation |

### Import Dependencies

The module dependency graph shows a layered architecture where higher-level modules depend on lower-level utilities:

```mermaid
graph LR
    subgraph "Layer 1: Foundation"
        Const["const.py"]
        Exceptions["exceptions.py"]
    end
    
    subgraph "Layer 2: Infrastructure"
        Client["client.py"]
        Utils["utils.py"]
    end
    
    subgraph "Layer 3: Application"
        Server["server.py"]
    end
    
    subgraph "Layer 4: Entry Points"
        Main["__main__.py"]
    end
    
    Client -->|imports| Const
    Client -->|imports| Exceptions
    Utils -->|imports| Const
    
    Server -->|imports| Client
    Server -->|imports| Utils
    Server -->|imports| Const
    Server -->|imports| Exceptions
    
    Main -->|imports| Const
```

**Analysis:** This dependency structure ensures clean separation of concerns. Foundation modules (`const.py`, `exceptions.py`) have no internal dependencies. Infrastructure modules (`client.py`, `utils.py`) depend only on foundation modules. The application layer (`server.py`) orchestrates all components.

**Sources:** [minimax_mcp/server.py:14-25]()

---

## Version Management

The package version is defined in two locations, which must be kept in sync:

### Package Version in `__init__.py`

```python
__version__ = "0.0.3"
```

This version string is accessible via:
```python
from minimax_mcp import __version__
```

[minimax_mcp/__init__.py:1-4]()

### Distribution Version in `pyproject.toml`

```toml
[project]
name = "minimax-coding-plan-mcp"
version = "0.0.4"
```

[pyproject.toml:1-3]()

### Version Synchronization

**Important:** As of the current codebase state, there is a version mismatch:
- `__init__.py`: `0.0.3`
- `pyproject.toml`: `0.0.4`

The canonical version for distribution is defined in `pyproject.toml`. The `__init__.py` version should be updated to match for consistency. Build and deployment scripts use the `pyproject.toml` version when creating distribution packages.

**Sources:** [minimax_mcp/__init__.py:3](), [pyproject.toml:3]()

---

## Entry Points and CLI

### Command-Line Entry Point

The package defines a console script entry point in `pyproject.toml`:

```toml
[project.scripts]
minimax-coding-plan-mcp = "minimax_mcp.server:main"
```

This creates the `minimax-coding-plan-mcp` command that executes the `main()` function in [minimax_mcp/server.py:172-175]():

```python
def main():
    print("Starting Minimax MCP server")
    """Run the Minimax MCP server"""
    mcp.run()
```

### Execution Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant Shell
    participant EntryPoint["Entry Point<br/>(minimax-coding-plan-mcp)"]
    participant ServerMain["server.py:main()"]
    participant FastMCP["FastMCP.run()"]
    participant STDIO["STDIO Transport"]
    
    User->>Shell: "minimax-coding-plan-mcp"
    Shell->>EntryPoint: Resolve console_scripts
    EntryPoint->>ServerMain: Call main()
    ServerMain->>ServerMain: "print('Starting...')"
    ServerMain->>FastMCP: mcp.run()
    FastMCP->>STDIO: Start MCP server on stdio
    STDIO-->>User: Server ready for MCP protocol
```

**Sources:** [pyproject.toml:30-31](), [minimax_mcp/server.py:172-175]()

### Python Module Execution

The package also supports execution as a Python module for configuration generation:

```bash
python -m minimax_mcp
```

This invokes `minimax_mcp/__main__.py`, which generates MCP client configuration files rather than starting the server.

**Sources:** Based on standard Python package behavior with `__main__.py`

---

## Distribution Configuration

### Package Metadata

The `pyproject.toml` file defines all distribution metadata:

| Field | Value |
|-------|-------|
| Package Name | `minimax-coding-plan-mcp` |
| Version | `0.0.4` |
| Description | Specialized MiniMax MCP server for coding-plan users |
| License | MIT |
| Python Version | `>=3.10` |
| Build Backend | `setuptools.build_meta` |

[pyproject.toml:1-46]()

### Dependencies

The package defines runtime and development dependencies:

**Runtime Dependencies:**
```toml
dependencies = [
    "mcp[cli]>=1.6.0",
    "python-dotenv>=1.0.1",
    "requests>=2.31.0",
]
```

**Development Dependencies:**
```toml
[project.optional-dependencies]
dev = [
    "pre-commit>=3.6.2",
    "ruff>=0.3.0",
    "fastmcp>=0.4.1",
    "pytest>=8.0.0",
    "pytest-cov>=4.1.0",
    "twine>=6.1.0",
    "build>=1.0.3",
]
```

[pyproject.toml:24-42]()

### Build System

The package uses `setuptools` as the build backend:

```toml
[build-system]
requires = ["setuptools>=45", "wheel"]
build-backend = "setuptools.build_meta"
```

This configuration is used by build tools (`uv build`, `python -m build`) to create distribution packages (`.whl` and `.tar.gz` files).

[pyproject.toml:44-46]()

---

## Package Import Structure

### Public API Surface

The package exposes a minimal public API through `__init__.py`:

```python
"""Minimax Coding Plan MCP Server package."""

__version__ = "0.0.3"
```

Only the version string is exported. Other components are internal implementation details not intended for direct import by external code.

### Internal Module Access

While not part of the public API, the package modules can be accessed for development or testing:

```python
from minimax_mcp.server import web_search, understand_image
from minimax_mcp.client import MinimaxAPIClient
from minimax_mcp.utils import process_image_url
from minimax_mcp.const import ENV_MINIMAX_API_KEY
from minimax_mcp.exceptions import MinimaxAPIError
```

However, the primary interface is through the MCP protocol via the `minimax-coding-plan-mcp` CLI command, not Python imports.

**Sources:** [minimax_mcp/__init__.py:1-4]()

---

## Testing Configuration

The `pyproject.toml` includes pytest configuration for the test suite:

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
addopts = "-v --cov=minimax_mcp --cov-report=term-missing"
```

This configuration:
- Looks for tests in the `tests/` directory
- Discovers test files matching `test_*.py`
- Runs with verbose output and coverage reporting for the `minimax_mcp` package

[pyproject.toml:48-51]()

---

## Summary

The `minimax_mcp` package follows Python packaging best practices with:

1. **Clear naming convention:** Hyphenated PyPI name, underscored Python package
2. **Single entry point:** `minimax-coding-plan-mcp` command defined in `pyproject.toml`
3. **Layered module organization:** Foundation → Infrastructure → Application
4. **Minimal public API:** Only `__version__` exported from `__init__.py`
5. **Standard build system:** Uses `setuptools` with modern `pyproject.toml` configuration

The package structure supports both development workflows (via `uv` and development dependencies) and production distribution (via PyPI with minimal runtime dependencies).

**Sources:** [pyproject.toml:1-51](), [minimax_mcp/__init__.py:1-4](), [minimax_mcp/server.py:1-180]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-CN.md](README-CN.md)
- [README.md](README.md)
- [minimax_mcp/server.py](minimax_mcp/server.py)

</details>



This document covers advanced configuration, deployment scenarios, and integration patterns for power users of the minimax-coding-plan-mcp server. It assumes familiarity with basic setup and configuration (see [Configuration](#2.2) and [MCP Client Setup](#2.3)).

Topics covered include transport mechanism selection, resource mode configuration for optimizing image handling, and integrating the server with custom MCP clients beyond the standard implementations.

---

## 8.1 Transport Mechanisms

The minimax-coding-plan-mcp server supports two transport mechanisms for MCP protocol communication: **stdio** (standard input/output) and **SSE** (Server-Sent Events). The transport mechanism determines how the MCP client and server exchange messages.

### Transport Comparison

| Aspect | stdio | SSE |
|--------|-------|-----|
| **Deployment** | Local process spawned by client | Local or remote HTTP server |
| **Communication** | Through `stdout`/`stdin` pipes | Through HTTP network requests |
| **Image Input** | Local file paths and URLs | URLs recommended (base64 for local) |
| **Use Case** | Development and desktop clients | Cloud deployment, multiple clients |
| **Process Model** | One server process per client | Single server for multiple clients |

**Sources:** [README.md:86-92]()

### stdio Transport Architecture

The stdio transport is the default mode used by desktop MCP clients like Claude Desktop and Cursor. The client spawns the server as a child process and communicates through standard I/O streams.

```mermaid
sequenceDiagram
    participant Client as "MCP Client<br/>(Claude/Cursor)"
    participant Process as "Server Process<br/>uvx minimax-coding-plan-mcp"
    participant FastMCP as "FastMCP Framework<br/>mcp.run()"
    participant API as "Minimax API"
    
    Client->>Process: "Spawn subprocess"
    Process->>Process: "load_dotenv()"
    Process->>FastMCP: "Initialize FastMCP('Minimax')"
    FastMCP-->>Process: "Server ready"
    Process-->>Client: "Connected via stdio"
    
    Client->>FastMCP: "MCP Request via stdin<br/>(JSON-RPC)"
    FastMCP->>FastMCP: "Route to tool handler"
    FastMCP->>API: "POST /v1/coding_plan/*"
    API-->>FastMCP: "API Response"
    FastMCP-->>Client: "MCP Response via stdout<br/>(JSON-RPC)"
    
    Client->>Process: "Terminate"
    Process->>Process: "Cleanup and exit"
```

**stdio Configuration Example:**

```json
{
  "mcpServers": {
    "MiniMax": {
      "command": "uvx",
      "args": ["minimax-coding-plan-mcp"],
      "env": {
        "MINIMAX_API_KEY": "your-key",
        "MINIMAX_API_HOST": "https://api.minimax.io"
      }
    }
  }
}
```

**Sources:** [minimax_mcp/server.py:172-179](), [README.md:54-73]()

### SSE Transport Architecture

SSE transport enables the server to run as a standalone HTTP service, supporting multiple concurrent clients and cloud deployment scenarios.

```mermaid
graph TB
    subgraph "Client Layer"
        Client1["MCP Client 1"]
        Client2["MCP Client 2"]
        Client3["MCP Client 3"]
    end
    
    subgraph "Network Layer"
        LB["Load Balancer<br/>(Optional)"]
    end
    
    subgraph "Server Layer"
        SSEServer["FastMCP SSE Server<br/>mcp.run(transport='sse')"]
        ToolRegistry["Tool Registry<br/>web_search<br/>understand_image"]
    end
    
    subgraph "Backend Layer"
        APIClient["MinimaxAPIClient"]
        SearchAPI["Minimax Search API"]
        VLMAPI["Minimax VLM API"]
    end
    
    Client1 -.->|"HTTP/SSE"| LB
    Client2 -.->|"HTTP/SSE"| LB
    Client3 -.->|"HTTP/SSE"| LB
    
    LB --> SSEServer
    SSEServer --> ToolRegistry
    ToolRegistry --> APIClient
    
    APIClient --> SearchAPI
    APIClient --> VLMAPI
```

**SSE Configuration Pattern:**

To run the server in SSE mode, modify the `main()` function or use FastMCP's transport parameter:

```python
# In minimax_mcp/server.py, modify main():
def main():
    mcp.run(transport='sse', host='0.0.0.0', port=8080)
```

Then configure clients to connect via HTTP:

```json
{
  "mcpServers": {
    "MiniMax": {
      "url": "http://your-server:8080/sse",
      "env": {
        "MINIMAX_API_KEY": "your-key",
        "MINIMAX_API_HOST": "https://api.minimax.io"
      }
    }
  }
}
```

**Sources:** [minimax_mcp/server.py:37-38](), [README.md:86-92]()

### Transport Selection Guidelines

**Choose stdio when:**
- Running locally for single-user desktop applications
- Using Claude Desktop, Cursor, or similar desktop MCP clients
- Processing local files frequently with `understand_image` tool
- Simplicity and zero network configuration are priorities

**Choose SSE when:**
- Deploying to cloud infrastructure (AWS, GCP, Azure)
- Supporting multiple concurrent users/clients
- Centralizing API key management and rate limiting
- Integrating with web applications or custom frontends
- Image inputs are primarily URLs rather than local files

**Sources:** [README.md:86-92]()

---

## 8.2 Resource Mode Configuration

The `MINIMAX_API_RESOURCE_MODE` environment variable controls how the server handles image resources for the `understand_image` tool. This configuration affects performance, bandwidth usage, and deployment architecture.

### Resource Modes

| Mode | Description | Image Processing | Use Case |
|------|-------------|------------------|----------|
| `url` | Pass URLs directly to API | No local processing | Cloud deployment, URL-only inputs |
| `local` | Read and base64-encode files | Local file reading + encoding | Local deployment, file system access |

**Default Behavior:** The server uses the `process_image_url()` utility function which automatically detects input type and applies appropriate processing.

**Sources:** [minimax_mcp/server.py:142](), [minimax_mcp/utils.py]()

### Image Processing Pipeline with Resource Modes

```mermaid
flowchart TB
    Input["Image Source Input<br/>image_source parameter"]
    
    StripPrefix["Strip @ Prefix<br/>(if present)"]
    
    DetectType{"Detect Input Type"}
    
    URLPath["HTTP/HTTPS URL"]
    LocalPath["Local File Path<br/>(relative or absolute)"]
    
    URLMode{"MINIMAX_API_RESOURCE_MODE"}
    LocalMode{"MINIMAX_API_RESOURCE_MODE"}
    
    URLPassthrough["Pass URL Directly<br/>No processing"]
    URLFetch["Fetch & Base64 Encode<br/>(if mode=local)"]
    
    LocalRead["Read File from Filesystem<br/>os.path methods"]
    LocalBase64["Base64 Encode Image<br/>+ Format Detection"]
    LocalError["File Not Found Error"]
    
    APIPayload["Build VLM API Payload<br/>{prompt, image_url}"]
    
    Input --> StripPrefix
    StripPrefix --> DetectType
    
    DetectType -->|"Starts with http://<br/>or https://"| URLPath
    DetectType -->|"Filesystem path"| LocalPath
    
    URLPath --> URLMode
    URLMode -->|"url (default)"| URLPassthrough
    URLMode -->|"local"| URLFetch
    
    LocalPath --> LocalMode
    LocalMode -->|"any"| LocalRead
    
    LocalRead -->|"Success"| LocalBase64
    LocalRead -->|"Failure"| LocalError
    
    URLPassthrough --> APIPayload
    URLFetch --> APIPayload
    LocalBase64 --> APIPayload
```

**Sources:** [minimax_mcp/server.py:131-142](), [minimax_mcp/utils.py]()

### Configuration Examples

#### URL Mode (Cloud Deployment)

Optimized for cloud deployments where all images are accessible via URLs:

```bash
# .env configuration
MINIMAX_API_KEY=your-key
MINIMAX_API_HOST=https://api.minimax.io
MINIMAX_API_RESOURCE_MODE=url
```

In this mode:
- `understand_image(prompt, "https://example.com/image.jpg")` → URL passed directly
- `understand_image(prompt, "/local/file.jpg")` → Reads file and base64-encodes
- Reduces server bandwidth for URL inputs
- Faster processing for remote images

#### Local Mode (Development/Desktop)

Optimized for local development with frequent file system access:

```bash
# .env configuration
MINIMAX_API_KEY=your-key
MINIMAX_API_HOST=https://api.minimax.io
MINIMAX_API_RESOURCE_MODE=local
```

In this mode:
- All images (URLs and local paths) are processed locally
- URLs are fetched and converted to base64
- Useful for debugging and consistent processing
- Higher bandwidth usage for API calls

**Sources:** [minimax_mcp/server.py:14-30]()

### Resource Mode Implementation Details

The `process_image_url()` utility function in [minimax_mcp/utils.py]() implements the resource mode logic. Key behaviors:

```mermaid
graph LR
    subgraph "process_image_url Function"
        Input["image_source:<br/>str"]
        
        Check1{"Starts with @?"}
        Strip["Strip @ prefix"]
        
        Check2{"HTTP/HTTPS URL?"}
        URLHandler["URL Processing"]
        FileHandler["File Processing"]
        
        URLReturn["Return URL<br/>(or base64 if mode=local)"]
        FileReturn["Return base64<br/>data URL"]
        
        Input --> Check1
        Check1 -->|"Yes"| Strip
        Check1 -->|"No"| Check2
        Strip --> Check2
        
        Check2 -->|"Yes"| URLHandler
        Check2 -->|"No"| FileHandler
        
        URLHandler --> URLReturn
        FileHandler --> FileReturn
    end
```

**Image Format Support:**
- JPEG (`.jpg`, `.jpeg`)
- PNG (`.png`)
- WebP (`.webp`)

Unsupported formats (PDF, GIF, PSD, SVG) will result in errors from the Minimax VLM API.

**Sources:** [minimax_mcp/server.py:111-126](), [minimax_mcp/utils.py]()

---

## 8.3 Custom Client Integration

The minimax-coding-plan-mcp server implements the standard MCP protocol and can integrate with any MCP-compatible client beyond Claude Desktop and Cursor.

### MCP Protocol Requirements

Custom clients must implement the MCP protocol specification:

| Component | Requirement | Implementation |
|-----------|-------------|----------------|
| **Transport** | stdio or SSE | JSON-RPC over stdio pipes or HTTP SSE |
| **Tool Discovery** | List available tools | Server exposes `web_search`, `understand_image` |
| **Tool Invocation** | Call tools with parameters | JSON-RPC method calls |
| **Response Handling** | Parse `TextContent` responses | JSON deserialization |

**Sources:** [minimax_mcp/server.py:40-169]()

### Custom Client Architecture

```mermaid
graph TB
    subgraph "Custom Client Implementation"
        ClientApp["Custom Client Application"]
        MCPClient["MCP Client Library<br/>(SDK or custom)"]
        Transport["Transport Layer<br/>(stdio or HTTP)"]
    end
    
    subgraph "minimax-coding-plan-mcp Server"
        FastMCP["FastMCP Framework<br/>mcp = FastMCP('Minimax')"]
        WebSearch["@mcp.tool<br/>web_search"]
        UnderstandImage["@mcp.tool<br/>understand_image"]
    end
    
    subgraph "Configuration"
        EnvVars["Environment Variables<br/>MINIMAX_API_KEY<br/>MINIMAX_API_HOST<br/>ENV_FASTMCP_LOG_LEVEL"]
    end
    
    ClientApp --> MCPClient
    MCPClient --> Transport
    Transport -->|"JSON-RPC Protocol"| FastMCP
    
    FastMCP --> WebSearch
    FastMCP --> UnderstandImage
    
    EnvVars -.->|"Configure"| FastMCP
```

**Sources:** [minimax_mcp/server.py:27-38]()

### Integration Patterns

#### Pattern 1: Python SDK Integration

For Python-based custom clients, use the official MCP SDK:

```python
# Custom client example (not part of repo)
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

server_params = StdioServerParameters(
    command="uvx",
    args=["minimax-coding-plan-mcp"],
    env={
        "MINIMAX_API_KEY": "your-key",
        "MINIMAX_API_HOST": "https://api.minimax.io"
    }
)

async with stdio_client(server_params) as (read, write):
    async with ClientSession(read, write) as session:
        # Initialize connection
        await session.initialize()
        
        # List available tools
        tools = await session.list_tools()
        # Returns: [web_search, understand_image]
        
        # Call web_search tool
        result = await session.call_tool("web_search", {"query": "Python MCP"})
        # result.content[0].text contains JSON response
```

**Sources:** [minimax_mcp/server.py:40-101]()

#### Pattern 2: HTTP SSE Integration

For web applications or non-Python clients:

```javascript
// Custom web client example (not part of repo)
const client = new MCPClient({
    transport: 'sse',
    url: 'http://your-server:8080/sse',
    headers: {
        'Authorization': 'Bearer your-token'
    }
});

await client.connect();

// Call understand_image tool
const result = await client.callTool('understand_image', {
    prompt: 'Describe this image',
    image_source: 'https://example.com/photo.jpg'
});

console.log(result.content[0].text);
```

**Sources:** [README.md:86-92]()

### Tool Schema Discovery

Custom clients can discover tool schemas programmatically:

```mermaid
sequenceDiagram
    participant Client as "Custom MCP Client"
    participant Server as "FastMCP Server<br/>mcp.run()"
    participant Registry as "Tool Registry"
    
    Client->>Server: "tools/list request"
    Server->>Registry: "Get registered tools"
    Registry-->>Server: "[web_search, understand_image]"
    Server-->>Client: "Tool list with schemas"
    
    Note over Client: "Parse tool descriptions<br/>and parameter schemas"
    
    Client->>Server: "tools/call: web_search<br/>{query: 'test'}"
    Server->>Server: "Validate parameters"
    Server->>Server: "Execute tool handler"
    Server-->>Client: "TextContent response"
```

**Tool Schemas:**

The `web_search` tool schema (extracted from [minimax_mcp/server.py:40-75]()):
- **Name:** `web_search`
- **Parameters:**
  - `query` (string, required): Search query string
- **Returns:** `TextContent` with JSON string containing `organic`, `related_searches`, `base_resp`

The `understand_image` tool schema (extracted from [minimax_mcp/server.py:104-130]()):
- **Name:** `understand_image`
- **Parameters:**
  - `prompt` (string, required): Analysis instruction
  - `image_source` (string, required): URL or file path
- **Returns:** `TextContent` with analysis text

**Sources:** [minimax_mcp/server.py:40-169]()

### Environment Variable Injection

Custom clients must inject required environment variables when spawning the server:

```mermaid
graph LR
    subgraph "Client Configuration"
        ClientConfig["Client Config File"]
        EnvBuilder["Environment Builder"]
    end
    
    subgraph "Environment Variables"
        APIKey["MINIMAX_API_KEY<br/>(required)"]
        APIHost["MINIMAX_API_HOST<br/>(required)"]
        LogLevel["ENV_FASTMCP_LOG_LEVEL<br/>(optional, default: WARNING)"]
    end
    
    subgraph "Server Process"
        LoadEnv["load_dotenv()<br/>Line 27"]
        Validate["Validate Required Vars<br/>Lines 32-35"]
        Initialize["Initialize FastMCP<br/>Line 37"]
    end
    
    ClientConfig --> EnvBuilder
    EnvBuilder --> APIKey
    EnvBuilder --> APIHost
    EnvBuilder --> LogLevel
    
    APIKey --> LoadEnv
    APIHost --> LoadEnv
    LogLevel --> LoadEnv
    
    LoadEnv --> Validate
    Validate -->|"Success"| Initialize
    Validate -->|"Failure"| Error["ValueError:<br/>ENV var required"]
```

**Required Environment Variables:**

| Variable | Required | Purpose | Values |
|----------|----------|---------|--------|
| `MINIMAX_API_KEY` | Yes | Authenticate with Minimax API | API key from platform |
| `MINIMAX_API_HOST` | Yes | API endpoint (regional) | `https://api.minimax.io` or `https://api.minimaxi.com` |
| `ENV_FASTMCP_LOG_LEVEL` | No | FastMCP logging verbosity | `DEBUG`, `INFO`, `WARNING` (default), `ERROR` |

**Sources:** [minimax_mcp/server.py:27-35](), [minimax_mcp/const.py]()

### Error Handling in Custom Clients

Custom clients must handle error responses returned as `TextContent`:

```mermaid
flowchart TB
    ToolCall["Client calls MCP tool"]
    
    ServerExec{"Server Execution"}
    
    Success["Successful Execution"]
    ReqError["MinimaxRequestError<br/>(Client-side validation)"]
    APIError["MinimaxAPIError<br/>(API communication)"]
    
    SuccessResp["TextContent<br/>type='text'<br/>text=result_data"]
    ErrorResp["TextContent<br/>type='text'<br/>text='Failed to...: error'"]
    
    ClientParse["Client parses response"]
    
    CheckText{"Response text<br/>starts with<br/>'Failed to'?"}
    
    HandleSuccess["Process successful result"]
    HandleError["Handle error case"]
    
    ToolCall --> ServerExec
    
    ServerExec -->|"Valid input<br/>API success"| Success
    ServerExec -->|"Invalid input"| ReqError
    ServerExec -->|"API failure"| APIError
    
    Success --> SuccessResp
    ReqError --> ErrorResp
    APIError --> ErrorResp
    
    SuccessResp --> ClientParse
    ErrorResp --> ClientParse
    
    ClientParse --> CheckText
    CheckText -->|"No"| HandleSuccess
    CheckText -->|"Yes"| HandleError
```

**Error Response Patterns:**

From `web_search` ([minimax_mcp/server.py:97-101]()):
```
"Failed to perform search: <error message>"
```

From `understand_image` ([minimax_mcp/server.py:165-169]()):
```
"Failed to perform VLM analysis: <error message>"
```

**Sources:** [minimax_mcp/server.py:79-101](), [minimax_mcp/server.py:135-169](), [minimax_mcp/exceptions.py]()

### Custom Client Checklist

When integrating a custom MCP client:

- [ ] Implement MCP protocol transport (stdio or SSE)
- [ ] Inject `MINIMAX_API_KEY` and `MINIMAX_API_HOST` environment variables
- [ ] Handle tool discovery via `tools/list` RPC method
- [ ] Parse tool schemas for `web_search` and `understand_image`
- [ ] Implement tool invocation via `tools/call` RPC method
- [ ] Parse `TextContent` responses (both success and error cases)
- [ ] Handle error messages starting with "Failed to..."
- [ ] Respect regional API constraints (key/host matching)
- [ ] Configure logging via `ENV_FASTMCP_LOG_LEVEL` if needed
- [ ] Test with both URL and local file inputs for `understand_image`

**Sources:** [minimax_mcp/server.py:1-179](), [README.md:54-92]()

---

# Page: Transport Mechanisms

# Transport Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-CN.md](README-CN.md)
- [README.md](README.md)
- [minimax_mcp/server.py](minimax_mcp/server.py)

</details>



## Purpose and Scope

This document explains the transport layer mechanisms used by the minimax-coding-plan-mcp server to communicate with MCP clients. The transport layer defines how the server exchanges messages with clients like Claude Desktop, Cursor, and Windsurf.

The MCP protocol supports multiple transport mechanisms, and this server leverages the FastMCP framework to implement them. This page covers the two primary transport types (stdio and SSE), their implementation details, and deployment considerations.

For information about how resources like images are handled based on deployment mode, see [Resource Mode Configuration](#8.2). For details on the FastMCP framework integration, see [FastMCP Integration](#3.2).

---

## Transport Layer Architecture

The minimax-coding-plan-mcp server uses the FastMCP framework to abstract transport layer complexity. The server code remains transport-agnostic, while FastMCP handles protocol-level communication details.

```mermaid
graph TB
    subgraph "MCP Clients"
        Claude["Claude Desktop<br/>(stdio)"]
        Cursor["Cursor IDE<br/>(stdio)"]
        CustomClient["Custom Client<br/>(SSE/stdio)"]
    end
    
    subgraph "Transport Layer"
        StdioTransport["stdio Transport<br/>stdin/stdout"]
        SSETransport["SSE Transport<br/>HTTP/EventSource"]
    end
    
    subgraph "minimax-coding-plan-mcp Server"
        FastMCPInstance["FastMCP('Minimax')<br/>server.py:37"]
        MCPRun["mcp.run()<br/>server.py:175"]
        
        subgraph "Registered Tools"
            WebSearch["web_search"]
            UnderstandImage["understand_image"]
        end
    end
    
    subgraph "Deployment Modes"
        LocalDeploy["Local Process<br/>(stdio only)"]
        CloudDeploy["Cloud Service<br/>(SSE recommended)"]
    end
    
    Claude -->|"JSON-RPC over stdio"| StdioTransport
    Cursor -->|"JSON-RPC over stdio"| StdioTransport
    CustomClient -->|"JSON-RPC over SSE"| SSETransport
    CustomClient -->|"JSON-RPC over stdio"| StdioTransport
    
    StdioTransport --> FastMCPInstance
    SSETransport --> FastMCPInstance
    
    FastMCPInstance --> WebSearch
    FastMCPInstance --> UnderstandImage
    
    MCPRun -.->|"configures"| StdioTransport
    MCPRun -.->|"configures"| SSETransport
    
    LocalDeploy -.->|"uses"| StdioTransport
    CloudDeploy -.->|"uses"| SSETransport
```

**Sources:** [minimax_mcp/server.py:37](), [minimax_mcp/server.py:175](), [README.md:86-93]()

---

## Standard I/O (stdio) Transport

### Overview

The stdio transport uses standard input and output streams for communication between the MCP client and server. This is the default and most common transport mechanism for locally-running MCP servers.

### How stdio Works

```mermaid
sequenceDiagram
    participant Client as "MCP Client<br/>(Claude Desktop)"
    participant Process as "Server Process<br/>(uvx minimax-coding-plan-mcp)"
    participant FastMCP as "FastMCP.run()<br/>server.py:175"
    participant Tool as "Tool Functions<br/>(web_search, etc.)"
    
    Client->>Process: Spawn subprocess
    Process->>FastMCP: Initialize with log_level<br/>server.py:37
    FastMCP->>FastMCP: Setup stdio transport
    FastMCP-->>Client: Ready (via stdout)
    
    Client->>Process: JSON-RPC request (stdin)
    Process->>FastMCP: Parse request
    FastMCP->>Tool: Execute tool
    Tool-->>FastMCP: Return TextContent
    FastMCP->>Process: Serialize response
    Process-->>Client: JSON-RPC response (stdout)
```

### Configuration

When configured in MCP clients, stdio transport is specified using the `command` and `args` fields:

```json
{
  "mcpServers": {
    "MiniMax": {
      "command": "uvx",
      "args": ["minimax-coding-plan-mcp"],
      "env": {
        "MINIMAX_API_KEY": "...",
        "MINIMAX_API_HOST": "..."
      }
    }
  }
}
```

The client spawns the server as a subprocess and communicates via stdin/stdout pipes.

### Characteristics

| Aspect | Details |
|--------|---------|
| **Communication Channel** | stdin (input) and stdout (output) |
| **Process Model** | Subprocess spawned by client |
| **Network Required** | No |
| **File Access** | Full local filesystem access |
| **Resource Handling** | Can process local files directly |
| **Logging** | Configured via `ENV_FASTMCP_LOG_LEVEL` [server.py:30]() |
| **Use Cases** | Claude Desktop, Cursor, Windsurf, local development |

**Sources:** [README.md:86-93](), [minimax_mcp/server.py:30](), [minimax_mcp/server.py:37]()

---

## Server-Sent Events (SSE) Transport

### Overview

SSE transport enables the MCP server to run as a standalone network service, communicating with clients over HTTP using Server-Sent Events for server-to-client messages and HTTP POST for client-to-server requests.

### How SSE Works

```mermaid
sequenceDiagram
    participant Client as "MCP Client<br/>(Custom/Cloud)"
    participant HTTP as "HTTP Endpoint<br/>(FastMCP SSE)"
    participant FastMCP as "FastMCP Instance<br/>server.py:37"
    participant Tool as "Tool Functions"
    
    Client->>HTTP: GET /sse (EventSource)
    HTTP-->>Client: Connection established
    
    Client->>HTTP: POST /message<br/>JSON-RPC request
    HTTP->>FastMCP: Parse request
    FastMCP->>Tool: Execute tool
    Tool-->>FastMCP: Return TextContent
    FastMCP->>HTTP: Prepare response
    HTTP-->>Client: SSE event with result
```

### Configuration Implications

SSE transport requires different deployment considerations:

```json
{
  "deployment": "cloud",
  "transport": "sse",
  "endpoint": "https://your-server.example.com",
  "resource_mode": "url"
}
```

When using SSE in cloud deployments, the `MINIMAX_API_RESOURCE_MODE` should typically be set to `url` to avoid file system access issues (see [Resource Mode Configuration](#8.2)).

### Characteristics

| Aspect | Details |
|--------|---------|
| **Communication Channel** | HTTP/HTTPS with EventSource |
| **Process Model** | Long-running server process |
| **Network Required** | Yes |
| **File Access** | Limited (cloud deployments) |
| **Resource Handling** | Best with URLs rather than local files |
| **Deployment** | Docker, cloud platforms, dedicated servers |
| **Use Cases** | Multi-client scenarios, cloud deployments, scalable services |

**Sources:** [README.md:86-93]()

---

## Transport Comparison

| Feature | stdio | SSE |
|---------|-------|-----|
| **Deployment Location** | Local only | Local or cloud |
| **Client Connection** | 1:1 (subprocess per client) | 1:N (multiple clients) |
| **Communication** | stdin/stdout pipes | HTTP network |
| **Local File Support** | ✅ Full support | ⚠️ Limited (cloud) / ✅ Full (local) |
| **URL Resource Support** | ✅ Supported | ✅ Supported |
| **FastMCP Configuration** | `mcp.run()` default | `mcp.run()` with SSE options |
| **Setup Complexity** | Low | Medium |
| **Scalability** | One instance per client | Shared instance |
| **Common MCP Clients** | Claude Desktop, Cursor, Windsurf | Custom integrations, OpenAI Agents |

**Sources:** [README.md:86-93]()

---

## FastMCP Transport Implementation

### Server Initialization

The transport mechanism is abstracted by the FastMCP framework. The server code creates a single `FastMCP` instance and calls `run()`:

```python
# From server.py:37
mcp = FastMCP("Minimax", log_level=fastmcp_log_level)

# From server.py:175
mcp.run()
```

FastMCP automatically detects or configures the appropriate transport based on how the server is invoked.

### Logging Configuration

Transport-level logging is controlled by the `FASTMCP_LOG_LEVEL` environment variable:

```python
# From server.py:30
fastmcp_log_level = os.getenv(ENV_MINIMAX_FASTMCP_LOG_LEVEL) or "WARNING"
```

Valid values: `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`

Setting this to `DEBUG` reveals detailed transport-layer message exchanges, useful for troubleshooting protocol issues.

### Transport-Agnostic Tool Implementation

Tools registered with `@mcp.tool()` work identically regardless of transport:

```python
# From server.py:40-75
@mcp.tool(description="...")
def web_search(query: str) -> TextContent:
    # Implementation is transport-agnostic
    response_data = api_client.post("/v1/coding_plan/search", json=payload)
    return TextContent(type="text", text=json.dumps(response_data))
```

The `TextContent` response type is serialized by FastMCP according to the active transport protocol.

**Sources:** [minimax_mcp/server.py:30](), [minimax_mcp/server.py:37](), [minimax_mcp/server.py:40-75](), [minimax_mcp/server.py:175]()

---

## Deployment Considerations by Transport

### stdio Deployment Workflow

```mermaid
graph LR
    subgraph "Local Machine"
        ClientConfig["Client Config<br/>claude_desktop_config.json"]
        Client["MCP Client<br/>(Claude/Cursor)"]
        UVX["uvx command<br/>(package manager)"]
        ServerProcess["Server Process<br/>(stdio mode)"]
        LocalFS["Local Filesystem<br/>(images, files)"]
    end
    
    ClientConfig -->|"configures"| Client
    Client -->|"spawns"| UVX
    UVX -->|"runs"| ServerProcess
    ServerProcess <-->|"stdin/stdout"| Client
    ServerProcess -->|"reads"| LocalFS
    
    style ServerProcess fill:#e8f4f8
    style LocalFS fill:#fff4e6
```

**Deployment Steps:**
1. Install `uvx` package manager
2. Configure MCP client with `command: "uvx"` and `args: ["minimax-coding-plan-mcp"]`
3. Set environment variables (`MINIMAX_API_KEY`, `MINIMAX_API_HOST`)
4. Client automatically spawns server subprocess
5. Server has full local filesystem access

**Use When:**
- Running Claude Desktop, Cursor, or Windsurf
- Processing local image files with `understand_image` tool
- Single-user development environment
- No network infrastructure needed

**Sources:** [README.md:54-72]()

---

### SSE Deployment Workflow

```mermaid
graph TB
    subgraph "Cloud/Server Environment"
        ServerProcess["Long-running Server<br/>(SSE mode)"]
        HTTPEndpoint["HTTP/SSE Endpoint<br/>(port 8000)"]
        CloudStorage["Cloud Storage<br/>(S3, CDN)"]
    end
    
    subgraph "Client Networks"
        Client1["MCP Client 1"]
        Client2["MCP Client 2"]
        ClientN["MCP Client N"]
    end
    
    ServerProcess -->|"exposes"| HTTPEndpoint
    ServerProcess -->|"accesses"| CloudStorage
    
    Client1 -->|"HTTP/SSE"| HTTPEndpoint
    Client2 -->|"HTTP/SSE"| HTTPEndpoint
    ClientN -->|"HTTP/SSE"| HTTPEndpoint
    
    style ServerProcess fill:#e8f4f8
    style CloudStorage fill:#fff4e6
```

**Deployment Steps:**
1. Deploy server to cloud platform (Docker, Kubernetes, etc.)
2. Configure server to run with SSE transport
3. Set `MINIMAX_API_RESOURCE_MODE=url` for cloud deployments
4. Configure clients to connect to server HTTP endpoint
5. Use URL-based image resources instead of local files

**Use When:**
- Multi-client scenarios (team environments)
- Cloud-based deployment required
- Centralized server management preferred
- Using `understand_image` with cloud-hosted images (URLs)

**Sources:** [README.md:86-93]()

---

## Resource Handling by Transport

The transport mechanism affects how the `understand_image` tool handles image resources:

### stdio Transport Resource Flow

```mermaid
flowchart LR
    LocalFile["Local File<br/>/Users/me/image.png"]
    ProcessImageURL["process_image_url()<br/>utils.py"]
    Base64["Base64 Encoded<br/>data:image/png;base64,..."]
    API["MiniMax VLM API<br/>/v1/coding_plan/vlm"]
    
    LocalFile -->|"file path"| ProcessImageURL
    ProcessImageURL -->|"reads file"| Base64
    Base64 -->|"payload"| API
    
    style ProcessImageURL fill:#e8f4f8
```

**stdio behavior:**
- Server can access local filesystem
- `process_image_url()` reads local files and base64-encodes them
- Both local files and URLs work seamlessly

### SSE Transport Resource Flow

```mermaid
flowchart LR
    URLResource["URL Resource<br/>https://example.com/image.png"]
    ProcessImageURL["process_image_url()<br/>utils.py"]
    PassThrough["URL Pass-through<br/>(no encoding)"]
    API["MiniMax VLM API<br/>/v1/coding_plan/vlm"]
    
    URLResource -->|"URL string"| ProcessImageURL
    ProcessImageURL -->|"validates"| PassThrough
    PassThrough -->|"payload"| API
    
    style ProcessImageURL fill:#e8f4f8
```

**SSE behavior (cloud deployment):**
- Limited or no local filesystem access
- Best practice: use URLs for image resources
- `MINIMAX_API_RESOURCE_MODE=url` recommended (see [Resource Mode Configuration](#8.2))
- Local file paths may fail depending on deployment

**Sources:** [minimax_mcp/utils.py](), [README.md:92-93]()

---

## Common Transport Issues and Troubleshooting

### stdio Issues

| Issue | Symptoms | Solution |
|-------|----------|----------|
| **Subprocess spawn failure** | `spawn uvx ENOENT` error | Use absolute path to `uvx` in client config [README.md:120-125]() |
| **Logging pollution** | Extra output breaking protocol | Ensure no `print()` statements in server code; use `fastmcp_log_level` |
| **Blocked stdout** | Client hangs or freezes | Check for buffering issues; FastMCP handles this automatically |

### SSE Issues

| Issue | Symptoms | Solution |
|-------|----------|----------|
| **Connection timeout** | Clients cannot connect | Verify server is running and firewall allows connections |
| **File access errors** | `understand_image` fails with local paths | Use URLs or set proper file permissions |
| **CORS errors** | Browser-based clients fail | Configure appropriate CORS headers in SSE server |

### General Debugging

Enable debug logging to inspect transport-level communication:

```bash
# Set in client configuration
"env": {
  "MINIMAX_FASTMCP_LOG_LEVEL": "DEBUG",
  ...
}
```

This reveals JSON-RPC message exchanges and transport-specific diagnostics.

**Sources:** [minimax_mcp/server.py:30](), [README.md:120-125]()

---

## Summary

The minimax-coding-plan-mcp server supports two transport mechanisms through the FastMCP framework:

- **stdio**: Default for local deployments, used by Claude Desktop and Cursor, provides full filesystem access
- **SSE**: Designed for cloud deployments, supports multiple clients, recommended with URL-based resources

The server code at [minimax_mcp/server.py:37]() and [minimax_mcp/server.py:175]() remains transport-agnostic, allowing the same tool implementations to work across both transports. Choose the transport based on deployment environment and resource access requirements.

**Sources:** [minimax_mcp/server.py:37](), [minimax_mcp/server.py:175](), [README.md:86-93]()

---

# Page: Resource Mode Configuration

# Resource Mode Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [minimax_mcp/server.py](minimax_mcp/server.py)
- [minimax_mcp/utils.py](minimax_mcp/utils.py)

</details>



## Purpose and Scope

This document explains the `MINIMAX_API_RESOURCE_MODE` environment variable and its impact on image handling within the minimax-coding-plan-mcp server. Resource mode controls how the `understand_image` tool processes image inputs before sending them to the Minimax VLM API.

For general configuration setup, see [Configuration](#2.2). For details on the overall image processing pipeline, see [Image Processing Pipeline](#4.2.1).

---

## Overview

The resource mode configuration determines the strategy used to prepare image data for API transmission. The server supports two modes:

| Mode | Value | Behavior |
|------|-------|----------|
| **URL Mode** | `url` | Preserves HTTP/HTTPS URLs as-is; converts local files to base64 |
| **Local Mode** | `local` | Converts all images (URLs and local files) to base64 data URLs |

**Default Behavior**: When `MINIMAX_API_RESOURCE_MODE` is not set, the server operates in `url` mode (the default).

**Sources**: [.env.example:4-5]()

---

## Configuration

### Environment Variable

The resource mode is configured via the `MINIMAX_API_RESOURCE_MODE` environment variable:

```bash
# URL mode (default) - keep HTTP/HTTPS URLs as-is
MINIMAX_API_RESOURCE_MODE=url

# Local mode - convert all images to base64
MINIMAX_API_RESOURCE_MODE=local
```

### Configuration File Location

Add this variable to your `.env` file in the project root, or set it in your MCP client configuration:

**Example `.env` file**:
```env
MINIMAX_API_KEY=your_api_key_here
MINIMAX_API_HOST=https://api.minimax.chat
MINIMAX_API_RESOURCE_MODE=local
```

**Example Claude Desktop Configuration**:
```json
{
  "mcpServers": {
    "minimax-coding-plan-mcp": {
      "command": "uvx",
      "args": ["minimax-coding-plan-mcp"],
      "env": {
        "MINIMAX_API_KEY": "your_api_key",
        "MINIMAX_API_HOST": "https://api.minimax.chat",
        "MINIMAX_API_RESOURCE_MODE": "local"
      }
    }
  }
}
```

**Sources**: [.env.example:1-5]()

---

## Implementation Details

### Image Processing Flow by Mode

The `process_image_url` function in `utils.py` implements the resource mode behavior. Here's how different input types are handled:

#### Configuration Flow Diagram

```mermaid
flowchart TB
    EnvVar["MINIMAX_API_RESOURCE_MODE<br/>Environment Variable"]
    ServerInit["server.py<br/>Server Initialization"]
    ConstModule["const.py<br/>ENV_MINIMAX_API_RESOURCE_MODE"]
    ProcessFunc["utils.process_image_url()<br/>Image Processing Function"]
    
    EnvVar -->|"loaded by"| ServerInit
    ServerInit -->|"reads constant from"| ConstModule
    ServerInit -->|"configures behavior of"| ProcessFunc
    
    subgraph "Image Input Types"
        HTTPInput["HTTP/HTTPS URL<br/>https://example.com/image.jpg"]
        LocalInput["Local File Path<br/>/path/to/image.png"]
        Base64Input["Base64 Data URL<br/>data:image/png;base64,..."]
    end
    
    HTTPInput --> ProcessFunc
    LocalInput --> ProcessFunc
    Base64Input --> ProcessFunc
    
    subgraph "Mode-Specific Processing"
        URLMode["URL Mode (default)<br/>HTTP URLs passed through<br/>Local files converted to base64"]
        LocalMode["Local Mode<br/>All inputs converted to base64"]
    end
    
    ProcessFunc -->|"mode=url"| URLMode
    ProcessFunc -->|"mode=local"| LocalMode
    
    subgraph "API Transmission"
        URLOutput["image_url: 'https://...'"]
        Base64Output["image_url: 'data:image/...;base64,...'"]
    end
    
    URLMode --> URLOutput
    URLMode --> Base64Output
    LocalMode --> Base64Output
    
    URLOutput --> VLM["Minimax VLM API<br/>/v1/coding_plan/vlm"]
    Base64Output --> VLM
```

**Sources**: [minimax_mcp/utils.py:9-84](), [minimax_mcp/server.py:131-169]()

---

### Current Implementation

The current implementation in `process_image_url` always converts images to base64 data URLs regardless of mode setting:

| Input Type | Processing Steps | Output Format |
|------------|------------------|---------------|
| **HTTP/HTTPS URL** | 1. Download image via `requests.get()`<br/>2. Extract content from response<br/>3. Detect format from `content-type` header<br/>4. Encode to base64<br/>5. Build data URL | `data:image/{format};base64,{data}` |
| **Local File Path** | 1. Check file existence<br/>2. Read file binary data<br/>3. Detect format from extension<br/>4. Encode to base64<br/>5. Build data URL | `data:image/{format};base64,{data}` |
| **Base64 Data URL** | 1. Validate `data:` prefix<br/>2. Pass through as-is | Original data URL |

**Code Reference**: [minimax_mcp/utils.py:36-83]()

**Sources**: [minimax_mcp/utils.py:9-84]()

---

### Image Format Detection

#### For HTTP/HTTPS URLs

Format detection uses the `content-type` HTTP header:

```python
# From utils.py:42-52
content_type = image_response.headers.get('content-type', '').lower()
if 'jpeg' in content_type or 'jpg' in content_type:
    image_format = 'jpeg'
elif 'png' in content_type:
    image_format = 'png'
elif 'webp' in content_type:
    image_format = 'webp'
else:
    image_format = 'jpeg'  # Default fallback
```

#### For Local Files

Format detection uses file extension:

```python
# From utils.py:70-77
image_format = 'jpeg'  # Default
if image_url.lower().endswith('.png'):
    image_format = 'png'
elif image_url.lower().endswith('.webp'):
    image_format = 'webp'
elif image_url.lower().endswith(('.jpg', '.jpeg')):
    image_format = 'jpeg'
```

**Supported Formats**: JPEG, PNG, WebP

**Sources**: [minimax_mcp/utils.py:42-77]()

---

## Mode Comparison

### URL Mode (Default)

**Advantages**:
- Reduced bandwidth for server-to-API communication when using HTTP URLs
- Faster processing for remote images (no download required on server)
- Lower memory usage on server
- Suitable for production deployments with reliable image URLs

**Disadvantages**:
- Requires Minimax API to download images directly
- May fail if image URLs require authentication
- Network latency depends on API's ability to fetch images

**Use Cases**:
- Images hosted on CDNs or public URLs
- Large images that would be expensive to encode
- High-throughput scenarios where server resources are constrained

---

### Local Mode

**Advantages**:
- Full control over image data before API transmission
- Works with images requiring authentication or special headers
- Consistent behavior regardless of image source
- Better error handling for image download failures

**Disadvantages**:
- Increased bandwidth usage (base64 encoding adds ~33% overhead)
- Higher memory consumption on server
- Slower processing for remote images (download + encode)
- Larger payload sizes in API requests

**Use Cases**:
- Private or authenticated image sources
- Images that require preprocessing or validation
- Environments with strict security requirements
- Testing and development scenarios

**Sources**: [minimax_mcp/utils.py:36-83]()

---

## Data Size Impact

### Base64 Encoding Overhead

Base64 encoding increases data size by approximately **33%**:

| Original Image Size | Base64 Encoded Size | Overhead |
|---------------------|---------------------|----------|
| 100 KB | ~133 KB | +33 KB |
| 500 KB | ~665 KB | +165 KB |
| 1 MB | ~1.33 MB | +333 KB |
| 5 MB | ~6.65 MB | +1.65 MB |

### Request Payload Comparison

```mermaid
graph LR
    subgraph "URL Mode Request"
        URLPayload["Payload Size: ~200 bytes<br/>{<br/>  prompt: 'Describe this',<br/>  image_url: 'https://...'<br/>}"]
    end
    
    subgraph "Local Mode Request"
        LocalPayload["Payload Size: ~1.33 MB<br/>{<br/>  prompt: 'Describe this',<br/>  image_url: 'data:image/png;base64,...'<br/>}"]
    end
    
    URLPayload -->|"API downloads<br/>image separately"| API["Minimax VLM API"]
    LocalPayload -->|"Image data embedded<br/>in request"| API
```

**Sources**: [minimax_mcp/utils.py:54-56](), [minimax_mcp/utils.py:79-80]()

---

## Special Input Handling

### @ Prefix Stripping

The `process_image_url` function automatically strips the `@` prefix from file paths, which some MCP clients use to denote file references:

```python
# From utils.py:27-29
if image_url.startswith("@"):
    image_url = image_url[1:]
```

**Example Transformations**:
- `@Documents/photo.jpg` → `Documents/photo.jpg`
- `@/Users/name/image.png` → `/Users/name/image.png`
- `@https://example.com/img.jpg` → `https://example.com/img.jpg`

This behavior is mode-independent and always applied before format detection.

**Sources**: [minimax_mcp/utils.py:27-29](), [minimax_mcp/server.py:121-124]()

---

## Error Handling

### Mode-Specific Errors

| Mode | Potential Errors | Exception Type |
|------|------------------|----------------|
| **URL Mode** | Image URL returns 403/404<br/>Network timeout<br/>Invalid content-type | `MinimaxRequestError` |
| **Local Mode** | File not found<br/>Permission denied<br/>Unsupported format<br/>Memory exhaustion (large files) | `MinimaxRequestError` |

### Error Flow Diagram

```mermaid
flowchart TB
    Input["image_source parameter"]
    ProcessFunc["process_image_url()"]
    
    Input --> ProcessFunc
    
    subgraph "URL Processing"
        HTTPCheck{"Starts with<br/>http:// or https://?"}
        Download["requests.get(image_url)"]
        DownloadSuccess{"Status OK?"}
        DownloadError["RequestException<br/>raised"]
        Base64Encode1["base64.b64encode()"]
    end
    
    subgraph "File Processing"
        FileCheck{"File exists?"}
        FileNotFound["Raise MinimaxRequestError<br/>'file does not exist'"]
        ReadFile["open(image_url, 'rb')"]
        ReadSuccess{"Read OK?"}
        ReadError["IOError<br/>raised"]
        Base64Encode2["base64.b64encode()"]
    end
    
    ProcessFunc --> HTTPCheck
    HTTPCheck -->|"Yes"| Download
    HTTPCheck -->|"No"| FileCheck
    
    Download --> DownloadSuccess
    DownloadSuccess -->|"Yes"| Base64Encode1
    DownloadSuccess -->|"No"| DownloadError
    
    DownloadError -->|"Wrap as"| RequestError1["MinimaxRequestError<br/>'Failed to download image'"]
    
    FileCheck -->|"Yes"| ReadFile
    FileCheck -->|"No"| FileNotFound
    
    ReadFile --> ReadSuccess
    ReadSuccess -->|"Yes"| Base64Encode2
    ReadSuccess -->|"No"| ReadError
    
    ReadError -->|"Wrap as"| RequestError2["MinimaxRequestError<br/>'Failed to read local file'"]
    
    Base64Encode1 --> Output["Return data URL"]
    Base64Encode2 --> Output
    RequestError1 --> Handler["Error caught by<br/>understand_image()"]
    RequestError2 --> Handler
    FileNotFound --> Handler
    
    Handler --> ErrorResponse["TextContent<br/>'Failed to perform VLM analysis'"]
```

**Sources**: [minimax_mcp/utils.py:58-83](), [minimax_mcp/server.py:165-169]()

---

## Best Practices

### Choosing the Right Mode

**Use URL Mode When**:
- Images are hosted on reliable, public CDNs
- Minimizing server resource usage is important
- Working with large images (> 1 MB)
- Deploying to resource-constrained environments

**Use Local Mode When**:
- Images require authentication headers
- You need to validate/process images before API submission
- Working in air-gapped or security-sensitive environments
- Consistent error handling is critical

### Performance Considerations

#### For URL Mode

```bash
# Recommended for production with public images
MINIMAX_API_RESOURCE_MODE=url

# Ensure images are accessible from Minimax API servers
# Consider CDN geographic distribution
```

#### For Local Mode

```bash
# Recommended for authenticated sources
MINIMAX_API_RESOURCE_MODE=local

# Monitor server memory for large image processing
# Consider implementing image size limits
```

### Security Considerations

| Mode | Security Concern | Mitigation |
|------|------------------|------------|
| **URL Mode** | Images must be publicly accessible to Minimax API | Use signed URLs with expiration |
| **Local Mode** | Server must download and process potentially untrusted images | Implement size limits and format validation |
| **Both** | Credentials embedded in image URLs | Use presigned URLs, not basic auth in URLs |

**Sources**: [minimax_mcp/utils.py:36-59]()

---

## Integration with understand_image Tool

### Tool Call Flow

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Tool as "understand_image()<br/>server.py:131"
    participant Process as "process_image_url()<br/>utils.py:9"
    participant Mode as "Resource Mode Config<br/>MINIMAX_API_RESOURCE_MODE"
    participant API as "Minimax VLM API<br/>/v1/coding_plan/vlm"
    
    Client->>Tool: "tool_call(prompt, image_source)"
    Tool->>Tool: "Validate inputs"
    Tool->>Process: "process_image_url(image_source)"
    
    Process->>Process: "Strip @ prefix if present"
    Process->>Mode: "Check resource mode"
    
    alt URL Mode + HTTP URL
        Process->>Process: "Return URL as-is"
    else Local Mode or Local File
        Process->>Process: "Download/Read image"
        Process->>Process: "base64.b64encode()"
        Process->>Process: "Build data URL"
    end
    
    Process-->>Tool: "processed_image_url"
    
    Tool->>Tool: "Build payload with image_url"
    Tool->>API: "POST {prompt, image_url}"
    
    API-->>Tool: "{content: '...'}"
    Tool->>Tool: "Extract content field"
    Tool-->>Client: "TextContent(text=content)"
```

**Sources**: [minimax_mcp/server.py:131-169](), [minimax_mcp/utils.py:9-84]()

---

## Configuration Validation

The server does not explicitly validate the `MINIMAX_API_RESOURCE_MODE` value at startup. Invalid values are treated as the default (`url` mode).

**Valid Values**:
- `url` (default)
- `local`

**Invalid Values** (treated as `url`):
- `""` (empty string)
- `URL` (case-sensitive)
- `base64`
- Any other string

**Recommendation**: Always use lowercase values (`url` or `local`) to ensure predictable behavior.

**Sources**: [.env.example:4-5]()

---

## Monitoring and Debugging

### Logging Configuration

To debug image processing behavior, increase the FastMCP log level:

```bash
FASTMCP_LOG_LEVEL=DEBUG
```

This will log detailed information about image processing decisions and data transformations.

### Common Debugging Scenarios

| Issue | Diagnostic | Solution |
|-------|------------|----------|
| Large payload errors | Check image size and mode | Switch to `url` mode for large images |
| Image download failures | Check URL accessibility from server | Use `local` mode to debug download issues |
| Inconsistent format detection | Examine `content-type` headers | Explicitly set file extensions |
| Memory issues | Monitor base64 encoding overhead | Implement size limits or use `url` mode |

**Sources**: [minimax_mcp/server.py:30]()

---

## Future Considerations

The resource mode configuration provides flexibility for different deployment scenarios. Consider these extensions:

1. **Streaming Mode**: Process images in chunks for very large files
2. **Cache Mode**: Cache base64-encoded images to avoid re-encoding
3. **Hybrid Mode**: Use URL for public images, base64 for authenticated sources
4. **Compression Mode**: Compress images before encoding to reduce payload size

These modes are not currently implemented but could be added based on user requirements.

**Sources**: [minimax_mcp/utils.py:9-84]()

---

# Page: Custom Client Integration

# Custom Client Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mcp_server_config_demo.json](mcp_server_config_demo.json)
- [minimax_mcp/__main__.py](minimax_mcp/__main__.py)

</details>



This page provides technical guidance for integrating the `minimax-coding-plan-mcp` server with custom MCP clients beyond the standard Claude Desktop and Cursor configurations. It covers server invocation patterns, protocol requirements, and implementation considerations for building custom tooling around the MCP server.

For information about transport mechanisms (stdio vs SSE), see [Transport Mechanisms](#8.1). For basic setup with standard clients, see [MCP Client Setup](#2.3).

---

## Server Configuration Contract

### Configuration Structure

Custom MCP clients must provide a configuration structure that specifies how to spawn and communicate with the server. The standard configuration format follows this schema:

```json
{
  "mcpServers": {
    "<server-name>": {
      "command": "<executable>",
      "args": ["<arg1>", "<arg2>", ...],
      "env": {
        "MINIMAX_API_KEY": "<key>",
        "MINIMAX_API_HOST": "<host>"
      }
    }
  }
}
```

**Required Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `command` | string | Executable to spawn the server process |
| `args` | array | Command-line arguments passed to the executable |
| `env` | object | Environment variables for server configuration |

**Sources:** [README.md:54-73](), [mcp_server_config_demo.json:1-14]()

---

### Command Invocation Methods

```mermaid
graph TB
    Client["Custom MCP Client"]
    
    subgraph "Invocation Methods"
        UVX["uvx Command<br/>Recommended"]
        UV["uv run Command<br/>Local Development"]
        Python["python -m Command<br/>Direct Execution"]
    end
    
    subgraph "Server Initialization"
        Spawn["Process Spawn"]
        LoadEnv["Load Environment Variables"]
        ValidateAPI["Validate API Credentials"]
        InitFastMCP["Initialize FastMCP Server"]
    end
    
    subgraph "Protocol Layer"
        Stdio["stdio Transport"]
        SSE["SSE Transport"]
    end
    
    Client -->|Method 1| UVX
    Client -->|Method 2| UV
    Client -->|Method 3| Python
    
    UVX --> Spawn
    UV --> Spawn
    Python --> Spawn
    
    Spawn --> LoadEnv
    LoadEnv --> ValidateAPI
    ValidateAPI -->|Success| InitFastMCP
    ValidateAPI -->|Failure| Error["ValueError:<br/>Missing API Key"]
    
    InitFastMCP -->|Default| Stdio
    InitFastMCP -->|Optional| SSE
    
    Stdio --> Client
    SSE --> Client
    
    style UVX fill:#90EE90
    style Error fill:#FFB6C6
```

**Title:** Server Invocation and Initialization Flow

The server supports three primary invocation methods:

#### Method 1: uvx (Recommended)

```json
{
  "command": "uvx",
  "args": ["minimax-coding-plan-mcp"]
}
```

The `uvx` command automatically handles package installation and virtual environment management. This is the recommended method for production deployments as it ensures version consistency and dependency isolation.

#### Method 2: uv run (Local Development)

```json
{
  "command": "uv",
  "args": ["run", "minimax-coding-plan-mcp"]
}
```

Useful when developing locally with an editable installation of the package.

#### Method 3: Direct Python Execution

```json
{
  "command": "python",
  "args": ["-m", "minimax_mcp.server"]
}
```

Requires the package to be installed in the Python environment that `python` resolves to. Use absolute paths to `python` executable for explicit control.

**Sources:** [README.md:56-68](), [mcp_server_config_demo.json:4-7]()

---

### Environment Variables

```mermaid
graph TB
    subgraph "Required Configuration"
        APIKey["MINIMAX_API_KEY<br/>Authentication credential"]
        APIHost["MINIMAX_API_HOST<br/>Regional endpoint"]
    end
    
    subgraph "Optional Configuration"
        ResourceMode["MINIMAX_API_RESOURCE_MODE<br/>url | local<br/>Default: url"]
    end
    
    subgraph "Regional Constraints"
        GlobalPair["Global Region:<br/>api.minimax.io<br/>+ global key"]
        MainlandPair["Mainland Region:<br/>api.minimaxi.com<br/>+ mainland key"]
    end
    
    subgraph "Server Validation"
        Validator["server.py:main()<br/>Credential Validation"]
        APIClient["MinimaxAPIClient<br/>Authentication Headers"]
    end
    
    APIKey --> Validator
    APIHost --> Validator
    ResourceMode --> Validator
    
    GlobalPair -.->|Valid Match| Validator
    MainlandPair -.->|Valid Match| Validator
    
    Validator -->|Validated| APIClient
    Validator -->|Invalid| Error["ValueError:<br/>MINIMAX_API_KEY required"]
    
    APIClient -->|Sets| AuthHeader["Authorization: Bearer"]
    APIClient -->|Sets| SourceHeader["X-MiniMax-Source: mcp"]
```

**Title:** Environment Variable Configuration Flow

**Required Variables:**

| Variable | Description | Example Values |
|----------|-------------|----------------|
| `MINIMAX_API_KEY` | API authentication key from MiniMax platform | `sk-cp-...` |
| `MINIMAX_API_HOST` | Regional API endpoint URL | `https://api.minimax.io` (global)<br/>`https://api.minimaxi.com` (mainland) |

**Optional Variables:**

| Variable | Description | Default | Values |
|----------|-------------|---------|--------|
| `MINIMAX_API_RESOURCE_MODE` | Image handling mode for `understand_image` tool | `url` | `url`, `local` |

**Regional Matching Constraint:**

The API key and host must match regionally. Mismatched pairs will result in authentication errors:

```
✅ Valid: Global key + api.minimax.io
✅ Valid: Mainland key + api.minimaxi.com
❌ Invalid: Global key + api.minimaxi.com
❌ Invalid: Mainland key + api.minimax.io
```

**Sources:** [README.md:45-51](), [README.md:113-119]()

---

## Protocol Implementation

### Server Lifecycle Management

```mermaid
sequenceDiagram
    participant Client as "Custom MCP Client"
    participant Process as "Server Process"
    participant Server as "minimax_mcp/server.py<br/>main()"
    participant FastMCP as "FastMCP Instance"
    participant Tools as "Tool Registry"
    
    Client->>Process: 1. Spawn process<br/>with env vars
    Process->>Server: 2. Execute main()
    
    Server->>Server: 3. Load dotenv
    Server->>Server: 4. Validate MINIMAX_API_KEY
    
    alt Missing API Key
        Server->>Process: ValueError
        Process->>Client: Exit code 1
    end
    
    Server->>FastMCP: 5. Create FastMCP("Minimax")
    Server->>FastMCP: 6. Initialize MinimaxAPIClient
    
    FastMCP->>Tools: 7. Register @mcp.tool decorators
    Tools->>Tools: - web_search
    Tools->>Tools: - understand_image
    
    FastMCP->>Process: 8. Start stdio server
    Process->>Client: 9. Ready signal via MCP protocol
    
    Note over Client,Tools: Server ready for tool invocations
    
    Client->>Process: 10. Tool call request
    Process->>FastMCP: Route to tool handler
    FastMCP->>Tools: Execute tool
    Tools->>FastMCP: Return TextContent
    FastMCP->>Process: Serialize response
    Process->>Client: Tool response
```

**Title:** Server Lifecycle and Tool Registration Sequence

Custom clients must handle the complete server lifecycle:

1. **Process Spawning:** Create subprocess with `command` and `args`
2. **Environment Injection:** Pass `env` variables to subprocess
3. **Stdio Connection:** Establish stdin/stdout pipes for communication
4. **Initialization Wait:** Wait for server ready signal via MCP protocol
5. **Tool Availability:** Query available tools after initialization
6. **Request Handling:** Send tool invocation requests following MCP protocol
7. **Response Processing:** Parse MCP protocol responses
8. **Process Cleanup:** Gracefully terminate subprocess on shutdown

**Sources:** [README.md:54-77]()

---

### Tool Registration Contract

```mermaid
graph TB
    subgraph "Server Registration"
        MCPDecorator["@mcp.tool() Decorator"]
        WebSearchFunc["web_search() Function"]
        UnderstandImageFunc["understand_image() Function"]
    end
    
    subgraph "Tool Metadata"
        WSMetadata["web_search<br/>Name: 'web_search'<br/>Description: 'Performs web searches...'<br/>Parameters: query (string)"]
        IMGMetadata["understand_image<br/>Name: 'understand_image'<br/>Description: 'Analyzes images...'<br/>Parameters: prompt, image_source"]
    end
    
    subgraph "Client Discovery"
        ListTools["MCP: tools/list Request"]
        ToolsResponse["MCP: tools/list Response<br/>Array of tool schemas"]
    end
    
    subgraph "Tool Invocation"
        CallTool["MCP: tools/call Request<br/>{name, arguments}"]
        ToolHandler["FastMCP Router<br/>Dispatch to handler"]
        Result["MCP: tools/call Response<br/>TextContent object"]
    end
    
    MCPDecorator --> WebSearchFunc
    MCPDecorator --> UnderstandImageFunc
    
    WebSearchFunc --> WSMetadata
    UnderstandImageFunc --> IMGMetadata
    
    WSMetadata --> ListTools
    IMGMetadata --> ListTools
    
    ListTools --> ToolsResponse
    
    ToolsResponse --> CallTool
    CallTool --> ToolHandler
    ToolHandler -->|Match 'web_search'| WebSearchFunc
    ToolHandler -->|Match 'understand_image'| UnderstandImageFunc
    
    WebSearchFunc --> Result
    UnderstandImageFunc --> Result
```

**Title:** Tool Registration and Invocation Architecture

The server exposes exactly two tools through the MCP protocol:

| Tool Name | Function | Parameters | Return Type |
|-----------|----------|------------|-------------|
| `web_search` | `web_search()` | `query: str` | `TextContent` (JSON string) |
| `understand_image` | `understand_image()` | `prompt: str`<br/>`image_source: str` | `TextContent` (analysis text) |

Custom clients should:

1. Send `tools/list` request to discover available tools
2. Parse the tool schemas from the response
3. Present tools to end users or automated systems
4. Construct `tools/call` requests with proper argument formatting
5. Handle `TextContent` responses containing results or errors

**Sources:** [README.md:94-99]()

---

## Implementation Patterns

### Process Management Pattern

```python
# Pseudocode for custom client implementation
class MinimaxMCPClient:
    def __init__(self, config):
        self.command = config["command"]  # e.g., "uvx"
        self.args = config["args"]        # e.g., ["minimax-coding-plan-mcp"]
        self.env = config["env"]          # API key and host
        self.process = None
        
    def start_server(self):
        """Spawn server process with stdio pipes"""
        self.process = subprocess.Popen(
            [self.command] + self.args,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env={**os.environ, **self.env}
        )
        
        # Wait for initialization
        self.wait_for_ready()
        
    def wait_for_ready(self):
        """Wait for MCP initialization messages"""
        # Read from stdout until server signals ready
        # Parse MCP protocol messages
        pass
        
    def call_tool(self, tool_name, arguments):
        """Invoke a tool via MCP protocol"""
        request = {
            "jsonrpc": "2.0",
            "method": "tools/call",
            "params": {
                "name": tool_name,
                "arguments": arguments
            },
            "id": generate_request_id()
        }
        
        # Send to stdin
        self.send_request(request)
        
        # Read from stdout
        response = self.read_response()
        return response
        
    def shutdown(self):
        """Gracefully terminate server"""
        self.process.terminate()
        self.process.wait(timeout=5)
```

**Sources:** Conceptual pattern based on [README.md:54-77]() and MCP protocol requirements

---

### Error Handling Strategy

```mermaid
graph TB
    subgraph "Client-Side Errors"
        SpawnFail["Process Spawn Failure"]
        ConfigError["Invalid Configuration"]
        TimeoutError["Initialization Timeout"]
    end
    
    subgraph "Server-Side Errors"
        APIKeyError["ValueError:<br/>Missing MINIMAX_API_KEY"]
        AuthError["MinimaxAuthError:<br/>Invalid credentials"]
        NetworkError["MinimaxAPIError:<br/>Network/API failure"]
    end
    
    subgraph "Protocol Errors"
        ToolNotFound["Unknown tool name"]
        InvalidArgs["Invalid tool arguments"]
        ResponseError["Malformed response"]
    end
    
    subgraph "Error Detection"
        StderrMonitor["Monitor stderr stream"]
        ExitCode["Check exit code"]
        ResponseCheck["Validate response structure"]
    end
    
    SpawnFail --> ExitCode
    ConfigError --> StderrMonitor
    TimeoutError --> ExitCode
    
    APIKeyError --> StderrMonitor
    AuthError --> ResponseCheck
    NetworkError --> ResponseCheck
    
    ToolNotFound --> ResponseCheck
    InvalidArgs --> ResponseCheck
    ResponseError --> ResponseCheck
    
    ExitCode --> Recovery["Retry with backoff or fail"]
    StderrMonitor --> Logging["Log error details"]
    ResponseCheck --> UserError["Report to user"]
```

**Title:** Error Handling and Detection Flow

Custom clients must handle errors at multiple layers:

**Configuration Validation:**
- Verify `command` executable exists and is accessible
- Validate environment variables are set
- Check regional API key/host pairing

**Process Management:**
- Handle spawn failures (command not found, permission denied)
- Monitor stderr for server initialization errors
- Detect premature process termination (exit code ≠ 0)

**Protocol Layer:**
- Validate MCP message structure
- Handle tool invocation errors returned in responses
- Implement timeout handling for long-running operations

**Recovery Strategies:**
- Automatic retry with exponential backoff for transient errors
- User notification for configuration errors
- Graceful degradation when tools are unavailable

**Sources:** [README.md:113-126]()

---

## Testing Custom Integration

### Validation Checklist

| Test Case | Validation Method | Expected Outcome |
|-----------|-------------------|------------------|
| Server spawn | Execute command with env vars | Process starts, exits 0 on shutdown |
| API key validation | Start with missing `MINIMAX_API_KEY` | `ValueError` on stderr, exit code 1 |
| Regional mismatch | Use global key with mainland host | `MinimaxAuthError` in tool responses |
| Tool discovery | Send `tools/list` request | Returns 2 tools: `web_search`, `understand_image` |
| `web_search` execution | Call with valid query | Returns JSON with `organic` and `related_searches` |
| `understand_image` execution | Call with image URL | Returns text analysis content |
| Invalid tool call | Call non-existent tool | MCP error response |
| Network failure | Disconnect during API call | `MinimaxAPIError` in response |

---

### Minimal Test Client

```python
# Example: Minimal test client for validation
import subprocess
import json
import sys

def test_minimax_mcp():
    """Minimal test to validate server integration"""
    
    # Configuration
    config = {
        "command": "uvx",
        "args": ["minimax-coding-plan-mcp"],
        "env": {
            "MINIMAX_API_KEY": "your-key-here",
            "MINIMAX_API_HOST": "https://api.minimax.io"
        }
    }
    
    # Spawn server
    process = subprocess.Popen(
        [config["command"]] + config["args"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env={**os.environ, **config["env"]},
        text=True
    )
    
    # Send tools/list request
    request = {
        "jsonrpc": "2.0",
        "method": "tools/list",
        "id": 1
    }
    
    process.stdin.write(json.dumps(request) + "\n")
    process.stdin.flush()
    
    # Read response
    response_line = process.stdout.readline()
    response = json.loads(response_line)
    
    # Validate tools
    tools = response["result"]["tools"]
    assert len(tools) == 2
    assert any(t["name"] == "web_search" for t in tools)
    assert any(t["name"] == "understand_image" for t in tools)
    
    print("✅ Server integration validated")
    
    # Cleanup
    process.terminate()

if __name__ == "__main__":
    test_minimax_mcp()
```

**Note:** This is a simplified example. Production clients should implement complete MCP protocol handling, including proper message framing, error handling, and async communication.

**Sources:** Testing pattern based on [README.md:42-83]() and standard MCP client patterns

---

## Common Integration Patterns

### Pattern 1: IDE Plugin Integration

```mermaid
graph TB
    subgraph "IDE Environment"
        IDEPlugin["IDE Plugin<br/>Extension Code"]
        ConfigLoader["Load MCP Server Config<br/>from IDE settings"]
        ProcessManager["Server Process Manager"]
    end
    
    subgraph "User Interaction"
        Command["User Triggers Command"]
        InputUI["Parameter Input Dialog"]
        ResultDisplay["Display Results in Panel"]
    end
    
    subgraph "MCP Communication"
        MCPClient["MCP Protocol Client"]
        StdioChannel["stdio Communication"]
        ToolInvoker["Tool Call Dispatcher"]
    end
    
    Command --> InputUI
    InputUI --> IDEPlugin
    
    IDEPlugin --> ConfigLoader
    ConfigLoader --> ProcessManager
    ProcessManager --> MCPClient
    
    MCPClient --> StdioChannel
    StdioChannel --> ToolInvoker
    
    ToolInvoker -->|web_search| ResultDisplay
    ToolInvoker -->|understand_image| ResultDisplay
    
    ResultDisplay --> Command
```

**Title:** IDE Plugin Integration Architecture

IDEs like Cursor implement custom MCP client logic that:
- Loads server configuration from IDE settings UI
- Manages long-running server processes across user sessions
- Provides UI for tool parameter input
- Displays tool results in integrated panels

**Sources:** [README.md:82-83]()

---

### Pattern 2: CLI Tool Integration

Custom command-line tools can integrate the MCP server for automation:

```bash
#!/bin/bash
# Example: Wrapper script for automated web search

# Start MCP server in background
uvx minimax-coding-plan-mcp &
SERVER_PID=$!

# Wait for initialization
sleep 2

# Send search request via MCP protocol
echo '{
  "jsonrpc": "2.0",
  "method": "tools/call",
  "params": {
    "name": "web_search",
    "arguments": {"query": "Python MCP protocol"}
  },
  "id": 1
}' | nc localhost 3000  # If using SSE transport

# Cleanup
kill $SERVER_PID
```

**Note:** This example assumes SSE transport. For stdio transport, use pipe-based communication instead.

---

### Pattern 3: Service Integration

```mermaid
graph TB
    subgraph "Application Service"
        WebApp["Web Application"]
        APIEndpoint["REST API Endpoint"]
        RequestQueue["Request Queue"]
    end
    
    subgraph "MCP Server Pool"
        Server1["MCP Server Instance 1"]
        Server2["MCP Server Instance 2"]
        ServerN["MCP Server Instance N"]
    end
    
    subgraph "Load Balancer"
        LB["Server Pool Manager"]
        HealthCheck["Health Monitor"]
    end
    
    WebApp --> APIEndpoint
    APIEndpoint --> RequestQueue
    
    RequestQueue --> LB
    
    LB --> Server1
    LB --> Server2
    LB --> ServerN
    
    HealthCheck -.-> Server1
    HealthCheck -.-> Server2
    HealthCheck -.-> ServerN
    
    Server1 --> Response["Aggregate Results"]
    Server2 --> Response
    ServerN --> Response
    
    Response --> WebApp
```

**Title:** Service-Level MCP Integration with Server Pooling

For high-throughput applications:
- Deploy multiple MCP server instances
- Use process pooling for concurrent requests
- Implement health monitoring and automatic restart
- Consider SSE transport for remote deployment (see [Transport Mechanisms](#8.1))

**Sources:** Conceptual pattern based on transport documentation in [README.md:86-93]()

---

## Advanced Configuration

### Path Resolution

When specifying the `command` field, clients may need to resolve absolute paths:

```bash
# Find uvx absolute path
which uvx
# Output: /usr/local/bin/uvx

# Use in configuration
{
  "command": "/usr/local/bin/uvx",
  "args": ["minimax-coding-plan-mcp"]
}
```

This is particularly important on Windows or in environments with complex PATH configurations.

**Sources:** [README.md:120-126]()

---

### Resource Mode Configuration

For the `understand_image` tool, the `MINIMAX_API_RESOURCE_MODE` environment variable affects behavior:

| Mode | Description | Use Case |
|------|-------------|----------|
| `url` | Pass image URLs directly to API (default) | Cloud deployment, public images |
| `local` | Base64-encode local files before sending | Local development, private images |

Custom clients should:
- Allow users to configure this mode based on deployment
- Handle file path resolution for `local` mode
- Implement appropriate error messages when files are not found

For detailed information on resource mode behavior, see [Resource Mode Configuration](#8.2).

**Sources:** Derived from transport documentation in [README.md:86-93]()

---

## Summary

Custom MCP client integration requires:

1. **Proper server invocation** using `uvx`, `uv`, or `python` with correct arguments
2. **Environment variable injection** with valid API credentials and regional matching
3. **MCP protocol implementation** for tool discovery and invocation
4. **Robust error handling** at configuration, process, and protocol layers
5. **Testing and validation** to ensure correct integration

The `minimax-coding-plan-mcp` server follows standard MCP conventions, making it compatible with any MCP-compliant client implementation. The key integration points are the configuration format, environment variables, and the two exposed tools (`web_search` and `understand_image`).

**Sources:** [README.md:1-144](), [mcp_server_config_demo.json:1-14](), [minimax_mcp/__main__.py:1-100]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/Bug Report for MCP.yml](.github/ISSUE_TEMPLATE/Bug Report for MCP.yml)
- [.github/ISSUE_TEMPLATE/Feature request.yml](.github/ISSUE_TEMPLATE/Feature request.yml)
- [pyproject.toml](pyproject.toml)

</details>



This document provides guidelines for contributing to the `minimax-coding-plan-mcp` project. It covers the process of reporting issues, submitting code changes, and ensuring contributions meet project quality standards.

For information about setting up a development environment and running the server locally, see [Development](#6). For detailed instructions on testing, code quality tools, and deployment, see sections [6.3](#6.3), [6.4](#6.4), and [6.5](#6.5).

---

## Reporting Issues

The project uses GitHub Issue templates to standardize bug reports and feature requests. Issues should be filed at the repository's GitHub Issues page with appropriate templates.

### Bug Reports

Bug reports should use the "Bug Report for MCP&API" template, which requires the following information:

| Field | Required | Purpose |
|-------|----------|---------|
| **Models Used** | Yes | Identify which Minimax model is involved (e.g., MiniMax-M1, speech-02-hd) |
| **Scenario Description** | No | Brief description of the use case and framework |
| **Environment Information** | Yes | OS, Python version, package versions from `pip list` |
| **Trace-ID** | Yes | Request trace ID from the API response headers |
| **Description** | Yes | Detailed bug description with reproduction steps |

Before filing a bug report, contributors must verify:
1. They have followed the README instructions in the repository
2. They have checked official Minimax documentation and existing GitHub issues
3. The issue is reproducible and not already documented

**Bug Report Template Structure:**

The template [.github/ISSUE_TEMPLATE/Bug Report for MCP.yml:1-101]() includes structured sections:
- **Steps to reproduce** - Numbered list of actions that trigger the bug
- **Expected results** - What should happen
- **Actual behaviors** - What actually happens
- **Error logs** - Full error messages and stack traces
- **Screenshots** - Visual evidence of the problem

Common bug categories include:
- Authentication errors (regional API key mismatches)
- MCP tool invocation failures
- Image processing errors in `understand_image`
- Network connectivity issues with Minimax APIs

**Sources:** [.github/ISSUE_TEMPLATE/Bug Report for MCP.yml:1-101]()

### Feature Requests

Feature requests should use the "Feature Request" template with the following structure:

| Field | Required | Description |
|-------|----------|-------------|
| **Feature about** | Yes | Brief summary including use case and framework |
| **Proposal - Introduction** | Yes | Detailed description of the proposed feature |
| **Proposal - Rational** | Yes | Use cases and benefits of the feature |
| **Proposal - Anything else** | No | References, examples, or implementation suggestions |

The proposal section [.github/ISSUE_TEMPLATE/Feature request.yml:20-39]() should articulate:
- What functionality is being requested
- Why the feature would be valuable to users
- How similar features are implemented in other projects (if applicable)

**Sources:** [.github/ISSUE_TEMPLATE/Feature request.yml:1-40]()

---

## Development Workflow

The following diagram illustrates the complete contribution workflow from initial issue creation through merged pull request:

### Contribution Process Flow

```mermaid
flowchart TD
    Issue["Create GitHub Issue<br/>(Bug or Feature Request)"]
    Triage["Issue Triaged<br/>by Maintainers"]
    Fork["Fork Repository"]
    Clone["git clone"]
    Branch["git checkout -b feature/xyz"]
    
    subgraph "Development Environment"
        Setup["scripts/setup.sh<br/>Create venv with uv"]
        Install["uv pip install -e '.[dev]'"]
        PreCommit["pre-commit install"]
    end
    
    subgraph "Make Changes"
        Code["Implement Changes"]
        Test["pytest with coverage"]
        Lint["ruff check & format"]
        DevRun["scripts/dev.sh<br/>Manual Testing"]
    end
    
    Commit["git commit -m 'message'"]
    PreCommitHook["pre-commit hooks run"]
    Push["git push origin feature/xyz"]
    PR["Create Pull Request"]
    
    subgraph "Review Process"
        CICheck["GitHub Actions CI"]
        CodeReview["Maintainer Code Review"]
        Changes["Request Changes"]
        Approve["Approve PR"]
    end
    
    Merge["Merge to main"]
    
    Issue --> Triage
    Triage --> Fork
    Fork --> Clone
    Clone --> Branch
    Branch --> Setup
    Setup --> Install
    Install --> PreCommit
    PreCommit --> Code
    Code --> Test
    Test --> Lint
    Lint --> DevRun
    DevRun --> Commit
    Commit --> PreCommitHook
    PreCommitHook --> Push
    Push --> PR
    PR --> CICheck
    CICheck --> CodeReview
    CodeReview --> Changes
    CodeReview --> Approve
    Changes --> Code
    Approve --> Merge
```

**Sources:** [pyproject.toml:33-42]()

### Setting Up Your Fork

1. **Fork the repository** on GitHub to create your own copy
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/YOUR_USERNAME/MiniMax-Coding-Plan-MCP.git
   cd MiniMax-Coding-Plan-MCP
   ```
3. **Add upstream remote** to track the main repository:
   ```bash
   git remote add upstream https://github.com/MiniMax-AI/MiniMax-Coding-Plan-MCP.git
   ```

**Sources:** Repository structure inferred from context

### Development Environment Setup

Contributors must set up a complete development environment with all quality tools. The process is detailed in [Development Environment Setup](#6.1), but the key steps are:

1. Run [scripts/setup.sh]() to create a virtual environment using `uv`
2. Install the package with development dependencies: `uv pip install -e ".[dev]"`
3. Install pre-commit hooks: `pre-commit install`

The development dependencies defined in [pyproject.toml:33-42]() include:

| Package | Purpose |
|---------|---------|
| `pre-commit>=3.6.2` | Git hook framework for quality checks |
| `ruff>=0.3.0` | Fast Python linter and formatter |
| `fastmcp>=0.4.1` | Development server with hot reloading |
| `pytest>=8.0.0` | Testing framework |
| `pytest-cov>=4.1.0` | Code coverage reporting |
| `twine>=6.1.0` | Package publishing to PyPI |
| `build>=1.0.3` | PEP 517 build frontend |

**Sources:** [pyproject.toml:33-42]()

### Making Changes

When implementing changes:

1. **Create a feature branch** with a descriptive name:
   ```bash
   git checkout -b feature/add-new-tool
   # or
   git checkout -b fix/image-processing-bug
   ```

2. **Implement your changes** following the codebase patterns:
   - Tools should follow the pattern in [minimax_mcp/server.py]()
   - Use type hints for all function signatures
   - Add docstrings to public functions and classes

3. **Run tests** to ensure no regressions (see [Testing](#6.3)):
   ```bash
   pytest
   ```

4. **Check code quality** with `ruff` (see [Code Quality Tools](#6.4)):
   ```bash
   ruff check .
   ruff format .
   ```

5. **Test manually** using the development server:
   ```bash
   scripts/dev.sh
   ```

**Sources:** [pyproject.toml:48-51](), [pyproject.toml:34-36]()

---

## Code Quality Requirements

All contributions must pass automated quality checks enforced by pre-commit hooks and CI pipelines.

### Pre-commit Hook Pipeline

```mermaid
flowchart LR
    Commit["git commit"]
    
    subgraph "Pre-commit Hooks"
        TrailingWS["Remove Trailing Whitespace"]
        EndOfFile["Fix End of Files"]
        YAMLCheck["Check YAML Syntax"]
        LargeFiles["Check for Large Files"]
        RuffCheck["ruff check<br/>Linting"]
        RuffFormat["ruff format<br/>Code Formatting"]
    end
    
    Pass["Commit Succeeds"]
    Fail["Commit Blocked<br/>Fix Issues"]
    
    Commit --> TrailingWS
    TrailingWS --> EndOfFile
    EndOfFile --> YAMLCheck
    YAMLCheck --> LargeFiles
    LargeFiles --> RuffCheck
    RuffCheck --> RuffFormat
    RuffFormat --> Pass
    
    RuffCheck -.->|Errors Found| Fail
    RuffFormat -.->|Changes Made| Fail
    Fail -.->|Fix & Retry| Commit
```

**Sources:** [pyproject.toml:34-36]()

### Testing Requirements

Contributions that add or modify functionality must include tests. The project uses `pytest` with coverage requirements configured in [pyproject.toml:48-51]():

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
addopts = "-v --cov=minimax_mcp --cov-report=term-missing"
```

Test files should:
- Be located in the `tests/` directory
- Follow the naming pattern `test_*.py`
- Aim for high coverage of new code paths
- Test both success and error cases

See [Testing](#6.3) for detailed guidance on writing and running tests.

**Sources:** [pyproject.toml:48-51]()

### Code Style Guidelines

The project uses `ruff` for both linting and formatting. The configuration in [pyproject.toml:34-36]() specifies `ruff>=0.3.0`.

Key style requirements:
- **Python version:** Minimum Python 3.10 [pyproject.toml:23]()
- **Type hints:** Required for all public function signatures
- **Docstrings:** Required for public modules, classes, and functions
- **Line length:** Automatically enforced by `ruff format`
- **Import sorting:** Automatically handled by `ruff`

**Sources:** [pyproject.toml:23](), [pyproject.toml:34-36]()

---

## Pull Request Process

### Creating a Pull Request

After pushing your changes to your fork, create a pull request with:

1. **Clear title** describing the change (e.g., "Add support for PDF image analysis")
2. **Description** that includes:
   - Reference to the related issue (e.g., "Fixes #42")
   - Summary of what changed
   - Any breaking changes or migration notes
   - Testing performed

3. **Checklist verification:**
   - [ ] Tests pass locally (`pytest`)
   - [ ] Code passes linting (`ruff check .`)
   - [ ] Code is formatted (`ruff format .`)
   - [ ] Pre-commit hooks pass
   - [ ] Documentation updated (if applicable)

### Review Process

Pull requests will be reviewed by project maintainers. The review process includes:

| Review Aspect | Criteria |
|---------------|----------|
| **Functionality** | Does the code solve the stated problem? |
| **Tests** | Are new features tested? Do tests cover edge cases? |
| **Code Quality** | Does code follow project patterns and style? |
| **Documentation** | Are public APIs documented? Is the README updated if needed? |
| **Breaking Changes** | Are breaking changes justified and documented? |

Reviewers may request changes. Contributors should:
1. Address all feedback
2. Push additional commits to the same branch
3. Re-request review when ready

### Merge Criteria

Pull requests are merged when:
- All automated checks pass (CI, pre-commit hooks)
- At least one maintainer approves the changes
- All review comments are resolved
- The branch is up-to-date with `main`

**Sources:** Development workflow inferred from project structure

---

## Issue Template Reference

### Bug Report Template Structure

The complete bug report template defines the following workflow:

```mermaid
flowchart TD
    Start["Open Bug Report Issue"]
    
    Model["Specify Model Used<br/>e.g., MiniMax-M1"]
    Scenario["Describe Scenario<br/>Framework/Platform"]
    
    subgraph "Validation Checklist"
        ReadREADME["✓ Followed GitHub READMEs"]
        CheckDocs["✓ Checked official docs"]
        CheckIssues["✓ Searched existing issues"]
    end
    
    Environment["Provide Environment Info<br/>OS, Python, Packages"]
    TraceID["Provide Trace-ID<br/>from Request Header"]
    
    subgraph "Detailed Description"
        Steps["Steps to Reproduce"]
        Expected["Expected Results"]
        Actual["Actual Behaviors"]
        Logs["Error Logs"]
        Screenshots["Screenshots"]
    end
    
    Submit["Submit Issue"]
    
    Start --> Model
    Model --> Scenario
    Scenario --> ReadREADME
    ReadREADME --> CheckDocs
    CheckDocs --> CheckIssues
    CheckIssues --> Environment
    Environment --> TraceID
    TraceID --> Steps
    Steps --> Expected
    Expected --> Actual
    Actual --> Logs
    Logs --> Screenshots
    Screenshots --> Submit
```

Key required fields in [.github/ISSUE_TEMPLATE/Bug Report for MCP.yml:11-101]():
- **Models Used** (line 13-19): Identifies the Minimax model involved
- **Environment Information** (line 42-54): System details including OS, Python version, and package versions
- **Trace-ID** (line 56-62): The trace ID from the API request header for debugging
- **Description** (line 64-100): Structured bug description with steps to reproduce

**Sources:** [.github/ISSUE_TEMPLATE/Bug Report for MCP.yml:1-101]()

### Feature Request Template Structure

The feature request template [.github/ISSUE_TEMPLATE/Feature request.yml:1-40]() includes:

- **Feature about** (line 12-18): Brief summary of the feature
- **Proposal** (line 20-39): Detailed description with three subsections:
  - Introduction: What is being requested
  - Rational: Why this feature would be valuable
  - Anything else: References or implementation suggestions

This structured approach ensures feature requests provide sufficient context for maintainers to evaluate feasibility and priority.

**Sources:** [.github/ISSUE_TEMPLATE/Feature request.yml:1-40]()

---

## Package Metadata and Contribution Context

Contributors should be aware of the package metadata defined in [pyproject.toml:1-46]():

```toml
[project]
name = "minimax-coding-plan-mcp"
version = "0.0.4"
description = "Specialized MiniMax Model Context Protocol (MCP) server designed for coding-plan users"
authors = [
    { name = "Roy Wu", email = "zhengyu@minimax.chat" },
]
```

Key information:
- **License:** MIT License [pyproject.toml:9]() - permissive open source license
- **Status:** Beta (Development Status :: 4 - Beta) [pyproject.toml:11]()
- **Python version:** Requires Python 3.10+ [pyproject.toml:23]()
- **Entry point:** `minimax-coding-plan-mcp` command maps to `minimax_mcp.server:main` [pyproject.toml:31]()

When contributing, consider:
- The project is in beta, so breaking changes are possible but should be well-documented
- Contributions should support Python 3.10 and newer
- The MIT license allows broad use and modification

**Sources:** [pyproject.toml:1-46]()

---

## Summary

Contributing to `minimax-coding-plan-mcp` follows a standard open source workflow:

1. **Report issues** using structured templates for bugs or feature requests
2. **Set up a development environment** with all quality tools installed
3. **Make changes** following code quality standards and testing requirements
4. **Submit pull requests** with clear descriptions and passing CI checks
5. **Respond to review feedback** and iterate until approval

For detailed development instructions, see the [Development](#6) section and its subsections. For specific guidance on testing, code quality, and deployment, consult sections [6.3](#6.3), [6.4](#6.4), and [6.5](#6.5).

**Sources:** [pyproject.toml:1-52](), [.github/ISSUE_TEMPLATE/Bug Report for MCP.yml:1-101](), [.github/ISSUE_TEMPLATE/Feature request.yml:1-40]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page documents the licensing terms under which the minimax-coding-plan-mcp project is distributed. It explains the MIT License that governs the use, modification, and distribution of this software, and identifies where licensing information appears in the codebase.

For information about contributing to the project and development workflows, see [Contributing](#9).

---

## License Type

The minimax-coding-plan-mcp project is distributed under the **MIT License**, a permissive open-source license that allows broad freedom to use, modify, and redistribute the software with minimal restrictions.

**Sources:** [LICENSE:1](), [README.md:29-31]()

---

## License Terms

### Permissions

The MIT License grants the following permissions to any person obtaining a copy of the software:

| Permission | Description |
|------------|-------------|
| **Use** | Freedom to use the software for any purpose, including commercial applications |
| **Modify** | Right to modify the source code and create derivative works |
| **Distribute** | Ability to distribute copies of the original software |
| **Sublicense** | Permission to incorporate the software into larger works under different licenses |
| **Sell** | Right to sell copies of the software or derivative works |
| **Private Use** | Freedom to use and modify the software privately without obligation to share changes |

**Sources:** [LICENSE:5-9]()

### Conditions

The license imposes two simple conditions:

1. **Copyright Notice Preservation**: The copyright notice must be included in all copies or substantial portions of the software
2. **License Text Inclusion**: The full license text must be included with all distributed copies

**Sources:** [LICENSE:11-13]()

### Disclaimer of Warranty

The software is provided "AS IS" without any warranty. The license explicitly disclaims:

- **Warranties of MERCHANTABILITY**: No guarantee that the software is suitable for any particular purpose
- **FITNESS FOR A PARTICULAR PURPOSE**: No assurance the software meets specific requirements
- **NONINFRINGEMENT**: No warranty regarding intellectual property rights

The authors and copyright holders bear no liability for claims, damages, or other liabilities arising from the software's use.

**Sources:** [LICENSE:15-21]()

---

## Copyright Information

```
Copyright 2025 MiniMax AI.
```

This copyright notice identifies MiniMax AI as the copyright holder for the year 2025. All rights are granted under the MIT License terms.

**Sources:** [LICENSE:3]()

---

## License Distribution in Project

### License File Location

The complete license text is located at:

```
LICENSE
```

This file contains the full, unmodified MIT License text with the MiniMax AI copyright notice.

**Sources:** [LICENSE:1-22]()

### License References in Documentation

#### License File Location in Project Structure

```mermaid
graph TB
    RepoRoot["Repository Root"]
    LicenseFile["LICENSE<br/>(Full MIT License Text)"]
    ReadmeMd["README.md<br/>(License Badge)"]
    PyProject["pyproject.toml<br/>(License Metadata)"]
    
    RepoRoot --> LicenseFile
    RepoRoot --> ReadmeMd
    RepoRoot --> PyProject
    
    ReadmeMd -.->|"references via badge"| LicenseFile
    PyProject -.->|"declares license type"| LicenseFile
```

**Sources:** [README.md:29-31](), [LICENSE:1]()

#### License Badge Display

The README.md displays a license badge that links to the LICENSE file:

```markdown
<img alt="Code License" src="https://img.shields.io/badge/_Code_License-MIT-FF4040?style=flat-square&labelColor=2C3E50"/>
```

This badge serves as a visual indicator of the project's licensing terms and provides a quick reference for users browsing the repository.

**Sources:** [README.md:29-31]()

---

## License Metadata in Package Configuration

While not visible in the provided files, Python packages typically declare license information in `pyproject.toml` for package distribution. This metadata ensures that package managers and registries (PyPI, TestPyPI) can properly categorize and display the license information.

The license classifier for MIT License in Python package metadata is typically:
```toml
license = "MIT"
```

This metadata allows:
- Package registries to display license information
- Automated license compliance tools to identify license terms
- Users to filter packages by license type

**Sources:** [README.md:29-31]()

---

## License Information Flow

### How License Information is Distributed

```mermaid
graph LR
    subgraph "Source Repository"
        LicenseFile["LICENSE file"]
        ReadmeBadge["README.md badge"]
    end
    
    subgraph "Package Distribution"
        PyPIDist["PyPI Package"]
        TestPyPIDist["TestPyPI Package"]
    end
    
    subgraph "Installation Methods"
        UvxInstall["uvx minimax-coding-plan-mcp"]
        UvInstall["uv pip install"]
        DirectClone["git clone"]
    end
    
    subgraph "End User Systems"
        InstalledPkg["Installed Package<br/>(includes LICENSE)"]
        ClonedRepo["Cloned Repository<br/>(includes LICENSE)"]
    end
    
    LicenseFile -->|"included in build"| PyPIDist
    LicenseFile -->|"included in build"| TestPyPIDist
    
    PyPIDist --> UvxInstall
    PyPIDist --> UvInstall
    TestPyPIDist --> UvxInstall
    TestPyPIDist --> UvInstall
    
    UvxInstall --> InstalledPkg
    UvInstall --> InstalledPkg
    
    LicenseFile -->|"cloned with repo"| DirectClone
    DirectClone --> ClonedRepo
    
    ReadmeBadge -.->|"references"| LicenseFile
```

**Sources:** [LICENSE:1-22](), [README.md:29-31]()

---

## Compliance Guidelines

### For Users

When using minimax-coding-plan-mcp, you must:

1. **Retain the License**: Include the LICENSE file in any distributions
2. **Preserve Copyright Notice**: Keep the copyright notice intact in source distributions
3. **Include License Text**: Provide the full MIT License text with any substantial portions of the code

You are **NOT** required to:
- Open-source your own code that uses this library
- Provide attribution in runtime displays or user interfaces
- Share modifications (though contributions are welcome)

### For Contributors

When contributing to the project, you implicitly agree that your contributions will be licensed under the same MIT License. See [Contributing](#9) for the full contribution workflow.

**Sources:** [LICENSE:1-22]()

---

## Full License Text

The complete MIT License text as it appears in the project:

```
MIT License

Copyright 2025 MiniMax AI.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

**Sources:** [LICENSE:1-22]()

---

## Summary

| Aspect | Details |
|--------|---------|
| **License Type** | MIT License |
| **Copyright Holder** | MiniMax AI |
| **Year** | 2025 |
| **License File** | `LICENSE` in repository root |
| **Key Permissions** | Use, modify, distribute, sublicense, sell |
| **Key Conditions** | Include copyright notice and license text |
| **Warranty** | None (provided "AS IS") |
| **Liability** | None (disclaimed) |

The MIT License provides maximum flexibility for users while protecting the copyright holder from liability, making it an ideal choice for open-source infrastructure software like MCP servers.

**Sources:** [LICENSE:1-22](), [README.md:29-31]()