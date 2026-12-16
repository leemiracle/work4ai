<!-- source: DeepWiki mcp.deepwiki.com · repo AutoArk/EVA-OS · page 2 EVA OS Platform · fetched 2026-11-16 -->

# EVA OS Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-zh.md](README-zh.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the EVA OS Platform, the cloud-hosted backend infrastructure that powers real-time multimodal AI interactions. The platform consists of the EVA-flash AI model, LiveKit-based real-time communication infrastructure, and supporting services including TTS engines, digital avatars, and MCP tools. 

The platform operates as a cloud service accessible at `https://eva.autoarkai.com` (console) and `wss://rtc.autoarkai.com` (real-time communication). Developers configure Solutions through the console and integrate client devices using API Keys.

For details on the four-layer AIOS architecture, see [AIOS Architecture](#2.1). For implementation details of individual components, see [Core Components](#2.2). For real-time communication protocols, see [Real-Time Communication](#2.3). For authentication flows, see [Authentication & Solutions](#2.4).

---

## Platform Overview

The EVA OS Platform is a cloud-native multimodal AI service that provides real-time conversational capabilities to client devices. The platform architecture separates concerns into distinct layers:

- **Console Layer**: Web-based management interface for Solution configuration
- **Service API Layer**: REST endpoints for authentication and session management
- **Real-Time Layer**: LiveKit-based WebRTC infrastructure for bidirectional streaming
- **AI Processing Layer**: EVA-flash model with integrated subsystems (TTS, Avatar, MCP Tools)
- **Multi-Agent Layer**: Task orchestration and tool execution framework

### EVA OS Platform Architecture

```mermaid
graph TB
    subgraph Console["EVA Console (eva.autoarkai.com)"]
        WebUI["Web Management Interface"]
        SolutionMgr["Solution Configuration Manager"]
        APIKeyGen["API Key Generator"]
    end
    
    subgraph ServiceAPI["EVA Service API"]
        ChatRoomEndpoint["/api/solution/chat-room"]
        TokenIssuer["Room Token Issuer (JWT)"]
        SolutionLoader["Solution Loader"]
    end
    
    subgraph LiveKitInfra["LiveKit Infrastructure (rtc.autoarkai.com)"]
        WSServer["WebSocket Server"]
        WebRTCRouter["WebRTC Router"]
        StreamManager["Stream Manager"]
    end
    
    subgraph AICore["AI Processing Core"]
        EVAFlash["EVA-flash Model<br/>(Streaming Inference)"]
        ASR["Automatic Speech Recognition"]
        Vision["Vision Processing"]
        NLU["Natural Language Understanding"]
    end
    
    subgraph Subsystems["Integrated Subsystems"]
        TTSEngine["Multi-Voice TTS Engine<br/>(10+ voices)"]
        AvatarEngine["Digital Avatar Engine<br/>(Lip Sync)"]
        MCPTools["MCP Tools Suite<br/>(Weather, Search, Maps)"]
    end
    
    subgraph AgentLayer["Multi-Agent Framework"]
        AgentRouter["Agent Router"]
        TaskDecomp["Task Decomposition"]
        AgentPool["Agent Pool"]
    end
    
    WebUI --> SolutionMgr
    SolutionMgr --> APIKeyGen
    
    APIKeyGen -.->|"API Key"| ChatRoomEndpoint
    ChatRoomEndpoint --> TokenIssuer
    ChatRoomEndpoint --> SolutionLoader
    TokenIssuer -.->|"Room Token (JWT)"| WSServer
    
    WSServer --> WebRTCRouter
    WebRTCRouter --> StreamManager
    
    StreamManager <--> EVAFlash
    StreamManager --> ASR
    StreamManager --> Vision
    ASR --> NLU
    Vision --> NLU
    NLU --> EVAFlash
    
    EVAFlash --> TTSEngine
    EVAFlash --> AvatarEngine
    EVAFlash --> AgentRouter
    
    AgentRouter --> TaskDecomp
    TaskDecomp --> AgentPool
    AgentPool --> MCPTools
    
    TTSEngine --> StreamManager
    AvatarEngine --> StreamManager
    MCPTools --> EVAFlash
```

**Sources**: [README.md:1-181](), [README-zh.md:1-193]()

---

## Platform Services

The platform exposes services through two primary domains:

### EVA Console (`eva.autoarkai.com`)

The console provides web-based management for developers to configure Solutions, which are AI Agent configurations that define:

- **Voice Selection**: Choice from 10+ TTS voice options
- **System Prompts**: Custom instructions that shape AI behavior
- **Tool Integration**: Enabled MCP tools (weather, search, maps)
- **Agent Configuration**: Multi-agent workflow definitions

Each Solution is assigned a unique API Key used for programmatic access.

### EVA Service API

The service API provides REST endpoints for runtime operations:

| Endpoint | Method | Purpose | Authentication |
|----------|--------|---------|----------------|
| `/api/solution/chat-room` | POST | Creates chat room and issues Room Token | API Key (Bearer token) |

The API implements a two-tier authentication model:
1. **API Key**: Long-lived credential identifying the Solution
2. **Room Token**: Short-lived JWT granting WebSocket access to specific room

### LiveKit Real-Time Server (`rtc.autoarkai.com`)

The LiveKit server handles WebSocket connections and WebRTC stream routing:

```mermaid
graph LR
    Client["Client Device"]
    WSS["wss://rtc.autoarkai.com"]
    TokenValidator["Token Validator"]
    RoomManager["Room Manager"]
    MediaRouter["Media Router"]
    AIProcessor["AI Processor"]
    
    Client -->|"WebSocket + Room Token"| WSS
    WSS --> TokenValidator
    TokenValidator -->|"Valid"| RoomManager
    RoomManager --> MediaRouter
    MediaRouter <-->|"WebRTC Streams"| Client
    MediaRouter <-->|"Audio/Video"| AIProcessor
```

**Sources**: [README.md:104-125](), [README-zh.md:116-137]()

---

## EVA-flash Model

EVA-flash is the platform's core AI model optimized for hardware-friendly real-time inference:

### Key Characteristics

| Attribute | Specification |
|-----------|--------------|
| Response Latency | ~300ms (streaming inference) |
| Input Modalities | Audio, Video, Text |
| Output Modalities | Text, Audio (via TTS), Video (via Avatar) |
| Architecture | Streaming inference with incremental processing |
| Hardware Target | Mid-range and embedded devices |

### Processing Pipeline

```mermaid
graph TB
    subgraph Input["Multimodal Input Processing"]
        AudioIn["Audio Stream"]
        VideoIn["Video Stream"]
        TextIn["Text Input"]
    end
    
    subgraph InputProcessors["Input Processors"]
        ASRProc["ASR Processor"]
        VisionProc["Vision Processor"]
        TextProc["Text Processor"]
    end
    
    subgraph CoreModel["EVA-flash Core"]
        StreamInference["Streaming Inference Engine<br/>(~300ms latency)"]
        ContextMgr["Context Manager"]
        MemoryAccess["Memory Access Layer"]
    end
    
    subgraph OutputGen["Output Generation"]
        ResponseGen["Response Generator"]
        TTSInterface["TTS Interface"]
        AvatarInterface["Avatar Interface"]
        ToolInterface["Tool Execution Interface"]
    end
    
    subgraph Output["Multimodal Output"]
        TextOut["Text Response"]
        AudioOut["Audio Stream (TTS)"]
        VideoOut["Video Stream (Avatar)"]
        ToolOut["Tool Results"]
    end
    
    AudioIn --> ASRProc
    VideoIn --> VisionProc
    TextIn --> TextProc
    
    ASRProc --> StreamInference
    VisionProc --> StreamInference
    TextProc --> StreamInference
    
    StreamInference <--> ContextMgr
    StreamInference <--> MemoryAccess
    
    StreamInference --> ResponseGen
    ResponseGen --> TextOut
    ResponseGen --> TTSInterface
    ResponseGen --> AvatarInterface
    ResponseGen --> ToolInterface
    
    TTSInterface --> AudioOut
    AvatarInterface --> VideoOut
    ToolInterface --> ToolOut
```

The streaming inference architecture processes input incrementally, allowing for:
- **Barge-in Support**: Users can interrupt AI mid-response
- **Low Latency**: Partial responses begin before full processing completes
- **Full-Duplex Communication**: Simultaneous send and receive

**Sources**: [README.md:61-65](), [README-zh.md:73-77]()

---

## Integrated Subsystems

### Multi-Voice TTS Engine

The TTS subsystem provides voice synthesis with the following capabilities:

- **Voice Options**: 10+ humanlike voice profiles
- **Emotional Modulation**: Dynamic adjustment based on context
- **Voice Types**: Emotional voices, professional broadcast voices
- **Configuration**: Selectable per-Solution via console

The engine generates audio streams synchronized with EVA-flash's text output.

### Digital Avatar Engine

The avatar subsystem provides visual representation with:

- **Real-time Lip Sync**: Audio-synchronized mouth movements
- **Default Avatars**: Pre-configured avatar models
- **Custom Avatars**: User-generated models (roadmap)
- **Output Format**: Video stream via WebRTC

The engine processes TTS audio to generate corresponding visual animations.

### MCP Tools Suite

The Model Context Protocol (MCP) tools provide external capabilities:

| Tool Category | Examples | Purpose |
|--------------|----------|---------|
| Information Retrieval | Web Search | Access real-time web information |
| Environmental Data | Weather Forecast | Query weather conditions |
| Location Services | Smart Maps | Provide navigation and location data |

Tools are invoked by the EVA-flash model or Agent Router based on task requirements.

**Sources**: [README.md:18-22](), [README-zh.md:17-22]()

---

## Multi-Agent Collaboration Framework

The platform implements multi-agent task orchestration for complex reasoning:

### Agent System Architecture

```mermaid
graph TB
    UserRequest["User Request"]
    EVAFlash["EVA-flash Model"]
    
    subgraph AgentSystem["Multi-Agent System"]
        TaskAnalyzer["Task Analyzer"]
        AgentRouter["Agent Router"]
        
        subgraph Agents["Specialized Agents"]
            AgentA["Agent: Domain A"]
            AgentB["Agent: Domain B"]
            AgentC["Agent: Domain C"]
        end
        
        Coordinator["Result Coordinator"]
    end
    
    subgraph Tools["External Tools"]
        MCPWeather["MCP: Weather"]
        MCPSearch["MCP: Search"]
        MCPMaps["MCP: Maps"]
    end
    
    Response["Unified Response"]
    
    UserRequest --> EVAFlash
    EVAFlash --> TaskAnalyzer
    TaskAnalyzer -->|"Complex Task"| AgentRouter
    
    AgentRouter -->|"Subtask 1"| AgentA
    AgentRouter -->|"Subtask 2"| AgentB
    AgentRouter -->|"Subtask 3"| AgentC
    
    AgentA -->|"Use Tool"| MCPWeather
    AgentB -->|"Use Tool"| MCPSearch
    AgentC -->|"Use Tool"| MCPMaps
    
    AgentA --> Coordinator
    AgentB --> Coordinator
    AgentC --> Coordinator
    
    MCPWeather -.->|"Data"| AgentA
    MCPSearch -.->|"Data"| AgentB
    MCPMaps -.->|"Data"| AgentC
    
    Coordinator --> EVAFlash
    EVAFlash --> Response
```

### Task Decomposition Process

1. **Task Analysis**: EVA-flash analyzes request complexity
2. **Routing Decision**: Complex tasks trigger multi-agent workflow
3. **Subtask Assignment**: Router assigns subtasks to specialized agents
4. **Parallel Execution**: Agents execute independently, using MCP tools
5. **Result Aggregation**: Coordinator merges results
6. **Unified Response**: EVA-flash synthesizes final answer

Example use cases mentioned in documentation:
- **Poem Creation**: Literary analysis + creative writing agents
- **Story Generation**: Plot structuring + character development + dialogue agents

**Sources**: [README.md:20](), [README-zh.md:20]()

---

## Platform Deployment Model

The platform operates as a fully managed cloud service:

### Service Endpoints

| Service | Domain | Protocol | Purpose |
|---------|--------|----------|---------|
| Console | `eva.autoarkai.com` | HTTPS | Web management interface |
| Service API | `eva.autoarkai.com/api` | HTTPS/REST | Authentication and session creation |
| Real-Time Server | `rtc.autoarkai.com` | WSS/WebRTC | Bidirectional streaming |

### Authentication Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Console as "EVA Console"
    participant Client as "Client Application"
    participant API as "/api/solution/chat-room"
    participant LiveKit as "LiveKit Server"
    participant EVA as "EVA-flash + Subsystems"
    
    rect rgb(250, 250, 250)
        Note over Dev,Console: One-Time Setup
        Dev->>Console: "Create Solution"
        Dev->>Console: "Configure Voice, Prompts, Tools"
        Console-->>Dev: "API Key (long-lived)"
    end
    
    rect rgb(245, 245, 245)
        Note over Client,LiveKit: Per-Session Runtime
        Client->>API: "POST /api/solution/chat-room<br/>Authorization: Bearer {API_Key}"
        API->>API: "Validate API Key"
        API->>API: "Load Solution Config"
        API->>API: "Create Chat Room"
        API-->>Client: "{roomId, roomToken (JWT)}"
        
        Client->>LiveKit: "WebSocket Connect<br/>wss://rtc.autoarkai.com<br/>Token: {roomToken}"
        LiveKit->>LiveKit: "Validate Room Token"
        LiveKit-->>Client: "Connection Established"
        
        Client->>LiveKit: "Publish Audio/Video"
        LiveKit->>EVA: "Forward Streams"
        EVA->>EVA: "Process (ASR, Vision, Inference)"
        EVA->>LiveKit: "Generate Response (TTS, Avatar)"
        LiveKit->>Client: "Subscribe to AI Streams"
    end
```

### Security Model

The two-tier authentication provides:
- **Separation of Concerns**: Long-lived API Keys separate from short-lived Room Tokens
- **Least Privilege**: Room Tokens grant access only to specific chat room
- **Revocability**: Room Tokens expire automatically, limiting breach impact
- **Solution Isolation**: Each API Key scoped to single Solution configuration

**Sources**: [README.md:104-125](), [README-zh.md:116-137]()

---

## Platform Capabilities Summary

| Capability | Implementation | Performance Target |
|------------|----------------|-------------------|
| Response Latency | Streaming inference in EVA-flash | ~300ms |
| Voice Options | Multi-voice TTS engine | 10+ voices |
| Duplex Mode | WebRTC via LiveKit | Full-duplex (simultaneous bidirectional) |
| Barge-in | Real-time interruption handling | Immediate |
| Visual Output | Digital avatar with lip sync | Real-time video stream |
| Tool Access | MCP Tools Suite | Weather, Search, Maps |
| Complex Reasoning | Multi-agent collaboration | Task decomposition + parallel execution |
| Modalities | Input/Output processing | Audio, Video, Text |

---

## Platform Access Model

Developers interact with the platform through:

1. **Console Access**: Web UI for Solution management at `https://eva.autoarkai.com`
2. **API Access**: REST endpoint for room token generation
3. **WebSocket Access**: LiveKit connection for real-time streams

The platform is designed for device-agnostic access, supporting:
- Mobile applications (iOS, Android)
- Embedded systems (ESP32, RK, MCU) - in testing
- IoT devices
- Custom hardware integrations

All device types use the same authentication flow and receive the same platform capabilities configured in their Solution.

**Sources**: [README.md:1-181](), [README-zh.md:1-193]()

---

## Related Documentation

For implementation details of specific platform aspects:
- **AIOS Architecture**: Four-layer system design - see [AIOS Architecture](#2.1)
- **Component Details**: Individual subsystem specifications - see [Core Components](#2.2)  
- **Communication Protocols**: LiveKit and WebRTC implementation - see [Real-Time Communication](#2.3)
- **Integration Guide**: API Keys and Solution setup - see [Authentication & Solutions](#2.4)
- **Client Implementation**: Mobile SDK usage - see [EVA Mobile Client](#3)
- **Development Setup**: Getting started guide - see [Getting Started](#5.1)

---

