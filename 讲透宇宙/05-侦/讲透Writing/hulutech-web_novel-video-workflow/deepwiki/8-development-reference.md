<!-- source: DeepWiki mcp.deepwiki.com · repo hulutech-web/novel-video-workflow · page 8 Development Reference · fetched 2026-11-12 -->

# Development Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- go.mod
- go.sum
- main.go

</details>



This document provides technical reference material for developers who want to extend, modify, or contribute to the Novel Video Workflow system. It covers the project's dependency structure, build procedures, testing approaches, and extension patterns for adding new tools.

For information about using the system's existing functionality, see [Getting Started](#2). For architectural concepts, see [System Architecture](#3). For details on the existing core components, see [Core Components](#5).

---

## Development Environment Overview

The Novel Video Workflow system is written in Go 1.25.5 and follows a modular architecture with clear separation between entry points, core processing logic, and external service integrations. The codebase uses the Go module system for dependency management and supports three operational modes: MCP server, web server, and batch processing.

**Key Development Characteristics:**

| Aspect | Description |
|--------|-------------|
| Language | Go 1.25.5 |
| Module System | Go modules with local package replacements |
| Configuration | Viper-based YAML configuration |
| Logging | Zap structured logging |
| Web Framework | Gin HTTP router with WebSocket support |
| MCP Framework | mark3labs/mcp-go for Model Context Protocol |
| Build System | Standard Go build toolchain |

Sources: [go.mod:1-78](), [main.go:1-375]()

---

## Module Structure and Dependencies

### Dependency Architecture

The following diagram illustrates the project's module structure, showing both external dependencies and internal package relationships:

```mermaid
graph TB
    subgraph "Main Module"
        MainMod["novel-video-workflow"]
    end
    
    subgraph "Core Framework Dependencies"
        Gin["github.com/gin-gonic/gin@v1.11.0<br/>HTTP/REST Framework"]
        MCPGo["github.com/mark3labs/mcp-go@v0.43.2<br/>Model Context Protocol"]
        Viper["github.com/spf13/viper@v1.21.0<br/>Configuration Management"]
        Zap["go.uber.org/zap@v1.27.1<br/>Structured Logging"]
        WS["github.com/gorilla/websocket@v1.5.0<br/>WebSocket Support"]
        UUID["github.com/google/uuid@v1.6.0<br/>UUID Generation"]
    end
    
    subgraph "Multimedia Processing"
        Gg["github.com/fogleman/gg@v1.3.0<br/>2D Graphics Rendering"]
        Freetype["github.com/golang/freetype@v0.0.0<br/>Font Rendering"]
        MP3["github.com/hajimehoshi/go-mp3@v0.3.4<br/>MP3 Decoding"]
        Oto["github.com/hajimehoshi/oto/v2@v2.4.3<br/>Audio Playback"]
        Image["golang.org/x/image@v0.34.0<br/>Image Processing"]
    end
    
    subgraph "Internal Packages"
        PkgMCP["pkg/mcp<br/>MCP Server & Handler"]
        PkgWorkflow["pkg/workflow<br/>Workflow Processor"]
        PkgDrawThings["pkg/tools/drawthings<br/>DrawThings Client"]
        PkgAegisub["pkg/tools/aegisub<br/>Aegisub Generator"]
        PkgIndexTTS["pkg/tools/indextts2<br/>IndexTTS2 Client"]
        PkgOllama["pkg/tools/ollama<br/>Ollama Client"]
        PkgCapCut["pkg/tools/capcut<br/>CapCut Generator"]
        PkgFileManager["pkg/tools/file_manager<br/>File Operations"]
    end
    
    MainMod --> Gin
    MainMod --> MCPGo
    MainMod --> Viper
    MainMod --> Zap
    MainMod --> WS
    MainMod --> UUID
    MainMod --> Gg
    MainMod --> Freetype
    MainMod --> MP3
    MainMod --> Oto
    MainMod --> Image
    
    MainMod --> PkgMCP
    MainMod --> PkgWorkflow
    MainMod --> PkgDrawThings
    
    PkgMCP --> PkgWorkflow
    PkgWorkflow --> PkgDrawThings
    PkgWorkflow --> PkgAegisub
    PkgWorkflow --> PkgIndexTTS
    PkgWorkflow --> PkgOllama
    PkgWorkflow --> PkgCapCut
    PkgWorkflow --> PkgFileManager
```

