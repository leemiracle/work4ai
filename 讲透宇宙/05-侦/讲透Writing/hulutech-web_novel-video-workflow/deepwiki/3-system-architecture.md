<!-- source: DeepWiki mcp.deepwiki.com · repo hulutech-web/novel-video-workflow · page 3 System Architecture · fetched 2026-11-12 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- cmd/full_workflow/main.go
- main.go
- pkg/mcp/handler.go
- pkg/mcp/server.go

</details>



## Purpose and Scope

This document provides a comprehensive architectural overview of the Novel Video Workflow system, including its layered design, component interactions, and data flow patterns. The system converts Chinese novel text into multimedia video projects through AI-powered audio generation, image creation, and subtitle synchronization.

For detailed information on specific subsystems, see:
- Processing pipeline details: [3.1](#3.1)
- MCP protocol integration: [3.2](#3.2)
- Directory structure and data organization: [3.3](#3.3)

---

## System Layers

The Novel Video Workflow system is organized into five distinct architectural layers, each with specific responsibilities:

| Layer | Components | Responsibility |
|-------|-----------|----------------|
| **User Interfaces** | Web UI, CLI, AI Agents | Accept user input and display workflow status |
| **Entry Points** | `main.go`, `cmd/web_server`, `cmd/ollama_mcp_bridge` | Bootstrap application and route requests |
| **Core Processing** | `pkg/mcp/server.go`, `pkg/mcp/handler.go`, `pkg/workflow` | Orchestrate workflow execution and tool invocation |
| **Tool Clients** | `pkg/tools/*` | Interface with external AI services |
| **External Services** | IndexTTS2, DrawThings, Ollama, Aegisub | Perform multimedia generation |

### System Entry Points Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        MainGo["main.go:24-44<br/>main()"]
        RunMCP["main.go:46-108<br/>runMCPModeBackground()"]
        RunWeb["main.go:110-115<br/>runWebModeBackground()"]
    end
    
    subgraph "Service Initialization"
        SelfCheck["main.go:118-158<br/>runSelfCheck()"]
        CheckOllama["main.go:161-174<br/>checkOllama()"]
        CheckDT["main.go:177-183<br/>checkDrawThings()"]
        CheckIT["main.go:186-199<br/>checkIndexTTS2()"]
        CheckAegisub["main.go:202-208<br/>checkAegisub()"]
        CheckRef["main.go:211-231<br/>checkRefAudio()"]
    end
    
    subgraph "Core Servers"
        MCPServer["pkg/mcp/server.go:20-69<br/>NewServer()"]
        WebServer["cmd/web_server<br/>StartServer()"]
        Handler["pkg/mcp/handler.go:32-41<br/>NewHandler()"]
        Processor["pkg/workflow<br/>Processor"]
    end
    
    MainGo --> RunMCP
    MainGo --> RunWeb
    RunMCP --> SelfCheck
    SelfCheck --> CheckOllama
    SelfCheck --> CheckDT
    SelfCheck --> CheckIT
    SelfCheck --> CheckAegisub
    SelfCheck --> CheckRef
    RunMCP --> MCPServer
    RunWeb --> WebServer
    MCPServer --> Handler
    MCPServer --> Processor
    Handler --> Processor
```

**Sources:** [main.go:1-375](), [pkg/mcp/server.go:1-87](), [pkg/mcp/handler.go:1-133]()

---

## Application Bootstrap and Runtime Modes

The system supports multiple runtime modes, all initiated from [main.go:24-44](). The application performs comprehensive health checks before starting any services.

### Startup Sequence

1. **Health Check Phase** [main.go:118-158]()
   - Validates Ollama service availability on port 11434
   - Checks DrawThings API accessibility on port 7861
   - Verifies IndexTTS2 service on port 7860
   - Confirms Aegisub Python script existence
   - Validates reference audio files in `assets/ref_audio/`

2. **Concurrent Server Launch** [main.go:28-31]()
   - MCP server starts in background goroutine
   - Web server starts in background goroutine
   - Both servers run simultaneously

3. **Configuration Loading** [main.go:62-88]()
   - Locates `config.yaml` in working directory or executable directory
   - Uses `viper.SetConfigFile()` for explicit path specification
   - Logs configuration path to stderr using `zap.Logger`

### Runtime Mode Details

```mermaid
graph LR
    subgraph "Bootstrap main.go:24"
        Start["Application Start"]
    end
    
    subgraph "Concurrent Services"
        MCPMode["MCP Server Mode<br/>runMCPModeBackground()"]
        WebMode["Web Server Mode<br/>runWebModeBackground()"]
    end
    
    subgraph "MCP Components"
        MCPServer["pkg/mcp/server.go<br/>MCPServer"]
        STDIO["STDIO Transport<br/>ServeStdio()"]
    end
    
    subgraph "Web Components"
        GinRouter["Gin HTTP Server<br/>:8080"]
        WSEndpoint["WebSocket /ws"]
        APIEndpoints["REST API /api/*"]
    end
    
    Start --> MCPMode
    Start --> WebMode
    MCPMode --> MCPServer
    MCPServer --> STDIO
    WebMode --> GinRouter
    GinRouter --> WSEndpoint
    GinRouter --> APIEndpoints
```

**Sources:** [main.go:24-115](), [pkg/mcp/server.go:71-78]()

---

## Core Processing Architecture

The core processing layer consists of three primary components that orchestrate workflow execution:

### MCP Server and Handler

```mermaid
graph TB
    subgraph "MCP Server Initialization"
        NewServer["pkg/mcp/server.go:20<br/>NewServer(processor, logger)"]
        CheckEnv["Check MCP_STDIO_MODE<br/>Environment Variable"]
        CreateMCPServer["mcp_server.NewMCPServer()<br/>with Tool Capabilities"]
    end
    
    subgraph "Handler Registration"
        NewHandler["pkg/mcp/handler.go:32<br/>NewHandler(server, processor)"]
        RegTools["handler.go:44<br/>RegisterTools()"]
        Tool1["generate_indextts2_audio<br/>Lines 47-54"]
        Tool2["generate_subtitles_from_indextts2<br/>Lines 58-66"]
        Tool3["file_split_novel_into_chapters<br/>Lines 69-75"]
        Tool4["generate_image_from_text<br/>Lines 78-88"]
        Tool5["generate_image_from_image<br/>Lines 91-102"]
        Tool6["generate_images_from_chapter<br/>Lines 105-115"]
        Tool7["generate_images_from_chapter_with_ai_prompt<br/>Lines 118-128"]
    end
    
    subgraph "Tool Execution"
        HandleAudio["handleGenerateIndextts2Audio<br/>Lines 321-387"]
        HandleSub["handleGenerateSubtitlesFromIndextts2<br/>Lines 453-537"]
        HandleSplit["handleFileSplitNovelIntoChapters<br/>Lines 609-651"]
        HandleTxt2Img["handleGenerateImageFromText<br/>Lines 687-752"]
        HandleImg2Img["handleGenerateImageFromImage<br/>Lines 811-902"]
        HandleChapter["handleGenerateImagesFromChapter<br/>Lines 986-1060"]
        HandleAIPrompt["handleGenerateImagesFromChapterWithAIPrompt<br/>Lines 1128-1211"]
    end
    
    NewServer --> CheckEnv
    CheckEnv --> CreateMCPServer
    CreateMCPServer --> NewHandler
    NewHandler --> RegTools
    RegTools --> Tool1
    RegTools --> Tool2
    RegTools --> Tool3
    RegTools --> Tool4
    RegTools --> Tool5
    RegTools --> Tool6
    RegTools --> Tool7
    Tool1 --> HandleAudio
    Tool2 --> HandleSub
    Tool3 --> HandleSplit
    Tool4 --> HandleTxt2Img
    Tool5 --> HandleImg2Img
    Tool6 --> HandleChapter
    Tool7 --> HandleAIPrompt
```

**Sources:** [pkg/mcp/server.go:20-69](), [pkg/mcp/handler.go:32-132](), [pkg/mcp/handler.go:321-1211]()

### Handler Structure

The `Handler` struct [pkg/mcp/handler.go:24-29]() maintains references to:

- `server *mcp_server.MCPServer` - MCP protocol server instance
- `processor *workflow.Processor` - Workflow orchestration engine
- `logger *zap.Logger` - Structured logging
- `toolNames []string` - Registry of available tool names

Each tool handler follows a consistent pattern:
1. Extract and validate parameters from `mcp.CallToolRequest`
2. Create appropriate tool client (IndexTTS2, DrawThings, etc.)
3. Execute tool operation
4. Return `mcp.CallToolResult` with JSON-serialized response

---

## Tool Clients and External Service Integration

The system integrates with four external AI services through specialized client interfaces:

### Tool Client Architecture

```mermaid
graph TB
    subgraph "Handler Layer"
        Handler["pkg/mcp/handler.go<br/>Handler struct"]
    end
    
    subgraph "Tool Client Instantiation"
        ITSClient["indextts2.NewIndexTTS2Client<br/>pkg/tools/indextts2"]
        DTClient["drawthings.NewDrawThingsClient<br/>pkg/tools/drawthings"]
        ChapterGen["drawthings.NewChapterImageGenerator<br/>pkg/tools/drawthings"]
        AegisubGen["aegisub.NewAegisubGenerator<br/>pkg/tools/aegisub"]
        FileManager["file.NewFileManager<br/>pkg/tools/file"]
    end
    
    subgraph "External Services"
        IndexTTS2["IndexTTS2 Service<br/>localhost:7860<br/>Gradio API"]
        DrawThings["DrawThings API<br/>localhost:7861<br/>Stable Diffusion"]
        OllamaAPI["Ollama Service<br/>localhost:11434<br/>AI Inference"]
        AegisubScript["Aegisub Python Script<br/>subtitle_generation.py"]
    end
    
    Handler --> ITSClient
    Handler --> DTClient
    Handler --> ChapterGen
    Handler --> AegisubGen
    Handler --> FileManager
    
    ITSClient --> IndexTTS2
    DTClient --> DrawThings
    ChapterGen --> DrawThings
    ChapterGen --> OllamaAPI
    AegisubGen --> AegisubScript
```

**Sources:** [pkg/mcp/handler.go:188-225](), [pkg/mcp/handler.go:350-387](), [pkg/mcp/handler.go:480-537](), [pkg/mcp/handler.go:617-651](), [pkg/mcp/handler.go:713-752]()

### Tool Client Details

| Tool Client | Location | Purpose | External Endpoint |
|------------|----------|---------|-------------------|
| `IndexTTS2Client` | `pkg/tools/indextts2` | Text-to-speech with voice cloning | `http://localhost:7860` |
| `DrawThingsClient` | `pkg/tools/drawthings` | Image generation (txt2img, img2img) | `http://localhost:7861` |
| `ChapterImageGenerator` | `pkg/tools/drawthings` | Batch image generation from chapter text | Uses DrawThingsClient + Ollama |
| `AegisubGenerator` | `pkg/tools/aegisub` | Subtitle generation with timing | Python script via `exec.Command` |
| `FileManager` | `pkg/tools/file` | Chapter extraction and directory management | Local filesystem |

---

## Data Flow Through System Layers

The following diagram illustrates how data flows through the system during a complete workflow execution:

### End-to-End Data Flow

```mermaid
graph TB
    subgraph "Input Layer"
        NovelFile["Novel Text File<br/>input/小说名称/小说名称.txt"]
        RefAudio["Reference Audio<br/>assets/ref_audio/ref.m4a"]
    end
    
    subgraph "Chapter Processing"
        FileManager["file.FileManager<br/>ExtractChapterTxt()"]
        ChapterMap["ChapterMap<br/>map[int]string<br/>In-Memory Storage"]
    end
    
    subgraph "Parallel Generation"
        AudioGen["IndexTTS2Client<br/>GenerateTTSWithAudio()"]
        SubGen["AegisubGenerator<br/>GenerateSubtitleFromIndextts2Audio()"]
        ImgGen["ChapterImageGenerator<br/>GenerateImagesFromChapter()"]
        OllamaPrompt["OllamaClient<br/>AnalyzeScenesAndGeneratePrompts()"]
    end
    
    subgraph "Output Assembly"
        OutputFiles["Per-Chapter Output<br/>chapter_XX.wav<br/>chapter_XX.srt<br/>images/scene_XX.png"]
        JianyingGen["CapCut Generator<br/>剪映 Draft Files"]
    end
    
    NovelFile --> FileManager
    FileManager --> ChapterMap
    ChapterMap --> AudioGen
    ChapterMap --> ImgGen
    RefAudio --> AudioGen
    AudioGen --> SubGen
    ImgGen --> OllamaPrompt
    OllamaPrompt --> ImgGen
    AudioGen --> OutputFiles
    SubGen --> OutputFiles
    ImgGen --> OutputFiles
    OutputFiles --> JianyingGen
```

**Sources:** [pkg/tools/file](), [cmd/full_workflow/main.go:55-149]()

### Processing Stages

**Stage 1: Chapter Extraction** [pkg/tools/file]()
- `FileManager.ExtractChapterTxt()` parses novel file
- Identifies chapter markers: `第x章`, `第X章` (Arabic or Chinese numerals)
- Converts Chinese numerals (一 through 九十九) to integers
- Creates `ChapterMap` with zero-padded keys: `chapter_01` through `chapter_99`
- Establishes directory structure in `input/` and `output/`

**Stage 2: Audio Generation** [pkg/tools/indextts2]()
- `IndexTTS2Client.GenerateTTSWithAudio(refAudio, text, outputPath)`
- Uploads reference audio to Gradio API via multipart form
- Sends text content for TTS processing
- Streams WAV output to specified path
- Output: `chapter_XX.wav` files

**Stage 3: Subtitle Generation** [pkg/tools/aegisub]()
- `AegisubGenerator.GenerateSubtitleFromIndextts2Audio(audioFile, text, srtPath)`
- Invokes Python script with audio file and text content
- Generates synchronized SRT subtitles with timestamps
- Output: `chapter_XX.srt` files

**Stage 4: Image Generation** [pkg/tools/drawthings]()
- `ChapterImageGenerator.GenerateImagesFromChapter(text, outputDir, width, height, isSuspense)`
- Optionally calls `OllamaClient.AnalyzeScenesAndGeneratePrompts()` for AI-enhanced prompts
- Generates multiple scene images per chapter via DrawThings API
- Output: `images/scene_XX.png` files

**Stage 5: Project Assembly**
- Combines all generated assets
- Creates CapCut-compatible project structure
- Output: `chapter_XX.json` project definition files

---

## Component Interaction Patterns

### Request Handling Pattern

All MCP tool handlers follow this standard pattern:

1. **Parameter Extraction** [pkg/mcp/handler.go:322-333]()
   ```
   text, err := request.RequireString("text")
   referenceAudio, err := request.RequireString("reference_audio")
   outputFile := request.GetString("output_file", "")
   ```

2. **Validation and Directory Setup** [pkg/mcp/handler.go:343-347]()
   ```
   outputDir := filepath.Dir(outputFile)
   os.MkdirAll(outputDir, 0755)
   ```

3. **Client Instantiation** [pkg/mcp/handler.go:350]()
   ```
   client := indextts2.NewIndexTTS2Client(h.logger, "http://localhost:7860")
   ```

4. **Tool Execution** [pkg/mcp/handler.go:354]()
   ```
   err = client.GenerateTTSWithAudio(referenceAudio, text, outputFile)
   ```

5. **Response Serialization** [pkg/mcp/handler.go:368-386]()
   ```
   response := map[string]interface{}{
       "success": result.Success,
       "file": result.AudioPath,
       "engine": "indextts2",
   }
   responseJSON, _ := json.MarshalIndent(response, "", "  ")
   return mcp.NewToolResultText(string(responseJSON))
   ```

**Sources:** [pkg/mcp/handler.go:321-387](), [pkg/mcp/handler.go:453-537](), [pkg/mcp/handler.go:609-651]()

---

## Configuration and Dependency Management

### Configuration Loading

The system uses Viper for configuration management [main.go:62-88]():

```mermaid
graph LR
    subgraph "Config Discovery"
        WD["os.Getwd()<br/>Current Directory"]
        Exe["os.Executable()<br/>Executable Directory"]
    end
    
    subgraph "Viper Setup"
        SetFile["viper.SetConfigFile(configPath)"]
        ReadConfig["viper.ReadInConfig()"]
    end
    
    subgraph "Configuration Data"
        Services["Service Endpoints<br/>Ollama: 11434<br/>DrawThings: 7861<br/>IndexTTS2: 7860"]
        Paths["Directory Paths<br/>input/<br/>output/<br/>assets/"]
        Params["Generation Parameters<br/>Image dimensions<br/>Audio format"]
    end
    
    WD --> SetFile
    Exe --> SetFile
    SetFile --> ReadConfig
    ReadConfig --> Services
    ReadConfig --> Paths
    ReadConfig --> Params
```

**Sources:** [main.go:62-88]()

### Dependency Health Checks

The self-check system validates all external dependencies before workflow execution [main.go:118-158]():

| Check Function | Validation Method | Critical? |
|---------------|-------------------|-----------|
| `checkOllama()` [main.go:161-174]() | HTTP GET `http://localhost:11434/api/tags` | Yes |
| `checkDrawThings()` [main.go:177-183]() | `DrawThingsClient.APIAvailable` property | Yes |
| `checkIndexTTS2()` [main.go:186-199]() | HTTP GET `http://localhost:7860` | Yes |
| `checkAegisub()` [main.go:202-208]() | File existence check for Python script | Yes |
| `checkRefAudio()` [main.go:211-231]() | File existence and size validation (>1KB) | Yes |

All checks must pass before the system proceeds to workflow execution. Failure results in early termination with descriptive error messages.

**Sources:** [main.go:118-231](), [cmd/full_workflow/main.go:155-268]()

---

## Summary

The Novel Video Workflow system employs a layered architecture with clear separation of concerns:

- **Entry Points** handle application bootstrap and runtime mode selection
- **Core Processing** orchestrates workflow through MCP server and handler
- **Tool Clients** provide abstraction over external AI services
- **External Services** perform actual multimedia generation
- **Data Flow** progresses sequentially: split → audio → subtitles → images → assembly

This architecture enables flexible invocation through web UI, command-line batch processing, or AI agent integration via MCP protocol, while maintaining consistent workflow execution patterns across all entry points.

For detailed information on specific aspects of the architecture, refer to:
- Processing Pipeline: [3.1](#3.1)
- MCP Protocol Integration: [3.2](#3.2)
- Directory Structure and Data Flow: [3.3](#3.3)

---

