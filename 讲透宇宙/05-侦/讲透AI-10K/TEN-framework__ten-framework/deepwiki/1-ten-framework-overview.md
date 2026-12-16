<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-framework · page 1 TEN Framework Overview · fetched 2026-11-19 -->

# TEN Framework Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README-CN.md](docs/README-CN.md)
- [docs/README-ES.md](docs/README-ES.md)
- [docs/README-FR.md](docs/README-FR.md)
- [docs/README-IT.md](docs/README-IT.md)
- [docs/README-JP.md](docs/README-JP.md)
- [docs/README-KR.md](docs/README-KR.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to the TEN Framework, describing its purpose as a real-time multimodal conversational AI framework, its core architectural components, and its capabilities. For detailed information about specific topics, see:

- Architecture components and service details: [Architecture Components](#1.1)
- Complete ecosystem and related projects: [TEN Ecosystem](#1.2)
- Installation and setup instructions: [Getting Started](#2)
- Framework concepts and technical details: [Core Concepts](#3)
- Extension development: [Extension Development](#6)

**Sources:** [README.md:58-62]()

---

## What is TEN?

TEN is an open-source framework designed for building real-time multimodal conversational AI agents. The framework provides a graph-based architecture where extensions (representing different AI capabilities such as speech recognition, language models, text-to-speech, and custom tools) are connected together to form intelligent agents.

TEN supports multiple programming languages (C++, Python, Go, Node.js) and provides a standardized extension system that allows developers to compose AI capabilities from various vendors into cohesive agents without vendor lock-in.

**Key Characteristics:**

| Feature | Description |
|---------|-------------|
| **Real-time** | Low-latency message passing optimized for conversational AI |
| **Multimodal** | Supports audio frames, video frames, data messages, and commands |
| **Multi-language** | Extensions can be written in C++, Python, Go, or Node.js |
| **Graph-based** | Agents are defined as directed graphs connecting extensions |
| **Extensible** | Pluggable extension architecture for ASR, LLM, TTS, and tools |
| **Vendor-agnostic** | Works with multiple AI service providers |

**Sources:** [README.md:58-62](), [README.md:76-165]()

---

## Core Architecture

```mermaid
graph TB
    subgraph CoreFramework["TEN Framework Core"]
        TEN_RUNTIME["TEN Runtime<br/>(multi-language support)"]
        TMAN["tman<br/>(TEN Manager CLI)"]
        TGN["tgn<br/>(C++ build system)"]
        GRAPH_ENGINE["Graph Engine<br/>(message routing)"]
    end
    
    subgraph Development["Development Tools"]
        DESIGNER["TMAN Designer<br/>localhost:49483"]
        DEVCONTAINER["Development Container<br/>(ten_agent_dev)"]
    end
    
    subgraph Extensions["Extension System"]
        EXT_ASR["ASR Extensions<br/>(Deepgram, Azure, etc.)"]
        EXT_LLM["LLM Extensions<br/>(OpenAI, Gemini, etc.)"]
        EXT_TTS["TTS Extensions<br/>(ElevenLabs, Azure, etc.)"]
        EXT_TOOLS["Tool Extensions<br/>(WeatherAPI, etc.)"]
        EXT_COMM["Communication<br/>(Agora RTC, WebSocket)"]
    end
    
    subgraph AgentApps["Agent Applications"]
        FRONTEND["Frontend UI<br/>localhost:3000"]
        BACKEND["Backend Server<br/>port 8080"]
    end
    
    TEN_RUNTIME --> GRAPH_ENGINE
    TMAN --> TEN_RUNTIME
    TGN --> TEN_RUNTIME
    DESIGNER --> TMAN
    DESIGNER --> GRAPH_ENGINE
    DEVCONTAINER --> TMAN
    
    EXT_ASR --> TEN_RUNTIME
    EXT_LLM --> TEN_RUNTIME
    EXT_TTS --> TEN_RUNTIME
    EXT_TOOLS --> TEN_RUNTIME
    EXT_COMM --> TEN_RUNTIME
    
    GRAPH_ENGINE --> BACKEND
    BACKEND --> FRONTEND
```

**TEN Framework Core Architecture**

The TEN Framework consists of four primary components:

### TEN Runtime

The TEN Runtime is the execution engine that manages extension lifecycles and routes messages between extensions according to graph definitions. It provides language bindings for C++, Python, Go, and Node.js, allowing extensions to be written in any supported language while maintaining seamless interoperability.

**Key capabilities:**
- Multi-language extension hosting
- Message routing based on graph connections
- Extension lifecycle management (`on_init`, `on_start`, `on_stop`)
- Message type handling (audio frames, video frames, data, commands)

**Sources:** [README.md:60-62]()

### TEN Manager (tman)

`tman` is the command-line interface for package management and agent lifecycle operations. It handles:

- Package installation and dependency resolution
- Build orchestration across multiple languages
- Agent execution (`tman run`)
- Environment validation (`tman check env`)
- Designer service management (`tman designer`)

Common commands:
```bash
tman install      # Install dependencies
tman run          # Run the agent
tman build        # Build compiled components
tman check env    # Validate development environment
tman designer     # Start the TMAN Designer
```

**Sources:** [README.md:247-264]()

### TEN GN (tgn)

`tgn` is the build system for C++ components within TEN. It generates Ninja build files from `BUILD.gn` configuration files and manages compilation of native extensions and runtime components.

**Sources:** Based on high-level architecture diagrams

### Graph Engine

The Graph Engine validates, processes, and executes graph definitions. It:

- Parses graph configurations from `property.json`
- Validates node connections and message flows
- Flattens subgraphs and expands selectors
- Routes messages between extensions at runtime
- Manages cross-graph communication via proxy injection

**Sources:** Based on high-level architecture diagrams

---

## Service Architecture and Ports

```mermaid
graph LR
    subgraph Client["Client Browser"]
        UI["Web UI"]
    end
    
    subgraph LocalDev["Local Development<br/>(Docker Compose)"]
        FRONTEND["Frontend Service<br/>Next.js<br/>localhost:3000"]
        BACKEND["Backend Service<br/>TEN Agent<br/>port 8080"]
        DESIGNER["TMAN Designer<br/>Visual Editor<br/>localhost:49483"]
    end
    
    subgraph Runtime["TEN Runtime"]
        EXTENSIONS["Extension Graph<br/>(ASR → LLM → TTS)"]
        AGORA["Agora RTC<br/>(audio/video)"]
    end
    
    UI -->|HTTP/WS| FRONTEND
    FRONTEND -->|API proxy| BACKEND
    UI -->|Direct access| DESIGNER
    BACKEND --> EXTENSIONS
    EXTENSIONS --> AGORA
    AGORA -->|RTC| UI
```

**TEN Service Architecture**

| Service | Port | Purpose | Access |
|---------|------|---------|--------|
| **Frontend UI** | 3000 | Next.js-based web interface for interacting with agents | http://localhost:3000 |
| **Backend Server** | 8080 | TEN Agent runtime executing the extension graph | Internal/proxied from frontend |
| **TMAN Designer** | 49483 | Visual graph editor for configuring agent connections | http://localhost:49483 |

**Development Workflow:**

1. Configure agent graph visually in TMAN Designer (port 49483)
2. Designer updates `property.json` with graph definition
3. Backend server (port 8080) loads graph and initializes extensions
4. Frontend UI (port 3000) provides user interface
5. Agent processes real-time audio/video through extension pipeline

**Sources:** [README.md:256-263](), [README.md:272-275]()

---

## Extension Architecture

TEN uses a pluggable extension architecture where each extension implements a standardized interface for a specific capability type. Extensions are defined by `manifest.json` (API contract) and configured via `property.json` (runtime settings).

```mermaid
graph TB
    subgraph ExtensionDef["Extension Definition"]
        MANIFEST["manifest.json<br/>(API contract)"]
        PROPERTY["property.json<br/>(configuration)"]
        SOURCE["Source code<br/>(extension.py/go/cpp/ts)"]
    end
    
    subgraph BaseClasses["Extension Base Classes"]
        BASE_ASR["AsyncASRBaseExtension"]
        BASE_LLM["BaseLLM2Extension"]
        BASE_TTS["BaseTTS2Extension"]
        BASE_TOOL["AsyncLLMToolBaseExtension"]
        BASE_CUSTOM["Custom Extension"]
    end
    
    subgraph Implementations["Vendor Implementations"]
        ASR_IMPL["ASR:<br/>Deepgram, Azure,<br/>Soniox, Tencent,<br/>ByteDance, AWS"]
        LLM_IMPL["LLM:<br/>OpenAI, Grok,<br/>Gemini, Qwen,<br/>Coze, Dify"]
        TTS_IMPL["TTS:<br/>ElevenLabs, Azure,<br/>Minimax, Fish.audio,<br/>Cartesia"]
        TOOL_IMPL["Tools:<br/>WeatherAPI,<br/>Querit Search,<br/>Bing"]
        COMM_IMPL["Communication:<br/>Agora RTC,<br/>WebSocket, SIP"]
    end
    
    subgraph Runtime["TEN Runtime Integration"]
        GRAPH["Graph Definition<br/>(nodes + connections)"]
        RUNTIME_ENGINE["Message Router"]
    end
    
    MANIFEST --> BASE_ASR
    MANIFEST --> BASE_LLM
    MANIFEST --> BASE_TTS
    MANIFEST --> BASE_TOOL
    MANIFEST --> BASE_CUSTOM
    
    PROPERTY --> Runtime
    
    SOURCE --> ASR_IMPL
    SOURCE --> LLM_IMPL
    SOURCE --> TTS_IMPL
    SOURCE --> TOOL_IMPL
    SOURCE --> COMM_IMPL
    
    BASE_ASR --> ASR_IMPL
    BASE_LLM --> LLM_IMPL
    BASE_TTS --> TTS_IMPL
    BASE_TOOL --> TOOL_IMPL
    
    ASR_IMPL --> RUNTIME_ENGINE
    LLM_IMPL --> RUNTIME_ENGINE
    TTS_IMPL --> RUNTIME_ENGINE
    TOOL_IMPL --> RUNTIME_ENGINE
    COMM_IMPL --> RUNTIME_ENGINE
    
    GRAPH --> RUNTIME_ENGINE
```

**Extension Type Categories**

### Extension Categories

| Category | Purpose | Base Class | Example Implementations |
|----------|---------|------------|------------------------|
| **ASR** | Speech-to-text transcription | `AsyncASRBaseExtension` | Deepgram, Azure, Soniox, Tencent, ByteDance, AWS |
| **LLM** | Language model inference | `BaseLLM2Extension` | OpenAI, Grok, Gemini, Qwen, Coze, Dify |
| **TTS** | Text-to-speech synthesis | `BaseTTS2Extension` | ElevenLabs, Azure, Minimax, Fish.audio, Cartesia |
| **Tool** | External function/API calls for LLMs | `AsyncLLMToolBaseExtension` | WeatherAPI, Querit Search, Bing |
| **Communication** | Audio/video I/O and networking | Custom extension base | Agora RTC, WebSocket, SIP |

Extensions are installed from the TEN Cloud Store via `tman install` and are stored in the `ten_packages/` directory. Each extension includes:

- `manifest.json` - Defines extension type, version, dependencies, and API schema
- `property.json` - Default configuration and environment variable mappings
- Source code implementing the extension interface
- Tests for validation

**Sources:** [README.md:76-165]()

---

## Multi-Language Support

TEN provides native bindings for four programming languages, allowing developers to choose the best language for each extension:

```mermaid
graph TB
    subgraph Languages["Supported Languages"]
        RUST["Rust<br/>(core runtime & tman)"]
        CPP["C++<br/>(runtime & extensions)"]
        PYTHON["Python<br/>(extensions)"]
        GO["Go<br/>(extensions)"]
        NODE["Node.js/TypeScript<br/>(extensions & frontend)"]
    end
    
    subgraph BuildTools["Build Tools"]
        CARGO["cargo<br/>(Rust compiler)"]
        TGN_TOOL["tgn<br/>(C++ build system)"]
        PIP["pip/uv<br/>(Python packages)"]
        GO_BUILD["go build<br/>(Go compiler)"]
        NPM["npm/bun<br/>(Node packages)"]
    end
    
    subgraph Runtime["TEN Runtime"]
        LANG_BINDINGS["Language Bindings"]
        MESSAGE_BUS["Message Bus"]
    end
    
    RUST --> CARGO
    CPP --> TGN_TOOL
    PYTHON --> PIP
    GO --> GO_BUILD
    NODE --> NPM
    
    CARGO --> Runtime
    TGN_TOOL --> Runtime
    PIP --> Runtime
    GO_BUILD --> Runtime
    NPM --> Runtime
    
    Runtime --> LANG_BINDINGS
    LANG_BINDINGS --> MESSAGE_BUS
```

**Multi-Language Build System**

| Language | Purpose | Build Tool | Location |
|----------|---------|------------|----------|
| **Rust** | Core runtime and `tman` implementation | `cargo` | `core/src/ten_rust`, `core/src/ten_manager` |
| **C++** | TEN Runtime and native extensions | `tgn` (generates Ninja files) | `core/src/ten_runtime` |
| **Python** | Extensions with Python bindings | `pip`/`uv` | Extension directories |
| **Go** | Extensions with Go bindings | `go build` | Extension directories |
| **Node.js** | Extensions and frontend applications | `npm`/`bun` | Extension and agent directories |

The `tman` tool orchestrates builds across all languages through task definitions. When running `task build` or `task install`, `tman` invokes the appropriate build tool for each component.

**Language Interoperability:**

Extensions written in different languages communicate through the TEN Runtime's message bus. Messages (audio frames, data, commands) are serialized/deserialized automatically, allowing seamless interaction between, for example, a Python ASR extension, a Go LLM extension, and a Node.js tool extension.

**Sources:** Based on high-level architecture diagrams

---

## Agent Examples

TEN provides several pre-built agent examples demonstrating different capabilities:

| Agent Example | Description | Key Extensions |
|---------------|-------------|----------------|
| **voice-assistant** | Cascade architecture (STT → LLM → TTS) | Agora RTC, Deepgram ASR, OpenAI LLM, ElevenLabs TTS |
| **voice-assistant-realtime** | Speech-to-speech with multimodal LLM | Agora RTC, OpenAI Realtime (V2V) |
| **voice-assistant-with-vad** | Voice assistant with TEN VAD integration | TEN VAD, Deepgram, OpenAI, ElevenLabs |
| **voice-assistant-with-turn-detection** | Full-duplex with turn detection | TEN Turn Detection, Deepgram, OpenAI |
| **doodler** | Drawing agent from voice/text prompts | LLM, canvas rendering |
| **speaker-diarization** | Speaker identification and labeling | Speechmatics diarization |
| **transcription** | Audio-to-text transcription | ASR extension |
| **voice-assistant-sip-twilio** | Phone call integration via SIP | Twilio SIP, ASR, LLM, TTS |

Agent examples are located in `ai_agents/agents/examples/` and include:

- `property.json` - Graph configuration defining extension connections
- `.env.example` - Required environment variables (API keys)
- `Dockerfile` - Container build for deployment
- `frontend/` - Next.js web interface
- `Taskfile.yml` - Build and run commands

**Sources:** [README.md:76-165]()

---

## Configuration System

TEN agents are configured through two primary JSON files:

### manifest.json

Defines the extension's API contract:
- Extension type and version
- Dependencies on other extensions
- API schema (inputs, outputs, properties)
- Commands, data messages supported

### property.json

Defines the agent's runtime configuration:
- `ten.predefined_graphs` - Array of graph configurations
- Graph nodes and their extensions
- Connections between nodes
- Environment variable substitution (e.g., `${{ENV_VAR_NAME}}`)

Example graph configuration structure:
```json
{
  "ten": {
    "predefined_graphs": [{
      "name": "voice-assistant",
      "auto_start": true,
      "nodes": [
        {"type": "extension", "name": "agora_rtc"},
        {"type": "extension", "name": "deepgram_asr"},
        {"type": "extension", "name": "openai_llm"},
        {"type": "extension", "name": "elevenlabs_tts"}
      ],
      "connections": [
        {"src": "agora_rtc", "dst": "deepgram_asr"},
        {"src": "deepgram_asr", "dst": "openai_llm"},
        {"src": "openai_llm", "dst": "elevenlabs_tts"}
      ]
    }]
  }
}
```

**Sources:** Based on high-level architecture diagrams

---

## Deployment Options

TEN agents can be deployed in multiple configurations:

### Local Development (Docker Compose)

All services run locally in containers:
- Frontend: http://localhost:3000
- Backend: port 8080 (internal)
- TMAN Designer: http://localhost:49483

Command: `docker compose up -d` in `ai_agents/` directory

### Docker Release

Build a standalone Docker image:
```bash
cd ai_agents
docker build -f agents/examples/<example-name>/Dockerfile -t example-app .
docker run --rm -it --env-file .env -p 3000:3000 example-app
```

### Split Cloud Deployment

Separate frontend and backend deployment:
- **Backend**: Deploy to container platform (Fly.io, Render, ECS, Cloud Run)
  - Expose port 8080
  - Set environment variables for API keys
- **Frontend**: Deploy to Vercel or Netlify
  - Set `AGENT_SERVER_URL` to backend URL
  - Set `NEXT_PUBLIC_*` variables for browser
  - Configure CORS or proxy middleware

**Sources:** [README.md:313-359](), [README.md:341-354]()

---

## TEN Ecosystem Projects

```mermaid
graph TB
    subgraph Ecosystem["TEN Ecosystem"]
        FRAMEWORK["TEN Framework<br/>(Core runtime & tools)"]
        VAD["TEN VAD<br/>(Voice activity detection)"]
        TURN_DETECTION["TEN Turn Detection<br/>(Full-duplex dialogue)"]
        AGENT_EXAMPLES["TEN Agent Examples<br/>(Pre-built applications)"]
        PORTAL["TEN Portal<br/>(Documentation & blog)"]
    end
    
    subgraph ExternalServices["External AI Services"]
        ASR_SERVICES["ASR Providers<br/>(Deepgram, Azure, etc.)"]
        LLM_SERVICES["LLM Providers<br/>(OpenAI, Gemini, etc.)"]
        TTS_SERVICES["TTS Providers<br/>(ElevenLabs, Azure, etc.)"]
    end
    
    FRAMEWORK --> VAD
    FRAMEWORK --> TURN_DETECTION
    FRAMEWORK --> AGENT_EXAMPLES
    PORTAL --> FRAMEWORK
    
    AGENT_EXAMPLES --> ASR_SERVICES
    AGENT_EXAMPLES --> LLM_SERVICES
    AGENT_EXAMPLES --> TTS_SERVICES
```

**TEN Ecosystem Components**

| Project | Description | Repository |
|---------|-------------|------------|
| **TEN Framework** | Core framework with runtime, package manager, and build tools | `github.com/ten-framework/ten-framework` |
| **TEN VAD** | Low-latency, lightweight streaming voice activity detector | `github.com/ten-framework/ten-vad` |
| **TEN Turn Detection** | Full-duplex dialogue turn detection system | `github.com/ten-framework/ten-turn-detection` |
| **TEN Agent Examples** | Pre-built agent applications and templates | `ten-framework/tree/main/ai_agents/agents/examples` |
| **TEN Portal** | Official documentation site and blog | `github.com/ten-framework/portal` (https://theten.ai) |

**Sources:** [README.md:380-391]()

---

## Development Workflow

Typical development workflow for TEN agents:

1. **Setup Environment**
   - Start dev container: `docker compose up -d`
   - Enter container: `docker exec -it ten_agent_dev bash`
   - Validate environment: `tman check env`

2. **Configure Agent**
   - Edit `property.json` or use TMAN Designer (localhost:49483)
   - Set environment variables in `.env`
   - Define graph connections and extension properties

3. **Install Dependencies**
   - `task install` or `tman install`
   - Downloads extensions from TEN Cloud Store to `ten_packages/`

4. **Build Agent**
   - `task build` (required for compiled languages)
   - Invokes appropriate build tools (tgn, cargo, go build, npm)

5. **Run Agent**
   - `task run` or `tman run`
   - Backend starts on port 8080
   - Access frontend at localhost:3000

6. **Iterate**
   - Modify extensions or graph configuration
   - Rebuild if needed (`task build`)
   - Restart agent (`task run`)

**Sources:** [README.md:195-264]()

---

## Summary

TEN Framework provides a complete solution for building real-time multimodal conversational AI agents:

- **Multi-language support**: Write extensions in C++, Python, Go, or Node.js
- **Graph-based composition**: Connect extensions visually or via JSON configuration
- **Vendor-agnostic**: Swap AI providers without changing agent logic
- **Extensible architecture**: Plugin system for ASR, LLM, TTS, tools, and communication
- **Developer tools**: Visual designer, package manager, multi-language build system
- **Production-ready**: Docker deployment, split cloud architecture, monitoring

The framework emphasizes composability, allowing developers to build sophisticated AI agents by connecting specialized extensions rather than writing monolithic applications.

**Sources:** [README.md:58-74]()

---

