<!-- source: DeepWiki mcp.deepwiki.com · repo hulutech-web/novel-video-workflow · page 5 Core Components · fetched 2026-11-12 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- cmd/full_workflow/main.go
- main.go
- pkg/mcp/handler.go
- pkg/mcp/server.go

</details>



This document provides technical documentation of the core processing components in the Novel Video Workflow system. These components handle request routing, tool orchestration, and business logic execution. For information about external service integration, see [External Service Integration](#6). For details about user-facing interfaces, see [User Interfaces](#4).

## Purpose and Scope

The core components sit between the user interfaces (Web UI, CLI, AI Agents) and the external services (IndexTTS2, DrawThings, Ollama, Aegisub). They are responsible for:

- Receiving and validating tool requests from multiple entry points
- Routing requests to appropriate tool handlers
- Orchestrating multi-step workflows across tools
- Managing state and error handling
- Broadcasting progress updates to connected clients

For detailed implementation of specific workflows, see [Workflow Processor](#5.1). For file operations and chapter management, see [File Manager and Chapter Extraction](#5.2).

## System Architecture

The core layer consists of three primary components that work together to process requests:

**Core Component Architecture**

```mermaid
graph TB
    subgraph EntryPoints["Entry Points"]
        WebServer["web_server<br/>cmd/web_server"]
        MCPBridge["ollama_mcp_bridge<br/>cmd/ollama_mcp_bridge"]
        MainGo["main.go<br/>Application Bootstrap"]
    end
    
    subgraph CoreLayer["Core Processing Layer"]
        Server["mcp.Server<br/>pkg/mcp/server.go"]
        Handler["mcp.Handler<br/>pkg/mcp/handler.go"]
        Processor["workflow.Processor<br/>pkg/workflow"]
    end
    
    subgraph ToolClients["Tool Client Layer"]
        FileManager["file.FileManager<br/>pkg/tools/file"]
        IndexTTS2["indextts2.IndexTTS2Client<br/>pkg/tools/indextts2"]
        DrawThings["drawthings.DrawThingsClient<br/>pkg/tools/drawthings"]
        OllamaClient["ollama.Client<br/>pkg/tools/ollama"]
        Aegisub["aegisub.AegisubGenerator<br/>pkg/tools/aegisub"]
    end
    
    WebServer --> Handler
    MCPBridge --> Server
    MainGo --> Server
    MainGo --> WebServer
    
    Server --> Handler
    Handler --> Processor
    
    Processor --> FileManager
    Handler --> FileManager
    Handler --> IndexTTS2
    Handler --> DrawThings
    Handler --> OllamaClient
    Handler --> Aegisub
    Processor --> IndexTTS2
    Processor --> DrawThings
    Processor --> OllamaClient
    Processor --> Aegisub
```

**Sources:** [main.go:1-108](), [pkg/mcp/server.go:1-87](), [pkg/mcp/handler.go:1-42]()

## Component Responsibilities

| Component | Type | Primary Responsibilities | Key Methods |
|-----------|------|-------------------------|-------------|
| `mcp.Server` | Protocol Handler | MCP protocol management, server lifecycle, tool registry access | `NewServer()`, `Start()`, `GetHandler()` |
| `mcp.Handler` | Request Router | Tool registration, request validation, handler delegation | `RegisterTools()`, `handleGenerateIndextts2Audio()`, `handleFileSplitNovelIntoChapters()` |
| `workflow.Processor` | Orchestrator | Multi-step workflow coordination, state management, error recovery | Referenced in handler and main |
| Tool Clients | Service Adapters | External service communication, API translation, result transformation | Service-specific implementations |

**Sources:** [pkg/mcp/server.go:13-18](), [pkg/mcp/handler.go:23-29](), [cmd/full_workflow/main.go:270-277]()

## Request Processing Flow

The following diagram shows how a tool request flows through the core components from initial reception to final response:

**Tool Request Execution Flow**

```mermaid
sequenceDiagram
    participant Client as "Client<br/>(Web/MCP/CLI)"
    participant Server as "mcp.Server"
    participant Handler as "mcp.Handler"
    participant ToolClient as "Tool Client<br/>(e.g., IndexTTS2)"
    participant External as "External Service<br/>:7860"
    
    Client->>Server: "CallToolRequest"
    Server->>Handler: "route to handler function"
    Handler->>Handler: "validate parameters<br/>RequireString/GetInt"
    Handler->>ToolClient: "instantiate client<br/>NewIndexTTS2Client()"
    ToolClient->>External: "HTTP API call"
    External-->>ToolClient: "service response"
    ToolClient-->>Handler: "TTSResult/error"
    Handler->>Handler: "serialize response<br/>json.MarshalIndent()"
    Handler-->>Server: "mcp.CallToolResult"
    Server-->>Client: "JSON response"
```

**Sources:** [pkg/mcp/handler.go:320-387](), [pkg/mcp/server.go:71-78]()

## Initialization and Bootstrap

The application bootstraps core components during startup in a specific sequence:

### Startup Sequence

1. **Logger Initialization** - First component created for diagnostic output
2. **Configuration Loading** - Reads `config.yaml` using viper
3. **Service Health Checks** - Validates external service availability via `runSelfCheck()`
4. **Processor Creation** - Instantiates `workflow.Processor` with configuration
5. **Server Creation** - Creates `mcp.Server` with processor reference
6. **Handler Registration** - Registers 7 MCP tools via `RegisterTools()`
7. **Server Start** - Launches MCP server in STDIO mode

```go
// From main.go:58-108
logger, _ := zap.NewProduction()
viper.SetConfigFile(configPath)
viper.ReadInConfig()

processor, err := workflow.NewProcessor(logger)
mcpServer, err := mcp.NewServer(processor, logger)

ctx, cancel := context.WithCancel(context.Background())
mcpServer.Start(ctx)
```

**Sources:** [main.go:46-108](), [pkg/mcp/server.go:20-69]()

### Self-Check System

Before accepting requests, the system validates all required services:

| Service | Check Method | Endpoint/Path | Timeout |
|---------|-------------|---------------|---------|
| Ollama | HTTP GET | `http://localhost:11434/api/tags` | 5s |
| DrawThings | API availability check | `http://localhost:7861` | Client default |
| IndexTTS2 | HTTP GET | `http://localhost:7860` | 5s |
| Aegisub | File existence | Script path from config | N/A |
| Reference Audio | File existence + size | `./assets/ref_audio/*.m4a` | N/A |

**Sources:** [main.go:117-231](), [cmd/full_workflow/main.go:154-268]()

## Tool Registration System

The `Handler` registers seven MCP tools during initialization. Each tool is defined with a schema specifying its parameters and types:

**Registered Tool Catalog**

```mermaid
graph LR
    Handler["mcp.Handler<br/>RegisterTools()"]
    
    T1["generate_indextts2_audio"]
    T2["generate_subtitles_from_indextts2"]
    T3["file_split_novel_into_chapters"]
    T4["generate_image_from_text"]
    T5["generate_image_from_image"]
    T6["generate_images_from_chapter"]
    T7["generate_images_from_chapter_with_ai_prompt"]
    
    Handler --> T1
    Handler --> T2
    Handler --> T3
    Handler --> T4
    Handler --> T5
    Handler --> T6
    Handler --> T7
    
    T1 --> H1["handleGenerateIndextts2Audio()"]
    T2 --> H2["handleGenerateSubtitlesFromIndextts2()"]
    T3 --> H3["handleFileSplitNovelIntoChapters()"]
    T4 --> H4["handleGenerateImageFromText()"]
    T5 --> H5["handleGenerateImageFromImage()"]
    T6 --> H6["handleGenerateImagesFromChapter()"]
    T7 --> H7["handleGenerateImagesFromChapterWithAIPrompt()"]
```

**Sources:** [pkg/mcp/handler.go:44-132]()

### Tool Registration Code Pattern

Each tool follows a consistent registration pattern:

```go
// Example from handler.go:47-54
generateIndextts2AudioTool := mcp.NewTool("generate_indextts2_audio",
    mcp.WithDescription("Generate audio file using IndexTTS2 with advanced voice cloning capabilities"),
    mcp.WithString("text", mcp.Required(), mcp.Description("The text to convert to speech")),
    mcp.WithString("reference_audio", mcp.Required(), mcp.Description("Reference audio file path for voice cloning")),
    mcp.WithString("output_file", mcp.Description("Output audio file path")),
)

h.server.AddTool(generateIndextts2AudioTool, h.handleGenerateIndextts2Audio)
h.toolNames = append(h.toolNames, "generate_indextts2_audio")
```

**Sources:** [pkg/mcp/handler.go:46-132]()

## Handler Implementation Pattern

All tool handlers follow a consistent implementation pattern with four stages:

### Handler Execution Stages

| Stage | Purpose | Example Operations |
|-------|---------|-------------------|
| **Parameter Extraction** | Validate and extract required/optional parameters | `request.RequireString()`, `request.GetInt()` |
| **Client Instantiation** | Create tool-specific client with configuration | `indextts2.NewIndexTTS2Client(logger, endpoint)` |
| **Service Invocation** | Call external service with validated parameters | `client.GenerateTTSWithAudio(ref, text, output)` |
| **Response Serialization** | Format result as JSON and wrap in MCP result | `json.MarshalIndent()`, `mcp.NewToolResultText()` |

**Handler Structure Example:**

```go
// From handler.go:321-387 (simplified)
func (h *Handler) handleGenerateIndextts2Audio(ctx context.Context, request mcp.CallToolRequest) (*mcp.CallToolResult, error) {
    // Stage 1: Parameter Extraction
    text, err := request.RequireString("text")
    referenceAudio, err := request.RequireString("reference_audio")
    outputFile := request.GetString("output_file", "")
    
    // Stage 2: Client Instantiation
    client := indextts2.NewIndexTTS2Client(h.logger, "http://localhost:7860")
    
    // Stage 3: Service Invocation
    err = client.GenerateTTSWithAudio(referenceAudio, text, outputFile)
    
    // Stage 4: Response Serialization
    response := map[string]interface{}{
        "success": result.Success,
        "file": result.AudioPath,
        "engine": "indextts2",
    }
    responseJSON, _ := json.MarshalIndent(response, "", "  ")
    return mcp.NewToolResultText(string(responseJSON)), nil
}
```

**Sources:** [pkg/mcp/handler.go:320-387](), [pkg/mcp/handler.go:452-537]()

## Error Handling and Validation

The core components implement defensive error handling at multiple levels:

### Validation Layers

1. **Parameter Validation** - Checks for required fields before processing
   ```go
   text, err := request.RequireString("text")
   if err != nil {
       return mcp.NewToolResultError("Missing required parameter: text"), nil
   }
   ```

2. **File System Checks** - Validates file existence and permissions
   ```go
   if _, err := os.Stat(referenceAudio); os.IsNotExist(err) {
       return mcp.NewToolResultError(fmt.Sprintf("Reference audio file does not exist: %s", referenceAudio)), nil
   }
   ```

3. **Directory Creation** - Ensures output paths exist
   ```go
   outputDir := filepath.Dir(outputFile)
   if err := os.MkdirAll(outputDir, 0755); err != nil {
       return mcp.NewToolResultError(fmt.Sprintf("Failed to create output directory: %v", err)), nil
   }
   ```

4. **Service Call Error Handling** - Captures and reports external service failures
   ```go
   err = client.GenerateTTSWithAudio(referenceAudio, text, outputFile)
   if err != nil {
       h.logger.Error("Failed to generate audio with Indextts2", zap.Error(err))
       result = indextts2.TTSResult{
           Success: false,
           Error: fmt.Sprintf("Failed to generate audio with Indextts2: %v", err),
       }
   }
   ```

**Sources:** [pkg/mcp/handler.go:322-387](), [pkg/mcp/handler.go:454-537]()

## Component Interaction Patterns

### Direct Tool Invocation

Web server and other internal components can bypass MCP protocol and invoke handlers directly using "Direct" methods:

```go
// From handler.go:390-450
func (h *Handler) HandleGenerateIndextts2AudioDirect(request *MockRequest) (map[string]interface{}, error) {
    text, err := request.RequireString("text")
    // ... same logic as MCP handler but returns plain map
    return response, nil
}
```

These methods provide the same functionality as MCP handlers but return native Go types instead of MCP protocol wrappers.

**Sources:** [pkg/mcp/handler.go:389-450](), [pkg/mcp/handler.go:539-606]()

### Processor Delegation

For complex multi-step operations, handlers delegate to the `workflow.Processor`:

```mermaid
graph LR
    Handler["mcp.Handler"]
    Processor["workflow.Processor"]
    Step1["Step 1: File Split"]
    Step2["Step 2: Audio Generation"]
    Step3["Step 3: Subtitle Generation"]
    Step4["Step 4: Image Generation"]
    
    Handler --> Processor
    Processor --> Step1
    Processor --> Step2
    Processor --> Step3
    Processor --> Step4
    
    Step1 -.-> Step2
    Step2 -.-> Step3
    Step3 -.-> Step4
```

**Sources:** [pkg/mcp/handler.go:24-29](), [main.go:91-94]()

## Related Documentation

- **[Workflow Processor](#5.1)** - Detailed implementation of the workflow orchestration component
- **[File Manager and Chapter Extraction](#5.2)** - Chapter splitting logic and directory structure management
- **[MCP Tool Handlers](#5.3)** - Complete reference for all seven registered tools and their parameters
- **[Broadcast Service and Real-Time Updates](#5.4)** - WebSocket-based progress notification system
- **[MCP Protocol Integration](#3.2)** - Architecture and protocol details for AI agent integration

---

**Complete Sources:** [main.go:1-375](), [pkg/mcp/server.go:1-87](), [pkg/mcp/handler.go:1-1299](), [cmd/full_workflow/main.go:1-438]()

---

