<!-- source: DeepWiki mcp.deepwiki.com · repo allvoicelab/AllVoiceLab-MCP · page 1 Overview · fetched 2026-12-09 -->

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