Sources: [go.mod:5-78]()

### Core Dependencies Table

| Dependency | Version | Purpose in System |
|------------|---------|-------------------|
| `github.com/gin-gonic/gin` | v1.11.0 | HTTP server framework, REST API endpoints, middleware support |
| `github.com/mark3labs/mcp-go` | v0.43.2 | Model Context Protocol implementation for AI agent integration |
| `github.com/spf13/viper` | v1.21.0 | Configuration file reading (config.yaml), environment variable management |
| `go.uber.org/zap` | v1.27.1 | Structured logging with performance optimization |
| `github.com/gorilla/websocket` | v1.5.0 | WebSocket connections for real-time progress updates |
| `github.com/google/uuid` | v1.6.0 | UUID generation for tracking operations and sessions |
| `github.com/fogleman/gg` | v1.3.0 | 2D graphics context for image manipulation |
| `github.com/golang/freetype` | v0.0.0-20170609003504 | TrueType font rendering for subtitle generation |
| `github.com/hajimehoshi/go-mp3` | v0.3.4 | MP3 audio decoding for audio processing |
| `github.com/hajimehoshi/oto/v2` | v2.4.3 | Low-latency audio playback capabilities |
| `golang.org/x/image` | v0.34.0 | Extended image format support (PNG, JPEG, etc.) |

Sources: [go.mod:5-15]()

### Internal Package Replacements

The `go.mod` file uses local package replacements to enable modular development:

```go
replace novel-video-workflow/pkg/mcp => ./pkg/mcp
replace novel-video-workflow/pkg/workflow => ./pkg/workflow
replace novel-video-workflow/mcp_pkg => ./pkg/mcp
replace novel-video-workflow/pkg/tools/drawthings => ./pkg/tools/drawthings
```

These replacements allow developers to work on individual packages independently while maintaining clear import paths in the code. The `pkg/mcp` package is aliased twice to support backward compatibility.

Sources: [go.mod:71-77]()

---

## Build and Initialization Flow

### Application Bootstrap Process

The following diagram traces the application initialization sequence from `main.go` through service startup:

```mermaid
graph TD
    MainEntry["main()<br/>main.go:24"]
    
    PrintBanner["Print Startup Banner<br/>main.go:25"]
    
    SpawnMCP["go runMCPModeBackground()<br/>main.go:28"]
    SpawnWeb["go runWebModeBackground()<br/>main.go:31"]
    
    WaitSignal["Wait for SIGINT/SIGTERM<br/>main.go:39-41"]
    
    subgraph "MCP Server Initialization"
        MCPStart["runMCPModeBackground()<br/>main.go:46"]
        SelfCheck["runSelfCheck()<br/>main.go:50"]
        CheckServices["Check Services:<br/>- Ollama:11434<br/>- DrawThings:7861<br/>- IndexTTS2:7860<br/>- Aegisub script<br/>- Reference audio<br/>main.go:129-149"]
        InitLogger["Initialize Zap Logger<br/>main.go:58"]
        LoadConfig["Load config.yaml<br/>viper.ReadInConfig()<br/>main.go:62-88"]
        CreateProcessor["workflow.NewProcessor()<br/>main.go:91"]
        CreateMCPServer["mcp.NewServer()<br/>main.go:96"]
        StartMCP["mcpServer.Start(ctx)<br/>main.go:105"]
    end
    
    subgraph "Web Server Initialization"
        WebStart["runWebModeBackground()<br/>main.go:110"]
        WebServerStart["web_server.StartServer()<br/>main.go:114"]
    end
    
    MainEntry --> PrintBanner
    PrintBanner --> SpawnMCP
    PrintBanner --> SpawnWeb
    PrintBanner --> WaitSignal
    
    SpawnMCP --> MCPStart
    MCPStart --> SelfCheck
    SelfCheck --> CheckServices
    CheckServices --> InitLogger
    InitLogger --> LoadConfig
    LoadConfig --> CreateProcessor
    CreateProcessor --> CreateMCPServer
    CreateMCPServer --> StartMCP
    
    SpawnWeb --> WebStart
    WebStart --> WebServerStart
```

