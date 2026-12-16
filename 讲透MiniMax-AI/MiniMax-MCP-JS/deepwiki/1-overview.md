<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-MCP-JS · page 1 Overview · fetched 2026-12-14 -->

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

