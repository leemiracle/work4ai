<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-MCP · page 2 System Architecture · fetched 2026-12-14 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minimax_mcp/__init__.py](minimax_mcp/__init__.py)
- [minimax_mcp/server.py](minimax_mcp/server.py)
- [pyproject.toml](pyproject.toml)

</details>



This document provides a comprehensive overview of the MiniMax Model Context Protocol (MCP) Server's architecture, including its components, communication flows, and resource handling mechanisms. For installation instructions, see [Installation](#1.1); for configuration details, see [Configuration](#1.2).

## Core Architecture

The MiniMax MCP Server functions as a middleware layer that bridges MCP clients (such as Claude Desktop, Cursor, and others) with MiniMax's AI generation capabilities. It exposes a standardized set of tools that allow clients to access text-to-speech, voice cloning, video generation, and image generation functionalities.

### Component Architecture Diagram

```mermaid
graph TD
    subgraph "Client Applications"
        Claude["Claude Desktop"]
        Cursor["Cursor"]
        Windsurf["Windsurf"]
        OpenAI["OpenAI Agents"]
    end
    
    subgraph "MiniMax MCP Server"
        FastMCP["FastMCP Server\n(mcp)"]
        Tools["Tools/Methods API\n(@mcp.tool functions)"]
        APIClient["MinimaxAPIClient\n(api_client)"]
    end
    
    subgraph "MiniMax APIs"
        TTS["Text-to-Speech API\n(/v1/t2a_v2)"]
        VC["Voice Cloning API\n(/v1/voice_clone)"]
        VG["Video Generation API\n(/v1/video_generation)"]
        IG["Image Generation API\n(/v1/image_generation)"]
    end
    
    Claude --> FastMCP
    Cursor --> FastMCP
    Windsurf --> FastMCP
    OpenAI --> FastMCP
    
    FastMCP --> Tools
    Tools --> APIClient
    APIClient --> TTS
    APIClient --> VC
    APIClient --> VG
    APIClient --> IG
```

Sources: [minimax_mcp/server.py:45-46](), [minimax_mcp/client.py:7-25]()

## Key Components

The MiniMax MCP Server consists of three main components:

1. **FastMCP Server**:
   - The central server component initialized with `mcp = FastMCP("Minimax")` [minimax_mcp/server.py:45]()
   - Handles communication with client applications using the MCP protocol.
   - Provides a framework for registering and exposing tools via decorators.

2. **Tools/Methods API**:
   - A set of Python functions decorated with `@mcp.tool` [minimax_mcp/server.py:49]().
   - Each tool corresponds to a specific capability (text-to-audio, voice cloning, etc.).
   - Tools handle parameter validation, payload construction, and response processing.

3. **MinimaxAPIClient**:
   - Handles low-level communication with MiniMax backend APIs [minimax_mcp/client.py:7]().
   - Manages authentication using the `Bearer` token and `MM-API-Source` header [minimax_mcp/client.py:27-31]().
   - Processes API responses and maps HTTP status codes to custom exceptions [minimax_mcp/client.py:64-87]().

Sources: [minimax_mcp/server.py:45-46](), [minimax_mcp/client.py:7-87]()

## Available Tools

The server exposes the following tools to MCP clients:

### Tools Diagram

```mermaid
graph LR
    FastMCP["FastMCP Server\n(mcp)"] --> T2A["text_to_audio()"]
    FastMCP --> LV["list_voices()"]
    FastMCP --> VC["voice_clone()"]
    FastMCP --> PA["play_audio()"]
    FastMCP --> GV["generate_video()"]
    FastMCP --> T2I["text_to_image()"]
    
    T2A --> API1["api_client.post('/v1/t2a_v2')"]
    LV --> API2["api_client.post('/v1/get_voice')"]
    VC --> API3["api_client.post('/v1/voice_clone')"]
    GV --> API4["api_client.post('/v1/video_generation')"]
    T2I --> API5["api_client.post('/v1/image_generation')"]
    PA --> Local["Local Audio Playback"]
```

Sources: [minimax_mcp/server.py:49-488]()

| Tool | Description | API Endpoint | Function |
|------|-------------|--------------|----------|
| `text_to_audio` | Convert text to speech with a given voice | `/v1/t2a_v2` | [minimax_mcp/server.py:75-145]() |
| `list_voices` | List all available voices | `/v1/get_voice` | [minimax_mcp/server.py:156-177]() |
| `voice_clone` | Clone a voice using provided audio files | `/v1/voice_clone` | [minimax_mcp/server.py:194-266]() |
| `play_audio` | Play an audio file locally | N/A (local operation) | [minimax_mcp/server.py:279-286]() |
| `generate_video` | Generate a video from a prompt | `/v1/video_generation` | [minimax_mcp/server.py:312-411]() |
| `text_to_image` | Generate an image from a prompt | `/v1/image_generation` | [minimax_mcp/server.py:430-488]() |

## Request Processing Flow

This sequence diagram illustrates how requests flow through the system:

### Request Flow Diagram

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "FastMCP Server"
    participant Tool as "Tool Function"
    participant APIClient as "MinimaxAPIClient"
    participant API as "MiniMax API"
    participant FileSystem as "File System"
    
    Client->>Server: Invoke tool (e.g., text_to_audio)
    Server->>Tool: Call tool function with parameters
    Tool->>APIClient: api_client.post('/v1/endpoint', json=payload)
    APIClient->>API: HTTP request with Bearer auth
    API->>APIClient: JSON response
    
    alt resource_mode == "url"
        APIClient->>Tool: Return response data
        Tool->>Client: Return URL in TextContent
    else resource_mode == "local"
        APIClient->>Tool: Return response data
        Tool->>FileSystem: Save resource to local file
        FileSystem->>Tool: File path
        Tool->>Client: Return file path in TextContent
    end
```

Sources: [minimax_mcp/server.py:111-138](), [minimax_mcp/client.py:89-95]()

The flow works as follows:

1. A client application invokes a tool on the MCP server (e.g., `text_to_audio`).
2. The FastMCP server routes the request to the appropriate tool function.
3. The tool function prepares the request payload and calls the `MinimaxAPIClient.post()` method [minimax_mcp/server.py:114]().
4. The `MinimaxAPIClient` makes an authenticated HTTP request to the MiniMax API [minimax_mcp/client.py:94]().
5. The MiniMax API processes the request and returns a response.
6. Depending on the `resource_mode` [minimax_mcp/server.py:37](), the tool either:
   - Returns the resource URL directly to the client (URL mode) [minimax_mcp/server.py:119-123]().
   - Downloads the resource, saves it locally using `build_output_path`, and returns the file path (Local mode) [minimax_mcp/server.py:128-138]().

## Resource Handling

The MCP Server supports two modes for handling generated resources (audio files, images, videos). This logic is primarily governed by the `resource_mode` variable [minimax_mcp/server.py:37]().

### Resource Handling Diagram

```mermaid
graph TD
    Config["ENV_RESOURCE_MODE\n(minimax_mcp/const.py)"] -->|"url (default)"| URLMode["RESOURCE_MODE_URL"]
    Config -->|"local"| LocalMode["RESOURCE_MODE_LOCAL"]
    
    URLMode --> ReturnURL["Return resource URL to client\nTextContent(text='Success. URL: {url}')"]
    
    LocalMode --> ProcessData["Process resource data"]
    ProcessData --> SaveFile["Save to local file\nbuild_output_path() & build_output_file()"]
    SaveFile --> ReturnPath["Return file path to client\nTextContent(text='Success. File: {path}')"]
```

Sources: [minimax_mcp/server.py:34-37](), [minimax_mcp/server.py:111-134](), [minimax_mcp/const.py:1-25]()

For details, see [Resource Management](#2.2).

## Transport Types

The MiniMax MCP Server supports two transport mechanisms for communication with clients:

| Transport | Description | Use Case |
|-----------|-------------|----------|
| **stdio** | Communication via standard input/output | Local execution, direct integration with desktop applications like Claude Desktop. |
| **SSE** (Server-Sent Events) | Communication via HTTP network | Local or cloud deployment, distributed architectures, or clients like Cursor. |

For details, see [Transport Types](#2.1).

## Error Handling

The MCP Server implements a comprehensive error handling mechanism. All errors are caught within tool functions and returned to the client as `TextContent` to ensure the MCP session remains stable.

### Error Handling Flow

```mermaid
graph TD
    Request["Client Request"] --> FastMCP["FastMCP Server"]
    FastMCP --> Tool["Tool Function"]
    Tool --> TryBlock["Try Block: API Call and Processing"]
    
    TryBlock -->|"Success"| Success["Return Success Response\nTextContent(text='Success...')"]
    
    TryBlock -->|"MinimaxAPIError"| CatchAPI["Return API Error\nTextContent(text='Failed: {str(e)}')"]
    TryBlock -->|"MinimaxRequestError"| CatchReq["Return Request Error\nTextContent(text='Failed: {str(e)}')"]
    TryBlock -->|"Other Exception"| CatchGeneral["Return Generic Error\nTextContent(text='Unexpected error: {str(e)}')"]
```

Sources: [minimax_mcp/server.py:140-145](), [minimax_mcp/exceptions.py:1-40](), [minimax_mcp/client.py:64-87]()

Each tool function implements try/except blocks to catch different types of errors:

1. **API Errors** (`MinimaxAPIError`): Maps backend status codes (e.g., 1000, 1001) to specific exception types like `MinimaxAuthError` or `MinimaxValidationError` [minimax_mcp/client.py:64-87]().
2. **Request Errors** (`MinimaxRequestError`): Triggered when local validation fails or response data is missing [minimax_mcp/server.py:91, 118]().

## Configuration Parameters

The server's behavior is controlled by several environment variables defined in `minimax_mcp/const.py`.

| Parameter | Description | Default | Required |
|-----------|-------------|---------|----------|
| `MINIMAX_API_KEY` | API key for authentication | None | Yes |
| `MINIMAX_API_HOST` | API host URL (regional endpoint) | None | Yes |
| `MINIMAX_MCP_BASE_PATH` | Base path for saving resources locally | `~/Desktop` | For local mode |
| `MINIMAX_API_RESOURCE_MODE` | Resource handling mode (`url` or `local`) | `url` | No |
| `FASTMCP_LOG_LEVEL` | Logging level for FastMCP | `WARNING` | No |

Sources: [minimax_mcp/server.py:34-38](), [minimax_mcp/const.py:1-25]()

For more details on configuration options, see [Configuration](#1.2).

---

