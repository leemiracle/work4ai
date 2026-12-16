<!-- source: DeepWiki mcp.deepwiki.com · repo hulutech-web/novel-video-workflow · page 9 Troubleshooting · fetched 2026-11-12 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- cmd/web_server/web_server.go
- main.go
- templates/index.html

</details>



This page provides guidance for diagnosing and resolving issues in the Novel Video Workflow system. It covers the system's self-diagnostic capabilities, common failure patterns, and systematic approaches to debugging problems across the application stack. For detailed information about the automated service health check system, see [Service Health Checks](#9.1). For a comprehensive list of specific error messages and their resolutions, see [Common Error Messages](#9.2).

## Troubleshooting Overview

The Novel Video Workflow system implements multiple layers of error detection and reporting across its architecture. Understanding how failures manifest at each layer is essential for efficient diagnosis and resolution.

### System Diagnostic Architecture

```mermaid
graph TB
    subgraph "Startup Phase"
        Entry[main.go main]
        SelfCheck[runSelfCheck]
        ServiceChecks[Service Availability Tests]
    end
    
    subgraph "Runtime Monitoring"
        WebServer[cmd/web_server/web_server.go]
        BroadcastService[pkg/broadcast]
        MCPHandler[pkg/mcp/handler.go]
    end
    
    subgraph "Error Detection Points"
        HTTP[HTTP Status Codes]
        Logs[Zap Logger Output]
        WebSocket[WebSocket Error Messages]
        ValidationErrors[Input Validation Failures]
    end
    
    subgraph "External Dependencies"
        Ollama["checkOllama<br/>localhost:11434"]
        DrawThings["checkDrawThings<br/>localhost:7861"]
        IndexTTS2["checkIndexTTS2<br/>localhost:7860"]
        Aegisub["checkAegisub<br/>Script Path"]
        RefAudio["checkRefAudio<br/>assets/ref_audio"]
    end
    
    Entry --> SelfCheck
    SelfCheck --> ServiceChecks
    ServiceChecks --> Ollama
    ServiceChecks --> DrawThings
    ServiceChecks --> IndexTTS2
    ServiceChecks --> Aegisub
    ServiceChecks --> RefAudio
    
    ServiceChecks -.->|"If Pass"| WebServer
    ServiceChecks -.->|"If Pass"| MCPHandler
    
    WebServer --> HTTP
    WebServer --> WebSocket
    WebServer --> ValidationErrors
    MCPHandler --> Logs
    
    BroadcastService -.->|"Real-time Updates"| WebSocket
```

**Sources:** [main.go:117-158](), [main.go:160-231](), [cmd/web_server/web_server.go:162-198]()

### Troubleshooting Decision Flow

```mermaid
graph TD
    Start["System Failure<br/>or Error"]
    
    CheckStartup{"Does system<br/>start?"}
    CheckServices{"Self-check<br/>failures?"}
    CheckRuntime{"Runtime error<br/>or startup?"}
    
    ServiceDiag["Service Health Check Failure<br/>See section 9.1"]
    ConfigError["Configuration Issue<br/>Check config.yaml<br/>Check file paths"]
    
    CheckBrowser{"Web UI<br/>accessible?"}
    CheckWS{"WebSocket<br/>connected?"}
    
    NetworkIssue["Port binding issue<br/>Check port 8080"]
    WSIssue["Real-time updates not working<br/>Check browser console"]
    
    CheckTool{"Which component<br/>failing?"}
    
    TTSError["IndexTTS2 Client Error<br/>Check localhost:7860<br/>Check ref_audio files"]
    DrawError["DrawThings Error<br/>Check localhost:7861<br/>Check API availability"]
    OllamaError["Ollama Error<br/>Check localhost:11434<br/>Check model availability"]
    AegisubError["Aegisub Error<br/>Check script path<br/>Check Python installation"]
    
    FileError["File Manager Error<br/>Check input/output paths<br/>Check permissions"]
    
    CheckLogs["Check Logs<br/>Zap logger output<br/>WebSocket messages<br/>Browser console"]
    
    Start --> CheckStartup
    CheckStartup -->|No| CheckServices
    CheckStartup -->|Yes| CheckRuntime
    
    CheckServices -->|Failed| ServiceDiag
    CheckServices -->|Passed| ConfigError
    
    CheckRuntime -->|Startup| CheckBrowser
    CheckRuntime -->|Runtime| CheckTool
    
    CheckBrowser -->|No| NetworkIssue
    CheckBrowser -->|Yes| CheckWS
    
    CheckWS -->|No| WSIssue
    CheckWS -->|Yes| CheckTool
    
    CheckTool -->|TTS| TTSError
    CheckTool -->|Images| DrawError
    CheckTool -->|AI Prompts| OllamaError
    CheckTool -->|Subtitles| AegisubError
    CheckTool -->|File Ops| FileError
    
    TTSError --> CheckLogs
    DrawError --> CheckLogs
    OllamaError --> CheckLogs
    AegisubError --> CheckLogs
    FileError --> CheckLogs
    NetworkIssue --> CheckLogs
    WSIssue --> CheckLogs
    ConfigError --> CheckLogs
```

