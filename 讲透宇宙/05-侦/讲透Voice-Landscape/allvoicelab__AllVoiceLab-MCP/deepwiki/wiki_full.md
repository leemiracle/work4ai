# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/README_CN.md](doc/README_CN.md)

</details>



This document provides a high-level introduction to the AllVoiceLab MCP repository, which implements a Model Context Protocol (MCP) server that acts as a bridge between MCP clients and AllVoiceLab's AI voice processing services. The server enables natural language interactions with powerful voice generation, video translation, and audio processing capabilities through standardized MCP tooling.

For detailed installation and setup instructions, see [Getting Started](#2). For comprehensive tool documentation, see [Tools Reference](#4). For information about the underlying client library that interfaces with AllVoiceLab APIs, see [Client Library](#5).

## System Purpose and Scope

The AllVoiceLab MCP server serves as a protocol adapter that exposes AllVoiceLab's cloud-based AI voice services through the Model Context Protocol interface. This allows MCP-compatible clients like Claude Desktop, Cursor, Windsurf, and OpenAI Agents to access advanced voice processing capabilities through natural language commands.

The server handles both synchronous operations (immediate processing like text-to-speech) and asynchronous operations (job-based processing like video translation), managing API authentication, file I/O, and response formatting automatically.

**Primary Use Cases:**
- Short drama localization for global markets
- AI-generated audiobook production  
- AI-powered film/TV narration workflows
- Real-time voice conversion and cloning
- Multilingual video dubbing and subtitle processing

Sources: [README.md:16-31]()

## Core Architecture

The system implements a three-tier architecture where MCP clients communicate with the `FastMCP` server, which proxies requests to regional AllVoiceLab API endpoints while managing local file operations.

**MCP Server to Code Entity Mapping**

```mermaid
graph TB
    subgraph "MCP_Clients" ["MCP Client Layer"]
        claude["Claude Desktop"]
        cursor["Cursor IDE"]
        windsurf["Windsurf IDE"]
        openai["OpenAI Agents"]
    end
    
    subgraph "FastMCP_Server" ["allvoicelab_mcp.server"]
        main_server["main()"]
        tool_registry["@server.tool() decorators"]
        fastmcp_app["FastMCP app instance"]
    end
    
    subgraph "Tool_Implementation" ["allvoicelab_mcp.tools modules"]
        speech_tools["tools.speech.py"]
        dubbing_tools["tools.dubbing.py"]
        text_tools["tools.text_translation.py"]
        subtitle_tools["tools.subtitle_extraction_tool.py"]
        voice_info_tools["tools.voice_info.py"]
        base_tools["tools.base.py"]
        utils_tools["tools.utils.py"]
    end
    
    subgraph "Client_Layer" ["client.all_voice_lab.AllVoiceLab"]
        api_client["AllVoiceLab class"]
        model_classes["client.model classes"]
        http_requests["requests library"]
    end
    
    subgraph "External_APIs" ["AllVoiceLab Cloud Services"]
        global_api["api.allvoicelab.com"]
        china_api["api.allvoicelab.cn"]
    end
    
    claude --> main_server
    cursor --> main_server
    windsurf --> main_server
    openai --> main_server
    
    main_server --> tool_registry
    tool_registry --> fastmcp_app
    
    fastmcp_app --> speech_tools
    fastmcp_app --> dubbing_tools
    fastmcp_app --> text_tools
    fastmcp_app --> subtitle_tools
    fastmcp_app --> voice_info_tools
    
    speech_tools --> base_tools
    dubbing_tools --> base_tools
    text_tools --> base_tools
    subtitle_tools --> base_tools
    voice_info_tools --> base_tools
    
    base_tools --> utils_tools
    base_tools --> api_client
    
    api_client --> model_classes
    api_client --> http_requests
    
    http_requests --> global_api
    http_requests --> china_api
```

Sources: [README.md:17-18](), [allvoicelab_mcp/server.py](), [allvoicelab_mcp/tools/](), [client/all_voice_lab.py]()

## Available Tools and Capabilities

The server exposes seven main tools through the MCP interface, each implemented as decorated functions in the `allvoicelab_mcp.tools` modules:

| Tool Function | Implementation Module | API Operation | Processing Type |
|---------------|----------------------|---------------|-----------------|
| `text_to_speech` | `tools.speech.py` | TTS generation | Synchronous |
| `speech_to_speech` | `tools.speech.py` | Voice conversion | Synchronous |
| `clone_voice` | `tools.speech.py` | Voice cloning | Synchronous |
| `video_translation_dubbing` | `tools.dubbing.py` | Video translation | Asynchronous |
| `remove_subtitle` | `tools.dubbing.py` | Subtitle removal | Asynchronous |
| `text_translation` | `tools.text_translation.py` | Text translation | Synchronous |
| `subtitle_extraction` | `tools.subtitle_extraction_tool.py` | OCR subtitle extraction | Asynchronous |

**Internal Tools (Not Exposed to MCP Clients):**
- `get_models`: Retrieves available voice models from `tools.voice_info.py`
- `get_voices`: Retrieves available voice profiles from `tools.voice_info.py`

Sources: [README.md:75-85](), [allvoicelab_mcp/server.py](), [allvoicelab_mcp/tools/]()

## MCP Integration Model

The server integrates with MCP clients through standardized configuration and command execution patterns. The entry point is defined in `pyproject.toml` as a console script that launches the `FastMCP` server.

**MCP Client Configuration Flow**

```mermaid
sequenceDiagram
    participant client as "MCP Client"
    participant config as "claude_desktop_config.json"
    participant uvx as "uvx package manager"
    participant console_script as "allvoicelab-mcp console script"
    participant server_main as "allvoicelab_mcp.server:main"
    participant fastmcp as "FastMCP()"
    
    client->>config: "Load MCP server configuration"
    config->>uvx: "command: uvx, args: [allvoicelab-mcp]"
    uvx->>console_script: "Execute package entry point"
    console_script->>server_main: "Call main() function"
    server_main->>fastmcp: "Initialize FastMCP app with tools"
    fastmcp-->>server_main: "MCP server instance"
    server_main-->>client: "MCP protocol communication"
    
    Note over client,fastmcp: "Environment variables: ALLVOICELAB_API_KEY, ALLVOICELAB_API_DOMAIN, ALLVOICELAB_BASE_PATH"
```

Sources: [README.md:48-72](), [pyproject.toml](), [allvoicelab_mcp/server.py]()

## Regional API Architecture

The system supports two regional deployments of AllVoiceLab services, with API keys and domains that must match by region to ensure proper authentication and service access.

| Region | API Domain | Key Source |
|--------|------------|------------|
| Global | `api.allvoicelab.com` | [AllVoiceLab Global](https://www.allvoicelab.com/workbench/api-keys) |
| China Mainland | `api.allvoicelab.cn` | [AllVoiceLab China](https://www.allvoicelab.cn/workbench/api-keys) |

The `client.all_voice_lab.AllVoiceLab` class automatically routes requests to the appropriate regional endpoint based on the `ALLVOICELAB_API_DOMAIN` environment variable, with all HTTP communication handled through the `requests` library.

Sources: [README.md:41-46](), [client/all_voice_lab.py]()

## File System Integration

The server manages local file operations for both input processing and output storage, with configurable base paths and automatic logging.

**File Management Structure**

```mermaid
graph LR
    subgraph "Environment_Config" ["Environment Configuration"]
        base_path_env["ALLVOICELAB_BASE_PATH"]
        api_key_env["ALLVOICELAB_API_KEY"]
        api_domain_env["ALLVOICELAB_API_DOMAIN"]
    end
    
    subgraph "File_Operations" ["File System Operations"]
        input_files["Input Files<br/>(audio, video, text)"]
        output_dir["Output Directory<br/>(configured path)"]
        log_file["~/.mcp/allvoicelab_mcp.log"]
    end
    
    subgraph "Tool_Functions" ["Tool Processing"]
        file_validation["utils.validate_file_path()"]
        response_formatting["utils.create_text_content()"]
        async_polling["Asynchronous job polling"]
        sync_processing["Synchronous API calls"]
    end
    
    base_path_env --> output_dir
    api_key_env --> sync_processing
    api_key_env --> async_polling
    api_domain_env --> sync_processing
    api_domain_env --> async_polling
    
    input_files --> file_validation
    file_validation --> sync_processing
    file_validation --> async_polling
    
    sync_processing --> output_dir
    async_polling --> output_dir
    
    sync_processing --> response_formatting
    async_polling --> response_formatting
    
    sync_processing --> log_file
    async_polling --> log_file
```

Sources: [README.md:60](), [README.md:156-160](), [allvoicelab_mcp/tools/utils.py](), [allvoicelab_mcp/tools/base.py]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This document provides step-by-step instructions for installing, configuring, and setting up the AllVoiceLab Model Context Protocol (MCP) server. The guide covers installation via `uvx`, environment configuration, and integration with MCP clients such as Claude Desktop and Cursor.

For detailed information about the available tools and their capabilities, see [Tools Reference](#4). For advanced configuration options and regional settings, see [Configuration](#6).

## Prerequisites

Before installing the AllVoiceLab MCP server, ensure you have the following requirements:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Python | ≥ 3.11 | Runtime environment |
| uv | Latest | Package manager and execution |
| AllVoiceLab API Key | Valid | Authentication with AllVoiceLab services |

### API Key and Regional Configuration

The AllVoiceLab MCP server requires an API key that corresponds to your regional endpoint. **Important**: API keys and domains must match the same region to avoid authentication errors.

| Region | API Key Source | API Domain |
|--------|---------------|------------|
| Global | [AllVoiceLab Global](https://www.allvoicelab.com/workbench/api-keys) | `https://api.allvoicelab.com` |
| Mainland China | [AllVoiceLab China](https://www.allvoicelab.cn/workbench/api-keys) | `https://api.allvoicelab.cn` |

Sources: [README.md:39-46]()

## Installation Process

The installation process involves installing the `uv` package manager and then using it to install the AllVoiceLab MCP package.

```mermaid
flowchart TD
    Start["Start Installation"] --> CheckUV["Check uv Installation"]
    CheckUV -->|Not Installed| InstallUV["curl -LsSf https://astral.sh/uv/install.sh | sh"]
    CheckUV -->|Already Installed| VerifyPython["Verify Python ≥ 3.11"]
    InstallUV --> VerifyPython
    VerifyPython --> InstallMCP["uvx allvoicelab-mcp"]
    InstallMCP --> Verify["Verify Installation"]
    Verify --> Complete["Installation Complete"]
    
    subgraph "Package Details"
        PackageName["allvoicelab-mcp"]
        EntryPoint["allvoicelab_mcp.server:main"]
        Dependencies["mcp[cli]>=1.6.0<br/>requests>=2.32.3"]
    end
    
    InstallMCP -.-> PackageName
    PackageName -.-> EntryPoint
    PackageName -.-> Dependencies
```

### Step 1: Install uv Package Manager

Install the `uv` package manager if not already available:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Step 2: Install AllVoiceLab MCP Server

The MCP server is distributed as a Python package and can be executed directly via `uvx`:

```bash
uvx allvoicelab-mcp
```

This command will automatically download and install the package with all dependencies when first executed by an MCP client.

Sources: [README.md:40](), [pyproject.toml:30-31]()

## Environment Configuration

The AllVoiceLab MCP server requires specific environment variables for proper operation. These variables control API authentication, regional endpoints, and file storage locations.

```mermaid
flowchart LR
    subgraph "Required Environment Variables"
        APIKey["ALLVOICELAB_API_KEY<br/>Authentication token"]
        APIDomain["ALLVOICELAB_API_DOMAIN<br/>Regional endpoint URL"]
    end
    
    subgraph "Optional Environment Variables"
        BasePath["ALLVOICELAB_BASE_PATH<br/>Output file directory<br/>(default: user home)"]
    end
    
    subgraph "AllVoiceLab Client Usage"
        ClientInit["client/all_voice_lab.py<br/>AllVoiceLab.__init__()"]
        APIRequests["HTTP requests to<br/>configured domain"]
        FileOperations["File I/O operations<br/>in base path"]
    end
    
    APIKey --> ClientInit
    APIDomain --> ClientInit
    BasePath --> FileOperations
    ClientInit --> APIRequests
```

### Required Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `ALLVOICELAB_API_KEY` | Your AllVoiceLab API authentication key | `avl_key_1234567890abcdef` |
| `ALLVOICELAB_API_DOMAIN` | Regional API endpoint URL | `https://api.allvoicelab.com` |

### Optional Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `ALLVOICELAB_BASE_PATH` | Directory for storing output files | User home directory |

Sources: [README.md:58-61](), [README.md:41-46]()

## MCP Client Setup

The AllVoiceLab MCP server integrates with various MCP clients through standardized configuration. Each client requires adding the server configuration to their respective settings files.

```mermaid
sequenceDiagram
    participant Client as "MCP Client<br/>(Claude Desktop/Cursor)"
    participant Config as "claude_desktop_config.json"
    participant UVX as "uvx command"
    participant Server as "allvoicelab_mcp.server:main"
    participant AllVoiceLab as "AllVoiceLab API"
    
    Client->>Config: "Read MCP server configuration"
    Config->>UVX: "Launch: uvx allvoicelab-mcp"
    UVX->>Server: "Execute main() function"
    Server->>Server: "Initialize FastMCP server"
    Server->>Server: "Register tools from tools/ modules"
    Note over Client,AllVoiceLab: "Server ready for tool execution"
    Client->>Server: "Call MCP tool (e.g., text_to_speech)"
    Server->>AllVoiceLab: "Forward API request with auth"
    AllVoiceLab->>Server: "Return result"
    Server->>Client: "Return formatted response"
```

### Claude Desktop Configuration

Add the following configuration to your Claude Desktop settings:

1. Navigate to: **Claude > Settings > Developer > Edit Config**
2. Edit the `claude_desktop_config.json` file:

```json
{
  "mcpServers": {
    "AllVoiceLab": {
      "command": "uvx",
      "args": ["allvoicelab-mcp"],
      "env": {
        "ALLVOICELAB_API_KEY": "<insert-your-api-key-here>",
        "ALLVOICELAB_API_DOMAIN": "<insert-api-domain-here>",
        "ALLVOICELAB_BASE_PATH": "<optional-output-directory>"
      }
    }
  }
}
```

**Windows Users**: Enable "Developer Mode" in Claude Desktop by clicking **Help** in the hamburger menu and selecting **Enable Developer Mode**.

### Cursor Configuration

1. Navigate to: **Cursor > Preferences > Cursor Settings > MCP**
2. Click **Add new global MCP Server**
3. Use the same configuration structure as shown above for Claude Desktop

Sources: [README.md:48-72]()

## Verification and Testing

After completing the installation and configuration, verify that the MCP server is working correctly.

### Basic Connectivity Test

1. Restart your MCP client (Claude Desktop/Cursor)
2. Look for the AllVoiceLab tools in the available tools list
3. Test with a simple command: "Convert 'Hello World' to speech"

### Available Tools Verification

The server should register the following tools upon successful startup:

| Tool Category | Tool Names |
|---------------|------------|
| Voice Processing | `text_to_speech`, `speech_to_speech`, `clone_voice` |
| Video Processing | `video_translation_dubbing`, `remove_subtitle`, `download_dubbing_audio` |
| Text Processing | `text_translation`, `subtitle_extraction` |
| Internal Tools | `get_models`, `get_voices` |

### Log File Locations

Monitor the server logs for troubleshooting:

| Platform | Log File Path |
|----------|---------------|
| Windows | `C:\Users\<Username>\.mcp\allvoicelab_mcp.log` |
| macOS/Linux | `~/.mcp/allvoicelab_mcp.log` |

Sources: [README.md:75-86](), [README.md:154-160]()

## Next Steps

Once the AllVoiceLab MCP server is successfully installed and configured:

1. **Explore Available Tools**: Review the comprehensive tool documentation in [Tools Reference](#4)
2. **Learn System Architecture**: Understand the server's internal structure in [System Architecture](#3)
3. **Advanced Configuration**: Configure regional settings and customization options in [Configuration](#6)
4. **Development Setup**: Set up a development environment using [Development Guide](#8)

The server is now ready to process voice, video, and text operations through your MCP client interface.

Sources: [README.md:87-153]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [allvoicelab_mcp/server.py](allvoicelab_mcp/server.py)
- [client/all_voice_lab.py](client/all_voice_lab.py)

</details>



This document describes the architectural design of the AllVoiceLab MCP (Model Context Protocol) server, including its component organization, communication patterns, and integration points. The system acts as a bridge between MCP clients and AllVoiceLab's AI voice processing APIs, providing both synchronous and asynchronous processing capabilities.

For configuration details and environment setup, see [Configuration](#6). For specific tool implementations, see [Tools Reference](#4).

## Overall System Architecture

The AllVoiceLab MCP system follows a three-tier proxy architecture that connects MCP clients to regional AllVoiceLab APIs through a centralized server component.

```mermaid
graph TB
    subgraph "MCP_Clients" ["MCP Client Layer"]
        Claude["Claude Desktop"]
        Cursor["Cursor IDE"]
        Windsurf["Windsurf IDE"]
        OpenAI["OpenAI Agents"]
    end
    
    subgraph "MCP_Server" ["AllVoiceLab MCP Server"]
        FastMCP["FastMCP Server<br/>allvoicelab_mcp/server.py"]
        ToolRouter["Tool Router<br/>mcp.tool() registrations"]
        AllVoiceLabClient["AllVoiceLab Client<br/>client/all_voice_lab.py"]
    end
    
    subgraph "External_APIs" ["AllVoiceLab Cloud APIs"]
        GlobalAPI["Global API<br/>api.allvoicelab.com"]
        ChinaAPI["China API<br/>api.allvoicelab.cn"]
    end
    
    subgraph "File_System" ["Local File System"]
        InputFiles["Input Files<br/>Audio/Video/Text"]
        OutputFiles["Output Files<br/>ALLVOICELAB_BASE_PATH"]
        LogFiles["Log Files<br/>~/.mcp/allvoicelab_mcp.log"]
    end
    
    Claude --> FastMCP
    Cursor --> FastMCP
    Windsurf --> FastMCP
    OpenAI --> FastMCP
    
    FastMCP --> ToolRouter
    ToolRouter --> AllVoiceLabClient
    AllVoiceLabClient --> GlobalAPI
    AllVoiceLabClient --> ChinaAPI
    
    ToolRouter --> InputFiles
    ToolRouter --> OutputFiles
    FastMCP --> LogFiles
```

Sources: [README.md:1-161](), [allvoicelab_mcp/server.py:1-379](), [client/all_voice_lab.py:21-850]()

## MCP Server Internal Architecture

The server component uses a modular tool-based architecture where individual capabilities are implemented as separate tools and registered with the FastMCP framework.

```mermaid
graph TD
    subgraph "Server_Core" ["FastMCP Server Core"]
        ServerMain["main()<br/>allvoicelab_mcp/server.py:350-379"]
        MCPInstance["mcp = FastMCP('AllVoiceLab')<br/>server.py:20"]
        SetupLogging["setup_logging()<br/>server.py:315-348"]
    end
    
    subgraph "Tool_Registration" ["Tool Registration Layer"]
        ToolDecorators["@mcp.tool() decorators<br/>server.py:25-311"]
        ToolFunctions["Tool Function Implementations"]
    end
    
    subgraph "Voice_Tools" ["Voice Processing Tools"]
        TextToSpeech["text_to_speech<br/>tools/speech.py"]
        SpeechToSpeech["speech_to_speech<br/>tools/speech.py"]
        CloneVoice["clone_voice<br/>tools/speech.py"]
        GetModels["get_models - INTERNAL<br/>tools/voice_info.py"]
        GetVoices["get_voices - INTERNAL<br/>tools/voice_info.py"]
    end
    
    subgraph "Video_Tools" ["Video Processing Tools"]
        VideoDubbing["video_translation_dubbing<br/>tools/dubbing.py"]
        RemoveSubtitle["remove_subtitle<br/>tools/dubbing.py"]
        DownloadDubbing["download_dubbing_file<br/>tools/dubbing.py"]
        GetDubbingInfo["get_dubbing_info<br/>tools/dubbing.py"]
        GetRemovalInfo["get_removal_info<br/>tools/dubbing.py"]
    end
    
    subgraph "Text_Tools" ["Text Processing Tools"]
        TextTranslation["text_translation_tool<br/>tools/text_translation.py"]
        SubtitleExtraction["subtitle_extraction_tool<br/>tools/subtitle_extraction_tool.py"]
    end
    
    subgraph "Base_Infrastructure" ["Base Infrastructure"]
        BaseModule["tools/base.py<br/>Client Management"]
        UtilsModule["tools/utils.py<br/>Validation & Response"]
        ClientInstance["AllVoiceLab client instance<br/>set_client(client)"]
    end
    
    ServerMain --> MCPInstance
    ServerMain --> SetupLogging
    ServerMain --> ClientInstance
    
    MCPInstance --> ToolDecorators
    ToolDecorators --> ToolFunctions
    
    ToolFunctions --> TextToSpeech
    ToolFunctions --> SpeechToSpeech
    ToolFunctions --> CloneVoice
    ToolFunctions --> GetModels
    ToolFunctions --> GetVoices
    ToolFunctions --> VideoDubbing
    ToolFunctions --> RemoveSubtitle
    ToolFunctions --> DownloadDubbing
    ToolFunctions --> GetDubbingInfo
    ToolFunctions --> GetRemovalInfo
    ToolFunctions --> TextTranslation
    ToolFunctions --> SubtitleExtraction
    
    BaseModule --> ClientInstance
    UtilsModule --> ToolFunctions
```

Sources: [allvoicelab_mcp/server.py:20-379](), [allvoicelab_mcp/tools/]()

## AllVoiceLab Client Architecture

The `AllVoiceLab` class serves as the primary interface to external APIs, handling authentication, regional routing, and HTTP communication.

```mermaid
graph LR
    subgraph "Client_Interface" ["AllVoiceLab Client Interface"]
        AllVoiceLabClass["AllVoiceLab class<br/>client/all_voice_lab.py:21-850"]
        InitMethod["__init__(api_key, api_domain)<br/>all_voice_lab.py:26-36"]
        HeadersMethod["_get_headers()<br/>all_voice_lab.py:48-67"]
        OutputPathMethod["get_output_path()<br/>all_voice_lab.py:38-46"]
    end
    
    subgraph "Sync_Operations" ["Synchronous Operations"]
        GetAllVoices["get_all_voices()<br/>all_voice_lab.py:69-95"]
        GetSupportedModel["get_supported_voice_model()<br/>all_voice_lab.py:97-124"]
        TextToSpeechMethod["text_to_speech()<br/>all_voice_lab.py:265-330"]
        SpeechToSpeechMethod["speech_to_speech()<br/>all_voice_lab.py:191-263"]
        AddVoiceMethod["add_voice()<br/>all_voice_lab.py:332-398"]
    end
    
    subgraph "Async_Operations" ["Asynchronous Operations"]
        DubbingMethod["dubbing()<br/>all_voice_lab.py:400-472"]
        SubtitleRemovalMethod["subtitle_removal()<br/>all_voice_lab.py:474-534"]
        TextTranslationMethod["text_translation()<br/>all_voice_lab.py:675-720"]
        SubtitleExtractionMethod["subtitle_extraction()<br/>all_voice_lab.py:754-815"]
    end
    
    subgraph "Status_Polling" ["Status Polling Methods"]
        GetDubbingInfoMethod["get_dubbing_info()<br/>all_voice_lab.py:536-568"]
        GetRemovalInfoMethod["get_removal_info()<br/>all_voice_lab.py:570-602"]
        GetExtractionInfoMethod["get_extraction_info()<br/>all_voice_lab.py:817-849"]
        GetTextTranslationResultMethod["get_text_translation_result()<br/>all_voice_lab.py:722-752"]
    end
    
    subgraph "Download_Operations" ["Download Operations"]
        GetDubbingAudioMethod["get_dubbing_audio()<br/>all_voice_lab.py:604-673"]
    end
    
    AllVoiceLabClass --> InitMethod
    AllVoiceLabClass --> HeadersMethod
    AllVoiceLabClass --> OutputPathMethod
    
    AllVoiceLabClass --> GetAllVoices
    AllVoiceLabClass --> GetSupportedModel
    AllVoiceLabClass --> TextToSpeechMethod
    AllVoiceLabClass --> SpeechToSpeechMethod
    AllVoiceLabClass --> AddVoiceMethod
    
    AllVoiceLabClass --> DubbingMethod
    AllVoiceLabClass --> SubtitleRemovalMethod
    AllVoiceLabClass --> TextTranslationMethod
    AllVoiceLabClass --> SubtitleExtractionMethod
    
    AllVoiceLabClass --> GetDubbingInfoMethod
    AllVoiceLabClass --> GetRemovalInfoMethod
    AllVoiceLabClass --> GetExtractionInfoMethod
    AllVoiceLabClass --> GetTextTranslationResultMethod
    
    AllVoiceLabClass --> GetDubbingAudioMethod
```

Sources: [client/all_voice_lab.py:21-850]()

## Processing Flow Patterns

The system implements two distinct processing patterns depending on the operation type.

```mermaid
sequenceDiagram
    participant MCP as "MCP Client"
    participant Server as "FastMCP Server<br/>allvoicelab_mcp/server.py"
    participant Tools as "Tool Functions<br/>tools/*.py"
    participant Client as "AllVoiceLab Client<br/>client/all_voice_lab.py"
    participant API as "AllVoiceLab API<br/>Regional Endpoint"
    participant FS as "File System"
    
    Note over MCP,FS: Synchronous Processing (TTS, STS, Voice Cloning)
    MCP->>Server: "Call text_to_speech"
    Server->>Tools: "Execute @mcp.tool decorated function"
    Tools->>Client: "client.text_to_speech()"
    Client->>API: "POST /v1/text-to-speech/create"
    API-->>Client: "Audio stream response"
    Client->>FS: "Save to output_dir"
    Client-->>Tools: "Return file path"
    Tools-->>Server: "TextContent response"
    Server-->>MCP: "File path result"
    
    Note over MCP,FS: Asynchronous Processing (Video Dubbing, Translation)
    MCP->>Server: "Call video_translation_dubbing"
    Server->>Tools: "Execute @mcp.tool decorated function"
    Tools->>Client: "client.dubbing()"
    Client->>API: "POST /v1/videotrans/dubbing"
    API-->>Client: "Job ID response"
    
    loop "Polling Loop"
        Tools->>Client: "client.get_dubbing_info(job_id)"
        Client->>API: "GET /v1/videotrans/dubbing?dubbing_id={id}"
        API-->>Client: "Status response"
        alt "Job Complete"
            Tools->>Client: "client.get_dubbing_audio(job_id)"
            Client->>API: "GET /v1/videotrans/dubbing/audio"
            API-->>Client: "Result file"
            Client->>FS: "Save result file"
        end
    end
    
    Tools-->>Server: "Job ID + File path"
    Server-->>MCP: "TextContent response"
```

Sources: [allvoicelab_mcp/tools/speech.py](), [allvoicelab_mcp/tools/dubbing.py](), [client/all_voice_lab.py:265-330](), [client/all_voice_lab.py:400-472]()

## Configuration and Environment Integration

The system's configuration architecture bridges environment variables with runtime client initialization and MCP client integration.

```mermaid
graph TB
    subgraph "Environment_Variables" ["Environment Configuration"]
        APIKey["ALLVOICELAB_API_KEY<br/>Authentication Token"]
        APIDomain["ALLVOICELAB_API_DOMAIN<br/>Regional Endpoint"]
        BasePath["ALLVOICELAB_BASE_PATH<br/>Output Directory"]
    end
    
    subgraph "MCP_Client_Config" ["MCP Client Configuration"]
        ClaudeConfig["claude_desktop_config.json<br/>MCP Server Registration"]
        UVXCommand["uvx allvoicelab-mcp<br/>Execution Command"]
        EnvMapping["Environment Variable Mapping"]
    end
    
    subgraph "Runtime_Initialization" ["Runtime Initialization"]
        MainFunction["main()<br/>server.py:350-379"]
        ClientCreation["AllVoiceLab(api_key, api_domain)<br/>server.py:369"]
        SetClientCall["set_client(client)<br/>server.py:370"]
        MCPRun["mcp.run()<br/>server.py:374"]
    end
    
    subgraph "Regional_APIs" ["Regional API Endpoints"]
        GlobalEndpoint["api.allvoicelab.com<br/>Global Region"]
        ChinaEndpoint["api.allvoicelab.cn<br/>China Region"]
    end
    
    APIKey --> MainFunction
    APIDomain --> MainFunction
    BasePath --> ClientCreation
    
    ClaudeConfig --> UVXCommand
    UVXCommand --> MainFunction
    EnvMapping --> APIKey
    EnvMapping --> APIDomain
    EnvMapping --> BasePath
    
    MainFunction --> ClientCreation
    ClientCreation --> SetClientCall
    MainFunction --> MCPRun
    
    APIDomain --> GlobalEndpoint
    APIDomain --> ChinaEndpoint
```

Sources: [allvoicelab_mcp/server.py:350-379](), [README.md:50-65](), [client/all_voice_lab.py:26-46]()

## Data Model and Response Handling

The system uses structured data models for API responses that are converted to MCP-compatible text content.

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `Voice` | `client/model.py` | Voice profile data structure |
| `VoiceModel` | `client/model.py` | Voice synthesis model metadata |
| `DubbingInfoResponse` | `client/model.py` | Asynchronous dubbing status |
| `RemovalInfoResponse` | `client/model.py` | Subtitle removal status |
| `ExtractionInfoResponse` | `client/model.py` | Subtitle extraction status |
| `TextTranslationResultResponse` | `client/model.py` | Text translation results |
| `GetAllVoicesResponse` | `client/model.py` | Voice listing container |
| `GetSupportedVoiceModelResponse` | `client/model.py` | Model listing container |

```mermaid
graph LR
    subgraph "API_Responses" ["API Response Models"]
        VoiceModel["VoiceModel<br/>client/model.py"]
        Voice["Voice<br/>client/model.py"]
        DubbingInfo["DubbingInfoResponse<br/>client/model.py"]
        RemovalInfo["RemovalInfoResponse<br/>client/model.py"]
    end
    
    subgraph "Response_Processing" ["Response Processing"]
        FromDictMethod["from_dict() class methods<br/>Model deserialization"]
        FormatResponse["format_*_response()<br/>tools/utils.py"]
        TextContentCreation["TextContent creation<br/>MCP response format"]
    end
    
    subgraph "MCP_Integration" ["MCP Integration"]
        MCPTextContent["TextContent objects<br/>MCP standard response"]
        ToolReturn["Tool function returns<br/>@mcp.tool decorated functions"]
    end
    
    VoiceModel --> FromDictMethod
    Voice --> FromDictMethod
    DubbingInfo --> FromDictMethod
    RemovalInfo --> FromDictMethod
    
    FromDictMethod --> FormatResponse
    FormatResponse --> TextContentCreation
    TextContentCreation --> MCPTextContent
    MCPTextContent --> ToolReturn
```

Sources: [client/model.py](), [allvoicelab_mcp/tools/utils.py](), [allvoicelab_mcp/tools/voice_info.py]()

## Logging and Error Handling

The system implements centralized logging with rotation and error propagation through the MCP protocol.

```mermaid
graph TD
    subgraph "Logging_System" ["Logging Infrastructure"]
        SetupLogging["setup_logging()<br/>server.py:315-348"]
        LogDir["~/.mcp/<br/>Log directory creation"]
        RotatingHandler["RotatingFileHandler<br/>10MB max, 5 backups"]
        ConsoleHandler["StreamHandler<br/>WARNING level"]
    end
    
    subgraph "Log_Sources" ["Log Generation Points"]
        ServerLogs["Server initialization<br/>server.py:371-373"]
        ClientLogs["HTTP requests/responses<br/>all_voice_lab.py"]
        ToolLogs["Tool execution<br/>tools/*.py"]
        ErrorLogs["Exception handling<br/>Various modules"]
    end
    
    subgraph "Error_Handling" ["Error Handling"]
        ValidationErrors["Input validation<br/>tools/utils.py"]
        APIErrors["HTTP status errors<br/>client/all_voice_lab.py"]
        FileErrors["File system errors<br/>Path operations"]
        PermissionErrors["VoiceCloneNoPermissionError<br/>all_voice_lab.py:16-18"]
    end
    
    SetupLogging --> LogDir
    SetupLogging --> RotatingHandler
    SetupLogging --> ConsoleHandler
    
    ServerLogs --> RotatingHandler
    ClientLogs --> RotatingHandler
    ToolLogs --> RotatingHandler
    ErrorLogs --> RotatingHandler
    
    ValidationErrors --> ErrorLogs
    APIErrors --> ErrorLogs
    FileErrors --> ErrorLogs
    PermissionErrors --> ErrorLogs
```

Sources: [allvoicelab_mcp/server.py:315-348](), [client/all_voice_lab.py:16-18](), [allvoicelab_mcp/tools/utils.py]()

---

# Page: Tools Reference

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

# Page: Voice Processing Tools

# Voice Processing Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [allvoicelab_mcp/tools/speech.py](allvoicelab_mcp/tools/speech.py)
- [allvoicelab_mcp/tools/voice_info.py](allvoicelab_mcp/tools/voice_info.py)
- [doc/imgs/clone.png](doc/imgs/clone.png)

</details>



This document covers the voice processing tools available in the AllVoiceLab MCP system. These tools enable text-to-speech synthesis, voice conversion, voice cloning, and voice isolation operations. For video-related processing including dubbing and translation, see [Video Processing Tools](#4.2). For text-only operations like translation, see [Text Processing Tools](#4.3).

## Overview

The voice processing tools are implemented in [allvoicelab_mcp/tools/speech.py]() and [allvoicelab_mcp/tools/voice_info.py](). These tools provide direct access to AllVoiceLab's AI voice processing capabilities through the MCP interface, handling both synchronous operations and client management.

## Tool Categories

### Core Voice Processing Tools

The system provides four primary voice processing operations:

| Tool Function | Purpose | Input Requirements | Output |
|---------------|---------|-------------------|---------|
| `text_to_speech` | Convert text to speech audio | Text (≤5000 chars), voice_id, model_id | Audio file |
| `speech_to_speech` | Convert voice in audio to different voice | Audio file (≤50MB), voice_id | Audio file |
| `isolate_human_voice` | Remove background noise, extract clean voice | Audio file (≤50MB) | Clean audio file |
| `clone_voice` | Create custom voice profile from sample | Audio file (≤10MB), name | Voice ID |

### Voice Information Tools

Two utility tools provide access to available voices and models:

| Tool Function | Purpose | Parameters | Output Format |
|---------------|---------|------------|---------------|
| `get_models` | List available synthesis models | None | Formatted text list |
| `get_voices` | List available voice profiles | language_code (default: "en") | Formatted text list |

## Voice Processing Architecture

```mermaid
graph TB
    subgraph "MCP Client Layer"
        Client["MCP Client"]
    end
    
    subgraph "Tool Function Layer"
        TTS["text_to_speech()"]
        STS["speech_to_speech()"]
        Clone["clone_voice()"]
        Isolate["isolate_human_voice()"]
        GetModels["get_models()"]
        GetVoices["get_voices()"]
    end
    
    subgraph "Validation Layer" 
        ValidateAudio["validate_audio_file()"]
        ValidateOutput["validate_output_directory()"]
        ValidateParams["Parameter Validation"]
    end
    
    subgraph "Client Management"
        GetClient["get_client()"]
        AllVoiceLab["AllVoiceLab Client"]
    end
    
    subgraph "AllVoiceLab API"
        API["api.allvoicelab.com / api.allvoicelab.cn"]
    end
    
    subgraph "File System"
        InputFiles["Input Audio Files"]
        OutputFiles["Output Audio Files"]
    end
    
    Client --> TTS
    Client --> STS
    Client --> Clone
    Client --> Isolate
    Client --> GetModels
    Client --> GetVoices
    
    TTS --> ValidateParams
    STS --> ValidateAudio
    Clone --> ValidateAudio
    Isolate --> ValidateAudio
    
    ValidateAudio --> ValidateOutput
    ValidateParams --> GetClient
    ValidateOutput --> GetClient
    
    GetClient --> AllVoiceLab
    GetModels --> GetClient
    GetVoices --> GetClient
    
    AllVoiceLab --> API
    AllVoiceLab --> InputFiles
    AllVoiceLab --> OutputFiles
```

Sources: [allvoicelab_mcp/tools/speech.py](), [allvoicelab_mcp/tools/voice_info.py](), [allvoicelab_mcp/tools/base.py](), [allvoicelab_mcp/tools/utils.py]()

## Text-to-Speech Processing

The `text_to_speech` function converts text input to speech audio using specified voice and model parameters.

### Function Signature

```python
def text_to_speech(
    text: str,
    voice_id: str,
    model_id: str,
    speed: int = 1,
    output_dir: str = None
) -> TextContent
```

### Processing Flow

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant TTS as "text_to_speech()"
    participant Validator as "Parameter Validation"
    participant AllVoiceLab as "AllVoiceLab Client"
    participant API as "AllVoiceLab API"
    participant FS as "File System"
    
    Client->>TTS: "Call with text, voice_id, model_id"
    TTS->>Validator: "Validate text length ≤ 5000"
    TTS->>Validator: "Validate voice_id is numeric"
    TTS->>AllVoiceLab: "get_supported_voice_model()"
    AllVoiceLab->>API: "GET /models"
    API-->>AllVoiceLab: "Model list"
    AllVoiceLab-->>TTS: "Available models"
    TTS->>Validator: "Validate model_id in available models"
    TTS->>AllVoiceLab: "text_to_speech()"
    AllVoiceLab->>API: "POST /text-to-speech"
    API-->>AllVoiceLab: "Audio stream"
    AllVoiceLab->>FS: "Save audio file"
    FS-->>AllVoiceLab: "File path"
    AllVoiceLab-->>TTS: "File path"
    TTS-->>Client: "TextContent with file path"
```

### Parameter Validation

The function implements comprehensive validation at [allvoicelab_mcp/tools/speech.py:35-86]():

- Text content must not be empty and ≤ 5000 characters
- `voice_id` must be numeric string format
- `model_id` must exist in available models from API
- `speed` parameter range [0.5, 1.5] with default 1.0

Sources: [allvoicelab_mcp/tools/speech.py:10-102]()

## Speech-to-Speech Conversion

The `speech_to_speech` function converts the voice characteristics in an input audio file while preserving the speech content.

### Function Signature

```python
def speech_to_speech(
    audio_file_path: str,
    voice_id: str,
    similarity: float = 1,
    remove_background_noise: bool = False,
    output_dir: str = None
) -> TextContent
```

### Validation Requirements

```mermaid
graph TD
    Input["speech_to_speech() input"]
    
    subgraph "File Validation"
        FileExists["File exists check"]
        FileFormat["MP3/WAV format check"]
        FileSize["≤ 50MB size check"]
    end
    
    subgraph "Parameter Validation"
        VoiceID["voice_id not empty"]
        Similarity["similarity ∈ [0,1]"]
        OutputDir["output_dir validation"]
    end
    
    subgraph "Processing"
        API["AllVoiceLab API call"]
        Save["Save result file"]
    end
    
    Input --> FileExists
    Input --> VoiceID
    FileExists --> FileFormat
    FileFormat --> FileSize
    VoiceID --> Similarity
    Similarity --> OutputDir
    FileSize --> API
    OutputDir --> API
    API --> Save
```

The validation logic is implemented at [allvoicelab_mcp/tools/speech.py:131-154]() using utility functions from [allvoicelab_mcp/tools/utils.py]().

Sources: [allvoicelab_mcp/tools/speech.py:105-167]()

## Voice Cloning

The `clone_voice` function creates a custom voice profile from an audio sample, with special permission handling.

### Function Implementation

```python
def clone_voice(
    audio_file_path: str,
    name: str,
    description: str = None
) -> TextContent
```

### Error Handling Flow

```mermaid
graph TD
    CloneStart["clone_voice() called"]
    
    subgraph "Validation Stage"
        FileValidation["validate_audio_file(max_size_mb=10)"]
        NameValidation["name parameter not empty"]
    end
    
    subgraph "API Processing"
        AddVoice["all_voice_lab.add_voice()"]
    end
    
    subgraph "Error Handling"
        PermissionError["VoiceCloneNoPermissionError"]
        FileNotFound["FileNotFoundError"]
        GenericError["Generic Exception"]
    end
    
    subgraph "Response Generation"
        SuccessResponse["Return voice_id"]
        PermissionResponse["Permission denied message"]
        ErrorResponse["Error message"]
    end
    
    CloneStart --> FileValidation
    FileValidation --> NameValidation
    NameValidation --> AddVoice
    
    AddVoice --> SuccessResponse
    AddVoice --> PermissionError
    AddVoice --> FileNotFound
    AddVoice --> GenericError
    
    PermissionError --> PermissionResponse
    FileNotFound --> ErrorResponse
    GenericError --> ErrorResponse
```

The function specifically handles `VoiceCloneNoPermissionError` at [allvoicelab_mcp/tools/speech.py:254-259](), providing clear feedback when users lack cloning permissions.

Sources: [allvoicelab_mcp/tools/speech.py:213-271]()

## Voice Information Retrieval

### Model Information

The `get_models` function retrieves available voice synthesis models:

```python
def get_models() -> TextContent
```

Output format structure at [allvoicelab_mcp/tools/voice_info.py:31-45]():
```
- id: {model.model_id}
- Name: {model.name}
- Description: {model.description}
---------------------
```

### Voice Profiles

The `get_voices` function retrieves available voice profiles for a language:

```python
def get_voices(language_code: str = "en") -> TextContent
```

Supported language codes: `zh`, `en`, `ja`, `fr`, `de`, `ko`

Output format includes voice metadata at [allvoicelab_mcp/tools/voice_info.py:86-101]():
```
- id: {voice.voice_id}
- Name: {voice.name}
- Description: {voice.description}
- Language: {voice.labels['language']}
- Gender: {voice.labels['gender']}
---------------------
```

Sources: [allvoicelab_mcp/tools/voice_info.py:8-117]()

## Voice Isolation Processing

The `isolate_human_voice` function removes background noise and extracts clean human speech:

### Processing Pipeline

```mermaid
graph LR
    Input["Input Audio File"]
    
    subgraph "Validation"
        FileCheck["File existence & format"]
        SizeCheck["≤ 50MB size limit"]
        DirCheck["Output directory validation"]
    end
    
    subgraph "API Processing"
        Isolation["all_voice_lab.audio_isolation()"]
    end
    
    subgraph "Output"
        CleanAudio["Clean voice audio file"]
    end
    
    Input --> FileCheck
    FileCheck --> SizeCheck
    SizeCheck --> DirCheck
    DirCheck --> Isolation
    Isolation --> CleanAudio
```

The function uses the same validation pipeline as other audio processing tools but calls the `audio_isolation` method at [allvoicelab_mcp/tools/speech.py:202]().

Sources: [allvoicelab_mcp/tools/speech.py:170-210]()

## Common Patterns

### Client Management

All voice processing tools use the `get_client()` function from [allvoicelab_mcp/tools/base.py]() to obtain an authenticated `AllVoiceLab` client instance.

### Error Response Standardization

Tools use utility functions from [allvoicelab_mcp/tools/utils.py]():
- `validate_audio_file()` - File validation with size limits
- `validate_output_directory()` - Directory validation and creation
- `create_error_response()` - Standardized error formatting
- `create_success_response()` - Standardized success formatting

### Logging Integration

All functions implement comprehensive logging at key processing stages using the `logging` module, with log output directed to `~/.mcp/allvoicelab_mcp.log`.

Sources: [allvoicelab_mcp/tools/speech.py](), [allvoicelab_mcp/tools/voice_info.py](), [allvoicelab_mcp/tools/base.py](), [allvoicelab_mcp/tools/utils.py]()

---

# Page: Video Processing Tools

# Video Processing Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [allvoicelab_mcp/tools/dubbing.py](allvoicelab_mcp/tools/dubbing.py)
- [doc/imgs/dubbing.png](doc/imgs/dubbing.png)
- [doc/imgs/dubbing_en.png](doc/imgs/dubbing_en.png)

</details>



This section documents the video processing tools available in the AllVoiceLab MCP server. These tools provide video translation, dubbing, and subtitle removal capabilities through asynchronous processing workflows. For voice-specific operations like text-to-speech and voice cloning, see [Voice Processing Tools](#4.1). For subtitle extraction and text translation, see [Text Processing Tools](#4.3).

## Overview

The video processing tools handle multimedia content transformation including:
- Video translation and dubbing with AI-generated voices
- Hardcoded subtitle removal using OCR technology  
- Audio extraction from completed dubbing projects
- Status monitoring for long-running video processing tasks

All video processing operations are implemented in [allvoicelab_mcp/tools/dubbing.py]() and follow an asynchronous workflow pattern with polling-based status monitoring.

## Tool Architecture

The video processing tools follow a consistent pattern for handling long-running operations:

```mermaid
flowchart TD
    A["MCP Client Request"] --> B["validate_parameters()"]
    B --> C["file_validation()"]
    C --> D["all_voice_lab.submit_job()"]
    D --> E["job_id returned"]
    E --> F["polling_loop()"]
    F --> G{"Job Complete?"}
    G -->|No| H["time.sleep(interval)"]
    H --> F
    G -->|Yes| I["download_result()"]
    I --> J["save_to_output_dir()"]
    J --> K["TextContent response"]
    
    G -->|Timeout| L["return job_id only"]
```

**Video Processing Workflow**

Sources: [allvoicelab_mcp/tools/dubbing.py:249-433](), [allvoicelab_mcp/tools/dubbing.py:62-247]()

## Core Video Processing Tools

### Video Translation and Dubbing

The `video_translation_dubbing` function provides automated video translation with voice dubbing capabilities.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `video_file_path` | str | Yes | Path to input video/audio file |
| `target_lang` | str | Yes | Target language code (e.g., 'en', 'zh', 'ja') |
| `source_lang` | str | No | Source language ('auto' for detection) |
| `name` | str | No | Project name for identification |
| `output_dir` | str | No | Output directory (defaults to desktop) |

**Supported Formats**: MP4, MOV, MP3, WAV (max 2GB)

The function implements a polling mechanism with a 600-second timeout and 10-second intervals:

```mermaid
sequenceDiagram
    participant C as "MCP Client"
    participant T as "video_translation_dubbing"
    participant A as "AllVoiceLab API"
    participant F as "File System"
    
    C->>T: "video_file_path, target_lang"
    T->>T: "validate_file_format()"
    T->>T: "check_file_size()"
    T->>A: "all_voice_lab.dubbing()"
    A-->>T: "dubbing_id"
    
    loop "Polling (max 600s)"
        T->>A: "get_dubbing_info(dubbing_id)"
        A-->>T: "status update"
        alt "status == 'success'"
            T->>A: "get_dubbing_audio()"
            A-->>T: "audio stream"
            T->>F: "save to output_dir"
        end
    end
    
    T-->>C: "TextContent with result"
```

**Video Translation Dubbing Sequence**

Sources: [allvoicelab_mcp/tools/dubbing.py:249-433]()

### Subtitle Removal

The `remove_subtitle` function removes hardcoded subtitles from videos using OCR technology.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `video_file_path` | str | Yes | Path to input video file |
| `language_code` | str | No | Language for OCR detection ('auto' default) |
| `name` | str | No | Project name for identification |
| `output_dir` | str | No | Output directory (defaults to desktop) |

**Supported Formats**: MP4, MOV (max 2GB)

The implementation uses a more aggressive polling strategy with 60 retries at 10-second intervals:

```mermaid
stateDiagram-v2
    [*] --> FileValidation
    FileValidation --> FormatCheck
    FormatCheck --> SizeCheck
    SizeCheck --> SubmitJob
    SubmitJob --> PollingLoop
    
    state PollingLoop {
        [*] --> CheckStatus
        CheckStatus --> StatusReceived
        StatusReceived --> Success : status == "success"
        StatusReceived --> Failed : status == "failed"
        StatusReceived --> Continue : status == "processing"
        Continue --> Wait
        Wait --> CheckStatus
    }
    
    Success --> DownloadResult
    Failed --> ErrorResponse
    PollingLoop --> TimeoutResponse : max_retries reached
    DownloadResult --> SaveFile
    SaveFile --> [*]
```

**Subtitle Removal State Machine**

Sources: [allvoicelab_mcp/tools/dubbing.py:62-247]()

## Status Monitoring Tools

### Dubbing Status Retrieval

The `get_dubbing_info` function retrieves the current status of a dubbing task:

```python
# Function signature from dubbing.py:435-484
def get_dubbing_info(dubbing_id: str) -> TextContent
```

Returns structured information including:
- Dubbing ID
- Current status (pending, processing, success, failed)
- Project name (if provided)
- Completion details

### Subtitle Removal Status

The `get_removal_info` function monitors subtitle removal progress:

```python
# Function signature from dubbing.py:486-542  
def get_removal_info(project_id: str) -> TextContent
```

Returns information including:
- Project ID
- Current status
- Output URL (when completed)
- Project name (if provided)

Sources: [allvoicelab_mcp/tools/dubbing.py:435-484](), [allvoicelab_mcp/tools/dubbing.py:486-542]()

## File Download Management

### Dubbing Audio Download

The `download_dubbing_file` function handles retrieval of completed dubbing audio:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `dubbing_id` | str | Yes | Unique identifier from dubbing task |
| `output_dir` | str | No | Target directory for downloaded file |

The function uses the AllVoiceLab client's `download_dubbing_audio` method to retrieve and save the processed audio file.

```mermaid
flowchart LR
    A["dubbing_id"] --> B["get_client()"]
    B --> C["validate_output_directory()"]
    C --> D["all_voice_lab.download_dubbing_audio()"]
    D --> E["file_path returned"]
    E --> F["TextContent response"]
    
    G["Error Cases"] --> H["Empty dubbing_id"]
    G --> I["Invalid output_dir"]
    G --> J["Download failure"]
```

**Dubbing Download Flow**

Sources: [allvoicelab_mcp/tools/dubbing.py:13-60]()

## Error Handling and Validation

All video processing tools implement comprehensive validation:

### File Format Validation
- **Video Dubbing**: MP4, MOV, MP3, WAV formats only
- **Subtitle Removal**: MP4, MOV formats only
- **Size Limit**: 2GB maximum for all operations

### Parameter Validation
- Required parameters checked for empty values
- File existence verified before processing
- Output directory creation with proper error handling

### Error Response Pattern
All tools return consistent `TextContent` responses with user-friendly error messages rather than exposing internal exceptions.

Sources: [allvoicelab_mcp/tools/dubbing.py:95-130](), [allvoicelab_mcp/tools/dubbing.py:283-344]()

## Integration with Base Components

The video processing tools integrate with the broader MCP architecture through:

- **Client Management**: Uses `get_client()` from [allvoicelab_mcp/tools/base.py]() 
- **Utility Functions**: Leverages `validate_output_directory()` and `create_error_response()` from [allvoicelab_mcp/tools/utils.py]()
- **Logging**: Comprehensive logging throughout all operations
- **HTTP Downloads**: Direct `requests` usage for file downloads with proper streaming

Sources: [allvoicelab_mcp/tools/dubbing.py:9-11]()

---

# Page: Text Processing Tools

# Text Processing Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [allvoicelab_mcp/tools/subtitle_extraction_tool.py](allvoicelab_mcp/tools/subtitle_extraction_tool.py)
- [allvoicelab_mcp/tools/text_translation.py](allvoicelab_mcp/tools/text_translation.py)

</details>



This document covers the text processing capabilities provided by the AllVoiceLab MCP server, including text translation and subtitle extraction tools. These tools handle text-based content manipulation and extraction from various file formats. For voice-related processing, see [Voice Processing Tools](#4.1). For video processing features, see [Video Processing Tools](#4.2).

## Overview

The AllVoiceLab MCP server provides two primary text processing tools that operate asynchronously through the AllVoiceLab API:

| Tool | Function | Input Formats | Output | Max File Size |
|------|----------|---------------|---------|---------------|
| `text_translation` | Translates text content between languages | TXT, SRT | Translated text file | 10MB |
| `subtitle_extraction` | Extracts subtitles from video files | MP4, MOV | SRT subtitle file | 2GB |

Both tools follow an asynchronous processing pattern where jobs are submitted to the AllVoiceLab API, polled for completion, and results are downloaded and saved locally.

Sources: [allvoicelab_mcp/tools/text_translation.py:1-189](), [allvoicelab_mcp/tools/subtitle_extraction_tool.py:1-208]()

## Text Processing Tool Architecture

```mermaid
graph TD
    Client["MCP Client"] --> Server["FastMCP Server"]
    
    subgraph "Text Tools Module"
        TextTool["text_translation_tool()"]
        SubTool["subtitle_extraction_tool()"]
    end
    
    subgraph "Base Infrastructure"
        BaseClient["get_client()"]
        AllVoiceLab["AllVoiceLab Client"]
    end
    
    subgraph "Processing Flow"
        Validate["File Validation"]
        Submit["Submit Job"]
        Poll["Poll Status"]
        Download["Download Result"]
        Save["Save to Output"]
    end
    
    subgraph "File System"
        InputFiles["Input Files\n(.txt, .srt, .mp4, .mov)"]
        OutputDir["Output Directory\nALLVOICELAB_BASE_PATH"]
    end
    
    Server --> TextTool
    Server --> SubTool
    
    TextTool --> BaseClient
    SubTool --> BaseClient
    BaseClient --> AllVoiceLab
    
    TextTool --> Validate
    SubTool --> Validate
    Validate --> Submit
    Submit --> Poll
    Poll --> Download
    Download --> Save
    
    Validate --> InputFiles
    Save --> OutputDir
    
    AllVoiceLab --> API["AllVoiceLab API"]
```

Sources: [allvoicelab_mcp/tools/text_translation.py:9-18](), [allvoicelab_mcp/tools/subtitle_extraction_tool.py:9-18](), [allvoicelab_mcp/tools/base.py]()

## Text Translation Tool

The `text_translation_tool` function translates text content from one language to another using the AllVoiceLab translation service.

### Function Signature

```python
def text_translation_tool(
    file_path: str,
    target_lang: str,
    source_lang: str = "auto",
    output_dir: str = None
) -> TextContent
```

### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `file_path` | `str` | Yes | - | Path to input text or SRT file |
| `target_lang` | `str` | Yes | - | Target language code for translation |
| `source_lang` | `str` | No | `"auto"` | Source language code (auto-detect if not specified) |
| `output_dir` | `str` | No | `None` | Output directory (uses `ALLVOICELAB_BASE_PATH` if not specified) |

### File Format Support

- **Supported formats**: TXT, SRT
- **Maximum file size**: 10MB
- **Encoding**: UTF-8

Sources: [allvoicelab_mcp/tools/text_translation.py:12-17](), [allvoicelab_mcp/tools/text_translation.py:43-50](), [allvoicelab_mcp/tools/text_translation.py:53-61]()

### Processing Workflow

```mermaid
sequenceDiagram
    participant Tool as "text_translation_tool"
    participant Client as "AllVoiceLab Client"
    participant API as "AllVoiceLab API"
    participant FS as "File System"
    
    Tool->>Tool: "Validate file_path exists"
    Tool->>Tool: "Check file format (.txt, .srt)"
    Tool->>Tool: "Verify file size <= 10MB"
    
    Tool->>Client: "text_translation(file_path, target_lang, source_lang)"
    Client->>API: "POST translation job"
    API-->>Client: "project_id"
    Client-->>Tool: "project_id"
    
    loop "Polling Loop (max 600s)"
        Tool->>Client: "get_text_translation_result(project_id)"
        Client->>API: "GET translation status"
        API-->>Client: "translation_result"
        
        alt "status == 'success'"
            Tool->>Tool: "Download result from URL"
            Tool->>FS: "Save translated file"
            Tool-->>Tool: "Return success TextContent"
        else "status == 'failed'"
            Tool-->>Tool: "Return failure TextContent"
        else "status in progress"
            Tool->>Tool: "Sleep 10 seconds"
        end
    end
    
    alt "Timeout after 600s"
        Tool-->>Tool: "Return timeout TextContent"
    end
```

Sources: [allvoicelab_mcp/tools/text_translation.py:27-41](), [allvoicelab_mcp/tools/text_translation.py:69-75](), [allvoicelab_mcp/tools/text_translation.py:83-174]()

### Output Format

The tool returns a `TextContent` object with translation status and results:

- **Success**: Includes source/target languages, translated text content, and saved file path
- **Failure**: Contains error message and project ID for debugging
- **Timeout**: Provides project ID for later status checking

Sources: [allvoicelab_mcp/tools/text_translation.py:129-138](), [allvoicelab_mcp/tools/text_translation.py:164-167](), [allvoicelab_mcp/tools/text_translation.py:178-181]()

## Subtitle Extraction Tool

The `subtitle_extraction_tool` function extracts subtitle text from video files and saves them as SRT files.

### Function Signature

```python
def subtitle_extraction_tool(
    video_file_path: str,
    language_code: str = "auto",
    name: str = None,
    output_dir: str = None
) -> TextContent
```

### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `video_file_path` | `str` | Yes | - | Path to input video file |
| `language_code` | `str` | No | `"auto"` | Language code for subtitle extraction |
| `name` | `str` | No | `None` | Optional name for the extraction project |
| `output_dir` | `str` | No | `None` | Output directory for SRT file |

### File Format Support

- **Supported formats**: MP4, MOV
- **Maximum file size**: 2GB
- **Output format**: SRT (SubRip Subtitle)

Sources: [allvoicelab_mcp/tools/subtitle_extraction_tool.py:12-17](), [allvoicelab_mcp/tools/subtitle_extraction_tool.py:43-50](), [allvoicelab_mcp/tools/subtitle_extraction_tool.py:53-61]()

### File Naming Convention

Generated subtitle files follow this naming pattern:
```
{original_filename}_subtitle_{timestamp}_{random_suffix}.srt
```

Where:
- `original_filename`: Base name of input video file without extension
- `timestamp`: Unix timestamp of file creation
- `random_suffix`: 6-character random alphanumeric string

Sources: [allvoicelab_mcp/tools/subtitle_extraction_tool.py:114-117]()

### Processing Architecture

```mermaid
graph LR
    subgraph "Input Validation"
        A["video_file_path"] --> B["File Exists Check"]
        B --> C["Format Check\n(.mp4, .mov)"]
        C --> D["Size Check\n(<= 2GB)"]
    end
    
    subgraph "Extraction Process"
        D --> E["subtitle_extraction()"]
        E --> F["get_extraction_info()"]
        F --> G["Status Check"]
    end
    
    subgraph "Result Handling"
        G --> H["Download SRT"]
        H --> I["Generate Filename"]
        I --> J["Save to Output Dir"]
    end
    
    subgraph "Error Cases"
        K["File Not Found"]
        L["Unsupported Format"]
        M["Size Exceeded"]
        N["Extraction Failed"]
        O["Download Failed"]
    end
    
    B -.-> K
    C -.-> L
    D -.-> M
    G -.-> N
    H -.-> O
```

Sources: [allvoicelab_mcp/tools/subtitle_extraction_tool.py:35-61](), [allvoicelab_mcp/tools/subtitle_extraction_tool.py:70-74](), [allvoicelab_mcp/tools/subtitle_extraction_tool.py:86-154]()

## Common Processing Patterns

Both text processing tools implement similar asynchronous processing patterns with shared infrastructure components.

### Shared Infrastructure

| Component | Purpose | Location |
|-----------|---------|----------|
| `get_client()` | Retrieves configured AllVoiceLab client instance | [allvoicelab_mcp/tools/base.py]() |
| `get_output_path()` | Resolves output directory path | Client method |
| File validation | Checks existence, format, and size constraints | Tool functions |
| Polling mechanism | Monitors job status with configurable timeouts | Tool functions |

### Configuration Constants

```python
max_polling_time = 600      # 10 minutes timeout
polling_interval = 10       # 10 seconds between polls
```

Sources: [allvoicelab_mcp/tools/text_translation.py:20-21](), [allvoicelab_mcp/tools/subtitle_extraction_tool.py:20-21]()

### Error Handling Patterns

Both tools implement comprehensive error handling for common failure scenarios:

| Error Type | Validation | Response |
|------------|------------|----------|
| Empty file path | Parameter check | Error TextContent |
| File not found | `os.path.exists()` | Error TextContent |
| Invalid format | Extension check | Error TextContent |
| File too large | `os.path.getsize()` | Error TextContent |
| API failure | Exception handling | Error TextContent with details |
| Timeout | Polling loop limit | Timeout TextContent with project ID |

The error responses maintain consistent formatting to provide clear feedback to MCP clients about failure causes and potential remediation steps.

Sources: [allvoicelab_mcp/tools/text_translation.py:27-61](), [allvoicelab_mcp/tools/subtitle_extraction_tool.py:27-61](), [allvoicelab_mcp/tools/text_translation.py:183-189](), [allvoicelab_mcp/tools/subtitle_extraction_tool.py:192-207]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [allvoicelab_mcp/tools/base.py](allvoicelab_mcp/tools/base.py)
- [allvoicelab_mcp/tools/utils.py](allvoicelab_mcp/tools/utils.py)

</details>



This document covers the shared utility functions and base client management functionality that supports all MCP tools in the AllVoiceLab system. These utilities provide common services including client instance management, input validation, file system operations, and standardized response formatting.

For documentation of the specific MCP tools that use these utilities, see [Voice Processing Tools](#4.1), [Video Processing Tools](#4.2), and [Text Processing Tools](#4.3). For details about the underlying AllVoiceLab client library, see [Client Library](#5).

## Client Management

The base client management system provides a singleton pattern for sharing the `AllVoiceLab` client instance across all tool modules. This ensures consistent API authentication and configuration throughout the server.

```mermaid
graph TD
    subgraph "Server Initialization"
        A["server.py:main()"]
    end
    
    subgraph "Client Management"
        B["base.py:set_client()"]
        C["base.py:get_client()"]
        D["base.py:all_voice_lab<br/>(global variable)"]
    end
    
    subgraph "Tool Modules"
        E["speech.py"]
        F["dubbing.py"]
        G["voice_info.py"]
        H["text_translation.py"]
        I["subtitle_extraction_tool.py"]
    end
    
    A --> B
    B --> D
    D --> C
    
    E --> C
    F --> C
    G --> C
    H --> C
    I --> C
    
    style A fill:#e1f5fe
    style D fill:#fff3e0
```

### Functions

| Function | Purpose | Parameters | Returns |
|----------|---------|------------|---------|
| `set_client` | Initialize global client instance | `client: AllVoiceLab` | `None` |
| `get_client` | Retrieve global client instance | None | `Optional[AllVoiceLab]` |

The client management pattern ensures that:
- API credentials are configured once during server startup
- All tools share the same authenticated session
- Regional API endpoint configuration is consistent across tools

Sources: [allvoicelab_mcp/tools/base.py:1-30]()

## Input Validation

The validation utilities provide standardized input checking for file paths, directories, and audio file constraints. These functions ensure consistent error handling and user feedback across all tools.

```mermaid
graph TD
    subgraph "Validation Functions"
        A["validate_output_directory()"]
        B["validate_audio_file()"]
    end
    
    subgraph "Validation Checks"
        C["Directory Existence"]
        D["Directory Creation"]
        E["File Existence"]
        F["File Format Check"]
        G["File Size Check"]
    end
    
    subgraph "Response Generation"
        H["Success/Error Tuple"]
        I["Logging Output"]
    end
    
    subgraph "Constants"
        J["AUDIO_FORMATS<br/>['.mp3', '.wav']"]
    end
    
    A --> C
    A --> D
    B --> E
    B --> F
    B --> G
    
    C --> H
    D --> H
    E --> H
    F --> H
    G --> H
    
    F --> J
    
    H --> I
    
    style J fill:#fff3e0
```

### Directory Validation

The `validate_output_directory` function [allvoicelab_mcp/tools/utils.py:11-31]() ensures output directories exist and are writable:

- Creates directories recursively if they don't exist
- Returns success/failure status with descriptive error messages
- Logs validation failures for debugging

### Audio File Validation

The `validate_audio_file` function [allvoicelab_mcp/tools/utils.py:33-77]() performs comprehensive audio file validation:

- **File existence**: Verifies file exists at specified path
- **Format validation**: Checks against supported formats (`.mp3`, `.wav`)
- **Size limits**: Enforces maximum file size (default 50MB)
- **Configurable parameters**: Allows custom format lists and size limits

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `audio_file_path` | `str` | Required | Path to audio file |
| `allowed_formats` | `List[str]` | `['.mp3', '.wav']` | Supported file formats |
| `max_size_mb` | `int` | `50` | Maximum file size in MB |

Sources: [allvoicelab_mcp/tools/utils.py:1-77]()

## Response Formatting

The response formatting utilities provide standardized ways to create MCP-compliant responses and format complex data structures for client consumption.

```mermaid
graph TD
    subgraph "Response Creation"
        A["create_error_response()"]
        B["create_success_response()"]
    end
    
    subgraph "List Formatting"
        C["format_list_with_separator()"]
    end
    
    subgraph "Output Types"
        D["TextContent<br/>(MCP type)"]
        E["Formatted String"]
    end
    
    subgraph "Input Sources"
        F["Error Messages"]
        G["Success Messages"]
        H["Data Objects<br/>(Voice, Model, etc.)"]
        I["Key Mapping<br/>Dict[str, str]"]
    end
    
    F --> A
    G --> B
    H --> C
    I --> C
    
    A --> D
    B --> D
    C --> E
    
    style D fill:#e1f5fe
```

### Standard Response Functions

The response creation functions [allvoicelab_mcp/tools/utils.py:116-145]() provide consistent MCP response formatting:

- `create_error_response(error_message: str)`: Creates standardized error responses
- `create_success_response(message: str)`: Creates standardized success responses

Both functions return `TextContent` objects compatible with the MCP protocol.

### List Formatting

The `format_list_with_separator` function [allvoicelab_mcp/tools/utils.py:80-113]() formats collections of data objects for human-readable display:

- **Key mapping**: Translates internal field names to user-friendly labels
- **Separator handling**: Adds visual separators between items
- **Special case handling**: Processes nested dictionaries (e.g., `labels` fields)
- **Attribute access**: Uses object introspection to access data fields

Example key mapping structure:
```python
key_mapping = {
    "voice_id": "Voice ID",
    "name": "Name", 
    "description": "Description"
}
```

Sources: [allvoicelab_mcp/tools/utils.py:80-145]()

## Constants and Configuration

The utilities module defines system-wide constants used across multiple tools:

| Constant | Value | Purpose |
|----------|--------|---------|
| `AUDIO_FORMATS` | `[".mp3", ".wav"]` | Supported audio file formats |

These constants ensure consistent validation behavior and can be easily updated to support additional formats.

## Integration with Tools

The utility functions are imported and used throughout the tool modules to provide consistent behavior:

```mermaid
graph LR
    subgraph "Utility Modules"
        A["base.py<br/>Client Management"]
        B["utils.py<br/>Validation & Formatting"]
    end
    
    subgraph "Tool Integration Points"
        C["Client Retrieval"]
        D["Input Validation"]
        E["Response Creation"]
        F["Error Handling"]
    end
    
    subgraph "Tool Modules"
        G["speech.py"]
        H["dubbing.py"]
        I["voice_info.py"]
        J["text_translation.py"]
    end
    
    A --> C
    B --> D
    B --> E
    B --> F
    
    C --> G
    C --> H
    C --> I
    C --> J
    
    D --> G
    D --> H
    D --> J
    
    E --> G
    E --> H
    E --> I
    E --> J
    
    F --> G
    F --> H
    F --> I
    F --> J
```

This shared utility approach ensures:
- Consistent error messages and validation behavior
- Standardized MCP response formats
- Centralized client management
- Reduced code duplication across tool modules

Sources: [allvoicelab_mcp/tools/base.py:1-30](), [allvoicelab_mcp/tools/utils.py:1-145]()

---

# Page: Client Library

# Client Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/__init__.py](client/__init__.py)
- [client/all_voice_lab.py](client/all_voice_lab.py)
- [client/model.py](client/model.py)

</details>



The client library provides a unified Python interface for interacting with AllVoiceLab's cloud APIs. It encapsulates all HTTP communication, authentication, file management, and response parsing, acting as the core abstraction layer between the MCP server tools and the external AllVoiceLab services.

This document covers the `AllVoiceLab` client class and associated data models. For information about how these client methods are exposed as MCP tools, see [Tools Reference](#4). For API configuration and regional endpoints, see [Configuration](#6).

## Core Architecture

The client library is organized around a single main class `AllVoiceLab` that handles all API interactions, with supporting data model classes for structured responses.

```mermaid
classDiagram
    class AllVoiceLab {
        +api_key: str
        +api_domain: str
        +default_output_path: str
        +__init__(api_key, api_domain)
        +get_output_path(output_path_param)
        +_get_headers(content_type, accept)
        +get_all_voices(language_code)
        +get_supported_voice_model()
        +text_to_speech(text, voice_id, model_id, output_dir, speed)
        +speech_to_speech(audio_file_path, voice_id_str, output_dir, similarity, remove_background_noise)
        +add_voice(name, audio_file_path, description)
        +dubbing(video_file_path, target_lang, source_lang, name, watermark, drop_background_audio)
        +subtitle_removal(video_file_path, language_code, name)
        +get_dubbing_info(dubbing_id)
        +get_removal_info(project_id)
        +get_dubbing_audio(dubbing_id, output_dir, ori_file_path)
        +text_translation(file_path, target_lang, source_lang)
        +get_text_translation_result(project_id)
        +subtitle_extraction(video_file_path, language_code, name)
        +get_extraction_info(project_id)
        +audio_isolation(audio_file_path, output_dir)
    }

    class GetAllVoicesResponse {
        +voices: List[Voice]
        +from_dict(data)
    }

    class Voice {
        +voice_id: str
        +name: str
        +description: str
        +labels: Dict
        +from_dict(data)
    }

    class GetSupportedVoiceModelResponse {
        +models: List[VoiceModel]
        +from_dict(data)
    }

    class VoiceModel {
        +model_id: str
        +name: str
        +can_do_text_to_speech: bool
        +can_do_voice_conversion: bool
        +from_dict(data)
    }

    class DubbingInfoResponse {
        +dubbing_id: str
        +status: str
        +target_languages: List[str]
        +from_dict(data)
    }

    class RemovalInfoResponse {
        +project_id: str
        +status: str
        +output_url: str
        +from_dict(data)
    }

    class TextTranslationResultResponse {
        +project_id: str
        +status: str
        +result: str
        +from_dict(data)
    }

    class ExtractionInfoResponse {
        +project_id: str
        +status: str
        +result: str
        +from_dict(data)
    }

    AllVoiceLab --> GetAllVoicesResponse : returns
    AllVoiceLab --> GetSupportedVoiceModelResponse : returns
    AllVoiceLab --> DubbingInfoResponse : returns
    AllVoiceLab --> RemovalInfoResponse : returns
    AllVoiceLab --> TextTranslationResultResponse : returns
    AllVoiceLab --> ExtractionInfoResponse : returns
    GetAllVoicesResponse --> Voice : contains
    GetSupportedVoiceModelResponse --> VoiceModel : contains
```

**Client Library Class Structure**

Sources: [client/all_voice_lab.py:21-850](), [client/model.py:1-176](), [client/__init__.py:1-3]()

## Authentication and Configuration

The `AllVoiceLab` class requires two primary configuration parameters for initialization:

| Parameter | Description | Source |
|-----------|-------------|---------|
| `api_key` | Authentication token for AllVoiceLab APIs | Environment variable `ALLVOICELAB_API_KEY` |
| `api_domain` | Regional API endpoint | Environment variable `ALLVOICELAB_API_DOMAIN` |

The class handles authentication through the `_get_headers()` method, which adds the required authentication headers to all requests:

```mermaid
flowchart TD
    A["AllVoiceLab.__init__(api_key, api_domain)"] --> B["self.api_key = api_key"]
    A --> C["self.api_domain = api_domain.rstrip('/')"]
    A --> D["self.default_output_path = ~/Desktop"]
    
    E["_get_headers(content_type, accept)"] --> F["headers['ai-api-key'] = self.api_key"]
    E --> G["headers['tt-req-source'] = '5'"]
    E --> H["headers['Content-Type'] = content_type"]
    E --> I["headers['Accept'] = accept"]
    
    J["get_output_path(output_path_param)"] --> K["Check ALLVOICELAB_BASE_PATH env var"]
    K --> L["Use env var if set, else default_output_path"]
    L --> M["Override with output_path_param if provided"]
```

**Authentication and Configuration Flow**

Sources: [client/all_voice_lab.py:26-67]()

## API Method Organization

The client methods are organized into functional categories based on the type of processing they perform:

```mermaid
graph TB
    subgraph "Voice Information Methods"
        A1["get_all_voices(language_code)"]
        A2["get_supported_voice_model()"]
    end
    
    subgraph "Synchronous Processing Methods"
        B1["text_to_speech(text, voice_id, model_id, output_dir, speed)"]
        B2["speech_to_speech(audio_file_path, voice_id_str, output_dir, similarity, remove_background_noise)"]
        B3["audio_isolation(audio_file_path, output_dir)"]
        B4["add_voice(name, audio_file_path, description)"]
    end
    
    subgraph "Asynchronous Job Submission Methods"
        C1["dubbing(video_file_path, target_lang, source_lang, name, watermark, drop_background_audio)"]
        C2["subtitle_removal(video_file_path, language_code, name)"]
        C3["text_translation(file_path, target_lang, source_lang)"]
        C4["subtitle_extraction(video_file_path, language_code, name)"]
    end
    
    subgraph "Job Status and Result Methods"
        D1["get_dubbing_info(dubbing_id)"]
        D2["get_removal_info(project_id)"]
        D3["get_text_translation_result(project_id)"]
        D4["get_extraction_info(project_id)"]
        D5["get_dubbing_audio(dubbing_id, output_dir, ori_file_path)"]
    end
    
    A1 -.-> E["GET /v1/voices/get_all_voices"]
    A2 -.-> F["GET /v1/voices/get_supported_model"]
    
    B1 -.-> G["POST /v1/text-to-speech/create"]
    B2 -.-> H["POST /v1/speech-to-speech/create"]
    B3 -.-> I["POST /v1/audio-isolation/create"]
    B4 -.-> J["POST /v1/voices/add"]
    
    C1 -.-> K["POST /v1/videotrans/dubbing"]
    C2 -.-> L["POST /v1/videotrans/removal"]
    C3 -.-> M["POST /v1/text-translation/create"]
    C4 -.-> N["POST /v1/videotrans/extraction"]
    
    D1 -.-> O["GET /v1/videotrans/dubbing"]
    D2 -.-> P["GET /v1/videotrans/removal"]
    D3 -.-> Q["GET /v1/text-translation/result"]
    D4 -.-> R["GET /v1/videotrans/extraction"]
    D5 -.-> S["GET /v1/videotrans/dubbing/audio"]
```

**API Method to Endpoint Mapping**

Sources: [client/all_voice_lab.py:69-850]()

## Request Processing Patterns

The client library implements two distinct processing patterns based on the nature of the API operation:

### Synchronous Processing Pattern

For immediate operations that return results directly:

| Method | Return Type | File Output |
|--------|-------------|-------------|
| `text_to_speech()` | `str` (file path) | Audio file (.mp3) |
| `speech_to_speech()` | `str` (file path) | Audio file (.mp3) |
| `audio_isolation()` | `str` (file path) | Audio file (.mp3) |
| `add_voice()` | `str` (voice_id) | None |

### Asynchronous Processing Pattern

For long-running operations that require job submission and polling:

| Submit Method | Returns | Status Method | Result Method |
|---------------|---------|---------------|---------------|
| `dubbing()` | `str` (dubbing_id) | `get_dubbing_info()` | `get_dubbing_audio()` |
| `subtitle_removal()` | `str` (project_id) | `get_removal_info()` | Download via `output_url` |
| `text_translation()` | `str` (project_id) | `get_text_translation_result()` | Result in response |
| `subtitle_extraction()` | `str` (project_id) | `get_extraction_info()` | Result in response |

Sources: [client/all_voice_lab.py:265-850]()

## File Management

The client library handles file operations for both input processing and output management:

```mermaid
flowchart TD
    A["File Input Processing"] --> B["Path(file_path).exists() validation"]
    B --> C["open(file_path, 'rb') for multipart uploads"]
    
    D["Output Directory Management"] --> E["get_output_path() method"]
    E --> F["Check ALLVOICELAB_BASE_PATH env var"]
    F --> G["Use default_output_path if not set"]
    G --> H["Path(output_dir).mkdir(parents=True, exist_ok=True)"]
    
    I["Response File Saving"] --> J["Extract filename from Content-Disposition header"]
    J --> K["Generate unique filename if header missing"]
    K --> L["timestamp + random_suffix pattern"]
    L --> M["Save with response.iter_content(chunk_size=8192)"]
    
    N["Filename Generation Patterns"] --> O["TTS: tts_{timestamp}_{random_suffix}.mp3"]
    N --> P["S2S: {original}_s2s_{timestamp}_{random_suffix}.mp3"]
    N --> Q["Isolation: {original}_isolation_{timestamp}_{random_suffix}.mp3"]
    N --> R["Dubbing: dubbing_{dubbing_id}.{ext} or {original}_{timestamp}.{ext}"]
```

**File Management Operations**

Sources: [client/all_voice_lab.py:38-47](), [client/all_voice_lab.py:126-189](), [client/all_voice_lab.py:265-330]()

## Data Models

The client library uses structured data classes for API response parsing:

### Voice and Model Information

- **`Voice`**: Represents individual voice profiles with metadata [client/model.py:6-40]()
- **`VoiceModel`**: Represents available speech models and capabilities [client/model.py:65-83]()
- **`VoiceModelLanguage`**: Language support information for models [client/model.py:86-96]()

### Asynchronous Job Responses

- **`DubbingInfoResponse`**: Status and metadata for video dubbing jobs [client/model.py:99-113]()
- **`RemovalInfoResponse`**: Status and results for subtitle removal jobs [client/model.py:116-136]()
- **`ExtractionInfoResponse`**: Status and results for subtitle extraction jobs [client/model.py:139-155]()
- **`TextTranslationResultResponse`**: Status and results for text translation jobs [client/model.py:158-176]()

All data model classes implement a `from_dict()` class method for JSON response parsing and use Python dataclasses with type hints for structure definition.

Sources: [client/model.py:1-176]()

## Error Handling

The client library implements several error handling mechanisms:

### Custom Exceptions

- **`VoiceCloneNoPermissionError`**: Raised when user lacks voice cloning permissions [client/all_voice_lab.py:16-18]()

### HTTP Error Handling

- Standard `requests.HTTPError` via `response.raise_for_status()` for 4xx/5xx responses
- Custom status code checking for specific API requirements
- Timeout configuration (30 seconds for GET requests, 60 seconds for file uploads)

### File Operation Error Handling

- `FileNotFoundError` for missing input files [client/all_voice_lab.py:208-209]()
- Directory creation with `parents=True, exist_ok=True` for output paths
- Safe file handling with context managers (`with open()`)

Sources: [client/all_voice_lab.py:16-18](), [client/all_voice_lab.py:377-391](), [client/all_voice_lab.py:734-752]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This document covers all configuration aspects of the AllVoiceLab MCP server, including environment variables, regional API settings, MCP client integration, and file system configuration. For information about the available tools and their usage, see [Tools Reference](#4). For details about the client library implementation, see [Client Library](#5).

## Environment Variables

The AllVoiceLab MCP server requires specific environment variables for authentication and operation. These variables configure API access, regional endpoints, and local file storage.

### Required Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `ALLVOICELAB_API_KEY` | Authentication token for AllVoiceLab APIs | `avl_1234567890abcdef` |
| `ALLVOICELAB_API_DOMAIN` | Regional API endpoint URL | `https://api.allvoicelab.com` |

### Optional Variables

| Variable | Purpose | Default | Example |
|----------|---------|---------|---------|
| `ALLVOICELAB_BASE_PATH` | Output directory for generated files | User home directory | `/home/user/allvoicelab_output` |

**Configuration Flow**

```mermaid
graph TD
    A["Environment Variables"] --> B["allvoicelab_mcp.server:main"]
    B --> C["tools.base.get_client()"]
    C --> D["AllVoiceLab.__init__()"]
    
    subgraph "Environment Loading"
        E["ALLVOICELAB_API_KEY"] --> D
        F["ALLVOICELAB_API_DOMAIN"] --> D
        G["ALLVOICELAB_BASE_PATH"] --> H["File Operations"]
    end
    
    subgraph "Client Initialization"
        D --> I["client.all_voice_lab.AllVoiceLab"]
        I --> J["Authentication Headers"]
        I --> K["Regional API Endpoints"]
    end
    
    subgraph "Tool Operations"
        C --> L["tools.speech.text_to_speech"]
        C --> M["tools.dubbing.video_translation_dubbing"]
        C --> N["tools.text_translation.text_translation"]
        H --> O["Output File Management"]
    end
```

Sources: README.md:57-61, allvoicelab_mcp/tools/base.py, client/all_voice_lab.py

## Regional API Configuration

AllVoiceLab operates in multiple regions with dedicated API endpoints. The configuration must match the region where your API key was issued.

### Regional Endpoints

| Region | API Key Source | ALLVOICELAB_API_DOMAIN |
|--------|---------------|------------------------|
| Global | [allvoicelab.com](https://www.allvoicelab.com/workbench/api-keys) | `https://api.allvoicelab.com` |
| Mainland China | [allvoicelab.cn](https://www.allvoicelab.cn/workbench/api-keys) | `https://api.allvoicelab.cn` |

**Regional Configuration Architecture**

```mermaid
graph LR
    subgraph "Global Region"
        A["API Key from allvoicelab.com"] --> B["https://api.allvoicelab.com"]
        B --> C["client.all_voice_lab.AllVoiceLab"]
    end
    
    subgraph "Mainland China Region"
        D["API Key from allvoicelab.cn"] --> E["https://api.allvoicelab.cn"]
        E --> F["client.all_voice_lab.AllVoiceLab"]
    end
    
    subgraph "Client Implementation"
        C --> G["requests.Session"]
        F --> G
        G --> H["HTTP Authentication Headers"]
        G --> I["Regional API Endpoints"]
    end
    
    subgraph "Error Handling"
        J["Mismatched Key/Domain"] --> K["Tool Unavailable Error"]
    end
```

Sources: README.md:41-46, client/all_voice_lab.py

## MCP Client Configuration

The server integrates with MCP clients through standardized configuration files. Each client requires specific configuration syntax and file locations.

### Claude Desktop Configuration

Configuration file location: `claude_desktop_config.json`

```json
{
  "mcpServers": {
    "AllVoiceLab": {
      "command": "uvx",
      "args": ["allvoicelab-mcp"],
      "env": {
        "ALLVOICELAB_API_KEY": "<insert-your-api-key-here>",
        "ALLVOICELAB_API_DOMAIN": "<insert-api-domain-here>",
        "ALLVOICELAB_BASE_PATH": "optional, default is user home directory"
      }
    }
  }
}
```

### Cursor Configuration

Configuration is added through: Cursor → Preferences → Cursor Settings → MCP → Add new global MCP Server

**MCP Client Integration Flow**

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Config as "Configuration File"
    participant UV as "uvx Command"
    participant Server as "allvoicelab_mcp.server:main"
    participant Env as "Environment Variables"
    
    Client->>Config: "Read claude_desktop_config.json"
    Config->>UV: "uvx allvoicelab-mcp"
    UV->>Server: "Execute Python Entry Point"
    Server->>Env: "Load Environment Variables"
    Env->>Server: "ALLVOICELAB_API_KEY, ALLVOICELAB_API_DOMAIN"
    Server->>Client: "MCP Server Ready"
    
    Note over Client,Server: "FastMCP Server Registration"
    Server->>Server: "Register Tools from tools modules"
    Server->>Client: "Tool Capabilities Available"
```

Sources: README.md:48-72, pyproject.toml:30-31

## File System Configuration

The server manages input and output files through configurable directory paths and structured file organization.

### Output Directory Structure

The `ALLVOICELAB_BASE_PATH` environment variable controls where generated files are stored:

```
ALLVOICELAB_BASE_PATH/
├── text_to_speech_outputs/
├── speech_to_speech_outputs/
├── voice_cloning_outputs/
├── video_dubbing_outputs/
├── subtitle_removal_outputs/
└── text_translation_outputs/
```

### File Handling Configuration

```mermaid
graph TD
    subgraph "File Input Sources"
        A["MCP Client File Selection"] --> B["Local File System"]
        B --> C["tools.utils.validate_file_path()"]
    end
    
    subgraph "Output Directory Management"
        D["ALLVOICELAB_BASE_PATH"] --> E["Path Resolution"]
        E --> F["Home Directory Fallback"]
        F --> G["Tool-Specific Subdirectories"]
    end
    
    subgraph "File Operations"
        C --> H["tools.speech.text_to_speech"]
        C --> I["tools.dubbing.video_translation_dubbing"]
        G --> J["Output File Creation"]
        J --> K["TextContent Response"]
    end
    
    subgraph "File Types"
        L["Audio Files: .mp3, .wav"] --> H
        M["Video Files: .mp4, .avi"] --> I
        N["Text Files: .txt, .srt"] --> O["tools.text_translation.text_translation"]
    end
```

Sources: README.md:60, allvoicelab_mcp/tools/utils.py, allvoicelab_mcp/tools/base.py

## Logging Configuration

The server generates detailed logs for debugging and monitoring purposes.

### Log File Locations

| Operating System | Log File Path |
|-----------------|---------------|
| Windows | `C:\Users\<Username>\.mcp\allvoicelab_mcp.log` |
| macOS/Linux | `~/.mcp/allvoicelab_mcp.log` |

### Log Configuration Structure

```mermaid
graph LR
    subgraph "Log Sources"
        A["allvoicelab_mcp.server"] --> D["Central Logger"]
        B["tools modules"] --> D
        C["client.all_voice_lab"] --> D
    end
    
    subgraph "Log Processing"
        D --> E["Log Level Filtering"]
        E --> F["Format Processing"]
        F --> G["File Output"]
    end
    
    subgraph "Log Destinations"
        G --> H["~/.mcp/allvoicelab_mcp.log"]
        G --> I["Console Output"]
    end
    
    subgraph "Log Content Types"
        J["API Request/Response"] --> D
        K["File Operations"] --> D
        L["Error Messages"] --> D
        M["Tool Execution Status"] --> D
    end
```

Sources: README.md:156-160

## Package Configuration

The server's package configuration defines entry points, dependencies, and execution parameters.

### Console Script Entry Point

The `allvoicelab-mcp` command is defined in [pyproject.toml:31]() as:

```toml
[project.scripts]
allvoicelab-mcp = "allvoicelab_mcp.server:main"
```

### Dependency Configuration

Core dependencies required for operation:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `mcp[cli]` | `>=1.6.0` | MCP framework and CLI tools |
| `requests` | `>=2.32.3` | HTTP client for API communication |
| `build` | `>=1.2.2.post1` | Package building |
| `setuptools` | `>=45` | Package setup tools |

**Package Execution Flow**

```mermaid
graph TD
    subgraph "Package Installation"
        A["pip install allvoicelab-mcp"] --> B["setuptools.build_meta"]
        B --> C["Console Script Registration"]
    end
    
    subgraph "Execution Chain"
        D["uvx allvoicelab-mcp"] --> E["allvoicelab_mcp.server:main"]
        E --> F["FastMCP Server Initialization"]
        F --> G["Tool Registration"]
    end
    
    subgraph "Dependency Loading"
        H["mcp[cli]>=1.6.0"] --> F
        I["requests>=2.32.3"] --> J["client.all_voice_lab.AllVoiceLab"]
        J --> K["HTTP Session Management"]
    end
    
    subgraph "Tool Module Loading"
        G --> L["tools.speech"]
        G --> M["tools.dubbing"]
        G --> N["tools.text_translation"]
        G --> O["tools.subtitle_extraction_tool"]
    end
```

Sources: pyproject.toml:11-17, pyproject.toml:30-31

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [allvoicelab_mcp/__init__.py](allvoicelab_mcp/__init__.py)
- [allvoicelab_mcp/tools/__init__.py](allvoicelab_mcp/tools/__init__.py)
- [pyproject.toml](pyproject.toml)

</details>



This document provides an overview of the Python package organization and module hierarchy for the AllVoiceLab MCP server. It covers the package configuration, module layout, dependencies, and distribution structure.

For information about the system architecture and how components interact, see [System Architecture](#3). For details on individual tool implementations, see [Tools Reference](#4).

## Package Configuration

The AllVoiceLab MCP server is distributed as a Python package named `allvoicelab-mcp` with the following key characteristics:

| Property | Value |
|----------|-------|
| Package Name | `allvoicelab-mcp` |
| Current Version | `0.0.5` |
| Python Requirement | `>=3.11` |
| Main Module | `allvoicelab_mcp` |
| Entry Point | `allvoicelab_mcp.server:main` |

The package configuration is defined in [pyproject.toml:1-36]() using modern Python packaging standards with `setuptools` as the build backend.

### Console Script

The package provides a console script that serves as the primary entry point:

```
allvoicelab-mcp = "allvoicelab_mcp.server:main"
```

This script is registered in [pyproject.toml:30-31]() and allows users to run the MCP server directly from the command line after installation.

**Sources**: [pyproject.toml:1-36]()

## Module Hierarchy

```mermaid
graph TD
    subgraph "Package Root"
        A[allvoicelab-mcp]
    end
    
    subgraph "Core Modules"
        B[allvoicelab_mcp/]
        C[allvoicelab_mcp/__init__.py]
        D[allvoicelab_mcp/server.py]
    end
    
    subgraph "Tools Subpackage"
        E[allvoicelab_mcp/tools/]
        F[allvoicelab_mcp/tools/__init__.py]
        G[allvoicelab_mcp/tools/base.py]
        H[allvoicelab_mcp/tools/utils.py]
        I[allvoicelab_mcp/tools/speech.py]
        J[allvoicelab_mcp/tools/dubbing.py]
        K[allvoicelab_mcp/tools/voice_info.py]
        L[allvoicelab_mcp/tools/text_translation.py]
        M[allvoicelab_mcp/tools/subtitle_extraction_tool.py]
    end
    
    subgraph "Client Library"
        N[client/]
        O[client/all_voice_lab.py]
        P[client/model.py]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    E --> F
    E --> G
    E --> H
    E --> I
    E --> J
    E --> K
    E --> L
    E --> M
    A --> N
    N --> O
    N --> P
    
    D -.-> G
    I -.-> G
    J -.-> G
    K -.-> G
    L -.-> G
    M -.-> G
    
    G -.-> O
```

The package follows a hierarchical structure with the main `allvoicelab_mcp` module containing the server implementation and a `tools` subpackage for MCP tool implementations. The `client` package provides the AllVoiceLab API client library.

**Sources**: [pyproject.toml:26-28](), [allvoicelab_mcp/__init__.py:1](), [allvoicelab_mcp/tools/__init__.py:1-2]()

## Dependency Structure

```mermaid
graph LR
    subgraph "Core Dependencies"
        A[mcp]
        B[requests]
    end
    
    subgraph "Build Dependencies"
        C[build]
        D[setuptools]
        E[twine]
    end
    
    subgraph "AllVoiceLab MCP"
        F[allvoicelab_mcp.server]
        G[client.all_voice_lab]
        H[tools modules]
    end
    
    subgraph "External Services"
        I[AllVoiceLab APIs]
    end
    
    A --> F
    B --> G
    F --> H
    H --> G
    G --> I
    
    C -.-> F
    D -.-> F
    E -.-> F
```

### Runtime Dependencies

The package requires the following runtime dependencies defined in [pyproject.toml:11-17]():

| Package | Version | Purpose |
|---------|---------|---------|
| `mcp[cli]` | `>=1.6.0` | Model Context Protocol framework and CLI tools |
| `requests` | `>=2.32.3` | HTTP client for API communication |
| `build` | `>=1.2.2.post1` | Package building utilities |
| `setuptools` | `>=45` | Python packaging tools |
| `twine` | `>=6.1.0` | Package upload utilities |

**Sources**: [pyproject.toml:11-17]()

## Package Discovery Configuration

The package uses setuptools automatic discovery with specific inclusion patterns:

```python
[tool.setuptools.packages.find]
where = ["."]
include = ["client*", "allvoicelab_mcp*"]
```

This configuration ensures that both the `client` and `allvoicelab_mcp` package trees are included in the distribution, as defined in [pyproject.toml:26-28]().

### Distribution Manifest

The [MANIFEST.in:1-4]() file specifies additional files to include in the source distribution:

- `README.md` - Package documentation
- `LICENSE` - License file
- All files in `allvoicelabs_mcp*` directories (note: contains typo, should be `allvoicelab_mcp`)
- All files in `client*` directories

**Sources**: [pyproject.toml:26-28](), [MANIFEST.in:1-4]()

## Entry Point and Execution Flow

```mermaid
graph TD
    subgraph "Package Installation"
        A[pip install allvoicelab-mcp]
        B[Console script registration]
    end
    
    subgraph "Execution Path"
        C[allvoicelab-mcp command]
        D[allvoicelab_mcp.server:main]
        E[FastMCP server startup]
        F[Tool registration]
        G[MCP client connection]
    end
    
    subgraph "Tool Modules"
        H[speech.py tools]
        I[dubbing.py tools]
        J[voice_info.py tools]
        K[text_translation.py tools]
        L[subtitle_extraction_tool.py tools]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> H
    F --> I
    F --> J
    F --> K
    F --> L
    F --> G
```

The execution flow starts with the console script defined in [pyproject.toml:31](), which invokes the `main` function in `allvoicelab_mcp.server`. This function initializes the FastMCP server and registers all available tools from the various tool modules.

**Sources**: [pyproject.toml:30-31]()

## Package Metadata

The package includes comprehensive metadata for PyPI distribution:

- **Keywords**: `mcp`, `text-to-speech`, `speech-to-text`, `voice-cloning` as defined in [pyproject.toml:19-24]()
- **Author**: AllVoiceLab with contact email `tech@allvoicelab.com`
- **License**: Referenced via `LICENSE` file
- **README**: Markdown format documentation

This metadata helps users discover the package and understand its capabilities in the context of MCP servers and voice processing tools.

**Sources**: [pyproject.toml:5-8](), [pyproject.toml:19-24]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [allvoicelab_mcp/server.py](allvoicelab_mcp/server.py)
- [pyproject.toml](pyproject.toml)

</details>



This document provides technical guidance for developers contributing to the AllVoiceLab MCP server project. It covers project structure, development environment setup, code organization patterns, and build processes.

For information about system architecture and component interactions, see [System Architecture](#3). For package installation and user configuration, see [Getting Started](#2).

## Project Structure

The AllVoiceLab MCP project follows a modular Python package structure designed for extensibility and maintainability. The codebase is organized into distinct layers with clear separation of concerns.

```mermaid
graph TD
    subgraph "Root Directory"
        A["pyproject.toml<br/>Package Definition"]
        B[".gitignore<br/>VCS Configuration"] 
        C["README.md<br/>Documentation"]
        D["LICENSE<br/>Legal Terms"]
    end
    
    subgraph "allvoicelab_mcp/"
        E["server.py<br/>FastMCP Entry Point"]
        F["__init__.py<br/>Package Marker"]
    end
    
    subgraph "allvoicelab_mcp/tools/"
        G["base.py<br/>Client Management"]
        H["speech.py<br/>Voice Processing"]
        I["dubbing.py<br/>Video Processing"]
        J["text_translation.py<br/>Text Processing"]
        K["voice_info.py<br/>Metadata Tools"]
        L["subtitle_extraction_tool.py<br/>OCR Processing"]
        M["utils.py<br/>Shared Utilities"]
    end
    
    subgraph "client/"
        N["all_voice_lab.py<br/>API Client"]
        O["model.py<br/>Data Models"]
        P["__init__.py<br/>Package Marker"]
    end
    
    A --> E
    E --> G
    E --> H
    E --> I
    E --> J
    E --> K
    E --> L
    G --> N
    H --> M
    I --> M
    J --> M
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style N fill:#bfb,stroke:#333,stroke-width:2px
```

**Project Structure Overview**

The project uses a two-package architecture where `allvoicelab_mcp` contains the MCP server implementation and `client` contains the AllVoiceLab API client library. This separation allows for independent development and testing of the API client.

Sources: [pyproject.toml:26-28](), [allvoicelab_mcp/server.py:1-18]()

## Development Environment Setup

### Prerequisites

The project requires Python 3.11 or higher and uses standard Python packaging tools for development and distribution.

**Required Dependencies:**
- `mcp[cli]>=1.6.0` - Model Context Protocol framework
- `requests>=2.32.3` - HTTP client for API communication
- `build>=1.2.2.post1` - Build system for package creation
- `setuptools>=45` - Package setup utilities
- `twine>=6.1.0` - Package distribution tool

### Development Installation

```bash
# Clone repository
git clone https://github.com/allvoicelab/AllVoiceLab-MCP
cd AllVoiceLab-MCP

# Install in development mode
pip install -e .

# Set required environment variables
export ALLVOICELAB_API_KEY="your_api_key"
export ALLVOICELAB_API_DOMAIN="api.allvoicelab.com"
```

### Package Configuration

The package configuration is defined in `pyproject.toml` using modern Python packaging standards. The build system uses `setuptools` with automatic package discovery.

Sources: [pyproject.toml:10-17](), [pyproject.toml:30-35]()

## Code Organization Architecture

The MCP server follows a layered architecture with clear separation between the protocol layer, tool layer, and API client layer.

```mermaid
graph TB
    subgraph "MCP Protocol Layer"
        A["FastMCP<br/>mcp.server.fastmcp"]
        B["server.py:main()<br/>Entry Point"]
        C["server.py:setup_logging()<br/>Log Configuration"]
    end
    
    subgraph "Tool Registration Layer"
        D["server.py:mcp.tool()<br/>Decorator Pattern"]
        E["server.py:25-36<br/>get_models registration"]
        F["server.py:56-76<br/>text_to_speech registration"]
        G["server.py:149-168<br/>download_dubbing_audio registration"]
    end
    
    subgraph "Tool Implementation Layer"
        H["tools/speech.py<br/>Voice Processing"]
        I["tools/dubbing.py<br/>Video Processing"] 
        J["tools/text_translation.py<br/>Text Processing"]
        K["tools/voice_info.py<br/>Metadata Retrieval"]
        L["tools/base.py:set_client()<br/>Client Management"]
    end
    
    subgraph "API Client Layer"
        M["client/all_voice_lab.py:AllVoiceLab<br/>HTTP Client"]
        N["client/model.py<br/>Response Models"]
    end
    
    subgraph "External Dependencies"
        O["AllVoiceLab API<br/>Remote Service"]
    end
    
    A --> B
    B --> C
    B --> D
    D --> E
    D --> F
    D --> G
    E --> K
    F --> H
    G --> I
    H --> L
    I --> L
    J --> L
    L --> M
    M --> N
    M --> O
    
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style L fill:#bfb,stroke:#333,stroke-width:2px
    style M fill:#fbb,stroke:#333,stroke-width:2px
```

**Architecture Layers:**

1. **MCP Protocol Layer**: Handles FastMCP server initialization and logging setup
2. **Tool Registration Layer**: Uses decorator pattern to register tools with the MCP framework
3. **Tool Implementation Layer**: Contains business logic for each tool type
4. **API Client Layer**: Abstracts HTTP communication with AllVoiceLab services

Sources: [allvoicelab_mcp/server.py:5](), [allvoicelab_mcp/server.py:20](), [allvoicelab_mcp/server.py:350-378]()

## Tool Development Pattern

Tools in the AllVoiceLab MCP server follow a consistent development pattern that separates concerns and promotes reusability.

```mermaid
flowchart TD
    subgraph "Tool Registration in server.py"
        A["mcp.tool(name, description)<br/>Decorator Application"]
        B["Function Reference<br/>e.g., text_to_speech"]
    end
    
    subgraph "Tool Implementation Module"
        C["tools/speech.py:text_to_speech()<br/>Function Definition"]
        D["Input Validation<br/>Parameter Checking"]
        E["tools/base.py:get_client()<br/>Client Retrieval"]
        F["Business Logic<br/>API Calls"]
        G["tools/utils.py:create_text_content()<br/>Response Formatting"]
    end
    
    subgraph "Shared Infrastructure"
        H["tools/base.py:_client<br/>Global Client Instance"]
        I["client/all_voice_lab.py:AllVoiceLab<br/>HTTP Client"]
        J["tools/utils.py:validate_file_path()<br/>Validation Utilities"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> J
    E --> H
    F --> I
    F --> G
    H --> I
    
    style A fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bfb,stroke:#333,stroke-width:2px
    style H fill:#fbb,stroke:#333,stroke-width:2px
```

**Tool Development Steps:**

1. **Registration**: Tools are registered using the `@mcp.tool()` decorator in `server.py`
2. **Implementation**: Tool logic is implemented in dedicated modules under `tools/`
3. **Client Access**: Tools access the AllVoiceLab client through `get_client()` from `base.py`
4. **Response Formatting**: All tools return `TextContent` objects created via `utils.py`

Sources: [allvoicelab_mcp/server.py:25-36](), [allvoicelab_mcp/tools/base.py](), [allvoicelab_mcp/tools/utils.py]()

## Build and Packaging Process

The project uses modern Python packaging standards with `pyproject.toml` configuration and setuptools build backend.

### Package Metadata

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | `allvoicelab-mcp` | PyPI package identifier |
| `version` | `0.0.5` | Semantic version number |
| `requires-python` | `>=3.11` | Minimum Python version |
| `build-backend` | `setuptools.build_meta` | Build system specification |

### Console Script Configuration

The package provides a console script entry point that enables direct execution:

```bash
allvoicelab-mcp  # Executes allvoicelab_mcp.server:main
```

This is configured in [pyproject.toml:30-31]() and maps to the `main()` function in [allvoicelab_mcp/server.py:350-378]().

### Build Commands

```bash
# Build package
python -m build

# Upload to PyPI
python -m twine upload dist/*
```

Sources: [pyproject.toml:1-36](), [pyproject.toml:30-31]()

## Development Workflow

### Environment Variable Management

The application requires two critical environment variables that must be set before development:

| Variable | Purpose | Required |
|----------|---------|----------|
| `ALLVOICELAB_API_KEY` | Authentication token | Yes |
| `ALLVOICELAB_API_DOMAIN` | Regional API endpoint | Yes |
| `ALLVOICELAB_BASE_PATH` | Output file directory | No |

The server validates these on startup in [allvoicelab_mcp/server.py:355-366]() and exits with error code 1 if missing.

### Logging Configuration

The development environment includes comprehensive logging setup through `setup_logging()`:

- **Log Location**: `~/.mcp/allvoicelab_mcp.log`
- **Rotation**: 10MB maximum size, 5 backup files
- **Console Level**: WARNING and above
- **File Level**: INFO and above

Sources: [allvoicelab_mcp/server.py:315-348]()

### Adding New Tools

To add a new tool to the MCP server:

1. **Create Implementation**: Add function to appropriate module in `tools/`
2. **Register Tool**: Add `@mcp.tool()` decorator registration in `server.py`
3. **Import Function**: Add import statement in `server.py`
4. **Follow Patterns**: Use `get_client()` for API access and `create_text_content()` for responses

### Code Quality Standards

The project includes comprehensive `.gitignore` patterns for:
- Python artifacts (`__pycache__/`, `*.pyc`)
- IDE configurations (`.vscode/`, `.idea/`)
- Build artifacts (`build/`, `dist/`, `*.egg-info/`)
- Environment files (`.env`, `venv/`)

Sources: [.gitignore:420-422](), [.gitignore:544-570]()

---

# Page: Legal and Licensing

# Legal and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document provides comprehensive legal information about using the AllVoiceLab MCP server software, including license terms, copyright notices, and usage rights. This covers only the open-source MCP server software itself - for information about AllVoiceLab's cloud API service terms, users should consult AllVoiceLab's official service documentation.

## Software License

The AllVoiceLab MCP server is distributed under the MIT License, one of the most permissive open-source licenses available. This license grants broad rights to use, modify, and distribute the software with minimal restrictions.

### MIT License Terms

The software is licensed under the MIT License as specified in [LICENSE:1-21](). The complete license text is reproduced below:

```
MIT License

Copyright (c) 2025 All Voice Lab

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

Sources: [LICENSE:1-21]()

## Copyright Information

The AllVoiceLab MCP server software is copyrighted by All Voice Lab, with a 2025 copyright date as specified in [LICENSE:3](). This copyright applies to all original code and documentation within the repository.

### Copyright Notice Requirements

When redistributing or modifying the software, the MIT license requires that the copyright notice and license text be included in all copies or substantial portions of the software. This applies to:

- Source code distributions
- Binary distributions 
- Modified versions
- Derivative works

Sources: [LICENSE:12-13]()

## Permitted Uses

The MIT license grants the following rights without restriction:

| Permission | Description | Requirements |
|------------|-------------|--------------|
| **Use** | Run the software for any purpose | Include license notice |
| **Copy** | Make copies of the software | Include license notice |
| **Modify** | Change or enhance the software | Include license notice |
| **Distribute** | Share copies with others | Include license notice |
| **Sublicense** | License derivatives under different terms | Include license notice |
| **Sell** | Distribute commercially | Include license notice |

All permissions are granted "free of charge" as specified in [LICENSE:5]().

Sources: [LICENSE:5-10]()

## Licensing Architecture

The following diagram illustrates how licensing applies to different components of the system:

```mermaid
graph TD
    subgraph "MIT Licensed Components"
        A["allvoicelab_mcp/server.py"]
        B["allvoicelab_mcp/tools/"]
        C["client/all_voice_lab.py"]
        D["client/model.py"]
        E["Documentation"]
    end
    
    subgraph "Third-Party Dependencies"
        F["mcp[cli]>=1.6.0"]
        G["requests>=2.32.3"]
        H["FastMCP"]
    end
    
    subgraph "External Services"
        I["AllVoiceLab API"]
        J["api.allvoicelab.com"]
        K["api.allvoicelab.cn"]
    end
    
    L["MIT License<br/>LICENSE"] --> A
    L --> B
    L --> C
    L --> D
    L --> E
    
    M["Third-Party Licenses"] --> F
    M --> G
    M --> H
    
    N["AllVoiceLab Terms of Service"] --> I
    N --> J
    N --> K
    
    A --> F
    A --> G
    A --> H
    C --> I
```

Sources: [LICENSE:1-21]()

## Limitations and Disclaimers

The MIT license includes important disclaimers and limitations of liability:

### Warranty Disclaimer

The software is provided "AS IS" without any warranty, express or implied. This includes but is not limited to:

- **Merchantability**: No guarantee the software is suitable for sale or commerce
- **Fitness for Purpose**: No guarantee the software meets specific requirements  
- **Non-infringement**: No guarantee the software doesn't violate third-party rights

As stated in [LICENSE:15-17](): "THE SOFTWARE IS PROVIDED 'AS IS', WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT."

### Liability Limitations

The license explicitly limits the liability of the copyright holders. They are not liable for:

- Direct damages from software use
- Indirect or consequential damages
- Claims arising from contract, tort, or other legal theories
- Any damages related to software use or distribution

This limitation is specified in [LICENSE:18-21]().

Sources: [LICENSE:15-21]()

## License Compliance Flow

The following diagram shows the compliance requirements when using or distributing the software:

```mermaid
flowchart TD
    A["Use AllVoiceLab MCP"] --> B{"Redistributing?"}
    
    B -->|"No"| C["No additional requirements"]
    B -->|"Yes"| D{"Source or Binary?"}
    
    D -->|"Source"| E["Include LICENSE file"]
    D -->|"Binary"| F["Include copyright notice<br/>in documentation"]
    
    E --> G["Include copyright notice<br/>in all source files"]
    F --> H["Provide license text<br/>to end users"]
    
    G --> I["Compliant Distribution"]
    H --> I
    C --> J["Compliant Use"]
    
    K["Modify Code"] --> L["Include original<br/>copyright notice"]
    L --> M{"Creating derivative?"}
    M -->|"Yes"| N["Add your copyright<br/>for modifications"]
    M -->|"No"| E
    N --> E
```

Sources: [LICENSE:12-13]()

## Third-Party Dependencies

The AllVoiceLab MCP server relies on several third-party packages, each with their own licensing terms. While the specific dependency licenses are not enumerated in the provided files, common dependencies typically include:

- **MCP Framework**: Model Context Protocol implementation
- **HTTP Libraries**: For API communication with AllVoiceLab services
- **File Processing**: Libraries for handling audio, video, and text files

Users are responsible for compliance with all dependency licenses when redistributing the software.

## Service vs. Software Licensing

It's important to distinguish between the software license and service terms:

| Component | License/Terms | Scope |
|-----------|---------------|-------|
| **MCP Server Software** | MIT License | Open-source code, local execution |
| **AllVoiceLab API** | Service Terms of Use | Cloud API usage, data processing |
| **Third-party Dependencies** | Various OSS licenses | Included libraries and frameworks |

The MIT license covers only the MCP server code itself. Usage of AllVoiceLab's cloud APIs is governed by separate service terms and requires valid API credentials.

Sources: [LICENSE:1-21]()

## Legal Contact Information

For legal questions regarding the AllVoiceLab MCP server software license, users should refer to the copyright holder "All Voice Lab" as specified in [LICENSE:3](). For questions about AllVoiceLab's cloud API service terms, users should contact AllVoiceLab directly through their official channels.

Sources: [LICENSE:3]()