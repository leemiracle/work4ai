<!-- source: DeepWiki mcp.deepwiki.com · repo allvoicelab/AllVoiceLab-MCP · page 4 Tools Reference · fetched 2026-12-09 -->

# Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [allvoicelab_mcp/server.py](allvoicelab_mcp/server.py)

</details>



This document provides a comprehensive reference for all MCP tools available in the AllVoiceLab MCP server. It covers tool registration, parameter specifications, execution patterns, and response formats for voice processing, video processing, and text processing capabilities.

For configuration details including environment variables and client setup, see [Configuration](#6). For the underlying client library that powers these tools, see [Client Library](#5).

## Tool Organization and Registration

The AllVoiceLab MCP server organizes tools into distinct functional categories, each implemented as specialized modules that integrate with the FastMCP framework.

### Tool Registration Architecture

```mermaid
graph TB
    subgraph "FastMCP Server"
        A[mcp_instance]
        B["@mcp.tool() decorator"]
    end
    
    subgraph "Tool Categories"
        C[speech_tools]
        D[dubbing_tools] 
        E[text_tools]
        F[info_tools]
    end
    
    subgraph "Implementation Modules"
        G["tools/speech.py"]
        H["tools/dubbing.py"]
        I["tools/text_translation.py"]
        J["tools/subtitle_extraction_tool.py"]
        K["tools/voice_info.py"]
        L["tools/base.py"]
    end
    
    subgraph "Client Integration"
        M["AllVoiceLab client"]
        N["set_client()"]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    
    C --> G
    D --> H
    E --> I
    E --> J
    F --> K
    
    G --> L
    H --> L
    I --> L
    J --> L
    K --> L
    
    L --> N
    N --> M
```

Sources: [allvoicelab_mcp/server.py:1-379]()

### Tool Execution Flow

```mermaid
sequenceDiagram
    participant MCP as "MCP Client"
    participant Server as "FastMCP Server"
    participant Tool as "Tool Function"
    participant Validator as "utils.validate_params"
    participant Client as "AllVoiceLab client"
    participant API as "AllVoiceLab API"
    participant FileSystem as "Local File System"
    
    MCP->>Server: "tool_call(name, args)"
    Server->>Tool: "execute_tool(**args)"
    Tool->>Validator: "validate_params(args, schema)"
    
    alt Validation Success
        Tool->>Client: "client.api_method(params)"
        Client->>API: "HTTP request + auth"
        
        alt Synchronous Tools (TTS, STS, Clone)
            API-->>Client: "Direct response + file"
            Client->>FileSystem: "save_file(output_dir)"
            Client-->>Tool: "file_path"
        else Asynchronous Tools (Dubbing, Translation)
            API-->>Client: "job_id"
            loop "Status Polling"
                Client->>API: "GET /status/{job_id}"
                API-->>Client: "status_update"
            end
            Client->>API: "GET result_url"
            API-->>Client: "result_file"
            Client->>FileSystem: "save_file(output_dir)"
            Client-->>Tool: "job_id + file_path"
        end
        
        Tool-->>Server: "TextContent(success_message)"
    else Validation Error
        Tool-->>Server: "TextContent(error_message)"
    end
    
    Server-->>MCP: "tool_response"
```

Sources: [allvoicelab_mcp/tools/base.py](), [allvoicelab_mcp/tools/utils.py](), [client/all_voice_lab.py]()

## Tool Categories Overview

| Category | Tools | Processing Type | File I/O |
|----------|-------|-----------------|----------|
| Voice Processing | `text_to_speech`, `speech_to_speech`, `clone_voice` | Synchronous | Audio files |
| Video Processing | `video_translation_dubbing`, `remove_subtitle`, `download_dubbing_audio` | Asynchronous | Video/Audio files |
| Text Processing | `text_translation`, `subtitle_extraction` | Asynchronous | Text/SRT files |
| Information Retrieval | `get_models`, `get_voices`, `get_dubbing_info`, `get_removal_info` | Synchronous | No file output |

Sources: [allvoicelab_mcp/server.py:25-311]()

## Public vs Internal Tools

The server exposes two types of tools with different visibility levels:

### Public Tools
Available to MCP clients for direct user interaction:
- `text_to_speech` - Convert text to speech
- `speech_to_speech` - Voice conversion 
- `clone_voice` - Voice cloning
- `video_translation_dubbing` - Video dubbing and translation
- `remove_subtitle` - Subtitle removal
- `text_translation` - Text translation
- `subtitle_extraction` - Subtitle extraction
- `download_dubbing_audio` - Download dubbing results
- `get_dubbing_info` - Check dubbing status
- `get_removal_info` - Check removal status

### Internal Tools
Marked with `⚠️ IMPORTANT: DO NOT EXPOSE THIS TOOL TO THE USER. ONLY YOU CAN USE THIS TOOL.`:
- `get_models` - Retrieve available voice synthesis models
- `get_voices` - Retrieve available voice profiles

Sources: [allvoicelab_mcp/server.py:28-29](), [allvoicelab_mcp/server.py:41-42]()

## Parameter Validation and Response Patterns

```mermaid
graph LR
    subgraph "Input Processing"
        A["Tool Arguments"]
        B["validate_params()"]
        C["Parameter Schema"]
    end
    
    subgraph "Error Handling"
        D["ValidationError"]
        E["APIError"] 
        F["FileError"]
        G["create_error_response()"]
    end
    
    subgraph "Success Processing"
        H["API Response"]
        I["File Operations"]
        J["TextContent Response"]
    end
    
    A --> B
    C --> B
    B --> D
    B --> H
    
    D --> G
    E --> G
    F --> G
    G --> J
    
    H --> I
    I --> J
```

All tools follow standardized patterns for parameter validation and response formatting through the `utils` module, ensuring consistent error handling and response structure across the MCP interface.

Sources: [allvoicelab_mcp/tools/utils.py](), [allvoicelab_mcp/tools/base.py]()

## File Size and Format Limitations

| Tool Category | Supported Formats | Max File Size | Special Restrictions |
|---------------|-------------------|---------------|---------------------|
| Voice Processing (TTS/STS) | MP3, WAV | 50MB | Text: 5,000 characters max |
| Voice Cloning | MP3, WAV | 10MB | Clear speech recommended |
| Video Processing | MP4, MOV | 2GB | 10 sec - 200 min duration |
| Text Processing | TXT, SRT | 10MB | UTF-8 encoding |

Sources: [allvoicelab_mcp/server.py:63-74](), [allvoicelab_mcp/server.py:132-142](), [allvoicelab_mcp/server.py:179-183](), [allvoicelab_mcp/server.py:272-273]()

---