Sources: [main.go:24-115]()

### Build Commands

**Standard Build:**
```bash
# Build the main executable
go build -o novel-video-workflow main.go

# Build with optimization flags
go build -ldflags="-s -w" -o novel-video-workflow main.go
```

**Development Build:**
```bash
# Run directly without building
go run main.go

# Run with race detector (for development)
go run -race main.go
```

**Cross-Platform Build:**
```bash
# Build for Windows
GOOS=windows GOARCH=amd64 go build -o novel-video-workflow.exe main.go

# Build for macOS
GOOS=darwin GOARCH=amd64 go build -o novel-video-workflow-mac main.go

# Build for Linux
GOOS=linux GOARCH=amd64 go build -o novel-video-workflow-linux main.go
```

Sources: [main.go:1-44]()

---

## Service Health Check System

The application implements a comprehensive self-check system that validates all external service dependencies before allowing operations. This fail-fast approach prevents partial workflow failures.

### Health Check Flow

```mermaid
graph TB
    RunSelfCheck["runSelfCheck()<br/>main.go:118"]
    
    CheckOllama["checkOllama()<br/>GET localhost:11434/api/tags<br/>main.go:161-174"]
    CheckDT["checkDrawThings()<br/>drawthings.NewDrawThingsClient()<br/>main.go:177-183"]
    CheckIndexTTS["checkIndexTTS2()<br/>GET localhost:7860<br/>main.go:186-199"]
    CheckAegisub["checkAegisub()<br/>os.Stat(gen.ScriptPath)<br/>main.go:202-208"]
    CheckRefAudio["checkRefAudio()<br/>Validate assets/ref_audio/*.m4a<br/>main.go:211-231"]
    
    CollectResults["Collect Unavailable Services<br/>main.go:140-149"]
    
    ReturnList["Return unavailableServices[]<br/>main.go:157"]
    
    RunSelfCheck --> CheckOllama
    RunSelfCheck --> CheckDT
    RunSelfCheck --> CheckIndexTTS
    RunSelfCheck --> CheckAegisub
    RunSelfCheck --> CheckRefAudio
    
    CheckOllama --> CollectResults
    CheckDT --> CollectResults
    CheckIndexTTS --> CollectResults
    CheckAegisub --> CollectResults
    CheckRefAudio --> CollectResults
    
    CollectResults --> ReturnList
```

### Health Check Implementation Details

| Service | Check Method | Timeout | Success Criteria |
|---------|--------------|---------|------------------|
| **Ollama** | HTTP GET `/api/tags` | 5 seconds | Status code 200 |
| **DrawThings** | Client initialization with API availability check | None | `APIAvailable` flag true |
| **IndexTTS2** | HTTP GET root endpoint | 5 seconds | Status code 200 |
| **Aegisub Script** | File existence check | N/A | Script file exists at expected path |
| **Reference Audio** | File existence and size validation | N/A | At least one audio file > 1KB |

Sources: [main.go:118-231]()

---

## Adding New MCP Tools

The system's extensibility is primarily achieved through the MCP (Model Context Protocol) tool registration mechanism. This section explains how to add new tools that can be called by AI agents or the web interface.

### MCP Tool Registration Architecture

```mermaid
graph LR
    subgraph "Tool Definition"
        NewTool["New Tool Implementation<br/>in pkg/workflow or pkg/tools"]
    end
    
    subgraph "Handler Registration"
        MCPHandler["pkg/mcp/handler.go<br/>NewHandler()"]
        RegisterTools["handler.RegisterTools()"]
        ToolSchema["Tool JSON Schema Definition"]
    end
    
    subgraph "Runtime"
        MCPServer["mcp.Server<br/>pkg/mcp/server.go"]
        ToolCall["Tool Invocation<br/>handler.CallTool()"]
        Execution["Execute New Tool Function"]
    end
    
    NewTool --> MCPHandler
    MCPHandler --> RegisterTools
    RegisterTools --> ToolSchema
    ToolSchema --> MCPServer
    MCPServer --> ToolCall
    ToolCall --> Execution
    Execution --> NewTool
```

### Step-by-Step: Adding a New Tool

**Step 1: Implement the Tool Function**

