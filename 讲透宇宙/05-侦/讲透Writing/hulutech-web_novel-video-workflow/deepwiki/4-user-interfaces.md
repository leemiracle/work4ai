<!-- source: DeepWiki mcp.deepwiki.com · repo hulutech-web/novel-video-workflow · page 4 User Interfaces · fetched 2026-11-12 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- cmd/web_server/web_server.go
- main.go
- templates/index.html

</details>



## Purpose and Scope

This page provides an overview of the three distinct user interfaces available for interacting with the Novel Video Workflow system. Each interface serves different use cases: the Web Interface for manual operation and monitoring, Command Line for batch processing and automation, and AI Agent Integration for programmatic access via the Model Context Protocol (MCP).

For detailed configuration of external services, see [Configuration Guide](#2.2). For information about the internal MCP protocol implementation, see [MCP Protocol Integration](#3.2). For specific workflow orchestration details, see [Workflow Processor](#5.1).

---

## Interface Architecture Overview

The system provides three primary interfaces that converge on a common processing layer. Each interface is designed for different operational contexts while sharing the underlying workflow processing infrastructure.

### Interface Entry Points and Code Mapping

```mermaid
graph TB
    subgraph "Entry Points Layer"
        MainGo["main.go<br/>Application Bootstrap"]
        WebServer["cmd/web_server/web_server.go<br/>webServerMain()"]
        MCPMode["main.go:46-108<br/>runMCPModeBackground()"]
        WebMode["main.go:110-115<br/>runWebModeBackground()"]
        BatchMode["main.go:318-374<br/>runBatchMode()"]
    end
    
    subgraph "Interface Types"
        WebUI["Web Interface<br/>http://localhost:8080<br/>templates/index.html"]
        CLI["Command Line Interface<br/>go run main.go [mode]<br/>Terminal execution"]
        AIAgent["AI Agent Interface<br/>MCP Protocol<br/>STDIO communication"]
    end
    
    subgraph "Transport Layer"
        HTTPServer["Gin HTTP Server<br/>cmd/web_server:1032-1096"]
        WebSocket["WebSocket Endpoint<br/>/ws route<br/>cmd/web_server:162-198"]
        STDIO["STDIO Transport<br/>MCP JSON-RPC<br/>pkg/mcp/server.go"]
    end
    
    subgraph "Processing Core"
        MCPServer["mcp.Server<br/>pkg/mcp/server.go"]
        Handler["mcp.Handler<br/>pkg/mcp/handler.go"]
        WorkflowProc["workflow.Processor<br/>pkg/workflow/processor.go"]
    end
    
    MainGo --> MCPMode
    MainGo --> WebMode
    MainGo --> BatchMode
    
    WebUI --> HTTPServer
    WebUI --> WebSocket
    CLI --> BatchMode
    AIAgent --> STDIO
    
    HTTPServer --> WebServer
    WebSocket --> WebServer
    WebServer --> MCPServer
    STDIO --> MCPServer
    BatchMode --> MCPServer
    
    MCPServer --> Handler
    Handler --> WorkflowProc
    
    style WebUI fill:#f9f9f9
    style CLI fill:#f9f9f9
    style AIAgent fill:#f9f9f9
```

**Sources:** [main.go:1-375](), [cmd/web_server/web_server.go:1-1574](), [templates/index.html:1-1574]()

---

## Interface Comparison Matrix

| Feature | Web Interface | Command Line | AI Agent Integration |
|---------|--------------|--------------|---------------------|
| **Entry Point** | `http://localhost:8080` | `go run main.go [mode]` | MCP STDIO protocol |
| **Primary Use Case** | Interactive operation, monitoring | Automation, batch jobs | AI-driven workflows |
| **Real-time Updates** | Yes (WebSocket) | No (stdout logs) | No (STDIO response) |
| **File Management** | Visual browser | Manual file operations | Not available |
| **Progress Monitoring** | Live console display | Terminal output | JSON-RPC responses |
| **Authentication** | None (local only) | None required | None required |
| **Multi-tool Execution** | Sequential via UI | Sequential via script | Agent-orchestrated |
| **Configuration Required** | `config.yaml` | `config.yaml` | `config.yaml` + MCP config |

**Sources:** [main.go:24-44](), [cmd/web_server/web_server.go:1020-1097](), [README.md:158-202]()

---

## Startup and Initialization

All interfaces share a common initialization sequence that validates external service availability before accepting user requests.

### Service Health Check Flow

```mermaid
graph LR
    subgraph "main.go Initialization"
        Main["main()"]
        HealthCheck["runSelfCheck()<br/>main.go:118-158"]
    end
    
    subgraph "Service Checks"
        CheckOllama["checkOllama()<br/>:160-174<br/>GET localhost:11434/api/tags"]
        CheckDT["checkDrawThings()<br/>:176-183<br/>DrawThingsClient init"]
        CheckTTS["checkIndexTTS2()<br/>:185-199<br/>GET localhost:7860"]
        CheckAegisub["checkAegisub()<br/>:201-208<br/>Script file exists"]
        CheckRefAudio["checkRefAudio()<br/>:210-231<br/>./assets/ref_audio/"]
    end
    
    subgraph "Service Dependencies"
        OllamaSvc["Ollama Service<br/>:11434"]
        DTSvc["DrawThings API<br/>:7861"]
        TTSSvc["IndexTTS2 Service<br/>:7860"]
        AegisubScript["Aegisub Python Script"]
        RefAudioFiles["Reference Audio Files"]
    end
    
    subgraph "Interface Launch"
        MCPLaunch["runMCPModeBackground()<br/>:46-108"]
        WebLaunch["runWebModeBackground()<br/>:110-115"]
    end
    
    Main --> HealthCheck
    HealthCheck --> CheckOllama
    HealthCheck --> CheckDT
    HealthCheck --> CheckTTS
    HealthCheck --> CheckAegisub
    HealthCheck --> CheckRefAudio
    
    CheckOllama --> OllamaSvc
    CheckDT --> DTSvc
    CheckTTS --> TTSSvc
    CheckAegisub --> AegisubScript
    CheckRefAudio --> RefAudioFiles
    
    HealthCheck --> MCPLaunch
    HealthCheck --> WebLaunch
```

**Sources:** [main.go:118-231]()

The health check system performs the following validations:

1. **Ollama Service**: HTTP GET to `localhost:11434/api/tags` with 5-second timeout
2. **DrawThings API**: Client initialization check via `NewDrawThingsClient()` and `APIAvailable` flag
3. **IndexTTS2 Service**: HTTP GET to `localhost:7860` with 5-second timeout
4. **Aegisub Script**: File existence check for Python script at configured path
5. **Reference Audio**: File existence and size validation (>1KB) for voice cloning

If any critical service is unavailable, the system logs a warning but continues to start, allowing partial functionality.

---

## Web Interface Overview

The web interface provides a browser-based control panel accessible at `http://localhost:8080`. It is implemented using the Gin web framework with real-time updates via WebSocket.

### Web Interface Architecture

```mermaid
graph TB
    subgraph "Browser Client"
        HTMLPage["templates/index.html<br/>Main UI Template"]
        JavaScript["Embedded JavaScript<br/>WebSocket client<br/>AJAX handlers"]
    end
    
    subgraph "Gin Web Server"
        Router["gin.Default()<br/>cmd/web_server:1032"]
        Routes["Route Handlers<br/>:1047-1060"]
    end
    
    subgraph "HTTP Endpoints"
        HomePage["GET /<br/>homePage()<br/>:157-160"]
        WSEndpoint["GET /ws<br/>wsEndpoint()<br/>:162-198"]
        ToolsAPI["GET /api/tools<br/>apiToolsHandler()<br/>:200-202"]
        ExecuteAPI["POST /api/execute<br/>apiExecuteHandler()<br/>:204-449"]
        OneClickAPI["POST /api/one-click-film<br/>oneClickFilmHandler()<br/>:1274-1484"]
        FilesAPI["GET /api/files/*<br/>File management<br/>:592-933"]
    end
    
    subgraph "Real-time Communication"
        BroadcastSvc["broadcast.GlobalBroadcastService<br/>pkg/broadcast/service.go"]
        WSConnections["WebSocket Connections<br/>Per-client channels"]
    end
    
    subgraph "Backend Processing"
        MCPServerInst["mcpServerInstance<br/>*mcp.Server<br/>:50-69"]
        ToolExec["Tool Execution<br/>goroutines<br/>:219-446"]
    end
    
    HTMLPage --> JavaScript
    JavaScript -->|HTTP/WS| Router
    
    Router --> HomePage
    Router --> WSEndpoint
    Router --> ToolsAPI
    Router --> ExecuteAPI
    Router --> OneClickAPI
    Router --> FilesAPI
    
    ExecuteAPI --> ToolExec
    OneClickAPI --> ToolExec
    ToolExec --> MCPServerInst
    
    ToolExec -.->|Progress logs| BroadcastSvc
    BroadcastSvc --> WSConnections
    WSConnections -->|JSON messages| JavaScript
```

**Sources:** [cmd/web_server/web_server.go:1-1574](), [templates/index.html:1-1600]()

### Key Web Interface Features

**Navigation Tabs** (defined in [templates/index.html:313-331]()):
- **Dashboard**: System status and one-click film operation
- **MCP Tools**: Individual tool execution with parameter forms
- **Upload and Process**: Folder upload with workflow execution
- **File Manager**: Browse and manage input/output directories
- **Tutorial**: Usage instructions

**Real-time Console** ([templates/index.html:479-484]()):
- WebSocket-based live log streaming
- Color-coded message types (info, success, error)
- Automatic scrolling to latest messages
- Timestamp for each log entry

**File Management** ([cmd/web_server/web_server.go:592-933]()):
- Directory browsing for `./input` and `./output`
- File preview for text, images, and audio
- File upload with directory structure preservation
- File/directory deletion with confirmation
- Path traversal protection

---

## Command Line Interface Overview

The command line interface provides direct execution modes for different operational scenarios. The system is launched via `main.go` with optional mode arguments.

### CLI Execution Modes

```mermaid
graph TB
    subgraph "CLI Entry Points"
        DefaultMode["go run main.go<br/>No arguments<br/>Default: MCP + Web"]
        MCPOnly["go run main.go mcp<br/>MCP server only<br/>STDIO mode"]
        WebOnly["go run main.go web<br/>Web server only<br/>Port 8080"]
        BatchMode["go run main.go batch<br/>Batch processing<br/>One-time execution"]
    end
    
    subgraph "Mode Handlers"
        DefaultHandler["main():24-44<br/>Starts both servers"]
        MCPHandler["runMCPMode():234-301<br/>STDIO MCP server"]
        WebHandler["runWebMode():303-316<br/>Subprocess execution"]
        BatchHandler["runBatchMode():318-374<br/>Sequential tool execution"]
    end
    
    subgraph "Execution Flow"
        MCPBackground["runMCPModeBackground()<br/>goroutine"]
        WebBackground["runWebModeBackground()<br/>goroutine"]
        SignalWait["Signal handler<br/>SIGINT/SIGTERM<br/>:39-43"]
    end
    
    DefaultMode --> DefaultHandler
    MCPOnly --> MCPHandler
    WebOnly --> WebHandler
    BatchMode --> BatchHandler
    
    DefaultHandler --> MCPBackground
    DefaultHandler --> WebBackground
    DefaultHandler --> SignalWait
    
    MCPHandler -.->|STDIO| MCPServer["mcp.Server"]
    WebHandler -.->|HTTP| WebServer["web_server.StartServer()"]
    BatchHandler -.->|Direct| ToolExecution["Sequential MCP tools"]
```

**Sources:** [main.go:24-374](), [README.md:156-202]()

### CLI Mode Details

**Default Mode** (no arguments, [main.go:24-44]()):
- Starts both MCP server and Web server in background goroutines
- MCP server listens on STDIO for AI agent connections
- Web server listens on `localhost:8080` for browser access
- Blocks until `Ctrl+C` signal received
- Suitable for interactive development and testing

**MCP Mode** ([main.go:234-301]()):
- Dedicated MCP server process
- STDIO-based JSON-RPC communication
- No web interface
- Designed for integration with AI agents like Ollama Desktop
- Logs to stderr, MCP messages to stdout

**Web Mode** ([main.go:303-316]()):
- Web server only, no MCP STDIO interface
- Spawns web server as subprocess
- Uses `cmd/web_server/web_server.go` directly
- Suitable for manual operation without AI integration

**Batch Mode** ([main.go:318-374]()):
- One-time execution of workflow
- No persistent server
- Processes all available tools sequentially
- Exits after completion
- Suitable for cron jobs and automated pipelines

---

## AI Agent Integration Overview

The AI Agent interface uses the Model Context Protocol (MCP) to enable programmatic access from AI systems like Ollama Desktop. Communication occurs via STDIO using JSON-RPC messages.

### MCP Integration Flow

```mermaid
graph LR
    subgraph "External AI Systems"
        OllamaDesktop["Ollama Desktop<br/>MCP client"]
        GenericAgent["Generic MCP Client<br/>JSON-RPC over STDIO"]
    end
    
    subgraph "MCP Bridge Options"
        DirectSTDIO["Direct STDIO<br/>go run main.go mcp"]
        BridgeCmd["ollama_mcp_bridge<br/>cmd/ollama_mcp_bridge/main.go"]
    end
    
    subgraph "MCP Server Core"
        MCPServer["mcp.Server<br/>pkg/mcp/server.go<br/>Start() method"]
        ToolRegistry["Tool Registry<br/>7 registered tools<br/>GetToolNames()"]
    end
    
    subgraph "Available MCP Tools"
        T1["generate_indextts2_audio"]
        T2["generate_subtitles_from_indextts2"]
        T3["file_split_novel_into_chapters"]
        T4["generate_image_from_text"]
        T5["generate_image_from_image"]
        T6["generate_images_from_chapter"]
        T7["generate_images_from_chapter_with_ai_prompt"]
    end
    
    subgraph "Handler Layer"
        MCPHandler["mcp.Handler<br/>pkg/mcp/handler.go<br/>HandleToolCall()"]
    end
    
    OllamaDesktop -->|MCP Protocol| DirectSTDIO
    GenericAgent -->|JSON-RPC| BridgeCmd
    
    DirectSTDIO --> MCPServer
    BridgeCmd --> MCPServer
    
    MCPServer --> ToolRegistry
    ToolRegistry --> T1
    ToolRegistry --> T2
    ToolRegistry --> T3
    ToolRegistry --> T4
    ToolRegistry --> T5
    ToolRegistry --> T6
    ToolRegistry --> T7
    
    T1 --> MCPHandler
    T2 --> MCPHandler
    T3 --> MCPHandler
    T4 --> MCPHandler
    T5 --> MCPHandler
    T6 --> MCPHandler
    T7 --> MCPHandler
```

**Sources:** [main.go:46-108](), [pkg/mcp/server.go](), [pkg/mcp/handler.go](), [README.md:262-276]()

### MCP Tool Catalog

The following tools are exposed via the MCP interface ([cmd/web_server/web_server.go:102-134]()):

| Tool Name | Description | Primary Parameters |
|-----------|-------------|-------------------|
| `generate_indextts2_audio` | Generate audio using IndexTTS2 with voice cloning | `text`, `reference_audio`, `output_file` |
| `generate_subtitles_from_indextts2` | Generate SRT subtitles from audio and text | `audio_file`, `text`, `output_file` |
| `file_split_novel_into_chapters` | Split novel text file into chapters | `input_file`, `output_dir` |
| `generate_image_from_text` | Text-to-image generation using DrawThings | `prompt`, `output_file`, `width`, `height` |
| `generate_image_from_image` | Image-to-image transformation | `reference_image`, `prompt`, `output_file` |
| `generate_images_from_chapter` | Generate images for entire chapter | `chapter_text`, `output_dir` |
| `generate_images_from_chapter_with_ai_prompt` | Chapter images with AI-enhanced prompts | `chapter_text`, `output_dir`, `width`, `height` |

**Sources:** [cmd/web_server/web_server.go:137-154](), [README.md:237-250]()

---

## Request Flow by Interface Type

Each interface follows a distinct request flow pattern while converging on the same processing layer.

### Web Interface Request Flow

```mermaid
sequenceDiagram
    participant Browser
    participant GinRouter as "Gin Router<br/>cmd/web_server"
    participant WSConn as "WebSocket<br/>Connection"
    participant BroadcastSvc as "BroadcastService<br/>pkg/broadcast"
    participant APIHandler as "API Handler<br/>apiExecuteHandler()"
    participant MCPServer as "mcpServerInstance<br/>*mcp.Server"
    participant Handler as "mcp.Handler"
    
    Browser->>GinRouter: HTTP GET /
    GinRouter-->>Browser: templates/index.html
    
    Browser->>GinRouter: WebSocket /ws
    GinRouter->>WSConn: Upgrade connection
    GinRouter->>BroadcastSvc: RegisterClient()
    WSConn-->>Browser: Connected
    
    Browser->>GinRouter: POST /api/execute<br/>{toolName, params}
    GinRouter->>APIHandler: Process request
    APIHandler->>APIHandler: Start goroutine
    APIHandler-->>Browser: HTTP 200 {status: success}
    
    APIHandler->>MCPServer: GetHandler()
    APIHandler->>Handler: HandleToolDirect(params)
    Handler->>BroadcastSvc: SendLog(progress)
    BroadcastSvc->>WSConn: Broadcast message
    WSConn-->>Browser: JSON log message
    
    Handler-->>APIHandler: Result map
    APIHandler->>BroadcastSvc: SendLog(completion)
    BroadcastSvc->>WSConn: Final status
    WSConn-->>Browser: Execution complete
```

**Sources:** [cmd/web_server/web_server.go:162-449](), [templates/index.html:494-516]()

### CLI Batch Mode Request Flow

```mermaid
sequenceDiagram
    participant User as "User Terminal"
    participant Main as "main.go<br/>runBatchMode()"
    participant Config as "viper.Config"
    participant Processor as "workflow.Processor"
    participant MCPServer as "mcp.Server"
    participant Handler as "mcp.Handler"
    participant Tools as "External Services"
    
    User->>Main: go run main.go batch
    Main->>Main: Load config.yaml
    Main->>Config: ReadInConfig()
    Config-->>Main: Configuration loaded
    
    Main->>Processor: NewProcessor(logger)
    Processor-->>Main: Processor instance
    
    Main->>MCPServer: NewServer(processor)
    MCPServer-->>Main: Server instance
    
    Main->>MCPServer: GetHandler().GetToolNames()
    MCPServer-->>Main: []string tool names
    
    loop For each tool
        Main->>Handler: Execute tool with params
        Handler->>Tools: Service API call
        Tools-->>Handler: Result
        Handler-->>Main: Tool result
        Main->>User: Log to stdout
    end
    
    Main-->>User: Exit 0
```

**Sources:** [main.go:318-374]()

### AI Agent MCP Request Flow

```mermaid
sequenceDiagram
    participant Agent as "AI Agent<br/>(Ollama Desktop)"
    participant STDIO as "STDIO Transport"
    participant MCPServer as "mcp.Server<br/>pkg/mcp/server.go"
    participant Handler as "mcp.Handler<br/>pkg/mcp/handler.go"
    participant Processor as "workflow.Processor"
    participant Services as "External Services"
    
    Agent->>STDIO: JSON-RPC request<br/>tools/list
    STDIO->>MCPServer: Parse request
    MCPServer->>Handler: GetToolNames()
    Handler-->>MCPServer: Tool list
    MCPServer->>STDIO: JSON-RPC response
    STDIO-->>Agent: Available tools
    
    Agent->>STDIO: JSON-RPC request<br/>tools/call<br/>{name, arguments}
    STDIO->>MCPServer: Parse tool call
    MCPServer->>Handler: HandleToolCall(name, args)
    Handler->>Processor: Execute workflow step
    Processor->>Services: API call (TTS/Image/etc)
    Services-->>Processor: Result data
    Processor-->>Handler: Execution result
    Handler-->>MCPServer: Result map
    MCPServer->>STDIO: JSON-RPC response
    STDIO-->>Agent: Tool result
```

**Sources:** [pkg/mcp/server.go](), [pkg/mcp/handler.go](), [README.md:186-195]()

---

## Interface Selection Guidelines

### When to Use Web Interface

- **Interactive development**: Testing individual tools with custom parameters
- **Monitoring long-running jobs**: Real-time progress via WebSocket console
- **File management**: Visual browsing of input/output directories
- **Quick prototyping**: One-click film generation with immediate feedback
- **Demonstration**: Showing system capabilities to stakeholders
- **Debugging**: Inspecting generated files (audio, images, subtitles)

### When to Use Command Line

- **Production automation**: Cron jobs or scheduled tasks
- **CI/CD integration**: Automated testing and deployment pipelines
- **Headless environments**: Servers without browser access
- **Scripted workflows**: Shell scripts orchestrating multiple operations
- **Resource-constrained systems**: No need for web server overhead
- **Batch processing**: Processing multiple novels sequentially

### When to Use AI Agent Integration

- **AI-driven content generation**: Ollama Desktop controlling the workflow
- **Adaptive workflows**: AI deciding which tools to use based on content
- **Natural language interfaces**: User describes desired output, AI executes
- **Complex orchestration**: Multi-step workflows with decision points
- **Intelligent parameter selection**: AI optimizing image prompts or generation settings
- **Integration with AI platforms**: Claude Desktop, ChatGPT with MCP support

**Sources:** [README.md:156-202](), [README.md:262-276]()

---

## Cross-Interface Shared Components

All three interfaces share common underlying components, ensuring consistent behavior regardless of access method.

### Shared Infrastructure

```mermaid
graph TB
    subgraph "Interface Layer"
        WebUI["Web Interface<br/>:8080"]
        CLI["Command Line<br/>Terminal"]
        MCP["AI Agent<br/>STDIO MCP"]
    end
    
    subgraph "Shared Services"
        ConfigMgr["Configuration<br/>viper.ReadInConfig()<br/>config.yaml"]
        Logger["Logging<br/>zap.Logger<br/>Production mode"]
        HealthCheck["Health Checks<br/>runSelfCheck()<br/>main.go:118-158"]
    end
    
    subgraph "Core Processing"
        WorkflowProc["workflow.Processor<br/>pkg/workflow/processor.go"]
        MCPHandler["mcp.Handler<br/>pkg/mcp/handler.go"]
    end
    
    subgraph "Tool Clients"
        IndexTTS2["indextts2.Client<br/>:7860"]
        DrawThings["drawthings.Client<br/>:7861"]
        Ollama["ollama.Client<br/>:11434"]
        Aegisub["aegisub.Generator"]
        CapCut["capcut.Generator"]
    end
    
    WebUI --> ConfigMgr
    CLI --> ConfigMgr
    MCP --> ConfigMgr
    
    WebUI --> Logger
    CLI --> Logger
    MCP --> Logger
    
    WebUI --> HealthCheck
    CLI --> HealthCheck
    MCP --> HealthCheck
    
    ConfigMgr --> WorkflowProc
    Logger --> WorkflowProc
    
    WorkflowProc --> MCPHandler
    MCPHandler --> IndexTTS2
    MCPHandler --> DrawThings
    MCPHandler --> Ollama
    MCPHandler --> Aegisub
    MCPHandler --> CapCut
```

**Sources:** [main.go:58-107](), [cmd/web_server/web_server.go:53-98]()

### Configuration Management

All interfaces load the same `config.yaml` file ([main.go:62-88]()):
- Located in project root or executable directory
- Loaded via `viper.SetConfigFile(configPath)`
- Contains service endpoints, paths, and generation parameters
- Shared across all operational modes

### Logging Strategy

Consistent logging via `zap.NewProduction()` ([main.go:58]()):
- **Web Interface**: Logs to stderr, separate from HTTP traffic
- **CLI**: Logs to stderr, distinguishes from MCP JSON-RPC on stdout
- **AI Agent**: Logs to stderr, MCP messages on stdout
- All modes use structured logging with fields (zap.String, zap.Error, etc.)

### Service Availability

Health checks executed at startup for all modes ([main.go:118-158]()):
- Ollama, DrawThings, IndexTTS2, Aegisub, Reference Audio
- Warnings displayed but do not prevent startup
- Allows graceful degradation when services unavailable

---

## Summary

The Novel Video Workflow system provides three complementary interfaces:

1. **Web Interface** (`localhost:8080`): Browser-based control panel with real-time monitoring, file management, and interactive tool execution via Gin HTTP server and WebSocket
2. **Command Line Interface**: Direct execution modes (default, mcp, web, batch) for automation and headless operation
3. **AI Agent Integration**: MCP protocol over STDIO for programmatic access from AI systems like Ollama Desktop

All interfaces converge on the same `workflow.Processor` and `mcp.Handler` components, ensuring consistent processing behavior. Interface selection depends on use case: web for interactive use, CLI for automation, and MCP for AI-driven workflows.

For detailed usage of each interface, refer to:
- Web Interface: [Web Interface Guide](#4.1)
- Command Line: [Command Line Usage](#4.2)  
- AI Agents: [AI Agent Integration](#4.3)

**Sources:** [main.go:1-375](), [cmd/web_server/web_server.go:1-1574](), [templates/index.html:1-1600](), [README.md:1-375]()

---

