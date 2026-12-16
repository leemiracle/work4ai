# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



MiniMax MCP JS is a JavaScript/TypeScript implementation of the Model Context Protocol (MCP) that serves as a bridge between MCP clients (such as Claude Desktop and Cursor) and MiniMax AI services. It provides a standardized interface for accessing MiniMax's generative AI capabilities including text-to-speech, image generation, video generation, and voice cloning. This document offers a high-level overview of the system architecture, key features, and core components.

For detailed installation and configuration instructions, see [Getting Started](#2). For comprehensive documentation on system architecture, see [System Architecture](#3).

## System Architecture

MiniMax MCP JS acts as a middleware layer that translates requests from MCP clients into API calls to MiniMax's external services. The system follows a modular design with distinct layers for transport handling, configuration management, API communication, and resource management.

### High-Level Architecture

```mermaid
graph TD
    Client["MCP Client<br>(Claude/Cursor)"] -->|MCP Protocol| MiniMaxMCP["MiniMax MCP JS"]
    MiniMaxMCP -->|API Calls| MiniMaxAPI["MiniMax External API"]
    
    subgraph "MiniMax MCP JS System"
        Entry["startMiniMaxMCP()"] --> ServerSelector
        
        subgraph "Server Components"
            ServerSelector["Transport Selector"] -->|stdio| MCPServer["MCPServer"]
            ServerSelector -->|rest| MCPRestServer["MCPRestServer"]
            ServerSelector -->|sse| MCPSSEServer["MCPSSEServer"]
        end
        
        ConfigManager["ConfigManager"] --> MCPServer
        ConfigManager --> MCPRestServer
        ConfigManager --> MCPSSEServer
        
        subgraph "API Client Layer"
            BaseAPI["MiniMaxAPI"] 
            TTSAPI["TTSAPI"]
            ImageAPI["ImageAPI"]
            VideoAPI["VideoAPI"]
            VoiceAPI["VoiceAPI"]
            VoiceCloneAPI["VoiceCloneAPI"]
        end
        
        MCPServer --> MediaService
        MCPRestServer --> MediaService
        MCPSSEServer --> MediaService
        
        MediaService["MediaService"] --> TTSAPI
        MediaService --> ImageAPI
        MediaService --> VideoAPI
        MediaService --> VoiceAPI
        MediaService --> VoiceCloneAPI
    end
```

Sources: [README.md:67-70]()

The system is initialized through the `startMiniMaxMCP()` function, which creates the appropriate server based on the configured transport mode. Each server communicates with the MiniMax external API through specialized API client classes. The `ConfigManager` provides configuration to all components, gathering settings from multiple sources with a defined priority order.

## Key Features and Capabilities

MiniMax MCP JS provides access to several MiniMax AI capabilities through standardized tool interfaces:

| Tool | Function | Description |
|------|----------|-------------|
| `text_to_audio` | Text-to-Speech | Converts text to speech with various voice options and parameters |
| `text_to_image` | Image Generation | Creates images based on text prompts with customizable aspect ratios |
| `generate_video` | Video Generation | Produces videos from text prompts or starting images |
| `voice_clone` | Voice Cloning | Clones a voice from an audio file for TTS applications |
| `list_voices` | Voice Listing | Lists available voices for text-to-speech functionality |
| `play_audio` | Audio Playback | Plays audio files directly within supported clients |

Sources: [README.md:51-55](), [README.md:260-283](), [README.md:286-299](), [README.md:302-312](), [README.md:315-324]()

### Tools and API Integration

```mermaid
graph TD
    subgraph "MCP Clients"
        Claude["Claude Desktop"]
        Cursor["Cursor"]
        OtherClients["Other MCP Clients"]
    end
    
    Claude -->|Uses| Tools
    Cursor -->|Uses| Tools
    OtherClients -->|Uses| Tools
    
    subgraph "MiniMax MCP JS Tools"
        Tools["MCP Tools"]
        Tools --> TTS["text_to_audio"]
        Tools --> ListVoices["list_voices"]
        Tools --> T2I["text_to_image"]
        Tools --> T2V["generate_video"]
        Tools --> VoiceClone["voice_clone"]
    end
    
    TTS --> MediaService
    ListVoices --> MediaService
    T2I --> MediaService
    T2V --> MediaService
    VoiceClone --> MediaService
    
    subgraph "API Layer"
        MediaService["MediaService"]
        MediaService --> TTSAPI["TTSAPI"]
        MediaService --> ImageAPI["ImageAPI"]
        MediaService --> VideoAPI["VideoAPI"]
        MediaService --> VoiceAPI["VoiceAPI"]
        MediaService --> VoiceCloneAPI["VoiceCloneAPI"]
    end
    
    TTSAPI --> MiniMaxAPI
    ImageAPI --> MiniMaxAPI
    VideoAPI --> MiniMaxAPI
    VoiceAPI --> MiniMaxAPI
    VoiceCloneAPI --> MiniMaxAPI
    
    MiniMaxAPI["MiniMaxAPI"] -->|HTTP Requests| ExternalAPI["MiniMax External API"]
```

Sources: [README.md:81-116]()

Each tool in the MCP protocol is implemented using specialized API clients that communicate with the MiniMax external API through the base `MiniMaxAPI` client.

## Transport Modes

MiniMax MCP JS supports three different transport modes for communication with MCP clients:

| Feature | stdio (default) | REST | SSE |
|---------|----------------|------|-----|
| Environment | Local only | Local or cloud deployment | Local or cloud deployment |
| Communication | Via `standard I/O` | Via `HTTP requests` | Via `server-sent events` |
| Use Cases | Local MCP client integration | API services, cross-language calls | Applications requiring server push |
| Input Restrictions | Supports `local files` or `URL` resources | When deployed in cloud, `URL` input recommended | When deployed in cloud, `URL` input recommended |

Sources: [README.md:130-140]()

### Communication Flow by Transport Mode

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "MiniMax MCP JS"
    participant API as "MiniMax External API"
    
    alt stdio Mode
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

Sources: [README.md:130-140]()

## Configuration System

MiniMax MCP JS provides a flexible configuration system with multiple methods to set options, allowing for different deployment scenarios from local development to cloud-based multi-tenant environments.

### Configuration Sources and Priority

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        RequestParams["Request Parameters<br>(meta.auth)"]
        APIConfig["API Configuration<br>(startMiniMaxMCP)"]
        CLIArgs["Command Line<br>Arguments"]
        EnvVars["Environment<br>Variables"]
        ConfigFile["Configuration<br>File"]
        Defaults["Default<br>Values"]
    end
    
    RequestParams -->|"Highest Priority"| ConfigManager
    APIConfig -->|"High Priority"| ConfigManager
    CLIArgs -->|"Medium Priority"| ConfigManager
    EnvVars -->|"Medium Priority"| ConfigManager
    ConfigFile -->|"Low Priority"| ConfigManager
    Defaults -->|"Lowest Priority"| ConfigManager
    
    ConfigManager -->|"Provides Config To"| ServerComponents
    ConfigManager -->|"Provides Config To"| APIClients
    
    subgraph "Server Components"
        ServerComponents["MCPServer<br>MCPRestServer<br>MCPSSEServer"]
    end
    
    subgraph "API Clients" 
        APIClients["MiniMaxAPI<br>TTSAPI<br>ImageAPI<br>VideoAPI<br>VoiceAPI<br>VoiceCloneAPI"]
    end
```

Sources: [README.md:142-224]()

### Key Configuration Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `apiKey` | MiniMax API Key | None (Required) |
| `apiHost` | MiniMax API Host | Global Host - https://api.minimaxi.chat, Mainland Host - https://api.minimax.chat |
| `basePath` | Base path for output files | User's desktop |
| `resourceMode` | Resource handling mode, 'url' or 'local' | url |

Sources: [README.md:225-237]()

## Resource Management

MiniMax MCP JS supports two modes for handling generated resources (audio, images, videos):

1. **URL Mode (`RESOURCE_MODE_URL`)**: Returns direct URLs to the generated resources
2. **Local Mode (`RESOURCE_MODE_LOCAL`)**: Downloads resources to the local file system and returns file paths

```mermaid
flowchart LR
    Client["MCP Client"] -->|"Request"| Server["MiniMax MCP JS"]
    Server -->|"API Call"| MiniMaxAPI["MiniMax External API"]
    MiniMaxAPI -->|"Response with URLs"| Server
    
    Server -->|"Check Mode"| ResourceMode{"Resource Mode?"}
    
    ResourceMode -->|"URL"| URLMode["Return URLs directly"]
    ResourceMode -->|"Local"| LocalMode["Download to File System"]
    
    URLMode --> Client
    LocalMode --> FileUtils["File Utilities"]
    FileUtils --> BuildPath["buildOutputPath()"]
    FileUtils --> BuildFile["buildOutputFile()"]
    FileUtils --> ProcessInput["processInputFile()"]
    FileUtils --> Client
```

Sources: [README.md:207-212]()

The resource mode can be configured through any of the configuration methods described in the Configuration System section. URL mode is the default and is required for cloud deployments, while local mode is convenient for desktop applications that need to work with local files.

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



This page provides an overview of the core features and capabilities of the MiniMax MCP JS library. MiniMax MCP JS is a JavaScript/TypeScript implementation of the Model Context Protocol (MCP) that enables access to MiniMax's advanced AI capabilities through standardized interfaces.

For installation instructions, see [Getting Started](#2).

## Overview of MiniMax MCP JS

MiniMax MCP JS serves as a bridge between MCP-compatible clients (such as Claude AI and Cursor) and MiniMax's external API services. It implements the [Model Context Protocol](https://github.com/anthropics/model-context-protocol) specification, enabling AI assistants to access multimodal capabilities like text-to-speech, image generation, video generation, and voice cloning.

```mermaid
flowchart TD
    subgraph "MCP Clients"
        Claude["Claude Desktop"]
        Cursor["Cursor"]
        OtherClients["Other MCP Clients"]
    end
    
    subgraph "MiniMax MCP JS"
        Server["MCP Server"]
        ConfigSystem["Configuration System"]
        Tools["MCP Tools"]
        APILayer["API Layer"]
    end
    
    subgraph "MiniMax Services"
        TTS["Text-to-Speech"]
        Image["Image Generation"]
        Video["Video Generation"]
        Voice["Voice Cloning"]
    end
    
    Claude --> Server
    Cursor --> Server
    OtherClients --> Server
    
    Server --> Tools
    ConfigSystem --> Server
    Tools --> APILayer
    APILayer --> TTS
    APILayer --> Image
    APILayer --> Video
    APILayer --> Voice
```

Sources: [README.md:7-7](), [README.md:67-67]()

## Core Capabilities

MiniMax MCP JS provides access to the following primary AI capabilities:

### Text-to-Speech (TTS)

The library provides advanced text-to-speech conversion with control over voice selection, speech parameters (speed, volume, pitch), emotions, and audio format specifications. The TTS capability supports various models with different quality levels and performance characteristics.

### Image Generation

Generate high-quality images from text prompts with control over aspect ratio, number of images, and optimization parameters. The image generation API also supports character reference images to maintain consistency in generated outputs.

### Video Generation

Create videos from text prompts or images with various model options, including director models that provide greater control over the generation process. The video generation system supports different input types including text-to-video, image-to-video, and scene-to-video.

### Voice Cloning

Clone voices from audio samples and use the cloned voices for text-to-speech generation, allowing for personalized voice outputs.

```mermaid
flowchart TD
    subgraph "Tools"
        TTS["text_to_audio"]
        T2I["text_to_image"]
        T2V["generate_video"]
        VC["voice_clone"]
    end
    
    subgraph "API Clients"
        TTSAPI["TTSAPI"]
        ImageAPI["ImageAPI"]
        VideoAPI["VideoAPI"]
        VoiceCloneAPI["VoiceCloneAPI"]
    end
    
    subgraph "Base API Layer"
        BaseAPI["MiniMaxAPI"]
    end
    
    TTS --> TTSAPI
    T2I --> ImageAPI
    T2V --> VideoAPI
    VC --> VoiceCloneAPI
    
    TTSAPI --> BaseAPI
    ImageAPI --> BaseAPI
    VideoAPI --> BaseAPI
    VoiceCloneAPI --> BaseAPI
    
    BaseAPI -->|"HTTP Requests"| ExternalAPI["MiniMax External API"]
```

Sources: [README.md:51-55](), [README.md:259-325]()

## Available Tools

The library exposes the following tools that can be used by MCP clients:

| Tool Name | Purpose | Key Parameters |
|-----------|---------|----------------|
| `text_to_audio` | Convert text to speech | `text`, `model`, `voiceId`, `speed`, `vol`, `pitch`, `emotion` |
| `text_to_image` | Generate images from text prompts | `prompt`, `model`, `aspectRatio`, `n`, `promptOptimizer` |
| `generate_video` | Create videos from text or images | `prompt`, `model`, `firstFrameImage` |
| `voice_clone` | Clone a voice from audio | `audioFile`, `voiceId`, `text` |

Each tool connects to a specific API service and provides a standardized interface for MCP clients to access these capabilities.

Sources: [README.md:259-325](), [README.zh-CN.md:259-325]()

## Transport Modes

MiniMax MCP JS supports three different transport modes, allowing for flexible deployment in various environments:

```mermaid
flowchart LR
    subgraph "Transport Modes"
        STDIO["MCPServer\n(STDIO Mode)"]
        REST["MCPRestServer\n(REST Mode)"]
        SSE["MCPSSEServer\n(SSE Mode)"]
    end
    
    Client["MCP Client"] --> STDIO
    Client --> REST
    Client --> SSE
    
    STDIO -->|"Standard I/O"| API["MiniMax API"]
    REST -->|"HTTP Requests"| API
    SSE -->|"Server-Sent Events"| API
```

| Feature | STDIO (default) | REST | SSE |
|---------|----------------|------|-----|
| Environment | Local only | Local or cloud deployment | Local or cloud deployment |
| Communication | Via standard I/O | Via HTTP requests | Via server-sent events |
| Use Cases | Local MCP client integration | API services, cross-language calls | Applications requiring server push |
| Input Restrictions | Supports local files or URL resources | When deployed in cloud, URL input recommended | When deployed in cloud, URL input recommended |

The transport mode selection is handled automatically by the system based on configuration and environment, making it easy to integrate with different clients and deployment scenarios.

Sources: [README.md:130-140](), [README.zh-CN.md:130-140]()

## Resource Management

MiniMax MCP JS supports two resource modes for handling generated media:

```mermaid
flowchart TD
    subgraph "Resource Modes"
        URLMode["URL Mode\n(RESOURCE_MODE_URL)"]
        LocalMode["LOCAL Mode\n(RESOURCE_MODE_LOCAL)"]
    end
    
    Client["MCP Client"] -->|"Request"| Server["MiniMax MCP Server"]
    Server -->|"API Call"| API["MiniMax API"]
    API -->|"Response with URLs"| Server
    
    Server -->|"Check Mode"| Decision{"Resource Mode?"}
    Decision -->|"URL"| URLMode
    Decision -->|"Local"| LocalMode
    
    URLMode -->|"Return Direct URLs"| Client
    LocalMode -->|"Download Resources"| FileSystem["File System"]
    FileSystem -->|"Return Local Paths"| Client
```

| Resource Mode | Behavior | Use Case |
|---------------|----------|----------|
| URL Mode (default) | Returns direct URLs to generated resources | Cloud deployments, web applications |
| Local Mode | Downloads resources to local file system | Desktop applications, local development |

The resource mode can be configured through environment variables, command-line arguments, or API configuration parameters, providing flexibility for different usage scenarios.

Sources: [README.md:210-211](), [README.zh-CN.md:209-210]()

## Configuration System

MiniMax MCP JS features a sophisticated configuration system that supports multiple configuration sources with a clear priority hierarchy:

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        RequestParams["Request Parameters\n(meta.auth)"]
        APIConfig["API Configuration\n(startMiniMaxMCP)"]
        CLIArgs["Command Line Arguments"]
        EnvVars["Environment Variables"]
        ConfigFile["Configuration File"]
        Defaults["Default Values"]
    end
    
    RequestParams -->|"Highest Priority"| ConfigManager["ConfigManager"]
    APIConfig -->|"High Priority"| ConfigManager
    CLIArgs -->|"Medium Priority"| ConfigManager
    EnvVars -->|"Medium Priority"| ConfigManager
    ConfigFile -->|"Low Priority"| ConfigManager
    Defaults -->|"Lowest Priority"| ConfigManager
    
    ConfigManager --> Server["MCP Server\n(stdio, REST, SSE)"]
    ConfigManager --> APIClients["API Clients\n(TTS, Image, Video, Voice)"]
```

The configuration system prioritizes sources in the following order (from highest to lowest):

1. Request-level configuration (via `meta.auth` in each API request)
2. API configuration via the `startMiniMaxMCP` function
3. Command line arguments
4. Environment variables
5. Configuration files
6. Default values

This flexible configuration approach allows for both global system settings and per-request customization, making it suitable for both single-user environments and multi-tenant deployments.

| Configuration Parameter | Description | Default Value |
|------------------------|-------------|---------------|
| `apiKey` | MiniMax API Key | None (Required) |
| `apiHost` | MiniMax API Host | Region-specific default |
| `basePath` | Base path for output files | User's desktop |
| `resourceMode` | Resource handling mode ('url' or 'local') | 'url' |

Sources: [README.md:141-237](), [README.zh-CN.md:140-236]()

## MCP Platform Compatibility

MiniMax MCP JS is designed to be compatible with MCP platforms and clients, including:

- Claude Desktop - AI assistant with MCP support
- Cursor - Code editor with AI features and MCP support
- ModelScope - AI model platform with MCP compatibility
- Other MCP-compatible platforms and clients

The library implements the MCP specification, enabling standardized communication between AI assistants and external tools. This compatibility makes it easy to integrate MiniMax's capabilities into existing AI assistant workflows.

Sources: [README.md:81-116](), [README.zh-CN.md:80-115]()

## Region Support

MiniMax MCP JS supports both global and China mainland regions, with different API endpoints for each:

| Region | API Host | Notes |
|--------|----------|-------|
| Global | `https://api.minimaxi.chat` | Note the extra "i" in domain |
| China Mainland | `https://api.minimax.chat` | Standard domain |

The API key needs to match the host address, as different keys are used for different regions. This ensures proper authentication and routing to the appropriate regional services.

Sources: [README.md:74-78](), [README.zh-CN.md:73-78]()

---

# Page: Getting Started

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)

</details>