**Sources:** [main.go:117-158](), [cmd/web_server/web_server.go:1-100]()

## Common Failure Categories

The system exhibits distinct failure patterns based on the component and operation phase. Understanding these categories helps narrow down root causes quickly.

### Startup Failures

| Failure Type | Indicator | Investigation Path |
|--------------|-----------|-------------------|
| **Service Unavailable** | Self-check reports unavailable services | Check service status with individual check functions: `checkOllama()`, `checkDrawThings()`, `checkIndexTTS2()`, `checkAegisub()`, `checkRefAudio()` |
| **Configuration Error** | Fatal error during `viper.ReadInConfig()` | Verify `config.yaml` exists and is valid YAML; check file path resolution in [main.go:62-86]() |
| **Port Binding Failure** | Error from Gin HTTP server on port 8080 | Check for port conflicts; verify no other process using port 8080 |
| **Logger Initialization** | Cannot create Zap logger | Check write permissions for log output directory |

**Sources:** [main.go:46-108](), [main.go:117-158]()

### Runtime Failures

| Failure Type | Symptom | Root Cause Location |
|--------------|---------|---------------------|
| **TTS Generation Failure** | Audio file not created | [pkg/tools/indextts2]() client - check HTTP client, reference audio availability, Gradio API response |
| **Image Generation Failure** | Images directory empty | [pkg/tools/drawthings]() client - verify API availability, check prompt quality, verify model loaded |
| **Subtitle Generation Failure** | SRT file not created | [pkg/tools/aegisub]() - check Python script path, verify audio file exists |
| **File Operation Failure** | Permission denied or path not found | [pkg/tools/file]() - check input/output directory permissions and structure |
| **WebSocket Disconnection** | Real-time updates stop | Check browser console; verify `GlobalBroadcastService` is running |

**Sources:** [cmd/web_server/web_server.go:232-449](), [cmd/web_server/web_server.go:1274-1484]()

## Diagnostic Tools and Techniques

The system provides multiple mechanisms for diagnosing issues at different levels of detail.

### Self-Check System

The `runSelfCheck()` function in [main.go:117-158]() executes at startup to verify external dependencies. This function returns a list of unavailable services:

```go
unavailableServices := runSelfCheck()
if len(unavailableServices) > 0 {
    fmt.Printf("⚠️  以下服务不可用: %v\n", unavailableServices)
    // System continues but warns user
}
```

The self-check validates:

1. **Ollama Service** - HTTP GET to `http://localhost:11434/api/tags` with 5-second timeout
2. **DrawThings API** - Instantiates `DrawThingsClient` and checks `APIAvailable` property
3. **IndexTTS2 Service** - HTTP GET to `http://localhost:7860` with 5-second timeout
4. **Aegisub Script** - Verifies file existence at `ScriptPath` property
5. **Reference Audio** - Checks for files in `./assets/ref_audio/` with minimum 1KB size

