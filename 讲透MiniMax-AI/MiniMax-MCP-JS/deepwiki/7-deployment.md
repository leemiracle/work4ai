<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-MCP-JS · page 7 Deployment · fetched 2026-12-14 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [Dockerfile](Dockerfile)
- [README.md](README.md)

</details>



This page provides comprehensive guidance on deploying MiniMax MCP JS in various environments. It covers local development setup, server deployment options, Docker containerization, and configuration methods for each deployment scenario. For information about basic installation and getting started, see [Getting Started](#2).

## Overview of Deployment Options

MiniMax MCP JS offers flexible deployment options to suit different use cases:

1. **Local Deployment**: Run as a local process on your machine, primarily for development or personal use
2. **Server Deployment**: Deploy as a REST or SSE service on a server for multi-user access
3. **Docker Deployment**: Containerized deployment using Docker, ideal for cloud environments

The deployment method you choose depends on your intended use case and the transport mode you need to support.

```mermaid
flowchart TD
    subgraph "Deployment Options"
        Local["Local Deployment"]
        Server["Server Deployment"]
        Docker["Docker Deployment"]
    end
    
    subgraph "Transport Modes"
        STDIO["STDIO Mode<br>(Local Only)"]
        REST["REST Mode<br>(Local or Server)"]
        SSE["SSE Mode<br>(Local or Server)"]
    end
    
    subgraph "Use Cases"
        PersonalUse["Personal Use<br>Single User"]
        MultiUser["Multi-User<br>API Service"]
        CloudService["Cloud Service"]
    end
    
    Local --> STDIO
    Local --> REST
    Local --> SSE
    Server --> REST
    Server --> SSE
    Docker --> REST
    
    STDIO --> PersonalUse
    REST --> PersonalUse
    REST --> MultiUser
    REST --> CloudService
    SSE --> MultiUser
    SSE --> CloudService
```

Sources: [README.md:130-140]()

## Local Deployment

Local deployment is ideal for personal use or development purposes. This is the simplest deployment method and supports all transport modes.

### Installation

To deploy locally, install the package via npm or pnpm:

```bash
# Install with npm
npm install minimax-mcp-js

# Install with pnpm (recommended)
pnpm add minimax-mcp-js

# Or install globally
pnpm install -g minimax-mcp-js
```

### Local Configuration

Create a `.env` file in your project root or set environment variables directly:

```bash
# Required
MINIMAX_API_KEY=your_api_key_here

# Optional with defaults
MINIMAX_API_HOST=https://api.minimaxi.chat  # Global version
# MINIMAX_API_HOST=https://api.minimax.chat  # Mainland China version
MINIMAX_RESOURCE_MODE=url  # 'url' or 'local'
MINIMAX_MCP_BASE_PATH=~/Desktop
MINIMAX_TRANSPORT_MODE=stdio  # 'stdio', 'rest', or 'sse'
```

### Running Locally

Start the MCP server using one of these methods:

```bash
# If installed globally
minimax-mcp-js

# Using npx
npx minimax-mcp-js

# If used as module in your project
import { startMiniMaxMCP } from 'minimax-mcp-js';
await startMiniMaxMCP({
  apiKey: 'your_api_key_here',
  // other options...
});
```

Sources: [README.md:58-66](), [README.md:166-179](), [.env.example:1-16]()

## Server Deployment

When deploying MiniMax MCP JS as a server, you'll typically use either the REST or SSE transport mode. This allows for multi-user access and integration with other services.

### REST Mode Deployment

REST mode provides a standard HTTP API interface:

1. Configure for REST mode:
   ```bash
   MINIMAX_TRANSPORT_MODE=rest
   MINIMAX_SERVER_PORT=9593  # Change as needed
   MINIMAX_SERVER_ENDPOINT=/rest
   ```

2. Start the server:
   ```bash
   minimax-mcp-js --mode=rest --port=9593
   ```

### SSE Mode Deployment

SSE (Server-Sent Events) mode allows for server push capabilities:

1. Configure for SSE mode:
   ```bash
   MINIMAX_TRANSPORT_MODE=sse
   MINIMAX_SERVER_PORT=9593  # Change as needed
   MINIMAX_SERVER_ENDPOINT=/sse
   ```

2. Start the server:
   ```bash
   minimax-mcp-js --mode=sse --port=9593
   ```

### Server Communication Flow

The following diagram shows the communication flow for different transport modes:

```mermaid
sequenceDiagram
    participant "Client" as Client
    participant "MiniMax MCP JS" as Server
    participant "MiniMax API" as API
    
    alt STDIO Mode (Local Only)
        Client->>Server: Standard Input
        Server->>API: HTTP Request
        API->>Server: HTTP Response
        Server->>Client: Standard Output
    else REST Mode
        Client->>Server: HTTP Request
        Server->>API: HTTP Request
        API->>Server: HTTP Response
        Server->>Client: HTTP Response
    else SSE Mode
        Client->>Server: HTTP Request (Connection)
        Server->>Client: Server-Sent Events Stream
        Client->>Server: HTTP Request (Message)
        Server->>API: HTTP Request
        API->>Server: HTTP Response
        Server->>Client: Event on SSE Stream
    end
```

Sources: [README.md:130-140](), [.env.example:7-14]()

## Docker Deployment

Docker deployment provides a containerized environment for running MiniMax MCP JS, making it easier to deploy in cloud environments or integrate with container orchestration systems.

### Using the Provided Dockerfile

The repository includes a Dockerfile for easy deployment:

```mermaid
flowchart TD
    subgraph "Docker Deployment"
        Image["Node.js 20 Alpine<br>Base Image"]
        GlobalInstall["Install minimax-mcp-js<br>Globally"]
        RunServer["Run in REST Mode<br>Port 3000"]
    end
    
    Image --> GlobalInstall
    GlobalInstall --> RunServer
    
    subgraph "Configuration"
        EnvVars["Environment Variables<br>API_KEY, API_HOST"]
        CmdArgs["Command Arguments<br>--mode=rest"]
    end
    
    EnvVars --> RunServer
    CmdArgs --> RunServer
```

### Building and Running the Docker Container

1. Build the Docker image:
   ```bash
   docker build -t minimax-mcp-js .
   ```

2. Run the container:
   ```bash
   docker run -p 3000:3000 -e MINIMAX_API_KEY=your_api_key_here -e MINIMAX_API_HOST=https://api.minimaxi.chat minimax-mcp-js
   ```

3. The service will be available at `http://localhost:3000` (or the host IP if deployed on a server).

### Docker Compose Example

For more complex deployments, you might want to use Docker Compose:

```yaml
version: '3'
services:
  minimax-mcp:
    build: .
    ports:
      - "3000:3000"
    environment:
      - MINIMAX_API_KEY=your_api_key_here
      - MINIMAX_API_HOST=https://api.minimaxi.chat
      - MINIMAX_RESOURCE_MODE=url
```

Sources: [Dockerfile:1-14](), [README.md:130-132]()

## Transport Mode Considerations

Each transport mode has specific characteristics that affect deployment:

| Feature | STDIO (default) | REST | SSE |
|---------|----------------|------|-----|
| Environment | Local only | Local or cloud | Local or cloud |
| Communication | Via standard I/O | Via HTTP requests | Via server-sent events |
| Use Cases | Local MCP client integration | API services, cross-language calls | Applications requiring server push |
| Input Restrictions | Supports local files or URL resources | When deployed in cloud, URL input recommended | When deployed in cloud, URL input recommended |
| Client Integration | MCP clients like Claude Desktop | Any HTTP client | Clients supporting EventSource |

### Resource Mode Considerations

When deploying in server environments, especially in cloud deployments, the resource mode setting becomes important:

```mermaid
flowchart TD
    ResourceMode{"Resource Mode<br>Setting"}
    URLMode["URL Mode<br>(RESOURCE_MODE_URL)"]
    LocalMode["Local Mode<br>(RESOURCE_MODE_LOCAL)"]
    
    ResourceMode -->|"url"| URLMode
    ResourceMode -->|"local"| LocalMode
    
    subgraph "URL Mode Behavior"
        ReturnURLs["Return URLs Directly<br>to Client"]
        NoStorage["No Storage Required<br>on Server"]
    end
    
    subgraph "Local Mode Behavior"
        Download["Download Resources<br>to Server"]
        StoreFiles["Store Files in<br>MINIMAX_MCP_BASE_PATH"]
        ReturnPaths["Return File Paths<br>to Client"]
    end
    
    URLMode --> ReturnURLs
    URLMode --> NoStorage
    
    LocalMode --> Download
    LocalMode --> StoreFiles
    LocalMode --> ReturnPaths
```

For cloud deployments, URL mode (`MINIMAX_RESOURCE_MODE=url`) is recommended since it doesn't require storage on the server.

Sources: [README.md:130-140](), [README.md:197-212]()

## Configuration Methods for Deployment

MiniMax MCP JS provides flexible configuration options for different deployment scenarios, with a clear priority order:

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        direction TB
        Request["Request Parameters<br>(meta.auth)"]
        APIConfig["API Configuration<br>(startMiniMaxMCP)"]
        CLI["Command Line<br>Arguments"]
        Env["Environment<br>Variables"]
        ConfigFile["Configuration<br>File"]
        Default["Default<br>Values"]
    end
    
    subgraph "Priority Order"
        direction TB
        Highest["Highest Priority"]
        High["High Priority"]
        Medium["Medium Priority"]
        Low["Low Priority"]
        Lowest["Lowest Priority"]
    end
    
    Request --- Highest
    APIConfig --- High
    CLI --- Medium
    Env --- Low
    ConfigFile --- Low
    Default --- Lowest
    
    subgraph "Deployment Types"
        Local["Local<br>Deployment"]
        Server["Server<br>Deployment"]
        Docker["Docker<br>Deployment"]
    end
    
    CLI --> Local
    CLI --> Server
    Env --> Local
    Env --> Server
    Env --> Docker
    APIConfig --> Local
    Request --> Server
    Request --> Docker
```

### Configuration Parameters for Deployment

The following parameters are particularly important for deployment:

| Parameter | Environment Variable | Command Line | API Config | Description |
|-----------|---------------------|--------------|------------|-------------|
| API Key | MINIMAX_API_KEY | --api-key | apiKey | MiniMax API Key (Required) |
| API Host | MINIMAX_API_HOST | --api-host | apiHost | MiniMax API Host (Different for global/mainland) |
| Transport Mode | MINIMAX_TRANSPORT_MODE | --mode | mode | 'stdio', 'rest', or 'sse' |
| Server Port | MINIMAX_SERVER_PORT | --port | port | Port for REST/SSE (default: 3000) |
| Server Endpoint | MINIMAX_SERVER_ENDPOINT | --endpoint | endpoint | Endpoint path for REST/SSE |
| Base Path | MINIMAX_MCP_BASE_PATH | --base-path | basePath | Base path for output files |
| Resource Mode | MINIMAX_RESOURCE_MODE | --resource-mode | resourceMode | 'url' or 'local' |

Sources: [README.md:142-224](), [.env.example:1-16]()

## Integration with MCP Clients

After deployment, you can integrate MiniMax MCP JS with various MCP clients:

### Claude Desktop Integration

For local deployment, Claude Desktop can be configured to use MiniMax MCP JS:

1. Go to `Claude > Settings > Developer > Edit Config > claude_desktop_config.json`
2. Add the configuration:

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
        "MINIMAX_MCP_BASE_PATH": "/path/to/output",
        "MINIMAX_RESOURCE_MODE": "url"
      }
    }
  }
}
```

### Cursor Integration

For Cursor, add a similar configuration:

1. Go to `Cursor → Preferences → Cursor Settings → MCP → Add new global MCP Server`
2. Add the configuration as shown above

### REST/SSE Deployment Integration

For REST or SSE deployments, MCP clients need to be configured to connect to your deployed server rather than launching a local process.

Sources: [README.md:81-107](), [README.md:109-114]()

## Troubleshooting Deployment Issues

### Common Deployment Problems

| Problem | Possible Cause | Solution |
|---------|----------------|----------|
| API Key Invalid | Mismatched API host and key | Ensure API key matches the host (global vs. mainland) |
| Connection Refused | Wrong port or server not running | Check server logs and port configuration |
| File Access Error | Incorrect base path | Check `MINIMAX_MCP_BASE_PATH` and permissions |
| "No tools found" in Cursor | Outdated Cursor version | Update Cursor to latest version |

### API Host and Key Matching

⚠️ **Important**: API host and key must match. Different hosts are used for global and mainland China versions:

- Global Host: `https://api.minimaxi.chat` (note the extra "i")
- Mainland China Host: `https://api.minimax.chat`

Sources: [README.md:72-78](), [README.md:113-114](), [README.md:235-237]()

---

