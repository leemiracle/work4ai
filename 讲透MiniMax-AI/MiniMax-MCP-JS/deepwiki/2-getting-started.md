<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-MCP-JS · page 2 Getting Started · fetched 2026-12-14 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)

</details>



This guide provides instructions for installing, configuring, and using the MiniMax MCP JS library. MiniMax MCP JS is a JavaScript/TypeScript implementation of the Model Context Protocol (MCP) that provides access to MiniMax's AI capabilities including image generation, video generation, text-to-speech, and voice cloning.

For detailed information about specific tools, see [Tools Reference](#5). For information about system architecture and components, see [System Architecture](#3).

## Installation Requirements

Before installing MiniMax MCP JS, ensure your system meets the following requirements:

- Node.js version 20.0.0 or higher
- pnpm version 8.0.0 or higher (recommended) or npm

```mermaid
flowchart TD
    subgraph "Prerequisites"
        NodeJS["Node.js >= 20.0.0"]
        PackageManager["Package Manager<br>(pnpm >= 8.0.0 or npm)"]
        APIKey["MiniMax API Key"]
    end
    
    subgraph "Installation Methods"
        PNPM["pnpm add minimax-mcp-js"]
        NPM["npm install minimax-mcp-js"]
        GlobalInstall["pnpm install -g minimax-mcp-js<br>or<br>npm install -g minimax-mcp-js"]
    end
    
    NodeJS --> PNPM
    NodeJS --> NPM
    NodeJS --> GlobalInstall
    PackageManager --> PNPM
    PackageManager --> NPM
    PackageManager --> GlobalInstall
    
    PNPM --> Usage
    NPM --> Usage
    GlobalInstall --> Usage
    APIKey --> Usage
    
    subgraph "Usage"
        LocalDev["Local Development"]
        MCPClients["MCP Clients<br>(Claude/Cursor)"]
        ProgrammaticAPI["Programmatic API"]
    end
```

Sources: [package.json:56-59](), [README.md:59-63]()

### Installing with Package Managers

You can install MiniMax MCP JS using pnpm (recommended) or npm:

```bash
# Install with pnpm (recommended)
pnpm add minimax-mcp-js

# Or install with npm
npm install minimax-mcp-js

# For global installation (to use as CLI)
pnpm install -g minimax-mcp-js
# or
npm install -g minimax-mcp-js
```

Sources: [README.md:59-63](), [package.json:7-9]()

## API Key Acquisition

Before using MiniMax MCP JS, you need to obtain an API key from MiniMax:

1. Register for an account at [MiniMax International Platform](https://www.minimax.io/platform)
2. Navigate to User Center > Basic Information > Interface Key
3. Generate and copy your API key

⚠️ **Important Note**: API keys are region-specific and must match their corresponding API host:

| Region | API Key Source | API Host |
|--------|---------------|----------|
| Global | [MiniMax Global](https://www.minimax.io/platform/user-center/basic-information/interface-key) | https://api.minimaxi.chat (note the extra "i") |
| Mainland China | [MiniMax China](https://platform.minimaxi.com/user-center/basic-information/interface-key) | https://api.minimax.chat |

Using a key with the wrong host will result in an "Invalid API key" error.

Sources: [README.md:72-78](), [README.md:234-237]()

## Configuration Methods

MiniMax MCP JS offers multiple configuration methods to suit different use cases. The following diagram illustrates the configuration priority hierarchy:

```mermaid
flowchart TD
    subgraph "Configuration Priority"
        direction TB
        RequestParams["1. Request Parameters<br>(meta.auth)"]
        APIConfig["2. API Configuration<br>(startMiniMaxMCP)"]
        CLIArgs["3. Command Line Arguments"]
        EnvVars["4. Environment Variables"]
        ConfigFile["5. Configuration File"]
        Defaults["6. Default Values"]
    end
    
    RequestParams -->|"Highest Priority"| ConfigResolver
    APIConfig --> ConfigResolver
    CLIArgs --> ConfigResolver
    EnvVars --> ConfigResolver
    ConfigFile --> ConfigResolver
    Defaults -->|"Lowest Priority"| ConfigResolver
    
    ConfigResolver["Config Resolution"] --> FinalConfig["Final Configuration Used"]
    
    subgraph "Key Configuration Parameters"
        ApiKey["apiKey<br>(Required)"]
        ApiHost["apiHost<br>(Optional)"]
        BasePath["basePath<br>(Optional)"]
        ResourceMode["resourceMode<br>(Optional)"]
    end
    
    FinalConfig --> ApiKey
    FinalConfig --> ApiHost
    FinalConfig --> BasePath
    FinalConfig --> ResourceMode
```

Sources: [README.md:143-224]()

### 1. Request Parameter Configuration (Highest Priority)

In platform hosting environments (like ModelScope), you can provide configuration for each individual request via the `meta.auth` object:

```json
{
  "params": {
    "meta": {
      "auth": {
        "api_key": "your_api_key_here",
        "api_host": "https://api.minimaxi.chat",
        "base_path": "/path/to/output",
        "resource_mode": "url"
      }
    }
  }
}
```

This method enables multi-tenant usage with different API keys per request.

Sources: [README.md:146-162]()

### 2. API Configuration

When using MiniMax MCP JS as a module in your JavaScript/TypeScript project:

```javascript
import { startMiniMaxMCP } from 'minimax-mcp-js';

await startMiniMaxMCP({
  apiKey: 'your_api_key_here',
  apiHost: 'https://api.minimaxi.chat',
  basePath: '/path/to/output',
  resourceMode: 'url'
});
```

Sources: [README.md:166-179]()

### 3. Command Line Arguments

When using MiniMax MCP JS as a CLI tool:

```bash
minimax-mcp-js --api-key your_api_key_here --api-host https://api.minimaxi.chat --base-path /path/to/output --resource-mode url
```

Sources: [README.md:183-193]()

### 4. Environment Variables

You can also configure MiniMax MCP JS using environment variables:

```bash
# Required
MINIMAX_API_KEY=your_api_key_here

# Optional (with defaults)
MINIMAX_API_HOST=https://api.minimaxi.chat
MINIMAX_MCP_BASE_PATH=~/Desktop
MINIMAX_RESOURCE_MODE=url
```

Sources: [README.md:197-212]()

### Configuration Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| apiKey | MiniMax API Key | None (Required) |
| apiHost | MiniMax API Host | Global: https://api.minimaxi.chat<br>Mainland: https://api.minimax.chat |
| basePath | Base path for output files | User's desktop |
| resourceMode | Resource handling mode ('url' or 'local') | url |

Sources: [README.md:227-234]()

## Using with MCP Clients

MiniMax MCP JS is designed to work with MCP-compatible clients such as Claude Desktop and Cursor. The following diagram illustrates the integration flow:

```mermaid
sequenceDiagram
    participant Client as "MCP Client<br>(Claude/Cursor)"
    participant MiniMaxMCP as "MiniMax MCP JS"
    participant MiniMaxAPI as "MiniMax API"
    
    Client->>MiniMaxMCP: Tool Request
    MiniMaxMCP->>MiniMaxMCP: Process Request
    MiniMaxMCP->>MiniMaxAPI: API Call
    MiniMaxAPI-->>MiniMaxMCP: Response
    MiniMaxMCP-->>Client: Tool Response
    
    Note over Client,MiniMaxAPI: Tools: text_to_audio, text_to_image, generate_video, voice_clone
```

Sources: [README.md:81-116]()

### Claude Desktop Configuration

To use MiniMax MCP JS with Claude Desktop:

1. Go to `Claude > Settings > Developer > Edit Config > claude_desktop_config.json`
2. Add the following configuration:

```json
{
  "mcpServers": {
    "minimax-mcp-js": {
      "command": "npx",
      "args": [
        "-y",
        "minimax-mcp-js"
      ],
      "env": {
        "MINIMAX_API_HOST": "https://api.minimaxi.chat",
        "MINIMAX_API_KEY": "your-api-key-here",
        "MINIMAX_MCP_BASE_PATH": "/User/username/Desktop",
        "MINIMAX_RESOURCE_MODE": "url"
      }
    }
  }
}
```

Sources: [README.md:87-107]()

### Cursor Configuration

To use MiniMax MCP JS with Cursor:

1. Go to `Cursor → Preferences → Cursor Settings → MCP → Add new global MCP Server`
2. Add the same configuration as shown above for Claude Desktop

⚠️ **Note**: If you encounter a "No tools found" error when using MiniMax MCP JS with Cursor, update Cursor to the latest version.

Sources: [README.md:109-113]()

## Transport Modes

MiniMax MCP JS supports three transport modes for different use cases:

| Feature | stdio (default) | REST | SSE |
|---------|----------------|------|-----|
| Environment | Local only | Local or cloud deployment | Local or cloud deployment |
| Communication | Via `standard I/O` | Via `HTTP requests` | Via `server-sent events` |
| Use Cases | Local MCP client integration | API services, cross-language calls | Applications requiring server push |
| Input Restrictions | Supports `local files` or `URL` resources | When deployed in cloud, `URL` input recommended | When deployed in cloud, `URL` input recommended |

For more detailed information on transport modes, see [Transport Modes](#3.2).

Sources: [README.md:130-140]()

## Resource Modes

MiniMax MCP JS supports two resource modes for handling media files:

1. **URL Mode** (default): Returns direct URLs to resources
2. **Local Mode**: Downloads resources to local filesystem and returns file paths

```mermaid
flowchart LR
    Client["MCP Client"]
    MiniMaxMCP["startMiniMaxMCP()"]
    MiniMaxAPI["MiniMax API"]
    
    Client -->|"Request"| MiniMaxMCP
    MiniMaxMCP -->|"API Call"| MiniMaxAPI
    MiniMaxAPI -->|"Response with URLs"| MiniMaxMCP
    
    MiniMaxMCP -->|"Check Mode"| ResourceModeCheck{"resourceMode?"}
    
    ResourceModeCheck -->|"url"| ReturnURL["Return URLs directly"]
    ResourceModeCheck -->|"local"| DownloadFiles["Download to local filesystem"]
    
    ReturnURL --> Client
    DownloadFiles -->|"Return file paths"| Client
```

Set your resource mode through any of the configuration methods:

```bash
# Via environment variable
MINIMAX_RESOURCE_MODE=local  # or 'url'

# Via command line
minimax-mcp-js --resource-mode local

# Via API
startMiniMaxMCP({ resourceMode: 'local' })
```

For more information on resource management, see [Resource Management](#3.3).

Sources: [README.md:101-102]()

## Basic Usage Examples

For local development, you can use `npm link` to test your changes:

```bash
# In your project directory
npm link
```

Then configure Claude Desktop or Cursor as shown previously. This will use your linked version.

For more detailed examples and tool references, see [Basic Usage Examples](#2.3) and [Tools Reference](#5).

Sources: [README.md:117-124]()

---

