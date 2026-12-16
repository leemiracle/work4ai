<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-Coding-Plan-MCP · page 4 Tools · fetched 2026-12-14 -->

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

