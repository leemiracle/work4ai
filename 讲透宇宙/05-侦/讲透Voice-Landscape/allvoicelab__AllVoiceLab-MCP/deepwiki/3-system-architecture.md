<!-- source: DeepWiki mcp.deepwiki.com · repo allvoicelab/AllVoiceLab-MCP · page 3 System Architecture · fetched 2026-12-09 -->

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

