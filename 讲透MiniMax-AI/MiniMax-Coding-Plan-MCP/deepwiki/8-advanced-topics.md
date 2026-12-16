<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-Coding-Plan-MCP · page 8 Advanced Topics · fetched 2026-12-14 -->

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

