<!-- source: DeepWiki mcp.deepwiki.com · repo MaoXiaoYuZ/Long-Novel-GPT · page 6 Backend API · fetched 2026-11-12 -->

# Backend API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app.py
- backend/backend_utils.py
- docker_build.sh

</details>



This document details the Flask-based backend API of the Long-Novel-GPT system, which serves as the bridge between the user interfaces and the core novel generation functionality. The API provides endpoints for novel generation, text processing, prompt management, and system health monitoring.

For information about LLM integration, see [LLM Integration](#3), and for details about the novel generation pipeline, see [Novel Generation Pipeline](#2.2).

## Overview

The Backend API serves as the central communication hub for the Long-Novel-GPT system, handling requests from the frontend interfaces and orchestrating the novel generation processes. It is implemented as a Flask application with CORS support to allow cross-origin requests.

```mermaid
graph TD
    subgraph "Client Applications"
        WebUI["Web Interface"]
        GradioUI["Gradio Interface"]
    end

    subgraph "Backend API"
        FlaskApp["Flask Application"]
        
        HealthEndpoint["/health"]
        PromptsEndpoint["/prompts"]
        WriteEndpoint["/write"]
        SummaryEndpoint["/summary"]
        StopStreamEndpoint["/stop_stream"]
        SettingsEndpoint["Settings Blueprint"]
        
        StreamManagement["Stream Management"]
        NovelWriterFactory["Novel Writer Factory"]
    end
    
    subgraph "Core Components"
        Writers["Novel Writers"]
        LLMManager["LLM API Layer"]
        PromptSystem["Prompt Processing"]
    end
    
    WebUI -->|"HTTP/SSE Requests"| FlaskApp
    GradioUI -->|"HTTP/SSE Requests"| FlaskApp
    
    FlaskApp --> HealthEndpoint & PromptsEndpoint & WriteEndpoint & SummaryEndpoint & StopStreamEndpoint & SettingsEndpoint
    
    WriteEndpoint --> StreamManagement
    SummaryEndpoint --> StreamManagement
    StopStreamEndpoint --> StreamManagement
    
    WriteEndpoint --> NovelWriterFactory
    NovelWriterFactory --> Writers
    
    Writers --> LLMManager
    Writers --> PromptSystem
```

Sources: [backend/app.py:4-7](), [backend/app.py:20-27](), [backend/app.py:34-39](), [backend/app.py:94-96](), [backend/app.py:226-275](), [backend/app.py:278-327](), [backend/app.py:332-338]()

## API Configuration

The Backend API can be configured through environment variables:

| Environment Variable | Description | Default Value |
|---------------------|-------------|---------------|
| BACKEND_HOST | Host address to bind the API server | 0.0.0.0 |
| BACKEND_PORT | Port number for the API server | 7869 |

Additionally, the application can be configured to limit resource usage in online demo mode:

| Configuration | Description |
|---------------|-------------|
| MAX_THREAD_NUM | Maximum number of threads for parallel processing |
| MAX_NOVEL_SUMMARY_LENGTH | Maximum length for novel summaries |
| ENABLE_ONLINE_DEMO | Flag to enable online demo mode with restrictions |

Sources: [backend/app.py:24-31](), [backend/app.py:132-134]()

## API Endpoints

### Health Check

```
GET /health
```

Returns the current health status of the API server.

**Response:**
```json
{
    "status": "healthy",
    "timestamp": 1234567890
}
```

Sources: [backend/app.py:34-39]()

### Prompts

```
GET /prompts
```

Returns available prompts for different writing modes (outline, plot, draft).

**Response:**
```json
{
    "outline": {
        "prompt_names": ["新建章节", "扩写章节", "润色章节"],
        "新建章节": {"content": "..."},
        ...
    },
    "plot": {...},
    "draft": {...}
}
```

Sources: [backend/app.py:71-96]()

### Write

```
POST /write
```

Initiates a novel writing process with the specified parameters.

**Request Body:**
```json
{
    "writer_mode": "draft",  // Can be "draft", "outline", or "plot"
    "chunk_list": [[]],      // 2D array of text chunks
    "chunk_span": [0, 1],    // Range of chunks to process
    "prompt_content": "...",  // Prompt text
    "x_chunk_length": 1000,  // Max length for input chunks
    "y_chunk_length": 1000,  // Max length for output chunks
    "main_model": "openai/gpt-3.5-turbo",  // Main LLM provider/model
    "sub_model": "openai/gpt-3.5-turbo",   // Secondary LLM provider/model
    "global_context": {},    // Context information
    "only_prompt": false,    // If true, returns only prompt information
    "settings": {
        "MAX_THREAD_NUM": 3  // Max threads for parallel processing
    }
}
```

**Response:**
Server-Sent Events (SSE) stream with JSON data:
```json
{
    "stream_id": "1234567890"  // First event contains the stream ID
}
```

```json
{
    "done": false,           // Whether processing is complete
    "chunk_type": "init",    // "init" for full chunks, "delta" for incremental updates
    "chunk_list": [...],     // Updated chunk data
    "msg": "Processing..."   // Status message
}
```

Sources: [backend/app.py:131-224](), [backend/app.py:226-275]()

### Summary

```
POST /summary
```

Processes a novel text to generate a summary, extract characters, and analyze relationships.

**Request Body:**
```json
{
    "content": "...",       // Novel text content
    "novel_name": "...",    // Name of the novel
    "main_model": "openai/gpt-3.5-turbo",  // Main LLM provider/model
    "sub_model": "openai/gpt-3.5-turbo",   // Secondary LLM provider/model
    "settings": {
        "MAX_NOVEL_SUMMARY_LENGTH": 10000,  // Max length for the summary
        "MAX_THREAD_NUM": 3                // Max threads for parallel processing
    }
}
```

**Response:**
Server-Sent Events (SSE) stream with JSON data containing progress updates and the final summary.

Sources: [backend/app.py:278-327]()

### Stop Stream

```
POST /stop_stream
```

Stops an active stream by its ID.

**Request Body:**
```json
{
    "stream_id": "1234567890"  // ID of the stream to stop
}
```

**Response:**
```json
{
    "success": true
}
```

Sources: [backend/app.py:329-338]()

## Request Processing Flow

The following diagram illustrates how the `/write` endpoint processes requests:

```mermaid
sequenceDiagram
    participant Client
    participant WriteEndpoint as "/write Endpoint"
    participant WriterFactory as "load_novel_writer"
    participant Writer as "Novel Writer"
    participant LLM as "LLM API"
    
    Client->>WriteEndpoint: POST /write (JSON payload)
    Note over WriteEndpoint: Generate stream_id
    WriteEndpoint->>Client: SSE: {"stream_id": "1234567890"}
    
    WriteEndpoint->>WriterFactory: Call with writer_mode and parameters
    WriterFactory->>Writer: Create appropriate writer instance
    
    alt writer_mode is "draft"
        Writer->>Writer: Map text without LLM
    end
    
    WriteEndpoint->>Writer: Call write() with prompt_content
    
    loop For each chunk in generator
        Writer->>LLM: Process chunk with LLM
        LLM->>Writer: Return processed text
        Writer->>WriteEndpoint: Yield processed chunk
        WriteEndpoint->>Client: SSE: {"chunk_type": "delta/init", "chunk_list": [...]}
        
        Note over WriteEndpoint: Check if stream stopped
        alt stream stopped
            WriteEndpoint->>WriteEndpoint: Break processing loop
        end
    end
    
    Writer->>WriteEndpoint: Complete processing
    WriteEndpoint->>Client: SSE: {"done": true, "chunk_list": [...]}
```

Sources: [backend/app.py:131-224](), [backend/app.py:226-275]()

## Novel Writer Factory

The backend API uses a factory function to create the appropriate novel writer based on the requested mode:

```mermaid
graph TD
    subgraph "load_novel_writer Function"
        Input["Inputs:
               writer_mode,
               chunk_list,
               global_context,
               x_chunk_length,
               y_chunk_length,
               main_model,
               sub_model,
               max_thread_num"]
        
        WriterMode{"writer_mode?"}
        ConfigCreate["Create base configuration"]
        
        DraftConfig["Set global_context = {}"]
        OutlineConfig["Set global_context = {'summary': global_context}"]
        PlotConfig["Set global_context = {'chapter': global_context}"]
        
        DraftWriter["Create DraftWriter"]
        OutlineWriter["Create OutlineWriter"]
        PlotWriter["Create PlotWriter"]
        
        ErrorCase["Raise ValueError"]
        
        Output["Return Novel Writer instance"]
    end
    
    Input --> ConfigCreate
    ConfigCreate --> WriterMode
    
    WriterMode -->|"draft"| DraftConfig
    WriterMode -->|"outline"| OutlineConfig
    WriterMode -->|"plot"| PlotConfig
    WriterMode -->|"unknown"| ErrorCase
    
    DraftConfig --> DraftWriter
    OutlineConfig --> OutlineWriter
    PlotConfig --> PlotWriter
    
    DraftWriter & OutlineWriter & PlotWriter --> Output
```

Sources: [backend/app.py:42-65]()

## Stream Management

The backend API uses Server-Sent Events (SSE) to provide real-time updates to clients:

```mermaid
graph TD
    subgraph "Stream Management System"
        StreamInit["Generate unique stream_id"]
        ActiveStreams["active_streams dictionary"]
        
        StreamGen["Stream generator function"]
        YieldData["Yield JSON data as SSE"]
        CheckActive["Check if stream is still active"]
        
        StopStream["stop_stream endpoint"]
        SetInactive["Set stream as inactive"]
        
        CleanUp["Remove stream from active_streams"]
    end
    
    StreamInit -->|"Add to"| ActiveStreams
    StreamGen -->|"Start streaming"| YieldData
    YieldData --> CheckActive
    
    CheckActive -->|"If active"| YieldData
    CheckActive -->|"If inactive"| CleanUp
    
    StopStream -->|"Find by ID"| ActiveStreams
    StopStream --> SetInactive
    
    SetInactive -->|"Updates"| ActiveStreams
    
    subgraph "Error Handling"
        TryCatch["try/catch/finally block"]
        ErrorResponse["Send error message"]
    end
    
    TryCatch -->|"On error"| ErrorResponse
    TryCatch -->|"Finally"| CleanUp
```

Sources: [backend/app.py:248-273](), [backend/app.py:288-325](), [backend/app.py:329-338]()

## Model Configuration

The backend API uses a utility function to convert provider/model strings into model configurations:

```mermaid
graph TD
    subgraph "get_model_config_from_provider_model Function"
        Input["Input: provider_model string
              (e.g., 'openai/gpt-3.5-turbo')"]
        
        Split["Split into provider and model"]
        GetConfig["Get provider config from API_SETTINGS"]
        
        ProviderCheck{"Provider type?"}
        
        DoubaoConfig["Find endpoint_id from available_models"]
        NormalConfig["Use provider config as is"]
        
        CleanConfig["Remove list fields from config"]
        
        Output["Return ModelConfig object"]
    end
    
    Input --> Split
    Split --> GetConfig
    GetConfig --> ProviderCheck
    
    ProviderCheck -->|"doubao"| DoubaoConfig
    ProviderCheck -->|"other"| NormalConfig
    
    DoubaoConfig & NormalConfig --> CleanConfig
    CleanConfig --> Output
```

Sources: [backend/backend_utils.py:3-22]()

## Integration with Novel Generation Pipeline

The backend API serves as the orchestration layer for the novel generation pipeline:

```mermaid
graph TD
    subgraph "Backend API Layer"
        WriteEndpoint["/write Endpoint"]
        SummaryEndpoint["/summary Endpoint"]
        PromptsEndpoint["/prompts Endpoint"]
    end
    
    subgraph "Novel Generation Pipeline"
        OutlineWriter["OutlineWriter"]
        PlotWriter["PlotWriter"]
        DraftWriter["DraftWriter"]
    end
    
    subgraph "Prompt System"
        PromptLoading["Prompt Loading"]
        PromptFormatting["Prompt Formatting"]
    end
    
    subgraph "LLM Integration"
        ModelConfig["ModelConfig"]
        LLMCalls["LLM API Calls"]
    end
    
    WriteEndpoint -->|"Creates"| OutlineWriter & PlotWriter & DraftWriter
    SummaryEndpoint -->|"Processes with"| LLMCalls
    PromptsEndpoint -->|"Serves"| PromptLoading
    
    OutlineWriter & PlotWriter & DraftWriter -->|"Use"| PromptFormatting
    OutlineWriter & PlotWriter & DraftWriter -->|"Call"| LLMCalls
    
    WriteEndpoint -->|"Configures"| ModelConfig
    ModelConfig -->|"Used by"| LLMCalls
```

Sources: [backend/app.py:14-19](), [backend/app.py:42-65](), [backend/app.py:131-161]()

## Deployment

The Backend API is designed to be deployed as part of a Docker container. The deployment can be done using the provided Docker build script:

```bash
# Build for multiple platforms
export DOCKER_BUILDKIT=1
docker buildx build --platform linux/amd64,linux/arm64 -t maoxiaoyuz/long-novel-gpt:latest . --push
```

When deployed, the API server will be accessible at the configured host and port (default: 0.0.0.0:7869).

Sources: [docker_build.sh:1-13](), [backend/app.py:340-341]()

## Error Handling

The API includes comprehensive error handling to ensure clients receive appropriate error messages:

```mermaid
graph TD
    subgraph "Error Handling Flow"
        TryCatch["try/catch block"]
        CatchError["Catch Exception"]
        FormatError["Format error response"]
        SendError["Send error to client"]
        
        subgraph "Write Endpoint Error Handling"
            WriteError["Error in write operation"]
            ChunkError["Apply error message to chunks"]
            WriteErrorResponse["Return error chunks"]
        end
        
        subgraph "Summary Endpoint Error Handling"
            SummaryError["Error in summary operation"]
            ProgressError["Set error in progress message"]
            SummaryErrorResponse["Return error message"]
        end
    end
    
    TryCatch -->|"On error"| CatchError
    CatchError -->|"Format"| FormatError
    FormatError -->|"Send"| SendError
    
    WriteError --> ChunkError
    ChunkError --> WriteErrorResponse
    
    SummaryError --> ProgressError
    ProgressError --> SummaryErrorResponse
```

Sources: [backend/app.py:260-269](), [backend/app.py:317-321]()