For detailed diagnostics of each service check, see [Service Health Checks](#9.1).

**Sources:** [main.go:117-231]()

### Log Analysis

The system uses three logging mechanisms with different purposes:

#### Zap Logger (Server-side)

Structured logging to stderr using `go.uber.org/zap`:

```go
logger, _ := zap.NewProduction()
logger.Info("配置文件加载成功", zap.String("path", configPath))
logger.Error("创建工作流处理器失败", zap.Error(err))
```

Log levels indicate severity:
- **Info**: Normal operations
- **Warn**: Recoverable issues
- **Error**: Operation failures requiring attention
- **Fatal**: Unrecoverable errors causing shutdown

**Sources:** [main.go:58-108]()

#### Broadcast Service (WebSocket)

Real-time log streaming to web UI via `pkg/broadcast/GlobalBroadcastService`:

```go
broadcast.GlobalBroadcastService.SendLog("toolName", "message", timestamp)
```

Message types map to UI styling:
- `"info"` - Gray text, informational
- `"success"` - Green text, operation completed
- `"error"` - Red text, failure occurred

The broadcast service implementation at [cmd/web_server/web_server.go:162-198]() manages WebSocket connections and fan-out of messages to all connected clients.

**Sources:** [cmd/web_server/web_server.go:162-198](), [cmd/web_server/web_server.go:956-1018]()

#### Browser Console

JavaScript errors and WebSocket messages appear in the browser's developer console. Key patterns to check:

- WebSocket connection errors: `"Error sending message to client"`
- File preview failures: `"Error previewing file:"`
- Upload errors: `"Error uploading file:"`
- API call failures: Response status codes from `/api/*` endpoints

**Sources:** [templates/index.html:494-516]()

### Path Resolution Debugging

File path issues are a common source of errors. The system uses multiple path resolution strategies:

```mermaid
graph LR
    subgraph "Path Input Sources"
        WebUI["Web UI<br/>./input or ./output"]
        CLI["Command Line<br/>Relative or Absolute"]
        Config["config.yaml<br/>Configured Paths"]
    end
    
    subgraph "Path Resolution"
        GetWd["os.Getwd()<br/>Current Directory"]
        ProjectRoot["projectRoot Detection<br/>Check for /cmd/web_server"]
        CleanPath["filepath.Clean()<br/>Normalize Path"]
    end
    
    subgraph "Validation"
        CheckPrefix["strings.HasPrefix()<br/>Verify Allowed Prefixes"]
        CheckExists["os.Stat()<br/>Verify Existence"]
        CheckPerms["File Permissions<br/>Read/Write Access"]
    end
    
    subgraph "Allowed Paths"
        InputDir["projectRoot/input"]
        OutputDir["projectRoot/output"]
        AssetsDir["projectRoot/assets"]
    end
    
    WebUI --> GetWd
    CLI --> GetWd
    Config --> GetWd
    
    GetWd --> ProjectRoot
    ProjectRoot --> CleanPath
    
    CleanPath --> CheckPrefix
    CheckPrefix --> CheckExists
    CheckExists --> CheckPerms
    
    CheckPrefix -.->|Must match| InputDir
    CheckPrefix -.->|Must match| OutputDir
    CheckPrefix -.->|Must match| AssetsDir
```

**Sources:** [cmd/web_server/web_server.go:593-682](), [cmd/web_server/web_server.go:685-773]()

### HTTP Response Codes

The web server returns specific HTTP status codes that indicate error categories:

| Status Code | Meaning | Common Causes |
|-------------|---------|---------------|
| `400 Bad Request` | Invalid input parameters | Malformed JSON, missing required fields, invalid file path format |
| `403 Forbidden` | Access denied | Path outside allowed directories (input/output/assets) |
| `404 Not Found` | Resource not found | File or directory does not exist at specified path |
| `500 Internal Server Error` | Server-side failure | Uncaught exceptions, external service failures, filesystem errors |

Example from file delete handler [cmd/web_server/web_server.go:776-848]():

```go
if !isValidPath {
    c.JSON(http.StatusForbidden, gin.H{"error": "Access denied", "status": "error"})
    return
}
if _, err := os.Stat(cleanPath); os.IsNotExist(err) {
    c.JSON(http.StatusNotFound, gin.H{"error": "File or directory does not exist", "status": "error"})
    return
}
```

**Sources:** [cmd/web_server/web_server.go:776-933]()

## MCP Server Troubleshooting

MCP (Model Context Protocol) server issues manifest differently than web server issues:

### MCP Communication Flow

```mermaid
graph TB
    subgraph "MCP Client"
        OllamaDesktop["Ollama Desktop<br/>External AI Agent"]
        StdioMode["STDIO Mode<br/>Standard Input/Output"]
    end
    
    subgraph "MCP Server Process"
        MainGo["main.go<br/>runMCPModeBackground"]
        MCPServer["pkg/mcp/server.go<br/>Server.Start"]
        Handler["pkg/mcp/handler.go<br/>Handler.HandleToolCall"]
    end
    
    subgraph "Error Points"
        JSONRPCError["JSON-RPC Parse Error<br/>Invalid message format"]
        ToolNotFound["Tool Not Found<br/>Invalid tool name"]
        ToolExecError["Tool Execution Error<br/>Business logic failure"]
        ProcessorError["Processor Error<br/>Workflow component failure"]
    end
    
    subgraph "Workflow Components"
        FileManager["pkg/tools/file<br/>FileManager"]
        IndexTTS2["pkg/tools/indextts2<br/>IndexTTS2Client"]
        DrawThings["pkg/tools/drawthings<br/>ChapterImageGenerator"]
        Ollama["pkg/tools/ollama<br/>OllamaClient"]
        Aegisub["pkg/tools/aegisub<br/>AegisubGenerator"]
    end
    
    OllamaDesktop --> StdioMode
    StdioMode --> MainGo
    MainGo --> MCPServer
    MCPServer --> Handler
    
    Handler --> JSONRPCError
    Handler --> ToolNotFound
    Handler --> ToolExecError
    
    ToolExecError --> ProcessorError
    
    ProcessorError --> FileManager
    ProcessorError --> IndexTTS2
    ProcessorError --> DrawThings
    ProcessorError --> Ollama
    ProcessorError --> Aegisub
```

**Sources:** [main.go:46-108](), [pkg/mcp/server.go]() (referenced), [pkg/mcp/handler.go]() (referenced)

### MCP-Specific Diagnostics

**Zap Logger Output**: All MCP server activity logs to stderr using structured logging. Check for:
- Tool registration: `"小说视频MCP服务器已启动"` with list of tool names
- Connection establishment: Logger entries when MCP client connects
- Tool invocations: Logger entries for each tool call with parameters
- Execution failures: Error-level logs with stack traces

**STDIO Communication Issues**: If the MCP client cannot communicate:
1. Verify no stdout pollution in [main.go:46-108]() - all output must go to stderr via logger
2. Check JSON-RPC message format matches MCP specification
3. Verify context cancellation is not prematurely terminating server

**Tool Registration Verification**: The system registers 7 tools at startup. Verify all appear in startup logs:
- `generate_indextts2_audio`
- `generate_subtitles_from_indextts2`
- `file_split_novel_into_chapters`
- `generate_image_from_text`
- `generate_image_from_image`
- `generate_images_from_chapter`
- `generate_images_from_chapter_with_ai_prompt`

**Sources:** [main.go:46-108]()

## Web Server Troubleshooting

### WebSocket Connection Issues

The WebSocket endpoint at `/ws` provides real-time updates. Connection failures typically indicate:

**Connection Refused**: Web server not running or port 8080 unavailable
- Check server startup in terminal: `"服务器启动在 :8080"`
- Verify no firewall blocking port 8080

**Connection Established but No Messages**: Broadcast service not initialized
- Check for `GlobalBroadcastService` initialization in [cmd/web_server/web_server.go:1024]()
- Verify goroutine started: `go broadcast.GlobalBroadcastService.Start(&wg)`

**Messages Stop After Some Time**: Client disconnection or channel closure
- Check browser console for WebSocket errors
- Verify client registration/unregistration logic in [cmd/web_server/web_server.go:171-176]()

**Sources:** [cmd/web_server/web_server.go:162-198](), [cmd/web_server/web_server.go:1020-1097]()

### File Upload Failures

File upload errors at `/api/files/upload` often result from:

**Path Validation Failure** (403 Forbidden):
```go
// Only input directory allowed
isInInputDir := strings.HasPrefix(cleanTargetDir, allowedInputDir+string(filepath.Separator))
if !isInInputDir {
    c.JSON(http.StatusForbidden, gin.H{"error": "文件上传路径不被允许，只能上传到input目录"})
}
```

Check:
- Upload directory starts with `./input` or `input/`
- No path traversal attempts (e.g., `../`)
- Proper URL encoding of directory parameter

**Multipart Form Parse Error** (400 Bad Request):
- Verify `Content-Type: multipart/form-data` header
- Check file size does not exceed 32MB limit
- Ensure form field name is `"file"`

**Directory Creation Failure** (500 Internal Server Error):
- Verify write permissions on input directory
- Check disk space availability
- Verify no filesystem-level restrictions (SELinux, AppArmor)

**Sources:** [cmd/web_server/web_server.go:850-933]()

### One-Click Film Workflow Failures

The one-click film feature at `/api/one-click-film` orchestrates multiple operations sequentially. Failures can occur at any stage:

**Stage 1: Input Directory Reading**
- Error: `"无法读取input目录"`
- Check: Input directory exists and is readable
- Check: Novel directory structure follows pattern: `input/<novel_name>/<novel_name>.txt`

**Stage 2: Chapter Extraction**
- Error: `"处理小说文件失败"`
- Check: Novel file is valid UTF-8 text
- Check: Chapter markers present (e.g., "第一章", "第1章")
- Related: [File Manager and Chapter Extraction](#5.2)

**Stage 3: Audio Generation**
- Error: `"音频生成失败"`
- Check: IndexTTS2 service responding at localhost:7860
- Check: Reference audio file exists and is valid
- Check: Output directory writable
- Related: [IndexTTS2 Audio Generation](#6.1)

**Stage 4: Subtitle Generation**
- Error: `"字幕生成失败"`
- Check: Audio file from Stage 3 exists
- Check: Aegisub Python script accessible
- Check: Python environment available
- Related: [Aegisub Subtitle Generation](#6.4)

**Stage 5: Image Generation**
- Error: `"图像生成失败"`
- Check: DrawThings service responding at localhost:7861
- Check: Ollama service responding at localhost:11434 (for prompt enhancement)
- Check: Sufficient disk space for images
- Related: [DrawThings Image Generation](#6.2), [Ollama AI Prompt Enhancement](#6.3)

**Stage 6: CapCut Project Generation**
- Error: `"剪映项目生成失败"`
- Check: All assets (audio, subtitles, images) generated successfully
- Check: CapCut draft directory exists and is writable
- Related: [CapCut Project Generation](#7.1)

**Sources:** [cmd/web_server/web_server.go:1274-1484]()

## Recovery Strategies

When issues occur, follow these systematic recovery approaches:

### Service Recovery

```mermaid
graph TD
    ServiceDown["External Service<br/>Not Responding"]
    
    CheckProcess{"Process<br/>running?"}
    CheckPort{"Port<br/>listening?"}
    CheckNetwork{"Network<br/>accessible?"}
    
    StartService["Start Service:<br/>ollama serve<br/>DrawThings app<br/>IndexTTS2 server"]
    
    PortConflict["Kill conflicting process<br/>or change port"]
    
    RestartService["Restart Service"]
    
    CheckConfig["Verify configuration<br/>in config.yaml"]
    
    ServiceDown --> CheckProcess
    CheckProcess -->|No| StartService
    CheckProcess -->|Yes| CheckPort
    
    StartService --> CheckConfig
    
    CheckPort -->|No| PortConflict
    CheckPort -->|Yes| CheckNetwork
    
    PortConflict --> RestartService
    
    CheckNetwork -->|No| RestartService
    CheckNetwork -->|Yes| CheckConfig
```

**Sources:** [main.go:160-231]()

### File System Recovery

For file operation failures:

1. **Verify Permissions**: All directories under `input/`, `output/`, and `assets/` should have read/write permissions
2. **Check Disk Space**: Ensure adequate space for generated assets (audio files can be large)
3. **Validate Structure**: Ensure directory structure follows conventions:
   - Input: `input/<novel_name>/<novel_name>.txt`
   - Output: `output/<novel_name>/chapter_XX/`
4. **Clean Stale Files**: Remove incomplete output directories from failed runs

**Sources:** [cmd/web_server/web_server.go:593-933]()

### Application Recovery

For application-level issues:

**Restart MCP Server**: Stop and restart the MCP server process to reset state
- Cancel context to trigger shutdown
- Clear any cached data
- Restart with fresh configuration load

**Restart Web Server**: Restart web server to reset HTTP connections
- Kills all WebSocket connections
- Reloads MCP tools list
- Reinitializes broadcast service

**Complete System Restart**: Stop both servers and restart main.go entry point
- Executes self-check again
- Revalidates all external dependencies
- Fresh initialization of all components

**Sources:** [main.go:24-44](), [main.go:46-108]()

## Best Practices for Troubleshooting

1. **Start with Self-Check**: Always begin by running the self-check system to verify external dependencies
2. **Check Logs Systematically**: Review Zap logs, WebSocket messages, and browser console in sequence
3. **Isolate Components**: Test each external service independently before debugging integration
4. **Validate Input Format**: Ensure novel files, audio files, and other inputs meet expected formats
5. **Monitor Resource Usage**: Check CPU, memory, and disk usage during long-running operations
6. **Test Incrementally**: Use individual MCP tools before attempting one-click workflows

For specific error message resolution, see [Common Error Messages](#9.2).

**Sources:** [README.md:293-301](), [main.go:117-158]()

---