Add your tool implementation in the appropriate package under `pkg/tools/` or as a method in `pkg/workflow/processor.go`:

```go
// Example location: pkg/tools/mytool/mytool.go
package mytool

type MyToolClient struct {
    logger *zap.Logger
    config MyToolConfig
}

func NewMyToolClient(logger *zap.Logger) *MyToolClient {
    return &MyToolClient{logger: logger}
}

func (c *MyToolClient) ProcessTask(input string) (string, error) {
    c.logger.Info("Processing task", zap.String("input", input))
    // Implementation here
    return "result", nil
}
```

**Step 2: Add Tool to Workflow Processor**

Integrate the tool into the workflow processor at [pkg/workflow/processor.go]():

```go
type Processor struct {
    logger      *zap.Logger
    myToolClient *mytool.MyToolClient  // Add field
    // ... other clients
}

func NewProcessor(logger *zap.Logger) (*Processor, error) {
    return &Processor{
        logger:       logger,
        myToolClient: mytool.NewMyToolClient(logger),  // Initialize
        // ... other initializations
    }, nil
}

// Add method to expose functionality
func (p *Processor) ExecuteMyTool(input string) (string, error) {
    return p.myToolClient.ProcessTask(input)
}
```

**Step 3: Register Tool in MCP Handler**

Add tool registration in [pkg/mcp/handler.go]():

```go
func (h *Handler) RegisterTools() error {
    // ... existing registrations
    
    // Register new tool
    if err := h.server.AddTool(mcp.Tool{
        Name:        "execute_my_tool",
        Description: "Executes my new tool with the given input",
        InputSchema: mcp.ToolInputSchema{
            Type: "object",
            Properties: map[string]interface{}{
                "input": map[string]interface{}{
                    "type":        "string",
                    "description": "The input parameter for the tool",
                },
            },
            Required: []string{"input"},
        },
    }, h.handleExecuteMyTool); err != nil {
        return err
    }
    
    return nil
}

func (h *Handler) handleExecuteMyTool(ctx context.Context, request mcp.CallToolRequest) (*mcp.CallToolResult, error) {
    // Extract parameters
    input, ok := request.Params.Arguments["input"].(string)
    if !ok {
        return nil, fmt.Errorf("input parameter is required")
    }
    
    // Call workflow processor
    result, err := h.processor.ExecuteMyTool(input)
    if err != nil {
        return nil, err
    }
    
    // Return result
    return &mcp.CallToolResult{
        Content: []mcp.Content{
            {
                Type: "text",
                Text: result,
            },
        },
    }, nil
}
```

**Step 4: Add Web API Endpoint (Optional)**

If you want the tool accessible via web interface, add an endpoint in [cmd/web_server/web_server.go]():

```go
func setupRoutes(router *gin.Engine, processor *workflow.Processor) {
    // ... existing routes
    
    router.POST("/api/execute-my-tool", func(c *gin.Context) {
        var req struct {
            Input string `json:"input" binding:"required"`
        }
        
        if err := c.ShouldBindJSON(&req); err != nil {
            c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
            return
        }
        
        result, err := processor.ExecuteMyTool(req.Input)
        if err != nil {
            c.JSON(http.StatusInternalServerError, gin.H{"error": err.Error()})
            return
        }
        
        c.JSON(http.StatusOK, gin.H{"result": result})
    })
}
```

### Tool Parameter Schema Patterns

The MCP tool schema follows JSON Schema conventions. Here are common patterns:

**Simple String Input:**
```go
InputSchema: mcp.ToolInputSchema{
    Type: "object",
    Properties: map[string]interface{}{
        "text": map[string]interface{}{
            "type":        "string",
            "description": "Input text to process",
        },
    },
    Required: []string{"text"},
}
```

**Multiple Parameters with Defaults:**
```go
InputSchema: mcp.ToolInputSchema{
    Type: "object",
    Properties: map[string]interface{}{
        "input_file": map[string]interface{}{
            "type":        "string",
            "description": "Path to input file",
        },
        "output_dir": map[string]interface{}{
            "type":        "string",
            "description": "Output directory path",
            "default":     "./output",
        },
        "quality": map[string]interface{}{
            "type":        "number",
            "description": "Quality setting (1-100)",
            "default":     80,
            "minimum":     1,
            "maximum":     100,
        },
    },
    Required: []string{"input_file"},
}
```

