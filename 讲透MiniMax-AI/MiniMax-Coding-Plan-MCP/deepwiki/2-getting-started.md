<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-Coding-Plan-MCP · page 2 Getting Started · fetched 2026-12-14 -->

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