This document describes how to install and set up the MiniMax MCP JS library, which enables integration with MiniMax AI services through the Model Context Protocol (MCP). For configuration after installation, see [Configuration](#2.2).

## Prerequisites

Before installing MiniMax MCP JS, ensure your system meets the following requirements:

| Requirement | Minimum Version | Notes |
|-------------|-----------------|-------|
| Node.js     | 20.0.0 or later | Required for running JavaScript/TypeScript applications |
| pnpm        | 8.0.0 or later  | Recommended package manager |
| npm         | 10.0.0 or later | Alternative package manager |

Sources: [package.json:56-59]()

## Installation Methods

MiniMax MCP JS can be installed using different methods depending on your use case.

```mermaid
flowchart TD
    Start["Start Installation"] --> CheckPrereq{"Check Prerequisites"}
    CheckPrereq -->|"Missing"| InstallPrereq["Install Node.js ≥20.0.0<br>Install pnpm ≥8.0.0"]
    InstallPrereq --> SelectMethod
    CheckPrereq -->|"Satisfied"| SelectMethod{"Select Installation<br>Method"}
    
    SelectMethod -->|"For projects"| LocalInstall["Local Project Installation"]
    SelectMethod -->|"For CLI usage"| GlobalInstall["Global CLI Installation"]
    SelectMethod -->|"For development"| DevInstall["Development Installation"]
    
    LocalInstall --> InstallPnpm["pnpm add minimax-mcp-js"]
    LocalInstall --> InstallNpm["npm install minimax-mcp-js"]
    
    GlobalInstall --> GlobalPnpm["pnpm install -g minimax-mcp-js"]
    GlobalInstall --> GlobalNpm["npm install -g minimax-mcp-js"]
    
    DevInstall --> Clone["git clone https://github.com/MiniMax-AI/MiniMax-MCP-JS.git"]
    Clone --> InstallDeps["pnpm install"]
    InstallDeps --> Build["pnpm run build"]
    Build --> Link["npm link"]
    
    InstallPnpm --> Verify["Verify Installation"]
    InstallNpm --> Verify
    GlobalPnpm --> Verify
    GlobalNpm --> Verify
    Link --> Verify
```

Sources: [README.md:58-63](), [README.md:182-187](), [README.md:326-337]()

### Local Project Installation

To install MiniMax MCP JS as a dependency in your project:

```bash
# Using pnpm (recommended)
pnpm add minimax-mcp-js

# Using npm
npm install minimax-mcp-js
```

This will add MiniMax MCP JS to your project's dependencies in package.json.

Sources: [README.md:58-63]()

### Global CLI Installation

For command-line usage, you can install MiniMax MCP JS globally:

```bash
# Using pnpm (recommended)
pnpm install -g minimax-mcp-js

# Using npm
npm install -g minimax-mcp-js
```

This makes the `minimax-mcp-js` command available system-wide.

Sources: [README.md:182-187]()

### Development Installation

If you want to contribute to or modify MiniMax MCP JS:

```bash
# Clone the repository
git clone https://github.com/MiniMax-AI/MiniMax-MCP-JS.git
cd MiniMax-MCP-JS

# Install dependencies
pnpm install

# Build the project
pnpm run build

# Link for local development
npm link
```

This sets up the project for development and creates a symbolic link so you can test your changes.

Sources: [README.md:326-337](), [README.md:117-124]()

## Verifying Installation

After installation, you can verify that MiniMax MCP JS is properly installed.

### For Global Installation

```bash
# Check the version
minimax-mcp-js --version
```

### For Local Installation in a Project

Add a simple script to your project to test the installation:

```javascript
// test.js
import { startMiniMaxMCP } from 'minimax-mcp-js';

console.log('MiniMax MCP JS is installed correctly');
```

Run the script with:

```bash
node test.js
```

## Package Contents

When installed, MiniMax MCP JS includes the following components:

```mermaid
flowchart LR
    root["minimax-mcp-js"] --> build["build/"]
    root --> docs["Documentation Files"]
    
    build --> index["index.js<br>Entry Point"]
    build --> api["API Clients"]
    build --> server["MCP Servers"]
    build --> utils["Utilities"]
    
    docs --> readme["README.md"]
    docs --> readmeCN["README.zh-CN.md"]
    
    index --> startMiniMaxMCP["startMiniMaxMCP()<br>Main Function"]
```

Sources: [package.json:60-64]()

The package includes:
- Compiled JavaScript code in the `build` directory
- Documentation in English and Chinese
- A binary executable for CLI usage

## Integration with MCP Clients

After installation, MiniMax MCP JS can be integrated with MCP-compatible clients like Claude Desktop or Cursor.

```mermaid
flowchart TD
    subgraph "Installation"
        localInstall["Local Installation<br>pnpm add minimax-mcp-js"]
        globalInstall["Global Installation<br>pnpm install -g minimax-mcp-js"]
    end
    
    subgraph "MCP Clients"
        claude["Claude Desktop"]
        cursor["Cursor"]
        otherClients["Other MCP Clients"]
    end
    
    localInstall --> npx["npx minimax-mcp-js"]
    globalInstall --> cmd["minimax-mcp-js command"]
    
    npx --> claudeConfig["Claude Desktop<br>Config"]
    cmd --> claudeConfig
    
    npx --> cursorConfig["Cursor Config"]
    cmd --> cursorConfig
    
    claudeConfig --> claude
    cursorConfig --> cursor
```

Sources: [README.md:81-114]()

For detailed information about configuring MCP clients after installation, see [Configuration](#2.2) and [Integration with MCP Clients](#6).

## Troubleshooting Installation

Common installation issues and their solutions:

| Issue | Solution |
|-------|----------|
| Node.js version too old | Update Node.js to version 20.0.0 or later |
| Permission errors | Use `sudo` for global installations on Linux/macOS or run as administrator on Windows |
| Package not found | Ensure npm/pnpm registry is accessible and not being blocked by firewalls |
| "No tools found" in Cursor | Update Cursor to the latest version (see [README.md:113]()) |

Sources: [README.md:113-114](), [package.json:56-59]()

## Next Steps

After successfully installing MiniMax MCP JS:

1. Set up your API key and configure the library (see [Configuration](#2.2))
2. Integrate with MCP clients like Claude Desktop or Cursor (see [Integration with MCP Clients](#6))
3. Start exploring the available tools and features (see [Basic Usage Examples](#2.3))

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [src/config/ConfigManager.ts](src/config/ConfigManager.ts)
- [src/const/index.ts](src/const/index.ts)

</details>



This page details the configuration system used in MiniMax MCP JS. The library provides a flexible, multi-layered configuration approach that allows settings to be defined at various levels, from global defaults to per-request parameters. For information about initial installation, see [Installation](#2.1), and for usage examples, see [Basic Usage Examples](#2.3).

## Configuration Overview

MiniMax MCP JS supports multiple configuration methods that can be used independently or in combination. The system follows a priority hierarchy, where more specific settings override more general ones.

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        RequestParams["Request Parameters<br>(meta.auth)"]
        APIConfig["API Configuration<br>(startMiniMaxMCP)"]
        CLIArgs["Command Line<br>Arguments"]
        EnvVars["Environment<br>Variables"]
        ConfigFile["Configuration<br>File"]
        Defaults["Default<br>Values"]
    end
    
    RequestParams -->|"Highest Priority (1)"| ConfigManager
    APIConfig -->|"High Priority (2)"| ConfigManager
    CLIArgs -->|"Medium Priority (3)"| ConfigManager
    EnvVars -->|"Medium Priority (4)"| ConfigManager
    ConfigFile -->|"Low Priority (5)"| ConfigManager
    Defaults -->|"Lowest Priority (6)"| ConfigManager
    
    ConfigManager["ConfigManager<br>getConfig()"] -->|"Provides Config To"| Components
    
    subgraph "Components"
        Servers["Server Components<br>(MCPServer, MCPRestServer, MCPSSEServer)"]
        APIClients["API Clients<br>(MiniMaxAPI, TTSAPI, etc.)"]
    end
```

Sources: [src/config/ConfigManager.ts:19-27](), [README.md:141-224]()

## Configuration Parameters

The following parameters can be configured:

| Parameter | Description | Default Value | Environment Variable |
|-----------|-------------|---------------|---------------------|
| `apiKey` | MiniMax API Key | None (Required) | `MINIMAX_API_KEY` |
| `apiHost` | MiniMax API Host | `https://api.minimax.chat` | `MINIMAX_API_HOST` |
| `basePath` | Base path for output files | User's desktop | `MINIMAX_MCP_BASE_PATH` |
| `resourceMode` | Resource handling mode: 'url' or 'local' | 'url' | `MINIMAX_RESOURCE_MODE` |
| `server.port` | Server port (for REST and SSE modes) | 9593 | `MINIMAX_SERVER_PORT` |
| `server.endpoint` | Server endpoint (for REST and SSE modes) | '/rest' | `MINIMAX_SERVER_ENDPOINT` |
| `server.mode` | Transport mode: 'stdio', 'rest', or 'sse' | 'stdio' | `MINIMAX_TRANSPORT_MODE` |

Sources: [src/const/index.ts:1-39](), [README.md:227-234]()

## Configuration Methods

### 1. Request Parameter Configuration (Highest Priority)

For platform hosting environments (like ModelScope or other MCP platforms), you can provide independent configuration for each request via the `meta.auth` object:

```javascript
{
  "params": {
    "meta": {
      "auth": {
        "api_key": "your_api_key_here",
        "api_host": "https://api.minimax.chat",
        "base_path": "/path/to/output",
        "resource_mode": "url"
      }
    }
  }
}
```

This method is particularly useful for multi-tenant environments where different API keys might be needed for different requests.

Sources: [src/config/ConfigManager.ts:258-324](), [README.md:145-162]()

### 2. API Configuration

When using MiniMax MCP JS as a module in other projects, you can pass configuration through the `startMiniMaxMCP` function:

```javascript
import { startMiniMaxMCP } from 'minimax-mcp-js';

await startMiniMaxMCP({
  apiKey: 'your_api_key_here',
  apiHost: 'https://api.minimax.chat',
  basePath: '/path/to/output',
  resourceMode: 'url'
});
```

Sources: [README.md:166-179]()

### 3. Command Line Arguments

When used as a CLI tool, you can provide configuration via command line arguments:

```bash
minimax-mcp-js --api-key your_api_key_here --api-host https://api.minimax.chat --base-path /path/to/output --resource-mode url
```

The CLI parser supports both kebab-case (e.g., `--api-key`) and camelCase (e.g., `--apiKey`) formats.

Sources: [src/config/ConfigManager.ts:78-162](), [README.md:182-193]()

### 4. Environment Variables

The most basic configuration method is through environment variables:

```bash
# MiniMax API Key (required)
MINIMAX_API_KEY=your_api_key_here

# Base path for output files (optional)
MINIMAX_MCP_BASE_PATH=~/Desktop

# MiniMax API Host (optional)
MINIMAX_API_HOST=https://api.minimax.chat

# Resource mode (optional)
MINIMAX_RESOURCE_MODE=url

# Transport mode (optional)
MINIMAX_TRANSPORT_MODE=stdio

# Server port and endpoint (for REST and SSE modes)
MINIMAX_SERVER_PORT=9593
MINIMAX_SERVER_ENDPOINT=/rest
```

Sources: [src/config/ConfigManager.ts:172-211](), [README.md:196-212](), [.env.example:1-16]()

### 5. Configuration File

You can also use a configuration file. The system looks for `example.minimax-config.json` in the current directory and in the process working directory:

```json
{
  "apiKey": "your_api_key_here",
  "apiHost": "https://api.minimax.chat",
  "basePath": "/path/to/output",
  "resourceMode": "url",
  "server": {
    "port": 9593,
    "endpoint": "/rest",
    "mode": "stdio"
  }
}
```

Sources: [src/config/ConfigManager.ts:213-256]()

## Configuration Implementation Details

The configuration system is implemented through the `ConfigManager` class which handles the loading, merging, and prioritization of configuration sources.

```mermaid
classDiagram
    class "ConfigManager" {
        +static getConfig(requestConfig, defaultConfig): Config
        -static parseCliArgs(): Record~string, string~
        -static findCliArg(name): string|undefined
        -static applyCliArgs(config): void
        -static isValidTransportMode(mode): boolean
        -static applyEnvVars(config): void
        -static applyConfigFile(config): void
        -static mergeConfig(target, source): void
        +static extractConfigFromMetaAuth(metaAuth): Partial~Config~|undefined
    }
    
    class "Config" {
        +apiKey: string
        +apiHost: string
        +basePath: string
        +resourceMode: string
        +server?: {
            port: number
            endpoint: string
            mode: TransportMode
        }
    }
    
    "ConfigManager" ..> "Config" : creates/manages
```

When the `getConfig` method is called:

1. It creates a base configuration with default values
2. It applies configuration from a config file (if available)
3. It applies configuration from environment variables
4. It applies configuration from command line arguments
5. It applies any request-specific configuration 

This ensures that more specific configurations override more general ones, while also providing sensible defaults.

Sources: [src/config/ConfigManager.ts:1-326]()

## Transport and Resource Modes

The configuration system allows you to specify two key behavioral modes:

### Transport Modes

Transport modes define how the MCP server communicates with clients:

| Mode | Description | Use Case |
|------|-------------|----------|
| `stdio` (default) | Communication via standard I/O streams | Local MCP client integration |
| `rest` | Communication via HTTP requests | API services, cross-language calls |
| `sse` | Communication via server-sent events | Applications requiring server push |

### Resource Modes

Resource modes define how generated media files are handled:

```mermaid
flowchart LR
    Client["MCP Client"] -->|"Request"| Server["MiniMax MCP JS"]
    Server -->|"API Call"| MiniMaxAPI["MiniMax External API"]
    MiniMaxAPI -->|"Response with URLs"| Server
    
    Server -->|"Check Mode"| ResourceMode{"resourceMode?"}
    
    ResourceMode -->|"url"| URLMode["Return URLs directly<br>(RESOURCE_MODE_URL)"]
    ResourceMode -->|"local"| LocalMode["Download to filesystem<br>(RESOURCE_MODE_LOCAL)"]
    
    URLMode -->|"URLs"| Client
    LocalMode -->|"Local file paths"| Client
```

- `url` (default): Returns URLs directly to the client
- `local`: Downloads resources, saves them to the file system, and returns file paths

Sources: [README.md:130-140](), [src/const/index.ts:11-14]()

## Special Considerations

### API Key and Host Pairing

⚠️ **Important**: The API key must match the host address. Different hosts are used for global and mainland China versions:

- Global Host: `https://api.minimaxi.chat` (note the extra "i")
- Mainland China Host: `https://api.minimax.chat`

Using an API key with the wrong host will result in an "Invalid API key" error.

Sources: [README.md:73-78](), [README.md:235-238]()

### Multi-Tenant Usage

The request-level configuration system via `meta.auth` is particularly useful for multi-tenant environments, where each request might need different API keys or configurations. This enables a single MiniMax MCP JS server to handle requests for multiple tenants.

Sources: [README.md:145-162]()

## Example Configurations

### Basic Configuration with Environment Variables

```bash
# .env file
MINIMAX_API_KEY=your_api_key_here
MINIMAX_API_HOST=https://api.minimaxi.chat
MINIMAX_MCP_BASE_PATH=~/Desktop
MINIMAX_RESOURCE_MODE=local
```

### Claude Desktop Integration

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
        "MINIMAX_API_KEY": "your_api_key_here",
        "MINIMAX_MCP_BASE_PATH": "/User/username/Desktop",
        "MINIMAX_RESOURCE_MODE": "local"
      }
    }
  }
}
```

Sources: [README.md:87-106]()

## Configuration Flow

This diagram illustrates how configuration is processed and utilized within the system:

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "MiniMax MCP JS Server"
    participant ConfigManager as "ConfigManager"
    participant API as "MiniMax External API"
    
    Client->>Server: Request with meta.auth
    Server->>ConfigManager: Extract config from meta.auth
    ConfigManager->>ConfigManager: Load config from CLI args
    ConfigManager->>ConfigManager: Load config from env vars
    ConfigManager->>ConfigManager: Load config from file
    ConfigManager->>ConfigManager: Apply default values
    ConfigManager->>Server: Return merged config
    Server->>API: Make API call with config
    API->>Server: Response
    Server->>Client: Process response according to resourceMode
```

Sources: [src/config/ConfigManager.ts:34-76]()

---

# Page: Basic Usage Examples

# Basic Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/index.ts](src/index.ts)

</details>



This page provides straightforward examples of how to use the MiniMax MCP JS library across different integration scenarios. For detailed configuration options, refer to [Configuration](#2.2). For specifics on individual tools and their parameters, see the [Tools Reference](#5) section.

## Overview of Usage Methods

MiniMax MCP JS can be used in three primary ways:

1. As an MCP server integrated with MCP clients (Claude Desktop, Cursor)
2. Programmatically imported into JavaScript/TypeScript applications
3. As a command-line tool

```mermaid
flowchart TD
    subgraph "Usage Methods"
        MCPClient["MCP Client Integration"]
        ProgrammaticAPI["Programmatic API"]
        CLI["Command Line Interface"]
    end
    
    MCPClient -->|"Uses"| Server["startMiniMaxMCP()"]
    ProgrammaticAPI -->|"Calls"| Server
    CLI -->|"Executes"| Server
    
    Server -->|"Communicates with"| API["MiniMax External API"]
    
    subgraph "Features"
        TTS["Text-to-Speech"]
        Image["Image Generation"]  
        Video["Video Generation"]
        Voice["Voice Cloning"]
    end
    
    API --> TTS
    API --> Image
    API --> Video
    API --> Voice
```

Sources: [src/index.ts:19-47](), [README.md:66-116]()

## MCP Client Integration

The most common usage is to integrate with MCP clients like Claude Desktop or Cursor. This allows AI assistants to use MiniMax's capabilities directly.

### Claude Desktop Example

```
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
        "MINIMAX_MCP_BASE_PATH": "/path/to/output/directory",
        "MINIMAX_RESOURCE_MODE": "local"
      }
    }
  }
}
```

This configuration should be added to Claude's `claude_desktop_config.json` file (accessible via Claude > Settings > Developer > Edit Config).

Sources: [README.md:85-107]()

### Cursor Example

Add a new global MCP server in Cursor with the same configuration as above (Cursor → Preferences → Cursor Settings → MCP → Add new global MCP Server).

Sources: [README.md:109-113]()

## Programmatic Usage

Import and use the library in your JavaScript/TypeScript applications:

```mermaid
sequenceDiagram
    participant App as "Your Application"
    participant MCP as "startMiniMaxMCP()"
    participant Server as "MCPServer/MCPRestServer/MCPSSEServer"
    participant API as "MiniMax API"
    
    App->>MCP: "Call with configuration"
    MCP->>MCP: "Process configuration"
    MCP->>Server: "Create appropriate server"
    Server->>Server: "Start server"
    App->>Server: "Send requests"
    Server->>API: "Forward to MiniMax API"
    API->>Server: "Return results"
    Server->>App: "Return results"
```

### Basic Example

```javascript
import { startMiniMaxMCP } from 'minimax-mcp-js';

// Start the MCP server with custom configuration
await startMiniMaxMCP({
  apiKey: 'your_api_key_here',
  apiHost: 'https://api.minimaxi.chat',
  basePath: '/path/to/output',
  resourceMode: 'url',
  server: {
    mode: 'stdio' // or 'rest' or 'sse'
  }
});
```

This starts the MiniMax MCP server with the specified configuration. The `startMiniMaxMCP` function will select the appropriate transport mode based on the configuration.

Sources: [src/index.ts:19-47](), [README.md:170-178]()

## Command-Line Usage

You can also use MiniMax MCP JS as a command-line tool:

```bash
minimax-mcp-js --mode stdio --port 3000
```

Available command-line options:

| Option | Alias | Description | Default |
|--------|-------|-------------|---------|
| --mode | -m | Transport mode (stdio, rest, sse) | stdio |
| --port | -p | Port for REST server (only in rest mode) | 3000 |

Configuration settings like API key can be provided through environment variables or other configuration methods as described in [Configuration](#2.2).

Sources: [src/index.ts:71-100](), [README.md:182-193]()

## Transport Modes

MiniMax MCP JS supports three transport modes, each suitable for different use cases:

```mermaid
flowchart TD
    subgraph "Transport Modes"
        STDIO["STDIO Mode<br>(Default)"]
        REST["REST Mode"]
        SSE["SSE Mode"]
    end
    
    STDIO -->|"Standard I/O"| LocalClient["Local MCP Clients"]
    REST -->|"HTTP"| WebClients["Web Clients"]
    REST -->|"HTTP"| MicroServices["Microservices"]
    SSE -->|"Server-Sent Events"| PushClients["Push Notification Clients"]
    
    subgraph "Server Components"
        STDIOServer["MCPServer"]
        RESTServer["MCPRestServer"]
        SSEServer["MCPSSEServer"]
    end
    
    STDIO --- STDIOServer
    REST --- RESTServer
    SSE --- SSEServer
```

| Mode | Communication | Environment | Use Cases |
|------|---------------|------------|-----------|
| stdio (default) | Standard I/O | Local only | Local MCP client integration |
| REST | HTTP requests | Local or cloud | API services, cross-language calls |
| SSE | Server-sent events | Local or cloud | Applications requiring server push |

Sources: [README.md:130-140](), [src/index.ts:31-42]()

## Feature Examples

### Text-to-Speech Example

When using with an MCP client, you can use the `text_to_audio` tool:

```
Tool: text_to_audio
Parameters:
  text: "Hello, this is a test of the text to speech functionality."
  model: "speech-02-hd"
  voiceId: "male-qn-qingse"
  speed: 1.0
  emotion: "happy"
```

When using programmatically:

```javascript
import { TTSAPI } from 'minimax-mcp-js';

const ttsApi = new TTSAPI({
  apiKey: 'your_api_key_here',
  apiHost: 'https://api.minimaxi.chat'
});

const result = await ttsApi.textToSpeech({
  text: "Hello, this is a test of the text to speech functionality.",
  model: "speech-02-hd",
  voice_id: "male-qn-qingse",
  speed: 1.0,
  emotion: "happy"
});

console.log(result.url); // Audio file URL
```

Sources: [README.md:259-284](), [src/index.ts:104]()

### Image Generation Example

When using with an MCP client:

```
Tool: text_to_image
Parameters:
  prompt: "A beautiful mountain landscape with a lake at sunset"
  model: "image-01"
  aspectRatio: "16:9"
  n: 1
```

When using programmatically:

```javascript
import { ImageAPI } from 'minimax-mcp-js';

const imageApi = new ImageAPI({
  apiKey: 'your_api_key_here',
  apiHost: 'https://api.minimaxi.chat'
});

const result = await imageApi.textToImage({
  prompt: "A beautiful mountain landscape with a lake at sunset",
  model: "image-01",
  aspect_ratio: "16:9",
  n: 1
});

console.log(result.images[0].url); // Image URL
```

Sources: [README.md:285-300](), [src/index.ts:105]()

### Video Generation Example

When using with an MCP client:

```
Tool: generate_video
Parameters:
  prompt: "A timelapse of clouds moving over mountains"
  model: "T2V-01"
```

When using programmatically:

```javascript
import { VideoAPI } from 'minimax-mcp-js';

const videoApi = new VideoAPI({
  apiKey: 'your_api_key_here',
  apiHost: 'https://api.minimaxi.chat'
});

const result = await videoApi.generateVideo({
  prompt: "A timelapse of clouds moving over mountains",
  model: "T2V-01"
});

console.log(result.url); // Video URL
```

Sources: [README.md:301-313](), [src/index.ts:106]()

### Voice Cloning Example

When using with an MCP client:

```
Tool: voice_clone
Parameters:
  audioFile: "/path/to/sample.mp3"
  voiceId: "my-custom-voice"
  text: "This is a test of my cloned voice"
```

When using programmatically:

```javascript
import { VoiceCloneAPI } from 'minimax-mcp-js';

const voiceCloneApi = new VoiceCloneAPI({
  apiKey: 'your_api_key_here',
  apiHost: 'https://api.minimaxi.chat'
});

const result = await voiceCloneApi.cloneVoice({
  audio_file: "/path/to/sample.mp3",
  voice_id: "my-custom-voice",
  text: "This is a test of my cloned voice"
});

console.log(result.voice_id); // Cloned voice ID
console.log(result.demo_url); // Demo audio URL
```

Sources: [README.md:314-325](), [src/index.ts:107]()

## Resource Modes

MiniMax MCP JS supports two resource handling modes:

```mermaid
flowchart TD
    subgraph "Resource Handling"
        URLMode["URL Mode<br>(Default)"]
        LocalMode["Local Mode"]
    end
    
    Request["Tool Request"] --> Server["MCPServer"]
    Server --> MiniMaxAPI["MiniMax API"]
    MiniMaxAPI --> Response["API Response<br>(with URLs)"]
    Response --> Mode{"Resource Mode?"}
    
    Mode -->|"url"| URLMode
    Mode -->|"local"| LocalMode
    
    URLMode -->|"Return Direct URLs"| Client["MCP Client"]
    LocalMode -->|"Download Files"| FileSystem["File System"]
    FileSystem -->|"Return File Paths"| Client
```

| Mode | Behavior | Use Case |
|------|----------|----------|
| url (default) | Returns direct URLs to resources | Cloud deployments, web applications |
| local | Downloads resources to local filesystem | Desktop applications, offline use |

You can set the resource mode via configuration options as described in [Configuration](#2.2).

Sources: [README.md:211-212](), [README.md:234]()

## Common Integration Patterns

```mermaid
flowchart TB
    subgraph "Applications"
        Claude["Claude Desktop"]
        Cursor["Cursor Editor"]
        Custom["Custom Applications"]
    end
    
    subgraph "MiniMax MCP JS"
        Start["startMiniMaxMCP()"]
        Start --> Config["ConfigManager"]
        Config --> Server["MCPServer<br>MCPRestServer<br>MCPSSEServer"]
        Server --> Services["MediaService"]
        Services --> APIs["TTSAPI<br>ImageAPI<br>VideoAPI<br>VoiceAPI<br>VoiceCloneAPI"]
    end
    
    Claude -->|"STDIO"| Start
    Cursor -->|"STDIO"| Start
    Custom -->|"STDIO/REST/SSE"| Start
    
    APIs -->|"HTTP API Calls"| MiniMaxAPI["MiniMax External API"]
```

The diagram above illustrates common integration patterns for MiniMax MCP JS, showing how different applications connect to the library and how the library manages configuration, services, and API communication.

Sources: [src/index.ts:19-47](), [README.md:66-116]()

This page provides basic usage examples to get started with MiniMax MCP JS. For more detailed documentation on specific tools and their parameters, refer to the [Tools Reference](#5) section.

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/index.ts](src/index.ts)
- [src/mcp-rest-server.ts](src/mcp-rest-server.ts)
- [src/mcp-server.ts](src/mcp-server.ts)
- [src/mcp-sse-server.ts](src/mcp-sse-server.ts)

</details>



This document provides a comprehensive overview of the MiniMax MCP JS system architecture, detailing how the various components interact to provide integration between MCP clients and MiniMax's AI capabilities. For detailed information about specific configuration options, see [Configuration System](#3.1), and for information about the different transport modes, see [Transport Modes](#3.2).

## Core Architecture Overview

The MiniMax MCP JS system serves as a bridge between Model Context Protocol (MCP) clients (such as Claude Desktop or Cursor) and MiniMax's external API services. It implements the MCP protocol to provide seamless integration with various AI capabilities including text-to-speech, image generation, video generation, and voice cloning.

### System Components Diagram

```mermaid
graph TD
    Client["MCP Client<br>(Claude/Cursor)"] -->|"MCP Protocol"| MiniMaxMCP["MiniMax MCP JS"]
    MiniMaxMCP -->|"API Calls"| MiniMaxAPI["MiniMax External API"]
    
    subgraph "MiniMax MCP JS System"
        Entry["startMiniMaxMCP()"] --> ServerSelector["Transport Selector"]
        
        subgraph "Server Components"
            ServerSelector -->|"stdio"| MCPServer["MCPServer"]
            ServerSelector -->|"rest"| MCPRestServer["MCPRestServer"]
            ServerSelector -->|"sse"| MCPSSEServer["MCPSSEServer"]
        end
        
        ConfigManager["ConfigManager"] --> MCPServer
        ConfigManager --> MCPRestServer
        ConfigManager --> MCPSSEServer
        
        subgraph "API Client Layer"
            BaseAPI["MiniMaxAPI"] 
            TTSAPI["TTSAPI"]
            ImageAPI["ImageAPI"]
            VideoAPI["VideoAPI"]
            VoiceAPI["VoiceAPI"]
            VoiceCloneAPI["VoiceCloneAPI"]
        end
        
        MCPServer --> BaseAPI
        MCPRestServer --> MediaService["MediaService"]
        MCPSSEServer --> BaseAPI
        
        MediaService --> TTSAPI
        MediaService --> ImageAPI
        MediaService --> VideoAPI
        MediaService --> VoiceAPI
        MediaService --> VoiceCloneAPI
        
        TTSAPI --> BaseAPI
        ImageAPI --> BaseAPI
        VideoAPI --> BaseAPI
        VoiceAPI --> BaseAPI
        VoiceCloneAPI --> BaseAPI
    end
```

Sources: [src/index.ts:19-47](), [src/mcp-server.ts:46-86](), [src/mcp-rest-server.ts:34-74](), [src/mcp-sse-server.ts:67-104]()

## Entry Point

The system's main entry point is the `startMiniMaxMCP()` function, which initializes the appropriate server based on the configured transport mode. This function can be called programmatically with custom configuration or run via the command line interface.

### Entry Point Flow Diagram

```mermaid
flowchart TD
    Start([Start]) --> ConfigLoad["ConfigManager.getConfig()"]
    ConfigLoad --> ModeCheck{"Transport Mode?"}
    ModeCheck -->|"TRANSPORT_MODE_REST"| RestServer["new MCPRestServer().start()"]
    ModeCheck -->|"TRANSPORT_MODE_SSE"| SSEServer["new MCPSSEServer().start()"]
    ModeCheck -->|"TRANSPORT_MODE_STDIO"| StdioServer["new MCPServer().start()"]
```

Sources: [src/index.ts:19-47]()

The entry point function performs these key operations:
1. Obtains configuration using `ConfigManager.getConfig()`
2. Determines the transport mode from configuration (`stdio`, `rest`, or `sse`)
3. Instantiates and starts the appropriate server implementation

## Server Component Architecture

The system implements three distinct server types, each handling a different transport mode. All server implementations share a common structure but with transport-specific adaptations.

### Server Components Diagram

```mermaid
classDiagram
    class MCPServer {
        -server: McpServer
        -config: Config
        -api: MiniMaxAPI
        -ttsApi, imageApi, videoApi, etc.
        +constructor(customConfig?: Partial~Config~)
        +start(): Promise~void~
        +updateConfig(newConfig: Partial~Config~): void
        +registerTools(): void
        -registerTextToAudioTool()
        -registerTextToImageTool()
        -registerGenerateVideoTool()
        -registerVoiceCloneTool()
        -registerImageToVideoTool()
    }
    
    class MCPRestServer {
        -server: Server
        -mcpServer: McpServer
        -config: Config
        -api: MiniMaxAPI
        -mediaService: MediaService
        -transport: RestServerTransport | null
        +constructor(customConfig?: Partial~Config~)
        +start(): Promise~void~
        +updateConfig(newConfig: Partial~Config~): void
        +getRequestConfig(request: any): Config
        -registerToolHandlers()
        -registerResourceHandlers()
        -registerPromptHandlers()
        -handleTextToAudio()
        -handleTextToImage()
        -handleGenerateVideo()
        -handleVoiceClone()
        -handleImageToVideo()
    }
    
    class MCPSSEServer {
        -server: any
        -mcpServer: McpServer
        -connections: Map~string, ConnectionInfo~
        -config: Config
        -api: MiniMaxAPI
        -ttsApi, imageApi, videoApi, etc.
        +constructor(customConfig?: Partial~Config~)
        +start(): Promise~void~
        +updateConfig(newConfig: Partial~Config~): void
        -registerTools()
        -handleClientMessage()
        -closeConnection(sessionId: string)
        -closeAllConnections()
    }

    MCPServer --|> AbstractServer: Conceptual
    MCPRestServer --|> AbstractServer: Conceptual
    MCPSSEServer --|> AbstractServer: Conceptual
```

Sources: [src/mcp-server.ts:46-86](), [src/mcp-rest-server.ts:34-74](), [src/mcp-sse-server.ts:67-104]()

### Common Server Functionality

Despite their different transport mechanisms, all server implementations provide:

1. **Tool Registration**: Each server registers MCP tools like `text_to_audio`, `text_to_image`, `generate_video`, etc.
2. **Configuration Management**: All servers use `ConfigManager` to handle configuration
3. **API Client Integration**: Servers create and use appropriate API clients to communicate with MiniMax services
4. **Request Processing**: Each server implements mechanisms to process incoming requests

### Transport-Specific Implementations

Each server type has unique characteristics:

| Server Type | Transport | Primary Use Case | Implementation Class |
|-------------|-----------|------------------|----------------------|
| STDIO Server | Standard input/output streams | Command-line integration | `MCPServer` |
| REST Server | HTTP REST endpoints | Web-based integration | `MCPRestServer` |
| SSE Server | Server-Sent Events | Real-time updates | `MCPSSEServer` |

Sources: [src/mcp-server.ts:46-683](), [src/mcp-rest-server.ts:34-652](), [src/mcp-sse-server.ts:67-944]()

## Communication Flow

The flow of communication differs depending on the transport mode being used. The following sequence diagram illustrates these differences:

### Communication Flow Diagram

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "MiniMax MCP JS Server"
    participant API as "MiniMax External API"
    
    alt STDIO Mode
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

Sources: [src/mcp-server.ts:611-666](), [src/mcp-rest-server.ts:577-599](), [src/mcp-sse-server.ts:631-775]()

## API Layer Architecture

The API layer consists of a base API client (`MiniMaxAPI`) and specialized clients for different MiniMax services.

### API Layer Diagram

```mermaid
classDiagram
    class MiniMaxAPI {
        -config: Config
        +makeRequest(endpoint, method, data)
        +get(endpoint)
        +post(endpoint, data)
    }
    
    class TTSAPI {
        -api: MiniMaxAPI
        +generateSpeech(params: TTSRequest): Promise~string~
    }
    
    class ImageAPI {
        -api: MiniMaxAPI
        +generateImage(params: ImageGenerationRequest): Promise~string[]~
    }
    
    class VideoAPI {
        -api: MiniMaxAPI
        +generateVideo(params: VideoGenerationRequest): Promise~string~
    }
    
    class VoiceAPI {
        -api: MiniMaxAPI
        +listVoices(params: ListVoicesRequest): Promise~ListVoicesResponse~
    }
    
    class VoiceCloneAPI {
        -api: MiniMaxAPI
        +cloneVoice(params: VoiceCloneRequest): Promise~string~
    }
    
    class MediaService {
        -api: MiniMaxAPI
        -ttsApi: TTSAPI
        -imageApi: ImageAPI
        -videoApi: VideoAPI
        -voiceApi: VoiceAPI
        -voiceCloneApi: VoiceCloneAPI
        +generateSpeech(params)
        +generateImage(params)
        +generateVideo(params)
        +listVoices(params)
        +cloneVoice(params)
    }
    
    MiniMaxAPI <-- TTSAPI
    MiniMaxAPI <-- ImageAPI
    MiniMaxAPI <-- VideoAPI
    MiniMaxAPI <-- VoiceAPI
    MiniMaxAPI <-- VoiceCloneAPI
    
    MediaService --> TTSAPI
    MediaService --> ImageAPI
    MediaService --> VideoAPI
    MediaService --> VoiceAPI
    MediaService --> VoiceCloneAPI
```

Sources: [src/mcp-rest-server.ts:22-23](), [src/mcp-server.ts:8-13](), [src/mcp-sse-server.ts:37-42]()

The API layer organization follows these principles:

1. **Base API Client**: The `MiniMaxAPI` class handles authentication, HTTP requests, and response parsing
2. **Specialized API Clients**: Each service has a dedicated client class (TTSAPI, ImageAPI, etc.)
3. **Media Service**: In the REST transport mode, a `MediaService` class coordinates between different API clients
4. **Configuration Injection**: All API clients receive configuration through constructor injection

## Tool Registration System

MCP tools are registered with the server to expose MiniMax capabilities to clients. The tool registration process differs slightly between transport modes.

### Tool Registration Diagram

```mermaid
graph TD
    subgraph "MCP Clients"
        Claude["Claude Desktop"]
        Cursor["Cursor"]
        OtherClients["Other MCP Clients"]
    end
    
    subgraph "MiniMax MCP JS Tools"
        Tools["MCP Tools"] --> TTS["text_to_audio"]
        Tools --> ListVoices["list_voices"]
        Tools --> PlayAudio["play_audio"]
        Tools --> T2I["text_to_image"]
        Tools --> T2V["generate_video"]
        Tools --> VoiceClone["voice_clone"]
        Tools --> I2V["image_to_video"]
    end
    
    Claude -->|"Uses"| Tools
    Cursor -->|"Uses"| Tools
    OtherClients -->|"Uses"| Tools
    
    TTS --> TTSAPI
    ListVoices --> VoiceAPI
    T2I --> ImageAPI
    T2V --> VideoAPI
    VoiceClone --> VoiceCloneAPI
    I2V --> VideoAPI
    
    subgraph "API Layer"
        TTSAPI["TTSAPI"]
        ImageAPI["ImageAPI"]
        VideoAPI["VideoAPI"]
        VoiceAPI["VoiceAPI"]
        VoiceCloneAPI["VoiceCloneAPI"]
    end
    
    TTSAPI --> MiniMaxAPI
    ImageAPI --> MiniMaxAPI
    VideoAPI --> MiniMaxAPI
    VoiceAPI --> MiniMaxAPI
    VoiceCloneAPI --> MiniMaxAPI
    
    MiniMaxAPI["MiniMaxAPI"] -->|"HTTP Requests"| ExternalAPI["MiniMax External API"]
```

Sources: [src/mcp-server.ts:100-108](), [src/mcp-rest-server.ts:196-338](), [src/mcp-sse-server.ts:155-163]()

### Tool Registration Methods

- **STDIO & SSE Modes**: Tools are registered using the `mcpServer.tool()` method with schemas and handlers
- **REST Mode**: Tools are registered using the `server.setRequestHandler()` method with request schemas and handlers

The system registers the following tools:
1. `text_to_audio`: Converts text to speech
2. `list_voices`: Lists available voices
3. `play_audio`: Plays audio files
4. `text_to_image`: Generates images from text prompts
5. `generate_video`: Generates videos from text prompts
6. `voice_clone`: Clones voices from audio samples
7. `image_to_video`: Generates videos from images and text prompts

## Resource Handling System

The system supports two modes for resource handling: URL mode and Local mode.

### Resource Handling Diagram

```mermaid
flowchart LR
    subgraph "Resource Mode"
        URL["RESOURCE_MODE_URL"]
        Local["RESOURCE_MODE_LOCAL"]
    end
    
    Client["MCP Client"] -->|"Request"| Server["MiniMax MCP JS"]
    Server -->|"API Call"| MiniMaxAPI["MiniMax External API"]
    MiniMaxAPI -->|"Response with URLs"| Server
    
    Server -->|"Check Mode"| ResourceMode{"Resource Mode?"}
    
    ResourceMode -->|"URL"| URL
    ResourceMode -->|"Local"| Local
    
    URL -->|"Return URLs directly"| Client
    
    Local -->|"Download to"| FileSystem["File System"]
    FileSystem -->|"Return file paths"| Client
    
    subgraph "File Utilities"
        FileUtils["File Utilities"]
        FileUtils --> BuildPath["buildOutputPath()"]
        FileUtils --> BuildFile["buildOutputFile()"]
        FileUtils --> ProcessInput["processInputFile()"]
    end
    
    Local -->|"Uses"| FileUtils
```

Sources: [src/mcp-server.ts:191-224](), [src/mcp-rest-server.ts:362-372](), [src/mcp-sse-server.ts:246-279]()

### Resource Mode Comparison

| Feature | URL Mode | Local Mode |
|---------|----------|------------|
| **Resource Location** | Remote server | Local file system |
| **Return Value** | URLs to resources | File paths |
| **Client Responsibility** | Download resources | Use local files directly |
| **Persistence** | Temporary (URL may expire) | Permanent (until deleted) |
| **Network Usage** | Lower (URLs only) | Higher (downloads files) |

## Configuration and Environment Integration

The system integrates with its environment through a flexible configuration system that pulls settings from multiple sources.

### Configuration System Diagram

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        RequestParams["Request Parameters<br>(meta.auth)"]
        APIConfig["API Configuration<br>(startMiniMaxMCP)"]
        CLIArgs["Command Line<br>Arguments"]
        EnvVars["Environment<br>Variables"]
        ConfigFile["Configuration<br>File"]
        Defaults["Default<br>Values"]
    end
    
    RequestParams -->|"Highest Priority"| ConfigManager["ConfigManager"]
    APIConfig -->|"High Priority"| ConfigManager
    CLIArgs -->|"Medium Priority"| ConfigManager
    EnvVars -->|"Medium Priority"| ConfigManager
    ConfigFile -->|"Low Priority"| ConfigManager
    Defaults -->|"Lowest Priority"| ConfigManager
    
    ConfigManager -->|"Provides Config To"| Servers["Server Components"]
    ConfigManager -->|"Provides Config To"| APIClients["API Clients"]
```

Sources: [src/index.ts:19-21](), [src/mcp-server.ts:86-95](), [src/mcp-rest-server.ts:110-119](), [src/mcp-sse-server.ts:110-126]()

### Configuration Priority Hierarchy

The system processes configuration in the following priority order (highest to lowest):

1. **Request Parameters**: Configuration from the client request (via `meta.auth`)
2. **API Configuration**: Custom configuration passed to `startMiniMaxMCP()`
3. **Command-Line Arguments**: Configuration from CLI parameters
4. **Environment Variables**: Configuration from environment variables (e.g., `MINIMAX_API_KEY`)
5. **Configuration File**: Configuration from a JSON file (default: `./minimax-config.json`)
6. **Default Values**: Hardcoded default configuration values

## Error Handling and Retry Mechanism

The system implements comprehensive error handling and a retry mechanism for operations that may fail temporarily.

### Retry Mechanism Diagram

```mermaid
flowchart TD
    Start([Start]) --> Operation["API Operation"]
    Operation --> Success{"Success?"}
    Success -->|"Yes"| Return["Return Result"]
    Success -->|"No"| Attempt{"Max Retries?"}
    Attempt -->|"Not Reached"| Delay["Delay (Exponential Backoff)"]
    Attempt -->|"Reached"| Error["Throw Error"]
    Delay --> Retry["Retry Operation"]
    Retry --> Success
```

Sources: [src/mcp-rest-server.ts:343-376](), [src/mcp-rest-server.ts:399-414](), [src/mcp-rest-server.ts:419-433]()

### Error Handling Features

1. **Retry Logic**: Operations like API calls implement retry with exponential backoff
2. **Error Wrapping**: Original errors are wrapped with context information
3. **Conditional Response**: Special errors (like real-name verification for voice cloning) get tailored responses
4. **Logging**: Errors are logged for troubleshooting (commented out in production)

## Load and Connection Management

The SSE transport mode implements advanced connection management for handling multiple simultaneous clients.

### Connection Management Diagram

```mermaid
flowchart TD
    NewConnection["New SSE Connection"] --> AddToMap["Add to Connections Map"]
    AddToMap --> StartHeartbeat["Start Heartbeat Interval"]
    
    subgraph "Connection Monitoring Loop"
        CheckInactive["Check for Inactive Connections"]
        CloseInactive["Close Inactive Connections"]
    end
    
    ConnectionClose["Connection Close Event"] --> CleanupConnection["Clean Up Connection"]
    CleanupConnection --> RemoveFromMap["Remove from Connections Map"]
    
    ServerShutdown["Server Shutdown"] --> CloseAllConnections["Close All Connections"]
```

Sources: [src/mcp-sse-server.ts:802-819](), [src/mcp-sse-server.ts:825-853](), [src/mcp-sse-server.ts:892-911]()

### Connection Management Features

1. **Connection Tracking**: Each SSE connection is tracked with session ID and metadata
2. **Heartbeats**: Regular heartbeats ensure connection viability
3. **Inactivity Timeout**: Connections are closed after a period of inactivity
4. **Graceful Shutdown**: Proper closing of connections on server shutdown
5. **Connection Monitoring**: Background process monitors connection health

## Summary

The MiniMax MCP JS system architecture provides a robust and flexible implementation of the Model Context Protocol for integrating with MiniMax's AI services. Its modular design with multiple transport options, comprehensive configuration system, and reliable error handling mechanisms ensure it can adapt to various integration scenarios.

The system demonstrates sound software engineering principles:
1. **Separation of Concerns**: Clear separation between transport, server, and API layers
2. **Dependency Injection**: Configuration and dependencies are injected rather than hardcoded
3. **Error Handling**: Comprehensive error management with retry mechanisms
4. **Resource Management**: Controlled resource lifecycle management
5. **Configurability**: Flexible configuration from multiple sources

This architecture enables seamless integration between MCP clients and MiniMax's powerful AI capabilities.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [src/config/ConfigManager.ts](src/config/ConfigManager.ts)
- [src/const/index.ts](src/const/index.ts)

</details>



The Configuration System in MiniMax MCP JS provides a flexible way to configure the library across different environments and use cases. This page explains how configuration is managed, the priority of different configuration sources, and the available configuration options.

For information about basic configuration setup, see [Configuration](#2.2).

## Configuration Priority Hierarchy

The Configuration System handles multiple configuration sources with a specific priority hierarchy. When the same setting is defined in multiple sources, the highest-priority source takes precedence.

```mermaid
flowchart TD
    subgraph "Configuration Priority Hierarchy"
        direction TB
        Request["1. Request-level configuration<br>meta.auth"]
        CLI["2. Command line arguments"]
        ENV["3. Environment variables"]
        File["4. Configuration file"]
        Default["5. Default values"]
    end
    
    Request --> CLI --> ENV --> File --> Default
    
    subgraph "ConfigManager.getConfig()"
        Config["Config object"]
    end
    
    Request --> Config
    CLI --> Config
    ENV --> Config
    File --> Config
    Default --> Config
```

**Priority levels:**
1. **Request-level configuration** - Settings from `meta.auth` in API requests
2. **Command line arguments** - Arguments provided when starting the application
3. **Environment variables** - Variables set in the environment
4. **Configuration file** - JSON configuration file
5. **Default values** - Hardcoded defaults in the codebase

Sources: [src/config/ConfigManager.ts:19-27]()

## Configuration Properties

The Configuration System manages the following properties:

| Property | Description | Default Value | Environment Variable |
|----------|-------------|---------------|---------------------|
| `apiKey` | MiniMax API key | `` (empty) | `MINIMAX_API_KEY` |
| `apiHost` | MiniMax API host URL | `https://api.minimax.chat` | `MINIMAX_API_HOST` |
| `basePath` | Base path for file operations | `~/Desktop` | `MINIMAX_MCP_BASE_PATH` |
| `resourceMode` | Resource handling mode (url/local) | `url` | `MINIMAX_RESOURCE_MODE` |
| `server.port` | Server port (for REST/SSE modes) | `9593` | `MINIMAX_SERVER_PORT` |
| `server.endpoint` | Server endpoint (for REST/SSE modes) | `/rest` | `MINIMAX_SERVER_ENDPOINT` |
| `server.mode` | Transport mode (stdio/rest/sse) | `stdio` | `MINIMAX_TRANSPORT_MODE` |

Sources: [src/config/ConfigManager.ts:35-50](), [src/const/index.ts:1-38]()

## Configuration Sources

### Default Values

The lowest priority configuration comes from hardcoded default values. These are defined in the `getConfig` method of the `ConfigManager` class.

```mermaid
classDiagram
    class "ConfigManager" {
        +static getConfig(requestConfig, defaultConfig)
        -static parseCliArgs()
        -static findCliArg(name)
        -static applyCliArgs(config)
        -static isValidTransportMode(mode)
        -static applyEnvVars(config)
        -static applyConfigFile(config)
        -static mergeConfig(target, source)
        +static extractConfigFromMetaAuth(metaAuth)
    }
    
    class "Default Config Values" {
        apiKey: ""
        apiHost: DEFAULT_API_HOST
        basePath: ~/Desktop
        resourceMode: RESOURCE_MODE_URL
        server.port: DEFAULT_SERVER_PORT
        server.endpoint: DEFAULT_SERVER_ENDPOINT
        server.mode: TRANSPORT_MODE_STDIO
    }
    
    "ConfigManager" --> "Default Config Values" : creates
```

Sources: [src/config/ConfigManager.ts:35-50](), [src/const/index.ts:11-38]()

### Configuration File

The system can read configuration from a JSON file. By default, it looks for `example.minimax-config.json` in the current directory or in the application's working directory.

Example JSON configuration file format:

```json
{
  "apiKey": "your_api_key_here",
  "apiHost": "https://api.minimax.chat",
  "basePath": "~/Desktop",
  "resourceMode": "url",
  "server": {
    "port": 9593,
    "endpoint": "/rest",
    "mode": "stdio"
  }
}
```

The `applyConfigFile` method handles loading and applying configuration from files.

Sources: [src/config/ConfigManager.ts:216-234]()

### Environment Variables

Environment variables provide a convenient way to configure the system, especially in containerized environments. The system reads configuration from the following environment variables:

```mermaid
flowchart TD
    EnvVars["Environment Variables"] --> ConfigManager["ConfigManager.applyEnvVars()"]
    
    subgraph "Environment Variables"
        API_KEY["MINIMAX_API_KEY"]
        API_HOST["MINIMAX_API_HOST"]
        BASE_PATH["MINIMAX_MCP_BASE_PATH"]
        RESOURCE_MODE["MINIMAX_RESOURCE_MODE"]
        TRANSPORT_MODE["MINIMAX_TRANSPORT_MODE"]
        SERVER_PORT["MINIMAX_SERVER_PORT"]
        SERVER_ENDPOINT["MINIMAX_SERVER_ENDPOINT"]
    end
    
    API_KEY --> ConfigManager
    API_HOST --> ConfigManager
    BASE_PATH --> ConfigManager
    RESOURCE_MODE --> ConfigManager
    TRANSPORT_MODE --> ConfigManager
    SERVER_PORT --> ConfigManager
    SERVER_ENDPOINT --> ConfigManager
```

The `.env.example` file provides a template for setting these environment variables:

Sources: [src/config/ConfigManager.ts:174-211](), [.env.example:1-16](), [src/const/index.ts:1-9]()

### Command Line Arguments

Command line arguments have higher priority than environment variables. The system supports both kebab-case and camelCase formats for command line arguments.

Supported command line arguments:
- `--api-key` or `--apiKey`: MiniMax API key
- `--api-host` or `--apiHost`: MiniMax API host URL
- `--base-path` or `--basePath`: Base path for file operations
- `--resource-mode` or `--resourceMode`: Resource handling mode
- `--port`: Server port for REST/SSE modes
- `--endpoint`: Server endpoint for REST/SSE modes
- `--mode`: Transport mode (stdio/rest/sse)

The `parseCliArgs`, `findCliArg`, and `applyCliArgs` methods handle parsing and applying command line arguments.

Sources: [src/config/ConfigManager.ts:82-162]()

### Request-Level Configuration

The highest priority configuration comes from the request level, usually provided in the `meta.auth` field of API requests. This allows for dynamic configuration changes between different API calls.

The `extractConfigFromMetaAuth` method extracts configuration from the `meta.auth` object:

```mermaid
flowchart TD
    McpRequest["MCP Request"] --> |"Contains meta.auth"| ExtractConfig["ConfigManager.extractConfigFromMetaAuth()"]
    ExtractConfig --> Config["Partial<Config>"]
    Config --> GetConfig["ConfigManager.getConfig()"]
    GetConfig --> MergedConfig["Final configuration<br>used for this request"]
    
    subgraph "Supported formats"
        Underscore["underscore_format<br>api_key, api_host, etc."]
        CamelCase["camelCaseFormat<br>apiKey, apiHost, etc."]
    end
    
    Underscore --> ExtractConfig
    CamelCase --> ExtractConfig
```

The method supports both underscore_format (e.g., `api_key`) and camelCase format (e.g., `apiKey`) for configuration properties.

Sources: [src/config/ConfigManager.ts:261-324]()

## Configuration Merging Process

The `getConfig` method orchestrates the entire configuration merging process:

```mermaid
sequenceDiagram
    participant Caller as "Caller"
    participant CM as "ConfigManager"
    participant Default as "Default Values"
    participant File as "Config File"
    participant Env as "Environment Variables"
    participant CLI as "Command Line Args"
    participant Request as "Request Config"
    
    Caller->>CM: getConfig(requestConfig, defaultConfig)
    CM->>Default: Create base config with defaults
    CM->>CM: Merge defaultConfig parameter
    CM->>File: applyConfigFile(config)
    File-->>CM: Updated config
    CM->>Env: applyEnvVars(config)
    Env-->>CM: Updated config
    CM->>CLI: applyCliArgs(config)
    CLI-->>CM: Updated config
    CM->>Request: Merge requestConfig parameter
    Request-->>CM: Final config
    CM->>Caller: Return merged config
```

This sequential approach ensures that each configuration source is applied according to its priority level.

Sources: [src/config/ConfigManager.ts:35-76]()

## Integration with Other Components

The Configuration System integrates with other components of the MiniMax MCP JS system as follows:

```mermaid
flowchart TD
    Entry["startMiniMaxMCP()"] -->|"Creates configuration"| ConfigManager["ConfigManager.getConfig()"]
    ConfigManager -->|"Provides config to"| TransportSelector["Transport Selector"]
    
    subgraph "Server Components"
        TransportSelector -->|"config.server.mode = stdio"| StdioServer["MCPServer (STDIO)"]
        TransportSelector -->|"config.server.mode = rest"| RestServer["MCPRestServer (REST)"]
        TransportSelector -->|"config.server.mode = sse"| SSEServer["MCPSSEServer (SSE)"]
    end
    
    MCP["MCP Client Request"] -->|"Contains meta.auth"| StdioServer
    MCP -->|"Contains meta.auth"| RestServer
    MCP -->|"Contains meta.auth"| SSEServer
    
    StdioServer -->|"Extracts request config"| ConfigManager
    RestServer -->|"Extracts request config"| ConfigManager
    SSEServer -->|"Extracts request config"| ConfigManager
    
    ConfigManager -->|"Final merged config"| APIs["API Clients"]
```

The Configuration System plays a central role in determining how the system behaves, from transport mode selection to API client configuration.

Sources: [src/config/ConfigManager.ts:28-34]()

## Usage Examples

### Setting Configuration in Request (Highest Priority)

When making an API request through an MCP client, you can include configuration in the `meta.auth` field:

```json
{
  "meta": {
    "auth": {
      "api_key": "your_api_key_here",
      "resource_mode": "local"
    }
  },
  "content": [
    {
      "type": "text",
      "text": "Generate an image of a mountain landscape"
    }
  ]
}
```

### Using Command Line Arguments

```bash
node yourScript.js --api-key "your_api_key_here" --resource-mode local --mode rest --port 8080
```

### Using Environment Variables

```bash
export MINIMAX_API_KEY=your_api_key_here
export MINIMAX_RESOURCE_MODE=local
export MINIMAX_TRANSPORT_MODE=rest
export MINIMAX_SERVER_PORT=8080
node yourScript.js
```

### Using a Configuration File

Create a file named `example.minimax-config.json`:

```json
{
  "apiKey": "your_api_key_here",
  "resourceMode": "local",
  "server": {
    "mode": "rest",
    "port": 8080
  }
}
```

Sources: [src/config/ConfigManager.ts:35-76]()

---

# Page: Transport Modes

# Transport Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/index.ts](src/index.ts)
- [src/mcp-rest-server.ts](src/mcp-rest-server.ts)
- [src/mcp-server.ts](src/mcp-server.ts)
- [src/mcp-sse-server.ts](src/mcp-sse-server.ts)

</details>



This document explains the different transport modes available in the MiniMax MCP JS system and how they enable communication between MCP clients and the MiniMax API. Transport modes define how data is sent between clients (such as Claude Desktop or Cursor) and the MiniMax MCP JS server.

For information about overall system architecture, see [System Architecture](#3). For information about resource management which is affected by transport mode selection, see [Resource Management](#3.3).

## Overview of Transport Modes

MiniMax MCP JS supports three transport modes, each designed for different usage scenarios:

1. **STDIO (Standard Input/Output)** - The default mode, primarily for local desktop clients
2. **REST (RESTful HTTP)** - For HTTP-based integrations, supporting both local and cloud deployments
3. **SSE (Server-Sent Events)** - For real-time streaming applications, supporting both local and cloud deployments

The transport mode determines how clients communicate with the MiniMax MCP server, which in turn communicates with the external MiniMax API to provide features like text-to-speech, image generation, and video generation.

### Transport Modes in System Architecture

```mermaid
flowchart TD
    subgraph "Client Layer"
        Claude["Claude Desktop"]
        Cursor["Cursor"]
        OtherClients["Other MCP Clients"]
    end

    subgraph "Transport Layer"
        STDIO["STDIO Transport<br>(MCPServer)"]
        REST["REST Transport<br>(MCPRestServer)"]
        SSE["SSE Transport<br>(MCPSSEServer)"]
    end

    subgraph "API Layer"
        API["MiniMaxAPI"]
        TTS["TTSAPI"]
        Image["ImageAPI"]
        Video["VideoAPI"]
        Voice["VoiceAPI"]
        VoiceClone["VoiceCloneAPI"]
    end

    Entry["Entry Point<br>startMiniMaxMCP()"] --> |"Select Transport"| Transport["Transport Selector"]
    Transport --> |"mode: 'stdio'"| STDIO
    Transport --> |"mode: 'rest'"| REST
    Transport --> |"mode: 'sse'"| SSE
    
    Claude --> |"Local IPC"| STDIO
    Cursor --> |"Local IPC"| STDIO
    Claude --> |"HTTP"| REST
    Cursor --> |"HTTP"| REST
    OtherClients --> |"HTTP"| REST
    Claude --> |"SSE Stream"| SSE
    Cursor --> |"SSE Stream"| SSE
    OtherClients --> |"SSE Stream"| SSE
    
    STDIO --> API
    REST --> API
    SSE --> API
    
    API --> TTS
    API --> Image
    API --> Video
    API --> Voice
    API --> VoiceClone
    
    TTS --> |"HTTP"| MiniMaxExternal["MiniMax External API"]
    Image --> |"HTTP"| MiniMaxExternal
    Video --> |"HTTP"| MiniMaxExternal
    Voice --> |"HTTP"| MiniMaxExternal
    VoiceClone --> |"HTTP"| MiniMaxExternal
```

Sources: [src/index.ts:19-47](), [src/mcp-server.ts:46-47](), [src/mcp-rest-server.ts:34-35](), [src/mcp-sse-server.ts:67-68]()

## Transport Mode Selection

The transport mode is selected when starting the MiniMax MCP server. The selection process follows this flow:

```mermaid
flowchart TD
    Start["startMiniMaxMCP()"] --> GetConfig["Get Configuration<br>from ConfigManager"]
    GetConfig --> CheckMode["Check for mode in config"]
    CheckMode --> |"Not specified"| DefaultMode["Use Default Mode<br>(stdio)"]
    CheckMode --> |"Specified"| UseSpecified["Use Specified Mode<br>(stdio/rest/sse)"]
    
    DefaultMode --> CreateServer["Create Server Instance"]
    UseSpecified --> CreateServer
    
    CreateServer --> |"mode === 'stdio'"| CreateSTDIO["Create MCPServer<br>(STDIO Transport)"]
    CreateServer --> |"mode === 'rest'"| CreateREST["Create MCPRestServer<br>(REST Transport)"]
    CreateServer --> |"mode === 'sse'"| CreateSSE["Create MCPSSEServer<br>(SSE Transport)"]
    
    CreateSTDIO --> StartServer["Start Server"]
    CreateREST --> StartServer
    CreateSSE --> StartServer
```

Sources: [src/index.ts:19-47]()

### Transport Mode Configuration

You can specify the transport mode through different configuration methods:

```javascript
// Method 1: Using environment variables
// MINIMAX_SERVER_MODE=rest

// Method 2: Using command line arguments
// minimax-mcp-js --mode rest

// Method 3: When using as a module
import { startMiniMaxMCP } from 'minimax-mcp-js';
await startMiniMaxMCP({
  server: {
    mode: 'rest',
    port: 3000  // For REST mode
  }
});
```

Sources: [src/index.ts:68-100]()

## Detailed Transport Modes

### STDIO Transport Mode

The STDIO transport mode is the default and simplest communication method. It communicates via standard input/output streams, making it ideal for desktop applications that launch the MCP server as a child process.

#### Key Characteristics

- **Communication Method**: Standard input/output streams
- **Environment Support**: Local only
- **Use Cases**: Integration with desktop clients (Claude Desktop, Cursor)
- **Implementation**: `MCPServer` class using `StdioServerTransport`
- **Resource Handling**: Supports both local files and URL resources

#### Communication Flow

```mermaid
sequenceDiagram
    participant Client as "MCP Client<br>(Claude Desktop/Cursor)"
    participant Server as "MiniMax MCP Server<br>(MCPServer)"
    participant MiniMaxAPI as "MiniMax External API"
    
    Client->>Server: Request via stdin
    Server->>Server: Process request
    Server->>MiniMaxAPI: API request (HTTP)
    MiniMaxAPI->>Server: API response (HTTP)
    Server->>Client: Response via stdout
```

Sources: [src/mcp-server.ts:46-683]()

### REST Transport Mode

The REST transport mode implements a standard HTTP server with RESTful endpoints that follow the MCP protocol specification. This allows for more flexible integrations, including remote or cross-language clients.

#### Key Characteristics

- **Communication Method**: HTTP requests
- **Environment Support**: Local and cloud deployments
- **Use Cases**: Web applications, API services, cross-language integration
- **Implementation**: `MCPRestServer` class using `RestServerTransport`
- **Resource Handling**: URL resources recommended for cloud deployments

#### Configuration

REST mode requires additional configuration parameters:

- `port`: The HTTP port to listen on (default: 3000)
- `endpoint`: The base URL path for the REST API (default: '/mcp')

#### Communication Flow

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant RESTServer as "MiniMax MCP REST Server<br>(MCPRestServer)"
    participant MiniMaxAPI as "MiniMax External API"
    
    Client->>RESTServer: HTTP POST request
    RESTServer->>RESTServer: Extract request config
    RESTServer->>RESTServer: Validate request
    RESTServer->>MiniMaxAPI: API request (HTTP)
    MiniMaxAPI->>RESTServer: API response (HTTP)
    RESTServer->>Client: HTTP response
```

Sources: [src/mcp-rest-server.ts:34-652]()

### SSE Transport Mode

The SSE (Server-Sent Events) transport mode establishes a long-lived connection where the server can push events to the client in real-time. This is ideal for applications requiring streaming capabilities or server-initiated updates.

#### Key Characteristics

- **Communication Method**: Server-Sent Events (one-way server push) + HTTP requests for client-to-server communication
- **Environment Support**: Local and cloud deployments
- **Use Cases**: Real-time applications, streaming scenarios
- **Implementation**: `MCPSSEServer` class using `SSEServerTransport`
- **Resource Handling**: URL resources recommended for cloud deployments

#### Configuration

SSE mode requires additional configuration parameters:

- `port`: The HTTP port to listen on (default: 3000)
- `endpoint`: The base URL path for the API (default: '/mcp')

#### Communication Flow

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant SSEServer as "MiniMax MCP SSE Server<br>(MCPSSEServer)"
    participant MiniMaxAPI as "MiniMax External API"
    
    Client->>SSEServer: HTTP GET /sse (establish connection)
    SSEServer->>Client: SSE connection established
    SSEServer->>Client: Heartbeat events
    
    Client->>SSEServer: HTTP POST request
    SSEServer->>MiniMaxAPI: API request (HTTP)
    MiniMaxAPI->>SSEServer: API response (HTTP)
    SSEServer->>Client: Event via SSE stream
```

Sources: [src/mcp-sse-server.ts:67-944]()

## Feature Comparison

The following table summarizes the key differences between the three transport modes:

| Feature | STDIO (default) | REST | SSE |
|---------|----------------|------|-----|
| Communication | Standard I/O streams | HTTP requests | Server-Sent Events + HTTP requests |
| Connection Type | Process-based | Stateless | Persistent connection |
| Environment | Local only | Local or cloud | Local or cloud |
| Input Restrictions | Local files or URLs | URLs recommended for cloud | URLs recommended for cloud |
| Multiple Clients | No (1:1) | Yes (1:many) | Yes (1:many) |
| Real-time Updates | No | No | Yes |
| Example Client | Claude Desktop, Cursor | Any HTTP client | Web applications with SSE support |
| Server Class | `MCPServer` | `MCPRestServer` | `MCPSSEServer` |
| Transport Class | `StdioServerTransport` | `RestServerTransport` | `SSEServerTransport` |

Sources: [README.md:130-140]()

## Internal Implementation

### Transport Mode Constants

The system defines constants for transport modes:

```javascript
TRANSPORT_MODE_STDIO = 'stdio';
TRANSPORT_MODE_REST = 'rest';
TRANSPORT_MODE_SSE = 'sse';
DEFAULT_TRANSPORT_MODE = TRANSPORT_MODE_STDIO;
```

When a transport mode is selected, the corresponding server class is instantiated:

```mermaid
classDiagram
    class MCPServer {
        -McpServer server
        -MiniMaxAPI api
        -TTSAPI ttsApi
        -ImageAPI imageApi
        -VideoAPI videoApi
        -VoiceCloneAPI voiceCloneApi
        -VoiceAPI voiceApi
        +start()
        +startStdioServer()
        +registerTools()
    }
    
    class MCPRestServer {
        -Server server
        -McpServer mcpServer
        -MiniMaxAPI api
        -MediaService mediaService
        -RestServerTransport transport
        +start()
        +stop()
        +updateConfig()
        +registerRequestHandlers()
        +handleTextToAudio()
        +handleTextToImage()
        +handleGenerateVideo()
    }
    
    class MCPSSEServer {
        -McpServer mcpServer
        -Map~string,ConnectionInfo~ connections
        -MiniMaxAPI api
        -TTSAPI ttsApi
        -ImageAPI imageApi
        -VideoAPI videoApi
        -VoiceCloneAPI voiceCloneApi
        -VoiceAPI voiceApi
        +start()
        +registerTools()
        +handleClientMessage()
        +startConnectionMonitoring()
        +closeConnection()
    }
    
    MCPServer --|> "StdioServerTransport"
    MCPRestServer --|> "RestServerTransport"
    MCPSSEServer --|> "SSEServerTransport"
```

Sources: [src/mcp-server.ts:46-683](), [src/mcp-rest-server.ts:34-652](), [src/mcp-sse-server.ts:67-944]()

## Usage Recommendations

Choose a transport mode based on your deployment scenario and integration needs:

1. **Use STDIO mode when**:
   - Integrating with desktop applications
   - Running in a local environment
   - Need simple process-based communication

2. **Use REST mode when**:
   - Deploying to cloud environments
   - Integrating with web applications
   - Need cross-language compatibility
   - Require stateless operation

3. **Use SSE mode when**:
   - Need real-time updates
   - Implementing streaming features
   - Want persistent connections
   - Require server-push capabilities

## Conclusion

Transport modes in MiniMax MCP JS provide flexibility in how clients communicate with the server. The choice of transport mode depends on your deployment environment, client integration needs, and real-time requirements. While STDIO mode is ideal for desktop integration, REST and SSE modes offer more flexibility for cloud deployments and web applications.

Sources: [README.md:130-140](), [src/index.ts:19-47]()

---

# Page: Resource Management

# Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/api/voice-clone.ts](src/api/voice-clone.ts)
- [src/const/index.ts](src/const/index.ts)
- [src/utils/file.ts](src/utils/file.ts)

</details>



This page explains how MiniMax MCP JS manages resources such as audio files, images, and videos generated through MiniMax services. It covers the different resource modes (URL and local), file handling utilities, and the flow of resources through the system.

For information about configuration options that affect resource management, see [Configuration System](#3.1).

## Resource Modes

MiniMax MCP JS supports two primary resource modes that determine how generated media (audio, images, videos) are handled and returned to clients.

```mermaid
flowchart LR
    subgraph "Resource Modes"
        URL["URL Mode<br>(RESOURCE_MODE_URL)"]
        Local["Local Mode<br>(RESOURCE_MODE_LOCAL)"]
    end

    Client["MCP Client"] -->|"Request"| Server["MiniMax MCP JS"]
    Server -->|"API Call"| MiniMaxAPI["MiniMax External API"]
    MiniMaxAPI -->|"Response with URLs"| Server
    
    Server -->|"Check Mode"| ResourceMode{"Resource Mode?"}
    
    ResourceMode -->|"URL"| URL
    ResourceMode -->|"Return URLs directly"| Client
    
    ResourceMode -->|"Local"| Local
    Local -->|"Download to"| FileSystem["File System"]
    FileSystem -->|"Return file paths"| Client
```

Sources: [README.md:201-211](), [src/const/index.ts:11-14]()

### URL Mode (Default)

In URL mode (`RESOURCE_MODE_URL`), the system returns direct URLs to resources hosted on MiniMax servers. This is the default behavior and offers several advantages:

- No local storage required
- Faster response times (no download overhead)
- Resources are accessible from anywhere with internet access
- Suitable for cloud deployments where local filesystem may not be available

This mode is configured by setting the environment variable `MINIMAX_RESOURCE_MODE=url` or by specifying `resourceMode: 'url'` in configuration.

Sources: [README.md:202-211](), [src/const/index.ts:12]()

### Local Mode

In Local mode (`RESOURCE_MODE_LOCAL`), the system:

1. Receives URLs from the MiniMax API
2. Downloads the resources to the local filesystem
3. Returns local file paths to the client

This mode is useful when:
- Local file access is required
- Offline availability is needed
- You want to persist generated resources

This mode is configured by setting the environment variable `MINIMAX_RESOURCE_MODE=local` or by specifying `resourceMode: 'local'` in configuration.

Sources: [README.md:202-211](), [src/const/index.ts:13]()

## File Handling System

MiniMax MCP JS includes a comprehensive file handling system to manage resource files throughout their lifecycle.

```mermaid
classDiagram
    class "FileUtilities" {
        +buildOutputPath(dir)
        +buildOutputFile(filename, dir, ext, useRandomSuffix)
        +processInputFile(filePath)
        +generateTimestampFilename(prefix, ext)
        -expandHomeDir(filepath)
        -sanitizeFilename(filename)
    }
    
    class "ConfigManager" {
        +getConfig()
    }
    
    class "ResourceManagement" {
        +handleOutput()
        +handleInput()
    }
    
    ResourceManagement --> FileUtilities : uses
    FileUtilities --> ConfigManager : gets basePath from
```

Sources: [src/utils/file.ts:1-119]()

### Output Path Management

When generating output files, MiniMax MCP JS creates a structured directory hierarchy based on the configuration:

1. The base path is determined from configuration (`MINIMAX_MCP_BASE_PATH` or `basePath` in the config)
2. Tool-specific subdirectories can be specified (e.g., "tts", "images")
3. Directories are created automatically if they don't exist

The utility function `buildOutputPath()` handles this process:

```mermaid
flowchart TD
    Start["Start buildOutputPath()"] --> CheckDir{"Is dir<br>provided?"}
    CheckDir -->|"Yes"| CombinePath["Combine BASE_PATH<br>with provided dir"]
    CheckDir -->|"No"| UseBASE["Use BASE_PATH<br>directly"]
    CombinePath --> CheckExists["Check if<br>path exists"]
    UseBASE --> CheckExists
    CheckExists -->|"No"| CreateDir["Create directory<br>recursively"]
    CheckExists -->|"Yes"| ReturnPath["Return path"]
    CreateDir --> ReturnPath
```

Sources: [src/utils/file.ts:24-37]()

### File Path Generation

Output files are named using the `buildOutputFile()` function, which:

1. Sanitizes filenames to remove invalid characters
2. Optionally adds random suffixes to prevent overwriting
3. Adds appropriate file extensions
4. Combines with the output path from `buildOutputPath()`

Sources: [src/utils/file.ts:44-73]()

### Input File Processing

For features that accept local files as input (like voice cloning), the `processInputFile()` function:

1. Expands home directory paths (e.g., `~/audio.mp3`)
2. Resolves to absolute path
3. Normalizes the path
4. Prevents directory traversal attacks
5. Verifies the file exists
6. Confirms it's a file (not a directory)

Sources: [src/utils/file.ts:80-108]()

## Resource Flow Examples

Let's look at how resources flow through the system for different operations.

### Voice Cloning Resource Flow

This example shows the resource handling for voice cloning:

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant MCP as "MiniMax MCP JS"
    participant API as "MiniMax API"
    participant FS as "File System"
    
    Client->>MCP: "voice_clone" request<br>(audioFile, voiceId)
    
    alt Input is URL
        MCP->>API: Download from URL
    else Input is local file
        MCP->>FS: Read local file
        FS->>MCP: File buffer
    end
    
    MCP->>API: Upload file to MiniMax
    API->>MCP: Response with fileId
    
    MCP->>API: Clone voice request
    API->>MCP: Response with demoAudio URL
    
    alt Resource Mode URL
        MCP->>Client: Return demoAudio URL
    else Resource Mode Local
        MCP->>API: Download demoAudio
        API->>MCP: Audio data
        MCP->>FS: Save to output file
        FS->>MCP: Confirm saved
        MCP->>Client: Return local file path
    end
```

Sources: [src/api/voice-clone.ts:17-148]()

### Text-to-Speech Resource Flow

```mermaid
flowchart TD
    Client["MCP Client"] -->|"Request text_to_audio"| MCP["MiniMax MCP JS"]
    MCP -->|"TTS API Call"| API["MiniMax API"]
    API -->|"Response with audio URL"| MCP
    
    MCP -->|"Check Mode"| ResourceMode{"Resource<br>Mode?"}
    
    ResourceMode -->|"URL"| ReturnURL["Return URL directly"]
    ReturnURL -->|"Audio URL"| Client
    
    ResourceMode -->|"Local"| Download["Download audio file"]
    Download -->|"GET request"| API
    API -->|"Audio data"| Download
    Download -->|"Save file using<br>buildOutputFile()"| FileSystem["Local File System"]
    FileSystem -->|"File path"| Client
```

Sources: [README.md:259-285]()

## Configuration Options

Resource management can be configured through multiple methods, following the system's configuration priority:

| Configuration Method | Example |
|---------------------|---------|
| Request Parameter | `meta.auth.resource_mode: "local"` |
| API Parameter | `startMiniMaxMCP({ resourceMode: 'local' })` |
| Command Line | `--resource-mode local` |
| Environment Variable | `MINIMAX_RESOURCE_MODE=local` |
| Default | `url` |

The base path for storing local files can be configured using:

| Configuration Method | Example |
|---------------------|---------|
| Request Parameter | `meta.auth.base_path: "/path/to/output"` |
| API Parameter | `startMiniMaxMCP({ basePath: '/path/to/output' })` |
| Command Line | `--base-path /path/to/output` |
| Environment Variable | `MINIMAX_MCP_BASE_PATH=/path/to/output` |
| Default | User's desktop |

Sources: [README.md:143-238]()

## Resource Mode Selection Guide

| Consideration | URL Mode | Local Mode |
|---------------|----------|------------|
| Deployment | Cloud or local | Primarily local |
| Storage | No local storage needed | Requires disk space |
| Access | Internet required | Can be accessed offline |
| Performance | Faster responses | Download overhead |
| Persistence | Temporary URLs | Permanent local files |
| Use Case | Quick prototyping, cloud apps | Long-term storage, offline use |

Consider using URL mode when:
- Deploying in cloud environments
- Working with limited disk space
- Requiring faster responses
- Sharing resources across networks

Consider using local mode when:
- Working offline
- Needing persistent storage
- Requiring local file access
- Processing resources further locally

Sources: [README.md:129-140]()

## Implementation Details

The resource mode is set in the `MiniMaxAPI` class and used throughout the API layer to determine how to handle resource URLs. The implementation follows these principles:

1. A single resource mode applies across all API operations
2. Each API method checks the resource mode before deciding how to return resources
3. In local mode, files are always saved with appropriate extensions and sanitized names
4. Random suffixes prevent file overwriting when multiple resources are generated

Sources: [src/api/voice-clone.ts:115-118]()

---

# Page: API Layer

# API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/index.ts](src/services/index.ts)
- [src/services/media-service.ts](src/services/media-service.ts)
- [src/utils/api.ts](src/utils/api.ts)

</details>



The API Layer in MiniMax MCP JS serves as the communication bridge between the MCP Server components and the MiniMax External API services. It handles authentication, request formatting, error handling, and resource management, providing a standardized interface for accessing MiniMax's AI capabilities.

For information about specific tools that use this API layer, see [Tools Reference](#5).

## Architecture Overview

The API Layer is structured as a hierarchical system with specialized components for different service domains.

**API Layer Architecture**

```mermaid
graph TD
    subgraph "MCP Server Components"
        MCPServer["MCPServer (STDIO)"]
        MCPRestServer["MCPRestServer (REST)"]
        MCPSSEServer["MCPSSEServer (SSE)"]
    end
    
    MCPServer -->|uses| MediaService["MediaService"]
    MCPRestServer -->|uses| MediaService
    MCPSSEServer -->|uses| MediaService
    
    MediaService -->|orchestrates| APIClients

    subgraph "API Clients"
        TTSAPI["TTSAPI"]
        ImageAPI["ImageAPI"] 
        VideoAPI["VideoAPI"]
        VoiceAPI["VoiceAPI"]
        VoiceCloneAPI["VoiceCloneAPI"]
    end
    
    APIClients -->|contains| TTSAPI
    APIClients -->|contains| ImageAPI
    APIClients -->|contains| VideoAPI
    APIClients -->|contains| VoiceAPI
    APIClients -->|contains| VoiceCloneAPI
    
    TTSAPI -->|uses| MiniMaxAPI["MiniMaxAPI"]
    ImageAPI -->|uses| MiniMaxAPI
    VideoAPI -->|uses| MiniMaxAPI
    VoiceAPI -->|uses| MiniMaxAPI
    VoiceCloneAPI -->|uses| MiniMaxAPI
    
    MiniMaxAPI -->|HTTP Requests| ExternalAPI["MiniMax External API"]
```

Sources: [src/services/media-service.ts:1-32](), [src/utils/api.ts:1-17]()

## Core Components

### MiniMaxAPI

The `MiniMaxAPI` class is the foundation of the API Layer, handling all HTTP communication with the MiniMax External API. It provides methods for making authenticated HTTP requests, handling errors, and managing resources.

Key features:

- Authentication via API keys
- Request formatting and response handling
- Error normalization and classification
- File download handling
- Support for form data with file uploads

**MiniMaxAPI Request Handling Flow**

```mermaid
sequenceDiagram
    participant Client as "API Client"
    participant API as "MiniMaxAPI"
    participant External as "MiniMax External API"
    
    Client->>API: makeRequest(endpoint, data)
    Note over API: Configure request with auth headers
    
    alt Has Files
        API->>API: Prepare FormData with files
    else No Files
        API->>API: Use JSON body
    end
    
    API->>External: HTTP Request
    External->>API: HTTP Response
    
    alt Error in response (status_code ≠ 0)
        alt Auth Error (1004)
            API-->>Client: Throw MinimaxAuthError
        else Other Error
            API-->>Client: Throw MinimaxRequestError
        end
    else Success
        API-->>Client: Return response data
    end
```

Sources: [src/utils/api.ts:12-179]()

### Service Architecture

The API Layer follows a service-oriented architecture with a base service interface and specialized service implementations.

1. **BaseService** - Abstract class that all services inherit from, providing common functionality
2. **MediaService** - Orchestrates specialized API clients for different media types
3. **Specialized API Clients** - Dedicated clients for specific MiniMax services

**API Service Architecture**

```mermaid
classDiagram
    class ServiceInterface {
        <<interface>>
        +getServiceName() string
        +initialize(config) Promise~void~
    }
    
    class BaseService {
        #api MiniMaxAPI
        #config Config
        #initialized boolean
        #serviceName string
        +constructor(api, serviceName)
        +getServiceName() string
        +initialize(config) Promise~void~
        #checkInitialized() void
        +updateApi(api) void
    }
    
    class MediaService {
        -ttsApi TTSAPI
        -imageApi ImageAPI
        -videoApi VideoAPI
        -voiceCloneApi VoiceCloneAPI
        -voiceApi VoiceAPI
        +constructor(api)
        +initialize(config) Promise~void~
        +updateApi(api) void
        +generateSpeech(params) Promise~string~
        +listVoices(params) Promise~object~
        +cloneVoice(params) Promise~string~
        +generateImage(params) Promise~string[]~
        +generateVideo(params) Promise~string~
        +formatResponse(result, successMessage) any
        -wrapError(message, error) Error
    }
    
    ServiceInterface <|.. BaseService
    BaseService <|-- MediaService
```

Sources: [src/services/index.ts:4-66](), [src/services/media-service.ts:14-211]()

## MediaService

The `MediaService` class serves as the central orchestrator for all media-related API operations. It:

1. Instantiates and manages specialized API clients
2. Exposes unified methods for media generation and manipulation
3. Handles request formatting and error wrapping
4. Manages resource mode (URL vs local file)

**MediaService Flow**

```mermaid
graph TD
    subgraph "MediaService Methods"
        GS["generateSpeech()"]
        LV["listVoices()"]
        CV["cloneVoice()"]
        GI["generateImage()"]
        GV["generateVideo()"]
    end
    
    GS -->|calls| TTSAPI["TTSAPI.generateSpeech()"]
    LV -->|calls| VoiceAPI["VoiceAPI.listVoices()"]
    CV -->|calls| VoiceCloneAPI["VoiceCloneAPI.cloneVoice()"]
    GI -->|calls| ImageAPI["ImageAPI.generateImage()"]
    GV -->|calls| VideoAPI["VideoAPI.generateVideo()"]
    
    TTSAPI -->|uses| MiniMaxAPI["MiniMaxAPI"]
    VoiceAPI -->|uses| MiniMaxAPI
    VoiceCloneAPI -->|uses| MiniMaxAPI
    ImageAPI -->|uses| MiniMaxAPI
    VideoAPI -->|uses| MiniMaxAPI
    
    MiniMaxAPI -->|HTTP Request| ExternalAPI["MiniMax External API"]
    
    ExternalAPI -->|Response| MiniMaxAPI
    MiniMaxAPI -->|Result| APIClients["API Clients"]
    APIClients -->|Result| MediaService["MediaService"]
    
    MediaService -->|formatResponse()| FormattedResponse["Formatted Response"]
```

Sources: [src/services/media-service.ts:14-211]()

## Resource Mode Handling

The API Layer supports two modes for handling media resources:

1. **URL Mode (`RESOURCE_MODE_URL`)** - Returns direct URLs to resources
2. **Local Mode (`RESOURCE_MODE_LOCAL`)** - Downloads resources locally and returns file paths

**Resource Mode Handling Flow**

```mermaid
flowchart TD
    APIRequest["API Request"] -->|Generate Media| ExternalAPI["External API"]
    ExternalAPI -->|Return URLs| ResponseHandler["Response Handler"]
    
    ResponseHandler -->|Check Config| ResourceMode{"config.resourceMode?"}
    
    ResourceMode -->|"RESOURCE_MODE_URL"| ReturnURL["Return URLs directly"]
    ResourceMode -->|"RESOURCE_MODE_LOCAL"| Download["Download resources"]
    
    Download -->|Save files| LocalFS["Local File System"]
    LocalFS -->|Generate paths| FilePaths["File Paths"]
    
    ReturnURL -->|Format response| FormattedURLs["URL Response"]
    FilePaths -->|Format response| FormattedPaths["File Path Response"]
```

Sources: [src/utils/api.ts:29-31](), [src/utils/api.ts:136-170](), [src/services/media-service.ts:151-195]()

## Error Handling

The API Layer implements a comprehensive error handling system with specialized error types:

1. **MinimaxAuthError** - For authentication-related errors (e.g., invalid API key)
2. **MinimaxRequestError** - For general request failures (e.g., invalid parameters, server errors)

These error types provide detailed information about the failure, including:
- Error message
- HTTP status code
- Response details
- Trace ID for debugging

**API Error Handling Flow**

```mermaid
flowchart TD
    Request["API Request"] -->|Attempt| ExternalAPI["External API"]
    
    ExternalAPI -->|Response| ResponseCheck{"Success?"}
    
    ResponseCheck -->|"Error"| ErrorCheck{"Error Type?"}
    ResponseCheck -->|"Success"| Success["Return Result"]
    
    ErrorCheck -->|"Auth Error (1004)"| AuthError["MinimaxAuthError"]
    ErrorCheck -->|"Other API Error"| RequestError["MinimaxRequestError"]
    
    Request -->|"Network Error"| NetworkError["Network Error"]
    NetworkError -->|"Wrap"| RequestError
    
    AuthError -->|"Thrown to caller"| Caller["Calling Code"]
    RequestError -->|"Thrown to caller"| Caller
```

Sources: [src/utils/api.ts:89-133](), [src/services/media-service.ts:203-210]()

## Integration with MCP Server Components

The API Layer integrates with the MCP Server components through the `MediaService`, providing a consistent interface for accessing MiniMax services regardless of the transport mode.

| Server Component | Integration Method | Communication Pattern |
|------------------|-------------------|------------------------|
| MCPServer (STDIO) | Direct method calls to MediaService | Synchronous |
| MCPRestServer (REST) | HTTP endpoint handlers calling MediaService | Request/Response |
| MCPSSEServer (SSE) | Event handlers calling MediaService | Event-based |

Sources: [src/services/media-service.ts:14-211]()

## Specialized API Clients

The API Layer includes specialized clients for each MiniMax service:

1. **TTSAPI** - Text-to-speech generation
2. **ImageAPI** - Image generation 
3. **VideoAPI** - Video generation
4. **VoiceAPI** - Voice listing and management
5. **VoiceCloneAPI** - Voice cloning capabilities

Each specialized client encapsulates the service-specific endpoints, parameters, and response handling logic, while relying on the base `MiniMaxAPI` for the actual HTTP communication.

For detailed information about specific API endpoints and parameters, see:
- [Text-to-Speech API](#4.2)
- [Image Generation API](#4.3)
- [Video Generation API](#4.4)
- [Voice Cloning API](#4.5)

Sources: [src/services/media-service.ts:15-19](), [src/services/media-service.ts:25-31]()

## Configuration

The API Layer is configured via the same configuration system as the rest of the MiniMax MCP JS library. Key configuration parameters for the API layer include:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `apiKey` | MiniMax API authentication key | `sk-****` |
| `apiHost` | MiniMax API host URL | `https://api.minimax.chat` |
| `resourceMode` | How to handle media resources | `RESOURCE_MODE_URL` or `RESOURCE_MODE_LOCAL` |
| `outputDir` | Directory for downloaded resources | `./output` |

For more information about configuration, see [Configuration System](#3.1).

Sources: [src/utils/api.ts:12-26]()

---

# Page: Media Service

# Media Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/index.ts](src/services/index.ts)
- [src/services/media-service.ts](src/services/media-service.ts)
- [src/utils/api.ts](src/utils/api.ts)

</details>



The Media Service is a central orchestrator for all media-related operations in the MiniMax MCP JS library. It provides a unified interface for text-to-speech, image generation, video generation, and voice cloning functionalities by coordinating calls to specialized API clients.

For information about specific media APIs, see [Text-to-Speech API](#4.2), [Image Generation API](#4.3), [Video Generation API](#4.4), and [Voice Cloning API](#4.5).

## Overview

The Media Service acts as an intermediary layer between the MCP transport servers and the specialized API clients that interact with MiniMax's external API endpoints. It provides the following key capabilities:

- Text-to-speech generation
- Image generation
- Video generation 
- Voice cloning
- Voice listing

Each capability is implemented by delegating to a specialized API client while providing consistent error handling, response formatting, and resource management.

Sources: [src/services/media-service.ts:11-14]()

## Architecture

The Media Service follows a facade pattern, providing a simplified interface to a collection of specialized API clients.

### Component Diagram

```mermaid
graph TD
    subgraph "Transport Layer"
        MCPServer["MCPServer (STDIO)"]
        MCPRestServer["MCPRestServer (REST)"]
        MCPSSEServer["MCPSSEServer (SSE)"]
    end

    subgraph "Media Service Layer"
        MediaService["MediaService"]
    end

    subgraph "API Client Layer"
        TTSAPI["TTSAPI"]
        ImageAPI["ImageAPI"]
        VideoAPI["VideoAPI"]
        VoiceAPI["VoiceAPI"]
        VoiceCloneAPI["VoiceCloneAPI"]
    end

    MCPServer -->|"calls"| MediaService
    MCPRestServer -->|"calls"| MediaService
    MCPSSEServer -->|"calls"| MediaService

    MediaService -->|"generateSpeech()"| TTSAPI
    MediaService -->|"generateImage()"| ImageAPI
    MediaService -->|"generateVideo()"| VideoAPI
    MediaService -->|"listVoices()"| VoiceAPI
    MediaService -->|"cloneVoice()"| VoiceCloneAPI

    TTSAPI -->|"uses"| MiniMaxAPI["MiniMaxAPI"]
    ImageAPI -->|"uses"| MiniMaxAPI
    VideoAPI -->|"uses"| MiniMaxAPI
    VoiceAPI -->|"uses"| MiniMaxAPI
    VoiceCloneAPI -->|"uses"| MiniMaxAPI
    
    MiniMaxAPI -->|"HTTP requests"| ExternalAPI["MiniMax External API"]
```

Sources: [src/services/media-service.ts:14-32]()

### Class Structure

```mermaid
classDiagram
    class BaseService {
        #api: MiniMaxAPI
        #config: Config
        #initialized: boolean
        #serviceName: string
        +getServiceName(): string
        +initialize(config: Config): Promise~void~
        #checkInitialized(): void
        +updateApi(api: MiniMaxAPI): void
    }
    
    class MediaService {
        -ttsApi: TTSAPI
        -imageApi: ImageAPI
        -videoApi: VideoAPI
        -voiceCloneApi: VoiceCloneAPI
        -voiceApi: VoiceAPI
        +initialize(config: Config): Promise~void~
        +updateApi(api: MiniMaxAPI): void
        +generateSpeech(params: any): Promise~string~
        +listVoices(params: any): Promise~object~
        +cloneVoice(params: any): Promise~string~
        +generateImage(params: any): Promise~string[]~
        +generateVideo(params: any): Promise~string~
        +formatResponse(result, successMessage): any
        -wrapError(message, error): Error
    }
    
    BaseService <|-- MediaService
```

Sources: [src/services/media-service.ts:14-211](), [src/services/index.ts:15-66]()

## Initialization and Configuration

The Media Service is initialized with a `MiniMaxAPI` instance and configured with a `Config` object. During initialization, it creates instances of all specialized API clients.

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant MediaService as "MediaService"
    participant TTSAPI as "TTSAPI"
    participant ImageAPI as "ImageAPI"
    participant VideoAPI as "VideoAPI"
    participant VoiceAPI as "VoiceAPI"
    participant VoiceCloneAPI as "VoiceCloneAPI"
    
    Client->>MediaService: new MediaService(api)
    MediaService->>TTSAPI: new TTSAPI(api)
    MediaService->>ImageAPI: new ImageAPI(api)
    MediaService->>VideoAPI: new VideoAPI(api)
    MediaService->>VoiceCloneAPI: new VoiceCloneAPI(api)
    MediaService->>VoiceAPI: new VoiceAPI(api)
    
    Client->>MediaService: initialize(config)
    MediaService->>MediaService: super.initialize(config)
    Note over MediaService: Sets config and marks as initialized
```

Sources: [src/services/media-service.ts:25-42](), [src/services/index.ts:44-47]()

When the API instance needs to be updated (e.g., due to configuration changes), the `updateApi` method recreates all API client instances:

```
public updateApi(api: MiniMaxAPI): void {
  super.updateApi(api);
  this.ttsApi = new TTSAPI(api);
  this.imageApi = new ImageAPI(api);
  this.videoApi = new VideoAPI(api);
  this.voiceCloneApi = new VoiceCloneAPI(api);
  this.voiceApi = new VoiceAPI(api);
}
```

Sources: [src/services/media-service.ts:48-55]()

## Media Operations

The Media Service provides five main operations, each delegating to a specialized API client.

### Text-to-Speech Generation

Converts text to synthesized speech audio.

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant MediaService as "MediaService"
    participant TTSAPI as "TTSAPI"
    participant MiniMaxAPI as "MiniMaxAPI"
    
    Client->>MediaService: generateSpeech(params)
    MediaService->>MediaService: checkInitialized()
    MediaService->>TTSAPI: generateSpeech(params)
    TTSAPI->>MiniMaxAPI: POST request
    MiniMaxAPI-->>TTSAPI: Response with URL or download file
    TTSAPI-->>MediaService: URL or file path
    
    alt Error occurs
        MediaService->>MediaService: wrapError(message, error)
        MediaService-->>Client: Throw wrapped error
    else Success
        MediaService-->>Client: Return URL or file path
    end
```

Sources: [src/services/media-service.ts:62-70]()

### Voice Listing

Retrieves available voices for text-to-speech, including both system voices and custom cloned voices.

```
public async listVoices(params: any): Promise<{systemVoices: string[], voiceCloneVoices: string[]}> {
  this.checkInitialized();
  try {
    return await this.voiceApi.listVoices(params);
  } catch (error) {
    throw this.wrapError('Failed to get voice list', error);
  }
}
```

Sources: [src/services/media-service.ts:77-85]()

### Voice Cloning

Creates a custom voice model based on provided audio samples.

```
public async cloneVoice(params: any): Promise<string> {
  this.checkInitialized();
  try {
    return await this.voiceCloneApi.cloneVoice(params);
  } catch (error) {
    throw this.wrapError('Failed to clone voice', error);
  }
}
```

Sources: [src/services/media-service.ts:92-100]()

### Image Generation

Generates images based on text prompts.

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant MediaService as "MediaService"
    participant ImageAPI as "ImageAPI"
    
    Client->>MediaService: generateImage(params)
    MediaService->>MediaService: checkInitialized()
    
    alt No outputFile specified
        MediaService->>MediaService: Auto-generate filename
    end
    
    MediaService->>ImageAPI: generateImage(params)
    ImageAPI-->>MediaService: Array of URLs or file paths
    MediaService-->>Client: Return URLs or file paths
```

Sources: [src/services/media-service.ts:107-122]()

### Video Generation

Generates videos based on text prompts or input images.

```
public async generateVideo(params: any): Promise<string> {
  this.checkInitialized();
  try {
    // Auto-generate output filename if not provided
    if (!params.outputFile) {
      const promptPrefix = params.prompt.substring(0, 20).replace(/[^\w]/g, '_');
      params.outputFile = `video_${promptPrefix}_${Date.now()}`;
    }

    return await this.videoApi.generateVideo(params);
  } catch (error) {
    throw this.wrapError('Failed to generate video', error);
  }
}
```

Sources: [src/services/media-service.ts:129-143]()

## Resource Modes and Response Formatting

The Media Service supports two resource modes:

1. **URL Mode (`RESOURCE_MODE_URL`)**: Returns URLs to the generated media
2. **Local Mode**: Downloads media files to the local filesystem and returns file paths

The `formatResponse` method formats the response based on the current resource mode:

```mermaid
flowchart TD
    Start["formatResponse(result, successMessage)"] --> CheckMode{"config.resourceMode === RESOURCE_MODE_URL?"}
    
    CheckMode -->|"Yes (URL Mode)"| URLMode["Format response with URLs"]
    CheckMode -->|"No (Local Mode)"| LocalMode["Format response with file paths"]
    
    URLMode --> CheckArray1{"Is result an array?"}
    LocalMode --> CheckArray2{"Is result an array?"}
    
    CheckArray1 -->|"Yes"| FormatURLArray["Format as array of URLs"]
    CheckArray1 -->|"No"| FormatURLSingle["Format as single URL"]
    
    CheckArray2 -->|"Yes"| FormatFileArray["Format as array of file paths"]
    CheckArray2 -->|"No"| FormatFileSingle["Format as single file path"]
    
    FormatURLArray --> Return
    FormatURLSingle --> Return
    FormatFileArray --> Return
    FormatFileSingle --> Return
    
    Return["Return formatted response"]
```

Sources: [src/services/media-service.ts:151-195]()

## Error Handling

The Media Service implements consistent error handling across all operations with the `wrapError` method:

```
private wrapError(message: string, error: unknown): Error {
  if (error instanceof Error) {
    const wrappedError = new Error(`${message}: ${error.message}`);
    wrappedError.stack = error.stack;
    return wrappedError;
  }
  return new Error(`${message}: ${String(error)}`);
}
```

This method preserves the original error stack trace while adding context about the failed operation.

Sources: [src/services/media-service.ts:203-210]()

## Integration with the MCP System

The Media Service integrates with the rest of the MCP system through the service management infrastructure:

```mermaid
graph TD
    subgraph "MCP Tool Handlers"
        TTSHandler["text_to_audio tool handler"]
        ListVoicesHandler["list_voices tool handler"]
        ImageHandler["text_to_image tool handler"]
        VideoHandler["generate_video tool handler"]
        VoiceCloneHandler["voice_clone tool handler"]
    end
    
    subgraph "Service Management"
        ServiceManager["ServiceManager"]
    end
    
    subgraph "Media Services"
        MediaService["MediaService"]
    end
    
    ServiceManager -->|"registers"| MediaService
    ServiceManager -->|"provides"| MediaService
    
    TTSHandler -->|"getService('media-service')"| ServiceManager
    ListVoicesHandler -->|"getService('media-service')"| ServiceManager
    ImageHandler -->|"getService('media-service')"| ServiceManager
    VideoHandler -->|"getService('media-service')"| ServiceManager
    VoiceCloneHandler -->|"getService('media-service')"| ServiceManager
    
    TTSHandler -->|"generateSpeech()"| MediaService
    ListVoicesHandler -->|"listVoices()"| MediaService
    ImageHandler -->|"generateImage()"| MediaService
    VideoHandler -->|"generateVideo()"| MediaService
    VoiceCloneHandler -->|"cloneVoice()"| MediaService
```

Sources: [src/services/index.ts:71-147]()

## Summary

The Media Service is a critical component in the MiniMax MCP JS system that:

1. Centralizes all media-related operations
2. Provides a unified interface to specialized API clients
3. Handles errors consistently
4. Manages resource modes (URL or local file)
5. Formats responses appropriately

Its facade pattern design simplifies the client code and provides clean separation between the MCP protocol implementation and the specialized API clients.

---

# Page: Text-to-Speech API

# Text-to-Speech API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/api/tts.ts](src/api/tts.ts)
- [src/types/index.ts](src/types/index.ts)

</details>



## Purpose and Scope

This document details the Text-to-Speech (TTS) API in the MiniMax MCP JS system, which provides functionality to convert text into high-quality speech audio. The TTS API is part of the Media Service layer and is exposed through the `text_to_audio` tool in MCP clients. For information about using the TTS functionality directly in MCP clients, see [text_to_audio Tool](#5.1).

Sources: [src/api/tts.ts:1-272](), [README.md:257-284]()

## Architecture Overview

The Text-to-Speech API is implemented as a client-side interface to the MiniMax external API, which performs the actual text-to-speech conversion. The TTSAPI class encapsulates all TTS functionality, including request preparation, validation, and response handling.

```mermaid
flowchart TD
    subgraph "MCP Client"
        Client["Claude/Cursor"]
        Tool["text_to_audio Tool"]
    end

    subgraph "MiniMax MCP JS"
        MCPServer["MCPServer"]
        MediaService["MediaService"]
        TTSAPI["TTSAPI Class"]
    end
    
    ExternalAPI["MiniMax External API<br>/v1/t2a_v2"]
    
    Client -->|"Uses"| Tool
    Tool -->|"Calls"| MCPServer
    MCPServer -->|"Routes Request"| MediaService
    MediaService -->|"Delegates"| TTSAPI
    TTSAPI -->|"HTTP Request"| ExternalAPI
    ExternalAPI -->|"Audio Data"| TTSAPI
    TTSAPI -->|"File Path/URL"| MediaService
    MediaService -->|"Response"| MCPServer
    MCPServer -->|"Result"| Client
```

Sources: [src/api/tts.ts:1-16](), [README.md:257-284]()

## Request Flow

This sequence diagram illustrates how a text-to-speech request flows through the system:

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Server as MiniMax MCP JS Server
    participant TTSAPI as TTSAPI Class
    participant API as MiniMax External API
    participant FileSystem as File System

    Client->>Server: text_to_audio request
    Server->>TTSAPI: generateSpeech(TTSRequest)
    TTSAPI->>TTSAPI: Validate parameters
    TTSAPI->>TTSAPI: Prepare request data
    TTSAPI->>API: POST /v1/t2a_v2
    API->>TTSAPI: Response with audio data
    
    alt Resource Mode: URL
        TTSAPI->>Server: Return audio URL
    else Resource Mode: Local
        TTSAPI->>FileSystem: Save audio file
        FileSystem->>TTSAPI: File saved
        TTSAPI->>Server: Return file path
    end
    
    Server->>Client: Return result
```

Sources: [src/api/tts.ts:16-105]()

## API Parameters

The Text-to-Speech API accepts numerous parameters for controlling the voice, audio quality, and output format. These parameters are defined in the `TTSRequest` interface.

| Parameter | Type | Description | Default Value |
|-----------|------|-------------|---------------|
| `text` | string | Text to convert to speech (required) | - |
| `model` | string | Model version | 'speech-02-hd' |
| `voiceId` | string | Voice identifier | 'male-qn-qingse' |
| `speed` | number | Speech speed (range 0.5-2.0) | 1.0 |
| `vol` | number | Volume (range 0.1-10.0) | 1.0 |
| `pitch` | number | Pitch (range -12 to 12) | 0 |
| `emotion` | string | Emotion type | 'happy' |
| `format` | string | Audio format | 'mp3' |
| `sampleRate` | number | Sample rate in Hz | 32000 |
| `bitrate` | number | Bitrate in bps | 128000 |
| `channel` | number | Audio channels | 1 |
| `languageBoost` | string | Language boost | 'auto' |
| `latexRead` | boolean | Enable LaTeX formula reading | undefined |
| `pronunciationDict` | string[] | Pronunciation dictionary | undefined |
| `stream` | boolean | Enable streaming output | undefined |
| `subtitleEnable` | boolean | Enable subtitle generation | undefined |
| `outputFormat` | string | Output format (URL or local) | Based on resource mode |
| `outputFile` | string | Path to save output file | Auto-generated |
| `outputDirectory` | string | Directory to save output file | Based on configuration |

Sources: [src/types/index.ts:1-21](), [README.md:257-284]()

## Voice Models and Settings

### Available Models

The TTS API supports several voice models with different capabilities:

| Model | Description | Emotion Support |
|-------|-------------|----------------|
| 'speech-02-hd' | High-definition speech model (default) | Yes |
| 'speech-02-turbo' | Faster speech model with good quality | Yes |
| 'speech-01-hd' | Legacy high-definition model | Yes |
| 'speech-01-turbo' | Legacy faster speech model | Yes |
| 'speech-01-240228' | Legacy model (specific version) | No |
| 'speech-01-turbo-240228' | Legacy turbo model (specific version) | No |

### Voice Settings

Voice settings control the characteristics of the generated speech:

| Setting | Description | Valid Range |
|---------|-------------|-------------|
| `voiceId` | Identifier for the voice to use | Various predefined values |
| `speed` | Speech rate | 0.5 to 2.0 |
| `vol` | Volume | 0.1 to 10.0 |
| `pitch` | Voice pitch | -12 to 12 |
| `emotion` | Emotional tone | 'happy', 'sad', 'angry', 'fearful', 'disgusted', 'surprised', 'neutral' |

**Note**: Emotion settings are only supported by certain models ('speech-02-hd', 'speech-02-turbo', 'speech-01-turbo', 'speech-01-hd').

Sources: [src/api/tts.ts:208-271]()

## Audio Settings

Audio settings control the technical aspects of the generated audio file:

### Format Options

| Format | Description |
|--------|-------------|
| 'mp3' | Default, compressed format with good quality/size balance |
| 'wav' | Uncompressed, high-quality format |
| 'flac' | Lossless compressed format |
| 'pcm' | Raw audio data |

### Sample Rate Options

Valid sample rates (in Hz): 8000, 16000, 22050, 24000, 32000, 44100

### Bitrate Options

Valid bitrates (in bps): 64000, 96000, 128000, 160000, 192000, 224000, 256000, 320000

### Channel Options

Valid channel counts: 1 (mono), 2 (stereo)

Sources: [src/api/tts.ts:136-206]()

## Resource Modes

The TTS API supports two resource modes for handling the generated audio:

```mermaid
flowchart LR
    subgraph "Resource Mode Selection"
        Request["TTSRequest"] -->|"outputFormat parameter"| Mode{"Mode?"}
        Mode -->|"URL Mode"| URL["Return audio URL directly"]
        Mode -->|"Local Mode"| Local["Save to file system<br>Return file path"]
    end
    
    subgraph "URL Mode Processing"
        URL --> Client["MCP Client"]
        Client -->|"Use URL directly"| Audio["Play audio"]
    end
    
    subgraph "Local Mode Processing"
        Local -->|"File path"| Client2["MCP Client"]
        Client2 -->|"Read local file"| AudioLocal["Play audio"]
    end
```

Sources: [src/api/tts.ts:60-102]()

## Implementation Details

### Request Processing

The `generateSpeech` method in the TTSAPI class performs the following operations:

1. Validates that the required `text` parameter is provided
2. Determines the output file path (using the provided path or generating one)
3. Prepares the request data according to the MiniMax API structure
4. Removes undefined fields from the request
5. Sends the request to the MiniMax external API
6. Processes the response based on the selected resource mode
7. Either returns the URL or saves the audio data to a local file

### Parameter Validation

The TTSAPI class includes several validation methods to ensure that the provided parameters are within valid ranges:

- `ensureValidModel`: Validates and normalizes the model parameter
- `ensureValidSampleRate`: Ensures sample rate is a supported value
- `ensureValidBitrate`: Ensures bitrate is a supported value
- `ensureValidChannel`: Ensures channel count is supported
- `ensureValidFormat`: Validates the audio format
- `ensureValidEmotion`: Ensures emotion is valid and supported by the selected model

If an invalid value is provided, these methods will substitute the closest valid value or a default value.

Sources: [src/api/tts.ts:16-105](), [src/api/tts.ts:136-271]()

## Endpoint Details

The TTS API communicates with the MiniMax external API using the following endpoint:

- **Endpoint**: `/v1/t2a_v2`
- **Method**: POST
- **Request Format**: JSON with nested structure for voice and audio settings
- **Response Format**: JSON containing audio data (as hex string or URL)

Sources: [src/api/tts.ts:70]()

## Error Handling

The TTSAPI properly handles various error scenarios:

1. Missing required parameters (e.g., empty text)
2. Failures in API communication
3. Issues with saving audio files to the local filesystem

Errors are propagated up the call stack as exceptions, which are then handled by the MCP server and communicated back to the client in an appropriate format.

Sources: [src/api/tts.ts:17-20](), [src/api/tts.ts:75-104]()

## Integration with MCP Tools

The Text-to-Speech API is exposed to MCP clients through the `text_to_audio` tool, which allows Claude, Cursor, and other MCP clients to generate speech from text. The tool abstracts away the complexity of the underlying API and provides a simplified interface for MCP clients.

```mermaid
flowchart LR
    subgraph "MCP Client Tools"
        Tool["text_to_audio Tool"]
    end
    
    subgraph "MiniMax MCP JS API"
        TTSAPI["TTSAPI"] --> MiniMaxAPI["MiniMaxAPI"]
        MiniMaxAPI -->|"HTTP Requests"| ExternalAPI["MiniMax External API"]
    end
    
    Tool -->|"Parameters"| TTSAPI
```

Sources: [README.md:257-284]()

## Performance Considerations

- Audio file generation can be resource-intensive, particularly for long text inputs
- The API supports streaming output for certain use cases, which can reduce latency
- For applications requiring multiple TTS conversions, consider caching results when possible
- Higher quality settings (sample rate, bitrate) will result in larger files and potentially longer processing times

---

# Page: Image Generation API

# Image Generation API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/api/image.ts](src/api/image.ts)
- [src/types/index.ts](src/types/index.ts)

</details>



The Image Generation API provides a streamlined interface for generating images from text prompts using MiniMax's text-to-image models. This page documents the functionality, parameters, and usage of the Image Generation API within the MiniMax MCP JS system. For information about other media generation capabilities, see [Text-to-Speech API](#4.2) and [Video Generation API](#4.4).

## Overview

The Image Generation API allows users to create images based on text descriptions. It supports various customization options including aspect ratio selection, multiple image generation, and subject reference for character consistency. The API is accessible through the `text_to_image` tool in MCP clients like Claude Desktop and Cursor.

Sources: [README.md:285-300]()

## System Integration

The Image Generation API is implemented as part of the API Client Layer in the MiniMax MCP JS architecture. It interacts with the MiniMax external API and is exposed to MCP clients through the configured transport mode.

```mermaid
flowchart TD
    subgraph "Client Side"
        Client["MCP Client<br>(Claude/Cursor)"]
    end
    
    subgraph "MiniMax MCP JS"
        Tool["text_to_image Tool"] --> ImageAPI["ImageAPI"]
        ImageAPI --> BaseAPI["MiniMaxAPI"]
    end
    
    subgraph "External Service"
        BaseAPI -->|"POST /v1/image_generation"| ExternalAPI["MiniMax External API"]
    end
    
    Client -->|"Tool invocation"| Tool
    ExternalAPI -->|"Image URLs"| BaseAPI
    BaseAPI --> ImageAPI
    ImageAPI --> Tool
    Tool --> Client
```

Sources: [src/api/image.ts:1-16]()

## Request Parameters

The Image Generation API accepts the following parameters:

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `prompt` | string | Yes | - | Text description of the desired image |
| `model` | string | No | 'image-01' | Model version to use |
| `aspectRatio` | string | No | '1:1' | Aspect ratio of the generated image |
| `n` | number | No | 1 | Number of images to generate (1-9) |
| `promptOptimizer` | boolean | No | true | Whether to optimize the input prompt |
| `subjectReference` | string | No | - | Path to reference image or URL for character consistency |
| `outputDirectory` | string | No | - | Directory to save output files (when using local mode) |
| `outputFile` | string | No | - | Custom filename for the output (auto-generated if not provided) |

Sources: [src/types/index.ts:23-32](), [README.md:292-299]()

### Aspect Ratio Options

The following aspect ratios are supported:

- `1:1` - Square
- `16:9` - Widescreen
- `4:3` - Standard
- `3:2` - Classic
- `2:3` - Portrait
- `3:4` - Portrait
- `9:16` - Mobile
- `21:9` - Ultrawide

Sources: [README.md:294]()

## Image Generation Process

The process of generating images involves several steps, from parameter validation to resource handling:

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant ImageAPI as ImageAPI
    participant BaseAPI as MiniMaxAPI
    participant ExternalAPI as External API
    participant FileSystem as File System
    
    Client->>ImageAPI: generateImage(request)
    Note over ImageAPI: Validate parameters
    
    alt If subject reference provided
        Note over ImageAPI: Process reference image<br>(convert to data URL if local file)
    end
    
    ImageAPI->>BaseAPI: post("/v1/image_generation", data)
    BaseAPI->>ExternalAPI: HTTP Request
    ExternalAPI->>BaseAPI: Response with image_urls
    BaseAPI->>ImageAPI: Return response
    
    alt If resourceMode === "url"
        ImageAPI->>Client: Return image URLs
    else If resourceMode === "local"
        ImageAPI->>ExternalAPI: Download images
        ImageAPI->>FileSystem: Save to local files
        ImageAPI->>Client: Return file paths
    end
```

Sources: [src/api/image.ts:17-96]()

## Subject Reference Feature

The subject reference feature allows you to generate images that maintain the visual characteristics of a specific subject (person, character, object) by providing a reference image.

```mermaid
flowchart TD
    Input["Input Request"] --> HasReference{"Has Subject<br>Reference?"}
    
    HasReference -->|"No"| StandardRequest["Standard Request"]
    HasReference -->|"Yes"| IsURL{"Is URL?"}
    
    IsURL -->|"Yes"| UseDirectly["Use URL directly"]
    IsURL -->|"No"| ReadFile["Read local image file"]
    ReadFile --> ConvertBase64["Convert to Base64"]
    ConvertBase64 --> CreateDataURL["Create data URL"]
    
    UseDirectly --> AddToRequest["Add to request as<br>subject_reference"]
    CreateDataURL --> AddToRequest
    
    AddToRequest --> SendRequest["Send to API"]
    StandardRequest --> SendRequest
```

Sources: [src/api/image.ts:36-52]()

## Resource Mode Handling

The Image Generation API supports two resource modes that determine how the generated images are returned:

1. **URL Mode** (default): Returns direct URLs to the generated images
2. **Local Mode**: Downloads the images to the local filesystem and returns file paths

The resource mode can be configured through the MiniMax MCP JS configuration system. See [Configuration System](#3.1) for more details.

```mermaid
flowchart TD
    Response["API Response<br>with image_urls"] --> CheckMode{"Resource<br>Mode?"}
    
    CheckMode -->|"url"| ReturnURLs["Return image URLs directly"]
    CheckMode -->|"local"| DownloadImages["Download images"]
    
    DownloadImages --> GenerateFilenames["Generate filenames"]
    GenerateFilenames --> SaveFiles["Save to local filesystem"]
    SaveFiles --> ReturnPaths["Return local file paths"]
```

Sources: [src/api/image.ts:63-95]()

## Implementation Details

The Image Generation API is implemented in the `ImageAPI` class in [src/api/image.ts](). The main method is `generateImage`, which:

1. Validates the required parameters (prompt is mandatory)
2. Ensures the model is valid, falling back to the default if not
3. Prepares the request data with all parameters
4. Processes the subject reference if provided
5. Sends the request to the MiniMax external API
6. Handles the response based on the configured resource mode
7. Returns either URLs or local file paths

The API also includes error handling for various scenarios such as missing parameters, invalid models, non-existent reference files, and network issues.

Sources: [src/api/image.ts:1-113]()

## Usage Examples

### Basic Example

To generate a single image with default parameters:

```json
{
  "tool_name": "text_to_image",
  "tool_params": {
    "prompt": "A beautiful mountain landscape with a lake at sunset"
  }
}
```

### Multiple Images with Custom Aspect Ratio

To generate multiple images with a specific aspect ratio:

```json
{
  "tool_name": "text_to_image",
  "tool_params": {
    "prompt": "A futuristic cityscape with flying cars",
    "aspectRatio": "16:9",
    "n": 3
  }
}
```

### Using Subject Reference

To generate an image that maintains the characteristics of a specific subject:

```json
{
  "tool_name": "text_to_image",
  "tool_params": {
    "prompt": "A person in a superhero costume standing on a rooftop",
    "subjectReference": "/path/to/reference/person.jpg"
  }
}
```

Sources: [README.md:253-255]()

## Error Handling

The Image Generation API includes robust error handling for various scenarios:

- Missing required parameters (throws `MinimaxRequestError` with message "Prompt is required")
- Invalid model specification (falls back to default model)
- Non-existent reference image file (validates file existence)
- Failed API requests (propagates error with details)
- Failed image downloads (throws error with download failure details)

Sources: [src/api/image.ts:19-21](), [src/api/image.ts:90-92]()

## Best Practices

For optimal results with the Image Generation API:

1. **Detailed Prompts**: Provide detailed, descriptive prompts for better image quality
2. **Appropriate Aspect Ratio**: Choose an aspect ratio that best suits your intended use case
3. **Subject Reference**: Use high-quality reference images when using the subject reference feature
4. **Resource Mode Selection**: Use URL mode for lightweight clients, and local mode when you need to process or display the images directly

---

# Page: Video Generation API

# Video Generation API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/api/video.ts](src/api/video.ts)
- [src/types/index.ts](src/types/index.ts)

</details>



This document provides detailed technical information about the Video Generation API in the MiniMax MCP JS system. This API enables the generation of videos based on text prompts or with optional first frame images. For information about image generation functionality, see [Image Generation API](#4.3).

## API Overview

The Video Generation API provides functionality to generate videos using various models, including text-to-video (T2V), image-to-video (I2V), and specialized director models. The API handles the full lifecycle of video generation from request submission to delivery of the final video file.

```mermaid
flowchart TD
    subgraph "MCP Client Applications"
        Client["Claude Desktop/Cursor"]
    end

    subgraph "MiniMax MCP JS"
        Tool["generate_video Tool"] --> VideoService["VideoAPI"]
        VideoService --> BaseAPI["MiniMaxAPI"]
    end

    Client -->|"Request (prompt, model, etc.)"| Tool
    BaseAPI -->|"HTTP API Calls"| MiniMaxExternal["MiniMax External API"]
    MiniMaxExternal -->|"Response (video URL)"| BaseAPI
    VideoService -->|"URL or Local Path"| Client
```

Sources: [src/api/video.ts:10-144](), [README.md:302-313]()

## Request Parameters

The Video Generation API accepts the following parameters:

| Parameter | Type | Required | Description | Default |
|-----------|------|----------|-------------|---------|
| `prompt` | string | Yes | Text description for the video | - |
| `model` | string | No | Model to use for video generation | 'T2V-01' |
| `firstFrameImage` | string | No | Path to first frame image or URL | - |
| `outputDirectory` | string | No | Directory to save the output file | - |
| `outputFile` | string | No | Path to save the output file | Auto-generated |

Sources: [src/types/index.ts:34-42](), [README.md:302-313]()

### Supported Models

The API supports the following video generation models:

| Model | Description | Use Case |
|-------|-------------|----------|
| `T2V-01` | Text-to-Video standard model | General video generation from text |
| `T2V-01-Director` | Text-to-Video director model | Enhanced creative control over video generation |
| `I2V-01` | Image-to-Video standard model | Generate video from initial image |
| `I2V-01-Director` | Image-to-Video director model | Enhanced control with initial image |
| `I2V-01-live` | Image-to-Video live model | Specialized for live-like output |
| `S2V-01` | Style-to-Video model | Generate videos with specific style transfer |

Sources: [src/api/video.ts:130-143](), [README.md:309]()

## Generation Process

The video generation process involves multiple steps including task submission, status polling, and result retrieval.

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant VideoAPI as "VideoAPI"
    participant MiniMaxAPI as "MiniMax External API"
    participant FileSystem as "File System"

    Client->>VideoAPI: "generateVideo(request)"
    Note over VideoAPI: "Validate parameters"
    Note over VideoAPI: "Ensure valid model"
    
    VideoAPI->>MiniMaxAPI: "POST /v1/video_generation"
    MiniMaxAPI-->>VideoAPI: "Return task_id"
    
    loop "Poll until completion (max 30 attempts)"
        VideoAPI->>MiniMaxAPI: "GET /v1/query/video_generation?task_id=xyz"
        MiniMaxAPI-->>VideoAPI: "Return status"
        Note over VideoAPI: "If status = 'Success', break loop"
    end
    
    VideoAPI->>MiniMaxAPI: "GET /v1/files/retrieve?file_id=xyz"
    MiniMaxAPI-->>VideoAPI: "Return download_url"
    
    alt "URL Resource Mode"
        VideoAPI-->>Client: "Return download_url"
    else "Local Resource Mode"
        VideoAPI->>MiniMaxAPI: "Download video from URL"
        VideoAPI->>FileSystem: "Save video to disk"
        VideoAPI-->>Client: "Return local file path"
    end
```

Sources: [src/api/video.ts:17-127]()

## Resource Modes

The API supports two resource handling modes that determine how the generated video is delivered.

```mermaid
flowchart TD
    Request["Video Generation Request"] --> VideoAPI["VideoAPI.generateVideo()"]
    VideoAPI --> ResourceMode{"Resource Mode?"}
    
    ResourceMode -->|"RESOURCE_MODE_URL"| ReturnURL["Return download URL directly"]
    ResourceMode -->|"RESOURCE_MODE_LOCAL"| Download["Download video to local storage"]
    
    Download --> SaveFile["Save to file system"]
    SaveFile --> ReturnPath["Return local file path"]
    
    ReturnURL --> Client["Client Application"]
    ReturnPath --> Client
```

Sources: [src/api/video.ts:97-127]()

## Technical Implementation

The `VideoAPI` class handles video generation requests and is responsible for:

1. **Parameter validation**: Ensures the `prompt` parameter is provided and not empty.
2. **Model validation**: Verifies the requested model is valid or falls back to the default.
3. **First frame image processing**: If provided, processes the image (local file or URL) for submission.
4. **Task submission**: Submits the video generation task to the MiniMax API.
5. **Status polling**: Continuously checks the task status until completion (success or failure).
6. **Result retrieval**: Retrieves the generated video URL upon successful completion.
7. **Resource handling**: Returns the URL directly or downloads and saves the video locally based on the configured resource mode.

Key implementation details:
- The API uses a polling mechanism with exponential backoff to check task status.
- Maximum 30 retries with 20-second intervals (10 minutes total wait time).
- For local resource mode, the API handles the downloading and saving of the video file.

Sources: [src/api/video.ts:17-127](), [src/api/video.ts:130-143]()

## Error Handling

The `VideoAPI` implements comprehensive error handling for various failure scenarios:

| Error Scenario | Error Message | Handling |
|----------------|---------------|----------|
| Missing prompt | "Prompt is required" | Validation before API call |
| Invalid first frame image | "First frame image file does not exist" | File existence check |
| Task submission failure | Error from API response | Propagated to caller |
| Task processing failure | "Video generation task failed" | Status monitoring |
| Download failure | "Failed to download or save video" | Local file handling |

All errors are wrapped in a `MinimaxRequestError` for consistent error handling throughout the application.

Sources: [src/api/video.ts:19-20](), [src/api/video.ts:71-73](), [src/api/video.ts:118-126]()

## Integration with MCP Tools

The Video Generation API is exposed through the `generate_video` tool in the MCP protocol. This allows Claude Desktop, Cursor, and other MCP clients to use video generation capabilities.

```mermaid
flowchart LR
    subgraph "MCP Client"
        Claude["Claude Desktop"]
        Cursor["Cursor"]
        OtherClients["Other MCP Clients"]
    end
    
    subgraph "MiniMax MCP JS"
        Tool["generate_video Tool"]
        subgraph "API Layer"
            VideoAPI["VideoAPI"]
            BaseAPI["MiniMaxAPI"]
        end
    end
    
    Claude -->|"Use Tool"| Tool
    Cursor -->|"Use Tool"| Tool
    OtherClients -->|"Use Tool"| Tool
    
    Tool -->|"Call"| VideoAPI
    VideoAPI -->|"HTTP Requests"| BaseAPI
    BaseAPI -->|"API Calls"| ExternalAPI["MiniMax External API"]
```

Sources: [README.md:302-313]()

## Example Usage

When using the VideoAPI directly:

```javascript
// Example of using the VideoAPI directly
const videoAPI = new VideoAPI(miniMaxAPI);
const result = await videoAPI.generateVideo({
  prompt: "A cat playing with a ball of yarn",
  model: "T2V-01-Director",
  outputDirectory: "/path/to/output"
});
// result will be URL or local file path depending on resource mode
```

When using through the MCP tool interface (for Claude or Cursor):

```json
{
  "name": "generate_video",
  "parameters": {
    "prompt": "A cat playing with a ball of yarn",
    "model": "T2V-01-Director"
  }
}
```

Sources: [README.md:249-251]()

---

# Page: Voice Cloning API

# Voice Cloning API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/api/voice-clone.ts](src/api/voice-clone.ts)
- [src/types/index.ts](src/types/index.ts)
- [src/utils/file.ts](src/utils/file.ts)

</details>



The Voice Cloning API provides functionality for creating custom synthetic voices based on uploaded audio samples. This component is part of the MiniMax MCP JS library and enables applications to clone voices for later use with the Text-to-Speech API. For information about using the cloned voices for text-to-speech, see [Text-to-Speech API](#4.2).

## Overview

The Voice Cloning API allows users to upload an audio file and create a custom voice model that mimics the speaking style, tone, and characteristics of the provided sample. Once created, these cloned voices can be referenced by their `voiceId` in subsequent text-to-speech operations.

```mermaid
flowchart LR
    subgraph "Voice Cloning Process"
        A["Audio Sample"] --> B["Upload Process"]
        B --> C["Voice Cloning"]
        C --> D["Voice Model"]
        D --> E["Demo Audio"]
        D --> F["Voice ID"]
    end
    F --> G["Use in TTS"]
```

Sources: [src/api/voice-clone.ts:1-149]()

## Architecture

The Voice Cloning API integrates with the broader MiniMax MCP JS system as follows:

```mermaid
flowchart TD
    subgraph "Client Layer"
        MCP["MCP Client<br>(Claude/Cursor)"]
        MCP -->|"voice_clone tool"| MCPServer
    end
    
    subgraph "Server Layer"
        MCPServer["MCPServer"]
        MCPServer --> MediaService["MediaService"]
        MediaService --> VoiceCloneAPI["VoiceCloneAPI"]
    end
    
    subgraph "API Layer"
        VoiceCloneAPI -->|"/v1/files/upload"| MiniMaxAPI["MiniMaxAPI"]
        VoiceCloneAPI -->|"/v1/voice_clone"| MiniMaxAPI
    end
    
    MiniMaxAPI -->|"HTTP Requests"| ExternalAPI["MiniMax External API"]
```

Sources: [src/api/voice-clone.ts:10-15]()

## Implementation Details

### Core Components

The voice cloning functionality is implemented through the `VoiceCloneAPI` class, which handles the end-to-end process of voice cloning:

```mermaid
classDiagram
    class VoiceCloneAPI {
        -api: MiniMaxAPI
        +constructor(api: MiniMaxAPI)
        +cloneVoice(request: VoiceCloneRequest): Promise~string~
    }
    
    class VoiceCloneRequest {
        +audioFile: string
        +voiceId: string
        +text?: string
        +name?: string
        +description?: string
        +outputDirectory?: string
        +isUrl?: boolean
    }
    
    VoiceCloneAPI --> MiniMaxAPI: uses
    VoiceCloneAPI ..> VoiceCloneRequest: processes
```

Sources: [src/api/voice-clone.ts:10-149](), [src/types/index.ts:44-52]()

### Voice Cloning Process

The voice cloning process involves several steps:

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant VCloneAPI as VoiceCloneAPI
    participant MiniMaxAPI as MiniMaxAPI
    participant FileUtils as File Utilities
    participant ExternalAPI as External MiniMax API
    
    Client->>VCloneAPI: cloneVoice(request)
    Note over VCloneAPI: Validate parameters
    
    alt Process input file
        alt isUrl=true
            VCloneAPI->>ExternalAPI: Download from URL
            ExternalAPI-->>VCloneAPI: File stream
        else isUrl=false
            VCloneAPI->>FileUtils: processInputFile()
            FileUtils-->>VCloneAPI: Local file data
        end
    end
    
    VCloneAPI->>MiniMaxAPI: POST /v1/files/upload
    MiniMaxAPI->>ExternalAPI: Upload request
    ExternalAPI-->>MiniMaxAPI: file_id
    MiniMaxAPI-->>VCloneAPI: file_id
    
    VCloneAPI->>MiniMaxAPI: POST /v1/voice_clone
    MiniMaxAPI->>ExternalAPI: Clone request
    ExternalAPI-->>MiniMaxAPI: Clone response
    MiniMaxAPI-->>VCloneAPI: Demo audio URL
    
    alt resourceMode=url
        VCloneAPI-->>Client: Return audio URL
    else resourceMode=local
        VCloneAPI->>ExternalAPI: Download demo audio
        ExternalAPI-->>VCloneAPI: Audio data
        VCloneAPI->>FileUtils: Save to local file
        VCloneAPI-->>Client: Return voice ID and file path
    end
```

Sources: [src/api/voice-clone.ts:17-148]()

## Parameters

The Voice Cloning API accepts the following parameters through the `VoiceCloneRequest` interface:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `audioFile` | string | Yes | Path to local audio file or URL of audio file to clone |
| `voiceId` | string | Yes | Unique identifier for the cloned voice |
| `text` | string | No | Optional text to generate a demo audio using the cloned voice |
| `name` | string | No | Optional name for the cloned voice |
| `description` | string | No | Optional description for the cloned voice |
| `outputDirectory` | string | No | Directory to save the demo audio file (in local mode) |
| `isUrl` | boolean | No | Whether the audioFile is a URL (true) or local path (false) |

Sources: [src/types/index.ts:44-52]()

### Parameter Validation

The API validates required parameters before processing:

- `audioFile` must be provided and must be accessible (either a valid URL or an existing local file)
- `voiceId` must be provided as a unique identifier for the cloned voice

If validation fails, a `MinimaxRequestError` is thrown with an appropriate error message.

Sources: [src/api/voice-clone.ts:19-25]()

## File Handling

The Voice Cloning API uses utility functions from the file module to process input and output files:

| Function | Purpose |
|----------|---------|
| `processInputFile` | Validates and normalizes input file paths |
| `buildOutputFile` | Constructs appropriate output file paths based on configuration |

In local resource mode, demo audio files are downloaded and saved to the configured output directory with a randomized suffix to prevent filename collisions.

Sources: [src/utils/file.ts:57-73](), [src/api/voice-clone.ts:121-137]()

## Resource Modes

The Voice Cloning API supports two resource modes that determine how output resources are handled:

- **URL Mode (`RESOURCE_MODE_URL`)**: Returns URLs directly to the client
- **Local Mode (`RESOURCE_MODE_LOCAL`)**: Downloads resources, saves them locally, and returns file paths

The resource mode is determined by the configuration and affects how demo audio files are returned to the client.

Sources: [src/api/voice-clone.ts:115-118]()

## Usage Flow

The typical usage flow for voice cloning involves:

```mermaid
flowchart TD
    A["1. Prepare audio sample<br>(clear voice recording)"] --> B["2. Configure voice_clone<br>request parameters"]
    B --> C["3. Execute voice_clone tool"]
    C --> D["4. Receive voice ID"]
    D --> E["5. Use voice ID in<br>text_to_audio requests"]
```

Sources: [README.md:314-325]()

## Example Usage

When integrated with MCP clients like Claude Desktop or Cursor, the Voice Cloning API is exposed through the `voice_clone` tool. Here's an example of how the tool is used:

1. Prepare an audio sample with clear speech from the voice you want to clone
2. Configure the tool with required parameters:
   - `audioFile`: Path to the audio file or URL
   - `voiceId`: A unique identifier for your cloned voice
3. Optionally add demo text to test the cloned voice
4. Execute the tool and receive the voice ID
5. Use the voice ID in subsequent text-to-speech operations

The voice cloning tool will return either a URL to a demo audio (in URL mode) or the path to a downloaded demo audio file (in local mode), along with the voice ID that can be used for future text-to-speech operations.

Sources: [README.md:246-247](), [README.md:314-325]()

## Error Handling

The Voice Cloning API implements robust error handling for various potential issues:

- Missing required parameters
- Invalid or inaccessible audio files
- Network errors during file upload or download
- API errors from the external MiniMax service

All errors are wrapped in a `MinimaxRequestError` with descriptive error messages to help diagnose and resolve issues.

Sources: [src/api/voice-clone.ts:142-147]()

---

# Page: Tools Reference

# Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/mcp-rest-server.ts](src/mcp-rest-server.ts)
- [src/mcp-server.ts](src/mcp-server.ts)

</details>



## Purpose and Scope

This document provides comprehensive documentation of all tools available in the MiniMax MCP JS library. These tools enable MCP clients (like Claude Desktop and Cursor) to interface with MiniMax's media generation capabilities, including text-to-speech, image generation, video generation, and voice cloning.

For information about the API layer that powers these tools, see [API Layer](#4). For integration with MCP clients, see [Integration with MCP Clients](#6).

## Tools Overview

MiniMax MCP JS exposes a set of powerful media generation tools through the Model Context Protocol (MCP). These tools serve as the interface between MCP clients and the MiniMax API services.

```mermaid
flowchart TD
    subgraph "MCP Clients"
        Claude["Claude Desktop"]
        Cursor["Cursor"]
        OtherClients["Other MCP Clients"]
    end
    
    Claude -->|"Uses"| MCPTools
    Cursor -->|"Uses"| MCPTools
    OtherClients -->|"Uses"| MCPTools
    
    subgraph "MiniMax MCP JS"
        MCPTools["MCP Tools"]
        MCPTools -->|"Contains"| TextToAudio["text_to_audio"]
        MCPTools -->|"Contains"| ListVoices["list_voices"]
        MCPTools -->|"Contains"| PlayAudio["play_audio"]
        MCPTools -->|"Contains"| TextToImage["text_to_image"]
        MCPTools -->|"Contains"| GenerateVideo["generate_video"]
        MCPTools -->|"Contains"| VoiceClone["voice_clone"]
        MCPTools -->|"Contains"| ImageToVideo["image_to_video"]
    end
    
    TextToAudio -->|"Uses"| TTSAPI["TTSAPI"]
    ListVoices -->|"Uses"| VoiceAPI["VoiceAPI"]
    TextToImage -->|"Uses"| ImageAPI["ImageAPI"]
    GenerateVideo -->|"Uses"| VideoAPI["VideoAPI"]
    VoiceClone -->|"Uses"| VoiceCloneAPI["VoiceCloneAPI"]
    ImageToVideo -->|"Uses"| VideoAPI["VideoAPI"]
    
    subgraph "MiniMax API"
        TTSAPI
        VoiceAPI
        ImageAPI
        VideoAPI
        VoiceCloneAPI
    end
```

Sources: [src/mcp-server.ts:46-85](), [src/mcp-rest-server.ts:196-286](), [README.md:257-316]()

## Tool Registration and Implementation

Tools are registered in the MCP server and exposed through different transport modes (STDIO, REST, SSE). Each tool has a name, description, parameter schema, and implementation function.

```mermaid
sequenceDiagram
    participant Client as "MCP Client (Claude/Cursor)"
    participant Server as "MCP Server (MCPServer/MCPRestServer)"
    participant API as "API Layer (MiniMaxAPI/TTSAPI/etc.)"
    participant External as "MiniMax External API"
    
    Client->>Server: Call Tool Request
    Note over Server: Extract parameters and validate
    Server->>API: Forward to appropriate API service
    API->>External: Make HTTP request
    External->>API: Return response
    
    alt Resource Mode: URL
        API->>Server: Return URL directly
        Server->>Client: Return URL
    else Resource Mode: Local
        API->>Server: Download and save file locally
        Server->>Client: Return local file path
    end
```

Sources: [src/mcp-server.ts:97-108](), [src/mcp-rest-server.ts:196-286]()

## Available Tools

The following tools are available for use:

### text_to_audio

Converts text to speech audio using MiniMax's TTS service.

#### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| text | string | Yes | - | Text to convert to audio |
| model | string | No | speech-02-hd | Model version to use |
| voiceId | string | No | male-qn-qingse | Voice ID to use |
| speed | number | No | 1.0 | Speech speed (0.5-2.0) |
| vol | number | No | 1.0 | Volume (0.1-10.0) |
| pitch | number | No | 0 | Pitch (-12 to 12) |
| emotion | string | No | happy | Emotion (happy, sad, angry, fearful, disgusted, surprised, neutral) |
| format | string | No | mp3 | Audio format (mp3, pcm, flac, wav) |
| sampleRate | number | No | 32000 | Sample rate in Hz (8000, 16000, 22050, 24000, 32000, 44100) |
| bitrate | number | No | 128000 | Bitrate in bps (64000-320000) |
| channel | number | No | 1 | Audio channels (1 or 2) |
| languageBoost | string | No | auto | Language boost setting |
| latexRead | boolean | No | false | Enable LaTeX formula reading |
| pronunciationDict | object | No | - | Pronunciation dictionary |
| stream | boolean | No | false | Enable streaming output |
| subtitleEnable | boolean | No | false | Enable subtitle generation |
| outputDirectory | string | No | - | Directory to save the output file |
| outputFile | string | No | - | Path to save the output file (auto-generated if not provided) |

#### Response

Based on the resource mode configuration:
- In URL mode: Returns a URL to the generated audio file
- In Local mode: Returns a local file path where the audio is saved

Sources: [src/mcp-server.ts:114-237](), [src/mcp-rest-server.ts:205-220](), [README.md:260-283]()

### list_voices

Lists all available voices for text-to-speech.

#### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| voiceType | string | No | all | Type of voices to list. Options: all, system, voice_cloning |

#### Response

Returns a list of available voices separated into system voices and cloned voices.

Sources: [src/mcp-server.ts:242-278](), [src/mcp-rest-server.ts:223-228]()

### play_audio

Plays an audio file. This is primarily used in local environments.

#### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| inputFilePath | string | Yes | - | Path to the audio file to play |
| isUrl | boolean | No | false | Whether the audio file is a URL |

#### Response

Returns a message indicating the audio is playing.

Sources: [src/mcp-server.ts:283-316](), [src/mcp-rest-server.ts:230-235]()

### text_to_image

Generates images based on text prompts.

#### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| prompt | string | Yes | - | Text prompt for image generation |
| model | string | No | image-01 | Model to use |
| aspectRatio | string | No | 1:1 | Aspect ratio (1:1, 16:9, 4:3, 3:2, 2:3, 3:4, 9:16, 21:9) |
| n | number | No | 1 | Number of images to generate (1-9) |
| promptOptimizer | boolean | No | true | Whether to optimize the prompt |
| subjectReference | string | No | - | Path to local image file or URL for character reference |
| outputDirectory | string | No | - | Directory to save the output file |
| outputFile | string | No | - | Path to save the output file (auto-generated if not provided) |

#### Response

Based on the resource mode configuration:
- In URL mode: Returns URLs to the generated images
- In Local mode: Returns local file paths where the images are saved

Sources: [src/mcp-server.ts:322-385](), [src/mcp-rest-server.ts:238-248](), [README.md:285-300]()

### generate_video

Generates videos based on text prompts.

#### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| prompt | string | Yes | - | Text prompt for video generation |
| model | string | No | T2V-01 | Model to use (T2V-01, T2V-01-Director, I2V-01, I2V-01-Director, I2V-01-live, S2V-01) |
| firstFrameImage | string | No | - | Path to first frame image (required for I2V models) |
| outputDirectory | string | No | - | Directory to save the output file |
| outputFile | string | No | - | Path to save the output file (auto-generated if not provided) |

#### Response

Based on the resource mode configuration:
- In URL mode: Returns a URL to the generated video
- In Local mode: Returns a local file path where the video is saved

Sources: [src/mcp-server.ts:390-577](), [src/mcp-rest-server.ts:251-281](), [README.md:302-313]()

### voice_clone

Clones a voice from an audio file.

#### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| audioFile | string | Yes | - | Path to audio file or URL |
| voiceId | string | Yes | - | Voice ID to use for cloning |
| text | string | No | - | Text for demo audio |
| outputDirectory | string | No | - | Directory to save the output file |
| isUrl | boolean | No | false | Whether the audio file is a URL |

#### Response

Returns information about the voice cloning process and any demo audio generated.

**Note:** Voice cloning requires real-name verification on the MiniMax platform for security and compliance purposes.

Sources: [src/mcp-server.ts:457-512](), [src/mcp-rest-server.ts:262-270](), [README.md:315-325]()

### image_to_video

Generates videos based on an initial image.

#### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| prompt | string | Yes | - | Text prompt for video generation |
| firstFrameImage | string | Yes | - | Path to first frame image or URL |
| model | string | No | I2V-01 | Model to use (I2V-01, I2V-01-Director, I2V-01-live) |
| outputDirectory | string | No | - | Directory to save the output file |
| outputFile | string | No | - | Path to save the output file (auto-generated if not provided) |

#### Response

Based on the resource mode configuration:
- In URL mode: Returns a URL to the generated video
- In Local mode: Returns a local file path where the video is saved

Sources: [src/mcp-server.ts:517-577](), [src/mcp-rest-server.ts:273-281]()

## Tool Implementation Architecture

The following diagram shows how tools are implemented in the codebase:

```mermaid
classDiagram
    class MCPServer {
        -server: McpServer
        -config: Config
        -api: MiniMaxAPI
        -ttsApi: TTSAPI
        -imageApi: ImageAPI
        -videoApi: VideoAPI
        -voiceCloneApi: VoiceCloneAPI
        -voiceApi: VoiceAPI
        +registerTextToAudioTool()
        +registerListVoicesTool()
        +registerPlayAudioTool()
        +registerTextToImageTool()
        +registerGenerateVideoTool()
        +registerVoiceCloneTool()
        +registerImageToVideoTool()
    }
    
    class MCPRestServer {
        -server: Server
        -mcpServer: McpServer
        -config: Config
        -api: MiniMaxAPI
        -mediaService: MediaService
        +handleTextToAudio()
        +handleListVoices()
        +handlePlayAudio()
        +handleTextToImage()
        +handleGenerateVideo()
        +handleVoiceClone()
        +handleImageToVideo()
    }
    
    class MediaService {
        -api: MiniMaxAPI
        +generateSpeech()
        +listVoices()
        +generateImage()
        +generateVideo()
        +cloneVoice()
    }
    
    class MiniMaxAPI {
        -config: Config
        +makeRequest()
    }
    
    class TTSAPI {
        -api: MiniMaxAPI
        +generateSpeech()
    }
    
    class ImageAPI {
        -api: MiniMaxAPI
        +generateImage()
    }
    
    class VideoAPI {
        -api: MiniMaxAPI
        +generateVideo()
    }
    
    class VoiceCloneAPI {
        -api: MiniMaxAPI
        +cloneVoice()
    }
    
    class VoiceAPI {
        -api: MiniMaxAPI
        +listVoices()
    }
    
    MCPServer --> MiniMaxAPI
    MCPServer --> TTSAPI
    MCPServer --> ImageAPI
    MCPServer --> VideoAPI
    MCPServer --> VoiceCloneAPI
    MCPServer --> VoiceAPI
    
    MCPRestServer --> MiniMaxAPI
    MCPRestServer --> MediaService
    
    MediaService --> TTSAPI
    MediaService --> ImageAPI
    MediaService --> VideoAPI
    MediaService --> VoiceCloneAPI
    MediaService --> VoiceAPI
    
    TTSAPI --> MiniMaxAPI
    ImageAPI --> MiniMaxAPI
    VideoAPI --> MiniMaxAPI
    VoiceCloneAPI --> MiniMaxAPI
    VoiceAPI --> MiniMaxAPI
```

Sources: [src/mcp-server.ts:46-78](), [src/mcp-rest-server.ts:34-653]()

## Common Output Formats

All tools support two resource modes that affect how the output is returned:

### URL Mode

In URL mode (`RESOURCE_MODE_URL`), tools return URLs pointing to the generated resources on MiniMax's servers.

### Local Mode

In Local mode (`RESOURCE_MODE_LOCAL`), tools download the resources to the local file system and return file paths.

```mermaid
flowchart TD
    subgraph "Response Handling"
        ToolCall["Tool Call<br>e.g., text_to_audio"]
        ToolCall --> APIResponse["API Response<br>(contains URLs)"]
        APIResponse --> ResourceMode{"Resource Mode?"}
        
        ResourceMode -->|"URL"| ReturnURLs["Return URLs directly"]
        ResourceMode -->|"Local"| DownloadFiles["Download Files"]
        
        DownloadFiles --> SaveToFileSystem["Save to File System"]
        SaveToFileSystem --> ReturnFilePaths["Return File Paths"]
    end
```

Sources: [src/mcp-server.ts:201-225](), [src/mcp-server.ts:351-373](), [src/mcp-server.ts:420-439](), [src/mcp-server.ts:546-565]()

## Usage Examples

### Text-to-Speech Example

```
Tool: text_to_audio
Parameters:
- text: "Welcome to MiniMax text-to-speech service."
- voiceId: "female-shaonv"
- model: "speech-02-hd"
- speed: 1.2
- emotion: "happy"
```

### Image Generation Example

```
Tool: text_to_image
Parameters:
- prompt: "A scenic mountain landscape with a lake and sunset"
- aspectRatio: "16:9"
- n: 2
```

### Video Generation Example

```
Tool: generate_video
Parameters:
- prompt: "A camera zooms out to reveal a futuristic cityscape with flying cars"
- model: "T2V-01-Director"
```

### Voice Cloning Example

```
Tool: voice_clone
Parameters:
- voiceId: "my-custom-voice"
- audioFile: "/path/to/voice-sample.mp3"
- text: "This is my cloned voice speaking."
```

Sources: [README.md:260-325]()

## Common Parameters

Several parameters appear across multiple tools:

- **outputDirectory**: Directory to save output files when in local mode
- **outputFile**: Custom filename for the output file
- **model**: Which model version to use for the generation

When not specified, output filenames are automatically generated based on the input parameters and current timestamp.

Sources: [src/mcp-server.ts:148-200](), [src/mcp-server.ts:345-348](), [src/mcp-server.ts:413-416](), [src/mcp-server.ts:537-541]()

---

# Page: text_to_audio Tool

# text_to_audio Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/api/tts.ts](src/api/tts.ts)
- [src/mcp-server.ts](src/mcp-server.ts)

</details>



The `text_to_audio` tool enables conversion of text to speech using MiniMax's text-to-speech API. It supports various voice options, speech parameters, and audio format configurations. This page documents how to use the tool, its parameters, and implementation details.

For information about other media generation tools, see [Tools Reference](#5).

## Overview

The `text_to_audio` tool allows Claude and other MCP clients to generate speech from text using MiniMax's advanced text-to-speech models. It supports multiple voice options, emotional tones, and fine-grained control over audio quality parameters.

```mermaid
flowchart LR
    subgraph "MCP Client"
        Client["Claude/Cursor"]
    end
    
    subgraph "MiniMax MCP JS"
        MCPServer["MCP Server"]
        TTSAPI["TTSAPI"]
    end
    
    subgraph "MiniMax External API"
        TTS["Text-to-Speech API"]
    end
    
    Client -->|"text_to_audio request"| MCPServer
    MCPServer -->|"generateSpeech() call"| TTSAPI
    TTSAPI -->|"POST /v1/t2a_v2"| TTS
    TTS -->|"audio data"| TTSAPI
    TTSAPI -->|"URL or file path"| MCPServer
    MCPServer -->|"Response"| Client
```

Sources: [src/mcp-server.ts:113-237](), [src/api/tts.ts:1-272]()

## Basic Usage

When used in an MCP client like Claude Desktop or Cursor, the tool can be invoked by selecting it from the tool menu or by typing `/tool text_to_audio` followed by the required parameters.

Here's a simple example request:

```
/tool text_to_audio {
  "text": "Hello, this is a text to speech test.",
  "voiceId": "female-qn-qingse"
}
```

The tool will return either a URL to the generated audio (in URL mode) or a file path to the saved audio file (in local mode).

Sources: [README.md:257-284]()

## Parameters Reference

The `text_to_audio` tool accepts the following parameters:

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `text` | string | Yes | - | Text to convert to speech |
| `model` | string | No | speech-02-hd | TTS model to use |
| `voiceId` | string | No | male-qn-qingse | Voice identifier |
| `speed` | number | No | 1.0 | Speech speed (0.5-2.0) |
| `vol` | number | No | 1.0 | Volume (0.1-10.0) |
| `pitch` | number | No | 0 | Pitch adjustment (-12 to 12) |
| `emotion` | string | No | happy | Emotional tone |
| `format` | string | No | mp3 | Audio format |
| `sampleRate` | number | No | 32000 | Sample rate in Hz |
| `bitrate` | number | No | 128000 | Bitrate in bps |
| `channel` | number | No | 1 | Audio channels (1 or 2) |
| `languageBoost` | string | No | auto | Language boost setting |
| `latexRead` | boolean | No | false | Enable LaTeX formula reading |
| `pronunciationDict` | object | No | - | Pronunciation dictionary |
| `stream` | boolean | No | false | Enable streaming output |
| `subtitleEnable` | boolean | No | false | Enable subtitle generation |
| `outputDirectory` | string | No | - | Directory to save the output file |
| `outputFile` | string | No | - | Output filename (auto-generated if not provided) |

Sources: [src/mcp-server.ts:118-150](), [README.md:265-284]()

### Parameter Details

#### Model Options

Available model options:

| Model | Description |
|-------|-------------|
| `speech-02-hd` | High-definition model (default) |
| `speech-02-turbo` | Faster processing model |
| `speech-01-hd` | Legacy high-definition model |
| `speech-01-turbo` | Legacy faster processing model |
| `speech-01-240228` | Legacy model (Feb 28, 2024 version) |
| `speech-01-turbo-240228` | Legacy faster model (Feb 28, 2024 version) |

Sources: [src/api/tts.ts:211-212]()

#### Emotion Options

Emotion parameter is only supported by models: `speech-02-hd`, `speech-02-turbo`, `speech-01-turbo`, `speech-01-hd`. Available options:

- `happy` (default)
- `sad`
- `angry`
- `fearful`
- `disgusted`
- `surprised`
- `neutral`

Sources: [src/api/tts.ts:249-252]()

#### Audio Format Options

Available format options:
- `mp3` (default)
- `pcm`
- `flac`
- `wav`

Sources: [src/api/tts.ts:230]()

#### Sample Rate Options

Valid sample rates (Hz):
- 8000
- 16000
- 22050
- 24000
- 32000 (default)
- 44100

Sources: [src/api/tts.ts:139]()

#### Bitrate Options

Valid bitrates (bps):
- 64000
- 96000
- 128000 (default)
- 160000
- 192000
- 224000
- 256000
- 320000

Sources: [src/api/tts.ts:163]()

## System Architecture

The `text_to_audio` tool is implemented as part of the MCP server and uses the TTSAPI to interact with MiniMax's external API. The following diagram shows the architecture and request flow:

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant MCPServer as "MCPServer (text_to_audio tool)"
    participant TTSAPI as "TTSAPI"
    participant MiniMaxAPI as "MiniMaxAPI"
    participant ExternalAPI as "MiniMax External API"
    participant FileSystem as "File System"
    
    Client->>MCPServer: Invoke text_to_audio with parameters
    
    MCPServer->>MCPServer: Validate parameters
    MCPServer->>MCPServer: Set defaults if needed
    MCPServer->>MCPServer: Get configuration
    
    MCPServer->>TTSAPI: generateSpeech(request)
    
    TTSAPI->>TTSAPI: Validate text
    TTSAPI->>TTSAPI: Prepare output file path
    TTSAPI->>TTSAPI: Build API request data
    
    TTSAPI->>MiniMaxAPI: post('/v1/t2a_v2', requestData)
    MiniMaxAPI->>ExternalAPI: HTTP POST Request
    ExternalAPI->>MiniMaxAPI: Response with audio data
    MiniMaxAPI->>TTSAPI: Return response
    
    alt URL Mode (resourceMode = url)
        TTSAPI->>MCPServer: Return audio URL
        MCPServer->>Client: Return success with URL
    else Local Mode (resourceMode = local)
        TTSAPI->>FileSystem: Save audio to file
        TTSAPI->>MCPServer: Return file path
        MCPServer->>Client: Return success with file path
    end
```

Sources: [src/mcp-server.ts:114-236](), [src/api/tts.ts:16-105]()

## Resource Modes

The `text_to_audio` tool supports two resource modes that determine how the generated audio is delivered:

1. **URL Mode** (default): Returns a URL to the generated audio hosted on MiniMax servers
2. **Local Mode**: Downloads the audio file and saves it locally, returning the file path

The resource mode is controlled by the `MINIMAX_RESOURCE_MODE` environment variable or the `resourceMode` configuration parameter.

```mermaid
flowchart TD
    Start["text_to_audio request"] --> Config{"Check resourceMode"}
    
    Config -->|"URL Mode"| APICall["Call MiniMax API"]
    Config -->|"Local Mode"| APICall
    
    APICall --> ResponseCheck{"Check Response"}
    
    ResponseCheck -->|"URL Mode"| ReturnURL["Return audio URL to client"]
    ResponseCheck -->|"Local Mode"| ProcessAudio["Process audio data"]
    
    ProcessAudio --> SaveFile["Save to local file"]
    SaveFile --> ReturnPath["Return file path to client"]
```

Sources: [src/mcp-server.ts:192-223](), [src/api/tts.ts:77-101]()

## Implementation Details

### Request Processing

When a `text_to_audio` request is received, the system:

1. Validates the required parameters
2. Sets default values for missing optional parameters
3. Determines the output format (URL or local file)
4. Generates an output filename if not provided
5. Builds a request for the MiniMax API
6. Processes the response and returns either a URL or file path

Sources: [src/mcp-server.ts:152-234]()

### API Request Structure

The request to the MiniMax API is structured as follows:

```
{
  "model": "speech-02-hd",
  "text": "Text to convert to speech",
  "voice_setting": {
    "voice_id": "male-qn-qingse",
    "speed": 1.0,
    "vol": 1.0,
    "pitch": 0,
    "emotion": "happy"
  },
  "audio_setting": {
    "sample_rate": 32000,
    "bitrate": 128000,
    "format": "mp3",
    "channel": 1
  },
  "language_boost": "auto",
  "latex_read": false,
  "subtitle_enable": false
}
```

Sources: [src/api/tts.ts:37-58]()

### Parameter Validation

The TTSAPI class includes several validation methods to ensure parameters are within valid ranges:

- `ensureValidSampleRate()`: Validates and corrects sample rate values
- `ensureValidBitrate()`: Validates and corrects bitrate values
- `ensureValidChannel()`: Validates and corrects channel values
- `ensureValidModel()`: Validates and corrects model values
- `ensureValidFormat()`: Validates and corrects format values
- `ensureValidEmotion()`: Validates and corrects emotion values based on model compatibility

If a parameter is invalid, these methods will automatically select the closest valid value or the default value.

Sources: [src/api/tts.ts:137-271]()

## Advanced Features

### LaTeX Reading

The `latexRead` parameter enables reading of LaTeX mathematical formulas in the text. When enabled, the TTS engine will attempt to read mathematical expressions in a more natural way.

### Pronunciation Dictionary

The `pronunciationDict` parameter allows specifying custom pronunciations for specific words or phrases. This is useful for proper nouns, technical terms, or words with ambiguous pronunciation.

### Streaming

The `stream` parameter enables streaming output, which is useful for longer texts where you want to start playback before the entire audio is generated.

### Subtitle Generation

The `subtitleEnable` parameter enables generation of subtitles synchronized with the audio, which can be useful for accessibility or multimedia applications.

Sources: [src/api/tts.ts:54-57]()

## Example Usage

### Basic Example

```json
{
  "text": "Hello, this is a test of the text to speech system.",
  "voiceId": "female-qn-qingse"
}
```

### Advanced Example

```json
{
  "text": "This is a more advanced example with custom parameters.",
  "model": "speech-02-hd",
  "voiceId": "male-qn-qingse",
  "speed": 1.2,
  "emotion": "excited",
  "format": "wav",
  "sampleRate": 44100,
  "bitrate": 256000,
  "outputFile": "custom_speech_example"
}
```

## Troubleshooting

### Common Issues

1. **Missing API Key**: Ensure that `MINIMAX_API_KEY` is set correctly in your environment or configuration.
2. **Invalid Model**: If you specify an invalid model, the system will fall back to the default `speech-02-hd`.
3. **Invalid Parameters**: Parameters outside valid ranges will be automatically adjusted to the closest valid value.
4. **File Permission Issues**: When using local mode, ensure the output directory is writable.

### Error Handling

The tool returns detailed error messages that describe what went wrong during processing. Common error types include:

- Missing required parameters
- API authentication errors
- Network connectivity issues
- File system errors when saving locally

Sources: [src/mcp-server.ts:225-234](), [src/api/tts.ts:102-104]()

## Related Tools

For other audio-related tools, see:
- [list_voices Tool](#5.x) - Lists available voices for text-to-speech
- [play_audio Tool](#5.x) - Plays audio files through the client
- [voice_clone Tool](#5.4) - Creates custom voices for text-to-speech

---

# Page: text_to_image Tool

# text_to_image Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/api/image.ts](src/api/image.ts)
- [src/mcp-server.ts](src/mcp-server.ts)

</details>



The `text_to_image` tool enables the generation of images from text prompts using MiniMax's image generation APIs. This tool is part of the MiniMax MCP JS library and can be used with MCP clients such as Claude Desktop and Cursor to create images directly from natural language descriptions.

Sources: [src/mcp-server.ts:321-385](), [README.md:286-300]()

## Overview

The `text_to_image` tool transforms textual descriptions into visual content by leveraging MiniMax's image generation models. It provides a simple interface for MCP clients to request image generation with various customization options like aspect ratio, number of images, and character reference.

```mermaid
flowchart LR
    subgraph "MCP Client"
        Client["Claude/Cursor"]
    end

    subgraph "MiniMax MCP JS"
        Tool["text_to_image Tool"]
        ImageAPI["ImageAPI"]
    end

    subgraph "MiniMax External API"
        Endpoint["/v1/image_generation"]
    end

    Client -->|"Calls with text prompt"| Tool
    Tool -->|"Processes request"| ImageAPI
    ImageAPI -->|"HTTP POST request"| Endpoint
    Endpoint -->|"Returns image URLs"| ImageAPI
    ImageAPI -->|"Returns URLs or file paths"| Tool
    Tool -->|"Returns result"| Client
```

Sources: [src/mcp-server.ts:321-385](), [src/api/image.ts:1-113]()

## Parameters

The `text_to_image` tool accepts the following parameters:

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `prompt` | string | Yes | - | Text description of the image to generate |
| `model` | string | No | "image-01" | Image generation model to use |
| `aspectRatio` | string | No | "1:1" | Aspect ratio of generated images |
| `n` | number | No | 1 | Number of images to generate (1-9) |
| `promptOptimizer` | boolean | No | true | Whether to enhance the prompt automatically |
| `subjectReference` | string | No | - | Path to reference image for character consistency |
| `outputDirectory` | string | No | - | Directory to save output files |
| `outputFile` | string | No | - | Name for output file (auto-generated if omitted) |

Valid aspect ratios include: `"1:1"`, `"16:9"`, `"4:3"`, `"3:2"`, `"2:3"`, `"3:4"`, `"9:16"`, `"21:9"`.

Sources: [src/mcp-server.ts:325-340](), [README.md:286-300]()

## Implementation

The `text_to_image` tool is implemented through two main components:

1. **Tool Registration**: In the MCP server, the tool is registered with parameter definitions and handler
2. **API Integration**: The `ImageAPI` class handles communication with MiniMax's image generation API

```mermaid
sequenceDiagram
    participant "Client" as Client
    participant "MCPServer" as Server
    participant "ImageAPI" as API
    participant "MiniMaxAPI" as BaseAPI
    participant "MiniMax External API" as External

    Client->>Server: Request image generation
    note over Server: Tool: text_to_image
    Server->>Server: Validate parameters
    Server->>API: generateImage(params)
    API->>API: Validate required parameters
    API->>API: Ensure valid model
    API->>API: Prepare request data
    
    alt Subject reference provided
        API->>API: Process reference image
    end
    
    API->>BaseAPI: post('/v1/image_generation', data)
    BaseAPI->>External: HTTP POST request
    External->>BaseAPI: Response with image URLs
    BaseAPI->>API: Return response data
    
    alt resourceMode === 'url'
        API->>Server: Return image URLs
    else resourceMode === 'local'
        API->>API: Download images
        API->>API: Save to local filesystem
        API->>Server: Return file paths
    end
    
    Server->>Client: Return result
```

Sources: [src/mcp-server.ts:321-385](), [src/api/image.ts:17-96]()

## Resource Modes

The `text_to_image` tool supports two resource handling modes that determine how generated images are delivered to the client:

1. **URL Mode** (`RESOURCE_MODE_URL`): Returns direct URLs to the generated images
2. **Local Mode** (`RESOURCE_MODE_LOCAL`): Downloads the images, saves them locally, and returns file paths

The mode is determined by the `resourceMode` configuration parameter, which can be set through various configuration methods (environment variables, command line arguments, or request parameters).

```mermaid
flowchart TD
    Start["Image Generation Complete"]
    CheckMode{"Check resourceMode"}
    ReturnURL["Return image URLs directly"]
    LocalProcess["Process local files"]
    Download["Download images"]
    SaveFiles["Save files to filesystem"]
    ReturnPaths["Return local file paths"]
    
    Start --> CheckMode
    CheckMode -->|"url"| ReturnURL
    CheckMode -->|"local"| LocalProcess
    LocalProcess --> Download
    Download --> SaveFiles
    SaveFiles --> ReturnPaths
```

Sources: [src/api/image.ts:63-96](), [README.md:210-211]()

## File Handling

When operating in local mode, the tool handles file operations to save the generated images. The file handling process includes:

1. Generating appropriate filenames based on the prompt
2. Creating output directories if they don't exist
3. Downloading image data from URLs
4. Saving images to the local filesystem

If an `outputFile` parameter is not provided, the system automatically generates a filename based on the prompt text and a timestamp.

Sources: [src/api/image.ts:70-96](), [src/mcp-server.ts:344-349]()

## Integration with MCP Clients

The `text_to_image` tool is designed to be used with MCP clients like Claude Desktop and Cursor. These clients can access the tool through the MCP protocol, allowing for seamless integration of image generation capabilities.

When configuring an MCP client to use this tool, the client will automatically discover the tool and make it available to users.

```mermaid
flowchart LR
    subgraph "Client Examples"
        Claude["Claude Desktop"]
        Cursor["Cursor"]
    end
    
    subgraph "MiniMax MCP JS"
        Server["MCPServer"]
        Tools["Registered Tools"]
        TextToImage["text_to_image Tool"]
    end
    
    Claude -->|"MCP Protocol"| Server
    Cursor -->|"MCP Protocol"| Server
    Server -->|"Registers"| Tools
    Tools -->|"Includes"| TextToImage
    
    Config["Configuration System"]
    Config -->|"Configures"| Server
    Config -->|"Configures"| TextToImage
```

Sources: [README.md:81-115]()

## Example Usage

### Basic Example

```json
{
  "prompt": "A futuristic cityscape with flying cars and neon lights"
}
```

### Advanced Example

```json
{
  "prompt": "A photorealistic portrait of a woman with blue eyes in a cyberpunk setting",
  "model": "image-01",
  "aspectRatio": "3:4",
  "n": 3,
  "promptOptimizer": true,
  "outputDirectory": "/path/to/output"
}
```

### Character Reference Example

```json
{
  "prompt": "An astronaut sitting on a moon with Earth in the background",
  "subjectReference": "/path/to/reference/character.jpg",
  "aspectRatio": "16:9"
}
```

Sources: [README.md:286-300](), [src/mcp-server.ts:325-340]()

## Error Handling

The tool includes robust error handling to manage various failure scenarios:

1. **Parameter validation**: Ensures required parameters like `prompt` are provided
2. **Model validation**: Validates that the specified model is supported
3. **File handling errors**: Manages errors during file download and saving
4. **API communication errors**: Handles failures in API requests and responses

All errors are returned to the client with informative messages to help diagnose issues.

Sources: [src/api/image.ts:19-21](), [src/api/image.ts:58-61](), [src/mcp-server.ts:373-382]()

## Notes and Limitations

- The image generation process may incur costs on your MiniMax API account
- The tool should only be used when explicitly requested by the user
- The quality and accuracy of the generated images depend on the quality of the prompt
- The `promptOptimizer` parameter can help improve results but may modify the original intent
- Maximum number of images per request is limited to 9

Sources: [src/mcp-server.ts:323-324](), [README.md:241]()

---

# Page: generate_video Tool

# generate_video Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/api/video.ts](src/api/video.ts)
- [src/mcp-server.ts](src/mcp-server.ts)

</details>



The `generate_video` tool enables users to create videos from text prompts using MiniMax's AI video generation capabilities. It supports multiple model types for text-to-video and image-to-video generation, with options for customizing the output.

For image-to-video specific functionality, see [image_to_video Tool](#5.6).

## Overview

The `generate_video` tool provides a straightforward interface to MiniMax's video generation API through the Model Context Protocol (MCP). It allows for:

- Text-to-video generation
- Image-to-video generation with a first frame image
- Access to various video generation models with different capabilities
- Local saving or URL-based resource handling

This tool exposes MiniMax's video generation capabilities to compatible MCP clients like Claude Desktop and Cursor.

Sources: [README.md:301-313](), [src/mcp-server.ts:390-452]()

## Tool Parameters

The tool accepts the following parameters:

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `prompt` | string | Yes | - | Text prompt describing the video to generate |
| `model` | string | No | "T2V-01" | Model version to use for video generation |
| `firstFrameImage` | string | No | - | Path to a local image file or URL to be used as the first frame |
| `outputDirectory` | string | No | - | Directory to save the output file (only used in local mode) |
| `outputFile` | string | No | Auto-generated | Filename for the output video (only used in local mode) |

### Available Models

The tool supports the following models:

| Model | Type | Description |
|-------|------|-------------|
| `T2V-01` | Text-to-Video | Standard text-to-video generation |
| `T2V-01-Director` | Text-to-Video | Director mode with enhanced creative control |
| `I2V-01` | Image-to-Video | Standard image-to-video generation |
| `I2V-01-Director` | Image-to-Video | Director mode with enhanced creative control |
| `I2V-01-live` | Image-to-Video | Live mode optimized for real-time generation |
| `S2V-01` | Special-to-Video | Special mode for specific use cases |

Sources: [src/mcp-server.ts:395-399](), [src/api/video.ts:130-143]()

## How It Works

### Video Generation Workflow

```mermaid
sequenceDiagram
    participant "User" as user
    participant "MCP Client" as client
    participant "MiniMax MCP JS" as mcp
    participant "VideoAPI" as api
    participant "MiniMax External API" as external

    user->>client: Request video generation
    client->>mcp: Call generate_video tool
    mcp->>api: Call generateVideo()
    
    alt Has First Frame Image
        api->>api: Process first frame image
    end
    
    api->>external: POST /v1/video_generation
    external->>api: Return task_id
    
    loop Until Complete or Timeout
        api->>external: GET /v1/query/video_generation
        external->>api: Return task status
        
        alt Status = Success
            external->>api: Return file_id
            api->>external: GET /v1/files/retrieve
            external->>api: Return download_url
            
            alt Resource Mode = URL
                api->>mcp: Return download URL
                mcp->>client: Return URL result
            else Resource Mode = Local
                api->>external: Download video file
                api->>api: Save file locally
                api->>mcp: Return local file path
                mcp->>client: Return file path result
            end
            
        else Status = Processing
            api->>api: Wait for retry interval
        else Status = Fail
            api->>mcp: Return error
            mcp->>client: Display error message
        end
    end
    
    client->>user: Display result or error
```

Sources: [src/api/video.ts:17-127]()

### System Integration

```mermaid
graph TD
    subgraph "MCP Client"
        client["Claude/Cursor Client"]
    end
    
    subgraph "MiniMax MCP JS"
        server["MCPServer"]
        videoTool["generate_video Tool"]
        videoAPI["VideoAPI Class"]
        miniMaxAPI["MiniMaxAPI"]
        configManager["ConfigManager"]
        fileUtils["File Utilities"]
    end
    
    subgraph "External Services"
        miniMaxExternal["MiniMax Video Generation API"]
    end
    
    client -->|"MCP Protocol"| server
    server -->|"Registers"| videoTool
    videoTool -->|"Calls"| videoAPI
    videoAPI -->|"Uses"| miniMaxAPI
    videoAPI -->|"Uses"| fileUtils
    miniMaxAPI -->|"HTTP Requests"| miniMaxExternal
    configManager -->|"Provides config to"| miniMaxAPI
    
    class client mcp_client
    class server mcp_server
    class videoTool tool_registration
    class videoAPI video_api_implementation
    class miniMaxAPI api_client
    class configManager configuration_system
    class fileUtils file_handling
    class miniMaxExternal external_api
```

Sources: [src/mcp-server.ts:390-452](), [src/api/video.ts:1-144]()

## Implementation Details

### Tool Registration

The `generate_video` tool is registered with the MCP server in the `registerGenerateVideoTool` method:

```mermaid
flowchart TD
    Register["registerGenerateVideoTool()"]
    ToolDef["server.tool('generate_video', ...)"]
    ZodSchema["z.object schema definition"]
    Handler["Async handler function"]
    VideoAPI["videoApi.generateVideo()"]
    ResponseFormat["Format response based on resourceMode"]
    
    Register --> ToolDef
    ToolDef --> ZodSchema
    ToolDef --> Handler
    Handler --> VideoAPI
    VideoAPI --> ResponseFormat
```

The tool uses zod schema validation to ensure the parameters are correctly formatted and have appropriate defaults. The handler function calls the VideoAPI's generateVideo method and returns the results in the appropriate format.

Sources: [src/mcp-server.ts:390-452]()

### Video Generation Process

The `VideoAPI.generateVideo` method performs the following steps:

1. **Validate parameters** - Ensures the prompt is provided and the model is valid
2. **Prepare request data** - Formats the parameters for the API call
3. **Process first frame image** (if provided) - Converts the local file to a data URL if necessary
4. **Submit task** - Sends a POST request to the MiniMax API to start the video generation
5. **Poll for completion** - Repeatedly checks the task status until it completes or times out
6. **Retrieve results** - Gets the download URL for the generated video
7. **Process output** - Either returns the URL directly or downloads and saves the file locally

```mermaid
flowchart TD
    Start["generateVideo() start"] --> Validate["Validate parameters"]
    Validate --> PrepareRequest["Prepare request data"]
    
    PrepareRequest --> HasFirstFrame{"Has firstFrameImage?"}
    HasFirstFrame -->|"Yes"| IsURL{"Is URL or data URL?"}
    IsURL -->|"No"| ConvertToDataURL["Convert local file to data URL"]
    IsURL -->|"Yes"| AddToRequest["Add to request data"]
    ConvertToDataURL --> AddToRequest
    HasFirstFrame -->|"No"| SubmitTask["Submit task to API"]
    AddToRequest --> SubmitTask
    
    SubmitTask --> PollForCompletion["Poll for task completion"]
    PollForCompletion --> CheckStatus{"Check status"}
    CheckStatus -->|"Processing"| Wait["Wait for retry interval"] --> CheckStatus
    CheckStatus -->|"Fail"| ThrowError["Throw error"]
    CheckStatus -->|"Success"| GetFileID["Get file ID"]
    
    GetFileID --> GetDownloadURL["Get download URL"]
    GetDownloadURL --> ResourceMode{"Resource mode?"}
    ResourceMode -->|"URL"| ReturnURL["Return URL directly"]
    ResourceMode -->|"Local"| DownloadVideo["Download video"]
    DownloadVideo --> SaveLocally["Save to local file"]
    SaveLocally --> ReturnPath["Return file path"]
```

Sources: [src/api/video.ts:17-127]()

## Usage Examples

### Basic Example (Text-to-Video)

To generate a video from a text prompt using the default model:

```javascript
// Claude Desktop / Cursor
{
  "tool_name": "generate_video",
  "tool_params": {
    "prompt": "A serene lake surrounded by mountains, with gentle ripples on the water surface and birds flying overhead."
  }
}
```

### Image-to-Video Example

To generate a video starting from a specific image:

```javascript
// Claude Desktop / Cursor
{
  "tool_name": "generate_video",
  "tool_params": {
    "model": "I2V-01",
    "prompt": "The image comes to life, with gentle waves on the lake and clouds moving across the sky.",
    "firstFrameImage": "/path/to/your/image.jpg"
  }
}
```

### Advanced Example with Custom Output

To specify the output location (only applicable in local mode):

```javascript
// Claude Desktop / Cursor
{
  "tool_name": "generate_video",
  "tool_params": {
    "model": "T2V-01-Director",
    "prompt": "An aerial view of a bustling city at night, with cars moving on streets and lights twinkling.",
    "outputDirectory": "/path/to/custom/directory",
    "outputFile": "city_night_scene"
  }
}
```

## Troubleshooting

### Common Issues

1. **"Failed to generate video" error**:
   - Ensure your API key is valid and has sufficient permissions
   - Check that you have a stable internet connection
   - Verify the model name is correct (see Available Models table)

2. **Local file path errors**:
   - Ensure the path to firstFrameImage is correct and the file exists
   - Verify the outputDirectory exists and is writable

3. **Task timeout**:
   - Video generation can take time; the tool will retry for up to 10 minutes
   - For complex prompts, try simplifying or breaking them down

4. **Missing results**:
   - In URL mode, ensure your client can access external URLs
   - In local mode, verify write permissions to the target directory

Sources: [src/api/video.ts:63-83](), [src/api/video.ts:440-449]()

## Configuration

The `generate_video` tool's behavior can be configured through the MiniMax MCP JS configuration system, particularly:

- **Resource Mode** - Controls whether results are returned as URLs (`url`) or local files (`local`)
- **Base Path** - Sets the default directory for saving local files when not explicitly specified

For detailed configuration options, see [Configuration System](#3.1).

Sources: [src/api/video.ts:98-101](), [src/mcp-server.ts:421-439]()

---

# Page: voice_clone Tool

# voice_clone Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/api/voice-clone.ts](src/api/voice-clone.ts)
- [src/mcp-server.ts](src/mcp-server.ts)
- [src/utils/file.ts](src/utils/file.ts)

</details>



The `voice_clone` tool in MiniMax MCP JS enables you to clone a voice using a provided audio file. This tool handles the entire voice cloning process, from audio file submission to registering the cloned voice for future use in text-to-speech operations.

For general information about text-to-speech capabilities, see the [text_to_audio Tool](#5.1).

Sources: [README.md:314-325](), [src/mcp-server.ts:457-512]()

## Overview

Voice cloning allows you to create a synthetic voice based on a provided audio sample, which can then be used for text-to-speech generation. The cloned voice is associated with a voice ID that you specify, which can be referenced in subsequent text-to-speech requests.

This diagram illustrates the voice cloning process and how it fits into the MiniMax MCP JS system:

```mermaid
flowchart LR
    Client["MCP Client<br>(Claude/Cursor)"] -->|"voice_clone request"| Server["MiniMax MCP JS"]
    
    subgraph "MiniMax MCP JS"
        Server -->|"calls"| MCPServer["MCPServer"]
        MCPServer -->|"registers"| VoiceCloneToolHandler["voice_clone Tool Handler"]
        VoiceCloneToolHandler -->|"calls"| VoiceCloneAPI["VoiceCloneAPI"]
        VoiceCloneAPI -->|"uses"| BaseAPI["MiniMaxAPI"]
    end
    
    BaseAPI -->|"/v1/files/upload"| ExternalAPI["MiniMax External API"]
    BaseAPI -->|"/v1/voice_clone"| ExternalAPI
    
    ExternalAPI -->|"returns voice ID<br>and demo audio"| VoiceCloneAPI
    VoiceCloneAPI -->|"returns result"| VoiceCloneToolHandler
    VoiceCloneToolHandler -->|"formatted response"| Client
```

Sources: [src/mcp-server.ts:457-512](), [src/api/voice-clone.ts:1-149]()

## Parameters

The `voice_clone` tool accepts the following parameters:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `voiceId` | string | Yes | Identifier for the cloned voice. This ID can be used later in text-to-speech requests |
| `audioFile` | string | Yes | Path to the audio file containing the voice sample or a URL to the audio file |
| `text` | string | No | Text for the demo audio. If provided, a sample audio using the cloned voice will be generated |
| `outputDirectory` | string | No | Directory to save the output demo audio file (if applicable) |
| `isUrl` | boolean | No | Whether the `audioFile` is a URL (default: false) |

Sources: [src/mcp-server.ts:457-467](), [src/api/voice-clone.ts:17-27]()

## Workflow

The voice cloning process follows these steps:

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Server as MiniMax MCP JS
    participant API as MiniMax External API
    
    Client->>Server: voice_clone request
    
    alt Audio from URL
        Server->>Server: Download audio from URL
    else Audio from local file
        Server->>Server: Read local file
    end
    
    Server->>API: Upload audio file
    API-->>Server: Return file_id
    
    Server->>API: Request voice cloning with file_id and voice_id
    
    alt With demo text
        API-->>Server: Return cloned voice_id and demo audio URL
        
        alt Resource mode = URL
            Server-->>Client: Return demo audio URL
        else Resource mode = local
            Server->>Server: Download demo audio
            Server->>Server: Save to local file system
            Server-->>Client: Return local file path
        end
    else Without demo text
        API-->>Server: Return cloned voice_id
        Server-->>Client: Return voice_id
    end
```

Sources: [src/api/voice-clone.ts:17-149]()

## Implementation Details

The voice cloning process involves two main API calls:

1. **File Upload**: The audio file (either local or from URL) is uploaded to the MiniMax API, which returns a file ID.
2. **Voice Cloning**: The file ID is used to create a cloned voice with the specified voice ID.

### Audio File Handling

```mermaid
flowchart TD
    Start["Start voice_clone process"] --> CheckAudioSource["Check audio source"]
    
    CheckAudioSource -->|"isUrl=true"| HandleURL["Handle URL audio"]
    CheckAudioSource -->|"isUrl=false"| HandleLocal["Handle local audio file"]
    
    HandleURL --> DownloadFromURL["Download audio from URL"]
    HandleLocal --> ValidateLocalFile["Validate and read local file<br>using processInputFile()"]
    
    DownloadFromURL --> PrepareUpload["Prepare for upload"]
    ValidateLocalFile --> PrepareUpload
    
    PrepareUpload --> UploadFile["Upload file to MiniMax API"]
    UploadFile --> GetFileID["Get file_id from response"]
    
    GetFileID --> CloneVoice["Clone voice with file_id and voice_id"]
    
    CloneVoice --> CheckDemoAudio["Check if demo audio available"]
    
    CheckDemoAudio -->|"No demo"| ReturnVoiceID["Return voice_id only"]
    CheckDemoAudio -->|"Has demo"| CheckResourceMode["Check resource mode"]
    
    CheckResourceMode -->|"URL mode"| ReturnURL["Return demo audio URL"]
    CheckResourceMode -->|"Local mode"| DownloadDemo["Download demo audio"]
    
    DownloadDemo --> SaveLocalFile["Save to local file system<br>using buildOutputFile()"]
    SaveLocalFile --> ReturnPath["Return voice_id and demo path"]
```

Sources: [src/api/voice-clone.ts:28-147](), [src/utils/file.ts:50-73](), [src/utils/file.ts:76-108]()

### Resource Mode Handling

Depending on the configured resource mode (`url` or `local`), the tool will either:

- In `url` mode: Return the demo audio URL directly
- In `local` mode: Download the demo audio and save it locally, then return the file path

The resource mode is configured through the application configuration system, as described in the [Configuration System](#3.1) page.

Sources: [src/api/voice-clone.ts:114-138]()

## Real-Name Verification Requirement

Voice cloning features may require real-name verification on the MiniMax platform, especially when using the mainland China API host. The tool includes specific error handling for this case:

```
If the error message contains "voice clone user forbidden" or "should complete real-name verification",
the tool returns a helpful message directing the user to complete verification on the MiniMax platform.
```

Sources: [src/mcp-server.ts:482-498]()

## Usage Examples

### Basic Usage in Claude Desktop or Cursor

To clone a voice in Claude Desktop or Cursor, configure your MCP client as described in the README and then use the tool as follows:

```
I need to create a custom voice for a project. Can you help me clone a voice using this audio file?
```

Claude or Cursor will then use the voice_clone tool:

```
voice_clone(
  voiceId: "my-custom-voice",
  audioFile: "/path/to/voice-sample.mp3",
  text: "Hello, this is a demo of my cloned voice"
)
```

### Usage Notes

1. **Audio Quality**: For best results, provide a clear audio file with minimal background noise, typically 30 seconds to 2 minutes in length.
   
2. **Voice ID Selection**: Choose a descriptive voice ID that will be easy to remember for future text-to-speech requests.
   
3. **Cost Awareness**: Voice cloning operations may incur costs when the cloned voice is first used with the MiniMax API.

4. **Integration with TTS**: After cloning a voice, you can use the voice ID with the `text_to_audio` tool by specifying the cloned voice ID in the `voiceId` parameter.

Sources: [README.md:314-325](), [README.md:246-247]()

## Error Handling

The voice cloning process includes robust error handling for common issues:

| Error Type | Description | Solution |
|------------|-------------|----------|
| Missing Parameters | Audio file or voice ID not provided | Ensure both required parameters are included |
| File Access Issues | Cannot read or access the local file | Check file permissions and path correctness |
| URL Download Errors | Cannot download audio from URL | Verify the URL is accessible and points to a valid audio file |
| API Errors | Errors from the MiniMax API | Check API key validity and connection to the API host |
| Verification Required | Real-name verification needed | Complete verification on the MiniMax platform |

Sources: [src/api/voice-clone.ts:19-26](), [src/api/voice-clone.ts:47-62](), [src/mcp-server.ts:482-508]()

## Conclusion

The `voice_clone` tool provides a straightforward interface for creating custom voices from audio samples. By handling the complexities of file upload, API communication, and resource management, it enables MCP clients to offer voice cloning capabilities with minimal configuration.

When used in conjunction with the `text_to_audio` tool, voice cloning enables the creation of personalized audio content with custom voices.

---

# Page: Integration with MCP Clients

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

# Page: Deployment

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

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)

</details>



This document provides comprehensive instructions for deploying MiniMax MCP JS using Docker. Docker deployment offers a consistent, isolated environment that simplifies running the MiniMax MCP service in various settings, from development to production.

For information about other deployment options, see [Deployment](#7).

## Overview of Docker Deployment

MiniMax MCP JS can be deployed as a containerized service using Docker, allowing you to run it in any environment that supports Docker containers. The Docker deployment primarily uses the REST transport mode, exposing an HTTP server on port 3000 that can be accessed by MCP clients.

```mermaid
flowchart TD
    subgraph "Docker Container"
        entrypoint["ENTRYPOINT:<br>minimax-mcp-js --mode=rest"]
        mcpjs["MiniMax MCP JS"]
        rest["MCPRestServer<br>Port 3000"]
        
        entrypoint --> mcpjs
        mcpjs --> rest
    end
    
    client["MCP Client<br>(Claude/Cursor)"] -->|"HTTP Requests"| rest
    rest -->|"API Calls"| minimax["MiniMax External API"]
```

Sources: [Dockerfile:11-13]()

## Prerequisites

Before deploying MiniMax MCP JS with Docker, ensure you have:

1. Docker installed on your system
2. A valid MiniMax API key (obtained from [MiniMax International Platform](https://www.minimax.io/platform/user-center/basic-information/interface-key))
3. Basic familiarity with Docker commands

## Basic Docker Setup

The repository includes a Dockerfile that builds a lightweight container based on Node.js 20 Alpine image.

```mermaid
flowchart TD
    base["node:20-alpine"] --> container["MiniMax MCP JS Container"]
    
    subgraph "Container Configuration"
        workdir["/app<br>Working Directory"]
        npm["Global npm install<br>minimax-mcp-js"]
        expose["Expose Port 3000"]
        mode["REST Mode<br>--mode=rest"]
    end
    
    container --> workdir
    container --> npm
    container --> expose
    container --> mode
```

Sources: [Dockerfile:1-13]()

## Building and Running the Docker Image

### Building the Docker Image

You can build the Docker image using the included Dockerfile:

```bash
docker build -t minimax-mcp-js .
```

### Running the Docker Container

Run the container with your API key and other configuration parameters:

```bash
docker run -p 3000:3000 \
  -e MINIMAX_API_KEY=your_api_key_here \
  -e MINIMAX_API_HOST=https://api.minimaxi.chat \
  -e MINIMAX_RESOURCE_MODE=url \
  minimax-mcp-js
```

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `-p 3000:3000` | Maps container port 3000 to host port 3000 | `3000:3000` |
| `-e MINIMAX_API_KEY` | MiniMax API key (required) | `your_api_key_here` |
| `-e MINIMAX_API_HOST` | MiniMax API host URL | `https://api.minimaxi.chat` (Global) or `https://api.minimax.chat` (Mainland) |
| `-e MINIMAX_RESOURCE_MODE` | Resource handling mode | `url` (default) or `local` |
| `-e MINIMAX_MCP_BASE_PATH` | Base path for output files | `/app/output` |

Sources: [Dockerfile:5-6](), [README.md:196-212]()

## Configuration in Docker

When running MiniMax MCP JS in Docker, you have multiple ways to configure the service. The following diagram illustrates the configuration priority flow:

```mermaid
flowchart TD
    subgraph "Configuration Priority"
        direction TB
        req["Request Parameters<br>meta.auth"]
        cmd["Container Command Args"]
        env["Environment Variables"]
        def["Default Values"]
        
        req -->|"Highest Priority"| cmd
        cmd --> env
        env -->|"Lowest Priority"| def
    end
    
    subgraph "Docker Container"
        direction LR
        config["ConfigManager"]
        server["MCPRestServer"]
        api["MiniMaxAPI"]
        
        config --> server
        config --> api
    end
    
    req --> config
    cmd --> config
    env --> config
    def --> config
```

Sources: [README.md:143-223]()

### Environment Variables

The most common way to configure the Docker container is through environment variables:

| Environment Variable | Description | Default Value | Required |
|----------------------|-------------|---------------|----------|
| `MINIMAX_API_KEY` | MiniMax API key | None | Yes |
| `MINIMAX_API_HOST` | MiniMax API host URL | `https://api.minimaxi.chat` (Global) | No |
| `MINIMAX_MCP_BASE_PATH` | Base path for output files | `/app` | No |
| `MINIMAX_RESOURCE_MODE` | Resource handling mode | `url` | No |

⚠️ **Note**: The API key needs to match the host address:
- Global Host: `https://api.minimaxi.chat` (note the extra "i")
- Mainland China Host: `https://api.minimax.chat`

Sources: [README.md:196-212](), [README.md:235-237]()

## Transport Mode in Docker

While the Dockerfile specifies REST mode by default, it's important to understand the transport mode in the context of Docker:

```mermaid
flowchart LR
    subgraph "Docker Container"
        entry["startMiniMaxMCP()"]
        selector["Transport Selector"]
        rest["MCPRestServer<br>Port 3000"]
        
        entry --> selector
        selector -->|"--mode=rest"| rest
    end
    
    client["MCP Client"] <-->|"HTTP Requests"| rest
    rest <-->|"API Calls"| minimax["MiniMax External API"]
    
    subgraph "Alternative Modes (Not Used in Docker)"
        stdio["MCPServer (STDIO)<br>Not suitable for Docker"]
        sse["MCPSSEServer (SSE)<br>Alternative option"]
    end
```

Sources: [Dockerfile:11](), [README.md:130-140]()

In Docker, REST mode is used as the default and recommended transport mode because:

1. It enables network communication between the container and external clients
2. It allows for proper horizontal scaling
3. It supports cloud deployment scenarios

The standard STDIO mode used for local desktop integration is not suitable for Docker containerization as it would require direct access to the container's standard input/output.

## Resource Modes in Docker

When running in Docker, the resource mode selection is particularly important:

| Resource Mode | Description | Recommended for Docker |
|---------------|-------------|------------------------|
| `url` | Returns URLs directly to clients | ✅ Yes |
| `local` | Saves files locally in the container | ❌ Not recommended without volumes |

For Docker deployments, the `url` resource mode is strongly recommended unless you're mounting persistent volumes for file storage.

Sources: [README.md:196-212]()

## Advanced Docker Configuration

### Using Docker Compose

For more complex setups, you can use Docker Compose. Create a `docker-compose.yml` file:

```yaml
version: '3'
services:
  minimax-mcp-js:
    build: .
    ports:
      - "3000:3000"
    environment:
      - MINIMAX_API_KEY=your_api_key_here
      - MINIMAX_API_HOST=https://api.minimaxi.chat
      - MINIMAX_RESOURCE_MODE=url
```

Then run with:

```bash
docker-compose up
```

### Using Persistent Storage

If you need to use the `local` resource mode in Docker, mount a volume to preserve generated files:

```bash
docker run -p 3000:3000 \
  -e MINIMAX_API_KEY=your_api_key_here \
  -e MINIMAX_RESOURCE_MODE=local \
  -e MINIMAX_MCP_BASE_PATH=/app/output \
  -v $(pwd)/output:/app/output \
  minimax-mcp-js
```

This mounts the local `output` directory to `/app/output` inside the container.

## Accessing the MCP Service

Once deployed, the MCP service is accessible via HTTP on port 3000. Configure your MCP clients to point to this endpoint:

```
http://your-docker-host:3000
```

### Integration with MCP Clients

For MCP clients like Claude Desktop or Cursor, you'll need to configure them to use the REST endpoint instead of the default STDIO mode. See [Integration with MCP Clients](#6) for detailed instructions.

## Production Deployment Considerations

When deploying to production, consider these best practices:

1. **Use Docker Secrets or Environment Variables**: For secure API key management
2. **Health Checks**: Implement health checks to monitor the service
3. **Load Balancing**: Use multiple containers behind a load balancer for high availability
4. **Resource Limits**: Set appropriate CPU and memory limits
5. **Logging**: Configure proper logging for monitoring and debugging

## Troubleshooting

### Common Issues

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Connection refused | Container not running or port not mapped | Check container status and port mapping |
| Invalid API Key | Incorrect API key or mismatched API host | Verify API key and ensure it matches the host region |
| File access errors | Insufficient permissions or missing volume mounts | Check volume mounts and file permissions |

Sources: [README.md:235-237]()

## Docker Deployment Architecture

The following diagram shows the complete architecture when deploying MiniMax MCP JS with Docker:

```mermaid
flowchart TD
    subgraph "Client Side"
        claude["Claude Desktop"]
        cursor["Cursor"]
        other["Other MCP Clients"]
    end
    
    subgraph "Docker Host"
        subgraph "Docker Container: minimax-mcp-js"
            entrypoint["ENTRYPOINT:<br>minimax-mcp-js --mode=rest"]
            config["ConfigManager"]
            server["MCPRestServer<br>Port 3000"]
            mediaService["MediaService"]
            
            api["MiniMaxAPI"]
            tts["TTSAPI"]
            img["ImageAPI"]
            vid["VideoAPI"]
            voice["VoiceAPI"]
            clone["VoiceCloneAPI"]
            
            entrypoint --> config
            config --> server
            server --> mediaService
            
            mediaService --> tts
            mediaService --> img
            mediaService --> vid
            mediaService --> voice
            mediaService --> clone
            
            tts --> api
            img --> api
            vid --> api
            voice --> api
            clone --> api
        end
    end
    
    claude -->|"HTTP Request"| server
    cursor -->|"HTTP Request"| server
    other -->|"HTTP Request"| server
    
    api -->|"External API Calls"| external["MiniMax External API"]
```

Sources: [Dockerfile:1-13](), [README.md:130-140]()

This Docker deployment architecture enables you to run MiniMax MCP JS as a service that can be accessed by any MCP client, providing capabilities like text-to-speech, image generation, video generation, and voice cloning through a consistent REST API interface.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example.minimax-config.json](example.minimax-config.json)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [tsconfig.json](tsconfig.json)

</details>



This document provides essential information for developers who want to contribute to or modify the MiniMax MCP JS library. It covers development environment setup, project structure, development workflows, and guidelines for extending the library. For information about using the library in your applications, see [Getting Started](#2) and [Basic Usage Examples](#2.3).

## Development Environment Setup

### Prerequisites

Before you begin development, ensure you have the following tools installed:

- **Node.js**: Version 20.0.0 or higher
- **pnpm**: Version 8.0.0 or higher (preferred package manager)

Sources: [package.json:56-59]()

### Installation for Development

1. Clone the repository:
   ```bash
   git clone https://github.com/MiniMax-AI/MiniMax-MCP-JS.git
   cd MiniMax-MCP-JS
   ```

2. Install dependencies:
   ```bash
   pnpm install
   ```

3. Build the project:
   ```bash
   pnpm build
   ```

Sources: [package.json:10-18]()

### Development Workflow

```mermaid
flowchart TD
    A["Code Editing"] --> B["TypeScript Compilation"]
    B --> C["Testing"]
    C --> D["Formatting/Linting"]
    D --> E["Building"]
    E --> F["Submission"]
    
    subgraph "Commands"
        B -- "pnpm dev (watch mode)" --> A
        C -- "pnpm test" --> B
        D -- "pnpm format" --> C
        E -- "pnpm build" --> D
        F -- "Pull Request" --> E
    end
```

The MiniMax MCP JS project uses the following development commands:

- **Development Mode**: `pnpm dev` - Runs TypeScript compiler in watch mode
- **Formatting**: `pnpm format` - Formats code using Prettier
- **Linting**: `pnpm lint` - Checks code format with Prettier
- **Build**: `pnpm build` - Compiles TypeScript to JavaScript
- **Test**: `pnpm inspector` - Runs the MCP inspector for testing

Sources: [package.json:10-18]()

## Project Structure

The MiniMax MCP JS codebase follows a modular structure organized around the MCP protocol and API services.

```mermaid
graph TD
    Root["Root Directory"] --> Src["src/"]
    Root --> Build["build/"]
    Root --> Config["Configuration Files"]
    
    Src --> Entry["Entry Point (index.ts)"]
    Src --> Servers["Servers/"]
    Src --> APIs["API/"]
    Src --> Config["Config/"]
    Src --> Utils["Utils/"]
    
    Servers --> MCPServer["MCPServer.ts (STDIO)"]
    Servers --> MCPRestServer["MCPRestServer.ts (REST)"]
    Servers --> MCPSSEServer["MCPSSEServer.ts (SSE)"]
    
    APIs --> BaseAPI["MiniMaxAPI.ts"]
    APIs --> TTSAPI["TTSAPI.ts"]
    APIs --> ImageAPI["ImageAPI.ts"]
    APIs --> VideoAPI["VideoAPI.ts"]
    APIs --> VoiceAPI["VoiceAPI.ts"]
    APIs --> VoiceCloneAPI["VoiceCloneAPI.ts"]
    
    Config --> ConfigManager["ConfigManager.ts"]
    
    Utils --> FileUtils["FileUtils.ts"]
    Utils --> MediaService["MediaService.ts"]
```

The key directories and files in the project include:

- **src/**: Source TypeScript files
  - **Entry point**: Main entry point for the application
  - **Servers/**: Server implementations for different transport modes
  - **API/**: API client implementations for different MiniMax services
  - **Config/**: Configuration management
  - **Utils/**: Utility functions and services

- **build/**: Compiled JavaScript output (generated during build)
- **Configuration files**:
  - **package.json**: Project metadata and dependencies
  - **tsconfig.json**: TypeScript compiler configuration
  - **example.minimax-config.json**: Example configuration file

Sources: [package.json:4-6](), [tsconfig.json:1-16]()

### TypeScript Configuration

The project uses TypeScript with the following configuration:

| Setting | Value | Purpose |
|---------|-------|---------|
| target | ES2022 | JavaScript version to compile to |
| module | Node16 | Module system |
| outDir | ./build | Output directory for compiled code |
| rootDir | ./src | Root directory for source files |
| strict | true | Enables strict type checking |
| esModuleInterop | true | Enables CommonJS/ES module interoperability |

Sources: [tsconfig.json:2-13]()

## Development Workflow Details

### Building the Project

The project uses TypeScript for type safety. To build the project:

```bash
pnpm build
```

This command compiles the TypeScript code to JavaScript in the `build` directory and makes the main script executable.

Sources: [package.json:11]()

### Watching for Changes

During development, you can use watch mode to automatically recompile on changes:

```bash
pnpm dev
```

This command runs the TypeScript compiler in watch mode, recompiling whenever files change.

Sources: [package.json:13]()

### Code Formatting

The project uses Prettier for code formatting:

```bash
pnpm format
```

This command formats all TypeScript files according to the project's formatting rules.

Sources: [package.json:14]()

### Testing

The project uses the MCP Inspector for testing:

```bash
pnpm inspector
```

This command runs the MCP Inspector tool to validate the functionality of the built MCP implementation.

Sources: [package.json:18]()

## Extending the Library

The MiniMax MCP JS library is designed to be modular and extensible. Here's how you can extend different aspects of the library:

### Adding New API Capabilities

```mermaid
flowchart TD
    A["Create New API Client Class"] --> B["Extend MiniMaxAPI"]
    B --> C["Implement API Methods"]
    C --> D["Update MediaService"]
    D --> E["Create Tool Implementation"]
    E --> F["Register Tool with MCP"]
    
    subgraph "Code Files"
        A -- "src/api/NewAPI.ts" --> B
        C -- "Handle API requests/responses" --> D
        D -- "src/utils/MediaService.ts" --> E
        E -- "Implement Tool interface" --> F
    end
```

To add a new API capability:

1. Create a new API client class that extends the base `MiniMaxAPI` class
2. Implement the necessary methods for interacting with the MiniMax external API
3. Update the `MediaService` to use your new API client
4. Create a tool implementation that uses your API client
5. Register the tool with the MCP framework

### Configuration System

To extend the configuration system:

1. Update the `ConfigManager` to support new configuration options
2. Add validation for new configuration options
3. Update the example configuration file
4. Document new configuration options

Sources: [example.minimax-config.json:1-11]()

## Debugging and Testing

### Local Testing

For local testing of your changes:

1. Build the project with your changes
2. Run the server in the appropriate mode (stdio, REST, or SSE)
3. Use the MCP Inspector to verify functionality

```bash
pnpm build
pnpm start
# In another terminal
pnpm inspector
```

### Configuration for Development

Create a local configuration file based on the example:

```bash
cp example.minimax-config.json minimax-config.json
```

Then edit the file to include your API key and desired settings.

Sources: [example.minimax-config.json:1-11]()

## Contribution Guidelines

### Pull Request Process

1. Fork the repository and create a feature branch
2. Implement your changes following the project's code style
3. Ensure all tests pass
4. Update documentation as needed
5. Submit a pull request with a clear description of changes

### Code Style Guidelines

- Follow TypeScript best practices
- Use Prettier for code formatting
- Add appropriate comments for complex logic
- Ensure proper error handling
- Maintain backward compatibility when possible

Sources: [package.json:14-15]()

## Architecture Reference

For a deeper understanding of how components interact, refer to these diagrams showing the relationship between code files and system components:

```mermaid
graph TD
    subgraph "MCP Protocol Implementation"
        Entry["startMiniMaxMCP()"] --> ServerSelector["Transport Mode Selection"]
        ServerSelector --> MCPServer["MCPServer Class (STDIO)"]
        ServerSelector --> MCPRestServer["MCPRestServer Class (REST)"]
        ServerSelector --> MCPSSEServer["MCPSSEServer Class (SSE)"]
    end
    
    subgraph "Configuration System"
        Config["ConfigManager Class"] --> MCPServer
        Config --> MCPRestServer
        Config --> MCPSSEServer
    end
    
    subgraph "API Integration"
        MCPServer --> BaseAPI["MiniMaxAPI Class"]
        MCPRestServer --> MediaService["MediaService Class"]
        MCPSSEServer --> BaseAPI
        
        MediaService --> TTSAPI["TTSAPI Class"]
        MediaService --> ImageAPI["ImageAPI Class"]
        MediaService --> VideoAPI["VideoAPI Class"]
        MediaService --> VoiceAPI["VoiceAPI Class"]
        MediaService --> VoiceCloneAPI["VoiceCloneAPI Class"]
        
        TTSAPI --> BaseAPI
        ImageAPI --> BaseAPI
        VideoAPI --> BaseAPI
        VoiceAPI --> BaseAPI
        VoiceCloneAPI --> BaseAPI
    end
```

For more detailed information on the system architecture, see [System Architecture](#3).

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example.minimax-config.json](example.minimax-config.json)
- [package.json](package.json)
- [src/index.ts](src/index.ts)
- [tsconfig.json](tsconfig.json)

</details>



This document outlines the organization of the MiniMax MCP JS codebase, explaining the directory layout, key files, and code organization patterns. For information about the project's dependencies, please see [Dependencies](#8.2).

## Overview

MiniMax MCP JS is organized as a Node.js module with TypeScript as the primary language. The codebase follows a modular structure that separates concerns between server implementation, API clients, and configuration management.

```mermaid
graph TB
    subgraph "Project Structure"
        Root["Root Directory"]
        SRC["src/ - Source Code"]
        Build["build/ - Compiled Output"]
        Config["Configuration Files"]
        
        Root --> SRC
        Root --> Build
        Root --> Config
        
        SRC --> ServerModules["Server Implementations"]
        SRC --> APIModules["API Clients"]
        SRC --> ConfigModules["Configuration"]
        SRC --> Utils["Utilities"]
        SRC --> Types["Type Definitions"]
        SRC --> Constants["Constants"]
        SRC --> Exceptions["Exception Handlers"]
    end
```

Sources: [package.json:1-68](), [tsconfig.json:1-16]()

## Source Code Organization

The project's source code is organized in the `src/` directory with a logical grouping of files by functionality.

```mermaid
graph TD
    subgraph "src/ Directory"
        Index["index.ts<br>(Entry Point)"]
        
        Index -->|Imports| ServerModules["Server Modules<br>mcp-server.ts<br>mcp-rest-server.ts<br>mcp-sse-server.ts"]
        Index -->|Imports| ConfigManager["config/ConfigManager.js"]
        Index -->|Imports| Constants["const/index.js"]
        
        API["API Modules"] 
        API --> TTS["api/tts.js"]
        API --> Image["api/image.js"]
        API --> Video["api/video.js"]
        API --> VoiceClone["api/voice-clone.js"]
        API --> Voice["api/voice.js"]
        
        Index -.->|Exports| API
        Index -.->|Exports| Types["types/index.js"]
        Index -.->|Exports| UtilsAPI["utils/api.js"]
        Index -.->|Exports| Exceptions["exceptions/index.js"]
    end
```

Sources: [src/index.ts:1-112](), [package.json:60-64]()

### Key Files and Their Purposes

| File/Directory | Purpose |
|----------------|---------|
| `src/index.ts` | Main entry point that initializes the appropriate server and exports public APIs |
| `src/mcp-server.ts` | STDIO mode server implementation |
| `src/mcp-rest-server.ts` | REST API server implementation |
| `src/mcp-sse-server.ts` | Server-Sent Events server implementation |
| `src/api/` | API client implementations for MiniMax services |
| `src/config/` | Configuration management logic |
| `src/const/` | Constants and default values |
| `src/types/` | TypeScript type definitions |
| `src/utils/` | Utility functions for file handling and API calls |
| `src/exceptions/` | Custom error types and error handling |

Sources: [src/index.ts:7-17](), [src/index.ts:102-111]()

## Entry Point and Server Selection

The main entry point of the application is the `startMiniMaxMCP` function in `index.ts`, which selects and initializes the appropriate server type based on configuration.

```mermaid
flowchart TD
    startMiniMaxMCP["startMiniMaxMCP()"] -->|Initialize| GetConfig["ConfigManager.getConfig()"]
    GetConfig -->|Returns| Config["Configuration Object"]
    Config -->|Examine| ServerMode{"Server Mode?"}
    
    ServerMode -->|"TRANSPORT_MODE_REST"| MCPRestServer["new MCPRestServer()"]
    ServerMode -->|"TRANSPORT_MODE_SSE"| MCPSSEServer["new MCPSSEServer()"]
    ServerMode -->|"TRANSPORT_MODE_STDIO (Default)"| MCPServer["new MCPServer()"]
    
    MCPRestServer -->|Start| RestServer["REST Server Running"]
    MCPSSEServer -->|Start| SSEServer["SSE Server Running"]
    MCPServer -->|Start| StdioServer["STDIO Server Running"]
    
    CLI["CLI Entry Point"] -.->|Parse Arguments| YargsParser["Yargs Parser"]
    YargsParser -.->|Custom Config| startMiniMaxMCP
```

Sources: [src/index.ts:19-47](), [src/index.ts:71-100]()

## CLI and Programmatic Usage

The codebase supports both CLI and programmatic usage patterns:

```mermaid
graph TD
    subgraph "Usage Patterns"
        CLI["CLI Usage<br>$ minimax-mcp-js --mode rest --port 3000"]
        Programmatic["Programmatic Usage<br>import { startMiniMaxMCP } from 'minimax-mcp-js';<br>startMiniMaxMCP(config);"]
    end
    
    CLI -->|Parses Arguments| CLIEntry["isCLIEntry() Function"]
    CLIEntry -->|YES| YargsParser["Yargs CLI Parser"]
    YargsParser -->|Creates Config| StartFunction["startMiniMaxMCP()"]
    
    Programmatic -->|Direct Call| StartFunction
    
    StartFunction -->|Initialize| Server["MCP Server Instance"]
```

Sources: [src/index.ts:49-69](), [src/index.ts:71-100](), [package.json:7-9]()

## Build and Package Structure

The project is built using TypeScript and produces a compiled output in the `build/` directory.

```mermaid
graph LR
    subgraph "Build Process"
        TSC["TypeScript Compiler<br>(tsc)"]
        SRC["src/**/*.ts"]
        BuildDir["build/**/*.js"]
        
        SRC -->|Compilation| TSC
        TSC -->|Output| BuildDir
        
        BuildDir -->|Main Entry| IndexJS["build/index.js"]
        IndexJS -->|Executable| BinCommand["$ minimax-mcp-js"]
    end
```

Sources: [package.json:10-19](), [tsconfig.json:1-16](), [package.json:7-9]()

## Configuration Files

MiniMax MCP JS supports configuration through multiple sources, with configuration files being one option.

```mermaid
graph TB
    subgraph "Configuration Files"
        ExampleConfig["example.minimax-config.json"]
        ActualConfig["minimax-config.json<br>(User Created)"]
        
        ExampleConfig -->|Reference For| ActualConfig
        ActualConfig -->|Loaded By| ConfigManager["ConfigManager"]
    end
```

Sources: [example.minimax-config.json:1-11]()

## Code to System Architecture Mapping

This diagram maps the code files and classes to the system components described in the system architecture:

```mermaid
graph TD
    subgraph "Code Structure"
        IndexTS["src/index.ts<br>startMiniMaxMCP()"]
        ServerTS["src/mcp-server.ts<br>MCPServer"]
        RestServerTS["src/mcp-rest-server.ts<br>MCPRestServer"]
        SSEServerTS["src/mcp-sse-server.ts<br>MCPSSEServer"]
        ConfigManagerTS["src/config/ConfigManager.ts<br>ConfigManager"]
        
        TTSAPI["src/api/tts.ts<br>TTSAPI"]
        ImageAPI["src/api/image.ts<br>ImageAPI"]
        VideoAPI["src/api/video.ts<br>VideoAPI"]
        VoiceAPI["src/api/voice.ts<br>VoiceAPI"]
        VoiceCloneAPI["src/api/voice-clone.ts<br>VoiceCloneAPI"]
        BaseAPI["src/utils/api.ts<br>MiniMaxAPI"]
    end
    
    subgraph "System Architecture"
        EntryPoint["Entry Point<br>startMiniMaxMCP()"]
        Transport["Transport Layer"]
        APIClients["API Client Layer"]
        ExternalAPI["MiniMax External API"]
    end
    
    IndexTS -.->|Maps to| EntryPoint
    ServerTS -.->|Maps to| Transport
    RestServerTS -.->|Maps to| Transport
    SSEServerTS -.->|Maps to| Transport
    
    TTSAPI -.->|Maps to| APIClients
    ImageAPI -.->|Maps to| APIClients
    VideoAPI -.->|Maps to| APIClients
    VoiceAPI -.->|Maps to| APIClients
    VoiceCloneAPI -.->|Maps to| APIClients
    BaseAPI -.->|Maps to| APIClients
    
    ConfigManagerTS -.->|Configures| Transport
    ConfigManagerTS -.->|Configures| APIClients
    
    APIClients -.->|Communicates with| ExternalAPI
```

Sources: [src/index.ts:7-17](), [src/index.ts:19-47](), [src/index.ts:102-111]()

## Directory Tree

```
minimax-mcp-js/
├── build/             # Compiled JavaScript output
├── src/               # TypeScript source code
│   ├── api/           # API client implementations
│   │   ├── image.ts   # Image generation API
│   │   ├── tts.ts     # Text-to-speech API
│   │   ├── video.ts   # Video generation API
│   │   ├── voice.ts   # Voice API
│   │   └── voice-clone.ts # Voice cloning API
│   ├── config/        # Configuration management
│   │   └── ConfigManager.ts
│   ├── const/         # Constants and defaults
│   │   └── index.ts
│   ├── exceptions/    # Custom error types
│   │   └── index.ts
│   ├── types/         # TypeScript type definitions
│   │   └── index.ts
│   ├── utils/         # Utility functions
│   │   ├── api.ts     # Base API client
│   │   └── file.ts    # File handling utilities
│   ├── index.ts       # Main entry point
│   ├── mcp-server.ts  # STDIO server implementation
│   ├── mcp-rest-server.ts # REST server implementation
│   └── mcp-sse-server.ts  # SSE server implementation
├── package.json       # Project metadata and dependencies
├── tsconfig.json      # TypeScript configuration
└── example.minimax-config.json # Example configuration file
```

Sources: [package.json:60-64](), [src/index.ts:102-111]()

## Package Structure

The npm package includes only the necessary files for deployment:

| Included Files | Purpose |
|----------------|---------|
| `build/` | Compiled JavaScript files ready for use |
| `README.md` | English documentation |
| `README.zh-CN.md` | Chinese documentation |

Sources: [package.json:60-64]()

The package is designed to be used both as a CLI tool and as a library that can be imported into other JavaScript/TypeScript projects.

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page documents the external dependencies used by MiniMax MCP JS, their purposes, and how they integrate with the system architecture. For details on the overall system structure, see [System Architecture](#3).

## Overview

MiniMax MCP JS relies on several carefully selected dependencies to provide its functionality. These dependencies can be categorized into core MCP protocol libraries, HTTP and API utilities, command-line tools, and development tooling.

```mermaid
flowchart TD
    subgraph "MiniMax MCP JS Dependencies"
        subgraph "Core MCP Protocol"
            MCP["@modelcontextprotocol/sdk"]
            ChatMCP["@chatmcp/sdk"]
        end
        
        subgraph "HTTP & API Utilities"
            Axios["axios"]
            Express["express"]
            CORS["cors"]
        end
        
        subgraph "Command Line & Validation"
            Yargs["yargs"]
            Zod["zod"]
        end
        
        subgraph "Development Tools"
            TypeScript["typescript"]
            Prettier["prettier"]
            TypeDefs["TypeScript type definitions"]
        end
    end
```

Sources: [package.json:39-46](), [package.json:48-54]()

## Runtime Dependencies

The MiniMax MCP JS library relies on the following runtime dependencies to provide its core functionality:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `@modelcontextprotocol/sdk` | ^1.7.0 | Core MCP protocol implementation |
| `@chatmcp/sdk` | ^1.0.5 | Chat-specific MCP functionality |
| `axios` | ^1.8.4 | HTTP client for API requests |
| `cors` | ^2.8.5 | Cross-Origin Resource Sharing middleware |
| `express` | ^4.18.2 | Web server framework for REST and SSE servers |
| `yargs` | 18.0.0-candidate.4 | Command-line argument parsing |
| `zod` | ^3.24.2 | Schema validation and type definitions |

Sources: [package.json:39-46]()

### Core MCP Protocol Libraries

```mermaid
flowchart TD
    Client["MCP Client"]
    MCPServer["MCPServer Classes"]
    
    subgraph "MCP Protocol Dependencies"
        MCP["@modelcontextprotocol/sdk"]
        ChatMCP["@chatmcp/sdk"]
    end
    
    Client -->|"Uses MCP Protocol"| MCP
    MCP -->|"Provides protocol implementation"| MCPServer
    ChatMCP -->|"Extends MCP functionality"| MCPServer
```

- **@modelcontextprotocol/sdk (v1.7.0)**: Provides the core implementation of the Model Context Protocol (MCP). This dependency enables MiniMax MCP JS to communicate with MCP clients like Claude and Cursor following the protocol specification.

- **@chatmcp/sdk (v1.0.5)**: Extends the base MCP SDK with chat-specific functionality. This dependency relies on the base MCP SDK and adds features relevant to chat-based AI interactions.

Sources: [package.json:39-46]()

### HTTP and API Utilities

```mermaid
flowchart LR
    subgraph "Transport Modes"
        REST["MCPRestServer"]
        SSE["MCPSSEServer"]
    end
    
    subgraph "HTTP Dependencies"
        Express["express"]
        CORS["cors"]
        Axios["axios"]
    end
    
    subgraph "External Services"
        MiniMaxAPI["MiniMax External API"]
    end
    
    Express -->|"Provides web server"| REST
    Express -->|"Provides web server"| SSE
    CORS -->|"Enables cross-origin requests"| REST
    CORS -->|"Enables cross-origin requests"| SSE
    Axios -->|"Makes HTTP requests"| MiniMaxAPI
```

- **axios (v1.8.4)**: A promise-based HTTP client used for making requests to the MiniMax external API. Axios is used by the `MiniMaxAPI` class and its derivatives to communicate with MiniMax services.

- **express (v4.18.2)**: A web application framework used to implement the REST and SSE transport modes. Express provides routing, middleware support, and HTTP utilities required for these server implementations.

- **cors (v2.8.5)**: Middleware for Express that enables Cross-Origin Resource Sharing, allowing the REST and SSE servers to accept requests from different domains, which is important for client integration.

Sources: [package.json:39-46]()

### Command Line and Validation

```mermaid
flowchart TD
    CLI["Command Line Interface"]
    Config["Configuration System"]
    APISchemas["API Request/Response Schemas"]
    
    subgraph "Command Line & Validation Dependencies"
        Yargs["yargs"]
        Zod["zod"]
    end
    
    CLI -->|"Parses arguments"| Yargs
    Yargs -->|"Provides parsed options"| Config
    APISchemas -->|"Define schemas with"| Zod
    Zod -->|"Validates request/response data"| APISchemas
```

- **yargs (v18.0.0-candidate.4)**: A command-line argument parser that helps handle CLI options, commands, and arguments. Used to process command-line parameters when running MiniMax MCP JS as a standalone application.

- **zod (v3.24.2)**: A TypeScript-first schema validation library. Zod is used to define, validate, and transform data schemas for API requests and responses, ensuring type safety and data integrity throughout the application.

Sources: [package.json:39-46]()

## Development Dependencies

In addition to runtime dependencies, MiniMax MCP JS uses several development dependencies to aid in the development process:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `@types/cors` | ^2.8.17 | TypeScript type definitions for cors |
| `@types/express` | ^5.0.1 | TypeScript type definitions for express |
| `@types/node` | ^22.14.1 | TypeScript type definitions for Node.js |
| `@types/yargs` | ^17.0.33 | TypeScript type definitions for yargs |
| `prettier` | ^3.2.1 | Code formatting |
| `typescript` | ^5.8.3 | TypeScript compiler |

Sources: [package.json:48-54]()

### TypeScript and Type Definitions

```mermaid
flowchart TD
    TS["TypeScript"]
    TypeDefs["Type Definitions (@types/*)"]
    Build["Build Process"]
    
    TS -->|"Compiles code"| Build
    TypeDefs -->|"Provide typing for"| TS
    
    subgraph "Type Definition Dependencies"
        CorsTypes["@types/cors"]
        ExpressTypes["@types/express"]
        NodeTypes["@types/node"]
        YargsTypes["@types/yargs"]
    end
    
    CorsTypes -->|"Types for"| TypeDefs
    ExpressTypes -->|"Types for"| TypeDefs
    NodeTypes -->|"Types for"| TypeDefs
    YargsTypes -->|"Types for"| TypeDefs
```

- **typescript (v5.8.3)**: The TypeScript compiler that transpiles TypeScript code to JavaScript. The project is built with TypeScript to leverage static typing, which helps catch errors during development.

- **@types/* packages**: TypeScript type definitions for JavaScript libraries. These provide type information for TypeScript to use when checking code that imports external libraries.

### Code Quality Tools

- **prettier (v3.2.1)**: A code formatter that enforces a consistent code style across the project. The project includes npm scripts for formatting and linting code using Prettier.

Sources: [package.json:48-54]()

## Environment Requirements

MiniMax MCP JS specifies minimum versions for its runtime environment:

```mermaid
graph LR
    subgraph "Environment Requirements"
        Node["Node.js >= 20.0.0"]
        PNPM["pnpm >= 8.0.0"]
    end
    
    subgraph "Project"
        MCP["MiniMax MCP JS"]
    end
    
    Node -->|"Required by"| MCP
    PNPM -->|"Package manager for"| MCP
```

- **Node.js >= 20.0.0**: The project requires Node.js version 20.0.0 or higher, which ensures access to modern JavaScript features and APIs.

- **pnpm >= 8.0.0**: The project uses pnpm as its package manager, requiring version 8.0.0 or higher.

Sources: [package.json:56-59]()

## Dependency Integration with System Components

The following diagram illustrates how key dependencies integrate with major system components:

```mermaid
flowchart TD
    Client["MCP Client<br>(Claude/Cursor)"]
    
    subgraph "MiniMax MCP JS"
        subgraph "Server Layer"
            MCPServer["MCPServer (STDIO)"]
            MCPRestServer["MCPRestServer"]
            MCPSSEServer["MCPSSEServer"]
        end
        
        subgraph "API Layer"
            MiniMaxAPI["MiniMaxAPI"]
            MediaService["MediaService"]
            SpecializedAPIs["Specialized APIs<br>(TTSAPI, ImageAPI, etc.)"]
        end
        
        ConfigManager["ConfigManager"]
    end
    
    ExternalAPI["MiniMax External API"]
    
    Client -->|"@modelcontextprotocol/sdk"| MCPServer
    Client -->|"@modelcontextprotocol/sdk"| MCPRestServer
    Client -->|"@modelcontextprotocol/sdk"| MCPSSEServer
    
    MCPRestServer -->|"express, cors"| Client
    MCPSSEServer -->|"express, cors"| Client
    
    ConfigManager -->|"yargs"| MCPServer
    ConfigManager -->|"yargs"| MCPRestServer
    ConfigManager -->|"yargs"| MCPSSEServer
    
    MiniMaxAPI -->|"axios"| ExternalAPI
    SpecializedAPIs -->|"zod"| MiniMaxAPI
    MediaService -->|"zod"| SpecializedAPIs
```

Sources: [package.json:39-46]()

## Conclusion

MiniMax MCP JS leverages a carefully selected set of dependencies to provide its functionality. The core MCP protocol libraries enable communication with MCP clients, HTTP utilities facilitate web API integrations, command-line tools support CLI operation, and development dependencies aid in building and maintaining the codebase.

Understanding these dependencies is crucial for developers looking to maintain, extend, or contribute to the MiniMax MCP JS library. For details on the overall project structure, see [Project Structure](#8.1).