**Enum/Choice Parameters:**
```go
InputSchema: mcp.ToolInputSchema{
    Type: "object",
    Properties: map[string]interface{}{
        "mode": map[string]interface{}{
            "type":        "string",
            "description": "Processing mode",
            "enum":        []string{"fast", "balanced", "quality"},
            "default":     "balanced",
        },
    },
}
```

Sources: [go.mod:11](), [main.go:46-107]()

---

## Testing Strategy

### Unit Testing Approach

The system currently follows these testing patterns:

**Testing External Service Clients:**

Each external service client (DrawThings, IndexTTS2, Ollama, Aegisub, CapCut) should have unit tests that:
1. Mock the HTTP client or external process
2. Test parameter validation
3. Test response parsing
4. Test error handling

**Testing Workflow Processor:**

The workflow processor should be tested with:
1. Mock external service clients
2. Test chapter processing logic
3. Test file operations
4. Test error propagation

**Integration Testing:**

The self-check system serves as a basic integration test that validates:
1. All external services are reachable
2. Configuration is valid
3. Required files are present

### Running Tests

```bash
# Run all tests
go test ./...

# Run tests with coverage
go test -cover ./...

# Run tests for specific package
go test ./pkg/workflow

# Run tests with verbose output
go test -v ./...

# Run tests with race detector
go test -race ./...
```

Sources: [main.go:118-158]()

---

## Configuration Management

The system uses Viper for configuration management, with special handling for executable location:

### Configuration Loading Strategy

```mermaid
graph TD
    Start["Application Starts<br/>main.go:62"]
    
    GetWD["Get Current Working Directory<br/>os.Getwd()<br/>main.go:66"]
    
    TryWD["Try config.yaml in Working Directory<br/>main.go:67"]
    
    CheckWD{"File Exists?<br/>main.go:70"}
    
    GetExe["Get Executable Path<br/>os.Executable()<br/>main.go:71"]
    
    TryExe["Try config.yaml in Executable Directory<br/>main.go:76"]
    
    SetConfig["viper.SetConfigFile(configPath)<br/>main.go:79"]
    
    ReadConfig["viper.ReadInConfig()<br/>main.go:80"]
    
    Fatal["logger.Fatal()<br/>main.go:82-85"]
    
    Success["Configuration Loaded<br/>main.go:88"]
    
    Start --> GetWD
    GetWD --> TryWD
    TryWD --> CheckWD
    CheckWD -->|Yes| SetConfig
    CheckWD -->|No| GetExe
    GetExe --> TryExe
    TryExe --> SetConfig
    SetConfig --> ReadConfig
    ReadConfig -->|Error| Fatal
    ReadConfig -->|Success| Success
```

This dual-path strategy ensures the application can find its configuration whether run from the source directory during development or from an installed location in production.

Sources: [main.go:62-88]()

---

## Logging Conventions

The system uses Zap structured logging throughout. Key conventions:

### Logger Initialization

```go
// Production logger (JSON output to stderr)
logger, _ := zap.NewProduction()
defer logger.Sync()

// Development logger (human-readable output)
logger, _ := zap.NewDevelopment()
defer logger.Sync()
```

### Logging Patterns

**Info Logging:**
```go
logger.Info("Operation started", 
    zap.String("operation", "generate_audio"),
    zap.String("chapter", "chapter_01"))
```

**Error Logging:**
```go
logger.Error("Operation failed",
    zap.Error(err),
    zap.String("operation", "generate_audio"),
    zap.String("file", filePath))
```

**Fatal Logging:**
```go
logger.Fatal("Critical error",
    zap.String("component", "mcp_server"),
    zap.Error(err))
```

### Important: stdout vs stderr

The MCP server mode requires strict adherence to the Model Context Protocol's I/O conventions:
- **stdout**: Reserved exclusively for MCP protocol JSON messages
- **stderr**: Used for all logging output

Never use `fmt.Printf`, `log.Printf`, or any stdout-writing functions in MCP mode. Always use the `logger` instance to write to stderr.

Sources: [main.go:58-88]()

---

## Key Development Patterns

### Error Handling Pattern

The codebase consistently uses explicit error returns:

