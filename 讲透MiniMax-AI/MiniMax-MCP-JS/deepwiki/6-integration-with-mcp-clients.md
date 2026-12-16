<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-MCP-JS · page 6 Integration with MCP Clients · fetched 2026-12-14 -->

# Integration with MCP Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



## Purpose and Scope

This document explains how to integrate MiniMax MCP JS with Model Context Protocol (MCP) clients, specifically focusing on Claude Desktop and Cursor. It covers the configuration process, communication flow between clients and the server, and troubleshooting common integration issues. The integration enables MCP clients to access MiniMax's media generation capabilities including text-to-speech, image generation, video generation, and voice cloning.

For information about the specific tools provided by MiniMax MCP JS, see the [Tools Reference](#5) page. For detailed information about the underlying API integration, see the [API Layer](#4) page.

## Integration Architecture

MiniMax MCP JS serves as a bridge between MCP clients and the MiniMax API services, implementing the Model Context Protocol specification to enable standardized communication.

### System Integration Overview

```mermaid
flowchart LR
    subgraph "MCP Clients"
        Claude["Claude Desktop"]
        Cursor["Cursor"]
        OtherClients["Other MCP Clients"]
    end
    
    subgraph "MiniMax MCP JS"
        MCPServer["MCPServer"]
        MCPRestServer["MCPRestServer"]
        MCPSSEServer["MCPSSEServer"]
        MediaService["MediaService"]
        APILayer["MiniMaxAPI"]
    end
    
    MiniMaxExternalAPI["MiniMax External API"]
    
    Claude -- "MCP Protocol" --> MCPServer
    Cursor -- "MCP Protocol" --> MCPServer
    OtherClients -- "MCP Protocol" --> MCPServer
    
    MCPServer --> MediaService
    MCPRestServer --> MediaService
    MCPSSEServer --> MediaService
    MediaService --> APILayer
    APILayer -- "HTTP Requests" --> MiniMaxExternalAPI
```

Sources: [README.md:67-68]()

### Component Integration Flow

The following diagram shows the key components involved in the MCP integration and their code entity relationships:

```mermaid
classDiagram
    class startMiniMaxMCP {
        "Entry point function"
    }
    
    class ServerSelector {
        "selectTransport()"
    }
    
    class MCPServer {
        "STDIO transport handler"
        "handleRequest()"
        "registerTools()"
    }
    
    class MCPRestServer {
        "REST transport handler"
        "startServer()"
    }
    
    class MCPSSEServer {
        "SSE transport handler"
        "startServer()"
    }
    
    class MediaService {
        "API orchestrator"
        "textToAudio()"
        "textToImage()"
        "generateVideo()"
        "voiceClone()"
    }
    
    class ConfigManager {
        "Configuration manager"
        "getConfig()"
    }
    
    startMiniMaxMCP --> ServerSelector
    ServerSelector --> MCPServer
    ServerSelector --> MCPRestServer
    ServerSelector --> MCPSSEServer
    MCPServer --> ConfigManager
    MCPRestServer --> ConfigManager
    MCPSSEServer --> ConfigManager
    MCPServer --> MediaService
    MCPRestServer --> MediaService
    MCPSSEServer --> MediaService
```

Sources: [README.md:130-140]()

## Setting Up MCP Clients

### Claude Desktop Configuration

To configure Claude Desktop to use MiniMax MCP JS:

1. Go to `Claude > Settings > Developer > Edit Config > claude_desktop_config.json`
2. Add the MiniMax MCP JS configuration to the `mcpServers` section:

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
        "MINIMAX_API_HOST": "<https://api.minimaxi.chat|https://api.minimax.chat>",
        "MINIMAX_API_KEY": "<your-api-key-here>",
        "MINIMAX_MCP_BASE_PATH": "<local-output-dir-path, such as /User/xxx/Desktop>",
        "MINIMAX_RESOURCE_MODE": "<optional, [url|local], url is default>"
      }
    }
  }
}
```

Sources: [README.md:86-107]()

### Cursor Configuration

To configure Cursor to use MiniMax MCP JS:

1. Go to `Cursor → Preferences → Cursor Settings → MCP → Add new global MCP Server`
2. Add the configuration with the same parameters as shown for Claude Desktop

Sources: [README.md:109-114]()

### Configuration Parameters

The following table describes the key configuration parameters:

| Parameter | Environment Variable | Description | Default Value |
|-----------|---------------------|-------------|---------------|
| API Key | `MINIMAX_API_KEY` | MiniMax API Key (required) | None |
| API Host | `MINIMAX_API_HOST` | MiniMax API Host | `https://api.minimaxi.chat` (Global) or `https://api.minimax.chat` (Mainland China) |
| Base Path | `MINIMAX_MCP_BASE_PATH` | Base path for output files | User's desktop |
| Resource Mode | `MINIMAX_RESOURCE_MODE` | Resource handling mode, 'url' or 'local' | 'url' |

Sources: [README.md:228-234]()

### Regional Considerations

Note that the API host depends on your region:
- Global: `https://api.minimaxi.chat` (note the extra "i")
- Mainland China: `https://api.minimax.chat`

The API key must match the host region, or you will receive an "Invalid API key" error.

Sources: [README.md:235-237](), [README.md:74-78]()

## Communication Flow

