# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-CN.md](README-CN.md)
- [README.md](README.md)
- [minimax_mcp/__init__.py](minimax_mcp/__init__.py)

</details>



The MiniMax Model Context Protocol (MCP) Server is a middleware system that enables seamless interaction between MCP clients and MiniMax's AI generation capabilities. This server acts as a bridge connecting client applications like Claude Desktop, Cursor, Windsurf, and OpenAI Agents with MiniMax's powerful generation services including text-to-speech, voice cloning, video generation, image generation, and music generation [README.md:34-36]().

For installation instructions, see [Installation](#1.1). For configuration details, see [Configuration](#1.2).

## Purpose and Key Features

The MiniMax MCP Server provides:

1.  A standardized interface for accessing MiniMax's AI generation capabilities [README.md:34-36]().
2.  Support for multiple transport types (`stdio` and `SSE`) [README.md:92-100]().
3.  Flexible resource handling options (`url` mode and `local` mode) [README.md:71-72]().
4.  Regional API configurations for Global and Mainland China usage [README.md:49-53]().
5.  A comprehensive set of tools for multimedia generation including Music-2.6 [README.md:112-114]().

## System Architecture

The following diagram illustrates how the `minimax-mcp` package bridges natural language clients to the underlying MiniMax API infrastructure.

**MiniMax MCP Entity Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space (Clients)"
        Claude["Claude Desktop"]
        Cursor["Cursor"]
        Windsurf["Windsurf"]
    end
    
    subgraph "Code Entity Space (minimax-mcp)"
        Server["FastMCP Server Instance"]
        Client["MinimaxAPIClient (minimax_mcp/client.py)"]
        
        subgraph "Tools (minimax_mcp/server.py)"
            T2A["text_to_audio"]
            VC["voice_clone"]
            VG["generate_video"]
            MG["music_generation"]
        end
    end
    
    subgraph "MiniMax API Space"
        API_T2A["/v1/t2a_v2"]
        API_VG["/v1/video_generation"]
        API_MG["/v1/music_generation"]
    end
    
    Claude --> Server
    Cursor --> Server
    
    Server --> T2A
    Server --> VC
    Server --> VG
    Server --> MG
    
    T2A --> Client
    VC --> Client
    VG --> Client
    MG --> Client
    
    Client --> API_T2A
    Client --> API_VG
    Client --> API_MG
```
Sources: [README.md:34-36](), [README.md:101-114]()

## Available Tools

The server exposes several methods (tools) that client applications can invoke. These tools are defined in the server implementation and mapped to specific MiniMax API endpoints.

**Tool to API Mapping**
```mermaid
graph LR
    subgraph "MCP Tools"
        T2A["text_to_audio()"]
        VC["voice_clone()"]
        VG["generate_video()"]
        IG["text_to_image()"]
        MG["music_generation()"]
    end
    
    subgraph "API Client Methods"
        Post["MinimaxAPIClient.post()"]
    end

    T2A --> Post
    VC --> Post
    VG --> Post
    IG --> Post
    MG --> Post
```
Sources: [README.md:101-114]()

| Tool | Description |
|------|-------------|
| `text_to_audio` | Convert text to audio with a given voice via `/v1/t2a_v2` [README.md:102]() |
| `list_voices` | List all available voices [README.md:103]() |
| `voice_clone` | Clone a voice using provided audio files [README.md:104]() |
| `generate_video` | Generate a video from a prompt or image [README.md:107]() |
| `text_to_image` | Generate an image from a prompt via `/v1/image_generation` [README.md:110]() |
| `music_generation` | Generate music with lyrics using `music-2.6` [README.md:112]() |

## Transport Types

The MCP server supports two transport mechanisms [README.md:92-100]():

| Transport | Description | Use Case |
|-----------|-------------|----------|
| `stdio` | Communication through standard input/output | Local execution (e.g., Claude Desktop) |
| `SSE` | Communication through Server-Sent Events | Networked/Cloud deployment |

Sources: [README.md:92-100]()

## Resource Handling

The server provides two modes for handling generated resources, controlled by the `MINIMAX_API_RESOURCE_MODE` environment variable [README.md:71-72]().

| Mode | Description | Requirement |
|------|-------------|-------------|
| `url` (default) | Returns direct URLs to the generated resources hosted by MiniMax | None |
| `local` | Downloads resources to the local filesystem | `MINIMAX_MCP_BASE_PATH` must be set |

Sources: [README.md:69-72]()

## Regional Configuration

The server must be configured with the correct `MINIMAX_API_HOST` to match the `MINIMAX_API_KEY` region [README.md:49-53]().

| Region | API Host |
|--------|----------|
| Global | `https://api.minimax.io` |
| Mainland China | `https://api.minimaxi.com` |

Sources: [README.md:49-54](), [README.md:79-82]()

## Integration Quickstart

### Claude Desktop
Add the following to `claude_desktop_config.json` [README.md:58-75]():
```json
{
  "mcpServers": {
    "MiniMax": {
      "command": "uvx",
      "args": ["minimax-mcp", "-y"],
      "env": {
        "MINIMAX_API_KEY": "your-key",
        "MINIMAX_API_HOST": "https://api.minimax.io",
        "MINIMAX_MCP_BASE_PATH": "/path/to/downloads"
      }
    }
  }
}
```

## System Version

The current version of the MiniMax MCP Server package is `0.0.18`.

Sources: [minimax_mcp/__init__.py:3]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [scripts/build.sh](scripts/build.sh)
- [scripts/deploy.sh](scripts/deploy.sh)
- [scripts/setup.sh](scripts/setup.sh)
- [setup.py](setup.py)
- [uv.lock](uv.lock)

</details>



This page details how to install and set up the MiniMax Model Context Protocol (MCP) Server. The server acts as a bridge between MCP-compatible clients and MiniMax's generation APIs (Text-to-Audio, Video, Image, and Music).

## Prerequisites

Before installation, ensure your environment meets the following requirements:

*   **Python**: Version 3.10 or higher is required [pyproject.toml:24-24]().
*   **uv**: The `uv` package manager is recommended for dependency management and execution [scripts/setup.sh:4-8]().
*   **MiniMax API Key**: A valid key from the [MiniMax Platform](https://platform.minimaxi.com/).

## Installation Methods

### 1. Using `uvx` (Recommended for Users)
The fastest way to run the server without manual installation is using `uvx`. This automatically handles the environment and dependencies.

```bash
uvx minimax-mcp
```
Sources: [pyproject.toml:40-40]()

### 2. Local Development Setup
For developers who wish to modify the server or run it from source, use the provided helper scripts.

1.  **Clone the repository** and navigate to the root directory.
2.  **Run the setup script**: This creates a virtual environment, installs dependencies (including development tools), and sets up pre-commit hooks [scripts/setup.sh:11-30]().
    ```bash
    chmod +x scripts/setup.sh
    ./scripts/setup.sh
    ```
3.  **Activate the environment**:
    ```bash
    source .venv/bin/activate
    ```

Sources: [scripts/setup.sh:1-32](), [pyproject.toml:43-51]()

## Build and Deployment Scripts

The codebase includes shell scripts to automate the build and distribution process.

| Script | Functionality | Key Commands |
|:-------|:--------------|:-------------|
| `scripts/setup.sh` | Initializes the development environment. | `uv venv`, `uv pip install -e ".[dev]"` |
| `scripts/build.sh` | Cleans previous builds and packages the project. | `rm -rf dist/`, `uv build` |
| `scripts/deploy.sh` | Builds and uploads the package to PyPI or TestPyPI. | `uv run twine upload` |

Sources: [scripts/setup.sh:1-32](), [scripts/build.sh:1-3](), [scripts/deploy.sh:1-22]()

## Data Flow: Installation to Execution

The following diagram illustrates how the installation components interact to transition from a local environment to a running MCP server.

**Installation Logic Flow**
```mermaid
graph TD
    subgraph "Local Environment"
        A["pyproject.toml"] -- "defines dependencies" --> B["uv pip install"]
        C["scripts/setup.sh"] -- "calls" --> B
        B -- "creates" --> D[".venv/"]
    end

    subgraph "Execution Layer"
        E["project.scripts"] -- "maps minimax-mcp to" --> F["minimax_mcp.server:main"]
        D -- "provides environment for" --> F
    end

    subgraph "MCP Ecosystem"
        G["MCP Client (Claude/Cursor)"] -- "spawns" --> E
        F -- "initializes" --> H["FastMCP Server Instance"]
    end

    style A stroke-dasharray: 5 5
    style E stroke-width:2px
```
Sources: [pyproject.toml:39-40](), [scripts/setup.sh:24-26](), [setup.py:1-6]()

## Code Entity Mapping

This diagram bridges the installation configuration to the actual code entities within the package.

**Configuration to Code Entity Bridge**
```mermaid
graph LR
    subgraph "Entry Points (pyproject.toml)"
        EP["minimax-mcp"] --> MAIN["minimax_mcp.server:main"]
    end

    subgraph "Package Structure (setup.py)"
        FP["find_packages()"] --> PKG["minimax_mcp/"]
    end

    subgraph "Dependency Groups"
        DEP["Dependencies"] --> REQ["httpx, mcp, fastapi, uvicorn"]
        DEV["Optional Dev"] --> D_REQ["pytest, ruff, fastmcp"]
    end

    MAIN -- "uses" --> PKG
    PKG -- "requires" --> DEP
```
Sources: [pyproject.toml:25-37](), [pyproject.toml:43-51](), [setup.py:3-6]()

## Dependencies

The server relies on several key libraries to function:

*   **MCP Core**: `mcp[cli]` and `fastmcp` for protocol implementation [pyproject.toml:26-26](), [pyproject.toml:46-46]().
*   **Web Framework**: `fastapi` and `uvicorn` for SSE (Server-Sent Events) transport support [pyproject.toml:27-28]().
*   **Networking**: `httpx` and `requests` for communicating with MiniMax APIs [pyproject.toml:31-31](), [pyproject.toml:36-36]().
*   **Media Handling**: `sounddevice` and `soundfile` for audio processing [pyproject.toml:34-35]().

Sources: [pyproject.toml:25-37]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [mcp_server_config_demo.json](mcp_server_config_demo.json)
- [minimax_mcp/const.py](minimax_mcp/const.py)

</details>



This page explains how to configure the MiniMax Model Context Protocol (MCP) Server to work with various MCP clients and MiniMax APIs. Proper configuration is essential for authentication, resource management, and regional API connectivity.

## Environment Variables

The MiniMax MCP Server uses environment variables for configuration. These variables can be set in your system environment, included in a `.env` file in the project directory, or passed directly through client configuration blocks.

### Required Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `MINIMAX_API_KEY` | Your MiniMax API key for authentication | `mm-xxxxxxxxxxxxxxxxxx` |
| `MINIMAX_API_HOST` | MiniMax API endpoint URL (varies by region) | `https://api.minimax.io` |

### Optional Environment Variables

| Variable | Description | Default | Options |
|----------|-------------|---------|---------|
| `MINIMAX_MCP_BASE_PATH` | Directory path where generated resources are saved in local mode | Current working directory | Any valid directory path |
| `MINIMAX_API_RESOURCE_MODE` | How resources (audio, video, images) should be handled | `url` | `url` or `local` |
| `FASTMCP_LOG_LEVEL` | Controls the verbosity of server logs | Not specified | Standard logging levels (e.g., `INFO`, `DEBUG`) |

Sources: [.env.example:1-6](), [minimax_mcp/const.py:21-30]()

## Configuration Data Flow

The following diagram bridges the configuration space to the internal code entities that consume these settings.

**Configuration to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Environment Space"
        ENV_KEY["MINIMAX_API_KEY"]
        ENV_HOST["MINIMAX_API_HOST"]
        ENV_PATH["MINIMAX_MCP_BASE_PATH"]
        ENV_MODE["MINIMAX_API_RESOURCE_MODE"]
    end

    subgraph "Code Entity Space (minimax_mcp/const.py)"
        C_KEY["ENV_MINIMAX_API_KEY"]
        C_HOST["ENV_MINIMAX_API_HOST"]
        C_PATH["ENV_MINIMAX_MCP_BASE_PATH"]
        C_MODE["ENV_RESOURCE_MODE"]
    end

    subgraph "Implementation Space"
        API_CLIENT["MinimaxAPIClient (client.py)"]
        RES_UTIL["build_output_path (utils.py)"]
    end

    ENV_KEY --> C_KEY
    ENV_HOST --> C_HOST
    ENV_PATH --> C_PATH
    ENV_MODE --> C_MODE

    C_KEY --> API_CLIENT
    C_HOST --> API_CLIENT
    C_MODE --> RES_UTIL
    C_PATH --> RES_UTIL
```
Sources: [minimax_mcp/const.py:21-25](), [minimax_mcp/client.py:24-35]()

## Regional Configuration

The MiniMax API is available in two regions. **The API key and host must match the same region**; otherwise, the server will return an `Invalid API key` error.

| Region | API Host | API Key Source |
|--------|----------|---------------|
| **Global** | `https://api.minimax.io` | [MiniMax Global Platform](https://www.minimax.io/platform/user-center/basic-information/interface-key) |
| **Mainland China** | `https://api.minimaxi.com` | [MiniMax China Platform](https://platform.minimaxi.com/user-center/basic-information/interface-key) |

Sources: [README.md:47-53](), [README.md:78-80]()

## Resource Handling Modes

The server handles generated assets (audio, images, video) based on the `MINIMAX_API_RESOURCE_MODE` setting.

**Resource Handling Logic**
```mermaid
flowchart TD
    subgraph "Tool Execution"
        REQ["MCP Tool Call"] --> API["minimax_mcp/client.py"]
        API --> RESP["Binary Data / URL Response"]
    end

    subgraph "Resource Resolution (minimax_mcp/utils.py)"
        RESP --> MODE{"RESOURCE_MODE?"}
        MODE -- "url" --> RET_URL["Return Public URL"]
        MODE -- "local" --> SAVE["Save to MINIMAX_MCP_BASE_PATH"]
        SAVE --> RET_PATH["Return Local File Path"]
    end
```

| Mode | Constant | Behavior |
|------|-------|----------|
| **URL Mode** (Default) | `url` | Returns the direct MiniMax CDN URL. Best for lightweight clients. |
| **Local Mode** | `local` | Downloads the file to the local machine. Required if the client needs to process the file locally. |

Sources: [minimax_mcp/const.py:27-28](), [README.md:69-72](), [.env.example:5-6]()

## Client-Specific Configuration

### Claude Desktop
Configuration is managed via `claude_desktop_config.json`. The server is typically invoked using `uvx`.

```json
{
  "mcpServers": {
    "MiniMax": {
      "command": "uvx",
      "args": ["minimax-mcp", "-y"],
      "env": {
        "MINIMAX_API_KEY": "your-key-here",
        "MINIMAX_API_HOST": "https://api.minimax.io",
        "MINIMAX_MCP_BASE_PATH": "/path/to/outputs",
        "MINIMAX_API_RESOURCE_MODE": "url"
      }
    }
  }
}
```
Sources: [README.md:58-75](), [mcp_server_config_demo.json:1-16]()

### Cursor
In Cursor, navigate to `Settings > MCP` and add a new server with the same environment variables as shown in the Claude configuration above.

## Default Values

The server defines several constants for fallback behavior when specific parameters are omitted in tool calls.

| Category | Parameter | Constant Name | Default Value |
|-----------|-----------|---------------|---------------|
| **Audio** | Voice ID | `DEFAULT_VOICE_ID` | `female-shaonv` |
| **Audio** | Model | `DEFAULT_SPEECH_MODEL` | `speech-2.8-hd` |
| **Audio** | Speed | `DEFAULT_SPEED` | `1.0` |
| **Video** | Model | `DEFAULT_T2V_MODEL` | `MiniMax-Hailuo-2.3` |
| **Image** | Model | `DEFAULT_T2I_MODEL` | `image-01` |
| **Music** | Model | `DEFAULT_MUSIC_MODEL` | `music-2.6` |

Sources: [minimax_mcp/const.py:1-19]()

## Configuration Reference (Demo)

A reference configuration file is provided in the repository to serve as a template for manual setup.

**mcp_server_config_demo.json**
```json
{
    "mcpServers": {
      "MiniMax": {
        "command": "uvx",
        "args": ["minimax-mcp"],
        "env": {
          "MINIMAX_API_KEY": "...",
          "MINIMAX_MCP_BASE_PATH": "~/Desktop",
          "MINIMAX_API_HOST": "https://api.minimax.chat",
          "MINIMAX_API_RESOURCE_MODE": "url"
        }
      }
    }
}
```
Sources: [mcp_server_config_demo.json:1-16]()

---

# Page: System Architecture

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

# Page: Transport Types

# Transport Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minimax_mcp/__main__.py](minimax_mcp/__main__.py)
- [minimax_mcp/server.py](minimax_mcp/server.py)
- [pyproject.toml](pyproject.toml)

</details>



This document details the available transport mechanisms in the MiniMax Model Context Protocol (MCP) Server. Transport types define how the MCP server communicates with client applications such as Claude Desktop, Cursor, and Windsurf. The server leverages the `mcp` Python SDK and `FastMCP` to abstract these communication layers.

## Overview

MiniMax MCP Server supports two distinct transport types: **stdio** (Standard Input/Output) and **SSE** (Server-Sent Events). The implementation relies on `FastMCP` for initialization and `uvicorn`/`fastapi` for network-based delivery.

### Code Entity Mapping: Transport Initialization
The following diagram maps high-level transport concepts to specific code entities within the `minimax_mcp` package.

```mermaid
flowchart TD
    subgraph "Initialization Logic"
        FastMCP["mcp = FastMCP('Minimax')<br>minimax_mcp/server.py:45"]
        Main["def main()<br>minimax_mcp/server.py:491"]
        Run["self.run()<br>mcp.server.fastmcp.FastMCP"]
    end
    
    subgraph "Transport Implementations"
        StdioTransport["StdioServerTransport<br>mcp.server.stdio"]
        SSETransport["SseServerTransport<br>mcp.server.sse"]
        Uvicorn["uvicorn.run(app)<br>Internal to FastMCP"]
    end

    FastMCP --> Main
    Main --> Run
    Run -->|Default| StdioTransport
    Run -->|--transport sse| SSETransport
    SSETransport --> Uvicorn
```
Sources: [minimax_mcp/server.py:45](), [minimax_mcp/server.py:491-494](), [pyproject.toml:26-28]()

---

## Standard Input/Output (stdio) Transport

The `stdio` transport is the primary mechanism for local integrations. It uses the process's standard input and output streams to exchange JSON-RPC messages.

### Characteristics
- **Communication Channel**: `stdin` and `stdout`.
- **Latency**: Minimal, as it avoids network overhead.
- **Security**: Inherits the security profile of the local user running the process.
- **Initialization**: Triggered by calling `mcp.run()` without specific network arguments, or via the `minimax-mcp` entry point defined in `pyproject.toml`.

### Implementation Details
When a client like Claude Desktop starts the server using `uvx minimax-mcp`, the following flow occurs:

```mermaid
sequenceDiagram
    participant Client as "Claude Desktop / Cursor"
    participant Server as "minimax_mcp.server (FastMCP)"
    participant API as "MinimaxAPIClient"
    
    Client->>Server: JSON-RPC over stdin (e.g., call_tool)
    Server->>Server: Dispatch to @mcp.tool function
    Server->>API: _make_request() (minimax_mcp/client.py)
    API-->>Server: JSON Response
    Server-->>Client: JSON-RPC Result over stdout
```
Sources: [minimax_mcp/server.py:491-494](), [pyproject.toml:39-40](), [minimax_mcp/client.py:53-70]()

---

## Server-Sent Events (SSE) Transport

The SSE transport enables the MCP server to operate as a web service. This is required for clients that cannot manage local processes or for remote deployment.

### Role of FastAPI and Uvicorn
The `minimax-mcp` dependencies include `fastapi` and `uvicorn` specifically to support SSE transport.
- **FastAPI**: Provides the web framework and routing for the MCP endpoints (typically `/messages`).
- **Uvicorn**: Acts as the ASGI server to handle asynchronous network connections.
- **FastMCP**: Automatically configures the FastAPI application and routes when SSE transport is selected.

### Data Flow
1. **Client Connection**: The client establishes an HTTP connection to the server.
2. **Event Stream**: The server maintains a persistent connection to "push" messages to the client via SSE.
3. **Message Posting**: The client sends messages back to the server via standard HTTP `POST` requests.

```mermaid
flowchart LR
    subgraph "Web Server Layer"
        Uvicorn["uvicorn (ASGI)"]
        FastAPI["FastAPI App"]
    end
    
    subgraph "MCP Logic"
        FastMCP["FastMCP Instance"]
        Tools["Tools (text_to_audio, etc.)"]
    end

    Client["MCP Client (HTTP)"] <--> Uvicorn
    Uvicorn <--> FastAPI
    FastAPI <--> FastMCP
    FastMCP <--> Tools
```
Sources: [pyproject.toml:27-28](), [minimax_mcp/server.py:45]()

---

## Comparison and Selection

| Feature | `stdio` | `SSE` |
| :--- | :--- | :--- |
| **Best For** | Local Desktop Apps (Claude, Cursor) | Remote/Cloud Deployment, Web Clients |
| **Setup** | Simple (command/args) | Requires host/port configuration |
| **Dependencies** | Python standard streams | `fastapi`, `uvicorn`, `httpx` |
| **Performance** | High (Local IPC) | Moderate (Network overhead) |

### Transport-Resource Interaction
The choice of transport often dictates the appropriate `RESOURCE_MODE`:

- **stdio + Local Mode**: Ideal for saving generated assets directly to the user's `~/Desktop`. The server uses `build_output_path` to write files locally.
- **SSE + URL Mode**: Ideal for cloud deployments. The server sets `output_format: "url"` in API payloads, returning a hosted link instead of raw bytes.

Sources: [minimax_mcp/server.py:35-37](), [minimax_mcp/server.py:111-123](), [minimax_mcp/utils.py:12-28]()

---

## Integration Examples

### Claude Desktop (stdio)
Claude Desktop uses the `stdio` transport by defining a command in its configuration file. The `minimax_mcp.__main__` module automates this setup.

```python
# minimax_mcp/__main__.py:47-62
config = {
    "mcpServers": {
        "Minimax": {
            "command": "uvx",
            "args": ["minimax-mcp"],
            "env": {
                "MINIMAX_API_KEY": final_api_key,
                "MINIMAX_API_HOST": "https://api.minimax.chat",
            },
        }
    }
}
```
Sources: [minimax_mcp/__main__.py:47-62]()

### Regional Configuration
Regardless of transport, the `MINIMAX_API_HOST` must be correctly set to route traffic to the appropriate regional endpoint.

| Environment Variable | Value | Region |
| :--- | :--- | :--- |
| `MINIMAX_API_HOST` | `https://api.minimax.chat` | Mainland China |
| `MINIMAX_API_HOST` | `https://api.minimaxi.chat` | International |

Sources: [minimax_mcp/server.py:36](), [minimax_mcp/const.py:12-13]()

---

# Page: Resource Management

# Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minimax_mcp/const.py](minimax_mcp/const.py)
- [minimax_mcp/server.py](minimax_mcp/server.py)
- [minimax_mcp/utils.py](minimax_mcp/utils.py)

</details>



This page documents how the MiniMax MCP Server manages media resources (audio, images, and videos) generated by various tools. It covers the available resource modes, configuration options, and the internal mechanisms for resource handling and file system persistence.

## Overview

The MiniMax MCP Server generates various media resources through its tools, including audio files from text-to-speech, cloned voices, videos, and images. These resources can be handled in two different modes:

1.  **URL Mode**: Resources are provided as direct URLs to the generated content.
2.  **Local Mode**: Resources are downloaded from the MiniMax API and saved to the local filesystem.

The resource management system ensures consistent handling of these media outputs regardless of the tool being used, providing flexibility in how client applications can access and use the generated content.

Sources: [minimax_mcp/server.py:111-123](), [minimax_mcp/server.py:245-261](), [minimax_mcp/server.py:382-401](), [minimax_mcp/server.py:461-483]()

## Resource Modes

### Resource Mode Flow Diagram

```mermaid
flowchart TD
    A["Client Request"] --> B["API Call"]
    B --> C["Response from MiniMax API"]
    
    C --> D{"ENV_RESOURCE_MODE?"}
    
    D -->|"RESOURCE_MODE_URL"| E["Return URL"]
    D -->|"RESOURCE_MODE_LOCAL"| F["Download/Process Resource"]
    
    F --> G["build_output_path & build_output_file"]
    G --> H["Save to Filesystem"]
    H --> I["Return Local Path"]
    
    E --> J["Client Receives URL"]
    I --> K["Client Receives File Path"]
```

Sources: [minimax_mcp/const.py:27-28](), [minimax_mcp/server.py:37](), [minimax_mcp/utils.py:19-49]()

### URL Mode

In URL mode (the default), the MiniMax MCP Server returns the direct URL to the generated resource provided by the MiniMax API. This approach:

*   Reduces server-side storage requirements.
*   Minimizes bandwidth usage (no download/upload operations on the MCP server host).
*   Relies on MiniMax's hosting infrastructure for the resources.
*   Simplifies resource management for ephemeral deployments.

The server requests the resource URL from the MiniMax API by setting `output_format` to `"url"` in the payload before calling `api_client.post`.

Sources: [minimax_mcp/server.py:111-112](), [minimax_mcp/server.py:119-123](), [minimax_mcp/const.py:28]()

### Local Mode

In local mode, the MiniMax MCP Server:

1.  Downloads the resource data (often as hex strings or binary streams) from the MiniMax API.
2.  Determines the destination using `build_output_path`.
3.  Generates a filename using `build_output_file`.
4.  Saves it to the local filesystem and returns the absolute path to the client.

This approach is necessary for persistent storage and for clients that prefer local file access over remote URLs.

Sources: [minimax_mcp/server.py:125-138](), [minimax_mcp/server.py:251-261](), [minimax_mcp/server.py:388-401](), [minimax_mcp/utils.py:12-49]()

## Configuration

### Resource Mode Configuration Diagram

```mermaid
flowchart TD
    subgraph "EnvironmentVariables"
        ENV_RESOURCE_MODE["ENV_RESOURCE_MODE (MINIMAX_API_RESOURCE_MODE)"]
        ENV_BASE_PATH["ENV_MINIMAX_MCP_BASE_PATH (MINIMAX_MCP_BASE_PATH)"]
    end
    
    ENV_RESOURCE_MODE --> MODE_VAL{"Value?"}
    MODE_VAL -->|"local"| LOCAL["RESOURCE_MODE_LOCAL"]
    MODE_VAL -->|"url (default)"| URL["RESOURCE_MODE_URL"]
    
    ENV_BASE_PATH --> PATH_UTIL["build_output_path()"]
    LOCAL --> PATH_UTIL
    
    PATH_UTIL --> STORAGE["Storage Location for Resources"]
```

Sources: [minimax_mcp/const.py:21-28](), [minimax_mcp/server.py:35-37](), [minimax_mcp/utils.py:28-49]()

### Environment Variables

The resource management system is configured through the following environment variables:

| Variable | Code Constant | Description | Default |
| :--- | :--- | :--- | :--- |
| `MINIMAX_API_RESOURCE_MODE` | `ENV_RESOURCE_MODE` | Sets the resource handling mode (`local` or `url`). | `url` |
| `MINIMAX_MCP_BASE_PATH` | `ENV_MINIMAX_MCP_BASE_PATH` | Base directory for storing local resources. | `~/Desktop` |

When running in `local` mode, if `MINIMAX_MCP_BASE_PATH` is not set, it defaults to the user's Desktop directory.

Sources: [minimax_mcp/server.py:35-37](), [minimax_mcp/const.py:21-25]()

## Resource Handling Implementation

### Data Flow and Code Entities

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "minimax_mcp/server.py"
    participant Utils as "minimax_mcp/utils.py"
    participant API as "MiniMax API"
    participant FS as "File System"
    
    Client->>Server: Tool call (text, output_directory)
    Server->>API: api_client.post(payload)
    API-->>Server: response_data (audio_data/url)
    
    alt resource_mode == RESOURCE_MODE_LOCAL
        Server->>Utils: build_output_path(output_directory, base_path)
        Utils-->>Server: output_path (Path object)
        Server->>Utils: build_output_file(tool, text, output_path, format)
        Utils-->>Server: output_file_name (Path object)
        Server->>FS: open(output_path / output_file_name, "wb").write()
        Server->>Client: TextContent(Success. File saved as...)
    else resource_mode == RESOURCE_MODE_URL
        Server->>Client: TextContent(Success. Audio URL: ...)
    end
```

Sources: [minimax_mcp/server.py:111-138](), [minimax_mcp/utils.py:19-49]()

### Resource Processing Utilities

The server relies on `minimax_mcp/utils.py` for filesystem logic:

*   **`build_output_path(output_directory, base_path, ...)`**: Resolves the final directory. It handles absolute paths, expands user home directories (`~`), and performs writeability checks via `is_file_writeable`. If the directory does not exist, it creates it using `mkdir(parents=True, exist_ok=True)`.
*   **`build_output_file(tool, text, output_path, extension, ...)`**: Constructs a unique filename. It uses the tool name as a prefix, the first 10 characters of the input text (sanitized), and a timestamp (`%Y%m%d_%H%M%S`) to prevent collisions.
*   **`process_input_file(file_path, ...)`**: Used by tools like `voice_clone` to validate local input files. It checks for existence, file type, and provides fuzzy matching suggestions via `try_find_similar_files` if a file is not found.

Sources: [minimax_mcp/utils.py:12-49](), [minimax_mcp/utils.py:118-140](), [minimax_mcp/utils.py:86-99]()

## Tool-Specific Persistence Logic

### Audio (T2A & Voice Cloning)
For `text_to_audio`, the API returns a hex string in the `audio` field. The server converts this using `bytes.fromhex(audio_data)` before writing to disk. Cloned voice demos are downloaded via `requests.get` from the provided demo URL.

Sources: [minimax_mcp/server.py:125-133](), [minimax_mcp/server.py:251-255]()

### Video and Images
For `generate_video` and `text_to_image`, the server downloads the content from the provided URLs using `requests.get(url, stream=True)`. In the case of images where multiple results are generated (`n > 1`), the server iterates through the list and appends an index to each filename.

Sources: [minimax_mcp/server.py:388-395](), [minimax_mcp/server.py:467-477]()

### Persistence Logic Table

| Tool | Local Data Source | Persistence Method |
| :--- | :--- | :--- |
| `text_to_audio` | Hex string from API response | `bytes.fromhex()` -> `f.write()` |
| `voice_clone` | URL from API response | `requests.get()` -> `f.write()` |
| `generate_video` | URL from polling response | `requests.get(stream=True)` -> `shutil.copyfileobj()` |
| `text_to_image` | List of URLs from API response | `requests.get()` -> `f.write()` for each item |

Sources: [minimax_mcp/server.py:125-133](), [minimax_mcp/server.py:251-255](), [minimax_mcp/server.py:388-395](), [minimax_mcp/server.py:467-477]()

## Related Pages
*   **[2.1 Transport Types](2.1)**: Details how these resources are transmitted over stdio or SSE.
*   **[1.2 Configuration](1.2)**: Instructions on setting environment variables for resource management.

---

# Page: Available Tools

# Available Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [minimax_mcp/server.py](minimax_mcp/server.py)

</details>



This document provides a high-level overview of the tools available in the MiniMax Model Context Protocol (MCP) Server. These tools allow MCP clients to interact with MiniMax's generative APIs for audio, video, image, and music production.

For detailed information on specific tool categories, please refer to the child pages linked in each section.

## Tools Summary

The MiniMax MCP Server exposes several tools through the `FastMCP` instance defined in `minimax_mcp/server.py`.

| Tool Name | Category | Primary Endpoint | Description |
|-----------|----------|------------------|-------------|
| `text_to_audio` | [Text-to-Audio](#3.1) | `/v1/t2a_v2` | Converts text to speech with high-quality voices. |
| `list_voices` | [Text-to-Audio](#3.1) | `/v1/get_voice` | Lists available system and cloned voices. |
| `voice_clone` | [Voice Cloning](#3.2) | `/v1/voice_clone` | Creates a new voice from an audio sample. |
| `voice_design` | [Voice Cloning](#3.2) | `/v1/voice_design` | Creates a voice based on a text description. |
| `generate_video` | [Video Generation](#3.3) | `/v1/video_generation` | Generates video from text or images. |
| `text_to_image` | [Image Generation](#3.4) | `/v1/image_generation` | Generates high-quality images from text. |
| `music_generation`| [Music Generation](#3.5)| `/v1/music_generation`| Generates music with lyrics and style prompts. |

Sources: [minimax_mcp/server.py:75-489](), [minimax_mcp/server.py:530-610]()

## Tool Architecture

The following diagram bridges the **Natural Language Space** (user requests) to the **Code Entity Space** (specific tool functions and API clients).

```mermaid
graph TD
    subgraph "MCP Interface Layer"
        MCP["mcp (FastMCP)"]
    end

    subgraph "Tool Implementation (minimax_mcp/server.py)"
        T2A["text_to_audio()"]
        VC["voice_clone()"]
        GV["generate_video()"]
        MG["music_generation()"]
        TI["text_to_image()"]
    end

    subgraph "API Client (minimax_mcp/client.py)"
        AC["MinimaxAPIClient"]
        POST["post()"]
        GET["get()"]
    end

    subgraph "External MiniMax API"
        V1_T2A["/v1/t2a_v2"]
        V1_VG["/v1/video_generation"]
        V1_MG["/v1/music_generation"]
    end

    MCP --> T2A
    MCP --> VC
    MCP --> GV
    MCP --> MG
    MCP --> TI

    T2A & VC & GV & MG & TI --> POST
    POST --> AC
    AC --> V1_T2A
    AC --> V1_VG
    AC --> V1_MG
```

Sources: [minimax_mcp/server.py:45-46](), [minimax_mcp/client.py:48-76]()

## Tool Categories

### Text-to-Audio
The `text_to_audio` tool supports advanced speech synthesis features, including emotion control ("happy", "sad", "neutral"), pitch adjustment, and language boosting for multilingual support. It utilizes the `DEFAULT_SPEECH_MODEL` by default.

For details, see [Text-to-Audio](#3.1).
Sources: [minimax_mcp/server.py:75-145](), [minimax_mcp/const.py:31-45]()

### Voice Cloning & Design
Beyond standard TTS, the server provides `voice_clone` for duplicating existing voices from audio files and `voice_design` for generating synthetic voices from text prompts (e.g., "a deep male voice with a British accent").

For details, see [Voice Cloning](#3.2).
Sources: [minimax_mcp/server.py:180-266](), [minimax_mcp/server.py:530-583]()

### Video Generation
The `generate_video` tool supports the **MiniMax-Hailuo-02** model family. It handles both Text-to-Video (T2V) and Image-to-Video (I2V) workflows. Because video generation is asynchronous, the server also provides `query_video_generation` to poll for task completion.

For details, see [Video Generation](#3.3).
Sources: [minimax_mcp/server.py:289-411](), [minimax_mcp/const.py:51-57]()

### Image Generation
The `text_to_image` tool interfaces with the `/v1/image_generation` endpoint. It includes a `prompt_optimizer` flag which, when enabled, allows the MiniMax model to expand and refine user prompts for better visual results.

For details, see [Image Generation](#3.4).
Sources: [minimax_mcp/server.py:414-488]()

### Music Generation
The `music_generation` tool uses the `music-2.6` model. It allows users to provide both a style prompt and structured lyrics using tags like `[Intro]`, `[Verse]`, and `[Chorus]`.

For details, see [Music Generation](#3.5).
Sources: [minimax_mcp/server.py:586-646]()

## Data Flow: From Request to Resource

This diagram illustrates how tools handle data based on the `resource_mode` (URL vs. Local).

```mermaid
sequenceDiagram
    participant U as User/Client
    participant T as Tool Function
    participant C as MinimaxAPIClient
    participant FS as File System
    
    U->>T: Call Tool (e.g., generate_video)
    T->>C: post(endpoint, payload)
    C-->>T: response_data (JSON)
    
    alt resource_mode == "url"
        T-->>U: TextContent("Success. URL: ...")
    else resource_mode == "local"
        T->>FS: build_output_path()
        T->>FS: write(audio_bytes / video_file)
        T-->>U: TextContent("Success. File saved as: ...")
    end
```

Sources: [minimax_mcp/server.py:111-138](), [minimax_mcp/server.py:376-395](), [minimax_mcp/utils.py:11-30]()

## Cost and Usage Warnings
Most tools in this server connect to paid MiniMax API endpoints.
1. **Cost Warning:** Tools like `text_to_audio`, `generate_video`, and `music_generation` incur costs per use or per character/second.
2. **First-Use Charge:** Voice cloning features are typically charged upon the first synthesis using the cloned voice.
3. **Free Tools:** `list_voices` and `play_audio` are utility tools and do not incur API costs.

Sources: [minimax_mcp/server.py:4-12]()

---

# Page: Text-to-Audio

# Text-to-Audio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minimax_mcp/const.py](minimax_mcp/const.py)
- [minimax_mcp/server.py](minimax_mcp/server.py)

</details>



## Overview

The Text-to-Audio functionality in the MiniMax Model Context Protocol (MCP) Server enables MCP clients to convert text to speech using MiniMax's Text-to-Speech (TTS) API. This page documents the `text_to_audio` and `list_voices` tools, including their parameters, usage examples, and supported features.

The server interacts with the `/v1/t2a_v2` endpoint for generation and the `/v1/get_voice` endpoint for retrieving available voice profiles.

Sources: [minimax_mcp/server.py:49-166](), [minimax_mcp/client.py:65-79]()

## Functional Architecture

The following diagram illustrates how the Text-to-Audio tools bridge the Natural Language Space (User prompts) to the Code Entity Space (Server functions and API clients).

**Text-to-Audio System Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User: 'Say hello in a happy voice'"]
    end
    
    subgraph "Code Entity Space: minimax_mcp/server.py"
        FastMCP["FastMCP('Minimax')"]
        T2A["text_to_audio()"]
        LV["list_voices()"]
    end
    
    subgraph "Code Entity Space: minimax_mcp/client.py"
        APIClient["MinimaxAPIClient.post()"]
    end
    
    subgraph "MiniMax API Space"
        T2AAPI["/v1/t2a_v2"]
        VoiceAPI["/v1/get_voice"]
    end
    
    User -- "Triggers Tool" --> FastMCP
    FastMCP -- "Dispatches" --> T2A
    FastMCP -- "Dispatches" --> LV
    T2A -- "JSON Payload" --> APIClient
    LV -- "JSON Payload" --> APIClient
    APIClient -- "HTTP POST" --> T2AAPI
    APIClient -- "HTTP POST" --> VoiceAPI
```

Sources: [minimax_mcp/server.py:45-46](), [minimax_mcp/server.py:75-89](), [minimax_mcp/server.py:156-158](), [minimax_mcp/client.py:65-70]()

## Text-to-Audio Request Flow

The `text_to_audio` tool supports two output modes: `url` and `local`. This behavior is governed by the `MINIMAX_API_RESOURCE_MODE` environment variable.

**Data Flow Sequence**
```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant T2A as "text_to_audio (server.py)"
    participant API as "MinimaxAPIClient (client.py)"
    participant FS as "File System / Utils"
    
    Client->>T2A: Call with text & voice_id
    T2A->>T2A: Construct payload (voice_setting, audio_setting)
    T2A->>API: post("/v1/t2a_v2", json=payload)
    API-->>T2A: return response_data (audio data)
    
    alt resource_mode == "url"
        T2A-->>Client: TextContent(Audio URL)
    else resource_mode == "local"
        T2A->>T2A: bytes.fromhex(audio_data)
        T2A->>FS: build_output_path() & build_output_file()
        FS-->>T2A: output_path
        T2A->>FS: open(path, "wb").write(audio_bytes)
        T2A-->>Client: TextContent(Local File Path)
    end
```

Sources: [minimax_mcp/server.py:111-138](), [minimax_mcp/utils.py:22-38]()

## Available Tools

### text_to_audio

Converts text to speech with granular control over voice characteristics and audio quality.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `text` | `str` | (Required) | The text to convert. |
| `voice_id` | `str` | `"female-shaonv"` | ID of the voice (e.g., `"male-qn-qingse"`, `"cute_boy"`). |
| `model` | `str` | `"speech-2.8-hd"` | The TTS model to use. |
| `speed` | `float` | `1.0` | Range: `0.5` to `2.0`. |
| `vol` | `float` | `1.0` | Range: `0` to `10`. |
| `pitch` | `int` | `0` | Range: `-12` to `12`. |
| `emotion` | `str` | `"happy"` | `"happy"`, `"sad"`, `"angry"`, `"fearful"`, `"disgusted"`, `"surprised"`, `"neutral"`. |
| `language_boost` | `str` | `"auto"` | Optimization for specific languages (e.g., `"English"`, `"Japanese"`). |
| `format` | `str` | `"mp3"` | `"pcm"`, `"mp3"`, `"flac"`. |
| `sample_rate` | `int` | `32000` | `8000` to `44100`. |

Sources: [minimax_mcp/server.py:75-89](), [minimax_mcp/const.py:2-13]()

### list_voices

Retrieves the list of available voice IDs. This is useful for discovering `voice_id` values for the `text_to_audio` tool.

*   **Parameter**: `voice_type` (Optional `str`): `"all"`, `"system"`, or `"voice_cloning"`. Default is `"all"`.
*   **Response**: Returns a structured list of system voices and user-cloned voices.

Sources: [minimax_mcp/server.py:156-163]()

## Implementation Details

### Payload Structure
The `text_to_audio` tool maps its arguments into a nested JSON structure required by the MiniMax V2 API:
- `voice_setting`: Contains `voice_id`, `speed`, `vol`, `pitch`, and `emotion`. [minimax_mcp/server.py:96-102]()
- `audio_setting`: Contains `sample_rate`, `bitrate`, `format`, and `channel`. [minimax_mcp/server.py:103-108]()

### Local File Handling
When `RESOURCE_MODE_LOCAL` is active, the server performs the following:
1.  **Hex Decoding**: The API returns audio as a hex string which is converted via `bytes.fromhex(audio_data)`. [minimax_mcp/server.py:125]()
2.  **Path Construction**: Uses `build_output_path` and `build_output_file` to generate a unique filename based on the tool name and input text. [minimax_mcp/server.py:128-129]()
3.  **Persistence**: Writes the binary data to the calculated path. [minimax_mcp/server.py:132-133]()

## Default Configuration

Constants used for default values are defined in `minimax_mcp/const.py`:

```python
DEFAULT_VOICE_ID = "female-shaonv"
DEFAULT_SPEECH_MODEL = "speech-2.8-hd"
DEFAULT_SPEED = 1.0
DEFAULT_VOLUME = 1.0
DEFAULT_PITCH = 0
DEFAULT_EMOTION = "happy"
DEFAULT_SAMPLE_RATE = 32000
DEFAULT_BITRATE = 128000
DEFAULT_FORMAT = "mp3"
DEFAULT_LANGUAGE_BOOST = "auto"
```

Sources: [minimax_mcp/const.py:1-13]()

## Error Handling

The tool catches `MinimaxAPIError` and returns the error message as `TextContent` to the MCP client, ensuring the client (like Claude) can inform the user of the failure.

Common errors include:
- **Request Validation**: Raised if `text` is missing. [minimax_mcp/server.py:90-91]()
- **API Failures**: If the `audio` field is missing from the API response. [minimax_mcp/server.py:117-118]()

Sources: [minimax_mcp/server.py:140-144]()

---

# Page: Voice Cloning

# Voice Cloning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minimax_mcp/server.py](minimax_mcp/server.py)
- [minimax_mcp/utils.py](minimax_mcp/utils.py)

</details>



Voice cloning is a feature of the MiniMax Model Context Protocol (MCP) Server that allows users to create custom digital voices from audio samples or descriptive text prompts. These cloned voices can then be used with the text-to-speech functionality to generate personalized audio content.

## Overview

The MiniMax MCP Server provides two primary tools for voice creation:
1.  `voice_clone`: A two-step process that uploads an audio sample to create a replica of a specific voice.
2.  `voice_design`: A prompt-based tool that generates a new voice based on a text description (e.g., "a middle-aged man with a deep, raspy voice").

```mermaid
graph TD
    subgraph "Client Space (Natural Language)"
        User["User Prompt"]
        Sample["Audio Sample File/URL"]
    end

    subgraph "Code Entity Space (minimax_mcp/server.py)"
        VC["voice_clone()"]
        VD["voice_design()"]
    end

    subgraph "MiniMax API Space"
        Upload["/v1/files/upload"]
        Clone["/v1/voice_clone"]
        Design["/v1/voice_design"]
    end

    User -- "clones sample" --> VC
    Sample --> VC
    User -- "describes voice" --> VD
    
    VC -- "1. Upload File" --> Upload
    Upload -- "file_id" --> Clone
    VC -- "2. Create Voice" --> Clone
    VD -- "Create from text" --> Design
```

Sources: [minimax_mcp/server.py:194-266](), [minimax_mcp/server.py:289-354]()

## The Voice Cloning Tool (`voice_clone`)

The `voice_clone` tool enables MCP clients to clone voices using provided audio files. The tool handles the orchestration between file management and the MiniMax backend.

### Implementation Logic
The `voice_clone` function follows a specific data flow to ensure the MiniMax API can access the source audio:

1.  **Input Processing**: It uses `process_input_file` to validate local paths or handles URL downloads [minimax_mcp/server.py:214-222]().
2.  **File Upload**: The audio is sent to the `/v1/files/upload` endpoint with the purpose set to `voice_clone`. This returns a `file_id` [minimax_mcp/server.py:224-227]().
3.  **Voice Creation**: The `file_id` and a user-defined `voice_id` are sent to the `/v1/voice_clone` endpoint. If a `text` parameter is provided, the API also generates a preview audio [minimax_mcp/server.py:229-237]().

### Parameters
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `voice_id` | `str` | Yes | Unique identifier for the new voice. |
| `file` | `str` | Yes | Local path or URL to the source audio sample. |
| `text` | `str` | Yes | Text used to generate the initial demo audio. |
| `output_directory`| `str` | No | Directory for the demo audio (local mode). |
| `is_url` | `bool`| No | Flag indicating if `file` is a remote URL. |

Sources: [minimax_mcp/server.py:194-201](), [minimax_mcp/server.py:224-237]()

## The Voice Design Tool (`voice_design`)

The `voice_design` tool allows for "zero-sample" voice creation by describing the desired characteristics in natural language.

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "minimax_mcp/server.py"
    participant API as "Minimax API (/v1/voice_design)"
    
    Client->>Server: voice_design(voice_id, voice_desc, text)
    Server->>API: POST payload (voice_id, voice_desc, text)
    API-->>Server: JSON {voice_id, audio_url/hex}
    
    alt RESOURCE_MODE == "url"
        Server-->>Client: TextContent(Audio URL)
    else RESOURCE_MODE == "local"
        Server->>Server: build_output_file()
        Server-->>Client: TextContent(Local Path)
    end
```

### Key Parameters
- `voice_desc`: A string describing the voice (e.g., "British female, professional and calm") [minimax_mcp/server.py:292]().
- `gender`: Optional constraint ("male" or "female") [minimax_mcp/server.py:293]().

Sources: [minimax_mcp/server.py:289-302](), [minimax_mcp/server.py:328-345]()

## Cost and Persistence

⚠️ **Important Cost Considerations**:
- **Cloning Fee**: Voice cloning features are charged upon the first use of the voice after cloning [minimax_mcp/server.py:9-9]().
- **Persistence**: Once cloned, voices appear in the `list_voices` tool output under the `voice_cloning` category [minimax_mcp/server.py:163-163]().

## Resource Management

The server respects the `RESOURCE_MODE` environment variable for both tools.

- **URL Mode**: Returns the `audio_url` provided by the MiniMax API directly to the client [minimax_mcp/server.py:240-244]().
- **Local Mode**:
    1.  Downloads the audio bytes (converting from hex if necessary) [minimax_mcp/server.py:246-247]().
    2.  Uses `build_output_path` and `build_output_file` from `minimax_mcp/utils.py` to determine the save location [minimax_mcp/server.py:250-251]().
    3.  Writes the file to the local disk and returns the absolute path [minimax_mcp/server.py:254-255]().

Sources: [minimax_mcp/server.py:37-37](), [minimax_mcp/utils.py:19-49](), [minimax_mcp/server.py:239-255]()

## Error Handling

The cloning tools utilize a specialized exception hierarchy defined in `minimax_mcp/exceptions.py`.

- **`MinimaxRequestError`**: Raised if required parameters like `text` or `voice_id` are missing [minimax_mcp/server.py:204-205]().
- **`MinimaxAPIError`**: Raised when the MiniMax backend returns an error code (e.g., invalid audio format or quota exceeded) [minimax_mcp/server.py:257-261]().
- **`MinimaxMcpError`**: Raised by utility functions if the provided file path is invalid or not writeable [minimax_mcp/utils.py:129-132]().

Sources: [minimax_mcp/server.py:257-266](), [minimax_mcp/utils.py:118-140]()

---

# Page: Video Generation

# Video Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [minimax_mcp/server.py](minimax_mcp/server.py)

</details>



## Purpose and Scope

This page documents the video generation capabilities of the MiniMax MCP Server. The `generate_video` tool allows client applications to create videos from text prompts (Text-to-Video) or from images (Image-to-Video). This feature is accessed through the MiniMax MCP Server, which bridges client applications like Claude Desktop, Cursor, Windsurf, and OpenAI Agents with MiniMax's video generation API.

The server supports the latest **MiniMax-Hailuo-02** model, which provides high-quality video synthesis with improved consistency and motion.

Sources: [minimax_mcp/server.py:289-411](), [README.md:34-36]()

## Functionality Overview

The video generation tool enables the creation of videos by submitting generation tasks to MiniMax's backend services. It supports multiple models, including specialized Director models that allow for precise camera movement control during video generation.

### Video Generation Process

The following diagram illustrates the data flow from the MCP tool call to the final file delivery, including the polling mechanism required for asynchronous video tasks.

```mermaid
sequenceDiagram
    participant Client as "MCP Client (Claude/Cursor)"
    participant Server as "minimax_mcp/server.py"
    participant API as "MinimaxAPIClient"
    participant FS as "minimax_mcp/utils.py"
    
    Client->>Server: generate_video(prompt, model, ...)
    Server->>API: post("/v1/video_generation", payload)
    API-->>Server: return task_id
    
    loop Polling (Every 20s, Max 30 times)
        Server->>API: post("/v1/query/video_generation", {"task_id": task_id})
        API-->>Server: status: "Preparing" | "Queueing" | "Processing" | "Success"
    end
    
    Note over Server, API: Status becomes "Success"
    
    Server->>API: post("/v1/files/retrieve", {"file_id": file_id})
    API-->>Server: return download_url
    
    alt resource_mode == "url"
        Server-->>Client: return TextContent(URL)
    else resource_mode == "local"
        Server->>FS: build_output_path()
        Server->>FS: build_output_file()
        Server->>Server: requests.get(download_url)
        Server-->>Client: return TextContent(Local Path)
    end
```

Sources: [minimax_mcp/server.py:342-395](), [minimax_mcp/client.py:65-79]()

## Tool Parameters

The `generate_video` tool accepts parameters that control the visual output and the behavior of the asynchronous polling.

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `prompt` | string | Yes | - | The text description of the video to generate |
| `model` | string | No | "video-01" | The model to use (e.g., `video-01`, `video-01-live`, `MiniMax-Hailuo-02`) |
| `first_frame_image` | string | No | None | Local path or URL for Image-to-Video (I2V) |
| `output_directory` | string | No | None | Directory to save the video if `resource_mode` is local |
| `async_mode` | boolean | No | False | If true, returns `task_id` immediately without polling |

Sources: [minimax_mcp/server.py:312-323]()

## Supported Models

The server supports a variety of models categorized by their input type and control capabilities.

```mermaid
graph TD
    subgraph "Video Generation Models"
        T2V["T2V (Text to Video)"]
        I2V["I2V (Image to Video)"]
        V02["Hailuo-02 (Next Gen)"]
    end
    
    subgraph "Code Entities (minimax_mcp/server.py)"
        GV["generate_video()"]
        QVG["query_video_generation()"]
    end
    
    T2V-->T2V01["video-01"]
    T2V-->T2V01D["video-01-director"]
    
    I2V-->I2V01["video-01"]
    I2V-->I2V01D["video-01-director"]
    I2V-->I2V01L["video-01-live"]
    
    V02-->MH02["MiniMax-Hailuo-02"]
    
    GV-->MH02
    GV-->T2V01D
    
    T2V01D-->CMI["Camera Instructions"]
    MH02-->CMI
```

Sources: [minimax_mcp/server.py:294-305](), [minimax_mcp/server.py:313-314]()

### Model Types

1. **MiniMax-Hailuo-02**:
   - The latest high-performance model.
   - Supports complex prompt following and high temporal consistency.

2. **Director Models (`video-01-director`)**:
   - Support camera movement instructions.
   - Enable precise control over camera actions during the generated video.

3. **Live Models (`video-01-live`)**:
   - Optimized for Image-to-Video (I2V) tasks with faster response times.

Sources: [minimax_mcp/server.py:294-296]()

### Camera Movement Instructions

Director and Hailuo-02 models support specific camera movement instructions that can be included in the prompt:

| Category | Instructions |
|----------|-------------|
| Truck | `[Truck left]`, `[Truck right]` |
| Pan | `[Pan left]`, `[Pan right]` |
| Push | `[Push in]`, `[Pull out]` |
| Pedestal | `[Pedestal up]`, `[Pedestal down]` |
| Tilt | `[Tilt up]`, `[Tilt down]` |
| Zoom | `[Zoom in]`, `[Zoom out]` |
| Shake/Other | `[Shake]`, `[Tracking shot]`, `[Static shot]` |

Sources: [minimax_mcp/server.py:297-305]()

## Asynchronous Handling and Polling

Video generation is a time-intensive process. The server provides two ways to handle this:

### 1. Synchronous Polling (Default)
When `async_mode=False`, the `generate_video` function enters a loop:
- It polls the `/v1/query/video_generation` endpoint every 20 seconds.
- It continues for up to 30 retries (approx. 10 minutes).
- It only returns to the MCP client once the video is ready or a timeout occurs.

Sources: [minimax_mcp/server.py:355-372]()

### 2. Manual Polling
If `async_mode=True` is passed to `generate_video`, it returns a `task_id` immediately. The user or client must then call the `query_video_generation` tool manually to check progress.

```python
@mcp.tool()
def query_video_generation(task_id: str):
    # Calls /v1/query/video_generation
    # Returns status and file_id if successful
```

Sources: [minimax_mcp/server.py:414-437]()

## Implementation Details

### Resource Handling
The behavior of the tool is governed by the `MINIMAX_API_RESOURCE_MODE` environment variable:

- **`url` mode**: The server retrieves the download URL via `api_client.post("/v1/files/retrieve", ...)` and returns it as a string.
- **`local` mode**: The server downloads the file using `requests.get(download_url)`, saves it to the path determined by `build_output_path` and `build_output_file`, and returns the local file path.

Sources: [minimax_mcp/server.py:376-395](), [minimax_mcp/utils.py:22-44]()

### Image Processing for I2V
If `first_frame_image` is provided, the server uses `process_input_file` to handle the input. This utility supports:
- Local file paths (reads and converts to base64).
- Web URLs (passes them through).
- Base64 data strings.

Sources: [minimax_mcp/server.py:330-340](), [minimax_mcp/utils.py:47-65]()

## Usage Examples

### Using Hailuo-02 with Camera Control
```python
generate_video(
    model="MiniMax-Hailuo-02",
    prompt="A futuristic city street at night with neon lights [Pan right] and rain falling on the pavement [Zoom in].",
    output_directory="~/Videos"
)
```

### Async Mode for Image-to-Video
```python
# Initial call
result = generate_video(
    model="video-01",
    prompt="Make the character in the image wave their hand.",
    first_frame_image="./character.jpg",
    async_mode=True
)
# Returns: "Success. Task ID: video_123456789"

# Later polling
status = query_video_generation(task_id="video_123456789")
```

Sources: [minimax_mcp/server.py:312-323](), [minimax_mcp/server.py:414-420]()

---

# Page: Image Generation

# Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minimax_mcp/const.py](minimax_mcp/const.py)
- [minimax_mcp/server.py](minimax_mcp/server.py)

</details>



This page documents the Image Generation capabilities of the MiniMax Model Context Protocol (MCP) Server. The `text_to_image` tool enables MCP clients (Claude Desktop, Cursor, Windsurf, and others) to generate images from text prompts using MiniMax's AI image generation services.

## System Architecture

The Image Generation feature is integrated within the MiniMax MCP Server architecture. The `FastMCP` instance registers the `text_to_image` function as a tool, which then utilizes the `MinimaxAPIClient` to communicate with the backend.

### Natural Language to Code Entity Mapping

The following diagram maps the conceptual "Natural Language" space to the specific code entities responsible for image generation.

```mermaid
graph TD
    subgraph "Natural Language Space (Client)"
        UserPrompt["'Generate a picture of a cat'"]
        ClientApp["MCP Client (e.g., Claude Desktop)"]
    end
    
    subgraph "Code Entity Space (Server)"
        ToolDef["@mcp.tool: text_to_image<br>(minimax_mcp/server.py)"]
        APIClient["MinimaxAPIClient.post()<br>(minimax_mcp/client.py)"]
        Consts["DEFAULT_T2I_MODEL<br>(minimax_mcp/const.py)"]
    end
    
    subgraph "External API"
        Endpoint["/v1/image_generation"]
    end
    
    UserPrompt --> ClientApp
    ClientApp -- "JSON-RPC call" --> ToolDef
    ToolDef -- "uses" --> Consts
    ToolDef -- "invokes" --> APIClient
    APIClient -- "HTTP POST" --> Endpoint
```

Sources: [minimax_mcp/server.py:414-429](), [minimax_mcp/client.py:56-62](), [minimax_mcp/const.py:19-19]()

## Request Processing Flow

The following sequence diagram illustrates the internal data flow when a generation request is received.

```mermaid
sequenceDiagram
    participant C as MCP Client
    participant S as minimax_mcp/server.py
    participant AC as minimax_mcp/client.py
    participant FS as Local File System
    
    C->>S: text_to_image(prompt, aspect_ratio, ...)
    S->>S: Validate prompt
    S->>AC: post("/v1/image_generation", payload)
    AC-->>S: response_data (JSON)
    
    alt RESOURCE_MODE_URL
        S-->>C: TextContent("Success. Image URLs: [...]")
    else RESOURCE_MODE_LOCAL
        loop for each image_url in response
            S->>S: requests.get(image_url)
            S->>FS: build_output_file() & write binary
        end
        S-->>C: TextContent("Success. Images saved as: [...]")
    end
```

Sources: [minimax_mcp/server.py:439-488](), [minimax_mcp/client.py:56-62]()

## Tool Parameters

The `text_to_image` tool (defined in `minimax_mcp/server.py`) accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `str` | `"image-01"` | The model to use. Currently supports `"image-01"`. |
| `prompt` | `str` | (Required) | The text prompt describing the desired image. |
| `aspect_ratio` | `str` | `"1:1"` | Aspect ratio (e.g., `"16:9"`, `"4:3"`, `"9:16"`, etc.). |
| `n` | `int` | `1` | Number of images to generate (1-9). |
| `prompt_optimizer` | `bool` | `True` | Whether to use MiniMax's internal prompt optimization. |
| `output_directory`| `str` | `None` | Directory for saving files (used in `RESOURCE_MODE_LOCAL`). |

Sources: [minimax_mcp/server.py:414-437](), [minimax_mcp/const.py:19-19]()

## Resource Handling Modes

The server's behavior depends on the `MINIMAX_API_RESOURCE_MODE` environment variable.

### URL Mode (`RESOURCE_MODE_URL`)
When `resource_mode` is set to `"url"` [minimax_mcp/server.py:37](), the tool extracts the image URLs from the API response and returns them directly to the client as a string [minimax_mcp/server.py:455-459]().

### Local Mode (`RESOURCE_MODE_LOCAL`)
When set to `"local"` [minimax_mcp/server.py:37](), the server performs the following steps:
1.  Iterates through the list of URLs provided by the `/v1/image_generation` endpoint [minimax_mcp/server.py:460-461]().
2.  Downloads the image content using `requests.get()` [minimax_mcp/server.py:463]().
3.  Determines the save path using `build_output_path` and `build_output_file` [minimax_mcp/server.py:467-468]().
4.  Writes the binary data to the local disk [minimax_mcp/server.py:471-472]().

Sources: [minimax_mcp/server.py:37-37](), [minimax_mcp/server.py:455-476](), [minimax_mcp/utils.py:20-47]()

## Implementation Details

### API Endpoint
The tool targets the `/v1/image_generation` endpoint via the `MinimaxAPIClient` [minimax_mcp/server.py:450]().

### Prompt Validation
The server checks if the `prompt` is provided before initiating the API call. If missing, it raises a `MinimaxRequestError` [minimax_mcp/server.py:439-440]().

### Error Handling
If the API returns an error (e.g., safety filter triggers or invalid parameters), the `MinimaxAPIClient` raises a `MinimaxAPIError`. The `text_to_image` tool catches this and returns the error message as `TextContent` to the MCP client to prevent a server crash [minimax_mcp/server.py:484-488]().

## Cost Considerations

The `text_to_image` tool is explicitly marked with a **COST WARNING** in its metadata [minimax_mcp/server.py:416-418](). Because this tool invokes a paid MiniMax API endpoint, MCP clients are instructed to only use it when a user explicitly requests image generation.

Sources: [minimax_mcp/server.py:4-12](), [minimax_mcp/server.py:416-418]()

---

# Page: Music Generation

# Music Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [minimax_mcp/const.py](minimax_mcp/const.py)
- [minimax_mcp/server.py](minimax_mcp/server.py)

</details>



The Music Generation tool allows MCP clients to generate high-quality musical compositions using the `music-2.6` model. It supports structured lyric inputs and prompt-based musical styling, outputting either direct URLs or local audio files depending on the server's configuration.

## Overview

Music generation is handled by the `music_generation` tool, which interfaces with the MiniMax `/v1/music_generation` endpoint [minimax_mcp/server.py:614-614](). The system utilizes a specialized model, `music-2.6` [minimax_mcp/const.py:4-4](), designed to interpret both descriptive prompts (for style, mood, and instrumentation) and structured lyrics.

### Key Components
- **Model**: `music-2.6` [minimax_mcp/const.py:4-4]().
- **Endpoint**: `/v1/music_generation` [minimax_mcp/server.py:614-614]().
- **Output**: MP3 audio (default) [minimax_mcp/const.py:12-12]().

## The `music_generation` Tool

The tool accepts two primary inputs: a descriptive `prompt` and the `lyrics`. It also allows for an optional `output_directory` when the server is in `local` resource mode.

### Tool Parameters
| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `prompt` | `str` | Required | Describes the music style, mood, and instruments (e.g., "Upbeat pop with electric guitar"). |
| `lyrics` | `str` | Required | The text of the song, ideally using structure tags. |
| `output_directory` | `str` | `None` | The local path to save the generated file (defaults to Desktop). |

### Lyric Structure Tags
To achieve the best results, lyrics should be organized using structural tags. These tags help the model understand the song's progression:
- `[Intro]`: Opening instrumental or vocal section.
- `[Verse]`: The main narrative sections of the song.
- `[Chorus]`: The recurring, catchy central theme.
- `[Outro]`: The concluding section of the song.

Sources: [minimax_mcp/server.py:590-608](), [minimax_mcp/const.py:4-12]()

## Data Flow and Implementation

The generation process follows a standard flow from the MCP tool call to the MiniMax API, followed by resource handling based on the `MINIMAX_API_RESOURCE_MODE`.

### Music Generation Logic Flow
The diagram below illustrates how a natural language request is transformed into a structured API call and how the resulting audio is handled.

**Music Generation Request Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Request (Prompt + Lyrics)"]
    end

    subgraph "Code Entity Space: minimax_mcp/server.py"
        Tool["music_generation tool"]
        Client["MinimaxAPIClient.post()"]
    end

    subgraph "MiniMax API"
        Endpoint["/v1/music_generation"]
    end

    subgraph "Resource Handling"
        ModeCheck{"resource_mode?"}
        URL["Return URL Content"]
        Local["Save to Local File"]
    end

    User --> Tool
    Tool -->|"Construct Payload"| Client
    Client -->|"HTTP POST"| Endpoint
    Endpoint -->|"JSON Response"| Client
    Client --> Tool
    Tool --> ModeCheck
    ModeCheck -->|"url"| URL
    ModeCheck -->|"local"| Local
```
Sources: [minimax_mcp/server.py:589-648](), [minimax_mcp/client.py:53-73]()

### Resource Modes
The output of the tool depends on the `resource_mode` environment variable [minimax_mcp/server.py:37-37]():

1.  **URL Mode (`url`)**: The tool returns a `TextContent` object containing a direct URL to the generated audio hosted by MiniMax [minimax_mcp/server.py:619-623]().
2.  **Local Mode (`local`)**: 
    - The tool receives hex-encoded audio data from the API [minimax_mcp/server.py:625-625]().
    - It converts the hex data to bytes [minimax_mcp/server.py:626-626]().
    - It uses `build_output_path` and `build_output_file` to determine the destination [minimax_mcp/server.py:629-630]().
    - The file is written to the local filesystem [minimax_mcp/server.py:633-634]().

### Internal Tool Interaction
The following diagram shows the relationship between the tool definition and the utility functions used for file persistence.

**Tool to Utility Association**
```mermaid
classDiagram
    class MusicGenerationTool {
        +prompt: str
        +lyrics: str
        +output_directory: str
        +execute()
    }
    class MinimaxAPIClient {
        +post(endpoint, json)
    }
    class Utils {
        +build_output_path()
        +build_output_file()
    }
    
    MusicGenerationTool --> MinimaxAPIClient : "calls /v1/music_generation"
    MusicGenerationTool --> Utils : "uses for file naming/paths"
```
Sources: [minimax_mcp/server.py:589-648](), [minimax_mcp/utils.py:11-40]()

## Example Usage

### Structured Prompt and Lyrics
When calling the tool via an MCP client, a well-formed request might look like this:

**Prompt:** 
`"A high-energy 80s synth-pop track with heavy synthesizers and a driving drum machine."`

**Lyrics:**
```text
[Intro]
(Synthesizer melody)

[Verse]
Walking down the neon street
Digital heart skips a beat
Code is running through my veins
Breaking all the logic chains

[Chorus]
Oh, the machine is alive tonight
Dancing in the electric light
Binary dreams in a world of chrome
This silicon valley is our home

[Outro]
(Fade out with synth echoes)
```

Sources: [minimax_mcp/server.py:590-605]()

---

# Page: Client Integration

# Client Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-CN.md](README-CN.md)
- [README.md](README.md)
- [mcp_server_config_demo.json](mcp_server_config_demo.json)

</details>



This page provides guidance on integrating MCP clients with the MiniMax MCP Server. It covers general integration workflows, required configuration parameters, and provides entry points for specific client setups like Claude Desktop and Cursor.

## Integration Overview

The MiniMax MCP Server acts as a bridge between MCP-compliant clients and the MiniMax generation APIs. Integration typically involves configuring the client to launch the server using `uvx` or a local Python environment, providing necessary environment variables for authentication and resource handling.

```mermaid
flowchart TD
    subgraph "MCP Clients"
        Claude["Claude Desktop"]
        Cursor["Cursor"]
        Windsurf["Windsurf"]
    end
    
    subgraph "MiniMax MCP Server [minimax_mcp]"
        FastMCP["FastMCP Instance"]
        Client["MinimaxAPIClient"]
    end

    subgraph "MiniMax Cloud"
        T2A["/v1/t2a_v2"]
        Video["/v1/video_generation"]
        Image["/v1/image_generation"]
    end

    Claude & Cursor & Windsurf -- "stdio / SSE" --> FastMCP
    FastMCP -- "Internal Call" --> Client
    Client -- "HTTPS / API_KEY" --> T2A & Video & Image
```

Sources: [README.md:34-36](), [minimax_mcp/client.py:20-40]()

## Configuration Parameters

All integrations require a set of environment variables to function correctly. These are passed to the server process by the client.

| Variable | Description | Requirement |
|:---|:---|:---|
| `MINIMAX_API_KEY` | Your MiniMax API key from the platform. | **Required** |
| `MINIMAX_API_HOST` | Regional API endpoint (Global vs Mainland). | **Required** |
| `MINIMAX_MCP_BASE_PATH` | Local directory for saving generated assets. | **Required** |
| `MINIMAX_API_RESOURCE_MODE` | Determines if assets are returned as `url` or `local` paths. | Optional (Default: `url`) |

### Regional Host Mapping
The `MINIMAX_API_KEY` must match the `MINIMAX_API_HOST`. Mixing keys from the Global platform with the Mainland host will result in authentication failures.

| Region | Host URL | Source Platform |
|:---|:---|:---|
| **Global** | `https://api.minimax.io` | [MiniMax Global](https://www.minimax.io/platform/user-center/basic-information/interface-key) |
| **Mainland** | `https://api.minimaxi.com` | [MiniMax Mainland](https://platform.minimaxi.com/user-center/basic-information/interface-key) |

Sources: [README.md:45-52](), [README.md:78-82](), [mcp_server_config_demo.json:8-13]()

## Supported Clients

### Claude Desktop Integration
Claude Desktop is the primary reference implementation for MCP. It uses the `stdio` transport by default. Integration involves modifying the `claude_desktop_config.json` file. On Windows, users must also enable "Developer Mode" in the Help menu.

For details, see [Claude Desktop Integration](#4.1).

Sources: [README.md:55-84]()

### Cursor Integration
Cursor supports MCP servers through its graphical settings interface. It allows for both `stdio` and `SSE` transport configurations. Because Cursor handles long-running tasks differently, specific rules for video polling are recommended.

For details, see [Cursor Integration](#4.2).

Sources: [README.md:87-88]()

## Transport and Execution Logic

The server is typically executed via `uvx minimax-mcp`. This ensures a clean environment and automatic dependency management.

```mermaid
sequenceDiagram
    participant Client as "MCP Client (Claude/Cursor)"
    participant UVX as "uvx Process"
    participant Server as "minimax_mcp (FastMCP)"
    participant FS as "Local File System"

    Client->>UVX: Spawn minimax-mcp with ENV vars
    UVX->>Server: Initialize stdio transport
    Server->>Client: List available tools
    Client->>Server: Call tool (e.g., text_to_image)
    Server->>FS: If local mode, write to MINIMAX_MCP_BASE_PATH
    Server-->>Client: Return JSON result (URL or File Path)
```

Sources: [README.md:60-77](), [minimax_mcp/__main__.py:33-64]()

## Troubleshooting Common Integration Issues

| Symptom | Probable Cause | Resolution |
|:---|:---|:---|
| `API Error: invalid api key` | Host/Key mismatch | Check if using `api.minimax.io` (Global) vs `api.minimaxi.com` (Mainland). |
| Server fails to start | Missing `uv` | Ensure `uv` is installed via `curl -LsSf https://astral.sh/uv/install.sh \| sh`. |
| Assets not appearing | `MINIMAX_MCP_BASE_PATH` | Verify the path exists and is writable by the client process. |
| No tools visible | JSON config error | Validate `claude_desktop_config.json` for syntax errors or missing commas. |

Sources: [README.md:45-52](), [README.md:78-82]()

---

# Page: Claude Desktop Integration

# Claude Desktop Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-CN.md](README-CN.md)
- [README.md](README.md)
- [mcp_server_config_demo.json](mcp_server_config_demo.json)

</details>



This page describes how to integrate the MiniMax Model Context Protocol (MCP) Server with Claude Desktop. This integration enables Claude to access MiniMax's AI generation capabilities including text-to-speech, voice cloning, video generation, and image generation through the MCP interface.

## Integration Overview

Claude Desktop communicates with the MiniMax MCP Server via the `stdio` transport. When a user makes a request involving generative media, Claude Desktop invokes the corresponding tool defined in the MCP server, which in turn communicates with the MiniMax API.

### Data Flow: Claude to MiniMax API

```mermaid
sequenceDiagram
    participant "User" as User
    participant "Claude Desktop" as Claude_Desktop
    participant "minimax_mcp" as MiniMax_MCP_Server
    participant "MiniMax API" as API_Endpoint

    User->>Claude_Desktop: "Generate an image of a cat"
    Claude_Desktop->>MiniMax_MCP_Server: call_tool("text_to_image", {"prompt": "a cat"})
    MiniMax_MCP_Server->>API_Endpoint: POST /v1/image_generation
    API_Endpoint-->>MiniMax_MCP_Server: JSON response (image URL)
    MiniMax_MCP_Server-->>Claude_Desktop: TextContent(text="Image generated: [URL]")
    Claude_Desktop-->>User: Displays image/link
```

Sources: [README.md:34-36](), [README.md:55-77]()

## Configuration Steps

### 1. Prerequisites

Before configuring Claude Desktop, ensure you have:

1.  **Claude Desktop** installed on your system.
2.  **MiniMax API Key**: Obtain this from the [MiniMax Global Platform](https://www.minimax.io/platform/user-center/basic-information/interface-key) or [MiniMax Mainland Platform](https://platform.minimaxi.com/user-center/basic-information/interface-key). [README.md:45-52]()
3.  **Python & uv**: Ensure Python >= 3.10 and the `uv` package manager are installed. [README.md:46-46]()

### 2. Configuration File Setup

Claude Desktop uses a `claude_desktop_config.json` file to manage MCP server connections.

#### Configuration File Location

The location of the configuration file depends on your operating system:

| Operating System | Configuration Path |
|------------------|-------------------|
| **Windows** | `%APPDATA%\Claude\claude_desktop_config.json` |
| **macOS** | `~/Library/Application Support/Claude/claude_desktop_config.json` |

Sources: [README.md:56-58](), [README-CN.md:84-84]()

#### Configuration Content

Add the following block to the `mcpServers` section of your configuration file. This setup uses `uvx` to run the server without manual installation.

```json
{
  "mcpServers": {
    "MiniMax": {
      "command": "uvx",
      "args": [
        "minimax-mcp",
        "-y"
      ],
      "env": {
        "MINIMAX_API_KEY": "insert-your-api-key-here",
        "MINIMAX_MCP_BASE_PATH": "/path/to/your/outputs",
        "MINIMAX_API_HOST": "https://api.minimax.io",
        "MINIMAX_API_RESOURCE_MODE": "url"
      }
    }
  }
}
```

Sources: [README.md:59-77](), [mcp_server_config_demo.json:1-16]()

### 3. Environment Variable Configuration

The MiniMax MCP server relies on specific environment variables passed through the `env` block in the config file:

| Variable | Description | Supported Values |
|----------|-------------|------------------|
| `MINIMAX_API_KEY` | Your platform API key. | String |
| `MINIMAX_API_HOST` | The base URL for API requests. | `https://api.minimax.io` (Global) or `https://api.minimaxi.com` (Mainland) |
| `MINIMAX_MCP_BASE_PATH` | Local directory for saving generated files. | Any valid local directory path. |
| `MINIMAX_API_RESOURCE_MODE` | Determines how media is returned. | `url` (default) or `local`. |

Sources: [README.md:67-72](), [mcp_server_config_demo.json:8-13]()

#### Regional Host Matching
**Important**: The API key and host must match the region. Using a Global key with a Mainland host will result in an `Invalid API key` error.

| Region | API Host | Key Source |
|--------|----------|------------|
| **Global** | `https://api.minimax.io` | [minimax.io](https://www.minimax.io/platform) |
| **Mainland** | `https://api.minimaxi.com` | [minimaxi.com](https://platform.minimaxi.com) |

Sources: [README.md:49-53](), [README.md:78-80]()

### 4. Windows-Specific Setup

On Windows, Claude Desktop requires **Developer Mode** to be enabled to use MCP servers.
1. Open Claude Desktop.
2. Go to the menu: `Help` -> `Enable Developer Mode`.

Sources: [README-CN.md:84-84]()

## Resource Handling Modes

The `MINIMAX_API_RESOURCE_MODE` environment variable controls how generated media (audio, video, images) is delivered to Claude.

```mermaid
graph TD
    subgraph "Claude_Desktop_Config"
        ENV["MINIMAX_API_RESOURCE_MODE"]
    end

    subgraph "Server_Logic"
        MODE_CHECK{"Check Mode"}
        URL_MODE["URL Mode"]
        LOCAL_MODE["Local Mode"]
    end

    subgraph "Code_Entities"
        BOP["build_output_path()"]
        BOF["build_output_file()"]
    end

    ENV --> MODE_CHECK
    MODE_CHECK -->|url| URL_MODE
    MODE_CHECK -->|local| LOCAL_MODE

    LOCAL_MODE --> BOP
    LOCAL_MODE --> BOF
    URL_MODE -->|"Return API URL"| Claude["Claude UI"]
    BOF -->|"Return Local Path"| Claude
```

| Mode | Behavior |
|------|----------|
| `url` | The server returns the direct URL provided by the MiniMax API. Claude displays this as a link. |
| `local` | The server downloads the file to `MINIMAX_MCP_BASE_PATH` and returns the local file path. |

Sources: [README.md:71-72](), [mcp_server_config_demo.json:12-12]()

## Troubleshooting

### API Key Errors
If you see `API Error: invalid api key`, verify that:
1. Your `MINIMAX_API_HOST` matches your account region. [README.md:78-80]()
2. You are not using a Global key on `https://api.minimaxi.com` or vice versa. [README.md:49-53]()

### Server Not Loading
1. Verify `uv` is installed and in your system PATH. [README.md:46-46]()
2. Check the Claude Desktop logs (usually found in the same directory as the config file) for any `uvx` execution errors.
3. Ensure `MINIMAX_MCP_BASE_PATH` exists and is writable if using `local` mode. [README.md:69-69]()

---

# Page: Cursor Integration

# Cursor Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-CN.md](README-CN.md)
- [README.md](README.md)

</details>



This page documents how to integrate the Cursor IDE with the MiniMax Model Context Protocol (MCP) Server. This integration enables access to MiniMax's multimedia generation capabilities—including text-to-speech, voice cloning, video generation, and image generation—directly within Cursor's AI features.

## 1. Integration Overview

Cursor acts as an MCP client that communicates with the MiniMax MCP Server. By configuring Cursor to point to the server, the IDE's built-in AI models gain the ability to call MiniMax tools as part of their reasoning and execution flow [README.md:34-36]().

### Integration Architecture: Natural Language to Code Entities

The following diagram bridges the natural language intent in Cursor to the specific code entities within the MiniMax MCP Server.

```mermaid
graph TD
    subgraph "Cursor (Natural Language Space)"
        UserIntent["'Generate a video of a sunset'"]
        CursorAI["Cursor AI Agent"]
    end

    subgraph "MiniMax MCP Server (Code Entity Space)"
        FastMCPInstance["FastMCP('MiniMax')"]
        
        subgraph "minimax_mcp/server.py"
            generate_video_tool["@mcp.tool() generate_video"]
            query_video_tool["@mcp.tool() query_video_generation"]
            text_to_audio_tool["@mcp.tool() text_to_audio"]
        end
        
        subgraph "minimax_mcp/client.py"
            MinimaxAPIClient["class MinimaxAPIClient"]
            make_request["MinimaxAPIClient._make_request()"]
        end
    end

    UserIntent --> CursorAI
    CursorAI -- "MCP Protocol" --> FastMCPInstance
    FastMCPInstance --> generate_video_tool
    generate_video_tool --> MinimaxAPIClient
    MinimaxAPIClient --> make_request
```

Sources: [README.md:34-38](), [minimax_mcp/server.py:1-20](), [minimax_mcp/client.py:1-50]()

## 2. Configuration Steps

### 2.1 Prerequisites
1.  **Install uv**: The server is designed to run via `uvx` [README.md:46-48]().
2.  **API Key**: Obtain a key from the [MiniMax Global Platform](https://www.minimax.io/platform/user-center/basic-information/interface-key) or [Mainland Platform](https://platform.minimaxi.com/user-center/basic-information/interface-key) [README.md:49-53]().

### 2.2 Cursor Setup
To add the server to Cursor:
1.  Navigate to `Cursor -> Preferences -> Cursor Settings -> MCP`.
2.  Click **Add new global MCP Server**.
3.  Enter the following configuration [README-CN.md:87-89]():

```json
{
  "command": "uvx",
  "args": [
    "minimax-mcp",
    "-y"
  ],
  "env": {
    "MINIMAX_API_KEY": "your-api-key",
    "MINIMAX_API_HOST": "https://api.minimax.io",
    "MINIMAX_MCP_BASE_PATH": "/path/to/your/output/folder",
    "MINIMAX_API_RESOURCE_MODE": "local"
  }
}
```

Sources: [README.md:58-77](), [README-CN.md:87-89]()

## 3. Transport Choice: Stdio vs SSE

Cursor primarily uses the `stdio` transport for local MCP servers. However, the MiniMax MCP Server supports both [README-CN.md:92-94]().

| Feature | `stdio` (Recommended for Cursor) | `SSE` (Server-Sent Events) |
| :--- | :--- | :--- |
| **Communication** | Standard I/O pipes [README-CN.md:97-97]() | HTTP/Network [README-CN.md:97-97]() |
| **Deployment** | Local machine only [README-CN.md:96-96]() | Local or Cloud [README-CN.md:96-96]() |
| **Setup** | Handled automatically by Cursor | Requires running a separate server process |

Sources: [README-CN.md:92-105]()

## 4. Async Video Polling Logic

When using Cursor for video generation, the process is often asynchronous. The AI must understand how to poll for results using the `query_video_generation` tool.

### Data Flow for Async Video

```mermaid
sequenceDiagram
    participant C as "Cursor IDE"
    participant S as "minimax_mcp/server.py"
    participant API as "MiniMax Video API"

    C->>S: call generate_video(prompt, async_mode=True)
    S->>API: POST /v1/video_generation
    API-->>S: return task_id
    S-->>C: return task_id (Status: Processing)
    
    Note over C, API: Cursor AI waits or continues other tasks
    
    C->>S: call query_video_generation(task_id)
    S->>API: GET /v1/query_video_generation?task_id=...
    API-->>S: return status="Success", file_url="..."
    S-->>C: return Final Video Path/URL
```

Sources: [README.md:96-102](), [README-CN.md:112-114]()

## 5. Resource Handling in Cursor

The server behavior in Cursor is heavily influenced by the `MINIMAX_API_RESOURCE_MODE` environment variable [README.md:71-71]().

*   **`url` mode (Default)**: The server returns a remote URL. Cursor will display this link, and the AI can reference it [README.md:71-71]().
*   **`local` mode**: The server downloads the generated asset (audio, image, video) to the directory specified in `MINIMAX_MCP_BASE_PATH` [README.md:69-71](). This is useful if you want Cursor to "see" the files in your local project workspace.

Sources: [README.md:67-72](), [README-CN.md:68-73]()

## 6. Regional Configuration Table

Cursor users must ensure their `MINIMAX_API_HOST` matches their `MINIMAX_API_KEY` region to avoid `Invalid API key` errors [README.md:78-80]().

| Region | `MINIMAX_API_HOST` | Key Source |
| :--- | :--- | :--- |
| **Global** | `https://api.minimax.io` | [minimax.io](https://www.minimax.io/platform/user-center/basic-information/interface-key) |
| **Mainland** | `https://api.minimaxi.com` | [platform.minimaxi.com](https://platform.minimaxi.com/user-center/basic-information/interface-key) |

Sources: [README.md:49-53](), [README.md:78-82]()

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



This document describes the `MinimaxAPIClient`, which serves as the crucial communication layer between the MiniMax MCP Server tools and MiniMax's external APIs. The client handles authentication, request formatting, response processing, and error management when interacting with MiniMax's generation services.

## Overview

The `MinimaxAPIClient` is the foundational component responsible for all API communication in the MiniMax MCP system. It provides a standardized interface for making authenticated requests to MiniMax's various API endpoints, handling responses, and managing errors.

```mermaid
graph TD
    subgraph "minimax_mcp/server.py"
        Tools["MCP Tools<br>(text_to_audio, voice_clone, etc.)"]
    end

    subgraph "minimax_mcp/client.py"
        Client["MinimaxAPIClient"]
        MakeReq["_make_request()"]
    end
    
    subgraph "External MiniMax Services"
        TTS["/v1/t2a_v2"]
        VC["/v1/voice_cloning"]
        VG["/v1/video_generation"]
        IG["/v1/image_generation"]
    end
    
    Tools -->|"Calls post()/get()"| Client
    Client -->|"Internal call"| MakeReq
    MakeReq -->|"HTTP POST/GET"| TTS
    MakeReq -->|"HTTP POST/GET"| VC
    MakeReq -->|"HTTP POST/GET"| VG
    MakeReq -->|"HTTP POST/GET"| IG
```

Sources: [minimax_mcp/client.py:1-95](), [minimax_mcp/server.py:46-47]()

## Client Architecture

The `MinimaxAPIClient` is designed as a flexible HTTP client that maintains session state using `requests.Session`, handles authentication via Bearer tokens, and provides standardized methods for interacting with MiniMax APIs.

```mermaid
classDiagram
    class MinimaxAPIClient {
        +String api_key
        +String api_host
        +Session session
        +__init__(api_key, api_host)
        +get(endpoint, **kwargs) Dict
        +post(endpoint, **kwargs) Dict
        -_make_request(method, endpoint, **kwargs) Dict
    }
    
    class MinimaxAPIError {
        <<Exception>>
    }
    
    class MinimaxAuthError {
        <<Exception>>
    }
    
    class MinimaxRequestError {
        <<Exception>>
    }
    
    MinimaxAPIError <|-- MinimaxAuthError
    MinimaxAPIError <|-- MinimaxRequestError
    MinimaxAPIError <|-- MinimaxTimeoutError
    MinimaxAPIError <|-- MinimaxValidationError
    
    MinimaxAPIClient ..> MinimaxAuthError : raises
    MinimaxAPIClient ..> MinimaxRequestError : raises
```

Sources: [minimax_mcp/client.py:7-24](), [minimax_mcp/exceptions.py:1-25]()

## Request Flow

The following sequence diagram illustrates how the `MinimaxAPIClient` processes requests and handles responses, specifically focusing on the `base_resp` validation logic.

```mermaid
sequenceDiagram
    participant Tool as MCP Tool (server.py)
    participant Client as MinimaxAPIClient (client.py)
    participant API as MiniMax API Endpoint
    
    Tool->>Client: post(endpoint, json=payload)
    Client->>Client: _make_request("POST", endpoint)
    Client->>Client: Set 'MM-API-Source': 'Minimax-MCP'
    Client->>API: HTTP POST (with Bearer Token)
    API->>Client: 200 OK (JSON Body)
    
    alt HTTP Error (4xx/5xx)
        Client->>Tool: raise MinimaxRequestError
    else HTTP Success
        Client->>Client: Parse JSON
        alt base_resp.status_code == 0
            Client->>Tool: Return data dict
        else base_resp.status_code == 1004
            Client->>Tool: raise MinimaxAuthError
        else base_resp.status_code == 2038
            Client->>Tool: raise MinimaxRequestError (Verification Required)
        end
    end
```

Sources: [minimax_mcp/client.py:25-88](), [minimax_mcp/server.py:114-115]()

## Initialization and Authentication

The client requires an `api_key` and `api_host` for initialization. It automatically sets up a `requests.Session` with persistent headers.

### Authentication Headers
The client initializes with two mandatory headers:
1. `Authorization`: `Bearer {api_key}` for identity verification [minimax_mcp/client.py:21]().
2. `MM-API-Source`: `Minimax-MCP` to identify the client origin [minimax_mcp/client.py:22]().

### Initialization Example
The server initializes the client using environment variables:
```python
# From minimax_mcp/server.py
api_client = MinimaxAPIClient(api_key, api_host)
```
Sources: [minimax_mcp/server.py:46](), [minimax_mcp/client.py:10-23]()

## Request Methods

`MinimaxAPIClient` provides wrapper methods for HTTP verbs:

| Method | Implementation | Usage |
|--------|----------------|-------|
| `get(endpoint, **kwargs)` | `_make_request("GET", ...)` | Used for polling or fetching status [minimax_mcp/client.py:89-91]() |
| `post(endpoint, **kwargs)` | `_make_request("POST", ...)` | Used for generation tasks and uploads [minimax_mcp/client.py:93-95]() |

### Implementation Details: `_make_request`
The internal `_make_request` method handles dynamic header management for file uploads:
- **JSON Requests**: Sets `Content-Type: application/json` if no files are present [minimax_mcp/client.py:49-50]().
- **File Uploads**: Removes `Content-Type` to allow the `requests` library to automatically generate the `multipart/form-data` boundary [minimax_mcp/client.py:51-54]().

Sources: [minimax_mcp/client.py:25-88]()

## Error Handling and Exception Hierarchy

The client implements a specialized exception hierarchy defined in `minimax_mcp/exceptions.py`.

### Exception Classes
- `MinimaxAPIError`: The base class for all client-related exceptions [minimax_mcp/exceptions.py:3-5]().
- `MinimaxAuthError`: Raised when authentication fails (API Key/Host issues) [minimax_mcp/exceptions.py:7-9]().
- `MinimaxRequestError`: Raised for general request failures or business logic errors [minimax_mcp/exceptions.py:11-13]().
- `MinimaxTimeoutError`: For network or processing timeouts [minimax_mcp/exceptions.py:15-17]().
- `MinimaxValidationError`: For invalid input parameters [minimax_mcp/exceptions.py:19-21]().

### Status Code Mapping
The client inspects the `base_resp` object in the JSON response to map MiniMax-specific error codes:

| Status Code | Exception | Message Detail |
|-------------|-----------|----------------|
| `1004` | `MinimaxAuthError` | "please check your API key and API host" [minimax_mcp/client.py:68-72]() |
| `2038` | `MinimaxRequestError` | "should complete real-name verification" [minimax_mcp/client.py:73-77]() |
| `!= 0` | `MinimaxRequestError` | Generic error with code and message [minimax_mcp/client.py:78-82]() |

All exceptions raised from `_make_request` include the `Trace-Id` from response headers to facilitate debugging [minimax_mcp/client.py:71,76,81]().

Sources: [minimax_mcp/client.py:64-87](), [minimax_mcp/exceptions.py:1-25]()

## Usage in Tools

The client is used throughout `minimax_mcp/server.py`. A typical tool implementation follows this pattern:

1. **Prepare Payload**: Construct the dictionary of parameters.
2. **Call Client**: Invoke `api_client.post()` or `api_client.get()`.
3. **Handle Response**: Extract data from the returned dictionary.
4. **Catch Exceptions**: Wrap the call in a try-except block to handle `MinimaxAPIError`.

```python
# Example from minimax_mcp/server.py:113-115
try:
    response_data = api_client.post("/v1/t2a_v2", json=payload)
    audio_data = response_data.get('data', {}).get('audio', '')
except MinimaxAPIError as e:
    # Handle error...
```

Sources: [minimax_mcp/server.py:113-144](), [minimax_mcp/server.py:159-160]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [scripts/build.sh](scripts/build.sh)
- [scripts/deploy.sh](scripts/deploy.sh)
- [scripts/dev.sh](scripts/dev.sh)

</details>



This page provides information for developers who want to contribute to or modify the MiniMax MCP Server. It covers development environment setup, workflow, testing, and release processes using the provided helper scripts.

For detailed information on specific areas, see the following child pages:
- [Project Structure](#6.1) — Detailed breakdown of directories, build configuration, and the `scripts/` directory.
- [Error Handling](#6.2) — Explanation of the `MinimaxMcpError` hierarchy and API status code mapping.
- [Testing](#6.3) — Documentation for `pytest` infrastructure and the `scripts/test.sh` runner.

## Development Environment Setup

The project uses `uv` for dependency management and build operations. To set up a development environment:

1. **Clone the repository**:
   ```bash
   git clone https://github.com/MiniMax-AI/MiniMax-MCP.git
   cd MiniMax-MCP
   ```

2. **Install development dependencies**:
   The project defines a `dev` optional dependency group in `pyproject.toml` including `ruff`, `pytest`, and `fastmcp` [pyproject.toml:43-52]().
   ```bash
   uv pip install -e ".[dev]"
   ```

3. **Setup pre-commit hooks**:
   ```bash
   pre-commit install
   ```

Sources: [pyproject.toml:43-52]()

## Development Workflow

The development workflow leverages `uv` and specialized shell scripts located in the `scripts/` directory.

### Running the Development Server
For real-time debugging and inspection of MCP tools, use the `scripts/dev.sh` script, which utilizes `fastmcp dev` [scripts/dev.sh:2-2]().
```bash
./scripts/dev.sh
```

### Code Style and Linting
The project uses `ruff` for linting and formatting [pyproject.toml:45-45]().

```mermaid
flowchart TD
    subgraph "Local Development Loop"
        Start["Edit Code"]
        DevServer["scripts/dev.sh (FastMCP Dev)"]
        Lint["ruff check/format"]
        Test["scripts/test.sh (pytest)"]
        Build["scripts/build.sh (uv build)"]
    end

    Start --> DevServer
    DevServer --> Lint
    Lint --> Test
    Test --> Build
    Build -->|Success| Start
```

Sources: [scripts/dev.sh:2-2](), [pyproject.toml:45-45](), [scripts/build.sh:3-3]()

## Testing

Testing is handled by `pytest` with configuration defined in `pyproject.toml` [pyproject.toml:57-61]().

| Component | Tool | Configuration |
|-----------|------|---------------|
| Test Runner | `pytest` | `testpaths = ["tests"]` [pyproject.toml:58-58]() |
| Coverage | `pytest-cov` | `--cov=minimax_mcp` [pyproject.toml:60-60]() |
| Linter | `ruff` | Version >= 0.3.0 [pyproject.toml:45-45]() |

For more information on writing and running tests, see [Testing](#6.3).

Sources: [pyproject.toml:57-61]()

## Build and Release Process

The server is packaged using `setuptools` as the build backend [pyproject.toml:55-55](). The build and deployment process is automated via scripts:

### Building
The `scripts/build.sh` script cleans previous build artifacts and runs `uv build` [scripts/build.sh:2-3]().
```bash
./scripts/build.sh
```

### Deployment
The `scripts/deploy.sh` script handles uploading the package to PyPI or TestPyPI using `twine` [scripts/deploy.sh:15-18]().
```bash
./scripts/deploy.sh test  # Deploy to TestPyPI
./scripts/deploy.sh prod  # Deploy to PyPI
```

Sources: [scripts/build.sh:1-3](), [scripts/deploy.sh:1-22](), [pyproject.toml:53-55]()

## Code Entity Mapping

The following diagram bridges the high-level development tasks to the specific files and configurations that drive them.

```mermaid
graph TD
    subgraph "Project Configuration"
        PyProj["pyproject.toml"]
        Setup["setup.py"]
    end

    subgraph "Execution & Development"
        Main["minimax_mcp.server:main"]
        DevScript["scripts/dev.sh"]
        TestScript["scripts/test.sh"]
    end

    subgraph "Distribution"
        BuildScript["scripts/build.sh"]
        DeployScript["scripts/deploy.sh"]
        DistDir["dist/ (.whl, .tar.gz)"]
    end

    PyProj -- "defines script" --> Main
    PyProj -- "configures" --> TestScript
    DevScript -- "runs" --> Main
    BuildScript -- "outputs to" --> DistDir
    DeployScript -- "uploads" --> DistDir
```

Sources: [pyproject.toml:39-40](), [scripts/dev.sh:2-2](), [scripts/build.sh:2-3](), [scripts/deploy.sh:16-18]()

## Package Architecture

The relationship between runtime dependencies and development tools is managed within `pyproject.toml`.

```mermaid
graph LR
    subgraph "minimax-mcp package"
        direction TB
        Core["minimax_mcp/"]
        Deps["Dependencies"]
    end

    subgraph "Development Tools"
        Ruff["ruff"]
        Pytest["pytest"]
        FastMCP["fastmcp"]
    end

    Deps --- "httpx"
    Deps --- "fastapi"
    Deps --- "pydantic"
    
    Ruff -.-> Core
    Pytest -.-> Core
    FastMCP -.-> Core
```

Sources: [pyproject.toml:25-37](), [pyproject.toml:43-51]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minimax_mcp/__init__.py](minimax_mcp/__init__.py)
- [minimax_mcp/__main__.py](minimax_mcp/__main__.py)
- [pyproject.toml](pyproject.toml)
- [scripts/dev.sh](scripts/dev.sh)
- [scripts/setup.sh](scripts/setup.sh)
- [setup.py](setup.py)

</details>



This page explains the organization of the MiniMax MCP codebase, including the key files, modules, and their relationships. It provides developers with a roadmap for navigating and understanding the project components.

## Directory Organization

The MiniMax MCP project follows a standard Python package structure with clear separation of concerns. It utilizes `pyproject.toml` for modern dependency management and `uv` for environment handling.

```mermaid
graph TD
    subgraph "Repository_Root"
        pyproject["pyproject.toml"]
        setup_py["setup.py"]
        readme["README.md"]
        package["minimax_mcp/"]
        scripts["scripts/"]
        tests["tests/"]
    end
    
    subgraph "minimax_mcp_Package"
        init["__init__.py"]
        main_py["__main__.py"]
        server["server.py"]
        client["client.py"]
        const["const.py"]
        exceptions["exceptions.py"]
        utils["utils.py"]
    end

    subgraph "Automation_Scripts"
        dev_sh["dev.sh"]
        setup_sh["setup.sh"]
        test_sh["test.sh"]
    end
    
    package --> init
    package --> main_py
    package --> server
    package --> client
    package --> const
    package --> exceptions
    package --> utils
    scripts --> dev_sh
    scripts --> setup_sh
    scripts --> test_sh
```

Sources: [minimax_mcp/__init__.py:1-4](), [pyproject.toml:1-61](), [setup.py:1-7](), [scripts/setup.sh:1-32]()

## Module Relationships

The following diagram shows how the different modules in the MiniMax MCP project depend on and interact with each other. The `server.py` acts as the orchestration layer, utilizing `client.py` for external API communication and `utils.py` for filesystem/media operations.

```mermaid
graph TD
    subgraph "Entry_Points"
        CLI["minimax-mcp (project.scripts)"]
        Main["__main__.py"]
    end

    subgraph "API_Interface_Layer"
        server["server.py\n(FastMCP Server)"]
    end
    
    subgraph "API_Client_Layer"
        client["client.py\n(MinimaxAPIClient)"]
    end
    
    subgraph "Support_Modules"
        const["const.py\n(Constants)"]
        exceptions["exceptions.py\n(Error Types)"]
        utils["utils.py\n(Helper Functions)"]
    end
    
    CLI --> server
    Main --> server
    server --> client
    server --> const
    server --> exceptions
    server --> utils
    
    client --> exceptions
    utils --> const
    utils --> exceptions
```

Sources: [pyproject.toml:39-40](), [minimax_mcp/__main__.py:33-64](), [minimax_mcp/server.py:43-44]()

## Core Components

### Server Module (`server.py`)

The server module is the core of the MCP implementation. It initializes a `FastMCP` instance and registers tools using the `@mcp.tool` decorator.

*   **FastMCP Instance**: Created at the module level to manage the MCP lifecycle [minimax_mcp/server.py:43]().
*   **Tool Definitions**: Functions like `text_to_audio`, `voice_clone`, and `generate_video` are decorated to be exposed to clients [minimax_mcp/server.py:47-488]().
*   **Main Entry**: The `main()` function calls `mcp.run()` to start the transport (stdio by default) [minimax_mcp/server.py:491-494]().

### API Client Module (`client.py`)

The `MinimaxAPIClient` encapsulates the logic for interacting with MiniMax's REST APIs.

*   **Authentication**: Handles Bearer tokens and the `MM-API-Source` header [minimax_mcp/client.py:25-50]().
*   **Request Handling**: Implements `_make_request` using `httpx` for synchronous execution, providing `get()` and `post()` wrappers [minimax_mcp/client.py:25-95]().

### Configuration & Entry Points

The project uses `__main__.py` to provide a configuration generation utility, specifically for Claude Desktop.

*   **Config Generation**: `generate_config()` creates the JSON structure required for MCP server registration, including the `uvx` command and environment variables [minimax_mcp/__main__.py:33-64]().
*   **Path Discovery**: `get_claude_config_path()` detects the platform-specific configuration directory for Claude Desktop [minimax_mcp/__main__.py:11-26]().

## Helper Scripts

The `scripts/` directory contains shell scripts to streamline development workflows:

| Script | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `setup.sh` | Environment Initialization | Uses `uv venv` and `uv pip install -e ".[dev]"` to set up a development environment [scripts/setup.sh:10-27](). |
| `dev.sh` | Hot-reloading Server | Uses `fastmcp dev` to run the server with auto-reload and required dependencies [scripts/dev.sh:1-2](). |

Sources: [scripts/setup.sh:1-32](), [scripts/dev.sh:1-2]()

## Package Configuration (`pyproject.toml`)

The `pyproject.toml` file is the source of truth for the project's build system and dependencies.

*   **Dependencies**: Includes `mcp[cli]`, `fastapi`, `uvicorn`, and media processing libraries like `sounddevice` and `soundfile` [pyproject.toml:25-37]().
*   **Dev Dependencies**: Defines a `dev` extra containing `pytest`, `ruff`, and `pre-commit` [pyproject.toml:42-51]().
*   **Build System**: Uses `setuptools.build_meta` as the backend [pyproject.toml:53-55]().
*   **Entry Point**: Maps the `minimax-mcp` command to `minimax_mcp.server:main` [pyproject.toml:39-40]().

## Project Versioning

The project version is synchronized across the package metadata and the runtime code.

*   **Runtime Version**: Accessible via `minimax_mcp.__version__` [minimax_mcp/__init__.py:3]().
*   **Build Version**: Defined in the `[project]` section of `pyproject.toml` [pyproject.toml:3]().

Current Version: `0.0.18`

Sources: [minimax_mcp/__init__.py:3](), [pyproject.toml:3]()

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



This page documents the error handling mechanisms in the MiniMax Model Context Protocol (MCP) Server. It covers the exception hierarchy, API error handling patterns, tool method error handling, and how errors are surfaced to MCP clients.

## Exception Hierarchy

The MiniMax MCP Server defines a custom exception hierarchy in `exceptions.py` to categorize different types of errors that may occur during operation.

```mermaid
classDiagram
    class Exception["Exception (Python Built-in)"]
    class MinimaxAPIError["MinimaxAPIError (Base Exception)"]
    class MinimaxAuthError["MinimaxAuthError (Auth Issues)"]
    class MinimaxRequestError["MinimaxRequestError (Client/API Issues)"]
    class MinimaxTimeoutError["MinimaxTimeoutError (Network Timeouts)"]
    class MinimaxValidationError["MinimaxValidationError (Validation Issues)"]
    class MinimaxMcpError["MinimaxMcpError (Internal MCP Issues)"]

    Exception <|-- MinimaxAPIError
    MinimaxAPIError <|-- MinimaxAuthError
    MinimaxAPIError <|-- MinimaxRequestError
    MinimaxAPIError <|-- MinimaxTimeoutError
    MinimaxAPIError <|-- MinimaxValidationError
    MinimaxAPIError <|-- MinimaxMcpError
```

The exception hierarchy consists of:

- `MinimaxAPIError`: Base exception for all MiniMax API errors. [[minimax_mcp/exceptions.py:3-5]]()
- `MinimaxAuthError`: Raised for authentication-related errors, such as an invalid API key. [[minimax_mcp/exceptions.py:7-9]]()
- `MinimaxRequestError`: Raised for general request errors, including invalid parameters or failed API-side operations. [[minimax_mcp/exceptions.py:11-13]]()
- `MinimaxTimeoutError`: Raised when requests to the MiniMax API time out. [[minimax_mcp/exceptions.py:15-17]]()
- `MinimaxValidationError`: Raised for input validation errors before reaching the API. [[minimax_mcp/exceptions.py:19-21]]()
- `MinimaxMcpError`: Raised for internal errors specific to the MCP server logic. [[minimax_mcp/exceptions.py:23-24]]()

Sources: [[minimax_mcp/exceptions.py:1-25]]()

## API Error Handling in MinimaxAPIClient

The `MinimaxAPIClient` class centralizes error handling for HTTP communication. It maps standard HTTP status codes and MiniMax-specific business logic status codes to the exception hierarchy.

```mermaid
flowchart TD
    subgraph ClientSpace ["MinimaxAPIClient Logic"]
        A["_make_request()"] --> B["session.request()"]
        B --> C{"HTTP Status 200?"}
        C -- "No" --> D["raise_for_status() -> MinimaxRequestError"]
        C -- "Yes" --> E["Parse response.json()"]
        E --> F{"Check base_resp.status_code"}
    end

    subgraph StatusMapping ["Status Code Mapping"]
        F -- "0" --> G["Return Data (Success)"]
        F -- "1004" --> H["Raise MinimaxAuthError"]
        F -- "2038" --> I["Raise MinimaxRequestError (Real-name Req)"]
        F -- "Other" --> J["Raise MinimaxRequestError"]
    end

    D -.-> K["Catch in Tool Method"]
    H -.-> K
    I -.-> K
    J -.-> K
```

The API error handling flow in `_make_request` follows these steps:
1. **HTTP Check**: Uses `response.raise_for_status()` to catch non-200 responses. [[minimax_mcp/client.py:60-60]]()
2. **Business Logic Check**: Inspects the `base_resp` object within the JSON payload. [[minimax_mcp/client.py:65-66]]()
3. **Specific Mapping**:
    - **1004**: Maps to `MinimaxAuthError`, prompting the user to check their API key. [[minimax_mcp/client.py:68-72]]()
    - **2038**: Maps to `MinimaxRequestError`, indicating a need for real-name verification on the platform. [[minimax_mcp/client.py:73-77]]()
    - **Default**: Any other non-zero code raises a generic `MinimaxRequestError`. [[minimax_mcp/client.py:79-82]]()
4. **Traceability**: All exceptions include the `Trace-Id` from the response headers to assist in debugging. [[minimax_mcp/client.py:71-81]]()

Sources: [[minimax_mcp/client.py:25-87]]()

## Tool Method Error Handling

Tool methods in `server.py` wrap API calls and file I/O in `try...except` blocks to prevent server crashes and provide graceful feedback to the MCP client as `TextContent`.

### Error Flow in Tools

```mermaid
sequenceDiagram
    participant MCP as "MCP Client (Claude/Cursor)"
    participant Tool as "Tool (server.py)"
    participant Client as "MinimaxAPIClient (client.py)"
    
    MCP->>Tool: Call tool_name(args)
    Tool->>Tool: Validate Inputs
    Note over Tool: If invalid, return TextContent(Error)
    
    Tool->>Client: post(endpoint, json)
    Client->>Client: _make_request()
    
    alt API Success
        Client-->>Tool: Dict[Data]
        Tool-->>MCP: TextContent("Success: ...")
    else API/Auth Error
        Client-->>Tool: Raise MinimaxAPIError
        Tool-->>MCP: TextContent("Failed to ...: {error}")
    end
```

### Implementation Patterns

| Pattern | Implementation Detail | Source |
| :--- | :--- | :--- |
| **Input Validation** | Manual checks at the start of the tool (e.g., checking if `text` is provided). | [[minimax_mcp/server.py:90-91]]() |
| **API Error Catching** | Catching `MinimaxAPIError` and returning its string representation. | [[minimax_mcp/server.py:140-144]]() |
| **I/O Error Catching** | Handling file system issues or network timeouts during complex tasks. | [[minimax_mcp/server.py:402-406]]() |
| **Catch-all Blocks** | Using `Exception` blocks for unexpected failures in high-complexity tools like video generation. | [[minimax_mcp/server.py:407-411]]() |

### Example: Text-to-Audio Error Handling
In `text_to_audio`, the server validates the input, attempts the API call, and handles potential hex-to-bytes conversion errors or API failures:
```python
try:
    response_data = api_client.post("/v1/t2a_v2", json=payload)
    # ... processing logic ...
except MinimaxAPIError as e:
    return TextContent(
        type="text",
        text=f"Failed to generate audio: {str(e)}"
    )
```
Sources: [[minimax_mcp/server.py:113-144]]()

## Error Response Format

When a tool encounters an error, it does not propagate the exception to the MCP transport layer. Instead, it returns an `mcp.types.TextContent` object. This allows the LLM (client) to see the error as a string and potentially correct its input or inform the user.

**Success Response:**
`TextContent(type="text", text="Success. File saved as: ...")` [[minimax_mcp/server.py:135-138]]()

**Error Response:**
`TextContent(type="text", text="Failed to generate audio: API Error: 1004-...")` [[minimax_mcp/server.py:140-144]]()

Sources: [[minimax_mcp/server.py:135-144]](), [[minimax_mcp/client.py:68-82]]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [scripts/test.sh](scripts/test.sh)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



The MiniMax MCP server utilizes a testing infrastructure built on `pytest` to ensure the reliability of its API client, resource management utilities, and tool implementations. The suite includes automated unit tests, coverage reporting, and helper scripts for local development and validation.

## Test Infrastructure

The testing environment is configured via `pyproject.toml` and supported by utility scripts to streamline execution.

### Pytest Configuration
The project defines its test behavior in the `[tool.pytest.ini_options]` section of `pyproject.toml`.

| Option | Value | Description |
| :--- | :--- | :--- |
| `testpaths` | `["tests"]` | Specifies the directory containing test files [pyproject.toml:58](). |
| `python_files` | `["test_*.py"]` | Pattern for discovering test modules [pyproject.toml:59](). |
| `addopts` | `-v --cov=minimax_mcp --cov-report=term-missing` | Enables verbose output and terminal coverage reporting for the `minimax_mcp` package [pyproject.toml:60](). |

### Test Runner Script
Developers use `scripts/test.sh` to execute the test suite with various flags. This script wraps the `python -m pytest` command [scripts/test.sh:32]().

**Supported Flags:**
* `--no-coverage`: Disables coverage reporting [scripts/test.sh:11-14]().
* `--verbose` or `-v`: Enables verbose output [scripts/test.sh:15-18]().
* `--fail-fast` or `-f`: Stops execution after the first failure using the `-x` pytest flag [scripts/test.sh:19-22]().

**Sources:** [pyproject.toml:57-61](), [scripts/test.sh:1-48]()

---

## Test Components and Data Flow

The testing architecture separates shared fixtures from specific unit tests to maintain modularity.

### Global Fixtures (`conftest.py`)
Common resources required across multiple test modules are defined as `pytest` fixtures in `tests/conftest.py`.

* `temp_dir`: Provides a clean `pathlib.Path` pointing to a temporary directory for file system operations [tests/conftest.py:6-9]().
* `sample_audio_file`: Creates a dummy `.mp3` file within the temporary directory [tests/conftest.py:13-16]().
* `sample_video_file`: Creates a dummy `.mp4` file within the temporary directory [tests/conftest.py:19-23]().

### Utility Testing (`test_utils.py`)
This module validates the core file-handling logic used by the MCP tools.

* **File Writeability**: `test_is_file_writeable` ensures the system correctly identifies valid output destinations [tests/test_utils.py:14-19]().
* **Output Path Construction**: `test_make_output_path` verifies the logic for resolving absolute, relative, and default (Desktop) paths [tests/test_utils.py:30-60]().
* **Fuzzy Matching**: `test_find_similar_filenames` and `test_try_find_similar_files` validate the search logic for existing assets [tests/test_utils.py:63-93]().

### Test Logic Flow: File Utility Validation

The following diagram illustrates how `test_utils.py` interacts with the system utilities and the temporary filesystem provided by `conftest.py`.

**Test Data Flow: File Utilities**
```mermaid
graph TD
    subgraph "Test Space"
        A["test_process_input_file"]
        B["test_make_output_file"]
        C["temp_dir (Fixture)"]
    end

    subgraph "Code Entity Space (minimax_mcp/utils.py)"
        D["process_input_file()"]
        E["build_output_file()"]
        F["MinimaxMcpError"]
    end

    C -->|"Provides Path"| A
    A -->|"Calls with valid path"| D
    D -->|"Returns"| PathObject["pathlib.Path"]
    
    A -->|"Calls with missing path"| D
    D -.->|"Raises"| F
    
    B -->|"Requests filename"| E
    E -->|"Returns formatted name"| G["'test_hello...mp3'"]
```
**Sources:** [tests/conftest.py:1-24](), [tests/test_utils.py:1-108]()

---

## Development Workflow

### Dependency Management
Testing dependencies are defined under the `dev` optional-dependencies group in `pyproject.toml`. These include `pytest`, `pytest-cov`, and `fastmcp` for server testing [pyproject.toml:43-51]().

### Running the Dev Server
While unit tests cover logic, the `scripts/dev.sh` script (referenced in documentation) is typically used to run the server in a local environment for manual integration testing with MCP clients.

### Code-to-System Mapping
This diagram maps the testing infrastructure to the package structure.

**System-to-Code Mapping**
```mermaid
graph LR
    subgraph "Testing Infrastructure"
        Runner["scripts/test.sh"]
        Config["pyproject.toml"]
        Fixtures["tests/conftest.py"]
    end

    subgraph "Logic Under Test"
        Utils["minimax_mcp/utils.py"]
        Client["minimax_mcp/client.py"]
    end

    Runner -->|"Executes"| Config
    Config -->|"Directs to"| Fixtures
    Fixtures -->|"Supports"| UtilsTests["tests/test_utils.py"]
    UtilsTests -->|"Imports"| Utils
```

**Sources:** [pyproject.toml:43-51](), [scripts/test.sh:32-48](), [tests/test_utils.py:4-12]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [minimax_mcp/client.py](minimax_mcp/client.py)
- [minimax_mcp/const.py](minimax_mcp/const.py)
- [minimax_mcp/exceptions.py](minimax_mcp/exceptions.py)
- [minimax_mcp/server.py](minimax_mcp/server.py)
- [minimax_mcp/utils.py](minimax_mcp/utils.py)

</details>



This page defines codebase-specific terms, jargon, and domain concepts used within the MiniMax MCP Server. It serves as a reference for onboarding engineers to understand the mapping between high-level features and their technical implementations.

## Core Concepts

### Model Context Protocol (MCP)
A standard protocol that allows AI models (like Claude) to interact with external tools and data sources. This project implements an MCP server using the `FastMCP` framework [minimax_mcp/server.py:45-45]().

### Resource Mode
A configuration setting that determines how generated assets (audio, video, images) are delivered to the client.
*   **`url` (Default)**: The server returns a remote URL hosted by MiniMax [minimax_mcp/const.py:28-28]().
*   **`local`**: The server downloads the asset and saves it to the local file system [minimax_mcp/const.py:27-27]().

### Base Path
The root directory used for saving files when `RESOURCE_MODE` is set to `local`. It defaults to the user's Desktop if not specified via the `MINIMAX_MCP_BASE_PATH` environment variable [minimax_mcp/server.py:35-35]().

---

## Domain Terms

| Term | Definition | Implementation Pointer |
| :--- | :--- | :--- |
| **T2A** | Text-to-Audio. The process of converting text strings into speech assets. | `text_to_audio` [minimax_mcp/server.py:75-89]() |
| **T2V / I2V** | Text-to-Video and Image-to-Video generation. | `generate_video` [minimax_mcp/server.py:365-385]() |
| **Voice Cloning** | Creating a digital voice profile based on an uploaded sample audio file. | `voice_clone` [minimax_mcp/server.py:215-225]() |
| **Voice Design** | Generating a new voice profile based on a descriptive text prompt. | `voice_design` [minimax_mcp/server.py:280-287]() |
| **Trace-Id** | A unique identifier returned in MiniMax API headers used for debugging and tracking requests. | `MinimaxAPIClient._make_request` [minimax_mcp/client.py:71-81]() |

**Sources:** [minimax_mcp/server.py:35-89](), [minimax_mcp/const.py:27-28](), [minimax_mcp/client.py:71-81]()

---

## Technical Mapping Diagrams

### Request Flow: Natural Language to API Execution
This diagram shows how a user's natural language request in an MCP client (like Claude Desktop) triggers specific classes and methods in the codebase.

**User Request to Code Execution**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["'Generate a video of a cat'"]
    end

    subgraph "MCP Server (Code Entity Space)"
        FastMCP["FastMCP Instance (server.py)"]
        ToolDec["@mcp.tool: generate_video"]
        Client["MinimaxAPIClient (client.py)"]
    end

    subgraph "MiniMax API Space"
        Endpoint["/v1/video_generation"]
    end

    UserReq -->|"MCP Protocol"| FastMCP
    FastMCP -->|"Dispatches to"| ToolDec
    ToolDec -->|"Calls post()"| Client
    Client -->|"_make_request()"| Endpoint
```
**Sources:** [minimax_mcp/server.py:45-49](), [minimax_mcp/server.py:365-408](), [minimax_mcp/client.py:25-44]()

### Resource Handling Logic
This diagram explains the decision logic for handling output data based on the `RESOURCE_MODE` configuration.

**Data Flow: API Response to Client Output**
```mermaid
graph TD
    subgraph "Response Processing"
        Resp["API JSON Response"]
        CheckMode{"RESOURCE_MODE?"}
    end

    subgraph "URL Mode"
        ReturnURL["Return TextContent(URL)"]
    end

    subgraph "Local Mode"
        BuildPath["build_output_path()"]
        BuildFile["build_output_file()"]
        Write["File.write()"]
        ReturnPath["Return TextContent(LocalPath)"]
    end

    Resp --> CheckMode
    CheckMode -- "url" --> ReturnURL
    CheckMode -- "local" --> BuildPath
    BuildPath --> BuildFile
    BuildFile --> Write
    Write --> ReturnPath
```
**Sources:** [minimax_mcp/server.py:111-138](), [minimax_mcp/utils.py:19-49](), [minimax_mcp/const.py:27-28]()

---

## Error Hierarchy

The server uses a structured exception hierarchy to map API failures to meaningful messages for the MCP client.

*   **`MinimaxAPIError`**: The base class for all API-related issues [minimax_mcp/exceptions.py:3-5]().
*   **`MinimaxAuthError`**: Triggered by API status code `1004` (Invalid API Key) [minimax_mcp/client.py:68-72]().
*   **`MinimaxRequestError`**: Triggered by general request failures or status code `2038` (Real-name verification required) [minimax_mcp/client.py:73-82]().
*   **`MinimaxMcpError`**: Used for local server-side errors, such as file system permission issues [minimax_mcp/utils.py:46-47]().

**Sources:** [minimax_mcp/exceptions.py:1-25](), [minimax_mcp/client.py:65-87](), [minimax_mcp/utils.py:46-47]()

---

## Key Utility Functions

| Function | File | Purpose |
| :--- | :--- | :--- |
| `build_output_path` | `utils.py` | Resolves the absolute path for saving files, handling `~` expansion and relative subdirectories [minimax_mcp/utils.py:28-49](). |
| `build_output_file` | `utils.py` | Generates a timestamped filename based on the tool name and a snippet of the input text [minimax_mcp/utils.py:19-25](). |
| `process_input_file` | `utils.py` | Validates that an input file (for cloning) exists and is a supported audio/video format [minimax_mcp/utils.py:118-140](). |
| `_make_request` | `client.py` | The central bottleneck for all HTTP communication, handling headers, session management, and status code mapping [minimax_mcp/client.py:25-87](). |

**Sources:** [minimax_mcp/utils.py:19-140](), [minimax_mcp/client.py:25-87]()