<!-- source: DeepWiki mcp.deepwiki.com · repo hulutech-web/novel-video-workflow · page 2 Getting Started · fetched 2026-11-12 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- go.mod
- main.go

</details>



This document guides users through the initial setup, configuration, and first execution of the Novel Video Workflow system. It covers prerequisite verification, service dependency setup, configuration file preparation, and running the system in various operational modes.

For detailed installation instructions and system requirements, see [Installation and Prerequisites](#2.1). For comprehensive configuration options, see [Configuration Guide](#2.2). For a complete walkthrough of converting a novel chapter to video, see [Quick Start Tutorial](#2.3).

---

## System Overview

The Novel Video Workflow system transforms novel text into multimedia video content through automated processing. Before running the system, you must verify that all external services are available and properly configured. The system performs automatic health checks on startup via the `runSelfCheck()` function.

The system supports three primary operational modes:

| Mode | Description | Entry Point |
|------|-------------|-------------|
| **MCP + Web (Default)** | Runs both MCP server and web interface simultaneously | [main.go:24-44]() |
| **MCP Only** | Runs MCP server for AI agent integration | [main.go:46-108]() |
| **Web Only** | Runs web server for browser-based operation | [main.go:110-115]() |

Sources: [main.go:1-375](), [README.md:106-174]()

---

## Prerequisites Checklist

Before starting the system, verify all dependencies are installed and operational:

### Required Services

```mermaid
graph TB
    subgraph "External Services"
        Ollama["Ollama<br/>Port: 11434<br/>checkOllama()"]
        DrawThings["DrawThings<br/>Port: 7861<br/>checkDrawThings()"]
        IndexTTS2["IndexTTS2<br/>Port: 7860<br/>checkIndexTTS2()"]
        Aegisub["Aegisub Python Script<br/>checkAegisub()"]
    end
    
    subgraph "Required Assets"
        RefAudio["Reference Audio Files<br/>./assets/ref_audio/<br/>checkRefAudio()"]
    end
    
    subgraph "Self-Check System"
        SelfCheck["runSelfCheck()<br/>[main.go:118-158]"]
    end
    
    SelfCheck --> Ollama
    SelfCheck --> DrawThings
    SelfCheck --> IndexTTS2
    SelfCheck --> Aegisub
    SelfCheck --> RefAudio
    
    Ollama -->|"✅ HTTP GET<br/>/api/tags"| ServiceOK["All Services Available"]
    DrawThings -->|"✅ API Check<br/>client.APIAvailable"| ServiceOK
    IndexTTS2 -->|"✅ HTTP GET<br/>localhost:7860"| ServiceOK
    Aegisub -->|"✅ File Exists<br/>gen.ScriptPath"| ServiceOK
    RefAudio -->|"✅ File Size > 1KB"| ServiceOK
```

**Service Check Implementation Details**

Sources: [main.go:118-231](), [README.md:116-139]()

### System Requirements

| Component | Requirement | Notes |
|-----------|-------------|-------|
| **Operating System** | macOS | Currently tested; other platforms may require adaptation |
| **Go Version** | 1.25+ | As specified in [go.mod:3]() |
| **Memory** | 16GB minimum, 32GB recommended | Required for concurrent AI service operations |
| **GPU** | Apple Silicon with Metal support | Required for DrawThings image generation |
| **Storage** | 100GB+ available | For input novels, generated assets, and model weights |

Sources: [README.md:108-115](), [go.mod:1-78]()

---

## Installation Flow

```mermaid
flowchart TD
    Start["Start Installation"] --> VerifyGo["Verify Go 1.25+<br/>go version"]
    VerifyGo --> CloneRepo["Clone Repository<br/>github.com/hulutech-web/<br/>novel-video-workflow"]
    CloneRepo --> InstallDeps["Install Go Dependencies<br/>go mod download"]
    
    InstallDeps --> InstallOllama["Install Ollama Service<br/>curl -fsSL ollama.ai/install.sh"]
    InstallOllama --> PullModel["Pull AI Model<br/>ollama pull qwen3:4b"]
    
    PullModel --> InstallDT["Install DrawThings<br/>from App Store<br/>Enable HTTP API on :7861"]
    
    InstallDT --> InstallTTS["Install IndexTTS2<br/>Follow project instructions<br/>Start on :7860"]
    
    InstallTTS --> PrepareConfig["Prepare config.yaml<br/>Set service endpoints<br/>Configure paths"]
    
    PrepareConfig --> CreateDirs["Create Directory Structure<br/>mkdir -p input/ output/<br/>assets/ref_audio/"]
    
    CreateDirs --> AddRefAudio["Add Reference Audio<br/>Copy ref.m4a to<br/>assets/ref_audio/"]
    
    AddRefAudio --> RunCheck["Run Self-Check<br/>go run main.go<br/>Verifies all services"]
    
    RunCheck --> CheckResult{"All Services<br/>Available?"}
    
    CheckResult -->|"Yes ✅"| Ready["System Ready<br/>Proceed to Usage"]
    CheckResult -->|"No ❌"| FixServices["Fix Unavailable Services<br/>Review error messages"]
    FixServices --> RunCheck
```

**Installation Verification Process**

The self-check system validates service availability before allowing system startup. Each service check has a 5-second timeout and specific validation criteria:

1. **Ollama Check** - [main.go:161-174]() - Verifies API endpoint `/api/tags` returns HTTP 200
2. **DrawThings Check** - [main.go:177-183]() - Instantiates `drawthings.NewDrawThingsClient()` and checks `APIAvailable` flag
3. **IndexTTS2 Check** - [main.go:186-199]() - Verifies HTTP 200 response from `http://localhost:7860`
4. **Aegisub Check** - [main.go:202-208]() - Verifies `gen.ScriptPath` file exists on filesystem
5. **Reference Audio Check** - [main.go:211-231]() - Verifies at least one reference audio file exists with size > 1KB

Sources: [main.go:118-231](), [README.md:116-170]()

---

## Configuration Preparation

The system requires a `config.yaml` file in the working directory or executable directory. The configuration loading logic searches in this order:

```mermaid
flowchart LR
    Start["Application Startup"] --> GetWD["os.Getwd()<br/>Get Working Directory"]
    GetWD --> CheckWD{"config.yaml<br/>exists in WD?"}
    CheckWD -->|"Yes"| LoadConfig["viper.SetConfigFile()<br/>Load Configuration"]
    CheckWD -->|"No"| GetExe["os.Executable()<br/>Get Executable Path"]
    GetExe --> CheckExe{"config.yaml<br/>exists in Exe Dir?"}
    CheckExe -->|"Yes"| LoadConfig
    CheckExe -->|"No"| Fatal["logger.Fatal()<br/>Cannot find config"]
    LoadConfig --> Validate["viper.ReadInConfig()<br/>Parse YAML"]
    Validate --> Success["Configuration Loaded<br/>Proceed to Service Creation"]
```

**Configuration File Structure**

The `config.yaml` file must include:

- **Service Endpoints**: URLs for Ollama (`:11434`), DrawThings (`:7861`), IndexTTS2 (`:7860`)
- **Path Settings**: Input directory (`input/`), output directory (`output/`), asset paths
- **Generation Parameters**: Image dimensions, audio quality, subtitle timing
- **Workflow Settings**: Concurrent task limits, temporary file locations

For detailed configuration options, see [Configuration Guide](#2.2).

Sources: [main.go:62-88](), [main.go:241-268](), [README.md:252-260]()

---

## Directory Structure Setup

Before running the system, create the required directory structure:

```
novel-video-workflow/
├── config.yaml                      # Main configuration file
├── input/                           # Novel input directory
│   └── 小说名称/                    # Novel project folder
│       └── 小说名称.txt             # Novel text file
├── output/                          # Generated assets directory
│   └── 小说名称/                    # Output per novel
│       ├── chapter_01/              # Per-chapter assets
│       ├── chapter_02/
│       └── ...
├── assets/
│   └── ref_audio/                   # Reference audio for TTS
│       ├── ref.m4a                  # Primary reference
│       └── 音色.m4a                 # Alternative reference
└── main.go                          # Application entry point
```

**Directory Preparation Commands**

```bash
# Create input directory structure
mkdir -p input/小说名称

# Create output directory
mkdir -p output

# Create assets directory for reference audio
mkdir -p assets/ref_audio

# Copy your novel file (example)
cp /path/to/your/novel.txt input/小说名称/小说名称.txt

# Copy reference audio file (example)
cp /path/to/voice/reference.m4a assets/ref_audio/ref.m4a
```

The reference audio file is used by IndexTTS2 for voice cloning. The `checkRefAudio()` function searches for either `ref.m4a` or `音色.m4a` in the `assets/ref_audio/` directory and validates that the file size exceeds 1KB to ensure it's not empty.

Sources: [main.go:211-231](), [README.md:142-154](), [README.md:209-235]()

---

## Starting the System

### Default Mode: MCP + Web Server

The default startup mode runs both the MCP server and web server concurrently in background goroutines:

```bash
go run main.go
```

This executes:
- [main.go:28]() - Launches `runMCPModeBackground()` in goroutine
- [main.go:31]() - Launches `runWebModeBackground()` in goroutine
- [main.go:39-41]() - Blocks on signal channel until SIGINT/SIGTERM

**Startup Sequence**

```mermaid
sequenceDiagram
    participant Main as main()
    participant MCP as runMCPModeBackground()
    participant Web as runWebModeBackground()
    participant SelfCheck as runSelfCheck()
    participant Logger as zap.Logger
    participant Viper as viper.ReadInConfig()
    participant Server as mcp.NewServer()
    
    Main->>MCP: go runMCPModeBackground()
    Main->>Web: go runWebModeBackground()
    Main->>Main: Wait for SIGINT/SIGTERM
    
    MCP->>SelfCheck: Check Service Availability
    SelfCheck-->>MCP: Return Unavailable Services
    
    alt Services Unavailable
        MCP->>MCP: Print Warning & Return
    else Services Available
        MCP->>Logger: zap.NewProduction()
        MCP->>Viper: Load config.yaml
        Viper-->>MCP: Configuration Loaded
        MCP->>Server: workflow.NewProcessor()
        MCP->>Server: mcp.NewServer(processor)
        Server-->>MCP: Server Instance
        MCP->>Server: mcpServer.Start(ctx)
    end
    
    Web->>Web: web_server.StartServer()
```

**Console Output on Successful Startup**

```
启动小说视频工作流系统...
启动 MCP 服务器模式...
正在检查服务可用性...
  📋 检查Ollama... ✅
  📋 检查DrawThings... ✅
  📋 检查IndexTTS2... ✅
  📋 检查Aegisub脚本... ✅
  📋 检查参考音频文件... ✅
✅ 所有服务均正常
启动 Web 服务器模式...
MCP 服务器和 Web 服务器正在后台运行...
- MCP 服务器: 供 AI 代理和其他客户端调用
- Web 服务器: http://localhost:8080 供用户界面操作
按 Ctrl+C 停止服务
```

Sources: [main.go:24-44](), [main.go:46-108](), [main.go:110-115]()

---

## Operational Modes

### Mode Comparison Table

| Aspect | MCP + Web (Default) | MCP Only | Web Only |
|--------|---------------------|----------|----------|
| **Command** | `go run main.go` | `go run main.go mcp` | `go run main.go web` |
| **MCP Server** | ✅ Running | ✅ Running | ❌ Not Running |
| **Web Interface** | ✅ Running on :8080 | ❌ Not Running | ✅ Running on :8080 |
| **AI Agent Access** | ✅ Available | ✅ Available | ❌ Not Available |
| **Browser Access** | ✅ Available | ❌ Not Available | ✅ Available |
| **Use Case** | General purpose operation | AI agent integration only | Manual operation only |

### MCP-Only Mode

Runs the MCP server for AI agent integration without the web interface:

```bash
go run main.go mcp
```

Alternative STDIO mode for direct MCP protocol communication:

```bash
MCP_STDIO_MODE=true go run main.go
```

The MCP server exposes seven registered tools for AI agent invocation:
- `generate_indextts2_audio`
- `generate_subtitles_from_indextts2`
- `file_split_novel_into_chapters`
- `generate_image_from_text`
- `generate_image_from_image`
- `generate_images_from_chapter`
- `generate_images_from_chapter_with_ai_prompt`

For detailed MCP integration, see [MCP Protocol Integration](#3.2) and [AI Agent Integration](#4.3).

Sources: [main.go:234-301](), [README.md:185-195](), [README.md:237-250]()

### Web-Only Mode

Runs only the web server on `localhost:8080`:

```bash
go run main.go web
```

The web server provides:
- File upload interface for novel text files
- Tool execution controls with real-time progress monitoring
- WebSocket-based broadcast service for live updates
- Output file management and download capabilities

For web interface details, see [Web Interface Guide](#4.1).

Sources: [main.go:303-316](), [README.md:177-184]()

---

## First Run Verification

After starting the system, verify proper operation:

### 1. Check Service Health

The system automatically runs health checks on startup. If any service fails, you will see output like:

```
⚠️  以下服务不可用: ["DrawThings", "IndexTTS2"]
请确保相应服务已启动后再运行工作流。
```

Each failed service requires manual intervention:

| Failed Service | Resolution Steps |
|----------------|------------------|
| **Ollama** | 1. Run `ollama serve` in terminal<br/>2. Verify with `curl http://localhost:11434/api/tags` |
| **DrawThings** | 1. Launch DrawThings app<br/>2. Enable HTTP API in preferences<br/>3. Verify port 7861 is listening |
| **IndexTTS2** | 1. Start IndexTTS2 service<br/>2. Verify with `curl http://localhost:7860` |
| **Aegisub** | 1. Verify Python script exists at expected path<br/>2. Check file permissions |
| **RefAudio** | 1. Copy valid audio file to `assets/ref_audio/`<br/>2. Ensure file size > 1KB |

Sources: [main.go:118-158](), [README.md:294-301]()

### 2. Access Web Interface

Open browser and navigate to `http://localhost:8080`. You should see the web control panel interface.

### 3. Test Basic Workflow

Upload a small novel text file (single chapter) and execute the chapter splitting tool to verify basic functionality. For a complete tutorial, see [Quick Start Tutorial](#2.3).

Sources: [README.md:171-184]()

---

## Troubleshooting Startup Issues

### Configuration File Not Found

**Error Message:**
```
读取配置文件失败 {"configPath": "/path/to/config.yaml", "error": "..."}
```

**Resolution:**
1. Verify `config.yaml` exists in current working directory or executable directory
2. Check file permissions (must be readable)
3. Review configuration loading logic at [main.go:62-88]()

### Service Connection Timeout

**Error Message:**
```
❌ 检查Ollama... (Get "http://localhost:11434/api/tags": dial tcp [::1]:11434: connect: connection refused)
```

**Resolution:**
1. Verify service is running: `ps aux | grep ollama`
2. Check port availability: `lsof -i :11434`
3. Review service-specific documentation
4. Increase timeout in check function if network is slow

### Port Already in Use

**Error Message:**
```
listen tcp :8080: bind: address already in use
```

**Resolution:**
1. Identify process using port: `lsof -i :8080`
2. Terminate conflicting process or change port in configuration
3. Restart system

For comprehensive troubleshooting, see [Troubleshooting](#9) and [Service Health Checks](#9.1).

Sources: [main.go:118-231]()

---

## Next Steps

Once the system is running successfully:

1. **Configure Generation Parameters** - Review [Configuration Guide](#2.2) for detailed parameter tuning
2. **Run First Conversion** - Follow [Quick Start Tutorial](#2.3) for complete walkthrough
3. **Understand Architecture** - Read [System Architecture](#3) to understand component interactions
4. **Explore User Interfaces** - Review [User Interfaces](#4) for different interaction modes
5. **Learn Tool Capabilities** - See [Core Components](#5) for detailed tool documentation

Sources: [README.md:1-375](), [main.go:1-375]()

---

