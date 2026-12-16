<!-- source: DeepWiki mcp.deepwiki.com · repo hulutech-web/novel-video-workflow · page 6 External Service Integration · fetched 2026-11-12 -->

# External Service Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- main.go

</details>



## Purpose and Scope

This document provides an overview of how the Novel Video Workflow system integrates with four external AI services to generate multimedia assets. Each service handles a specific aspect of novel-to-video conversion: text-to-speech, image generation, prompt enhancement, and subtitle generation. The system orchestrates these services through a unified client architecture with health monitoring and error handling.

For detailed information about individual services:
- [IndexTTS2 Audio Generation](#6.1)
- [DrawThings Image Generation](#6.2)
- [Ollama AI Prompt Enhancement](#6.3)
- [Aegisub Subtitle Generation](#6.4)

For information about how these services fit into the complete workflow, see [Processing Pipeline](#3.1).

---

## External Service Summary

The system depends on four external services, each accessed through dedicated client implementations in the `pkg/tools` directory:

| Service | Port | Purpose | Integration Type | Client Implementation |
|---------|------|---------|------------------|----------------------|
| **Ollama** | 11434 | AI prompt optimization and scene analysis | HTTP REST API | `pkg/tools/ollama/` |
| **DrawThings** | 7861 | Stable Diffusion image generation | HTTP REST API | `pkg/tools/drawthings/` |
| **IndexTTS2** | 7860 | Text-to-speech with voice cloning | Gradio HTTP API | `pkg/tools/indextts2/` |
| **Aegisub** | N/A | Subtitle generation from audio | Python script execution | `pkg/tools/aegisub/` |

All services except Aegisub run as HTTP servers on localhost. The Workflow Processor coordinates service calls through client abstractions that handle request formatting, error recovery, and progress reporting.

**Sources:** [README.md:116-139](), [main.go:117-158]()

---

## Integration Architecture

### Service Client Pattern

```mermaid
graph TB
    subgraph "Workflow Orchestration Layer"
        Processor["Workflow Processor<br/>pkg/workflow/processor.go"]
        MCPHandler["MCP Handler<br/>pkg/mcp/handler.go"]
    end
    
    subgraph "Client Abstraction Layer"
        OllamaClient["Ollama Client<br/>pkg/tools/ollama/"]
        DTClient["DrawThings Client<br/>pkg/tools/drawthings/"]
        ITClient["IndexTTS2 Client<br/>pkg/tools/indextts2/"]
        AegisubGen["Aegisub Generator<br/>pkg/tools/aegisub/"]
    end
    
    subgraph "External Services"
        OllamaSvc["Ollama Service<br/>localhost:11434<br/>/api/generate<br/>/api/tags"]
        DTSvc["DrawThings API<br/>localhost:7861<br/>/sdapi/v1/txt2img<br/>/sdapi/v1/img2img"]
        ITSvc["IndexTTS2 Gradio<br/>localhost:7860<br/>/gradio_api/"]
        AegisubScript["Aegisub Python<br/>scripts/srt-gen.py"]
    end
    
    subgraph "Configuration"
        ConfigYAML["config.yaml<br/>Service Endpoints"]
    end
    
    Processor --> OllamaClient
    Processor --> DTClient
    Processor --> ITClient
    Processor --> AegisubGen
    MCPHandler --> Processor
    
    OllamaClient -->|"HTTP POST"| OllamaSvc
    DTClient -->|"HTTP POST"| DTSvc
    ITClient -->|"Gradio API"| ITSvc
    AegisubGen -->|"exec.Command"| AegisubScript
    
    ConfigYAML -.->|"Configures"| OllamaClient
    ConfigYAML -.->|"Configures"| DTClient
    ConfigYAML -.->|"Configures"| ITClient
    ConfigYAML -.->|"Configures"| AegisubGen
```

Each external service is accessed through a dedicated client that:
- Reads endpoint configuration from `config.yaml`
- Formats requests according to service-specific APIs
- Handles timeouts and retries
- Reports progress to the broadcast service for WebSocket updates
- Returns standardized error information

**Sources:** [main.go:46-108](), System Architecture diagrams

---

## Service Discovery and Health Checks

### Startup Health Check System

The application performs comprehensive service availability checks during startup through the `runSelfCheck()` function. All checks must pass before the system accepts user requests or AI agent connections.

```mermaid
graph TB
    MainEntry["main.go Entry<br/>Line 24"]
    SelfCheck["runSelfCheck()<br/>main.go:118-158"]
    
    subgraph "Health Check Functions"
        CheckOllama["checkOllama()<br/>main.go:161-174<br/>GET /api/tags"]
        CheckDT["checkDrawThings()<br/>main.go:177-183<br/>Client.APIAvailable"]
        CheckIT["checkIndexTTS2()<br/>main.go:186-199<br/>GET /"]
        CheckAegisub["checkAegisub()<br/>main.go:202-208<br/>os.Stat(ScriptPath)"]
        CheckRefAudio["checkRefAudio()<br/>main.go:211-231<br/>./assets/ref_audio/"]
    end
    
    subgraph "Health Check Results"
        AllPass["All Checks Pass<br/>Continue Startup"]
        AnyFail["Service Unavailable<br/>Log Warning<br/>Continue with Limited Functionality"]
    end
    
    MainEntry --> SelfCheck
    SelfCheck --> CheckOllama
    SelfCheck --> CheckDT
    SelfCheck --> CheckIT
    SelfCheck --> CheckAegisub
    SelfCheck --> CheckRefAudio
    
    CheckOllama --> AllPass
    CheckOllama --> AnyFail
    CheckDT --> AllPass
    CheckDT --> AnyFail
    CheckIT --> AllPass
    CheckIT --> AnyFail
    CheckAegisub --> AllPass
    CheckAegisub --> AnyFail
    CheckRefAudio --> AllPass
    CheckRefAudio --> AnyFail
    
    AllPass --> MCPServer["Start MCP Server"]
    AllPass --> WebServer["Start Web Server"]
```

#### Health Check Implementation Details

| Check Function | Validation Method | Timeout | Success Criteria |
|---------------|-------------------|---------|------------------|
| `checkOllama()` | HTTP GET to `/api/tags` | 5 seconds | Status 200 OK |
| `checkDrawThings()` | Client initialization test | N/A | `APIAvailable == true` |
| `checkIndexTTS2()` | HTTP GET to root | 5 seconds | Status 200 OK |
| `checkAegisub()` | File existence check | N/A | Script file exists |
| `checkRefAudio()` | File existence and size | N/A | File size > 1KB |

The system logs unavailable services but continues startup in MCP mode, allowing partial functionality when some services are offline.

**Sources:** [main.go:117-231]()

---

## Communication Patterns

### HTTP-Based Service Integration

Three of the four external services (Ollama, DrawThings, IndexTTS2) communicate via HTTP REST APIs:

```mermaid
graph LR
    subgraph "Request Flow"
        Client["Service Client"]
        HTTPRequest["HTTP Request<br/>JSON Payload"]
        Service["External Service"]
        HTTPResponse["HTTP Response<br/>JSON/Binary"]
    end
    
    subgraph "Error Handling"
        Retry["Retry Logic"]
        Timeout["Timeout Handler<br/>5-30 seconds"]
        ErrorLog["Error Logging"]
    end
    
    Client -->|"Prepare Request"| HTTPRequest
    HTTPRequest -->|"POST/GET"| Service
    Service -->|"Response"| HTTPResponse
    HTTPResponse -->|"Parse"| Client
    
    Service -.->|"Timeout"| Timeout
    Service -.->|"Error"| Retry
    Retry -.->|"Max Retries"| ErrorLog
```

#### Ollama API Pattern
- Endpoint: `http://localhost:11434/api/generate`
- Method: POST
- Content-Type: `application/json`
- Request body includes `model`, `prompt`, `stream` fields
- Response: JSON with generated text

#### DrawThings API Pattern
- Endpoints: `/sdapi/v1/txt2img`, `/sdapi/v1/img2img`
- Method: POST
- Content-Type: `application/json`
- Request includes prompt, negative prompt, dimensions, steps
- Response: JSON with base64-encoded images

#### IndexTTS2 Gradio API Pattern
- Endpoint: `http://localhost:7860/gradio_api/call/<endpoint>`
- Method: POST (multi-step prediction)
- Uses Gradio's prediction API protocol
- Response: Audio file path or binary data

**Sources:** System Architecture diagrams, [README.md:120-138]()

---

### Script-Based Service Integration (Aegisub)

Unlike the HTTP-based services, Aegisub integration executes a Python script directly:

```mermaid
graph TB
    Generator["AegisubGenerator<br/>pkg/tools/aegisub/"]
    
    subgraph "Script Execution"
        Command["exec.Command<br/>python3"]
        Args["Arguments:<br/>--audio path<br/>--text path<br/>--output path"]
        Script["srt-gen.py<br/>Python Script"]
    end
    
    subgraph "Input Files"
        AudioFile["chapter_XX.wav"]
        TextFile["chapter_XX.txt"]
    end
    
    subgraph "Output"
        SRTFile["chapter_XX.srt<br/>Subtitle File"]
    end
    
    Generator --> Command
    Command --> Args
    Args --> Script
    
    AudioFile -.->|"Read"| Script
    TextFile -.->|"Read"| Script
    Script -->|"Write"| SRTFile
```

The Aegisub generator:
1. Verifies script existence during health check
2. Prepares input file paths
3. Executes Python script via `exec.Command()`
4. Captures stdout/stderr for error reporting
5. Validates output file creation

**Sources:** [main.go:202-208](), [README.md:52-54]()

---

## Configuration and Endpoints

### Service Configuration in config.yaml

All external service endpoints and parameters are configured in the `config.yaml` file:

| Configuration Key | Purpose | Default Value |
|------------------|---------|---------------|
| `ollama.endpoint` | Ollama API base URL | `http://localhost:11434` |
| `ollama.model` | Model name for prompt generation | `qwen3:4b` |
| `drawthings.endpoint` | DrawThings API base URL | `http://localhost:7861` |
| `drawthings.width` | Image generation width | 512-1024 |
| `drawthings.height` | Image generation height | 512-1024 |
| `indextts2.endpoint` | IndexTTS2 Gradio URL | `http://localhost:7860` |
| `indextts2.ref_audio` | Reference audio for voice cloning | `./assets/ref_audio/ref.m4a` |
| `aegisub.script_path` | Path to subtitle generation script | `scripts/srt-gen.py` |

### Service Endpoint Discovery Flow

```mermaid
graph LR
    subgraph "Configuration Loading"
        Viper["viper.ReadInConfig()<br/>main.go:79-86"]
        ConfigFile["config.yaml"]
    end
    
    subgraph "Client Initialization"
        ProcessorNew["workflow.NewProcessor()<br/>Reads Config"]
        ClientCreation["Client constructors<br/>read viper values"]
    end
    
    subgraph "Service Clients"
        OClient["Ollama Client<br/>with endpoint"]
        DClient["DrawThings Client<br/>with endpoint"]
        IClient["IndexTTS2 Client<br/>with endpoint"]
    end
    
    ConfigFile -->|"Parse"| Viper
    Viper --> ProcessorNew
    ProcessorNew --> ClientCreation
    ClientCreation --> OClient
    ClientCreation --> DClient
    ClientCreation --> IClient
```

Each client reads its specific configuration values during initialization and validates endpoint availability. Configuration errors are fatal and prevent application startup.

**Sources:** [main.go:62-88](), [README.md:251-260]()

---

## Service Availability Requirements

### Required vs Optional Services

All four external services are **required** for complete functionality:

| Service | Required For | Impact if Unavailable |
|---------|-------------|----------------------|
| **Ollama** | Prompt enhancement, scene analysis | Cannot generate AI-enhanced images |
| **DrawThings** | Image generation | Cannot create visual assets |
| **IndexTTS2** | Audio generation | Cannot create voiceovers |
| **Aegisub** | Subtitle generation | Cannot create subtitle files |

The self-check system logs warnings for unavailable services but allows the application to start, enabling partial workflows when some services are offline.

### Reference Audio Dependency

The IndexTTS2 service requires reference audio files for voice cloning:
- Located in `./assets/ref_audio/`
- Minimum file size: 1KB
- Supported formats: `.m4a`, `.wav`, `.mp3`
- Checked by `checkRefAudio()` function

Without valid reference audio, TTS generation uses default voices instead of cloned voices.

**Sources:** [main.go:211-231](), [README.md:149-154]()

---

## Integration Patterns Summary

### Service Call Lifecycle

```mermaid
sequenceDiagram
    participant WP as "Workflow Processor"
    participant Client as "Service Client"
    participant Config as "config.yaml"
    participant Service as "External Service"
    participant Broadcast as "Broadcast Service"
    
    WP->>Config: Read endpoint config
    Config-->>WP: Service URL
    WP->>Client: Initialize with endpoint
    Client->>Service: Health check
    Service-->>Client: Status OK
    
    WP->>Client: Execute task
    Client->>Broadcast: Log progress start
    Client->>Service: HTTP POST request
    Service-->>Client: Processing...
    Client->>Broadcast: Log progress update
    Service-->>Client: Result (JSON/binary)
    Client->>Broadcast: Log completion
    Client-->>WP: Return result
    
    WP->>WP: Save output to disk
```

This pattern ensures:
- Configuration-driven endpoint management
- Real-time progress reporting via WebSocket
- Consistent error handling across all services
- Separation of concerns between workflow orchestration and service communication

**Sources:** System Architecture diagrams, [main.go:46-108]()

---