The communication between MCP clients and MiniMax MCP JS follows the Model Context Protocol specification. The following sequence diagram illustrates the typical flow:

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "MiniMax MCP JS"
    participant API as "MiniMax External API"
    
    Client->>Server: registerTools request
    Server->>Client: Tools description response
    
    Client->>Server: executeToolCall (e.g., text_to_audio)
    Server->>Server: Process parameters
    Server->>API: API call with processed parameters
    API->>Server: Response with resource (URL or data)
    
    alt Resource Mode = url
        Server->>Client: Return resource URL
    else Resource Mode = local
        Server->>Server: Download resource
        Server->>Server: Save locally
        Server->>Client: Return local file path
    end
```

Sources: [README.md:130-140]()

## Transport Modes

MiniMax MCP JS supports three transport modes for communication with MCP clients:

| Feature | stdio (default) | REST | SSE |
|:-----|:-----|:-----|:-----|
| Environment | Local only | Local or cloud deployment | Local or cloud deployment |
| Communication | Via `standard I/O` | Via `HTTP requests` | Via `server-sent events` |
| Use Cases | Local MCP client integration | API services, cross-language calls | Applications requiring server push |
| Input Restrictions | Supports `local files` or `URL` resources | When deployed in cloud, `URL` input recommended | When deployed in cloud, `URL` input recommended |

Sources: [README.md:130-140]()

## Using Local Development Version

When developing MiniMax MCP JS locally, you can use `npm link` to test your changes:

```bash
# In your project directory
npm link
```

Then configure Claude Desktop or Cursor to use `npx` as shown in the configuration examples. This will automatically use your linked version.

Sources: [README.md:117-124]()

## Troubleshooting

Here are some common issues you might encounter when integrating MiniMax MCP JS with MCP clients:

### "No tools found" error in Cursor

This error typically occurs when using MiniMax MCP JS with older versions of Cursor. Update Cursor to the latest version to resolve this issue.

Sources: [README.md:113-114]()

### "Invalid API key" error

This error occurs when your API key doesn't match the host address you're using. Make sure you're using the correct API key for your region:
- Global API key with `https://api.minimaxi.chat`
- Mainland China API key with `https://api.minimax.chat`

Sources: [README.md:235-237](), [README.md:74-78]()

### Resource handling issues

If you're having trouble with resources (audio, images, videos), check your resource mode configuration:
- `url`: MiniMax MCP JS will return URLs directly to the client
- `local`: MiniMax MCP JS will download resources, save them locally, and return file paths

Make sure your MCP client has appropriate permissions to access the local directories where resources are saved.

Sources: [README.md:209-211]()

## Example Integration Flow

The following sequence diagram shows a complete integration flow for a typical text-to-audio use case:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Claude as "Claude Desktop"
    participant MCP as "MiniMax MCP JS"
    participant API as "MiniMax API"
    
    User->>Claude: "Please convert this text to speech"
    Claude->>MCP: registerTools request
    MCP->>Claude: Available tools (including text_to_audio)
    Claude->>User: Suggests using text_to_audio tool
    User->>Claude: Confirms
    Claude->>MCP: executeToolCall("text_to_audio", {text: "..."})
    MCP->>API: textToAudio API call
    API->>MCP: Audio resource URL
    
    alt Resource Mode = url
        MCP->>Claude: Audio URL
        Claude->>User: "Here's your audio: [URL]"
    else Resource Mode = local
        MCP->>MCP: Download audio
        MCP->>Claude: Local file path
        Claude->>User: "Here's your audio: [file]"
    end
```

Sources: [README.md:243-244]()

## Available MCP Tools

MiniMax MCP JS provides several tools that MCP clients can use:

| Tool Name | Description | Primary Parameters |
|-----------|-------------|-------------------|
| `text_to_audio` | Convert text to speech | `text`, `model`, `voiceId` |
| `text_to_image` | Generate images from text | `prompt`, `model`, `aspectRatio` |
| `generate_video` | Create videos from text | `prompt`, `model`, `firstFrameImage` |
| `voice_clone` | Clone voices from audio | `audioFile`, `voiceId`, `text` |

For detailed information about each tool and its parameters, see the [Tools Reference](#5) page.

Sources: [README.md:257-325]()

## Integration Examples

### Example 1: Text-to-Speech in Claude Desktop

When a user asks Claude to convert text to speech, Claude will:
1. Connect to the MiniMax MCP JS server 
2. Discover the `text_to_audio` tool
3. Execute the tool with the user's text
4. Present the resulting audio to the user

This happens seamlessly within the Claude Desktop interface, with the MCP server handling all communication with the MiniMax API.

Sources: [README.md:243-244]()

### Example 2: Image Generation in Cursor

Similar to text-to-speech, when a user requests an image in Cursor:
1. Cursor connects to the MiniMax MCP JS server
2. The server provides the `text_to_image` tool 
3. Cursor executes the tool with the user's prompt
4. The server communicates with the MiniMax API
5. The resulting image is displayed to the user in Cursor

Sources: [README.md:254-255]()

## Security Considerations

When integrating MiniMax MCP JS with MCP clients, consider the following security aspects:

1. **API Key Protection**: The API key provides access to paid services. Store it securely and never expose it in client-side code.
2. **File System Access**: When using local resource mode, ensure that the MCP server has appropriate permissions to write to the specified directory.
3. **Network Security**: When deploying the REST or SSE servers, consider implementing additional authentication and security measures, especially if exposing the service beyond localhost.

Sources: [README.md:147-162]()

---