```go
func (p *Processor) ProcessChapter(chapterPath string) error {
    if err := p.validateInput(chapterPath); err != nil {
        return fmt.Errorf("input validation failed: %w", err)
    }
    
    if err := p.generateAudio(chapterPath); err != nil {
        return fmt.Errorf("audio generation failed: %w", err)
    }
    
    return nil
}
```

### Context Propagation

Long-running operations use context for cancellation:

```go
func (s *Server) Start(ctx context.Context) error {
    // Respect context cancellation
    select {
    case <-ctx.Done():
        return ctx.Err()
    default:
        // Continue processing
    }
}
```

### Concurrent Operations

Background operations use goroutines with proper cleanup:

```go
func main() {
    ctx, cancel := context.WithCancel(context.Background())
    defer cancel()
    
    go runMCPModeBackground()
    go runWebModeBackground()
    
    // Wait for signal
    sigChan := make(chan os.Signal, 1)
    signal.Notify(sigChan, syscall.SIGINT, syscall.SIGTERM)
    <-sigChan
}
```

Sources: [main.go:24-44](), [main.go:102-107]()

---

## Project File Organization

```
novel-video-workflow/
├── main.go                           # Application entry point
├── config.yaml                       # Configuration file
├── go.mod                           # Go module definition
├── go.sum                           # Dependency checksums
│
├── cmd/                             # Command-line applications
│   ├── web_server/                  # Web server implementation
│   └── ollama_mcp_bridge/           # MCP bridge for Ollama
│
├── pkg/                             # Internal packages
│   ├── mcp/                         # MCP server and handler
│   │   ├── server.go               # MCP server implementation
│   │   └── handler.go              # Tool registration and handling
│   │
│   ├── workflow/                    # Core workflow orchestration
│   │   └── processor.go            # Main workflow processor
│   │
│   └── tools/                       # External service clients
│       ├── indextts2/              # Text-to-speech client
│       ├── drawthings/             # Image generation client
│       ├── ollama/                 # AI prompt client
│       ├── aegisub/                # Subtitle generator
│       ├── capcut/                 # CapCut project generator
│       └── file_manager/           # File operations
│
├── input/                           # Input novel files
├── output/                          # Generated multimedia assets
├── assets/                          # Static assets
│   └── ref_audio/                  # Reference audio for voice cloning
│
└── scripts/                         # External scripts
    └── aegisub_subtitle_generator.py
```

Sources: [go.mod:71-77](), [main.go:1-22]()

---

## Extending the Broadcast Service

The web server uses a broadcast service for real-time updates. To integrate new tools with progress reporting:

**In Tool Implementation:**
```go
func (c *MyToolClient) ProcessWithProgress(input string) error {
    // Send progress updates
    broadcast.BroadcastMessage(map[string]interface{}{
        "type":     "progress",
        "tool":     "my_tool",
        "progress": 50,
        "message":  "Processing halfway complete",
    })
    
    // Continue processing
    return nil
}
```

**In Web Handler:**
```go
router.POST("/api/my-tool", func(c *gin.Context) {
    go func() {
        result, err := processor.ExecuteMyTool(input)
        
        broadcast.BroadcastMessage(map[string]interface{}{
            "type":    "complete",
            "tool":    "my_tool",
            "success": err == nil,
            "result":  result,
        })
    }()
    
    c.JSON(http.StatusAccepted, gin.H{"status": "started"})
})
```

Sources: [main.go:7]()

---

## Summary of Extension Points

| Extension Point | Location | Purpose |
|----------------|----------|---------|
| **New MCP Tool** | `pkg/mcp/handler.go` | Add tool callable by AI agents |
| **New External Service** | `pkg/tools/<service>/` | Integrate new external API |
| **New Web Endpoint** | `cmd/web_server/web_server.go` | Add REST API endpoint |
| **New Workflow Step** | `pkg/workflow/processor.go` | Add processing logic |
| **New Configuration** | `config.yaml` | Add configurable parameters |
| **New Health Check** | `main.go` `runSelfCheck()` | Add service validation |

For specific examples of existing tools and patterns, refer to the implementations in `pkg/tools/` and the handler registrations in `pkg/mcp/handler.go`.

Sources: [go.mod:1-78](), [main.go:1-375]()

---

