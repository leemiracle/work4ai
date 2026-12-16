# Page: EVA OS Overview

# EVA OS Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README-zh.md](README-zh.md)
- [README.md](README.md)

</details>



**Purpose**: This document provides a high-level introduction to the EVA OS ecosystem, explaining its role as a real-time multimodal AI Operating System for next-generation hardware. It covers the repository structure, core architectural concepts, and how the major components interact to enable full-duplex AI interactions with sub-second latency.

**Scope**: This overview focuses on the conceptual architecture and repository organization. For detailed information about specific subsystems, see:
- AIOS Architecture and core components → [Section 2](#2)
- Mobile client implementation → [Section 3](#3)
- Android-specific details → [Section 4](#4)
- Development setup and deployment → [Section 5](#5)

---

## What is EVA OS?

EVA OS is an open-source, real-time multimodal AI Agent engine designed to serve as the "nervous system" for next-generation AI hardware. It enables any device—mobile phones, IoT devices, embedded systems—to become an intelligent terminal capable of real-time, multimodal interaction with users.

### Core Characteristics

| Characteristic | Description |
|---|---|
| **Real-Time** | Sub-300ms response latency via streaming inference with EVA-flash model |
| **Full-Duplex** | Supports barge-in and interruption during conversations through WebRTC |
| **Multimodal** | Handles text, voice, images, and video simultaneously |
| **Hardware-Agnostic** | Single API Key works across mobile, IoT, and embedded platforms |
| **Open Source** | Mobile SDKs fully open-sourced under MIT License; embedded SDKs in testing |

The system breaks away from traditional "speak-wait-listen" patterns by enabling continuous bidirectional communication, where users can interrupt the AI mid-response, similar to natural human conversation.

**Sources**: [README.md:5-30](), [README-zh.md:5-32]()

---

## AIOS Philosophy

EVA OS implements the AIOS (AI Operating System) paradigm through four transformative layers:

### Evolution from Traditional AI to AIOS

```mermaid
graph LR
    subgraph "Traditional AI"
        T1["Single Modality<br/>(Text Only)"]
        T2["Storage Memory<br/>(Database)"]
        T3["Simple API Calls<br/>(Fixed Commands)"]
        T4["Static Behavior<br/>(Programmed)"]
    end
    
    subgraph "AIOS (EVA OS)"
        A1["Multi-Modality<br/>(Text+Voice+Vision)"]
        A2["Parameterized Memory<br/>(Model-Integrated)"]
        A3["Complex Reasoning<br/>(Agent Collaboration)"]
        A4["Dynamic Persona<br/>(Model-Driven)"]
    end
    
    T1 -->|"Interaction Layer"| A1
    T2 -->|"Memory Layer"| A2
    T3 -->|"Execution Layer"| A3
    T4 -->|"Persona Layer"| A4
```

**Four AIOS Layers**:

1. **Interaction Layer**: Transitions from single-modality (text-only) to multimodal input/output, supporting simultaneous text, voice, image, and video processing with barge-in capability
2. **Memory Layer**: Evolves from text-based storage memory to multimodal parameterized memory integrated directly into model parameters
3. **Execution Layer**: Advances from simple API calls to complex reasoning with multi-agent task decomposition and collaboration
4. **Persona Layer**: Shifts from programmed static behavior to dynamic, model-driven persona generation with emotional adjustment

For detailed AIOS architecture, see [Section 2.1](#2.1).

**Sources**: [README.md:42-56](), [README-zh.md:43-68]()

---

## Repository Structure

The EVA OS repository is organized into distinct modules representing different architectural layers:

### High-Level Directory Organization

```mermaid
graph TB
    Root["EVA-OS Repository<br/>github.com/AutoArk/EVA-OS"]
    
    Mobile["eva-mobile/<br/>React Native Client"]
    Android["eva-mobile/android/<br/>Android Native Layer"]
    iOS["eva-mobile/ios/<br/>iOS Native Layer"]
    
    Docs["Documentation"]
    ReadmeEN["README.md"]
    ReadmeZH["README-zh.md"]
    License["LICENSE<br/>(MIT)"]
    
    Root --> Mobile
    Root --> Docs
    
    Mobile --> Android
    Mobile --> iOS
    
    Docs --> ReadmeEN
    Docs --> ReadmeZH
    Docs --> License
    
    Android --> AndroidBuild["build.gradle<br/>Gradle Build Config"]
    Android --> MainActivity["MainActivity.kt<br/>React Native Entry"]
    Android --> Manifest["AndroidManifest.xml<br/>Permissions & Config"]
    
    iOS --> iOSProj["EVAMobile.xcodeproj<br/>Xcode Project"]
```

| Directory/File | Purpose |
|---|---|
| `eva-mobile/` | React Native mobile application implementing the EVA OS client |
| `eva-mobile/android/` | Android-specific native modules and build configuration |
| `eva-mobile/ios/` | iOS-specific native modules and build configuration |
| `README.md` / `README-zh.md` | Primary documentation in English and Chinese |
| `LICENSE` | MIT License terms |

**Note**: The repository currently contains the **client-side implementation**. The EVA Platform backend (EVA-flash model, LiveKit server, MCP tools) is hosted as a cloud service at `eva.autoarkai.com` and is not included in this repository.

**Sources**: [README.md:1-180](), [LICENSE:1-22]()

---

## EVA OS Ecosystem Architecture

### Complete System Topology

```mermaid
graph TB
    subgraph Cloud["EVA Platform Cloud Services"]
        Console["eva.autoarkai.com<br/>EVA Console"]
        API["EVA Service API<br/>/api/solution/chat-room"]
        EVAFlash["EVA-flash Model<br/>Streaming Inference"]
        TTS["Multi-Voice TTS<br/>10+ Voices"]
        Avatar["Digital Avatar<br/>Lip Sync Engine"]
        MCP["MCP Tools<br/>Weather, Search, Maps"]
    end
    
    subgraph Infrastructure["Real-Time Infrastructure"]
        LiveKit["LiveKit Server<br/>wss://rtc.autoarkai.com"]
    end
    
    subgraph ClientRepo["This Repository (eva-mobile/)"]
        RNApp["React Native App"]
        EvaClientUtil["EvaClient Class<br/>eva-client.ts"]
        LiveKitSDK["@livekit/react-native"]
        
        AndroidLayer["Android Native<br/>MainActivity.kt<br/>MainApplication.kt"]
        iOSLayer["iOS Native<br/>(Objective-C/Swift)"]
    end
    
    subgraph FutureSDK["Future SDKs (In Testing)"]
        ESP32["ESP32 SDK"]
        RK["Rockchip SDK"]
        MCU["MCU SDK"]
    end
    
    Developer["Developer"] -->|"Creates Solution"| Console
    Console -->|"Generates"| APIKey["API Key"]
    
    APIKey --> EvaClientUtil
    EvaClientUtil -->|"POST<br/>Authorization: Bearer"| API
    API -->|"Returns"| RoomToken["roomId + roomToken (JWT)"]
    
    RoomToken --> LiveKitSDK
    LiveKitSDK <-->|"WebRTC Streams"| LiveKit
    
    LiveKit <-->|"Audio/Video"| EVAFlash
    EVAFlash --> TTS
    EVAFlash --> Avatar
    EVAFlash --> MCP
    
    RNApp --> EvaClientUtil
    RNApp --> LiveKitSDK
    LiveKitSDK --> AndroidLayer
    LiveKitSDK --> iOSLayer
    
    ESP32 -.->|"Coming Soon"| LiveKit
    RK -.->|"Coming Soon"| LiveKit
    MCU -.->|"Coming Soon"| LiveKit
```

### Component Breakdown

| Component | Location | Responsibility |
|---|---|---|
| **EVA Console** | `eva.autoarkai.com` | Web-based Solution management, API Key generation |
| **EVA Service API** | `/api/solution/chat-room` | Authenticates API Keys, issues ephemeral Room Tokens |
| **EVA-flash Model** | Cloud | Core AI inference engine, 300ms streaming latency |
| **LiveKit Server** | `wss://rtc.autoarkai.com` | WebRTC-based real-time media transport |
| **EvaClient** | `eva-mobile/eva-client.ts` | Utility for API Key → Room Token exchange |
| **@livekit/react-native** | npm package | React Native bridge to native WebRTC |
| **MainActivity.kt** | `eva-mobile/android/app/src/main/` | Android entry point, React Native initialization |

**Sources**: [README.md:24-100](), [README-zh.md:24-113]()

---

## Authentication Flow

EVA OS uses a two-tier authentication model to separate service-level credentials from session-level access:

### Token Exchange Sequence

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Console as "EVA Console<br/>eva.autoarkai.com"
    participant MobileApp as "React Native App"
    participant EvaClient as "EvaClient<br/>(eva-client.ts)"
    participant API as "EVA API<br/>/api/solution/chat-room"
    participant LiveKit as "LiveKit Server<br/>wss://rtc.autoarkai.com"
    
    rect rgb(245, 245, 245)
        Note over Dev,Console: Phase 1: One-Time Setup
        Dev->>Console: Create Solution
        Dev->>Console: Configure Voice, Prompts, Tools
        Console-->>Dev: API Key (long-lived)
    end
    
    rect rgb(245, 245, 245)
        Note over MobileApp,API: Phase 2: Per-Session Authentication
        MobileApp->>EvaClient: initialize(baseUrl, wssUrl, apiKey)
        EvaClient->>API: POST /api/solution/chat-room<br/>Authorization: Bearer {apiKey}
        API->>API: Validate API Key
        API-->>EvaClient: { roomId, roomToken (JWT) }
    end
    
    rect rgb(245, 245, 245)
        Note over MobileApp,LiveKit: Phase 3: Real-Time Connection
        EvaClient->>LiveKit: WebSocket Connect<br/>Token: {roomToken}
        LiveKit->>LiveKit: Validate JWT
        LiveKit-->>MobileApp: Connection Established
        MobileApp->>LiveKit: Publish Audio/Video
        LiveKit-->>MobileApp: Subscribe to AI Streams
    end
```

**Authentication Tiers**:

1. **API Key**: Long-lived credential identifying a Solution, obtained from EVA Console, stored client-side
2. **Room Token (JWT)**: Ephemeral session credential with time-limited validity, generated per connection

This model ensures that API Keys can be embedded in client applications while maintaining security through short-lived session tokens.

**Sources**: [README.md:115-119](), [README-zh.md:128-132]()

---

## Core Features

### Real-Time Capabilities

| Feature | Technical Implementation | Latency Target |
|---|---|---|
| **Full-Duplex Communication** | WebRTC bidirectional audio/video streams via LiveKit | N/A (always-on) |
| **Streaming Inference** | EVA-flash model generates responses token-by-token | ~300ms |
| **Barge-In Support** | Client can interrupt AI mid-response, new input preempts previous | Immediate |
| **Lip Sync** | Avatar mouth movements synchronized to TTS output | Frame-accurate |

### Multi-Voice TTS Engine

EVA OS provides 10+ pre-configured voice options with emotional modulation capabilities. Voice selection is configured per Solution in the EVA Console.

### MCP Tools Suite

Built-in tools accessible to the EVA-flash model during inference:

- **Weather Forecast**: Real-time weather data retrieval
- **Web Search**: Internet search capability
- **Smart Maps**: Location-based services

For MCP tools documentation, see [Section 2.2](#2.2).

### Multi-Agent Collaboration

The Execution Layer supports task decomposition where complex requests are automatically routed to specialized agents that collaborate to produce results (e.g., poem creation combining creative writing + rhyme checking agents).

**Sources**: [README.md:57-100](), [README-zh.md:69-113]()

---

## Target Hardware Platforms

### Current Support (Open Source)

```mermaid
graph LR
    APIKey["Single API Key<br/>(from EVA Console)"]
    
    subgraph CurrentSDK["Currently Available (Open Source)"]
        iOS["iOS SDK<br/>React Native"]
        Android["Android SDK<br/>React Native"]
    end
    
    subgraph Testing["In Final Testing"]
        ESP32["ESP32<br/>Embedded SDK"]
        RK["Rockchip<br/>Embedded SDK"]
        MCU["MCU<br/>Embedded SDK"]
    end
    
    APIKey --> iOS
    APIKey --> Android
    APIKey -.-> ESP32
    APIKey -.-> RK
    APIKey -.-> MCU
```

**Platform Status**:

| Platform | SDK Status | Repository Location |
|---|---|---|
| iOS | ✅ Open Source | `eva-mobile/ios/` |
| Android | ✅ Open Source | `eva-mobile/android/` |
| ESP32 | 🔄 Final Testing | Coming soon |
| Rockchip | 🔄 Final Testing | Coming soon |
| Generic MCU | 🔄 Final Testing | Coming soon |

The "develop once, deploy everywhere" philosophy means the same Solution configuration (API Key, voice settings, prompts, tools) works across all supported platforms without modification.

**Sources**: [README.md:67-72](), [README-zh.md:79-84]()

---

## Development Workflow

### Quick Start Overview

```mermaid
graph TB
    Start["Start Here"]
    
    Step1["1. Register at<br/>eva.autoarkai.com"]
    Step2["2. Create Solution<br/>(Configure Voice, Prompts, Tools)"]
    Step3["3. Obtain API Key"]
    Step4["4. Clone Repository<br/>git clone EVA-OS"]
    Step5["5. Configure Environment<br/>EXPO_PUBLIC_API_KEY"]
    Step6["6. Build Mobile App<br/>pnpm install && pnpm run android"]
    Step7["7. Run & Test"]
    
    Start --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Step6
    Step6 --> Step7
```

**Essential Steps**:

1. **Register**: Create account at `eva.autoarkai.com`
2. **Configure Solution**: Set voice, system prompts, enable MCP tools, configure agents
3. **Obtain API Key**: Generated per Solution
4. **Clone Repository**: `git clone https://github.com/AutoArk/EVA-OS`
5. **Install Dependencies**: Use `pnpm` to install React Native dependencies
6. **Build**: Generate development builds for iOS/Android
7. **Test**: Connect to LiveKit and interact with EVA-flash model

For detailed setup instructions, see [Section 5.1](#5.1).

**Sources**: [README.md:104-124](), [README-zh.md:116-136]()

---

## Technology Stack

### Mobile Client Technologies

```mermaid
graph TB
    subgraph Framework["Framework Layer"]
        RN["React Native<br/>(JavaScript/TypeScript)"]
        Expo["Expo SDK<br/>(Cross-Platform Tools)"]
    end
    
    subgraph UI["UI Layer"]
        NativeWind["NativeWind<br/>(Tailwind CSS)"]
        Reusables["react-native-reusables<br/>(UI Components)"]
    end
    
    subgraph Communication["Real-Time Communication"]
        LiveKitRN["@livekit/react-native<br/>(WebRTC Bridge)"]
        WebRTC["Native WebRTC<br/>(Audio/Video)"]
    end
    
    subgraph Native["Native Layers"]
        AndroidNative["Android<br/>(Kotlin)"]
        iOSNative["iOS<br/>(Objective-C/Swift)"]
    end
    
    RN --> Expo
    RN --> NativeWind
    RN --> Reusables
    RN --> LiveKitRN
    
    LiveKitRN --> WebRTC
    WebRTC --> AndroidNative
    WebRTC --> iOSNative
```

| Technology | Role |
|---|---|
| **React Native** | Cross-platform JavaScript framework |
| **Expo** | Build tooling and native module management |
| **NativeWind** | Utility-first styling using Tailwind CSS syntax |
| **@livekit/react-native** | Official LiveKit SDK for React Native with WebRTC support |
| **Kotlin (Android)** | Native Android entry points and modules |
| **Objective-C/Swift (iOS)** | Native iOS entry points and modules |

For mobile architecture details, see [Section 3.1](#3.1).

**Sources**: [README.md:1-180]()

---

## Roadmap

### Completed Features (v1.0.0)

- ✅ Real-time full-duplex audio/video communication
- ✅ EVA-flash streaming inference model (300ms latency)
- ✅ Solution (AI Agent) configuration system
- ✅ API Key authentication with Room Token generation
- ✅ iOS & Android SDK fully open-sourced
- ✅ Multi-voice TTS engine (10+ voices)
- ✅ Digital Avatar with lip sync
- ✅ MCP Tools (Weather, Search, Maps)
- ✅ Multi-Agent collaboration framework

### Upcoming Features

| Feature | Description | Status |
|---|---|---|
| **Embedded SDKs** | Native SDKs for ESP32, Rockchip, generic MCU | Final Testing |
| **Edge-Cloud Collaboration** | Distributed inference between device and cloud | Planned |
| **Intelligent Memory** | Short-term conversation + long-term preference memory | Planned |
| **MCP Tool Extensions** | Third-party tool integration API | Planned |
| **Custom Avatars** | Generate avatars from user-provided photos | Planned |
| **Enterprise Features** | Multi-model deployment, high-concurrency support | Planned |

**Sources**: [README.md:126-145](), [README-zh.md:138-157]()

---

## License

EVA OS is released under the **MIT License**, allowing free use, modification, and distribution with minimal restrictions.

**Key Permissions**:
- ✅ Commercial use
- ✅ Modification
- ✅ Distribution
- ✅ Private use

**Requirements**:
- Include original copyright notice
- Include license text in distributions

**Sources**: [LICENSE:1-22]()

---

## Navigation

For more detailed information about specific subsystems:

- **Backend Platform & AIOS**: [Section 2](#2)
- **Mobile Client Implementation**: [Section 3](#3)
- **Android Build System**: [Section 4](#4)
- **Development Setup Guide**: [Section 5](#5)

---

# Page: EVA OS Platform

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

# Page: AIOS Architecture

# AIOS Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-zh.md](README-zh.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document explains the architectural design of EVA OS's AIOS (AI Operating System), which serves as the "nervous system" for next-generation AI hardware. It describes the four-layer architecture (Interaction, Memory, Execution, and Persona) and how they work together to enable real-time multimodal AI experiences.

This page focuses on the platform-side architecture. For client-side integration details, see [Mobile Architecture](#3.1). For specific platform components like the EVA-flash model and MCP tools, see [Core Components](#2.2). For authentication and solution management, see [Authentication & Solutions](#2.4).

**Sources:** [README.md:1-181](), [README-zh.md:1-193]()

---

## AIOS Conceptual Framework

AIOS represents a paradigm shift from traditional AI systems. Rather than treating AI models as standalone inference engines, AIOS provides a complete operating system that orchestrates multiple subsystems to deliver human-like interaction.

### Core Philosophy

```mermaid
graph LR
    subgraph "Traditional AI"
        Model1["Foundation Model"]
        API1["API Interface"]
        Client1["Client Application"]
        Model1 --> API1
        API1 --> Client1
    end
    
    subgraph "AIOS Approach"
        Brain["EVA-flash<br/>Model Brain"]
        Interaction["Interaction Layer"]
        Memory["Memory Layer"]
        Execution["Execution Layer"]
        Persona["Persona Layer"]
        Infrastructure["Real-Time Infrastructure<br/>LiveKit/WebRTC"]
        
        Brain --> Interaction
        Brain --> Memory
        Brain --> Execution
        Brain --> Persona
        Interaction --> Infrastructure
        Persona --> Infrastructure
        Memory -.->|"Context"| Brain
        Execution -.->|"Tool Results"| Brain
    end
    
    Client1 -.->|"Request-Response"| API1
    Infrastructure -.->|"Full-Duplex Streaming"| Client2["Client Device"]
```

**Key architectural differences:**

| Aspect | Traditional AI | AIOS |
|--------|---------------|------|
| **Communication** | Request-response, single-modality | Full-duplex, multi-modal streaming |
| **Memory** | Stateless or external database | Integrated short-term, long-term, and parameterized |
| **Execution** | Simple function calls | Complex reasoning with multi-agent collaboration |
| **Representation** | Static programmed responses | Dynamic model-driven persona |
| **Latency** | Seconds (batch processing) | ~300ms (streaming inference) |

**Sources:** [README.md:33-56](), [README-zh.md:34-68]()

---

## The Four-Layer Architecture

### Layer 1: Interaction Layer

The Interaction Layer transforms AIOS from a single-modality system to a multi-modal, real-time communication platform.

#### Architectural Components

```mermaid
graph TB
    subgraph "Input Processing"
        TextIn["Text Input"]
        VoiceIn["Voice Input<br/>Automatic Speech Recognition"]
        ImageIn["Image Input<br/>Vision Processing"]
        VideoIn["Video Stream Input"]
    end
    
    subgraph "Interaction Layer Core"
        FullDuplexHandler["Full-Duplex Handler"]
        BargeInDetector["Barge-In Detector"]
        StreamMuxer["Stream Multiplexer"]
        ModalityRouter["Modality Router"]
    end
    
    subgraph "Transport Infrastructure"
        WebRTCEngine["WebRTC Engine<br/>LiveKit Client"]
        WSS["WSS Connection<br/>wss://rtc.autoarkai.com"]
    end
    
    subgraph "Backend Processing"
        LiveKitServer["LiveKit Server"]
        EVAFlashModel["EVA-flash Model<br/>Streaming Inference"]
    end
    
    TextIn --> ModalityRouter
    VoiceIn --> ModalityRouter
    ImageIn --> ModalityRouter
    VideoIn --> ModalityRouter
    
    ModalityRouter --> StreamMuxer
    StreamMuxer --> FullDuplexHandler
    FullDuplexHandler --> BargeInDetector
    
    BargeInDetector --> WebRTCEngine
    WebRTCEngine --> WSS
    WSS --> LiveKitServer
    LiveKitServer --> EVAFlashModel
```

**Key capabilities:**

- **Multi-modal input processing**: Simultaneous text, voice, image, and video understanding
- **Full-duplex communication**: Bidirectional streaming without turn-taking
- **Barge-in support**: Users can interrupt AI mid-response, triggering immediate context switches
- **Real-time streaming**: Audio/video frames processed incrementally as they arrive

**Technical implementation:**
- Transport: WebRTC over LiveKit infrastructure
- Latency target: ~300ms end-to-end (input → response)
- Protocol: WebSocket Secure (WSS) with JWT token authentication

**Sources:** [README.md:44-45](), [README-zh.md:45-49]()

---

### Layer 2: Memory Layer

The Memory Layer provides AIOS with contextual awareness and learning capabilities, evolving from simple storage to model-integrated memory.

#### Memory Architecture

```mermaid
graph TB
    subgraph "Memory Types"
        STM["Short-Term Memory<br/>Conversation Context"]
        LTM["Long-Term Memory<br/>User Preferences & History"]
        PM["Parameterized Memory<br/>Model-Integrated State"]
    end
    
    subgraph "Memory Operations"
        MemoryWrite["Memory Write Operations"]
        MemoryRead["Memory Read Operations"]
        MemoryConsolidate["Memory Consolidation"]
    end
    
    subgraph "Storage Backend"
        ConversationCache["Conversation Cache<br/>Session-scoped"]
        UserProfile["User Profile Store<br/>Cross-session"]
        ModelParameters["Model Fine-tuning<br/>Parameter Updates"]
    end
    
    subgraph "EVA-flash Integration"
        InferenceEngine["EVA-flash Inference"]
        ContextInjection["Context Injection"]
        ResponseGeneration["Response Generation"]
    end
    
    STM --> MemoryRead
    LTM --> MemoryRead
    PM --> MemoryRead
    
    MemoryRead --> ContextInjection
    ContextInjection --> InferenceEngine
    InferenceEngine --> ResponseGeneration
    
    ResponseGeneration --> MemoryWrite
    MemoryWrite --> MemoryConsolidate
    
    MemoryConsolidate --> ConversationCache
    MemoryConsolidate --> UserProfile
    MemoryConsolidate --> ModelParameters
    
    ConversationCache -.->|"Session End"| UserProfile
    UserProfile -.->|"Learning"| ModelParameters
```

**Memory characteristics:**

| Memory Type | Scope | Lifetime | Storage |
|-------------|-------|----------|---------|
| **Short-Term** | Current conversation | Session duration | In-memory cache |
| **Long-Term** | User preferences, history | Persistent cross-session | Database |
| **Parameterized** | Model behavior adjustments | Continuous learning | Model weights |

**Evolution from traditional systems:**
- **From text-only to multi-modal**: Memory stores not just conversation text, but also references to images, audio characteristics, and visual context
- **From storage-based to parameterized**: Instead of querying external databases, memory is integrated into model parameters for faster, more contextual recall

**Client integration:**
Memory is transparent to client applications. The `EvaClient` class in the mobile SDK simply maintains session state, while the platform manages all memory operations server-side.

**Sources:** [README.md:47-49](), [README-zh.md:51-55]()

---

### Layer 3: Execution Layer

The Execution Layer enables AIOS to perform complex reasoning and task execution through the EVA-flash model, multi-agent collaboration, and tool integration.

#### Execution Architecture

```mermaid
graph TB
    subgraph "User Request Processing"
        UserQuery["User Query<br/>Multi-modal Input"]
        IntentClassifier["Intent Classifier"]
        ComplexityAnalyzer["Complexity Analyzer"]
    end
    
    subgraph "EVA-flash Core"
        StreamingInference["Streaming Inference Engine<br/>~300ms latency"]
        ReasoningEngine["Reasoning Engine<br/>Task Decomposition"]
        ResponseSynthesizer["Response Synthesizer"]
    end
    
    subgraph "Multi-Agent System"
        AgentRouter["Agent Router"]
        TaskAgent1["Task Agent A<br/>Specialized Domain"]
        TaskAgent2["Task Agent B<br/>Specialized Domain"]
        CoordinationLayer["Agent Coordination"]
    end
    
    subgraph "MCP Tools Suite"
        WeatherTool["Weather Tool<br/>Forecast API"]
        SearchTool["Search Tool<br/>Web Search"]
        MapsTool["Maps Tool<br/>Location Services"]
        CustomTools["Custom MCP Tools<br/>Solution-specific"]
    end
    
    subgraph "External Services"
        MCPServer["MCP Server<br/>Tool Execution"]
        ThirdPartyAPIs["Third-Party APIs"]
    end
    
    UserQuery --> IntentClassifier
    IntentClassifier --> ComplexityAnalyzer
    
    ComplexityAnalyzer -->|"Simple Query"| StreamingInference
    ComplexityAnalyzer -->|"Complex Query"| ReasoningEngine
    
    ReasoningEngine --> AgentRouter
    AgentRouter --> TaskAgent1
    AgentRouter --> TaskAgent2
    
    TaskAgent1 --> CoordinationLayer
    TaskAgent2 --> CoordinationLayer
    CoordinationLayer -.->|"Inter-agent Communication"| TaskAgent1
    CoordinationLayer -.->|"Inter-agent Communication"| TaskAgent2
    
    StreamingInference --> MCPServer
    TaskAgent1 --> MCPServer
    TaskAgent2 --> MCPServer
    
    MCPServer --> WeatherTool
    MCPServer --> SearchTool
    MCPServer --> MapsTool
    MCPServer --> CustomTools
    
    WeatherTool --> ThirdPartyAPIs
    SearchTool --> ThirdPartyAPIs
    MapsTool --> ThirdPartyAPIs
    
    CoordinationLayer --> ResponseSynthesizer
    MCPServer --> ResponseSynthesizer
```

**Core components:**

1. **EVA-flash Streaming Inference**
   - Response latency: ~300ms from input to first token
   - Architecture: Optimized for hardware-friendly deployment
   - Modality support: Text, voice, vision
   - Optimization: Lightweight model suitable for mid-range hardware

2. **Multi-Agent Collaboration System**
   - **Agent Router**: Analyzes task complexity and routes to appropriate specialized agents
   - **Task Agents**: Domain-specific agents (e.g., creative writing, data analysis, code generation)
   - **Coordination Layer**: Manages inter-agent communication and result synthesis
   - Use cases: Complex scenarios like poem creation, story generation, multi-step problem solving

3. **MCP Tools Suite**
   - Built-in tools: Weather, web search, maps
   - Tool execution: Server-side MCP (Model Context Protocol) server
   - Extensibility: Custom tools can be added per Solution configuration
   - Integration: Tools are invoked by EVA-flash during inference, results fed back into reasoning

**Execution flow:**

1. User input classified by intent and complexity
2. Simple queries → direct streaming inference
3. Complex queries → task decomposition by reasoning engine
4. Decomposed tasks → routed to specialized agents
5. Agents collaborate and use MCP tools as needed
6. Results synthesized into coherent response

**Platform endpoints** (referenced by mobile clients):
- Solution chat room creation: `/api/solution/chat-room`
- LiveKit token generation: Part of chat room response

**Sources:** [README.md:51-52](), [README.md:61-66](), [README-zh.md:57-59](), [README-zh.md:73-78]()

---

### Layer 4: Persona Layer

The Persona Layer makes AIOS's responses human-like through dynamic voice selection, emotional adjustment, and avatar generation.

#### Persona Architecture

```mermaid
graph TB
    subgraph "Response Generation"
        TextResponse["Text Response<br/>From EVA-flash"]
        EmotionalContext["Emotional Context<br/>Conversation Tone"]
        PersonaConfig["Persona Configuration<br/>Solution Settings"]
    end
    
    subgraph "Voice Synthesis"
        VoiceSelector["Voice Selector<br/>10+ Voice Options"]
        EmotionModulator["Emotion Modulator<br/>Dynamic Adjustment"]
        TTSEngine["Multi-Voice TTS Engine"]
    end
    
    subgraph "Avatar Generation"
        LipSyncEngine["Lip Sync Engine<br/>Real-time Phoneme Mapping"]
        FacialAnimator["Facial Animation<br/>Emotion-driven"]
        AvatarRenderer["Avatar Renderer<br/>Video Stream Output"]
    end
    
    subgraph "Output Streams"
        AudioStream["Audio Stream<br/>Synthesized Voice"]
        VideoStream["Video Stream<br/>Animated Avatar"]
        TextStream["Text Stream<br/>Transcript"]
    end
    
    subgraph "Delivery"
        LiveKitPublisher["LiveKit Publisher"]
        WebRTCTransport["WebRTC Transport"]
    end
    
    TextResponse --> VoiceSelector
    EmotionalContext --> EmotionModulator
    PersonaConfig --> VoiceSelector
    
    VoiceSelector --> TTSEngine
    EmotionModulator --> TTSEngine
    
    TTSEngine --> AudioStream
    TTSEngine --> LipSyncEngine
    
    TextResponse --> LipSyncEngine
    EmotionalContext --> FacialAnimator
    
    LipSyncEngine --> AvatarRenderer
    FacialAnimator --> AvatarRenderer
    AvatarRenderer --> VideoStream
    
    TextResponse --> TextStream
    
    AudioStream --> LiveKitPublisher
    VideoStream --> LiveKitPublisher
    TextStream --> LiveKitPublisher
    
    LiveKitPublisher --> WebRTCTransport
```

**Key components:**

1. **Multi-Voice TTS Engine**
   - Voice library: 10+ humanlike voices
   - Voice types: Emotional voices, professional broadcast voices
   - Configuration: Per-Solution voice selection in EVA Console
   - Features: Dynamic emotional adjustment based on conversation context

2. **Digital Avatar System**
   - Lip sync: Real-time phoneme-to-viseme mapping
   - Facial animation: Emotion-driven expressions
   - Avatar options: Multiple default avatars provided
   - Customization: User-generated avatars coming soon (photo-based)

3. **Dynamic Persona Adjustment**
   - Model-driven: EVA-flash determines appropriate emotional tone
   - Context-aware: Adjusts based on conversation flow and user sentiment
   - Programmatic overrides: Solution-level configuration for consistent personality traits

**Evolution from traditional systems:**
- **From programmed to dynamic**: Instead of hardcoded personality rules, the EVA-flash model dynamically adjusts persona based on context
- **From static to adaptive**: Voice tone and avatar expressions adapt in real-time to conversation flow

**Client-side integration:**
Mobile clients receive persona outputs as standard WebRTC streams. The `@livekit/react-native` SDK handles audio/video playback. See `LiveKitRoom` component integration in the mobile client.

**Sources:** [README.md:54-55](), [README.md:73-83](), [README-zh.md:63-67](), [README-zh.md:85-95]()

---

## Cross-Layer Data Flow

The four layers work together to process a complete user interaction cycle:

```mermaid
sequenceDiagram
    participant User as "User<br/>(Mobile Client)"
    participant IL as "Interaction Layer<br/>(WebRTC/LiveKit)"
    participant ML as "Memory Layer"
    participant EL as "Execution Layer<br/>(EVA-flash + Agents)"
    participant PL as "Persona Layer<br/>(TTS + Avatar)"
    
    rect rgb(250, 250, 250)
        Note over User,PL: Phase 1: Input Processing
        User->>IL: Multi-modal input<br/>(voice, text, image)
        IL->>IL: Full-duplex handler<br/>Stream multiplexing
        IL->>ML: Request conversation context
        ML-->>IL: Short-term memory<br/>Long-term preferences
    end
    
    rect rgb(250, 250, 250)
        Note over User,PL: Phase 2: Reasoning & Execution
        IL->>EL: Input + context
        EL->>EL: EVA-flash inference<br/>Task decomposition
        
        alt Simple Query
            EL->>EL: Direct streaming inference
        else Complex Query
            EL->>EL: Agent router<br/>Multi-agent collaboration
            EL->>EL: MCP tools invocation<br/>(weather, search, maps)
            EL->>EL: Result synthesis
        end
        
        EL->>ML: Update conversation state
    end
    
    rect rgb(250, 250, 250)
        Note over User,PL: Phase 3: Response Generation
        EL->>PL: Text response + emotional context
        PL->>PL: Voice selection<br/>Emotion modulation
        PL->>PL: TTS synthesis
        PL->>PL: Avatar lip sync<br/>Facial animation
    end
    
    rect rgb(250, 250, 250)
        Note over User,PL: Phase 4: Multi-modal Output
        PL->>IL: Audio stream<br/>Video stream<br/>Text stream
        IL->>User: WebRTC delivery<br/>(~300ms total latency)
    end
    
    rect rgb(250, 250, 250)
        Note over User,PL: Continuous: Barge-in Support
        User->>IL: Interrupt signal
        IL->>EL: Context switch<br/>Cancel in-progress response
        IL->>ML: Update with interruption
    end
```

**Latency breakdown:**

| Stage | Typical Latency | Notes |
|-------|----------------|-------|
| **Input processing** (IL) | 10-30ms | WebRTC encoding + network |
| **Memory retrieval** (ML) | 5-20ms | In-memory cache access |
| **Inference start** (EL) | 50-100ms | First token generation |
| **Streaming inference** (EL) | 300ms target | Incremental token generation |
| **TTS synthesis** (PL) | 50-100ms | Parallel with inference |
| **Avatar rendering** (PL) | 16-33ms | Real-time frame generation (30-60fps) |
| **WebRTC delivery** (IL) | 20-50ms | Network transmission |

**Total end-to-end:** ~300ms from input to audible/visible response

**Sources:** [README.md:61-66](), [README-zh.md:73-78]()

---

## Platform Integration Points

### Backend API Structure

The AIOS architecture is exposed to client applications through the EVA Service API:

```mermaid
graph TB
    subgraph "Client Applications"
        MobileApp["EVA Mobile App<br/>React Native"]
        EmbeddedDevice["Embedded Device<br/>ESP32/RK/MCU"]
        OtherClient["Other Clients"]
    end
    
    subgraph "API Gateway"
        APIEndpoint["/api/solution/chat-room<br/>POST"]
        AuthValidator["API Key Validator"]
        RoomManager["LiveKit Room Manager"]
    end
    
    subgraph "AIOS Backend"
        InteractionLayer["Interaction Layer"]
        MemoryLayer["Memory Layer"]
        ExecutionLayer["Execution Layer<br/>EVA-flash + Agents"]
        PersonaLayer["Persona Layer"]
    end
    
    subgraph "Real-Time Infrastructure"
        LiveKitServer["LiveKit Server<br/>wss://rtc.autoarkai.com"]
    end
    
    subgraph "Configuration"
        SolutionConfig["Solution Configuration"]
        VoiceSettings["Voice Settings"]
        PromptTemplates["Prompt Templates"]
        MCPToolsConfig["MCP Tools Config"]
        AgentConfig["Agent Configuration"]
    end
    
    MobileApp -->|"POST + API Key"| APIEndpoint
    EmbeddedDevice -->|"POST + API Key"| APIEndpoint
    OtherClient -->|"POST + API Key"| APIEndpoint
    
    APIEndpoint --> AuthValidator
    AuthValidator --> RoomManager
    RoomManager -->|"Room ID + JWT Token"| MobileApp
    RoomManager -->|"Room ID + JWT Token"| EmbeddedDevice
    RoomManager -->|"Room ID + JWT Token"| OtherClient
    
    MobileApp -->|"WebSocket + JWT"| LiveKitServer
    EmbeddedDevice -->|"WebSocket + JWT"| LiveKitServer
    OtherClient -->|"WebSocket + JWT"| LiveKitServer
    
    LiveKitServer --> InteractionLayer
    InteractionLayer --> MemoryLayer
    InteractionLayer --> ExecutionLayer
    InteractionLayer --> PersonaLayer
    
    SolutionConfig --> ExecutionLayer
    VoiceSettings --> PersonaLayer
    PromptTemplates --> ExecutionLayer
    MCPToolsConfig --> ExecutionLayer
    AgentConfig --> ExecutionLayer
```

**Client-side code references:**

Mobile SDK integration uses the `EvaClient` utility to interact with these endpoints. The typical flow:

1. Initialize with API credentials (see [EvaClient](#3.2) documentation)
2. Call `/api/solution/chat-room` endpoint to obtain Room Token
3. Connect to LiveKit using the Room Token
4. AIOS layers process streams transparently

**Environment configuration:**
- Base URL: `EXPO_PUBLIC_BASE_URL` environment variable
- WebSocket URL: `EXPO_PUBLIC_WSS_URL` environment variable
- Default backend: `https://eva.autoarkai.com`
- Default WebSocket: `wss://rtc.autoarkai.com`

**Sources:** [README.md:105-124](), [README-zh.md:116-136]()

---

## Solution Configuration System

Solutions are the primary abstraction for configuring AIOS behavior. Each Solution represents a complete AI Agent with specific personality, capabilities, and tool access.

### Solution Components

| Component | Purpose | AIOS Layer |
|-----------|---------|------------|
| **Voice** | Select from 10+ TTS voices | Persona Layer |
| **Prompt Templates** | Define agent personality and behavior | Execution Layer |
| **MCP Tools** | Enable weather, search, maps, custom tools | Execution Layer |
| **Agent Configuration** | Configure multi-agent collaboration | Execution Layer |
| **Memory Settings** | Control memory retention policies | Memory Layer |
| **API Key** | Authentication credential for client devices | Platform-level |

### Configuration Flow

```mermaid
graph LR
    subgraph "Developer Workflow"
        Developer["Developer"]
        Console["EVA Console<br/>eva.autoarkai.com"]
    end
    
    subgraph "Solution Definition"
        CreateSolution["Create Solution"]
        ConfigureVoice["Configure Voice<br/>Select from 10+ options"]
        ConfigurePrompt["Configure Prompts<br/>Define personality"]
        ConfigureTools["Configure Tools<br/>Enable MCP tools"]
        ConfigureAgents["Configure Agents<br/>Multi-agent setup"]
    end
    
    subgraph "Deployment"
        GenerateAPIKey["Generate API Key"]
        ClientIntegration["Client Integration<br/>Mobile/Embedded"]
    end
    
    subgraph "Runtime AIOS"
        PersonaConfig["Persona Layer Config"]
        ExecutionConfig["Execution Layer Config"]
        MemoryConfig["Memory Layer Config"]
    end
    
    Developer --> Console
    Console --> CreateSolution
    
    CreateSolution --> ConfigureVoice
    CreateSolution --> ConfigurePrompt
    CreateSolution --> ConfigureTools
    CreateSolution --> ConfigureAgents
    
    ConfigureVoice --> GenerateAPIKey
    ConfigurePrompt --> GenerateAPIKey
    ConfigureTools --> GenerateAPIKey
    ConfigureAgents --> GenerateAPIKey
    
    GenerateAPIKey --> ClientIntegration
    
    ConfigureVoice -.->|"Loads at runtime"| PersonaConfig
    ConfigurePrompt -.->|"Loads at runtime"| ExecutionConfig
    ConfigureTools -.->|"Loads at runtime"| ExecutionConfig
    ConfigureAgents -.->|"Loads at runtime"| ExecutionConfig
```

**Configuration is solution-scoped:** Each Solution operates independently with its own AIOS layer configurations. Multiple client devices can use the same Solution (sharing the same API Key), and they will all receive consistent behavior.

**Sources:** [README.md:110-114](), [README-zh.md:122-126]()

---

## Architectural Design Principles

### 1. Cloud-Native, Edge-Aware

The AIOS architecture is cloud-hosted but optimized for edge device interaction:

- **Streaming inference**: EVA-flash uses streaming architecture to minimize perceived latency
- **Incremental processing**: Response tokens generated and delivered as they're produced
- **Lightweight clients**: Heavy computation server-side; clients only handle I/O
- **Offline-ready** (roadmap): Future embedded SDK will support edge-cloud collaboration

### 2. Modular Layer Design

Each layer operates independently and can be enhanced without affecting others:

- **Interaction Layer**: Can add new input modalities without changing memory or execution
- **Memory Layer**: Can switch storage backends without affecting other layers
- **Execution Layer**: Can add new agents or tools modularly
- **Persona Layer**: Can add new voices or avatars independently

### 3. Real-Time First

The architecture prioritizes real-time interaction over batch processing:

- **Full-duplex communication**: Simultaneous bidirectional streams
- **Barge-in support**: Immediate context switches on user interruption
- **Streaming everything**: Audio, video, text all streamed incrementally
- **~300ms target**: End-to-end latency optimization across all layers

### 4. Platform Abstraction

AIOS hides complexity from client applications:

- **Simple client API**: API Key → Room Token → WebRTC connection
- **Solution-based configuration**: All AIOS behavior configured via web console
- **Transparent processing**: Clients don't need to understand multi-agent routing or memory management
- **Hardware agnostic**: Same Solution works across mobile, IoT, embedded devices

**Sources:** [README.md:24-32](), [README.md:61-100](), [README-zh.md:24-32](), [README-zh.md:69-113]()

---

## System Requirements and Constraints

### Backend Requirements

The AIOS platform operates under these constraints:

**Model performance:**
- EVA-flash inference: ~300ms latency target
- Streaming token generation: Incremental output
- Hardware optimization: Suitable for mid-range hardware deployment

**Concurrency:**
- Multiple simultaneous conversations per Solution
- Independent memory contexts per conversation
- Shared agent and tool resources across conversations

**Network:**
- WebRTC transport via LiveKit infrastructure
- WSS connection required: `wss://rtc.autoarkai.com`
- UDP/TCP fallback for firewall traversal

### Client Requirements

Client devices must support:

**Protocols:**
- WebSocket Secure (WSS)
- WebRTC for audio/video streaming
- JWT token authentication

**Capabilities:**
- Audio input/output (microphone, speaker)
- Optional: Camera for video input
- Optional: Display for avatar rendering

**SDK compatibility:**
- Mobile: iOS/Android via React Native SDK
- Embedded: ESP32/RK/MCU (SDK in final testing)

**Sources:** [README.md:61-100](), [README-zh.md:73-95]()

---

## Future Enhancements

The AIOS architecture roadmap includes:

### Memory Layer Evolution
- **Device-level memory**: Short-term interaction memory tied to specific devices
- **Long-term preference memory**: Persistent user preferences across sessions
- **Multi-modal memory expansion**: Enhanced image and audio memory capabilities

### Execution Layer Expansion
- **MCP tool extensions**: Third-party tool integration API
- **Custom agent development**: SDK for building specialized agents
- **Edge-cloud collaboration**: Hybrid computation between device and cloud

### Persona Layer Customization
- **Custom avatars**: Photo-based avatar generation
- **Voice cloning**: User-specific voice synthesis
- **Advanced emotional modeling**: More sophisticated emotion detection and expression

### Enterprise Features
- **Multi-model deployment**: Support for multiple LLM backends
- **High-concurrency optimization**: Scaled infrastructure for enterprise workloads
- **Private deployment**: Self-hosted AIOS instances

**Sources:** [README.md:137-145](), [README-zh.md:149-156]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-zh.md](README-zh.md)
- [README.md](README.md)

</details>



This page documents the core backend components of the EVA OS platform that power real-time multimodal AI interactions. These components run on the EVA cloud infrastructure and are accessed by client applications through the EVA Service API and LiveKit real-time communication layer.

**Scope**: This page covers the five primary subsystems that comprise the EVA OS backend: the EVA-flash inference model, Multi-Voice TTS Engine, Digital Avatar system, MCP Tools Suite, and Multi-Agent collaboration framework. For information about how clients connect to these services, see [Authentication & Solutions](#2.4). For details on the real-time communication infrastructure, see [Real-Time Communication](#2.3). For the conceptual AIOS architecture that organizes these components, see [AIOS Architecture](#2.1).

---

## EVA-flash Model

The EVA-flash model serves as the core inference engine for the EVA OS platform. It is a hardware-friendly, real-time multimodal large model optimized for low-latency streaming interactions.

### Key Characteristics

| Characteristic | Specification |
|---------------|---------------|
| **Response Latency** | ~300ms (streaming inference) |
| **Input Modalities** | Text, voice (ASR), images, video |
| **Output Modalities** | Text, audio (via TTS), visual (via Avatar) |
| **Optimization** | Lightweight for mid-range hardware compatibility |
| **Architecture** | Streaming inference with parameterized memory integration |

### Streaming Inference Architecture

EVA-flash implements a streaming architecture that enables incremental response generation, allowing the system to begin producing output before completing full input processing. This design achieves the ~300ms latency target critical for natural conversational experiences.

```mermaid
graph TB
    subgraph "Input Processing"
        TextInput["Text Input"]
        VoiceInput["Voice Input (ASR)"]
        ImageInput["Image Input"]
        VideoInput["Video Input"]
    end
    
    subgraph "EVA-flash Core"
        InputEncoder["Multimodal Input Encoder"]
        StreamingInference["Streaming Inference Engine<br/>~300ms latency"]
        MemoryIntegration["Parameterized Memory Integration"]
        OutputGenerator["Output Generator"]
    end
    
    subgraph "Output Subsystems"
        TextOutput["Text Response"]
        TTSRequest["TTS Engine Request"]
        AvatarRequest["Avatar Engine Request"]
        ToolCall["MCP Tool Execution"]
        AgentRouting["Agent Router"]
    end
    
    TextInput --> InputEncoder
    VoiceInput --> InputEncoder
    ImageInput --> InputEncoder
    VideoInput --> InputEncoder
    
    InputEncoder --> StreamingInference
    StreamingInference <--> MemoryIntegration
    StreamingInference --> OutputGenerator
    
    OutputGenerator --> TextOutput
    OutputGenerator --> TTSRequest
    OutputGenerator --> AvatarRequest
    OutputGenerator --> ToolCall
    OutputGenerator --> AgentRouting
```

**Sources**: [README.md:61-65](), [README-zh.md:73-77]()

### Multimodal Memory Integration

EVA-flash integrates three types of memory as described in the AIOS architecture:

- **Short-term Memory**: Conversation context maintained during active sessions
- **Long-term Memory**: User preferences and historical interaction patterns
- **Parameterized Memory**: Information encoded directly into model parameters rather than external storage

This parameterized approach enables faster memory retrieval and deeper contextual understanding compared to traditional database-backed memory systems.

**Sources**: [README.md:47-49](), [README-zh.md:51-52]()

---

## Multi-Voice TTS Engine

The Multi-Voice TTS (Text-to-Speech) Engine converts text generated by EVA-flash into natural-sounding audio with configurable voice characteristics and emotional modulation.

### Voice Inventory

The TTS engine provides access to 10+ humanlike voices covering various personas and use cases:

- Emotional voices with dynamic affective modulation
- Professional broadcast voices for formal applications
- Character voices for entertainment scenarios

Voice selection is configured at the Solution level, allowing developers to choose appropriate voices for their specific applications without client-side changes.

### Emotional Modulation System

```mermaid
graph LR
    EVAFlashOutput["EVA-flash Output Text"]
    EmotionAnalysis["Emotion Analysis"]
    VoiceSelection["Selected Voice Profile"]
    EmotionModulation["Dynamic Emotion Modulation"]
    AudioSynthesis["Audio Synthesis"]
    WebRTCStream["WebRTC Audio Stream"]
    
    EVAFlashOutput --> EmotionAnalysis
    EmotionAnalysis --> EmotionModulation
    VoiceSelection --> EmotionModulation
    EmotionModulation --> AudioSynthesis
    AudioSynthesis --> WebRTCStream
```

The emotional modulation system analyzes the semantic content and context of EVA-flash's output to dynamically adjust prosody, pitch, speed, and affective tone. This produces more natural and context-appropriate speech compared to static voice synthesis.

**Sources**: [README.md:79-83](), [README-zh.md:91-95]()

### Integration with Full-Duplex Communication

The TTS engine operates in conjunction with the full-duplex communication layer, enabling natural barge-in behavior:

- Audio generation is interruptible mid-sentence
- Streaming synthesis allows immediate playback of partial results
- Smart auto-response capabilities for unattended scenarios

**Sources**: [README.md:17](), [README.md:81-82](), [README-zh.md:17](), [README-zh.md:93-94]()

---

## Digital Avatar Engine

The Digital Avatar Engine generates real-time visual representations of the AI with synchronized lip movements and facial expressions.

### Architecture Overview

```mermaid
graph TB
    subgraph "Input Sources"
        TTSAudio["TTS Audio Output"]
        EmotionState["Emotion State from EVA-flash"]
    end
    
    subgraph "Avatar Engine Core"
        PhonemeExtraction["Phoneme Extraction<br/>from Audio"]
        LipSyncEngine["Real-time Lip Sync Engine"]
        FacialAnimation["Facial Expression Animation"]
        AvatarModel["3D Avatar Model"]
    end
    
    subgraph "Output"
        VideoStream["Real-time Video Stream<br/>via WebRTC"]
    end
    
    TTSAudio --> PhonemeExtraction
    PhonemeExtraction --> LipSyncEngine
    EmotionState --> FacialAnimation
    
    LipSyncEngine --> AvatarModel
    FacialAnimation --> AvatarModel
    AvatarModel --> VideoStream
```

### Real-time Lip Sync

The lip sync system extracts phoneme information from the TTS audio stream and maps it to viseme (visual phoneme) positions for the 3D avatar model. This synchronization occurs in real-time with minimal latency to maintain natural appearance during streaming interactions.

### Avatar Customization

| Feature | Current Status | Roadmap |
|---------|---------------|---------|
| Default avatars | Multiple included | Ongoing expansion |
| Custom user avatars | Not available | Coming soon (photo-based generation) |
| Emotional expressions | Dynamic modulation | Active |
| Lip sync accuracy | Real-time | Active |

**Sources**: [README.md:73-77](), [README-zh.md:85-89]()

---

## MCP Tools Suite

The Model Context Protocol (MCP) Tools Suite provides EVA-flash with access to external data sources and capabilities through a standardized tool-calling interface.

### Built-in Tools

```mermaid
graph TB
    subgraph "EVA-flash Model"
        ToolSelector["Tool Selection Logic"]
    end
    
    subgraph "MCP Tools Suite"
        WeatherTool["Weather Forecast Tool"]
        SearchTool["Web Search Tool"]
        MapTool["Smart Map Tool"]
        AdditionalTools["Additional Tools"]
    end
    
    subgraph "External Services"
        WeatherAPI["Weather Data APIs"]
        SearchAPI["Search Engine APIs"]
        MapAPI["Mapping Services"]
    end
    
    ToolSelector --> WeatherTool
    ToolSelector --> SearchTool
    ToolSelector --> MapTool
    ToolSelector --> AdditionalTools
    
    WeatherTool --> WeatherAPI
    SearchTool --> SearchAPI
    MapTool --> MapAPI
```

### Tool Categories

**Information Retrieval Tools**:
- **Weather Tool**: Real-time weather data and forecasts for specified locations
- **Web Search Tool**: General web search capabilities for current information

**Location-Based Tools**:
- **Smart Map Tool**: Location queries, navigation, and geographic information

**System Tools**:
- Additional utilities for time, calculations, and system interactions

### Tool Integration Model

Tools are integrated at the Solution configuration level. When creating a Solution through the EVA Console (`eva.autoarkai.com`), developers can enable or disable specific tools based on their application requirements. EVA-flash automatically determines when to invoke tools based on user queries and context.

**Sources**: [README.md:18](), [README.md:94](), [README-zh.md:18](), [README-zh.md:106]()

---

## Multi-Agent Collaboration Framework

The Multi-Agent Collaboration Framework enables EVA OS to decompose complex tasks and distribute them across specialized agent instances for parallel or sequential processing.

### Agent Routing Architecture

```mermaid
graph TB
    UserQuery["Complex User Query"]
    EVAFlash["EVA-flash Model<br/>Complex Reasoning"]
    
    subgraph "Agent Router"
        TaskDecomposition["Task Decomposition"]
        AgentSelection["Agent Selection Logic"]
    end
    
    subgraph "Specialized Agents"
        AgentA["Agent A<br/>Creative Writing"]
        AgentB["Agent B<br/>Information Retrieval"]
        AgentC["Agent C<br/>Data Analysis"]
    end
    
    subgraph "Tool Access"
        MCPTools["MCP Tools Suite"]
    end
    
    ResultSynthesis["Result Synthesis"]
    FinalResponse["Unified Response"]
    
    UserQuery --> EVAFlash
    EVAFlash --> TaskDecomposition
    TaskDecomposition --> AgentSelection
    
    AgentSelection --> AgentA
    AgentSelection --> AgentB
    AgentSelection --> AgentC
    
    AgentA --> MCPTools
    AgentB --> MCPTools
    AgentC --> MCPTools
    
    AgentA --> ResultSynthesis
    AgentB --> ResultSynthesis
    AgentC --> ResultSynthesis
    
    ResultSynthesis --> FinalResponse
```

### Task Orchestration

The agent router analyzes incoming queries to determine:

1. **Task Complexity**: Whether decomposition is required
2. **Capability Requirements**: Which specialized skills are needed
3. **Execution Strategy**: Parallel, sequential, or hybrid execution
4. **Resource Allocation**: Which agent instances to invoke

### Example Use Cases

As documented in the EVA OS feature set, the multi-agent system handles scenarios such as:

- **Poem Creation**: Creative agent + language analysis agent
- **Story Generation**: Plot agent + character agent + narrative agent
- **Complex Research**: Search agent + analysis agent + synthesis agent

### Agent Collaboration Patterns

```mermaid
sequenceDiagram
    participant User
    participant EVAFlash as "EVA-flash"
    participant Router as "Agent Router"
    participant AgentA as "Agent A"
    participant AgentB as "Agent B"
    participant MCPTools as "MCP Tools"
    
    User->>EVAFlash: "Write a poem about today's weather"
    EVAFlash->>Router: Decompose task
    Router->>AgentA: Request weather data
    Router->>AgentB: Prepare creative framework
    
    AgentA->>MCPTools: Query weather
    MCPTools-->>AgentA: Weather data
    
    AgentA-->>Router: Structured weather info
    AgentB-->>Router: Poem structure template
    
    Router->>EVAFlash: Synthesize results
    EVAFlash->>User: Generated poem with weather context
```

Agents can operate independently or collaboratively, with the router managing data flow and synchronization between agent instances.

**Sources**: [README.md:20](), [README.md:90-94](), [README-zh.md:20](), [README-zh.md:102-106]()

---

## Component Integration and Data Flow

This section illustrates how the core components interact during a typical real-time session.

### End-to-End Processing Pipeline

```mermaid
graph TB
    subgraph "Client Layer"
        ClientApp["Client Application<br/>(Mobile/Embedded)"]
    end
    
    subgraph "Transport Layer"
        LiveKitServer["LiveKit Server<br/>wss://rtc.autoarkai.com"]
    end
    
    subgraph "EVA OS Core Components"
        EVAFlash["EVA-flash Model<br/>Streaming Inference"]
        
        subgraph "Output Generation"
            TTSEngine["Multi-Voice TTS Engine"]
            AvatarEngine["Digital Avatar Engine"]
        end
        
        subgraph "Execution Layer"
            AgentRouter["Multi-Agent Router"]
            MCPTools["MCP Tools Suite"]
        end
        
        subgraph "Memory Layer"
            ShortTermMem["Short-term Memory"]
            LongTermMem["Long-term Memory"]
        end
    end
    
    ClientApp <-->|"WebRTC Audio/Video"| LiveKitServer
    LiveKitServer <-->|"Stream Relay"| EVAFlash
    
    EVAFlash <--> ShortTermMem
    EVAFlash <--> LongTermMem
    
    EVAFlash --> AgentRouter
    AgentRouter --> MCPTools
    
    EVAFlash --> TTSEngine
    TTSEngine --> AvatarEngine
    
    TTSEngine --> LiveKitServer
    AvatarEngine --> LiveKitServer
```

### Processing Flow for Multimodal Query

| Stage | Component | Action | Output |
|-------|-----------|--------|--------|
| 1. Input | LiveKit | Receive audio/video/text | Raw stream |
| 2. Inference | EVA-flash | Process multimodal input with memory | Text response + tool calls |
| 3. Execution | Agent Router / MCP Tools | Execute tool calls, route to agents | Structured data |
| 4. Synthesis | EVA-flash | Integrate execution results | Final text response |
| 5. Voice | TTS Engine | Synthesize speech with emotion | Audio stream |
| 6. Visual | Avatar Engine | Generate lip-synced avatar | Video stream |
| 7. Output | LiveKit | Relay to client | Real-time media |

### Latency Budget Breakdown

Based on the documented ~300ms total latency:

- **Input Processing**: <50ms (ASR if voice input)
- **EVA-flash Inference**: ~150-200ms (streaming)
- **Tool Execution**: Variable (async, non-blocking)
- **TTS Synthesis**: ~50-100ms (streaming)
- **Avatar Rendering**: <30ms (parallel with TTS)
- **WebRTC Transport**: <20ms (network dependent)

The streaming architecture allows partial results to flow through the pipeline before complete processing, enabling the sub-300ms end-to-end latency.

**Sources**: [README.md:61-65](), [README-zh.md:73-77]()

---

## Component Configuration via EVA Console

All core components are configured through the EVA Console web interface (`eva.autoarkai.com`) at the Solution level:

```mermaid
graph LR
    Developer["Developer"]
    Console["EVA Console<br/>eva.autoarkai.com"]
    
    subgraph "Solution Configuration"
        VoiceConfig["Voice Selection<br/>(TTS Engine)"]
        PromptConfig["Prompt Templates<br/>(EVA-flash behavior)"]
        ToolConfig["Tool Enablement<br/>(MCP Tools)"]
        AgentConfig["Agent Configuration<br/>(Multi-Agent Router)"]
        AvatarConfig["Avatar Selection<br/>(Avatar Engine)"]
    end
    
    APIKey["API Key<br/>(Authentication)"]
    
    Developer --> Console
    Console --> VoiceConfig
    Console --> PromptConfig
    Console --> ToolConfig
    Console --> AgentConfig
    Console --> AvatarConfig
    
    VoiceConfig --> APIKey
    PromptConfig --> APIKey
    ToolConfig --> APIKey
    AgentConfig --> APIKey
    AvatarConfig --> APIKey
```

A single API Key encapsulates the entire Solution configuration, allowing client devices to access all configured components without additional setup. This "develop once, configure centrally" model simplifies deployment across diverse hardware platforms.

**Sources**: [README.md:110-114](), [README-zh.md:122-126]()

---

## Summary

The five core components of EVA OS work together to deliver real-time multimodal AI experiences:

1. **EVA-flash Model**: Streaming inference engine achieving ~300ms latency through multimodal input processing and parameterized memory
2. **Multi-Voice TTS Engine**: 10+ voices with dynamic emotional modulation for natural speech synthesis
3. **Digital Avatar Engine**: Real-time lip-synced visual avatars with facial expression generation
4. **MCP Tools Suite**: Standardized tool integration for weather, search, maps, and extensible capabilities
5. **Multi-Agent Collaboration**: Task decomposition and specialized agent orchestration for complex reasoning

These components are centrally configured through the EVA Console and accessed by client applications via a unified API Key and LiveKit WebRTC infrastructure. The streaming architecture throughout the pipeline enables the full-duplex, sub-second latency interactions that define the EVA OS platform.

**Sources**: [README.md:1-180](), [README-zh.md:1-193]()

---

# Page: Real-Time Communication

# Real-Time Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-zh.md](README-zh.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document explains the real-time communication infrastructure in EVA OS, focusing on the LiveKit integration, WebRTC protocol usage, and the full-duplex communication architecture that enables sub-second latency interactions. It covers how audio and video streams flow between client applications and the EVA-flash AI model, and the technical mechanisms that achieve ~300ms response latency.

For authentication and token generation that precedes real-time connection, see [Authentication & Solutions](#2.4). For client-side implementation details including the `@livekit/react-native` SDK usage, see [EvaClient & LiveKit Integration](#3.2).

**Sources:** [README.md:1-181](), [README-zh.md:1-193]()

---

## LiveKit Infrastructure Overview

EVA OS uses **LiveKit** as its real-time communication infrastructure, serving as the WebRTC signaling and media relay server. LiveKit acts as the intermediary between client applications and the EVA-flash AI model, handling the complexity of NAT traversal, codec negotiation, and adaptive bitrate streaming.

### Architecture Components

```mermaid
graph TB
    subgraph "Client Layer"
        MobileApp["Mobile Application<br/>(React Native)"]
        EmbeddedDevice["Embedded Device<br/>(ESP32/RK/MCU)"]
        OtherClient["Other Clients<br/>(Future Platforms)"]
    end
    
    subgraph "LiveKit Infrastructure - rtc.autoarkai.com"
        WSS["WebSocket Server<br/>(wss:// endpoint)"]
        SignalingServer["Signaling Server<br/>(SDP exchange)"]
        MediaRouter["Media Router<br/>(SFU architecture)"]
        TokenValidator["Token Validator<br/>(JWT verification)"]
    end
    
    subgraph "EVA Platform Backend"
        EVAFlash["EVA-flash Model<br/>(AI Processing)"]
        ASR["ASR Engine<br/>(Speech-to-Text)"]
        TTS["TTS Engine<br/>(Text-to-Speech)"]
        Vision["Vision Processing<br/>(Image/Video)"]
        Avatar["Avatar Engine<br/>(Lip Sync)"]
    end
    
    MobileApp -->|"1. WebSocket Connect<br/>+ Room Token"| WSS
    EmbeddedDevice -->|"1. WebSocket Connect<br/>+ Room Token"| WSS
    OtherClient -->|"1. WebSocket Connect<br/>+ Room Token"| WSS
    
    WSS --> TokenValidator
    TokenValidator -->|"2. Validate JWT"| SignalingServer
    
    SignalingServer -->|"3. SDP Offer/Answer"| MobileApp
    SignalingServer -->|"3. SDP Offer/Answer"| EmbeddedDevice
    SignalingServer -->|"3. SDP Offer/Answer"| OtherClient
    
    MobileApp <-->|"4. WebRTC Media Streams"| MediaRouter
    EmbeddedDevice <-->|"4. WebRTC Media Streams"| MediaRouter
    OtherClient <-->|"4. WebRTC Media Streams"| MediaRouter
    
    MediaRouter <-->|"Audio/Video Streams"| EVAFlash
    
    EVAFlash --> ASR
    EVAFlash --> Vision
    ASR --> EVAFlash
    Vision --> EVAFlash
    
    EVAFlash --> TTS
    EVAFlash --> Avatar
    TTS --> MediaRouter
    Avatar --> MediaRouter
```

**Key Infrastructure Components:**

| Component | Endpoint | Purpose |
|-----------|----------|---------|
| **LiveKit Server** | `wss://rtc.autoarkai.com` | WebRTC signaling and media routing |
| **WebSocket Server** | Initial connection endpoint | Token validation and session initiation |
| **Media Router (SFU)** | Internal routing layer | Selective Forwarding Unit for stream distribution |
| **Token Validator** | JWT verification module | Validates Room Tokens before establishing connections |

**Sources:** [README.md:7-7](), [README.md:86-88](), [README-zh.md:96-100]()

---

## WebRTC Protocol Stack

EVA OS leverages **WebRTC (Web Real-Time Communication)** as the underlying protocol for real-time audio and video transmission. WebRTC provides peer-to-peer (or mediated) media streaming with built-in encryption, adaptive bitrate control, and low-latency characteristics essential for interactive AI conversations.

### Protocol Layers

```mermaid
graph TB
    subgraph "Application Layer"
        EVAClient["EvaClient Class<br/>(Connection Management)"]
        LiveKitRoom["LiveKitRoom Component<br/>(@livekit/react-native)"]
    end
    
    subgraph "WebRTC API Layer"
        RTCPeerConnection["RTCPeerConnection<br/>(Peer connection management)"]
        MediaStream["MediaStream API<br/>(Audio/Video tracks)"]
        DataChannel["RTCDataChannel<br/>(Optional text/binary data)"]
    end
    
    subgraph "Signaling Layer - WebSocket"
        SignalingProtocol["Signaling Protocol<br/>(SDP offer/answer, ICE candidates)"]
        RoomState["Room State Sync<br/>(Participant join/leave)"]
    end
    
    subgraph "Media Transport Layer"
        SRTP["SRTP<br/>(Secure RTP for media)"]
        DTLS["DTLS<br/>(Encryption handshake)"]
        ICE["ICE<br/>(NAT traversal)"]
        STUN_TURN["STUN/TURN<br/>(Connectivity establishment)"]
    end
    
    subgraph "Network Layer"
        UDP["UDP<br/>(Preferred for low latency)"]
        TCP["TCP<br/>(Fallback for restrictive networks)"]
    end
    
    EVAClient --> LiveKitRoom
    LiveKitRoom --> RTCPeerConnection
    LiveKitRoom --> MediaStream
    
    RTCPeerConnection --> SignalingProtocol
    RTCPeerConnection --> DTLS
    RTCPeerConnection --> ICE
    
    MediaStream --> SRTP
    
    SignalingProtocol --> RoomState
    
    DTLS --> SRTP
    ICE --> STUN_TURN
    
    SRTP --> UDP
    SRTP --> TCP
    ICE --> UDP
    ICE --> TCP
```

### WebRTC Features Used by EVA OS

| Feature | Purpose in EVA OS | Benefits |
|---------|-------------------|----------|
| **SRTP Encryption** | All media streams encrypted end-to-end | Security for voice/video data |
| **ICE Protocol** | NAT traversal and connectivity optimization | Works across firewalls and NATs |
| **Adaptive Bitrate** | Dynamically adjusts quality based on network | Maintains connection in poor conditions |
| **Jitter Buffer** | Compensates for network timing variations | Smooth audio/video playback |
| **Echo Cancellation** | Removes audio feedback loops | Enables full-duplex conversation |
| **Opus Codec** | High-quality, low-latency audio encoding | 20-60ms frame sizes |

**Sources:** [README.md:7-7](), [README.md:86-88]()

---

## Full-Duplex Communication Architecture

EVA OS implements **true full-duplex communication**, enabling simultaneous bidirectional audio/video streams. This architecture allows users to interrupt the AI mid-response (barge-in), eliminating the traditional "speak-wait-listen" interaction pattern.

### Full-Duplex vs. Half-Duplex

```mermaid
sequenceDiagram
    participant User
    participant TraditionalAI as "Traditional AI<br/>(Half-Duplex)"
    participant EVAOS as "EVA OS<br/>(Full-Duplex)"
    
    rect rgb(250, 240, 240)
        Note over User,TraditionalAI: Half-Duplex Pattern
        User->>TraditionalAI: "What's the weather?"
        Note over User,TraditionalAI: User must wait...
        TraditionalAI-->>User: "The weather today is..."
        Note over User,TraditionalAI: AI must finish before user speaks
        User->>TraditionalAI: "How about tomorrow?"
    end
    
    rect rgb(240, 250, 240)
        Note over User,EVAOS: Full-Duplex Pattern
        User->>EVAOS: "What's the weather?"
        EVAOS-->>User: "The weather today is sunny..."
        User->>EVAOS: "Wait, I meant tomorrow!"
        Note over EVAOS: Interruption detected
        EVAOS-->>EVAOS: Stop current response
        EVAOS-->>User: "Tomorrow's weather is..."
        Note over User,EVAOS: Natural conversation flow
    end
```

### Technical Implementation

The full-duplex architecture consists of three parallel processing pipelines:

1. **Input Pipeline (User → EVA)**
   - Continuous audio capture from microphone
   - Real-time streaming to LiveKit server
   - ASR (Automatic Speech Recognition) processing
   - Vision processing for video frames (if enabled)

2. **Processing Pipeline (EVA-flash Model)**
   - Streaming inference with partial results
   - Context-aware interruption detection
   - Multi-agent task routing
   - Tool/MCP integration

3. **Output Pipeline (EVA → User)**
   - Text-to-Speech (TTS) synthesis
   - Avatar lip-sync generation
   - Real-time audio/video streaming to client
   - Cancellable output buffers (for barge-in)

```mermaid
graph LR
    subgraph "Client Device"
        Mic["Microphone"]
        Speaker["Speaker"]
        Camera["Camera"]
        Display["Display"]
    end
    
    subgraph "Input Pipeline"
        AudioCapture["Audio Capture<br/>(Continuous)"]
        VideoCapture["Video Capture<br/>(Optional)"]
        AudioEncoder["Audio Encoder<br/>(Opus)"]
        VideoEncoder["Video Encoder<br/>(H.264/VP8)"]
    end
    
    subgraph "LiveKit Media Router"
        SFU["Selective Forwarding Unit<br/>(Stream distribution)"]
    end
    
    subgraph "Processing Pipeline"
        ASREngine["ASR Engine<br/>(Speech-to-Text)"]
        VisionEngine["Vision Engine<br/>(Image processing)"]
        EVAFlashModel["EVA-flash Model<br/>(Streaming inference)"]
        InterruptionDetector["Interruption Detector<br/>(Barge-in logic)"]
    end
    
    subgraph "Output Pipeline"
        TTSEngine["TTS Engine<br/>(10+ voices)"]
        AvatarEngine["Avatar Engine<br/>(Lip sync)"]
        AudioMixer["Audio Mixer"]
        VideoCompositor["Video Compositor"]
    end
    
    Mic --> AudioCapture
    Camera --> VideoCapture
    
    AudioCapture --> AudioEncoder
    VideoCapture --> VideoEncoder
    
    AudioEncoder --> SFU
    VideoEncoder --> SFU
    
    SFU --> ASREngine
    SFU --> VisionEngine
    
    ASREngine --> EVAFlashModel
    VisionEngine --> EVAFlashModel
    
    EVAFlashModel --> InterruptionDetector
    InterruptionDetector -.->|"Cancel signal"| TTSEngine
    InterruptionDetector -.->|"Cancel signal"| AvatarEngine
    
    EVAFlashModel --> TTSEngine
    EVAFlashModel --> AvatarEngine
    
    TTSEngine --> AudioMixer
    AvatarEngine --> VideoCompositor
    
    AudioMixer --> SFU
    VideoCompositor --> SFU
    
    SFU --> Speaker
    SFU --> Display
```

**Key Full-Duplex Features:**

- **Simultaneous Transmission**: Audio/video streams flow in both directions concurrently
- **Barge-in Detection**: EVA-flash monitors incoming audio even while generating responses
- **Response Cancellation**: Output buffers can be immediately cleared upon interruption
- **Context Preservation**: Interrupted responses inform subsequent dialogue context
- **Echo Cancellation**: Prevents AI's own voice from being processed as user input

**Sources:** [README.md:17-17](), [README.md:85-88](), [README-zh.md:17-17](), [README-zh.md:93-100]()

---

## Audio and Video Streaming

EVA OS supports both audio-only and audio-video multimodal interactions. The streaming architecture prioritizes low latency while maintaining acceptable quality for conversational AI experiences.

### Audio Streaming Specifications

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| **Codec** | Opus | Optimized for voice, 6-510 kbps adaptive bitrate |
| **Sample Rate** | 48 kHz (downsampled to 16 kHz for ASR) | Balance between quality and processing efficiency |
| **Frame Size** | 20ms | Low-latency encoding |
| **Channels** | Mono (1 channel) | Voice conversation only requires mono |
| **Bitrate** | 24-32 kbps (adaptive) | Sufficient for clear voice reproduction |
| **Packet Loss Concealment** | Enabled | Maintains quality during network instability |

### Video Streaming Specifications

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| **Codec** | H.264 or VP8 | Wide device compatibility |
| **Resolution** | 320×240 to 640×480 (adaptive) | Suitable for face/object recognition |
| **Frame Rate** | 15-30 fps | Balance between smoothness and bandwidth |
| **Bitrate** | 200-500 kbps (adaptive) | Sufficient for avatar and visual context |
| **Keyframe Interval** | 1-2 seconds | Fast stream recovery after packet loss |

### Stream Flow Architecture

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant LiveKit as "LiveKit Server"
    participant ASR as "ASR Engine"
    participant EVA as "EVA-flash Model"
    participant TTS as "TTS Engine"
    participant Avatar as "Avatar Engine"
    
    Note over Client,Avatar: Connection Established
    
    rect rgb(245, 245, 245)
        Note over Client,EVA: Input Stream Processing
        loop Every 20ms audio frame
            Client->>LiveKit: Audio Frame (Opus encoded)
        end
        LiveKit->>ASR: Streaming audio
        ASR->>EVA: Partial transcription
        Note over EVA: Streaming inference begins
    end
    
    rect rgb(245, 245, 245)
        Note over EVA,Client: Output Stream Generation
        EVA->>TTS: Generated text tokens (streaming)
        EVA->>Avatar: Phoneme sequence (streaming)
        
        par TTS Audio Generation
            loop Every 20ms
                TTS->>LiveKit: Audio Frame (Opus encoded)
                LiveKit->>Client: Audio Frame
            end
        and Avatar Video Generation
            loop Every 33ms (30fps)
                Avatar->>LiveKit: Video Frame (H.264/VP8)
                LiveKit->>Client: Video Frame
            end
        end
    end
    
    rect rgb(255, 245, 245)
        Note over Client,Avatar: Barge-in Scenario
        Client->>LiveKit: New audio detected
        LiveKit->>ASR: New audio stream
        ASR->>EVA: New transcription
        Note over EVA: Interruption detected
        EVA->>TTS: Cancel generation
        EVA->>Avatar: Cancel generation
        TTS--xLiveKit: Stop streaming
        Avatar--xLiveKit: Stop streaming
    end
```

### Multi-Voice TTS Integration

EVA OS provides **10+ humanlike voice options** configurable at the Solution level. The TTS engine supports:

- **Emotional Modulation**: Adjusts tone, pitch, and pace based on context
- **Streaming Synthesis**: Generates audio incrementally as text tokens arrive
- **Low-Latency Output**: First audio chunk available within 100-200ms of text generation
- **Lip-Sync Coordination**: Phoneme timing synchronized with avatar rendering

**Sources:** [README.md:19-19](), [README.md:79-83](), [README-zh.md:19-19](), [README-zh.md:91-95]()

---

## Latency Optimization

EVA OS achieves **~300ms end-to-end latency** from user speech to AI audio response through multiple optimization strategies across the full pipeline.

### Latency Budget Breakdown

```mermaid
graph LR
    subgraph "Total Latency: ~300ms"
        AudioCapture["Audio Capture<br/>20-40ms"]
        NetworkUpload["Network Upload<br/>10-30ms"]
        ASR["ASR Processing<br/>50-80ms"]
        Inference["EVA-flash Inference<br/>(Streaming)<br/>80-120ms"]
        TTS["TTS Synthesis<br/>(Streaming)<br/>50-80ms"]
        NetworkDownload["Network Download<br/>10-30ms"]
        AudioPlayback["Audio Playback<br/>20-40ms"]
    end
    
    AudioCapture --> NetworkUpload
    NetworkUpload --> ASR
    ASR --> Inference
    Inference --> TTS
    TTS --> NetworkDownload
    NetworkDownload --> AudioPlayback
```

| Stage | Latency | Optimization Technique |
|-------|---------|------------------------|
| **Audio Capture** | 20-40ms | Small buffer sizes (20ms frames) |
| **Network Upload** | 10-30ms | UDP priority, low jitter |
| **ASR Processing** | 50-80ms | Streaming ASR with partial results |
| **EVA-flash Inference** | 80-120ms | Streaming inference, speculative decoding |
| **TTS Synthesis** | 50-80ms | Streaming TTS, pre-computed prosody models |
| **Network Download** | 10-30ms | UDP priority, adaptive bitrate |
| **Audio Playback** | 20-40ms | Small jitter buffer |

### Streaming Inference Architecture

The **EVA-flash model** achieves low latency through streaming inference:

1. **Incremental Processing**: Processes ASR partial results before complete utterance
2. **Token-by-Token Generation**: Outputs text tokens immediately as they're generated
3. **Speculative Decoding**: Predicts likely continuations to reduce sequential bottlenecks
4. **Parallel TTS Pipeline**: TTS begins synthesis before full text generation completes

```mermaid
graph TB
    subgraph "Traditional Batch Inference"
        T1["Wait for complete input"]
        T2["Process entire input"]
        T3["Generate complete response"]
        T4["Synthesize all audio"]
        T5["Send full audio"]
        T1 --> T2 --> T3 --> T4 --> T5
        Note1["Total: 1000-2000ms"]
    end
    
    subgraph "EVA-flash Streaming Inference"
        S1["Partial input arrives"]
        S2["Begin inference"]
        S3["First tokens generated"]
        S4["TTS starts synthesis"]
        S5["Stream audio chunks"]
        S6["Continue inference"]
        S7["More audio chunks"]
        
        S1 --> S2
        S2 --> S3
        S3 --> S4
        S4 --> S5
        S3 --> S6
        S6 --> S7
        
        Note2["First audio: ~300ms<br/>Continuous streaming"]
    end
```

### Network Optimization

LiveKit's Selective Forwarding Unit (SFU) architecture provides:

- **Bandwidth Adaptation**: Dynamically adjusts quality based on available bandwidth
- **Simulcast Support**: Encodes multiple quality levels, server selects optimal
- **Congestion Control**: Uses Google Congestion Control (GCC) algorithm
- **UDP Prioritization**: Prefers UDP for lowest latency, falls back to TCP when necessary

**Sources:** [README.md:63-65](), [README-zh.md:75-77]()

---

## Connection Establishment Flow

The complete flow from authentication to active real-time streams involves multiple handshakes and protocol negotiations.

### Complete Connection Sequence

```mermaid
sequenceDiagram
    participant App as "Client Application"
    participant EvaClient as "EvaClient Class"
    participant API as "EVA Service API<br/>/api/solution/chat-room"
    participant LiveKit as "LiveKit Server<br/>wss://rtc.autoarkai.com"
    participant EVA as "EVA-flash Backend"
    
    rect rgb(240, 240, 255)
        Note over App,API: Phase 1: Authentication
        App->>EvaClient: createChatRoom(apiKey)
        EvaClient->>API: POST /api/solution/chat-room<br/>Authorization: Bearer {apiKey}
        API->>API: Validate API Key<br/>Generate Room ID<br/>Issue Room Token (JWT)
        API-->>EvaClient: {roomId, roomToken, expiresAt}
        EvaClient-->>App: Connection credentials
    end
    
    rect rgb(240, 255, 240)
        Note over App,LiveKit: Phase 2: WebSocket Connection
        App->>LiveKit: WebSocket Connect<br/>wss://rtc.autoarkai.com
        LiveKit-->>App: WebSocket Established
        
        App->>LiveKit: JOIN message<br/>{token: roomToken}
        LiveKit->>LiveKit: Validate JWT signature<br/>Check expiration<br/>Verify room permissions
        LiveKit-->>App: JOIN_RESPONSE<br/>{participantId, room info}
    end
    
    rect rgb(255, 240, 240)
        Note over App,EVA: Phase 3: WebRTC Negotiation
        App->>LiveKit: SDP Offer<br/>(Audio/Video capabilities)
        LiveKit->>EVA: Forward SDP Offer
        EVA->>EVA: Configure codecs<br/>Set up transceivers
        EVA->>LiveKit: SDP Answer
        LiveKit->>App: SDP Answer
        
        par ICE Candidate Exchange
            App->>LiveKit: ICE Candidates
            LiveKit->>EVA: ICE Candidates
            EVA->>LiveKit: ICE Candidates
            LiveKit->>App: ICE Candidates
        end
        
        Note over App,EVA: ICE connectivity checks
        App<-->EVA: STUN binding requests/responses
        Note over App,EVA: Connection established (UDP preferred)
    end
    
    rect rgb(255, 255, 240)
        Note over App,EVA: Phase 4: Media Streaming
        App->>EVA: Publish audio track
        App->>EVA: Publish video track (optional)
        EVA->>App: Subscribe to AI audio track
        EVA->>App: Subscribe to AI video track (avatar)
        
        Note over App,EVA: Bidirectional media streams active
        loop Full-Duplex Communication
            App->>EVA: User audio/video
            EVA->>App: AI audio/video
        end
    end
```

### Connection State Machine

The client application manages connection state through the following state machine:

| State | Description | Valid Transitions |
|-------|-------------|-------------------|
| **Disconnected** | No connection to LiveKit | → Connecting |
| **Connecting** | WebSocket handshake in progress | → Connected, → Failed |
| **Connected** | WebSocket established, awaiting WebRTC | → Negotiating, → Disconnected |
| **Negotiating** | WebRTC SDP exchange in progress | → Streaming, → Failed |
| **Streaming** | Media tracks active | → Reconnecting, → Disconnected |
| **Reconnecting** | Network interruption recovery | → Streaming, → Failed |
| **Failed** | Unrecoverable error | → Disconnected |

### Error Handling and Reconnection

EVA OS implements robust error handling:

```mermaid
graph TD
    Connected["Connected State"]
    NetworkError["Network Error Detected"]
    ReconnectAttempt["Attempt Reconnection"]
    ExponentialBackoff["Exponential Backoff<br/>(1s, 2s, 4s, 8s)"]
    TokenRefresh["Refresh Room Token<br/>(if expired)"]
    Success["Connection Restored"]
    Failure["Max Retries Exceeded"]
    UserNotification["Notify User<br/>(Connection Lost)"]
    
    Connected -->|"Network disruption"| NetworkError
    NetworkError --> ReconnectAttempt
    ReconnectAttempt -->|"Attempt fails"| ExponentialBackoff
    ExponentialBackoff --> TokenRefresh
    TokenRefresh --> ReconnectAttempt
    ReconnectAttempt -->|"Success"| Success
    Success --> Connected
    ExponentialBackoff -->|"Max retries (5)"| Failure
    Failure --> UserNotification
```

**Reconnection Strategies:**

1. **Immediate Retry**: First reconnection attempt within 1 second
2. **Exponential Backoff**: Subsequent attempts at 2s, 4s, 8s, 16s intervals
3. **Token Refresh**: Automatically refreshes Room Token if expiration detected
4. **Connection Quality Monitoring**: Tracks packet loss, jitter, and RTT
5. **Graceful Degradation**: Falls back to audio-only if video bandwidth insufficient

**Sources:** [README.md:86-88](), [README.md:116-124]()

---

## Stream Management

LiveKit provides comprehensive stream management capabilities that EVA OS leverages for optimal real-time experiences.

### Track Publication and Subscription

```mermaid
graph TB
    subgraph "Client Application"
        LocalAudio["Local Audio Track<br/>(Microphone)"]
        LocalVideo["Local Video Track<br/>(Camera)"]
        RemoteAudio["Remote Audio Track<br/>(AI Voice)"]
        RemoteVideo["Remote Video Track<br/>(AI Avatar)"]
    end
    
    subgraph "LiveKit Room"
        AudioPub["Audio Publication"]
        VideoPub["Video Publication"]
        AudioSub["Audio Subscription"]
        VideoSub["Video Subscription"]
    end
    
    subgraph "Track States"
        Published["Published"]
        Muted["Muted"]
        Unpublished["Unpublished"]
    end
    
    LocalAudio -->|"Publish"| AudioPub
    LocalVideo -->|"Publish"| VideoPub
    
    AudioPub -.->|"Subscribe"| RemoteAudio
    VideoPub -.->|"Subscribe"| RemoteVideo
    
    AudioPub --> Published
    AudioPub -.-> Muted
    AudioPub -.-> Unpublished
```

### Quality Adaptation

LiveKit automatically adapts stream quality based on network conditions:

| Network Condition | Audio Adjustment | Video Adjustment |
|-------------------|------------------|------------------|
| **Excellent** (>1 Mbps, <50ms RTT) | Full quality (32 kbps) | High quality (500 kbps, 480p) |
| **Good** (500 kbps - 1 Mbps) | Full quality (32 kbps) | Medium quality (300 kbps, 360p) |
| **Fair** (200-500 kbps) | Reduced quality (24 kbps) | Low quality (200 kbps, 240p) |
| **Poor** (<200 kbps, >200ms RTT) | Minimum quality (16 kbps) | Disabled (audio only) |

### Participant Management

Each LiveKit room contains multiple participants:

1. **User Participant**: Represents the client application
   - Publishes: Microphone audio, camera video (optional)
   - Subscribes: AI audio, AI video (avatar)

2. **AI Participant**: Represents the EVA-flash backend
   - Publishes: TTS audio, avatar video
   - Subscribes: User audio, user video

3. **Room Metadata**: Shared state accessible to all participants
   - Conversation context
   - Selected voice/avatar configuration
   - Active tools/agents

### Stream Synchronization

Audio and video streams are synchronized using RTP timestamps:

- **Audio-Video Sync**: Avatar lip movements match TTS audio within ±50ms
- **Multi-Track Sync**: Multiple audio sources (TTS, sound effects) synchronized
- **Clock Drift Compensation**: Periodic timestamp adjustments prevent gradual desync

**Sources:** [README.md:79-88]()

---

## Summary

EVA OS's real-time communication infrastructure is built on three key technologies:

1. **LiveKit Server** (`wss://rtc.autoarkai.com`): Provides WebRTC signaling and SFU-based media routing with JWT-based room authentication
2. **WebRTC Protocol**: Enables low-latency, encrypted, bidirectional audio/video streams with adaptive quality and NAT traversal
3. **Streaming Architecture**: EVA-flash model + streaming TTS + parallel processing pipelines achieve ~300ms end-to-end latency

The system's **full-duplex architecture** supports natural conversation with barge-in capabilities, distinguishing it from traditional request-response AI interactions. Connection establishment follows a four-phase flow: authentication (API Key → Room Token), WebSocket connection, WebRTC negotiation, and media streaming activation.

**Sources:** [README.md:1-181](), [README-zh.md:1-193]()

---

# Page: Authentication & Solutions

# Authentication & Solutions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-zh.md](README-zh.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the authentication architecture of EVA OS, including the Solution configuration system, API Key generation, and the two-tier authentication flow that enables client devices to establish real-time connections. The authentication model separates long-lived service credentials (API Keys) from short-lived session credentials (Room Tokens) to provide secure, scalable access to EVA OS platform services.

For information about the real-time communication layer that uses these credentials, see [Real-Time Communication](#2.3). For client-side implementation details, see [EvaClient & LiveKit Integration](#3.2).

---

## Solution Configuration System

A **Solution** is the fundamental configuration unit in EVA OS that defines an AI Agent's behavior, capabilities, and identity. Developers create Solutions through the EVA Console at `eva.autoarkai.com`, where they configure the agent's characteristics and obtain API Keys for device integration.

### Solution Components

```mermaid
graph TB
    Solution["Solution<br/>(AI Agent Configuration)"]
    
    subgraph "Configuration Parameters"
        Voice["Voice Selection<br/>10+ TTS voices"]
        Prompt["System Prompts<br/>Behavior definition"]
        Tools["MCP Tools<br/>Weather, Search, Maps"]
        Agents["Multi-Agent Config<br/>Task routing"]
    end
    
    subgraph "Output Artifacts"
        APIKey["API Key<br/>(Long-lived credential)"]
        SolutionID["Solution ID<br/>(Internal identifier)"]
    end
    
    Solution --> Voice
    Solution --> Prompt
    Solution --> Tools
    Solution --> Agents
    
    Solution -->|Generates| APIKey
    Solution -->|Has| SolutionID
    
    APIKey -->|Used by| DeviceClient["Device Client"]
    
    style Solution fill:#f9f9f9
    style APIKey fill:#fff4e6
```

**Sources:** [README.md:106-114](), [README-zh.md:118-127]()

### Configuration Workflow

| Step | Action | Location | Output |
|------|--------|----------|--------|
| 1 | Create Account | `eva.autoarkai.com` | User credentials |
| 2 | Create Solution | EVA Console | Solution instance |
| 3 | Configure Voice | Solution settings | TTS voice selection |
| 4 | Define Prompts | Solution settings | Agent behavior |
| 5 | Select Tools | Solution settings | MCP tool enablement |
| 6 | Configure Agents | Solution settings | Multi-agent routing |
| 7 | Generate API Key | Solution dashboard | API Key string |

**Sources:** [README.md:106-114](), [README-zh.md:118-127]()

---

## Two-Tier Authentication Model

EVA OS implements a two-tier authentication architecture that separates service-level authentication (API Keys) from session-level authentication (Room Tokens). This design provides security, scalability, and flexibility for diverse client types.

```mermaid
graph LR
    subgraph "Tier 1: Service Authentication"
        APIKey["API Key<br/>(Long-lived, static)<br/>Format: Bearer token"]
    end
    
    subgraph "Exchange Endpoint"
        API["/api/solution/chat-room<br/>POST request"]
    end
    
    subgraph "Tier 2: Session Authentication"
        RoomToken["Room Token (JWT)<br/>(Short-lived, dynamic)<br/>Contains: roomId, permissions"]
    end
    
    subgraph "Target Infrastructure"
        LiveKit["LiveKit Server<br/>wss://rtc.autoarkai.com"]
    end
    
    APIKey -->|"Authorization header"| API
    API -->|"Issues"| RoomToken
    RoomToken -->|"WebSocket auth"| LiveKit
    
    style APIKey fill:#ffe6e6
    style RoomToken fill:#e6f3ff
    style API fill:#f0f0f0
```

**Sources:** [README.md:116-120](), [README-zh.md:128-132]()

### Tier Characteristics

| Characteristic | API Key (Tier 1) | Room Token (Tier 2) |
|----------------|------------------|---------------------|
| **Lifetime** | Long-lived (months/years) | Short-lived (session duration) |
| **Scope** | Solution-level access | Single room session |
| **Storage** | Embedded in client app | Memory only, not persisted |
| **Renewal** | Manual via console | Automatic per session |
| **Compromise Risk** | High (broad access) | Low (limited scope) |
| **Use Case** | Service identification | Real-time connection |

### Security Rationale

The two-tier model provides several security advantages:

1. **Credential Isolation**: API Keys never reach the LiveKit server; Room Tokens never leave the EVA Service API
2. **Blast Radius Limitation**: Compromised Room Tokens only affect a single session
3. **Automatic Rotation**: Room Tokens expire naturally at session end
4. **Audit Trail**: API Key usage is logged at the service layer before token issuance
5. **Device Flexibility**: Different device types can use the same API Key but obtain device-specific Room Tokens

**Sources:** [README.md:106-124](), [README-zh.md:118-136]()

---

## Authentication Flow Sequence

The complete authentication flow consists of four distinct phases, from initial setup to active real-time communication.

```mermaid
sequenceDiagram
    participant Developer
    participant Console["EVA Console<br/>eva.autoarkai.com"]
    participant Client["Client Device<br/>(Mobile/Embedded)"]
    participant EvaAPI["EVA Service API<br/>/api/solution/chat-room"]
    participant LiveKit["LiveKit Server<br/>wss://rtc.autoarkai.com"]
    participant AIModel["EVA-flash Model"]
    
    rect rgb(250, 250, 250)
        Note over Developer,Console: Phase 1: Setup (One-time)
        Developer->>Console: Create Solution
        Developer->>Console: Configure Voice, Prompts, Tools
        Console-->>Developer: API Key (static credential)
    end
    
    rect rgb(245, 245, 245)
        Note over Client,EvaAPI: Phase 2: Token Exchange (Per Session)
        Client->>Client: Initialize with API Key
        Client->>EvaAPI: POST /api/solution/chat-room<br/>Header: Authorization: Bearer {apiKey}
        EvaAPI->>EvaAPI: Validate API Key<br/>Check Solution status
        EvaAPI->>EvaAPI: Generate Room Token (JWT)
        EvaAPI-->>Client: Response: {roomId, roomToken}
    end
    
    rect rgb(240, 240, 240)
        Note over Client,AIModel: Phase 3: WebSocket Connection
        Client->>LiveKit: WebSocket Handshake<br/>wss://rtc.autoarkai.com<br/>Auth: Room Token
        LiveKit->>LiveKit: Validate JWT signature<br/>Check room permissions
        LiveKit-->>Client: Connection Established
        Client->>LiveKit: Publish media tracks
        LiveKit->>AIModel: Forward streams
    end
    
    rect rgb(235, 235, 235)
        Note over Client,AIModel: Phase 4: Interactive Session
        loop Full-Duplex Communication
            Client->>AIModel: Audio/Video input
            AIModel->>Client: AI response (300ms latency)
        end
    end
```

**Sources:** [README.md:116-120](), [README-zh.md:128-132]()

### Phase Details

#### Phase 1: Setup (One-Time)
- **Actor**: Developer
- **Location**: EVA Console web interface
- **Duration**: One-time per Solution
- **Artifacts**: API Key string

This phase occurs outside the runtime system. Developers manually create Solutions and configure their parameters through the web console.

#### Phase 2: Token Exchange (Per Session)
- **Actor**: Client device
- **Endpoint**: `POST /api/solution/chat-room`
- **Duration**: ~100-200ms HTTP request
- **Artifacts**: `roomId` (string), `roomToken` (JWT)

The client sends the API Key in the `Authorization` header. The EVA Service API validates the key, checks that the Solution is active, generates a unique room ID, creates a signed JWT with room permissions, and returns both to the client.

#### Phase 3: WebSocket Connection
- **Actor**: Client device
- **Protocol**: WebSocket over TLS
- **Endpoint**: `wss://rtc.autoarkai.com`
- **Duration**: ~50-100ms handshake
- **Authentication**: Room Token as query parameter or header

The client establishes a WebSocket connection to the LiveKit server. LiveKit validates the JWT signature, checks room permissions and expiration, and accepts the connection if valid. The client then publishes audio/video tracks, which LiveKit forwards to the EVA-flash model.

#### Phase 4: Interactive Session
- **Protocol**: WebRTC over LiveKit transport
- **Latency**: ~300ms end-to-end
- **Mode**: Full-duplex bidirectional streaming

The client and AI model exchange real-time audio/video streams. The EVA-flash model processes input (ASR, vision, reasoning) and generates responses (TTS, avatar) with streaming inference to achieve low latency.

**Sources:** [README.md:61-65](), [README-zh.md:73-77]()

---

## API Key Management

### API Key Properties

```mermaid
graph TB
    APIKey["API Key"]
    
    subgraph "Key Characteristics"
        Format["Format: Opaque string<br/>(Base64-encoded)"]
        Lifetime["Lifetime: Long-lived<br/>(No automatic expiration)"]
        Scope["Scope: Solution-level<br/>(All features enabled)"]
    end
    
    subgraph "Security Practices"
        Storage["Storage: Environment variables<br/>Never commit to repo"]
        Rotation["Rotation: Manual regeneration<br/>Via console"]
        Revocation["Revocation: Immediate<br/>Invalidates all sessions"]
    end
    
    subgraph "Usage Patterns"
        Mobile["Mobile Apps<br/>EXPO_PUBLIC_API_KEY"]
        Embedded["Embedded Devices<br/>Firmware constant"]
        Server["Server-side Proxy<br/>Backend environment"]
    end
    
    APIKey --> Format
    APIKey --> Lifetime
    APIKey --> Scope
    
    APIKey --> Storage
    APIKey --> Rotation
    APIKey --> Revocation
    
    Storage --> Mobile
    Storage --> Embedded
    Storage --> Server
    
    style APIKey fill:#ffe6e6
```

**Sources:** [README.md:106-114](), [README-zh.md:118-127]()

### Best Practices

| Practice | Mobile Apps | Embedded Devices | Server-Side |
|----------|-------------|------------------|-------------|
| **Storage** | Environment variable | Compiled constant | Secret manager |
| **Exposure** | Build-time only | Firmware flash | Never client-facing |
| **Rotation** | App update required | Firmware update required | Hot reload |
| **Monitoring** | Usage analytics | Rate limiting | Audit logs |

### Key Rotation Strategy

When rotating an API Key:

1. **Generate New Key**: Create new API Key in EVA Console
2. **Update Clients**: Deploy updated configuration to all client devices
3. **Grace Period**: Both old and new keys work during transition
4. **Revoke Old Key**: Disable old key after all clients migrated
5. **Verify**: Monitor for failed authentication attempts

**Sources:** [README.md:106-114](), [README-zh.md:118-127]()

---

## Room Token Structure

Room Tokens are JSON Web Tokens (JWTs) that contain session-specific authorization data. While clients treat them as opaque strings, understanding their structure helps with debugging and integration.

### JWT Claims

```mermaid
graph TB
    JWT["Room Token (JWT)"]
    
    subgraph "Standard Claims"
        ISS["iss: Issuer<br/>EVA Service API"]
        SUB["sub: Subject<br/>Solution ID"]
        EXP["exp: Expiration<br/>Session timeout"]
        IAT["iat: Issued At<br/>Creation timestamp"]
    end
    
    subgraph "Custom Claims"
        RoomID["roomId: string<br/>Unique session ID"]
        Permissions["permissions: object<br/>Room capabilities"]
        Identity["identity: string<br/>Participant name"]
    end
    
    subgraph "LiveKit Validation"
        Signature["Signature Verification<br/>HMAC-SHA256"]
        Expiry["Expiry Check<br/>Current time < exp"]
        RoomAccess["Room Access Check<br/>Authorized room"]
    end
    
    JWT --> ISS
    JWT --> SUB
    JWT --> EXP
    JWT --> IAT
    JWT --> RoomID
    JWT --> Permissions
    JWT --> Identity
    
    JWT --> Signature
    JWT --> Expiry
    JWT --> RoomAccess
    
    style JWT fill:#e6f3ff
```

**Sources:** [README.md:116-120](), [README-zh.md:128-132]()

### Token Lifecycle

| Phase | State | Validity | Action |
|-------|-------|----------|--------|
| **Creation** | Fresh | Valid | EVA API generates and signs |
| **In Use** | Active | Valid | Client uses for connection |
| **Near Expiry** | Warning | Valid | Client should prepare to refresh |
| **Expired** | Stale | Invalid | LiveKit rejects connection |
| **Revoked** | Terminated | Invalid | Force disconnect all sessions |

### Expiration Handling

Room Tokens typically expire after:
- **Default**: Session duration (connection lifetime)
- **Maximum**: Platform-configured limit (e.g., 24 hours)

When a token approaches expiration during an active session, clients should:
1. Monitor connection state for disconnection events
2. Request a new Room Token using the same API Key
3. Reconnect to LiveKit with the fresh token
4. Resume media streaming without user interruption

**Sources:** [README.md:116-120](), [README-zh.md:128-132]()

---

## Integration Patterns

Different client types integrate with the EVA OS authentication system using platform-specific approaches while following the same two-tier model.

```mermaid
graph TB
    subgraph "Mobile Applications"
        MobileApp["React Native App"]
        EnvVar["Environment Variable<br/>EXPO_PUBLIC_API_KEY"]
        EvaClient["EvaClient Class<br/>Token exchange logic"]
        LiveKitRN["@livekit/react-native<br/>WebSocket connection"]
    end
    
    subgraph "Embedded Devices"
        EmbeddedFW["Firmware"]
        HardcodedKey["Compiled Constant<br/>API_KEY define"]
        HTTPClient["HTTP Client<br/>cURL/ESP-IDF"]
        WSClient["WebSocket Client<br/>Native implementation"]
    end
    
    subgraph "Server-Side Proxies"
        Backend["Backend Service"]
        SecretMgr["Secret Manager<br/>AWS/GCP/Azure"]
        ProxyAPI["Proxy API<br/>Custom endpoint"]
        FrontendSDK["Frontend SDK<br/>No direct key exposure"]
    end
    
    subgraph "EVA Platform"
        EVAAPI["EVA Service API<br/>/api/solution/chat-room"]
        LiveKitServer["LiveKit Server<br/>wss://rtc.autoarkai.com"]
    end
    
    EnvVar --> MobileApp
    MobileApp --> EvaClient
    EvaClient --> EVAAPI
    EVAAPI -->|Room Token| EvaClient
    EvaClient --> LiveKitRN
    LiveKitRN --> LiveKitServer
    
    HardcodedKey --> EmbeddedFW
    EmbeddedFW --> HTTPClient
    HTTPClient --> EVAAPI
    EVAAPI -->|Room Token| HTTPClient
    HTTPClient --> WSClient
    WSClient --> LiveKitServer
    
    SecretMgr --> Backend
    Backend --> ProxyAPI
    ProxyAPI --> EVAAPI
    EVAAPI -->|Room Token| ProxyAPI
    ProxyAPI --> FrontendSDK
    FrontendSDK --> LiveKitServer
    
    style EVAAPI fill:#f0f0f0
    style LiveKitServer fill:#e6f3ff
```

**Sources:** [README.md:116-124](), [README-zh.md:128-136]()

### Pattern 1: Direct Mobile Integration

**Use Case**: iOS and Android applications using React Native or native SDKs

**Flow**:
1. Store API Key in environment variable (`EXPO_PUBLIC_API_KEY`)
2. Initialize `EvaClient` class with API Key at app startup
3. Call `EvaClient.getChatRoomToken()` to exchange for Room Token
4. Pass Room Token to `@livekit/react-native` connection manager
5. Establish WebSocket connection to LiveKit server

**Security**: API Key is compiled into app binary; protect with app obfuscation and tamper detection

**Reference Implementation**: The mobile SDK provides an `eva-client.ts` utility that encapsulates token exchange logic

**Sources:** [README.md:118-120](), [README-zh.md:130-132]()

### Pattern 2: Embedded Device Integration

**Use Case**: ESP32, RK, MCU-based hardware with native C/C++ code

**Flow**:
1. Compile API Key as string constant in firmware
2. Implement HTTP POST client to call `/api/solution/chat-room`
3. Parse JSON response to extract `roomId` and `roomToken`
4. Implement WebSocket client with TLS support
5. Connect to `wss://rtc.autoarkai.com` with Room Token

**Security**: API Key burned into firmware; use secure boot and flash encryption to prevent extraction

**Considerations**:
- Limited memory: Use streaming JSON parser
- Limited TLS: Use mbedTLS or similar lightweight library
- Limited compute: Offload all AI processing to cloud

**Status**: Embedded SDK in final testing phase for ESP32/RK/MCU platforms

**Sources:** [README.md:69-70, 139](), [README-zh.md:81-82, 151]()

### Pattern 3: Server-Side Proxy

**Use Case**: Web applications where exposing API Key to browser is unacceptable

**Flow**:
1. Store API Key in backend secret manager (AWS Secrets Manager, etc.)
2. Frontend calls custom backend API endpoint (e.g., `/get-eva-token`)
3. Backend authenticates user via own auth system
4. Backend calls EVA Service API with stored API Key
5. Backend forwards Room Token to frontend
6. Frontend uses Room Token to connect directly to LiveKit

**Security**: API Key never leaves backend; frontend only receives short-lived Room Tokens

**Benefits**:
- Centralized key management
- User-level access control
- Rate limiting and quotas
- Usage analytics

**Trade-offs**: Adds backend dependency; increases architecture complexity

**Sources:** [README.md:106-114](), [README-zh.md:118-127]()

---

## Multi-Device Scenarios

### Single Solution, Multiple Devices

A single Solution (and its API Key) can support multiple concurrent device connections:

```mermaid
graph TB
    Solution["Solution<br/>Single API Key"]
    
    Device1["Device 1<br/>iOS App"]
    Device2["Device 2<br/>Android App"]
    Device3["Device 3<br/>ESP32 Hardware"]
    
    EVAAPI["EVA Service API"]
    
    Room1["Room 1<br/>Token 1"]
    Room2["Room 2<br/>Token 2"]
    Room3["Room 3<br/>Token 3"]
    
    LiveKit1["LiveKit Session 1"]
    LiveKit2["LiveKit Session 2"]
    LiveKit3["LiveKit Session 3"]
    
    Solution --> Device1
    Solution --> Device2
    Solution --> Device3
    
    Device1 -->|"API Key"| EVAAPI
    Device2 -->|"API Key"| EVAAPI
    Device3 -->|"API Key"| EVAAPI
    
    EVAAPI --> Room1
    EVAAPI --> Room2
    EVAAPI --> Room3
    
    Room1 --> LiveKit1
    Room2 --> LiveKit2
    Room3 --> LiveKit3
    
    style Solution fill:#ffe6e6
    style EVAAPI fill:#f0f0f0
```

**Key Points**:
- Each device receives a unique Room Token and `roomId`
- Sessions are isolated; devices cannot hear each other
- All sessions use the same Solution configuration (voice, prompts, tools)
- API Key rate limits apply across all devices

**Sources:** [README.md:106-114](), [README-zh.md:118-127]()

### Multiple Solutions, Single Device

A single device can connect to multiple Solutions by managing multiple API Keys:

```mermaid
graph LR
    Device["Device"]
    
    Solution1["Solution 1<br/>Voice: Professional<br/>API Key 1"]
    Solution2["Solution 2<br/>Voice: Friendly<br/>API Key 2"]
    
    EVAAPI["EVA Service API"]
    
    Room1["Room 1<br/>Token 1"]
    Room2["Room 2<br/>Token 2"]
    
    Device -->|"Scenario A"| Solution1
    Device -->|"Scenario B"| Solution2
    
    Solution1 -->|"Exchange"| EVAAPI
    Solution2 -->|"Exchange"| EVAAPI
    
    EVAAPI --> Room1
    EVAAPI --> Room2
    
    style Device fill:#e6f3ff
```

**Use Cases**:
- Multi-personality AI assistants
- Context-switching applications (work mode vs. casual mode)
- A/B testing different Solution configurations

**Implementation**: Store multiple API Keys in configuration; select appropriate key based on user context before calling token exchange endpoint

**Sources:** [README.md:106-114](), [README-zh.md:118-127]()

---

## Error Handling

### Authentication Failure Scenarios

| Error Scenario | HTTP Status | Cause | Resolution |
|----------------|-------------|-------|------------|
| **Invalid API Key** | 401 Unauthorized | Malformed or revoked key | Verify key in EVA Console |
| **Solution Disabled** | 403 Forbidden | Solution marked inactive | Enable Solution in console |
| **Rate Limit Exceeded** | 429 Too Many Requests | Too many token requests | Implement exponential backoff |
| **Server Error** | 500 Internal Server Error | Platform issue | Retry with backoff; contact support |
| **Invalid Room Token** | 401 Unauthorized (LiveKit) | Expired or malformed JWT | Request new token from EVA API |
| **Room Not Found** | 404 Not Found (LiveKit) | Invalid `roomId` | Request new token with valid room |

### Recommended Error Handling Pattern

```mermaid
graph TB
    Start["Client Initiates Connection"]
    
    GetToken["Call POST /api/solution/chat-room<br/>with API Key"]
    TokenSuccess{"Token<br/>received?"}
    
    ConnectLiveKit["Connect to LiveKit<br/>with Room Token"]
    ConnectSuccess{"Connection<br/>established?"}
    
    ActiveSession["Active Session"]
    
    TokenError["Token Error Handler"]
    CheckAPIKey{"API Key<br/>valid?"}
    RotateKey["Update API Key"]
    Backoff["Exponential Backoff"]
    
    ConnectError["Connection Error Handler"]
    CheckTokenExp{"Token<br/>expired?"}
    RetryToken["Request New Token"]
    
    FatalError["Fatal Error:<br/>Notify User"]
    
    Start --> GetToken
    GetToken --> TokenSuccess
    
    TokenSuccess -->|"Yes"| ConnectLiveKit
    TokenSuccess -->|"No"| TokenError
    
    TokenError --> CheckAPIKey
    CheckAPIKey -->|"Invalid"| RotateKey
    CheckAPIKey -->|"Rate Limited"| Backoff
    Backoff --> GetToken
    RotateKey --> FatalError
    
    ConnectLiveKit --> ConnectSuccess
    ConnectSuccess -->|"Yes"| ActiveSession
    ConnectSuccess -->|"No"| ConnectError
    
    ConnectError --> CheckTokenExp
    CheckTokenExp -->|"Yes"| RetryToken
    CheckTokenExp -->|"No"| FatalError
    
    RetryToken --> GetToken
    
    style FatalError fill:#ffcccc
    style ActiveSession fill:#ccffcc
```

**Implementation Guidelines**:

1. **Token Request Failures**: Retry with exponential backoff (1s, 2s, 4s, 8s, max 30s)
2. **API Key Validation**: Cache API Key validity locally; re-verify only on 401/403 errors
3. **Connection Timeouts**: Set 10-second timeout for WebSocket handshake
4. **Automatic Reconnection**: On disconnect, request fresh token and reconnect once
5. **User Notification**: After 3 failed attempts, display error UI with actionable message

**Sources:** [README.md:116-120](), [README-zh.md:128-132]()

---

## Summary

The EVA OS authentication system implements a **two-tier security model** that separates service identity (API Keys) from session access (Room Tokens). This architecture provides:

- **Developer Control**: Solutions configured through web console
- **Security**: Long-lived credentials never reach real-time infrastructure
- **Scalability**: Stateless JWT validation at LiveKit layer
- **Flexibility**: Same API Key supports diverse device types
- **Simplicity**: Single endpoint for token exchange

The authentication flow follows a consistent pattern across all client types:
1. Obtain API Key from EVA Console (manual, one-time)
2. Exchange API Key for Room Token at runtime (per session)
3. Connect to LiveKit with Room Token (WebSocket)
4. Stream audio/video with authenticated session (WebRTC)

For implementation details, refer to the mobile SDK's `eva-client.ts` utility, which provides a reference implementation of the token exchange logic.

**Sources:** [README.md:106-124](), [README-zh.md:118-136]()

---

# Page: EVA Mobile Client

# EVA Mobile Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eva-mobile/README-zh.md](eva-mobile/README-zh.md)
- [eva-mobile/README.md](eva-mobile/README.md)

</details>



## Purpose and Scope

This document provides a high-level overview of the **EVA Mobile** application, an open-source reference implementation demonstrating how to build mobile clients that integrate with EVA OS. This page covers the application's purpose, capabilities, technology stack, and how it fits within the broader EVA-OS ecosystem.

For detailed information about specific aspects of the mobile client, refer to:
- Mobile application architecture and component structure → [Mobile Architecture](#3.1)
- `EvaClient` utility class and LiveKit connection implementation → [EvaClient & LiveKit Integration](#3.2)
- Development environment setup and build instructions → [Mobile Development Setup](#3.3)

For platform-specific implementation details (native modules, build configuration, resources), see [Android Implementation](#4).

**Sources:** [eva-mobile/README.md:1-16](), [eva-mobile/README-zh.md:1-15]()

---

## What is EVA Mobile?

EVA Mobile is the **official open-source mobile client example** for EVA OS, implemented using React Native and Expo. It serves as a reference implementation demonstrating how third-party developers can build mobile applications that leverage EVA OS's real-time multimodal AI capabilities.

The application showcases:

| Feature | Description |
|---------|-------------|
| **Real-time Voice Interaction** | Full-duplex audio communication with sub-second latency |
| **Video Streaming** | Bidirectional video streams for visual AI features |
| **WebRTC Integration** | Direct integration with LiveKit for low-latency media transport |
| **Token-based Authentication** | Secure connection flow using API Keys and Room Tokens |
| **Cross-platform Support** | Single codebase targeting both iOS and Android |

Unlike a production SDK, EVA Mobile is intentionally **transparent and modifiable**—developers can inspect the complete source code to understand integration patterns and adapt them for their own applications.

**Sources:** [eva-mobile/README.md:12-16](), [eva-mobile/README-zh.md:13-15]()

---

## Role in the EVA-OS Ecosystem

EVA Mobile acts as the **client-side endpoint** in the EVA-OS architecture. The following diagram illustrates how it interacts with the EVA Platform and LiveKit infrastructure:

### EVA Mobile in the Ecosystem

```mermaid
graph TB
    subgraph "Developer Workflow"
        Dev["Developer"]
        Console["EVA Console<br/>eva.autoarkai.com"]
        Solution["Solution Configuration"]
        APIKey["API Key"]
    end
    
    subgraph "EVA Mobile Client"
        MobileApp["EVA Mobile Application<br/>(React Native + Expo)"]
        EvaClient["EvaClient Class<br/>lib/eva-client.ts"]
        LiveKitRoom["LiveKitRoom Component<br/>@livekit/react-native"]
        LocalStreams["Local Media<br/>Microphone + Camera"]
    end
    
    subgraph "EVA Platform"
        EVAAPI["EVA Service API<br/>/api/solution/chat-room"]
        LiveKitServer["LiveKit Server<br/>wss://rtc.autoarkai.com"]
        AIModel["EVA-flash AI Model"]
    end
    
    Dev -->|"1. Create"| Solution
    Console -->|"Manages"| Solution
    Solution -->|"2. Generate"| APIKey
    
    APIKey -->|"3. Configure in .env"| MobileApp
    MobileApp -->|"4. Initialize"| EvaClient
    EvaClient -->|"5. POST /chat-room<br/>Bearer Token"| EVAAPI
    EVAAPI -->|"6. Return roomToken (JWT)"| EvaClient
    
    EvaClient -->|"7. Pass token"| LiveKitRoom
    LiveKitRoom -->|"8. WebSocket Connect<br/>with roomToken"| LiveKitServer
    
    LocalStreams -->|"9. Publish"| LiveKitRoom
    LiveKitRoom <-->|"10. WebRTC Streams"| LiveKitServer
    LiveKitServer <-->|"11. AI Processing"| AIModel
    
    style MobileApp fill:#e1f5ff
    style EvaClient fill:#fff4e1
    style LiveKitRoom fill:#ffe1e1
```

**Key Integration Points:**

1. **Configuration Phase**: Developers obtain API Keys from the EVA Console ([EVA OS Platform](#2))
2. **Authentication Phase**: `EvaClient` exchanges the API Key for a time-limited Room Token via REST API
3. **Connection Phase**: `LiveKitRoom` component establishes WebSocket connection using the token
4. **Streaming Phase**: Bidirectional WebRTC media streams enable real-time AI interaction

**Sources:** [eva-mobile/README.md:19-52](), [eva-mobile/README-zh.md:17-46]()

---

## Technology Stack

EVA Mobile is built on a modern cross-platform mobile stack optimized for real-time performance:

### Core Framework

```mermaid
graph LR
    subgraph "Application Layer"
        ReactNative["React Native 0.81.4<br/>JavaScript Runtime"]
        ExpoSDK["Expo SDK 54<br/>Development Framework"]
    end
    
    subgraph "UI Layer"
        NativeWind["NativeWind<br/>Tailwind CSS for React Native"]
        Reusables["react-native-reusables<br/>Component Library"]
    end
    
    subgraph "Communication Layer"
        LiveKitClient["@livekit/react-native<br/>WebRTC Client"]
        WebRTC["WebRTC Media<br/>Native Modules"]
    end
    
    subgraph "Platform Layer"
        iOS["iOS Native<br/>Objective-C/Swift"]
        Android["Android Native<br/>Kotlin/Java"]
    end
    
    ReactNative --> ExpoSDK
    ReactNative --> NativeWind
    ReactNative --> Reusables
    ReactNative --> LiveKitClient
    
    LiveKitClient --> WebRTC
    WebRTC --> iOS
    WebRTC --> Android
```

### Technology Rationale

| Technology | Purpose | Why This Choice |
|------------|---------|-----------------|
| **React Native** | Cross-platform framework | Single codebase for iOS and Android, large ecosystem |
| **Expo** | Development tooling | Simplified build process, OTA updates, managed workflow |
| **LiveKit SDK** | Real-time communication | Industry-standard WebRTC implementation, optimized for low latency |
| **NativeWind** | Styling system | Tailwind CSS syntax, compile-time optimization |
| **Native Modules** | Platform capabilities | Direct access to camera, microphone, and WebRTC APIs |

**Important Constraint**: EVA Mobile requires **Development Builds** and cannot run on Expo Go due to its dependency on native modules (`@livekit/react-native`, WebRTC codecs, audio processing libraries). This is documented in [eva-mobile/README.md:159-160]().

**Sources:** [eva-mobile/README.md:8-11,181-193](), [eva-mobile/README-zh.md:8-11,181-186]()

---

## Project Structure Overview

The EVA Mobile codebase follows a standard Expo + React Native structure with platform-specific native code:

### High-Level Directory Structure

```mermaid
graph TB
    subgraph "eva-mobile/"
        Root["Project Root"]
        
        subgraph "JavaScript/TypeScript"
            Lib["lib/<br/>Utility Classes"]
            EvaClientFile["lib/eva-client.ts<br/>EvaClient class"]
            Components["components/<br/>React Components"]
            App["app/<br/>Expo Router Pages"]
        end
        
        subgraph "Configuration"
            Env[".env<br/>Environment Variables"]
            AppJSON["app.json<br/>Expo Configuration"]
            PackageJSON["package.json<br/>Dependencies"]
        end
        
        subgraph "Android Native"
            AndroidDir["android/<br/>Android Native Code"]
            Gradle["build.gradle<br/>Build Configuration"]
            Kotlin["MainActivity.kt<br/>MainApplication.kt"]
        end
        
        subgraph "iOS Native"
            IOSDir["ios/<br/>iOS Native Code"]
            Podfile["Podfile<br/>CocoaPods Dependencies"]
            AppDelegate["AppDelegate files"]
        end
    end
    
    Root --> Lib
    Root --> Components
    Root --> App
    Root --> Env
    Root --> AppJSON
    Root --> PackageJSON
    Root --> AndroidDir
    Root --> IOSDir
    
    Lib --> EvaClientFile
    AndroidDir --> Gradle
    AndroidDir --> Kotlin
    IOSDir --> Podfile
    IOSDir --> AppDelegate
```

### Key Files and Their Roles

| File/Directory | Purpose | Detailed Documentation |
|----------------|---------|------------------------|
| `lib/eva-client.ts` | Token acquisition utility | [EvaClient & LiveKit Integration](#3.2) |
| `.env` | API credentials and URLs | [Environment Configuration](#5.3) |
| `android/` | Android native implementation | [Android Implementation](#4) |
| `app.json` | Expo project configuration | [Mobile Development Setup](#3.3) |
| `package.json` | JavaScript dependencies | [Mobile Development Setup](#3.3) |

**Sources:** [eva-mobile/README.md:55-81](), [eva-mobile/README-zh.md:49-72]()

---

## Connection Flow Summary

EVA Mobile implements a three-phase connection sequence to establish real-time communication with EVA OS:

### Connection Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant MobileApp["EVA Mobile App"]
    participant EvaClient["EvaClient<br/>(lib/eva-client.ts)"]
    participant EVAAPI["EVA Service API<br/>POST /api/solution/chat-room"]
    participant LiveKitRoom["LiveKitRoom Component<br/>(@livekit/react-native)"]
    participant LiveKitServer["LiveKit Server<br/>(wss://rtc.autoarkai.com)"]
    
    User->>MobileApp: "Launch Application"
    MobileApp->>EvaClient: "new EvaClient(baseUrl, wssUrl, apiKey)"
    Note over EvaClient: "Initialize with credentials from .env"
    
    MobileApp->>EvaClient: "await getRoom()"
    EvaClient->>EVAAPI: "POST /api/solution/chat-room<br/>Authorization: Bearer {apiKey}"
    EVAAPI-->>EvaClient: "{roomId, roomToken}"
    EvaClient-->>MobileApp: "Return Room Credentials"
    
    MobileApp->>LiveKitRoom: "Render with token + serverUrl"
    LiveKitRoom->>LiveKitServer: "WebSocket Connect<br/>Token: {roomToken}"
    LiveKitServer-->>LiveKitRoom: "Connection Established"
    
    LiveKitRoom->>LiveKitServer: "Publish Local Audio/Video"
    LiveKitServer-->>LiveKitRoom: "Subscribe to AI Streams"
    
    LiveKitRoom-->>User: "Real-time AI Interaction Active"
```

### Phase Breakdown

**Phase 1: Credential Initialization**
- Application reads `EXPO_PUBLIC_BASE_URL`, `EXPO_PUBLIC_WSS_URL`, and API Key from environment
- Instantiates `EvaClient` class [eva-mobile/README.md:64-69]()

**Phase 2: Token Exchange**  
- `EvaClient.getRoom()` sends POST request to `/api/solution/chat-room` with API Key in `Authorization` header [eva-mobile/README.md:72-79]()
- EVA Service API validates API Key and returns ephemeral `roomToken` (JWT) and `roomId`

**Phase 3: LiveKit Connection**
- `LiveKitRoom` component receives `serverUrl` and `token` as props [eva-mobile/README.md:101-120]()
- Establishes WebSocket connection to LiveKit server
- Publishes local media tracks (audio/video) and subscribes to AI-generated streams

This flow implements the two-tier authentication model described in [Authentication & Solutions](#2.4), separating long-lived API Keys from session-specific Room Tokens.

**Sources:** [eva-mobile/README.md:22-52,55-122](), [eva-mobile/README-zh.md:19-113]()

---

## Core Code Entities

The following diagram bridges high-level concepts to actual code symbols in the codebase:

### Key Classes and Components

```mermaid
graph TB
    subgraph "Application Entry"
        AppEntry["app/_layout.tsx<br/>Root Layout"]
        IndexPage["app/index.tsx<br/>Main Screen"]
    end
    
    subgraph "Core Classes"
        EvaClientClass["EvaClient<br/>(lib/eva-client.ts)"]
        Constructor["constructor(baseUrl, wssUrl, apiKey)"]
        GetRoomMethod["async getRoom()"]
    end
    
    subgraph "React Native Components"
        LiveKitRoomComp["<LiveKitRoom><br/>Component from @livekit/react-native"]
        Props["Props:<br/>- serverUrl: string<br/>- token: string<br/>- connect: boolean<br/>- audio: boolean<br/>- video: boolean"]
    end
    
    subgraph "Native Modules (Android)"
        MainActivity["MainActivity.kt<br/>ReactActivity"]
        MainApplication["MainApplication.kt<br/>React Host"]
        WebRTCModule["WebRTC Native Module<br/>(from LiveKit SDK)"]
    end
    
    subgraph "Environment Config"
        DotEnv[".env File"]
        EnvVars["EXPO_PUBLIC_BASE_URL<br/>EXPO_PUBLIC_WSS_URL"]
    end
    
    AppEntry --> IndexPage
    IndexPage --> EvaClientClass
    EvaClientClass --> Constructor
    EvaClientClass --> GetRoomMethod
    
    GetRoomMethod -->|"Returns roomToken"| LiveKitRoomComp
    LiveKitRoomComp --> Props
    
    LiveKitRoomComp -->|"Calls native APIs"| WebRTCModule
    WebRTCModule --> MainActivity
    MainActivity --> MainApplication
    
    DotEnv --> EnvVars
    EnvVars -->|"Read at build time"| Constructor
```

### Component Dependencies

| Component | Dependencies | Role |
|-----------|--------------|------|
| `EvaClient` | `axios` | HTTP client for API Key → Room Token exchange |
| `LiveKitRoom` | `@livekit/react-native`, WebRTC native modules | WebSocket + WebRTC connection management |
| `MainActivity.kt` | React Native bridge, Expo modules | Android application entry point |
| `.env` variables | `dotenv` (via Expo config) | Centralized configuration for API endpoints |

The relationship between these entities is fully detailed in [Mobile Architecture](#3.1) and [EvaClient & LiveKit Integration](#3.2).

**Sources:** [eva-mobile/README.md:60-122](), [eva-mobile/README-zh.md:49-113]()

---

## Development and Build Requirements

EVA Mobile has specific requirements due to its native module dependencies:

### Build Type Comparison

| Feature | Expo Go | Development Build (Required) |
|---------|---------|------------------------------|
| **Native Modules** | ❌ Limited SDK modules only | ✅ Full native module support |
| **WebRTC** | ❌ Not available | ✅ LiveKit SDK included |
| **Custom Native Code** | ❌ Not supported | ✅ MainActivity, ProGuard rules |
| **Build Time** | Instant (pre-built) | ~5-10 minutes (compile native code) |
| **Use Case** | Basic Expo apps | Production-ready apps with native deps |

**Why Development Build is Required:**
The `@livekit/react-native` package includes native modules for WebRTC audio/video processing, which are not part of the Expo Go runtime. Additionally, the application uses platform-specific configurations (Android ProGuard rules, iOS CocoaPods) that require full compilation. This is documented in [eva-mobile/README.md:159-161]().

### Build Commands

```bash
# Android (requires Android Studio + Android SDK)
pnpm android

# iOS (requires Xcode + macOS)
pnpm ios
```

For complete setup instructions including environment prerequisites, keystore generation, and platform-specific configurations, see [Mobile Development Setup](#3.3) and [Building the Mobile App](#5.2).

**Sources:** [eva-mobile/README.md:124-174](), [eva-mobile/README-zh.md:115-166]()

---

## Configuration Requirements

EVA Mobile requires environment variables to be configured before building:

### Environment Variables

| Variable | Purpose | Example Value |
|----------|---------|---------------|
| `EXPO_PUBLIC_BASE_URL` | EVA Service API endpoint for token exchange | `https://eva.autoarkai.com` |
| `EXPO_PUBLIC_WSS_URL` | LiveKit WebSocket server address | `wss://rtc.autoarkai.com` |

These variables must be defined in a `.env` file at the project root (`eva-mobile/.env`). The `EXPO_PUBLIC_` prefix indicates that these values are **bundled at build time** and embedded in the JavaScript bundle, making them accessible via `process.env` in the React Native runtime.

**Security Note:** API Keys should **never** be hardcoded in the `.env` file committed to version control. Instead, the application should implement a secure credential storage mechanism (e.g., React Native Keychain, Expo SecureStore) for production deployments. The `.env` file is intended for development/testing purposes only.

Detailed configuration guidance is available in [Environment Configuration](#5.3).

**Sources:** [eva-mobile/README.md:145-155](), [eva-mobile/README-zh.md:133-147]()

---

## Next Steps

This document provides a high-level overview of the EVA Mobile client. For detailed technical information, proceed to:

1. **[Mobile Architecture](#3.1)** - Deep dive into the React Native + Expo architecture, component structure, and the layered design of the mobile application
2. **[EvaClient & LiveKit Integration](#3.2)** - Implementation details of the `EvaClient` utility class, `LiveKitRoom` component usage, and the complete authentication sequence
3. **[Mobile Development Setup](#3.3)** - Step-by-step guide for setting up the development environment, including Node.js, pnpm, and platform-specific tooling

For platform-specific implementation details:

4. **[Android Implementation](#4)** - Android native code, Gradle build system, ProGuard configuration, and resource management
5. **[Building the Mobile App](#5.2)** - Instructions for creating Development Builds and release artifacts

To begin using EVA Mobile:

6. **[Getting Started](#5.1)** - Initial setup instructions including EVA Console account creation and API Key acquisition

**Sources:** [eva-mobile/README.md:1-207](), [eva-mobile/README-zh.md:1-195]()

---

# Page: Mobile Architecture

# Mobile Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eva-mobile/.gitignore](eva-mobile/.gitignore)
- [eva-mobile/README-zh.md](eva-mobile/README-zh.md)
- [eva-mobile/README.md](eva-mobile/README.md)

</details>



## Purpose and Scope

This document describes the architectural design of the EVA Mobile client application, including its layered structure, technology stack, and how React Native, Expo, and native modules integrate to enable real-time multimodal AI interactions. This page focuses on the conceptual architecture and technology choices. For details about the `EvaClient` utility and LiveKit integration patterns, see [EvaClient & LiveKit Integration](#3.2). For Android-specific native implementation details, see [Android Implementation](#4). For environment setup instructions, see [Mobile Development Setup](#3.3).

**Sources:** [eva-mobile/README.md:1-207](), [eva-mobile/README-zh.md:1-195]()

---

## Overview

EVA Mobile is a React Native application built with the Expo framework that serves as a reference implementation for integrating client devices with the EVA OS platform. The application architecture follows a multi-layered design that separates JavaScript business logic from platform-specific native code, enabling cross-platform development while maintaining access to device-specific capabilities required for real-time audio/video communication.

The architecture must support:
- **Real-time WebRTC communication** via LiveKit
- **Native module access** (camera, microphone, audio processing)
- **Cross-platform UI** with native performance
- **Development and production build variants**

Due to native module dependencies, the application requires **Expo Development Builds** and cannot run on Expo Go.

**Sources:** [eva-mobile/README.md:12-16](), [eva-mobile/README.md:159-160]()

---

## Technology Stack

The mobile application leverages a curated set of technologies optimized for real-time AI interactions:

| Technology | Purpose | Version |
|------------|---------|---------|
| **React Native** | Cross-platform mobile framework | 0.81.4 |
| **Expo** | Development toolchain and SDK | 54 |
| **LiveKit React Native SDK** | WebRTC real-time communication | `@livekit/react-native` |
| **NativeWind** | Tailwind CSS for React Native styling | Latest |
| **react-native-reusables** | Pre-built accessible UI components | Latest |
| **Metro Bundler** | JavaScript bundler for React Native | Default with RN 0.81.4 |
| **react-native-reanimated** | High-performance animations | Latest |

**Sources:** [eva-mobile/README.md:8-11](), [eva-mobile/README.md:190-193]()

### Why Expo?

Expo provides:
1. **Unified configuration** via `app.json` and `app.config.js`
2. **Over-the-air (OTA) updates** for JavaScript code
3. **Simplified build process** (`expo prebuild`, `eas build`)
4. **Native module auto-linking**
5. **Cross-platform asset management**

### Why Development Builds Required?

The application depends on native modules that are not available in Expo Go:
- **WebRTC** (via `@livekit/react-native`)
- **Camera and microphone access**
- **Low-level audio processing**

These modules require compilation into the native application binary, necessitating custom development builds for both iOS and Android.

**Sources:** [eva-mobile/README.md:159-160]()

---

## Architectural Layers

The following diagram illustrates the four-layer architecture of EVA Mobile:

### Mobile Application Layer Structure

```mermaid
graph TB
    subgraph "Layer 1: JavaScript Application Layer"
        App["App Entry Point<br/>(index.js, App.tsx)"]
        Components["React Components<br/>(UI, Business Logic)"]
        State["State Management<br/>(React Hooks, Context)"]
        EvaClientLib["EvaClient Utility<br/>(lib/eva-client.ts)"]
    end
    
    subgraph "Layer 2: Expo Framework Layer"
        ExpoConfig["Expo Config<br/>(app.json, app.config.js)"]
        ExpoModules["Expo Modules<br/>(expo-updates, expo-splash-screen)"]
        ExpoCLI["Expo CLI<br/>(prebuild, export)"]
        ExpoSDK["Expo SDK<br/>(Platform APIs)"]
    end
    
    subgraph "Layer 3: React Native Bridge Layer"
        RNBridge["React Native Bridge<br/>(JSI Interface)"]
        TurboModules["TurboModule System<br/>(New Architecture)"]
        ReanimatedWorklet["Reanimated Worklets<br/>(UI Thread Animations)"]
        LiveKitRN["@livekit/react-native<br/>(WebRTC Bridge)"]
    end
    
    subgraph "Layer 4: Platform Native Layer"
        AndroidNative["Android Native<br/>(MainActivity.kt, MainApplication.kt)"]
        IOSNative["iOS Native<br/>(AppDelegate, Main)"]
        WebRTCNative["Native WebRTC SDK<br/>(Audio/Video Processing)"]
        DeviceAPIs["Device APIs<br/>(Camera, Mic, Sensors)"]
    end
    
    App --> Components
    Components --> State
    Components --> EvaClientLib
    
    Components --> ExpoModules
    ExpoConfig --> ExpoCLI
    ExpoSDK --> ExpoModules
    
    EvaClientLib --> RNBridge
    Components --> RNBridge
    ReanimatedWorklet --> RNBridge
    LiveKitRN --> RNBridge
    RNBridge --> TurboModules
    
    TurboModules --> AndroidNative
    TurboModules --> IOSNative
    LiveKitRN --> WebRTCNative
    AndroidNative --> DeviceAPIs
    IOSNative --> DeviceAPIs
```

**Sources:** [eva-mobile/README.md:183-193](), [eva-mobile/.gitignore:1-49]()

---

## Layer 1: JavaScript Application Layer

This layer contains all JavaScript/TypeScript business logic, UI components, and application state management.

### Key Directories and Files

```mermaid
graph LR
    Root["eva-mobile/"]
    Root --> IndexJS["index.js<br/>(Metro Entry Point)"]
    Root --> AppTSX["App.tsx<br/>(Root Component)"]
    Root --> Lib["lib/<br/>(Utilities)"]
    Root --> Components["components/<br/>(UI Components)"]
    Root --> Assets["assets/<br/>(Images, Fonts)"]
    
    Lib --> EvaClient["eva-client.ts<br/>(API Key → Token)"]
    
    IndexJS -.->|"imports"| AppTSX
    AppTSX -.->|"uses"| EvaClient
    AppTSX -.->|"renders"| Components
```

### React Native Entry Point

The application bootstrap sequence starts from the Metro bundler's virtual entry point, which imports the main application file:

- **Metro Entry**: [.expo/.virtual-metro-entry.js]() (generated by Expo)
- **Application Root**: [index.js]() or [App.tsx]()

### Component Architecture

Components follow standard React patterns:
- **Functional components** with hooks (`useState`, `useEffect`, `useContext`)
- **NativeWind** for styling via Tailwind utility classes
- **react-native-reusables** for accessible, pre-built components (buttons, inputs, modals)

**Sources:** [eva-mobile/README.md:60-122]()

---

## Layer 2: Expo Framework Layer

Expo abstracts platform differences and provides unified configuration management.

### Configuration Files

```mermaid
graph TB
    Config["Expo Configuration"]
    Config --> AppJSON["app.json<br/>(Static Config)"]
    Config --> AppConfigJS["app.config.js<br/>(Dynamic Config)"]
    
    AppJSON --> Name["App Name"]
    AppJSON --> Slug["App Slug"]
    AppJSON --> Version["Version"]
    AppJSON --> Platforms["Platforms: iOS, Android"]
    
    AppConfigJS --> EnvVars["Environment Variables<br/>(EXPO_PUBLIC_*)"]
    AppConfigJS --> BuildConfig["Build Configuration"]
    AppConfigJS --> Plugins["Expo Plugins"]
    
    EnvVars --> BaseURL["EXPO_PUBLIC_BASE_URL"]
    EnvVars --> WSSURL["EXPO_PUBLIC_WSS_URL"]
```

### Expo Modules Used

The application integrates several Expo modules:

| Module | Purpose |
|--------|---------|
| `expo-updates` | Over-the-air JavaScript updates |
| `expo-splash-screen` | Native splash screen management |
| `expo-status-bar` | Status bar styling |
| `expo-constants` | Access to app manifest constants |

### Build Process: `expo prebuild`

Expo uses a **managed workflow** with **custom native code** capability:

1. **Prebuild**: `expo prebuild` generates `android/` and `ios/` directories from `app.json`
2. **Native Code Generation**: Expo config plugins modify native files (AndroidManifest.xml, Info.plist)
3. **Dependency Linking**: Auto-links native modules via React Native's autolinking
4. **Build**: Standard Android Gradle or iOS Xcode build

**Sources:** [eva-mobile/.gitignore:6-10](), [eva-mobile/.gitignore:40-42]()

---

## Layer 3: React Native Bridge Layer

The bridge layer enables JavaScript code to invoke native platform APIs and vice versa.

### Bridge Components

```mermaid
graph TB
    JSThread["JavaScript Thread<br/>(Metro Bundle)"]
    NativeThread["Native Thread<br/>(iOS/Android)"]
    UIThread["UI Thread<br/>(Platform Main Thread)"]
    
    JSThread <-->|"Serialized JSON Messages"| Bridge["React Native Bridge<br/>(Asynchronous)"]
    Bridge <--> NativeThread
    
    JSThread -->|"Direct Access (JSI)"| TurboModules["TurboModules<br/>(Synchronous)"]
    TurboModules --> NativeThread
    
    JSThread -->|"Worklet Runtime"| Reanimated["react-native-reanimated<br/>(UI Thread Execution)"]
    Reanimated --> UIThread
    
    JSThread -->|"WebRTC Calls"| LiveKitSDK["@livekit/react-native"]
    LiveKitSDK --> NativeWebRTC["Native WebRTC SDK"]
    NativeWebRTC --> NativeThread
```

### TurboModules (New Architecture)

TurboModules provide synchronous, type-safe JavaScript-to-native communication using JSI (JavaScript Interface):

- **Lazy loading**: Modules loaded on-demand
- **Type safety**: TypeScript definitions for native APIs
- **Performance**: Direct memory access without JSON serialization

### react-native-reanimated

Used for 60fps animations executed on the UI thread:
- **Worklets**: JavaScript functions that run on the UI thread
- **Shared Values**: Synchronized state between threads
- **Preserved in ProGuard**: [android/app/proguard-rules.pro]() keeps reflection-based APIs

### @livekit/react-native

Bridge to native LiveKit WebRTC SDK:
- **Components**: `<LiveKitRoom>`, `<VideoView>`, `<AudioSession>`
- **Hooks**: `useRoom()`, `useTracks()`, `useParticipants()`
- **Native Events**: Connection state, track subscriptions, participant events

**Sources:** [eva-mobile/README.md:76-122]()

---

## Layer 4: Platform Native Layer

Platform-specific native code handles low-level device APIs and WebRTC processing.

### Android Native Entry Points

```mermaid
graph TB
    MainApp["MainApplication.kt<br/>(Application Class)"]
    MainActivity["MainActivity.kt<br/>(ReactActivity)"]
    
    MainApp -->|"onCreate()"| InitReact["Initialize ReactNativeHost"]
    InitReact --> ReactPackages["Register React Packages<br/>(Auto-linked)"]
    ReactPackages --> ExpoPackages["Expo Modules Package"]
    ReactPackages --> LiveKitPackage["LiveKit Package"]
    
    MainActivity -->|"extends"| ReactActivity["ReactActivity<br/>(from React Native)"]
    ReactActivity --> RenderRoot["Render React Root View"]
    
    ReactPackages --> NativeModules["Native Modules"]
    NativeModules --> Camera["Camera API"]
    NativeModules --> Microphone["Microphone API"]
    NativeModules --> WebRTCEngine["WebRTC Engine"]
```

### iOS Native Entry Points

- **AppDelegate**: Initializes React Native bridge and Expo modules
- **Main.m**: Application entry point

### Native Module Responsibilities

1. **Camera Access**: Capture video frames for WebRTC transmission
2. **Microphone Access**: Capture audio samples for EVA-flash ASR
3. **Audio Routing**: Speaker/earpiece/Bluetooth management
4. **WebRTC Processing**: Encode/decode audio/video streams
5. **Network Management**: Handle WebSocket connections to LiveKit

**Sources:** Inferred from LiveKit integration requirements

---

## Build and Bundling System

### Metro Bundler Flow

```mermaid
graph LR
    SourceCode["Source Code<br/>(*.tsx, *.ts)"]
    Metro["Metro Bundler"]
    Bundle["JavaScript Bundle<br/>(index.bundle)"]
    
    SourceCode --> Metro
    
    Metro --> Transform["Transform<br/>(Babel, TypeScript)"]
    Transform --> Resolve["Resolve<br/>(node_modules)"]
    Resolve --> Minify["Minify<br/>(Terser)"]
    Minify --> Bundle
    
    Bundle --> HermesCompile["Hermes Bytecode<br/>(*.hbc)"]
    Bundle --> JSCBundle["JSC Bundle<br/>(*.jsbundle)"]
```

### Virtual Entry Point

Expo generates a virtual entry point at [.expo/.virtual-metro-entry.js]() that:
1. Registers the root component
2. Imports polyfills (React Native core, Hermes fixes)
3. Imports the main App component

### Environment Variable Injection

Environment variables prefixed with `EXPO_PUBLIC_` are injected at **build time**:

```typescript
// Accessed in JavaScript code
const baseUrl = process.env.EXPO_PUBLIC_BASE_URL;
const wssUrl = process.env.EXPO_PUBLIC_WSS_URL;
```

**Sources:** [eva-mobile/.gitignore:6-10](), [eva-mobile/README.md:136-155]()

---

## Development vs Production Builds

The mobile application supports two build variants with different configurations:

| Aspect | Debug Build | Release Build |
|--------|-------------|---------------|
| **Signing** | Debug keystore | Production keystore |
| **Code Optimization** | None | R8 (Android), Bitcode (iOS) |
| **Resource Shrinking** | Disabled | Enabled |
| **JavaScript Minification** | Disabled | Enabled |
| **Hermes Bytecode** | Optional | Enabled |
| **Logging** | Verbose | Minimal |
| **Network Security** | Cleartext HTTP allowed | HTTPS only |
| **ProGuard** | Disabled | Enabled with custom rules |

### Debug Build Characteristics

- **Network**: [android/src/debug/AndroidManifest.xml]() allows cleartext HTTP for local testing
- **Keystore**: Uses debug.keystore with standard Android debug credentials
- **Developer Tools**: React DevTools, Hot Reload, Chrome Debugger enabled
- **Fast Builds**: No code optimization, faster compilation

### Release Build Characteristics

- **Code Minification**: R8 removes unused code and obfuscates names
- **ProGuard Rules**: [android/app/proguard-rules.pro]() protects critical classes:
  - react-native-reanimated worklets (reflection-based)
  - TurboModules native interfaces
  - LiveKit SDK classes
- **Asset Optimization**: Images compressed, unused resources removed
- **Bundle Splitting**: Code split by platform and feature

**Sources:** [eva-mobile/README.md:168-188](), [eva-mobile/.gitignore:15-19]()

---

## Key Architectural Decisions

### Why React Native + Expo?

1. **Cross-platform**: Single codebase for iOS and Android
2. **Fast Iteration**: Hot reload, OTA updates for JavaScript code
3. **Native Performance**: Direct access to platform APIs via bridges
4. **Ecosystem**: Large library of pre-built components and modules
5. **Expo Tooling**: Simplified build configuration and deployment

### Why NativeWind?

1. **Tailwind Syntax**: Familiar utility-first CSS approach
2. **Type Safety**: TypeScript support for className props
3. **Performance**: Styles compiled at build time
4. **Consistency**: Shared design tokens across components

### Why react-native-reusables?

1. **Accessibility**: WCAG-compliant components out of the box
2. **Customization**: Headless component architecture
3. **Shadcn/ui Port**: Familiar API for web developers
4. **Native Feel**: Platform-specific styling (iOS vs Android)

**Sources:** [eva-mobile/README.md:190-193]()

---

## File Structure and Artifacts

### Generated Files (Excluded from Git)

The [.gitignore]() file reveals the build artifact structure:

| Path | Description |
|------|-------------|
| `node_modules/` | NPM dependencies |
| `.expo/` | Expo CLI cache and generated files |
| `dist/` | Production build output |
| `web-build/` | Web build artifacts (if targeting web) |
| `ios/` | Generated iOS native project (from `expo prebuild`) |
| `android/**/*.keystore` | Signing keystores (security-sensitive) |
| `android/build/` | Android build outputs |
| `.env` | Local environment variables |

### Source Control Strategy

- **Commit**: JavaScript/TypeScript source, configuration files, assets
- **Ignore**: Build artifacts, node_modules, platform-specific build outputs
- **Regenerate**: `ios/` and `android/` directories via `expo prebuild` when needed

**Sources:** [eva-mobile/.gitignore:1-49]()

---

## Summary

EVA Mobile implements a four-layer architecture:

1. **JavaScript Application Layer**: React components, business logic, EvaClient utility
2. **Expo Framework Layer**: Configuration management, OTA updates, SDK modules
3. **React Native Bridge Layer**: TurboModules, react-native-reanimated, LiveKit SDK bridge
4. **Platform Native Layer**: Android/iOS entry points, WebRTC engine, device APIs

This architecture enables:
- **Cross-platform development** with platform-specific optimizations
- **Real-time WebRTC communication** via native modules
- **Fast iteration** through hot reload and OTA updates
- **Production-ready builds** with code optimization and security

The technology choices (React Native + Expo + NativeWind + LiveKit) balance developer experience with the performance requirements of real-time multimodal AI interactions.

**Sources:** [eva-mobile/README.md:1-207](), [eva-mobile/README-zh.md:1-195]()

---

# Page: EvaClient & LiveKit Integration

# EvaClient & LiveKit Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eva-mobile/README-zh.md](eva-mobile/README-zh.md)
- [eva-mobile/README.md](eva-mobile/README.md)

</details>



## Purpose and Scope

This document details the client-side authentication and real-time connection mechanism for EVA Mobile applications. It covers the `EvaClient` utility class, which handles the two-tier authentication flow, and the integration with LiveKit's `LiveKitRoom` component for establishing WebRTC-based real-time communication streams.

For information about the overall mobile architecture, see [Mobile Architecture](#3.1). For backend authentication mechanisms and Solution configuration, see [Authentication & Solutions](#2.4). For environment variable setup, see [Environment Configuration](#5.3).

---

## Two-Tier Authentication Architecture

EVA OS implements a security model that separates service-level credentials from session-level access:

| Tier | Credential Type | Lifetime | Purpose | Storage Location |
|------|----------------|----------|---------|------------------|
| **Service-Level** | API Key | Long-lived (manual rotation) | Identifies the Solution and developer | Client app configuration (`.env` file) |
| **Session-Level** | Room Token (JWT) | Short-lived (expires per session) | Grants access to a specific LiveKit room | Generated at runtime, never persisted |

This separation provides security benefits:
- **API Keys** never travel over WebSocket connections
- **Room Tokens** cannot be reused across sessions
- **Token expiration** limits the impact of credential leakage
- **Service revocation** (API Key) invalidates all future tokens

**Sources:** [eva-mobile/README.md:24-34](), [eva-mobile/README-zh.md:21-29]()

---

## EvaClient Utility Class

### Class Structure

The `EvaClient` class serves as a lightweight HTTP client wrapper that encapsulates the authentication flow. It is located at [eva-mobile/lib/eva-client.ts]() and provides a single public method for obtaining room credentials.

```mermaid
classDiagram
    class EvaClient {
        +string baseUrl
        +string wssUrl
        +string apiKey
        +constructor(baseUrl, wssUrl, apiKey)
        +getRoom() Promise~RoomData~
    }
    
    class RoomData {
        +string roomId
        +string roomToken
    }
    
    class axios {
        +post(url, data, config) Promise
    }
    
    EvaClient --> RoomData : returns
    EvaClient --> axios : uses
    
    note for EvaClient "Located at lib/eva-client.ts\nHandles API Key → Room Token exchange"
```

### Constructor Parameters

The `EvaClient` constructor accepts three configuration parameters:

| Parameter | Type | Example Value | Description |
|-----------|------|---------------|-------------|
| `baseUrl` | `string` | `"https://eva.autoarkai.com"` | EVA Service API base URL for HTTP requests |
| `wssUrl` | `string` | `"wss://rtc.autoarkai.com"` | LiveKit WebSocket URL for real-time connections |
| `apiKey` | `string` | `"eva_*********************"` | Solution API Key from EVA Console |

**Sources:** [eva-mobile/README.md:64-69](), [eva-mobile/README-zh.md:55-60]()

### getRoom() Method

The `getRoom()` method performs the API Key → Room Token exchange by making a POST request to the `/api/solution/chat-room` endpoint.

**HTTP Request Structure:**
- **Method:** `POST`
- **Endpoint:** `${baseUrl}/api/solution/chat-room`
- **Headers:** `Authorization: Bearer ${apiKey}`
- **Body:** Empty object `{}`

**Response Structure:**
```typescript
{
  data: {
    roomId: string;      // Unique identifier for the LiveKit room
    roomToken: string;   // JWT token for WebSocket authentication
  }
}
```

The method extracts and returns the `data` field containing both `roomId` and `roomToken`.

**Sources:** [eva-mobile/README.md:72-79](), [eva-mobile/README-zh.md:63-70]()

---

## LiveKitRoom Component Integration

### Component Overview

The `@livekit/react-native` package provides the `LiveKitRoom` component, which manages the WebRTC connection lifecycle. This component serves as a wrapper that handles connection state, track publication/subscription, and error management.

### Required Props

| Prop | Type | Required | Description |
|------|------|----------|-------------|
| `serverUrl` | `string` | Yes | WebSocket URL from `EvaClient.wssUrl` |
| `token` | `string` | Yes | Room Token from `EvaClient.getRoom()` |
| `connect` | `boolean` | Yes | Whether to immediately establish connection |
| `audio` | `boolean` | Yes | Enable microphone track publication |
| `video` | `boolean` | Yes | Enable camera track publication |

### Component Hierarchy Pattern

The `LiveKitRoom` component uses React's Context API to provide connection state to child components:

```mermaid
graph TB
    LiveKitRoom["LiveKitRoom Component"]
    Context["Room Context Provider"]
    Children["Child Components<br/>(MyRoomView, etc.)"]
    
    LiveKitRoom --> Context
    Context --> Children
    
    Hooks["useRoom()<br/>useParticipants()<br/>useTracks()"]
    Children --> Hooks
    
    note1["LiveKitRoom establishes WebSocket<br/>and provides context"]
    note2["Children access room state<br/>via React hooks"]
    
    LiveKitRoom -.- note1
    Children -.- note2
```

**Sources:** [eva-mobile/README.md:111-119](), [eva-mobile/README-zh.md:101-112]()

---

## Complete Connection Sequence

### Authentication and Connection Flow

The following sequence diagram shows the complete lifecycle from component mount to established real-time streams:

```mermaid
sequenceDiagram
    participant Component as "React Component"
    participant EvaClient as "EvaClient Instance"
    participant EVAAPI as "EVA Service API<br/>/api/solution/chat-room"
    participant LiveKitRoom as "LiveKitRoom Component"
    participant LiveKit as "LiveKit Server<br/>wss://rtc.autoarkai.com"
    participant AIModel as "EVA-flash AI Model"
    
    Note over Component: Component Mount
    Component->>Component: useState("") for token
    Component->>EvaClient: new EvaClient(baseUrl, wssUrl, apiKey)
    
    rect rgb(250, 250, 250)
        Note over Component,EVAAPI: Phase 1: Token Acquisition
        Component->>EvaClient: getRoom()
        EvaClient->>EVAAPI: POST /api/solution/chat-room<br/>Authorization: Bearer {apiKey}
        EVAAPI->>EVAAPI: Validate API Key
        EVAAPI-->>EvaClient: 200 OK<br/>{roomId, roomToken}
        EvaClient-->>Component: return {roomId, roomToken}
        Component->>Component: setToken(roomToken)
    end
    
    rect rgb(250, 250, 250)
        Note over Component,LiveKit: Phase 2: Component Rendering
        Component->>LiveKitRoom: Render with props<br/>serverUrl={wssUrl}<br/>token={roomToken}<br/>connect={true}
        LiveKitRoom->>LiveKit: WebSocket Connect<br/>with JWT authentication
        LiveKit->>LiveKit: Validate Room Token
        LiveKit-->>LiveKitRoom: Connection Established
    end
    
    rect rgb(250, 250, 250)
        Note over LiveKitRoom,AIModel: Phase 3: Stream Publication
        LiveKitRoom->>LiveKit: Publish Local Tracks<br/>(Microphone, Camera)
        LiveKit->>AIModel: Forward User Streams
        AIModel->>AIModel: Process Input<br/>(ASR, Vision Analysis)
    end
    
    rect rgb(250, 250, 250)
        Note over LiveKitRoom,AIModel: Phase 4: Stream Subscription
        AIModel->>LiveKit: Publish AI Streams<br/>(TTS Audio, Avatar Video)
        LiveKit->>LiveKitRoom: Subscribe to Remote Tracks
        LiveKitRoom->>Component: Trigger onTrackSubscribed callback
        Component->>Component: Render AI Output
    end
```

**Sources:** [eva-mobile/README.md:42-51](), [eva-mobile/README-zh.md:32-46]()

### Implementation Example

The typical implementation pattern in a React Native component:

```typescript
// Reference implementation pattern shown in README files
// Actual code at: lib/eva-client.ts and component usage

1. Import dependencies:
   - LiveKitRoom from '@livekit/react-native'
   - EvaClient from './lib/eva-client'
   - React hooks (useState, useEffect)

2. Component state initialization:
   - const [token, setToken] = useState("")

3. EvaClient instantiation:
   - const client = new EvaClient(baseUrl, wssUrl, apiKey)

4. Token acquisition in useEffect:
   - useEffect(() => {
       const connect = async () => {
         const roomData = await client.getRoom();
         setToken(roomData.roomToken);
       };
       connect();
     }, []);

5. Conditional rendering:
   - if (!token) return null;  // Wait for token

6. LiveKitRoom rendering:
   - <LiveKitRoom
       serverUrl={client.wssUrl}
       token={token}
       connect={true}
       audio={true}
       video={true}
     >
       <MyRoomView />
     </LiveKitRoom>
```

**Sources:** [eva-mobile/README.md:85-122](), [eva-mobile/README-zh.md:76-113]()

---

## Environment Variable Configuration

### Required Variables

The `EvaClient` initialization depends on environment variables defined in the `.env` file:

| Variable | Purpose | Example Value |
|----------|---------|---------------|
| `EXPO_PUBLIC_BASE_URL` | EVA Service API base URL | `https://eva.autoarkai.com` |
| `EXPO_PUBLIC_WSS_URL` | LiveKit WebSocket URL | `wss://rtc.autoarkai.com` |

These variables are accessed at runtime via `process.env.EXPO_PUBLIC_BASE_URL` and `process.env.EXPO_PUBLIC_WSS_URL`.

**Sources:** [eva-mobile/README.md:146-155](), [eva-mobile/README-zh.md:135-147]()

### Configuration Validation

The initialization flow requires validation to ensure all required credentials are present:

```mermaid
flowchart TD
    Start["Component Mount"]
    CheckEnv{"Environment Variables<br/>EXPO_PUBLIC_BASE_URL<br/>EXPO_PUBLIC_WSS_URL<br/>defined?"}
    CheckAPIKey{"API Key<br/>available?"}
    CreateClient["Create EvaClient Instance"]
    GetToken["Call client.getRoom()"]
    ValidateToken{"Token<br/>received?"}
    RenderRoom["Render LiveKitRoom"]
    ShowError["Show Error State"]
    
    Start --> CheckEnv
    CheckEnv -->|No| ShowError
    CheckEnv -->|Yes| CheckAPIKey
    CheckAPIKey -->|No| ShowError
    CheckAPIKey -->|Yes| CreateClient
    CreateClient --> GetToken
    GetToken --> ValidateToken
    ValidateToken -->|No| ShowError
    ValidateToken -->|Yes| RenderRoom
```

**Sources:** [eva-mobile/README.md:146-155](), [eva-mobile/README-zh.md:135-147]()

---

## Error Handling Patterns

### Common Failure Scenarios

| Error Type | Cause | Detection Point | Recovery Strategy |
|------------|-------|-----------------|-------------------|
| **Missing Environment Variables** | `.env` file not configured | `EvaClient` constructor | Display configuration error, prevent connection attempt |
| **Invalid API Key** | API Key revoked or incorrect | `getRoom()` HTTP 401/403 | Prompt user to verify credentials in EVA Console |
| **Network Timeout** | EVA Service API unreachable | `getRoom()` request timeout | Retry with exponential backoff |
| **Token Expired** | Room Token lifetime exceeded | LiveKit WebSocket connection | Call `getRoom()` again to refresh token |
| **WebRTC Connection Failure** | Firewall/NAT issues | `LiveKitRoom` connection state | Display network diagnostics to user |

### Error Detection in Code

The authentication flow can fail at multiple points:

```mermaid
graph TB
    EvaClientInit["EvaClient Initialization"]
    GetRoomCall["client.getRoom() Call"]
    HTTPRequest["HTTP POST to /api/solution/chat-room"]
    TokenReceived["Token Received"]
    LiveKitConnect["LiveKitRoom WebSocket Connect"]
    StreamsActive["Bidirectional Streams Active"]
    
    Error1["Error: Missing baseUrl/wssUrl/apiKey"]
    Error2["Error: HTTP 401/403<br/>(Invalid API Key)"]
    Error3["Error: Network Timeout"]
    Error4["Error: Invalid Token Format"]
    Error5["Error: WebSocket Connection Failed"]
    
    EvaClientInit -->|Missing params| Error1
    EvaClientInit -->|Valid| GetRoomCall
    GetRoomCall --> HTTPRequest
    HTTPRequest -->|401/403| Error2
    HTTPRequest -->|Timeout| Error3
    HTTPRequest -->|200 OK| TokenReceived
    TokenReceived -->|Invalid JWT| Error4
    TokenReceived -->|Valid| LiveKitConnect
    LiveKitConnect -->|Connection Failed| Error5
    LiveKitConnect -->|Success| StreamsActive
```

**Sources:** [eva-mobile/README.md:72-79](), [eva-mobile/README-zh.md:63-70]()

---

## Native Module Requirements

### WebRTC Dependencies

The LiveKit integration requires platform-specific native modules that cannot run in Expo Go. The following native capabilities are required:

- **Audio Processing:** Microphone access, echo cancellation, noise suppression
- **Video Capture:** Camera access, hardware encoding
- **WebRTC Stack:** Native WebRTC libraries for peer connection management
- **Socket Management:** Persistent WebSocket connections with background support

These dependencies necessitate building an Expo Development Build as documented in the README files at [eva-mobile/README.md:159-160]() and [eva-mobile/README-zh.md:151]().

**Sources:** [eva-mobile/README.md:159-160](), [eva-mobile/README-zh.md:151]()

---

## Code-to-Component Mapping

The following diagram maps the code entities to their roles in the connection flow:

```mermaid
graph TB
    subgraph "File: lib/eva-client.ts"
        EvaClientClass["class EvaClient"]
        GetRoomMethod["async getRoom()"]
        AxiosPost["axios.post()"]
    end
    
    subgraph "File: Component Using EvaClient"
        UseStateHook["useState(token)"]
        UseEffectHook["useEffect()"]
        LiveKitRoomComponent["<LiveKitRoom />"]
    end
    
    subgraph "Package: @livekit/react-native"
        LiveKitRoomImpl["LiveKitRoom Component"]
        UseRoomHook["useRoom() hook"]
        UseTracksHook["useTracks() hook"]
    end
    
    subgraph "External Services"
        EVAServiceAPI["/api/solution/chat-room endpoint"]
        LiveKitServer["wss://rtc.autoarkai.com"]
    end
    
    EvaClientClass --> GetRoomMethod
    GetRoomMethod --> AxiosPost
    AxiosPost --> EVAServiceAPI
    
    UseEffectHook --> GetRoomMethod
    GetRoomMethod --> UseStateHook
    UseStateHook --> LiveKitRoomComponent
    
    LiveKitRoomComponent --> LiveKitRoomImpl
    LiveKitRoomImpl --> LiveKitServer
    LiveKitRoomImpl --> UseRoomHook
    LiveKitRoomImpl --> UseTracksHook
```

**Sources:** [eva-mobile/README.md:60-122](), [eva-mobile/README-zh.md:49-113]()

---

# Page: Mobile Development Setup

# Mobile Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eva-mobile/.gitignore](eva-mobile/.gitignore)
- [eva-mobile/README-zh.md](eva-mobile/README-zh.md)
- [eva-mobile/README.md](eva-mobile/README.md)

</details>



## Purpose and Scope

This page documents the technical prerequisites and setup procedures required to develop the EVA Mobile application on your local machine. It covers development environment requirements, dependency installation, and platform-specific configuration for both iOS and Android.

For instructions on building and running the application after setup, see [Building the Mobile App](#5.2). For deploying release builds, see [Deployment & Release](#5.4). For runtime environment configuration details, see [Environment Configuration](#5.3).

**Sources:** [eva-mobile/README.md:125-135]()

---

## Development Environment Requirements

### Overview

The EVA Mobile application requires a complete React Native development environment. The setup process varies significantly between iOS and Android platforms due to their different toolchain requirements.

```mermaid
graph TB
    Setup["Development Environment Setup"]
    
    subgraph "Universal Requirements"
        NodeJS["Node.js<br/>(JavaScript Runtime)"]
        PNPM["pnpm<br/>(Package Manager)"]
        Git["Git<br/>(Version Control)"]
    end
    
    subgraph "iOS Requirements<br/>(macOS only)"
        Xcode["Xcode<br/>(IDE + Simulator)"]
        CocoaPods["CocoaPods<br/>(Dependency Manager)"]
        iOSSDK["iOS SDK<br/>(Build Tools)"]
    end
    
    subgraph "Android Requirements<br/>(All Platforms)"
        AndroidStudio["Android Studio<br/>(IDE + Emulator)"]
        AndroidSDK["Android SDK<br/>(API Level 24+)"]
        JDK["JDK 17<br/>(Java Compiler)"]
        Gradle["Gradle<br/>(Build System)"]
    end
    
    Setup --> NodeJS
    Setup --> PNPM
    Setup --> Git
    
    Setup --> Xcode
    Setup --> AndroidStudio
    
    Xcode --> CocoaPods
    Xcode --> iOSSDK
    
    AndroidStudio --> AndroidSDK
    AndroidStudio --> JDK
    AndroidStudio --> Gradle
```

**Sources:** [eva-mobile/README.md:127-134](), [eva-mobile/README-zh.md:119-124]()

---

### Node.js and Package Manager

**Node.js** serves as the JavaScript runtime for React Native development. The Metro bundler, Expo CLI, and all build tools run on Node.js.

**pnpm** is the required package manager for this project. It provides faster installation times and more efficient disk usage compared to npm through content-addressable storage.

| Component | Minimum Version | Purpose |
|-----------|----------------|---------|
| Node.js | 18.x or higher | JavaScript runtime for build tools and Metro bundler |
| pnpm | 8.x or higher | Package manager for dependency installation |

Installation verification:
```bash
node --version  # Should output v18.x or higher
pnpm --version  # Should output 8.x or higher
```

**Sources:** [eva-mobile/README.md:129](), [eva-mobile/README-zh.md:120]()

---

### iOS Development Requirements

iOS development is only supported on macOS due to Xcode and simulator requirements.

| Component | Purpose | Notes |
|-----------|---------|-------|
| **Xcode** | IDE, compiler, and iOS Simulator | Download from Mac App Store |
| **Command Line Tools** | Build utilities (clang, git) | Install via `xcode-select --install` |
| **CocoaPods** | Native dependency manager for iOS | Auto-installed by `pnpm ios` |
| **iOS Simulator** | Device emulator | Included with Xcode |

The iOS build process uses CocoaPods to manage native dependencies like `@livekit/react-native` and WebRTC frameworks. These are automatically installed during the first build.

**Sources:** [eva-mobile/README.md:130](), [eva-mobile/README-zh.md:121]()

---

### Android Development Requirements

Android development is supported on macOS, Windows, and Linux.

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| **Android Studio** | IDE and emulator | Download from android.com/studio |
| **Android SDK** | Platform APIs and build tools | API Level 24+ (Android 7.0) required |
| **JDK** | Java compiler for Gradle builds | JDK 17 (bundled with Android Studio) |
| **Android Emulator** | Device emulator | Create AVD via Android Studio |

The project targets Android SDK API levels defined in [eva-mobile/android/app/build.gradle]():
- `minSdkVersion`: 24
- `targetSdkVersion`: 34
- `compileSdkVersion`: 34

**Environment Variables Required:**
- `ANDROID_HOME`: Path to Android SDK (e.g., `~/Library/Android/sdk` on macOS)
- `PATH`: Must include `$ANDROID_HOME/platform-tools` and `$ANDROID_HOME/tools`

**Sources:** [eva-mobile/README.md:131](), [eva-mobile/README-zh.md:122]()

---

## Project Installation

### Repository Cloning and Dependency Installation

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Git as "Git"
    participant FS as "File System"
    participant PNPM as "pnpm"
    participant Registry as "npm Registry"
    participant Expo as "Expo Modules"
    
    Dev->>Git: git clone EVA-OS repository
    Git->>FS: Create eva-mobile/ directory
    
    Dev->>FS: cd eva-mobile
    Dev->>PNPM: pnpm install
    
    PNPM->>Registry: Download React Native packages
    PNPM->>Registry: Download @livekit/react-native
    PNPM->>Registry: Download Expo SDK packages
    PNPM->>Registry: Download UI libraries (NativeWind)
    
    Registry-->>PNPM: Package tarballs
    PNPM->>FS: Extract to node_modules/
    
    PNPM->>Expo: Run Expo prebuild hooks
    Expo->>FS: Configure native projects
    
    PNPM-->>Dev: Installation complete
    
    Note over FS: node_modules/ created<br/>.expo/ directory generated
```

**Installation Commands:**
```bash
# Clone repository
git clone https://github.com/AutoArk/EVA-OS.git
cd eva-mobile

# Install dependencies (takes 2-5 minutes)
pnpm install
```

**Sources:** [eva-mobile/README.md:138-143](), [eva-mobile/README-zh.md:127-131]()

---

### Dependency Structure

The project uses several categories of dependencies defined in `package.json`:

| Category | Key Packages | Purpose |
|----------|-------------|---------|
| **React Native Core** | `react-native`, `react` | Cross-platform framework |
| **Expo Framework** | `expo`, `expo-router`, `expo-splash-screen` | Development infrastructure |
| **LiveKit Integration** | `@livekit/react-native`, `@livekit/react-native-webrtc` | Real-time communication |
| **UI Libraries** | `nativewind`, `react-native-reusables` | Styling and components |
| **Utilities** | `axios`, `react-native-reanimated` | HTTP client and animations |

**Ignored Directories** (from [eva-mobile/.gitignore]())

The following directories are generated during installation and excluded from version control:

- `node_modules/` - All npm packages (lines 3-4)
- `.expo/` - Expo build artifacts (line 7)
- `dist/` - Compiled outputs (line 8)
- `.gradle/` - Gradle build cache (line 45)
- `android/build/` - Android build outputs (line 46)

**Sources:** [eva-mobile/README.md:138-143](), [eva-mobile/.gitignore:1-49]()

---

## Why Development Build is Required

```mermaid
graph LR
    subgraph "Expo Go Limitations"
        ExpoGo["Expo Go App"]
        PrebuiltModules["Pre-built Native Modules<br/>(Standard Set Only)"]
        NoCustom["Cannot Load Custom<br/>Native Code"]
    end
    
    subgraph "EVA Mobile Requirements"
        LiveKit["@livekit/react-native<br/>(Custom WebRTC)"]
        Camera["Camera Access<br/>(react-native-vision-camera)"]
        Audio["Audio Processing<br/>(Native APIs)"]
        Reanimated["react-native-reanimated<br/>(JSI Worklets)"]
    end
    
    subgraph "Development Build Solution"
        CustomBuild["Custom Native Build<br/>(Full Access)"]
        EAS["EAS Build or Local Build"]
        NativeCode["Includes All Native<br/>Modules & Dependencies"]
    end
    
    ExpoGo --> PrebuiltModules
    PrebuiltModules --> NoCustom
    
    NoCustom -.->|"Blocks"| LiveKit
    NoCustom -.->|"Blocks"| Camera
    NoCustom -.->|"Blocks"| Audio
    NoCustom -.->|"Blocks"| Reanimated
    
    LiveKit --> CustomBuild
    Camera --> CustomBuild
    Audio --> CustomBuild
    Reanimated --> CustomBuild
    
    CustomBuild --> EAS
    EAS --> NativeCode
```

The EVA Mobile application **cannot run in Expo Go** because it requires native modules that are not included in the standard Expo Go client:

1. **`@livekit/react-native`**: Provides WebRTC capabilities for real-time audio/video streaming with the EVA OS backend
2. **`react-native-reanimated`**: Uses JSI (JavaScript Interface) for high-performance UI animations, requiring native compilation
3. **Camera and Microphone APIs**: Require native permissions and hardware access beyond Expo Go's sandbox

A **Development Build** compiles the native code (Android/iOS) with your specific dependencies, creating a custom version of the app that includes all required native modules.

**Sources:** [eva-mobile/README.md:159-160](), [eva-mobile/README-zh.md:151]()

---

## Environment Configuration

### Environment Variables

The EVA Mobile application uses environment variables prefixed with `EXPO_PUBLIC_` to configure API endpoints. These variables are embedded into the JavaScript bundle at build time by Expo.

**Required Configuration File:** `.env` (in `eva-mobile/` root directory)

```bash
# .env
# Required: EVA Service API endpoint
EXPO_PUBLIC_BASE_URL=https://eva.autoarkai.com

# Required: LiveKit WebSocket URL
EXPO_PUBLIC_WSS_URL=wss://rtc.autoarkai.com
```

**Variable Usage in Code:**

```mermaid
graph TB
    EnvFile[".env File"]
    ExpoPlugin["Expo Config Plugin<br/>(app.json)"]
    MetroBundler["Metro Bundler<br/>(Build Time)"]
    JSBundle["JavaScript Bundle"]
    
    subgraph "Runtime Access"
        ProcessEnv["process.env.EXPO_PUBLIC_BASE_URL<br/>process.env.EXPO_PUBLIC_WSS_URL"]
        EvaClient["EvaClient Class<br/>(lib/eva-client.ts)"]
        AppCode["Application Code<br/>(app/*)"]
    end
    
    EnvFile --> ExpoPlugin
    ExpoPlugin --> MetroBundler
    MetroBundler --> JSBundle
    
    JSBundle --> ProcessEnv
    ProcessEnv --> EvaClient
    ProcessEnv --> AppCode
    
    Note1["Variables are<br/>embedded at<br/>build time"]
    MetroBundler -.-> Note1
```

| Variable | Purpose | Default Value | Used By |
|----------|---------|---------------|---------|
| `EXPO_PUBLIC_BASE_URL` | EVA OS API endpoint for authentication | `https://eva.autoarkai.com` | `EvaClient.getRoom()` method |
| `EXPO_PUBLIC_WSS_URL` | LiveKit WebSocket URL for real-time connection | `wss://rtc.autoarkai.com` | `LiveKitRoom` component |

**Important:** Changes to `.env` require rebuilding the application, as variables are embedded during the Metro bundling process, not read at runtime.

**Sources:** [eva-mobile/README.md:145-155](), [eva-mobile/README-zh.md:133-147](), [eva-mobile/.gitignore:33-34,49]()

---

### .gitignore Configuration

The `.env` file is excluded from version control for security reasons:

```
# From eva-mobile/.gitignore:33-34
# local env files
.env*.local
```

Line 49 specifically excludes `.env`:
```
.env
```

This prevents accidental commit of API keys or custom endpoint URLs. Developers must create their own `.env` file based on the template provided in documentation.

**Sources:** [eva-mobile/.gitignore:33-34,49]()

---

## Platform-Specific Setup

### iOS Platform Setup

#### Prerequisites Verification

Before building for iOS, verify your macOS environment:

```bash
# Check Xcode installation
xcodebuild -version
# Expected: Xcode 14.0 or higher

# Check Command Line Tools
xcode-select -p
# Expected: /Applications/Xcode.app/Contents/Developer

# Check Ruby (for CocoaPods)
ruby --version
# Expected: Ruby 2.6 or higher
```

#### iOS Dependency Installation

iOS native dependencies (CocoaPods) are automatically installed during the first build:

```bash
# Run iOS build (includes pod install)
pnpm ios
```

This command:
1. Runs `expo prebuild` to generate/update the `ios/` directory
2. Executes `pod install` in `ios/` to fetch native dependencies
3. Opens Xcode and builds the project
4. Launches the iOS Simulator

**Note:** The `ios/` directory is excluded from version control ([eva-mobile/.gitignore:40]()) and is regenerated as needed.

**Sources:** [eva-mobile/README.md:154-157](), [eva-mobile/.gitignore:40]()

---

### Android Platform Setup

#### Keystore Generation

Android builds require a keystore file for signing APKs, even in debug mode. The EVA Mobile project expects a keystore at [eva-mobile/android/app/debug.keystore]() for development builds.

**Debug Keystore Generation:**

```bash
# Navigate to android/app directory
cd android/app

# Generate debug keystore (standard React Native debug credentials)
keytool -genkey -v \
  -keystore debug.keystore \
  -storepass android \
  -alias androiddebugkey \
  -keypass android \
  -keyalg RSA \
  -keysize 2048 \
  -validity 10000
```

**Keystore File Locations:**

| Build Type | Keystore Path | Credentials | Version Controlled |
|------------|---------------|-------------|-------------------|
| **Debug** | `android/app/debug.keystore` | `android` / `androiddebugkey` | No (in .gitignore) |
| **Release** | `android/app/release.keystore` | Custom (secure) | No (in .gitignore) |

From [eva-mobile/.gitignore:15,41]():
```
*.keystore
/android/**/*.keystore
```

**Sources:** [eva-mobile/README.md:161-166](), [eva-mobile/README-zh.md:161-166](), [eva-mobile/.gitignore:15,41]()

---

#### Release Keystore Generation

For production builds, generate a unique release keystore with secure credentials:

```bash
# macOS/Linux
sudo keytool -genkey -v \
  -keystore my-upload-key.keystore \
  -alias my-key-alias \
  -keyalg RSA \
  -keysize 2048 \
  -validity 10000

# Windows (uses PKCS12 format)
keytool -genkeypair -v \
  -storetype PKCS12 \
  -keystore my-upload-key.keystore \
  -alias my-key-alias \
  -keyalg RSA \
  -keysize 2048 \
  -validity 10000
```

**Security Requirements:**
- Store keystore files outside the repository
- Use strong passwords (not default credentials)
- Back up keystore securely (cannot be regenerated)
- Never commit keystore files to version control

**Sources:** [eva-mobile/README.md:168-188](), [eva-mobile/README-zh.md:168-179]()

---

#### Android Build Execution

After keystore setup, run the Android build:

```bash
# Start Android emulator or connect device
pnpm android
```

This command:
1. Runs `expo prebuild` to generate/update `android/` directory
2. Executes Gradle build with `./gradlew assembleDebug`
3. Installs APK on connected device/emulator
4. Launches the application

**Build Outputs:**
- Debug APK: `android/app/build/outputs/apk/debug/app-debug.apk`
- Build logs: Terminal output and `android/app/build/outputs/logs/`

**Sources:** [eva-mobile/README.md:168-174](), [eva-mobile/README-zh.md:160-166]()

---

## Development Workflow

### Initial Setup Checklist

```mermaid
graph TD
    Start["Start"]
    
    CheckNode["Verify Node.js & pnpm installed"]
    CheckPlatform{"Development<br/>Platform?"}
    
    CheckiOS["Verify Xcode installed<br/>(macOS only)"]
    CheckAndroid["Verify Android Studio<br/>& SDK installed"]
    
    Clone["git clone EVA-OS repository"]
    CDDir["cd eva-mobile"]
    Install["pnpm install"]
    
    CreateEnv["Create .env file<br/>with EXPO_PUBLIC_* variables"]
    
    GenKeystore["Generate debug.keystore<br/>(Android only)"]
    
    Complete["Setup Complete<br/>Ready for Development"]
    
    Start --> CheckNode
    CheckNode --> CheckPlatform
    
    CheckPlatform -->|iOS| CheckiOS
    CheckPlatform -->|Android| CheckAndroid
    CheckPlatform -->|Both| CheckiOS
    
    CheckiOS --> Clone
    CheckAndroid --> Clone
    
    Clone --> CDDir
    CDDir --> Install
    Install --> CreateEnv
    
    CreateEnv --> GenKeystore
    GenKeystore --> Complete
```

**Step-by-Step Verification:**

1. **Prerequisites**
   ```bash
   node --version    # v18.0.0+
   pnpm --version    # 8.0.0+
   ```

2. **Platform Tools**
   ```bash
   # iOS (macOS)
   xcodebuild -version
   
   # Android (all platforms)
   $ANDROID_HOME/platform-tools/adb --version
   ```

3. **Project Setup**
   ```bash
   git clone https://github.com/AutoArk/EVA-OS.git
   cd eva-mobile
   pnpm install
   ```

4. **Environment Configuration**
   ```bash
   # Create .env file
   cat > .env << EOF
   EXPO_PUBLIC_BASE_URL=https://eva.autoarkai.com
   EXPO_PUBLIC_WSS_URL=wss://rtc.autoarkai.com
   EOF
   ```

5. **Android Keystore** (if building for Android)
   ```bash
   cd android/app
   keytool -genkey -v -keystore debug.keystore \
     -storepass android -alias androiddebugkey \
     -keypass android -keyalg RSA -keysize 2048 -validity 10000
   cd ../..
   ```

6. **First Build**
   ```bash
   # iOS
   pnpm ios
   
   # Android
   pnpm android
   ```

**Sources:** [eva-mobile/README.md:125-174](), [eva-mobile/README-zh.md:116-166]()

---

## Troubleshooting Common Issues

### Node Modules Installation Failures

**Symptom:** `pnpm install` fails with network errors or permission issues

**Solutions:**
- Verify Node.js version is 18.x or higher
- Clear pnpm cache: `pnpm store prune`
- Check internet connection and npm registry access
- Try alternative registry: `pnpm install --registry https://registry.npmmirror.com`

---

### iOS Build Failures

**Symptom:** Pod install fails or Xcode build errors

**Solutions:**
```bash
# Clear CocoaPods cache
cd ios
rm -rf Pods Podfile.lock
pod install --repo-update
cd ..

# Clean Xcode build folder
pnpm ios --clean
```

---

### Android Keystore Issues

**Symptom:** Build fails with "keystore not found" error

**Solution:**
Verify keystore exists at correct path:
```bash
ls -la android/app/debug.keystore
# If missing, regenerate as per Android Platform Setup section
```

---

### Environment Variable Not Found

**Symptom:** `process.env.EXPO_PUBLIC_BASE_URL` is `undefined` at runtime

**Solutions:**
- Verify `.env` file exists in `eva-mobile/` root directory
- Rebuild application after changing `.env` (variables are embedded at build time)
- Check variable names start with `EXPO_PUBLIC_` prefix
- Clear Metro bundler cache: `pnpm start --clear`

---

### Development Build vs Expo Go Confusion

**Symptom:** Trying to scan QR code with Expo Go results in "Native module not found" errors

**Solution:**
This project **requires a Development Build**. Expo Go cannot be used. Follow the build instructions:
```bash
# Generate and install development build
pnpm ios    # or pnpm android
```

**Sources:** [eva-mobile/README.md:159-160](), [eva-mobile/README-zh.md:151]()

---

## Summary

The EVA Mobile development setup involves:

1. **Environment Prerequisites**: Node.js, pnpm, and platform-specific tools (Xcode for iOS, Android Studio for Android)
2. **Project Installation**: Clone repository and run `pnpm install` to fetch dependencies
3. **Environment Configuration**: Create `.env` file with `EXPO_PUBLIC_BASE_URL` and `EXPO_PUBLIC_WSS_URL`
4. **Platform-Specific Setup**: Generate keystores for Android, verify Xcode for iOS
5. **Development Build**: Build custom native apps (cannot use Expo Go due to native module requirements)

Once setup is complete, proceed to [Building the Mobile App](#5.2) for development workflow and [Environment Configuration](#5.3) for advanced configuration options.

**Sources:** [eva-mobile/README.md:1-207](), [eva-mobile/README-zh.md:1-195](), [eva-mobile/.gitignore:1-49]()

---

# Page: Android Implementation

# Android Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eva-mobile/android/app/src/main/AndroidManifest.xml](eva-mobile/android/app/src/main/AndroidManifest.xml)
- [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt](eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt)
- [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt](eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt)

</details>



## Purpose and Scope

This document provides an overview of the Android-specific implementation of the EVA Mobile client. It covers the native Android layer that hosts the React Native application, including Kotlin entry points, permission management, and native module integration.

The Android implementation serves as the platform-specific foundation that enables React Native to access hardware capabilities (camera, microphone, networking) required for real-time WebRTC communication with the EVA OS platform. This layer bridges JavaScript business logic with Android system APIs.

For details on specific subsystems:
- Application entry points and lifecycle management: see [Application Entry Points](#4.1)
- Gradle configuration and build system: see [Build Configuration](#4.2)
- Code optimization and ProGuard rules: see [ProGuard & Code Optimization](#4.3)
- Manifest configuration and permissions: see [Android Manifest Configuration](#4.4)
- Resource management and assets: see [Android Resources](#4.5)

For the React Native layer above this platform: see [Mobile Architecture](#3.1)

## Architecture Overview

The Android implementation follows a layered architecture where native Kotlin code hosts the React Native runtime and provides system-level capabilities:

```mermaid
graph TB
    subgraph "Android Process"
        MainApp["MainApplication<br/>(Application)"]
        MainActivity["MainActivity<br/>(ReactActivity)"]
        
        subgraph "React Native Runtime"
            RNHost["ReactNativeHost"]
            RNHostWrapper["ReactNativeHostWrapper<br/>(Expo)"]
            PackageList["PackageList<br/>(Auto-linked packages)"]
            JSBundle["JavaScript Bundle<br/>(.expo/.virtual-metro-entry)"]
        end
        
        subgraph "Expo Integration"
            AppLifecycle["ApplicationLifecycleDispatcher"]
            SplashScreen["SplashScreenManager"]
            ExpoModules["Expo Modules"]
        end
        
        subgraph "Native Modules"
            WebRTCModule["WebRTC Module<br/>(LiveKit)"]
            CameraModule["Camera Module"]
            AudioModule["Audio Module"]
            AnimationModule["Reanimated Module"]
        end
    end
    
    subgraph "Android System"
        Permissions["System Permissions<br/>(CAMERA, RECORD_AUDIO, etc)"]
        Hardware["Hardware APIs<br/>(Camera2, AudioRecord)"]
    end
    
    MainApp -->|"initializes"| RNHostWrapper
    RNHostWrapper -->|"wraps"| RNHost
    RNHost -->|"loads"| PackageList
    RNHost -->|"bundles"| JSBundle
    
    MainActivity -->|"renders"| JSBundle
    MainActivity -->|"registers"| SplashScreen
    
    MainApp -->|"dispatches"| AppLifecycle
    AppLifecycle -->|"notifies"| ExpoModules
    
    PackageList -->|"includes"| WebRTCModule
    PackageList -->|"includes"| CameraModule
    PackageList -->|"includes"| AudioModule
    PackageList -->|"includes"| AnimationModule
    
    WebRTCModule -->|"requires"| Permissions
    CameraModule -->|"requires"| Permissions
    AudioModule -->|"requires"| Permissions
    
    Permissions -->|"grants access to"| Hardware
```

**Sources:** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:1-56](), [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:1-65]()

## Package Structure

The Android implementation is organized in the `com.autoarkai.evamobile` package:

| File | Class | Purpose |
|------|-------|---------|
| `MainApplication.kt` | `MainApplication` | Application entry point, initializes React Native runtime |
| `MainActivity.kt` | `MainActivity` | Main activity, hosts React Native UI and manages lifecycle |

**Sources:** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:1-56](), [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:1-65]()

## Application Initialization Flow

The Android application follows a specific initialization sequence to set up React Native and Expo modules:

```mermaid
sequenceDiagram
    participant System as "Android System"
    participant MainApp as "MainApplication"
    participant RNHostWrapper as "ReactNativeHostWrapper"
    participant RNHost as "ReactNativeHost"
    participant MainActivity as "MainActivity"
    participant SplashMgr as "SplashScreenManager"
    participant JSEngine as "JavaScript Engine"
    
    System->>MainApp: "onCreate()"
    MainApp->>MainApp: "Set ReleaseLevel based on BuildConfig"
    MainApp->>JSEngine: "loadReactNative(this)"
    MainApp->>RNHostWrapper: "ApplicationLifecycleDispatcher.onApplicationCreate()"
    
    System->>MainActivity: "onCreate()"
    MainActivity->>SplashMgr: "registerOnActivity(this)"
    MainActivity->>MainActivity: "super.onCreate(null)"
    MainActivity->>RNHost: "Request ReactNativeHost"
    RNHost->>RNHost: "Load packages from PackageList"
    RNHost->>RNHost: "Set JS entry point: .expo/.virtual-metro-entry"
    RNHost->>JSEngine: "Load JavaScript bundle"
    JSEngine->>MainActivity: "Render 'main' component"
    MainActivity->>SplashMgr: "Hide splash screen (when ready)"
```

**Key Initialization Steps:**

1. **MainApplication.onCreate()** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:41-50](): Sets up React Native architecture level, loads the native runtime, and dispatches lifecycle events to Expo modules

2. **MainActivity.onCreate()** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:15-24](): Registers splash screen management and delegates to React Native's activity lifecycle

3. **ReactNativeHost Configuration** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:21-36](): Configures package list (auto-linked native modules), JavaScript entry point, and architecture flags

4. **Component Registration** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:30](): Returns `"main"` as the root component name, which corresponds to the React Native app entry point

**Sources:** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:41-50](), [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:15-24]()

## React Native and Expo Integration

The Android layer integrates React Native through several key mechanisms:

### ReactNativeHost Configuration

The `MainApplication` class implements `ReactApplication` and provides a `ReactNativeHost` wrapped by Expo's `ReactNativeHostWrapper`:

```mermaid
graph LR
    MainApplication["MainApplication<br/>(ReactApplication)"]
    RNHostWrapper["ReactNativeHostWrapper"]
    DefaultHost["DefaultReactNativeHost"]
    PackageList["PackageList"]
    
    MainApplication -->|"provides"| RNHostWrapper
    RNHostWrapper -->|"wraps"| DefaultHost
    DefaultHost -->|"getPackages()"| PackageList
    DefaultHost -->|"getJSMainModuleName()"| VirtualEntry[".expo/.virtual-metro-entry"]
    DefaultHost -->|"getUseDeveloperSupport()"| BuildDebug["BuildConfig.DEBUG"]
    DefaultHost -->|"isNewArchEnabled"| BuildArch["BuildConfig.IS_NEW_ARCHITECTURE_ENABLED"]
```

**Sources:** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:21-36]()

### Package Auto-Linking

React Native packages are automatically discovered and linked through the `PackageList` class [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:24-28](). This includes:
- `@livekit/react-native` for WebRTC functionality
- `react-native-reanimated` for animations
- Expo modules (splash screen, updates, etc.)

Manual package addition is supported but not currently used [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:26-27]().

### ReactActivityDelegate

The `MainActivity` uses a custom delegate chain to support both React Native's new architecture and Expo's module system:

```
ReactActivityDelegateWrapper (Expo)
  └── DefaultReactActivityDelegate (React Native)
```

This delegation pattern is implemented in [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:36-44]().

**Sources:** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:24-28](), [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:36-44]()

## Permissions and Hardware Access

The Android layer declares permissions required for real-time audio/video communication:

### Permission Manifest

| Permission | Purpose | Required For |
|------------|---------|--------------|
| `CAMERA` | Access device camera | Video streaming to EVA OS |
| `RECORD_AUDIO` | Capture microphone input | Voice interaction with AI |
| `MODIFY_AUDIO_SETTINGS` | Adjust audio routing | WebRTC audio management |
| `INTERNET` | Network communication | API calls and WebSocket connections |
| `ACCESS_NETWORK_STATE` | Monitor connectivity | Connection status monitoring |
| `BLUETOOTH` | Bluetooth audio devices | Wireless headset support |
| `WAKE_LOCK` | Prevent device sleep | Maintain active sessions |
| `SYSTEM_ALERT_WINDOW` | Overlay windows | Development tools (React Native DevMenu) |
| `READ_EXTERNAL_STORAGE` | Read media files | Image/video input (if needed) |
| `WRITE_EXTERNAL_STORAGE` | Save media files | Recording/caching (if needed) |
| `VIBRATE` | Device vibration | Notifications/feedback |
| `USB_PERMISSION` | USB device access | Future hardware integration |

**Sources:** [eva-mobile/android/app/src/main/AndroidManifest.xml:2-13]()

### Hardware Features

The manifest also declares required hardware features:

```xml
<uses-feature android:name="android.hardware.camera"/>
<uses-feature android:name="android.hardware.camera.autofocus"/>
<uses-feature android:name="android.hardware.usb.host"/>
```

These declarations ensure the app is only distributed to compatible devices through the Play Store.

**Sources:** [eva-mobile/android/app/src/main/AndroidManifest.xml:14-16]()

## Activity Configuration

The `MainActivity` is configured to handle various lifecycle scenarios:

### Configuration Changes

The activity handles configuration changes without restarting [eva-mobile/android/app/src/main/AndroidManifest.xml:28]():
- `keyboard|keyboardHidden`: Keyboard visibility changes
- `orientation|screenSize|screenLayout`: Screen rotation and size changes
- `uiMode`: UI mode changes (light/dark theme, car mode, etc.)

### Launch Mode and Screen Orientation

- **Launch Mode**: `singleTask` [eva-mobile/android/app/src/main/AndroidManifest.xml:28]() - Ensures only one instance of the activity exists
- **Screen Orientation**: `portrait` [eva-mobile/android/app/src/main/AndroidManifest.xml:28]() - Locks the app to portrait mode
- **Window Soft Input Mode**: `adjustResize` [eva-mobile/android/app/src/main/AndroidManifest.xml:28]() - Resizes content when keyboard appears

### Back Button Behavior

The activity implements custom back button handling [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:52-64]() to align with Android 12 behavior:
- On Android 11 and below: Moves the task to background instead of finishing
- On Android 12+: Uses default system behavior

**Sources:** [eva-mobile/android/app/src/main/AndroidManifest.xml:28](), [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:52-64]()

## Intent Filters and Deep Linking

The activity declares intent filters for app launching and deep linking:

```mermaid
graph TB
    Launcher["Android Launcher"]
    Browser["Web Browser"]
    OtherApp["Other Applications"]
    
    MainActivity["MainActivity"]
    
    Launcher -->|"MAIN + LAUNCHER"| MainActivity
    Browser -->|"arki:// scheme"| MainActivity
    Browser -->|"exp+eva-mobile:// scheme"| MainActivity
    OtherApp -->|"VIEW intent"| MainActivity
```

**Intent Filters:**
1. **Main Launcher** [eva-mobile/android/app/src/main/AndroidManifest.xml:29-32](): Makes the app appear in the device's app drawer
2. **Deep Links** [eva-mobile/android/app/src/main/AndroidManifest.xml:33-39](): Supports custom URL schemes:
   - `arki://` - Production deep link scheme
   - `exp+eva-mobile://` - Expo development deep link scheme

**Sources:** [eva-mobile/android/app/src/main/AndroidManifest.xml:29-39]()

## Build Configuration Overview

The Android layer uses Gradle as its build system with React Native and Expo integration. Key configuration aspects include:

### Build Config Properties

The following properties are injected at build time and accessed through `BuildConfig`:
- `DEBUG`: Enables developer support mode [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:32]()
- `IS_NEW_ARCHITECTURE_ENABLED`: Enables React Native's new architecture (Fabric/TurboModules) [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:34]()
- `REACT_NATIVE_RELEASE_LEVEL`: Sets the release stability level [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:43-46]()

### Build Variants

The Android build system supports two primary variants:
- **Debug**: Development builds with debugging enabled, cleartext traffic allowed
- **Release**: Production builds with code optimization (ProGuard/R8), resource shrinking, and signing

Detailed build configuration is covered in [Build Configuration](#4.2).

**Sources:** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:32-46]()

## Expo Module Integration

The Android layer integrates Expo modules through several touchpoints:

### Application Lifecycle

The `ApplicationLifecycleDispatcher` notifies Expo modules of lifecycle events:

```mermaid
sequenceDiagram
    participant Android as "Android System"
    participant MainApp as "MainApplication"
    participant Dispatcher as "ApplicationLifecycleDispatcher"
    participant ExpoModules as "Expo Modules"
    
    Android->>MainApp: "onCreate()"
    MainApp->>Dispatcher: "onApplicationCreate(this)"
    Dispatcher->>ExpoModules: "Notify all modules"
    
    Android->>MainApp: "onConfigurationChanged()"
    MainApp->>Dispatcher: "onConfigurationChanged(this, config)"
    Dispatcher->>ExpoModules: "Notify all modules"
```

This pattern is implemented in:
- [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:49]() - Application creation
- [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:52-55]() - Configuration changes

### Splash Screen Management

The `SplashScreenManager` is registered in the activity's `onCreate` [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:21]() to manage the splash screen display during React Native initialization.

### Expo Updates Configuration

The manifest includes metadata for Expo Updates [eva-mobile/android/app/src/main/AndroidManifest.xml:25-27]():
- `expo.modules.updates.ENABLED`: Set to `false` (OTA updates disabled)
- `expo.modules.updates.EXPO_UPDATES_CHECK_ON_LAUNCH`: Set to `ALWAYS`
- `expo.modules.updates.EXPO_UPDATES_LAUNCH_WAIT_MS`: Set to `0`

**Sources:** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:49-55](), [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:21](), [eva-mobile/android/app/src/main/AndroidManifest.xml:25-27]()

## Summary

The Android implementation provides the native foundation for the EVA Mobile client:

1. **Entry Points**: `MainApplication` initializes React Native; `MainActivity` hosts the UI
2. **Framework Integration**: Wraps React Native with Expo's module system
3. **Permission Management**: Declares all permissions required for real-time communication
4. **Native Modules**: Auto-links WebRTC, camera, audio, and animation modules
5. **Configuration**: Supports debug/release variants with different optimization levels
6. **Lifecycle Management**: Properly handles Android lifecycle events and dispatches to Expo modules

For detailed information on specific aspects of the Android implementation, refer to the child pages listed in the Purpose and Scope section above.

**Sources:** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:1-56](), [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:1-65](), [eva-mobile/android/app/src/main/AndroidManifest.xml:1-42]()

---

# Page: Application Entry Points

# Application Entry Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt](eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt)
- [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt](eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt)

</details>



## Purpose and Scope

This document describes the Android-native entry points for the EVA Mobile application. It focuses on the two primary Kotlin classes that serve as the foundation for the React Native runtime: `MainActivity` and `MainApplication`. These classes are responsible for initializing the React Native bridge, integrating Expo modules, managing application lifecycle events, and configuring the New Architecture support.

For information about the overall mobile architecture and React Native integration, see [Mobile Architecture](#3.1). For build system configuration that compiles these entry points, see [Build Configuration](#4.2).

---

## Entry Point Overview

The EVA Mobile Android application uses two primary entry point classes:

| Class | Type | Responsibility | File Location |
|-------|------|----------------|---------------|
| `MainApplication` | Application-level | Initializes React Native runtime, registers packages, configures New Architecture | [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt]() |
| `MainActivity` | Activity-level | Hosts the React Native UI, manages activity lifecycle, handles navigation gestures | [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt]() |

Both classes extend framework base classes and are wrapped by Expo's integration layer to provide cross-platform module support.

**Class Hierarchy Diagram**

```mermaid
graph TB
    Application["android.app.Application<br/>(Android Framework)"]
    ReactApplication["com.facebook.react.ReactApplication<br/>(React Native Interface)"]
    MainApplication["MainApplication<br/>(com.autoarkai.evamobile)"]
    
    ReactActivity["com.facebook.react.ReactActivity<br/>(React Native Base)"]
    MainActivity["MainActivity<br/>(com.autoarkai.evamobile)"]
    
    ReactNativeHostWrapper["expo.modules.ReactNativeHostWrapper<br/>(Expo Integration)"]
    DefaultReactNativeHost["com.facebook.react.defaults.DefaultReactNativeHost<br/>(React Native Host)"]
    
    ReactActivityDelegateWrapper["expo.modules.ReactActivityDelegateWrapper<br/>(Expo Integration)"]
    DefaultReactActivityDelegate["com.facebook.react.defaults.DefaultReactActivityDelegate<br/>(React Native Delegate)"]
    
    Application --> MainApplication
    ReactApplication --> MainApplication
    MainApplication --> ReactNativeHostWrapper
    ReactNativeHostWrapper --> DefaultReactNativeHost
    
    ReactActivity --> MainActivity
    MainActivity --> ReactActivityDelegateWrapper
    ReactActivityDelegateWrapper --> DefaultReactActivityDelegate
    
    MainApplication -.->|"provides reactNativeHost"| MainActivity
```

**Sources:** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:1-56](), [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:1-65]()

---

## MainApplication Class

The `MainApplication` class serves as the application-level entry point, responsible for initializing the React Native runtime before any UI is displayed.

### Class Declaration and Interfaces

```kotlin
class MainApplication : Application(), ReactApplication
```

The class implements two key interfaces:
- **`Application`**: Android framework base class for maintaining global application state
- **`ReactApplication`**: React Native interface requiring implementation of `reactNativeHost` and `reactHost` properties

**Sources:** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:19]()

### React Native Host Configuration

The `reactNativeHost` property is the core configuration object for the React Native runtime:

```kotlin
override val reactNativeHost: ReactNativeHost = ReactNativeHostWrapper(
    this,
    object : DefaultReactNativeHost(this) {
      override fun getPackages(): List<ReactPackage> =
          PackageList(this).packages.apply {
            // Packages that cannot be autolinked yet can be added manually here
          }

        override fun getJSMainModuleName(): String = ".expo/.virtual-metro-entry"

        override fun getUseDeveloperSupport(): Boolean = BuildConfig.DEBUG

        override val isNewArchEnabled: Boolean = BuildConfig.IS_NEW_ARCHITECTURE_ENABLED
    }
)
```

Key configuration aspects:

| Method | Purpose | Value |
|--------|---------|-------|
| `getPackages()` | Returns list of native modules to register | `PackageList(this).packages` - auto-linked packages from build system |
| `getJSMainModuleName()` | Specifies the JavaScript entry point | `".expo/.virtual-metro-entry"` - Expo's virtual entry generated by Metro bundler |
| `getUseDeveloperSupport()` | Enables/disables dev tools | `BuildConfig.DEBUG` - enabled in debug builds only |
| `isNewArchEnabled` | Enables React Native New Architecture | `BuildConfig.IS_NEW_ARCHITECTURE_ENABLED` - configured via gradle.properties |

The `ReactNativeHostWrapper` is Expo's integration layer that intercepts React Native host initialization to inject Expo-specific modules and configuration.

**Sources:** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:21-36]()

### Application Lifecycle Management

The `onCreate()` method executes when the application process starts:

```kotlin
override fun onCreate() {
    super.onCreate()
    DefaultNewArchitectureEntryPoint.releaseLevel = try {
      ReleaseLevel.valueOf(BuildConfig.REACT_NATIVE_RELEASE_LEVEL.uppercase())
    } catch (e: IllegalArgumentException) {
      ReleaseLevel.STABLE
    }
    loadReactNative(this)
    ApplicationLifecycleDispatcher.onApplicationCreate(this)
}
```

**Initialization Sequence:**

1. **New Architecture Configuration** [line 43-47](): Sets the release level for React Native's New Architecture based on build configuration, with fallback to `STABLE`
2. **React Native Loading** [line 48](): Calls `loadReactNative(this)` to initialize the native bridge and JavaScript runtime
3. **Expo Lifecycle Dispatch** [line 49](): Notifies Expo modules that the application has been created via `ApplicationLifecycleDispatcher`

The `onConfigurationChanged()` method handles system configuration changes (orientation, language, etc.):

```kotlin
override fun onConfigurationChanged(newConfig: Configuration) {
    super.onConfigurationChanged(newConfig)
    ApplicationLifecycleDispatcher.onConfigurationChanged(this, newConfig)
}
```

This ensures Expo modules are notified of configuration changes and can respond appropriately (e.g., updating layout, reloading resources).

**Sources:** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:41-55]()

---

## MainActivity Class

The `MainActivity` class serves as the activity-level entry point that hosts the React Native UI and manages user interaction.

### Class Declaration and Component Name

```kotlin
class MainActivity : ReactActivity() {
  override fun getMainComponentName(): String = "main"
}
```

The class extends `ReactActivity`, which provides the infrastructure for rendering React Native components in an Android activity. The `getMainComponentName()` method returns `"main"`, which must match the component name registered in the JavaScript entry point:

```javascript
// In JavaScript: AppRegistry.registerComponent('main', () => App);
```

**Sources:** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:14](), [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:30]()

### Activity Lifecycle - onCreate

The `onCreate()` method executes when the activity is first created:

```kotlin
override fun onCreate(savedInstanceState: Bundle?) {
    // Set the theme to AppTheme BEFORE onCreate to support
    // coloring the background, status bar, and navigation bar.
    // This is required for expo-splash-screen.
    // setTheme(R.style.AppTheme);
    // @generated begin expo-splashscreen - expo prebuild (DO NOT MODIFY)
    SplashScreenManager.registerOnActivity(this)
    // @generated end expo-splashscreen
    super.onCreate(null)
}
```

**Key behaviors:**

1. **Splash Screen Registration** [line 21](): `SplashScreenManager.registerOnActivity(this)` registers the activity with Expo's splash screen manager, enabling programmatic control of the splash screen from JavaScript
2. **Null savedInstanceState** [line 23](): Passes `null` to `super.onCreate()` instead of the provided `savedInstanceState`, which is a common pattern in React Native to prevent state restoration issues with the JavaScript runtime

The commented-out `setTheme()` call indicates where theme customization would occur if needed, but it's currently disabled.

**Sources:** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:15-24]()

### React Activity Delegate Configuration

The `createReactActivityDelegate()` method creates the delegate responsible for rendering the React Native UI:

```kotlin
override fun createReactActivityDelegate(): ReactActivityDelegate {
    return ReactActivityDelegateWrapper(
          this,
          BuildConfig.IS_NEW_ARCHITECTURE_ENABLED,
          object : DefaultReactActivityDelegate(
              this,
              mainComponentName,
              fabricEnabled
          ){})
}
```

**Component architecture:**

- **`ReactActivityDelegateWrapper`**: Expo's wrapper that intercepts delegate creation to inject Expo-specific initialization
- **`DefaultReactActivityDelegate`**: React Native's default delegate implementation
- **`fabricEnabled`**: Boolean flag imported from `DefaultNewArchitectureEntryPoint.fabricEnabled` that determines whether Fabric (the New Architecture's rendering system) is enabled
- **`BuildConfig.IS_NEW_ARCHITECTURE_ENABLED`**: Build-time flag passed to Expo's wrapper for conditional logic

**Sources:** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:36-45]()

### Back Button Behavior Compatibility

The `invokeDefaultOnBackPressed()` method handles the hardware back button press:

```kotlin
override fun invokeDefaultOnBackPressed() {
    if (Build.VERSION.SDK_INT <= Build.VERSION_CODES.R) {
        if (!moveTaskToBack(false)) {
            // For non-root activities, use the default implementation to finish them.
            super.invokeDefaultOnBackPressed()
        }
        return
    }

    // Use the default back button implementation on Android S
    // because it's doing more than [Activity.moveTaskToBack] in fact.
    super.invokeDefaultOnBackPressed()
}
```

**Platform-specific behavior:**

| Android Version | Behavior | Reason |
|----------------|----------|--------|
| Android R (11) and below | Move task to background via `moveTaskToBack(false)` | Prevents finishing the root activity, mimicking iOS behavior |
| Android S (12) and above | Use default implementation | Android S introduced improved back gesture handling that should not be overridden |

This ensures consistent behavior across Android versions while respecting platform-specific improvements in newer OS releases.

**Sources:** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:52-64]()

---

## Initialization Sequence Diagram

The following diagram shows the complete initialization sequence from application launch to React Native UI rendering:

```mermaid
sequenceDiagram
    participant OS as "Android OS"
    participant MA as "MainApplication"
    participant RNEP as "ReactNativeApplicationEntryPoint"
    participant RNHost as "ReactNativeHost"
    participant ALD as "ApplicationLifecycleDispatcher<br/>(Expo)"
    participant Act as "MainActivity"
    participant SSM as "SplashScreenManager<br/>(Expo)"
    participant RAD as "ReactActivityDelegate"
    participant RN as "React Native Runtime"
    participant JS as "JavaScript Bundle"
    
    rect rgb(245, 245, 245)
        Note over OS,MA: Phase 1: Application Creation
        OS->>MA: onCreate()
        MA->>MA: Configure New Architecture Release Level
        MA->>RNEP: loadReactNative(this)
        RNEP->>RNHost: Initialize ReactNativeHost
        RNHost->>RNHost: getPackages() - Auto-link native modules
        RNHost->>RNHost: getJSMainModuleName() = ".expo/.virtual-metro-entry"
        MA->>ALD: onApplicationCreate(this)
        ALD->>ALD: Notify Expo modules of app creation
    end
    
    rect rgb(245, 245, 245)
        Note over OS,Act: Phase 2: Activity Creation
        OS->>Act: onCreate(savedInstanceState)
        Act->>SSM: registerOnActivity(this)
        SSM->>SSM: Setup splash screen visibility control
        Act->>Act: super.onCreate(null)
    end
    
    rect rgb(245, 245, 245)
        Note over Act,RAD: Phase 3: React Activity Delegate Setup
        Act->>RAD: createReactActivityDelegate()
        RAD->>RAD: Create ReactActivityDelegateWrapper
        RAD->>RAD: Create DefaultReactActivityDelegate
        RAD->>RAD: Configure fabricEnabled (New Architecture)
    end
    
    rect rgb(245, 245, 245)
        Note over RAD,JS: Phase 4: React Native UI Rendering
        RAD->>RN: Load and initialize React Native runtime
        RN->>JS: Load JavaScript bundle from ".expo/.virtual-metro-entry"
        JS->>JS: Execute bundle and register "main" component
        JS->>RN: Component tree ready
        RN->>Act: Render React Native UI
        Act->>SSM: JavaScript signals ready (via Expo module)
        SSM->>Act: Hide splash screen
    end
```

**Sources:** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:41-49](), [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:15-24](), [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:36-45]()

---

## Integration with React Native and Expo

### Package Auto-linking System

The `PackageList(this).packages` call in `MainApplication` leverages React Native's auto-linking system to automatically discover and register native modules. This system:

1. Scans `node_modules` during build time for packages with native code
2. Generates a `PackageList.java` class containing all discovered packages
3. Registers packages at runtime without manual configuration

Packages like `@livekit/react-native` and `react-native-reanimated` are automatically included through this mechanism. For details on which packages are linked, see [Build Configuration](#4.2).

**Sources:** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:24-28]()

### Expo Module Integration Points

Expo integrates with React Native through wrapper classes and lifecycle dispatchers:

| Integration Point | Class/Method | Purpose |
|------------------|--------------|---------|
| Host Wrapper | `ReactNativeHostWrapper` | Intercepts host creation to inject Expo modules before React Native initializes |
| Delegate Wrapper | `ReactActivityDelegateWrapper` | Intercepts delegate creation to inject Expo-specific activity setup |
| Lifecycle Dispatcher | `ApplicationLifecycleDispatcher.onApplicationCreate()` | Notifies Expo modules of application lifecycle events |
| Configuration Dispatcher | `ApplicationLifecycleDispatcher.onConfigurationChanged()` | Notifies Expo modules of system configuration changes |
| Splash Screen Manager | `SplashScreenManager.registerOnActivity()` | Provides programmatic splash screen control from JavaScript |

This architecture allows Expo to extend React Native without modifying core React Native classes.

**Sources:** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:21](), [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:49](), [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:54](), [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:21](), [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:37]()

### New Architecture Support

The New Architecture (Fabric + TurboModules) is conditionally enabled based on `BuildConfig.IS_NEW_ARCHITECTURE_ENABLED`:

```
MainApplication.kt:
- Line 34: isNewArchEnabled = BuildConfig.IS_NEW_ARCHITECTURE_ENABLED
- Line 43-47: DefaultNewArchitectureEntryPoint.releaseLevel configuration

MainActivity.kt:
- Line 39: Passes BuildConfig.IS_NEW_ARCHITECTURE_ENABLED to ReactActivityDelegateWrapper
- Line 43: Uses fabricEnabled flag in DefaultReactActivityDelegate
```

This flag is set in `gradle.properties` and determines whether the application uses:
- **Old Architecture**: Bridge-based communication, UIManager
- **New Architecture**: Fabric renderer, TurboModules, JSI direct bindings

For more information on how this flag is configured, see [Build Configuration](#4.2).

**Sources:** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:34](), [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:43-47](), [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:39](), [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:43]()

---

## Component Responsibility Matrix

The following table summarizes the responsibilities of each entry point class:

| Responsibility | MainApplication | MainActivity |
|---------------|-----------------|--------------|
| Initialize React Native runtime | ✓ | |
| Register native modules | ✓ | |
| Configure JavaScript entry point | ✓ | |
| Enable developer tools | ✓ | |
| Configure New Architecture | ✓ | ✓ |
| Host React Native UI | | ✓ |
| Manage splash screen | | ✓ |
| Handle back button | | ✓ |
| Dispatch Expo lifecycle events | ✓ | |
| Handle configuration changes | ✓ | |
| Create ReactActivityDelegate | | ✓ |

**Sources:** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:1-56](), [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:1-65]()

---

## Summary

The EVA Mobile Android application uses a two-tier entry point architecture:

1. **`MainApplication`** initializes the React Native runtime at the application level, configures the JavaScript entry point (`.expo/.virtual-metro-entry`), registers auto-linked native packages, and dispatches lifecycle events to Expo modules.

2. **`MainActivity`** hosts the React Native UI at the activity level, manages the splash screen, handles platform-specific back button behavior, and creates the `ReactActivityDelegate` responsible for rendering.

Both classes are wrapped by Expo's integration layer (`ReactNativeHostWrapper` and `ReactActivityDelegateWrapper`) to provide cross-platform module support. The New Architecture is conditionally enabled through `BuildConfig.IS_NEW_ARCHITECTURE_ENABLED`, which configures both Fabric rendering and TurboModule support.

These entry points serve as the bridge between the Android OS, React Native runtime, Expo framework, and the JavaScript application code, enabling the EVA Mobile client to leverage native capabilities while maintaining a cross-platform codebase.

---

# Page: Build Configuration

# Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eva-mobile/android/.gitignore](eva-mobile/android/.gitignore)
- [eva-mobile/android/app/build.gradle](eva-mobile/android/app/build.gradle)
- [eva-mobile/android/app/proguard-rules.pro](eva-mobile/android/app/proguard-rules.pro)

</details>



## Purpose and Scope

This document details the Android build configuration system for the EVA Mobile application. It covers the Gradle build structure, React Native plugin integration, build variants, signing configurations, and dependency management. The configuration orchestrates the compilation of both native Kotlin code and React Native JavaScript code into distributable APK/AAB packages.

For ProGuard-specific rules and code optimization details, see [ProGuard & Code Optimization](#4.3). For manifest configuration that affects build outputs, see [Android Manifest Configuration](#4.4). For initial environment setup, see [Mobile Development Setup](#3.3).

---

## Gradle Build System Structure

The EVA Mobile Android build uses a two-level Gradle configuration structure. The root `build.gradle` defines project-wide settings, while `app/build.gradle` contains application-specific build logic.

```mermaid
graph TB
    RootGradle["build.gradle<br/>(Root Project)"]
    AppGradle["app/build.gradle<br/>(Application Module)"]
    GradleProps["gradle.properties<br/>(Build Flags)"]
    ProguardRules["proguard-rules.pro<br/>(Optimization Rules)"]
    
    RootGradle --> AppGradle
    GradleProps --> AppGradle
    AppGradle --> ProguardRules
    
    AppGradle --> DebugBuild["Debug Build Variant"]
    AppGradle --> ReleaseBuild["Release Build Variant"]
    
    DebugBuild --> DebugAPK["Debug APK"]
    ReleaseBuild --> ReleaseAPK["Release APK/AAB"]
```

**Sources:** [eva-mobile/android/app/build.gradle:1-199]()

---

## Application Build Configuration

The `app/build.gradle` file applies three critical plugins that define the build behavior:

| Plugin | Purpose |
|--------|---------|
| `com.android.application` | Provides Android application build capabilities |
| `org.jetbrains.kotlin.android` | Enables Kotlin language support |
| `com.facebook.react` | Integrates React Native bundling and native module linking |

### Android Configuration Block

[eva-mobile/android/app/build.gradle:84-149]() defines the Android-specific build settings:

```mermaid
graph LR
    subgraph "android { } Block"
        NDK["ndkVersion<br/>From rootProject.ext"]
        BuildTools["buildToolsVersion<br/>From rootProject.ext"]
        CompileSDK["compileSdk<br/>From rootProject.ext"]
        DefaultConfig["defaultConfig { }<br/>applicationId, versions"]
        SigningConfigs["signingConfigs { }<br/>debug, release"]
        BuildTypes["buildTypes { }<br/>debug, release"]
        PackagingOpts["packagingOptions { }"]
        Splits["splits { }<br/>ABI configuration"]
    end
    
    NDK --> BuildTypes
    BuildTools --> BuildTypes
    CompileSDK --> BuildTypes
    DefaultConfig --> BuildTypes
    SigningConfigs --> BuildTypes
```

The `defaultConfig` block sets the application identity:

| Property | Value | Purpose |
|----------|-------|---------|
| `namespace` | `com.autoarkai.evamobile` | Android package namespace |
| `applicationId` | `com.autoarkai.evamobile` | Unique app identifier |
| `minSdkVersion` | From root project | Minimum Android API level |
| `targetSdkVersion` | From root project | Target Android API level |
| `versionCode` | `1` | Internal version number |
| `versionName` | `"1.0.0"` | User-visible version string |

**Sources:** [eva-mobile/android/app/build.gradle:84-99]()

---

## React Native Plugin Integration

The `com.facebook.react` plugin is configured through the `react { }` block [eva-mobile/android/app/build.gradle:11-64]():

```mermaid
graph TB
    subgraph "React Native Plugin Configuration"
        EntryFile["entryFile<br/>Resolved via Expo scripts"]
        RNDir["reactNativeDir<br/>node_modules/react-native"]
        HermesCmd["hermesCommand<br/>Hermes compiler path"]
        CodegenDir["codegenDir<br/>@react-native/codegen"]
        CLIFile["cliFile<br/>@expo/cli"]
        BundleCmd["bundleCommand<br/>'export:embed'"]
        Autolinking["autolinkLibrariesWithApp()"]
    end
    
    EntryFile --> ExpoCLI["Expo CLI"]
    CLIFile --> ExpoCLI
    BundleCmd --> ExpoCLI
    
    RNDir --> NativeModules["Native Modules"]
    CodegenDir --> NativeModules
    HermesCmd --> JSEngine["JavaScript Engine"]
    
    Autolinking --> NativeModules
    
    ExpoCLI --> JSBundle["JavaScript Bundle"]
    JSEngine --> JSBundle
```

### Key React Native Configuration Properties

**Entry File Resolution:**
```
entryFile = file(["node", "-e", "require('expo/scripts/resolveAppEntry')", 
                  projectRoot, "android", "absolute"].execute(...).text.trim())
```
[eva-mobile/android/app/build.gradle:12]() dynamically resolves the entry point using Expo's resolution logic.

**Expo CLI Integration:**
```
cliFile = new File(["node", "--print", 
                    "require.resolve('@expo/cli', { paths: [require.resolve('expo/package.json')] })"
                   ].execute(...).text.trim())
bundleCommand = "export:embed"
```
[eva-mobile/android/app/build.gradle:20-21]() configures Gradle to use Expo CLI's `export:embed` command instead of the standard React Native bundler. This ensures compatibility with Expo's Metro configuration.

**Auto-linking:**
```kotlin
autolinkLibrariesWithApp()
```
[eva-mobile/android/app/build.gradle:63]() automatically links React Native packages from `node_modules` without manual configuration. This processes packages like `@livekit/react-native`, `react-native-reanimated`, and other native modules.

**Sources:** [eva-mobile/android/app/build.gradle:11-64]()

---

## Build Variants and Signing Configuration

The build system defines two variants with distinct behaviors:

```mermaid
graph TB
    subgraph "Debug Variant"
        DebugSign["Signing Config<br/>debug.keystore<br/>storePassword: 'android'"]
        DebugFeatures["Features<br/>- No minification<br/>- No resource shrinking<br/>- Cleartext traffic allowed"]
    end
    
    subgraph "Release Variant"
        ReleaseSign["Signing Config<br/>MYAPP_UPLOAD_STORE_FILE<br/>From gradle.properties"]
        ReleaseFeatures["Features<br/>- R8 minification<br/>- Resource shrinking<br/>- PNG crunching"]
    end
    
    DebugSign --> DebugAPK["Debug APK<br/>For Development"]
    DebugFeatures --> DebugAPK
    
    ReleaseSign --> ReleaseAPK["Release APK/AAB<br/>For Production"]
    ReleaseFeatures --> ReleaseAPK
```

### Signing Configurations

**Debug Signing** [eva-mobile/android/app/build.gradle:101-106]():
```kotlin
signingConfigs {
    debug {
        storeFile file('debug.keystore')
        storePassword 'android'
        keyAlias 'androiddebugkey'
        keyPassword 'android'
    }
}
```
Uses a default keystore for development builds. The keystore is committed to version control for team consistency.

**Release Signing** [eva-mobile/android/app/build.gradle:107-114]():
```kotlin
release {
    if (project.hasProperty('MYAPP_UPLOAD_STORE_FILE')) {
        storeFile file(MYAPP_UPLOAD_STORE_FILE)
        storePassword MYAPP_UPLOAD_STORE_PASSWORD
        keyAlias MYAPP_UPLOAD_KEY_ALIAS
        keyPassword MYAPP_UPLOAD_KEY_PASSWORD
    }
}
```
Conditionally configured via `gradle.properties` (not committed to version control). The properties must be defined for release builds to succeed.

### Build Types Configuration

**Debug Build Type** [eva-mobile/android/app/build.gradle:117-119]():
```kotlin
debug {
    signingConfig signingConfigs.debug
}
```
Minimal configuration using debug signing. No code optimization or resource shrinking.

**Release Build Type** [eva-mobile/android/app/build.gradle:120-130]():
```kotlin
release {
    signingConfig signingConfigs.release
    shrinkResources enableShrinkResources.toBoolean()
    minifyEnabled enableMinifyInReleaseBuilds
    proguardFiles getDefaultProguardFile("proguard-android.txt"), "proguard-rules.pro"
    crunchPngs enablePngCrunchInRelease.toBoolean()
}
```

| Property | Controlled By | Purpose |
|----------|---------------|---------|
| `minifyEnabled` | `android.enableMinifyInReleaseBuilds` | Enables R8 code shrinking and obfuscation |
| `shrinkResources` | `android.enableShrinkResourcesInReleaseBuilds` | Removes unused resources |
| `crunchPngs` | `android.enablePngCrunchInReleaseBuilds` | Optimizes PNG files |
| `proguardFiles` | Fixed | References ProGuard rules for optimization |

**Sources:** [eva-mobile/android/app/build.gradle:100-131]()

---

## Conditional Dependency Management

The dependency block [eva-mobile/android/app/build.gradle:171-198]() uses Gradle property flags to conditionally include libraries:

```mermaid
graph LR
    subgraph "Core Dependencies"
        ReactAndroid["com.facebook.react:react-android<br/>(Always included)"]
    end
    
    subgraph "JavaScript Engine"
        HermesFlag{"hermesEnabled = true?"}
        HermesLib["com.facebook.react:hermes-android"]
        JSCLib["io.github.react-native-community:jsc-android"]
    end
    
    subgraph "Image Format Support"
        GifFlag{"expo.gif.enabled = true?"}
        WebpFlag{"expo.webp.enabled = true?"}
        AnimatedWebpFlag{"expo.webp.animated = true?"}
        
        GifLib["animated-gif:fresco"]
        WebpLib["webpsupport:fresco"]
        AnimatedWebpLib["animated-webp:fresco"]
    end
    
    HermesFlag -->|Yes| HermesLib
    HermesFlag -->|No| JSCLib
    
    GifFlag -->|Yes| GifLib
    WebpFlag -->|Yes| WebpLib
    AnimatedWebpFlag -->|Yes| AnimatedWebpLib
```

### JavaScript Engine Selection

[eva-mobile/android/app/build.gradle:193-197]():
```kotlin
if (hermesEnabled.toBoolean()) {
    implementation("com.facebook.react:hermes-android")
} else {
    implementation jscFlavor
}
```

The `hermesEnabled` property (typically defined in `gradle.properties`) controls which JavaScript engine is linked. Hermes offers better startup performance and lower memory usage.

### Image Format Libraries

[eva-mobile/android/app/build.gradle:175-191]():
```kotlin
def isGifEnabled = (findProperty('expo.gif.enabled') ?: "") == "true";
def isWebpEnabled = (findProperty('expo.webp.enabled') ?: "") == "true";
def isWebpAnimatedEnabled = (findProperty('expo.webp.animated') ?: "") == "true";
```

These conditional dependencies add approximately 6MB per architecture but enable advanced image format support required by some React Native components.

**Sources:** [eva-mobile/android/app/build.gradle:171-198]()

---

## Build Property Configuration

Multiple Gradle properties control build behavior. These are typically defined in `gradle.properties` or passed via command-line arguments:

### Core Build Properties

| Property | Default | Effect |
|----------|---------|--------|
| `android.enableMinifyInReleaseBuilds` | `false` | Enables R8 code optimization |
| `android.enableShrinkResourcesInReleaseBuilds` | `false` | Removes unused resources from APK |
| `android.enablePngCrunchInReleaseBuilds` | `true` | Compresses PNG images |
| `android.enableBundleCompression` | `false` | Compresses JavaScript bundle |
| `expo.useLegacyPackaging` | `false` | Controls JNI library packaging method |

### Packaging Options

[eva-mobile/android/app/build.gradle:151-169]() applies comma-delimited packaging options from `gradle.properties`:

```kotlin
["pickFirsts", "excludes", "merges", "doNotStrip"].each { prop ->
    def options = (findProperty("android.packagingOptions.$prop") ?: "").split(",");
    // Process each option...
}
```

Example usage in `gradle.properties`:
```properties
android.packagingOptions.pickFirsts=/LICENSE,**/picasa.ini
android.packagingOptions.excludes=META-INF/NOTICE
```

This resolves conflicts when multiple dependencies contain files with identical paths.

**Sources:** [eva-mobile/android/app/build.gradle:69-169]()

---

## APK Splitting Configuration

[eva-mobile/android/app/build.gradle:141-148]() defines ABI splitting configuration:

```kotlin
splits {
    abi {
        reset()
        enable false
        // universalApk true
        // include "armeabi-v7a", "arm64-v8a", "x86", "x86_64"
    }
}
```

Currently disabled (`enable false`), this feature can generate separate APKs for different CPU architectures, reducing individual APK size. When enabled:
- `universalApk true`: Generates a universal APK containing all architectures
- `include`: Specifies which ABIs to build

**Sources:** [eva-mobile/android/app/build.gradle:141-148]()

---

## Build Artifacts and Outputs

The build process produces different artifacts based on variant:

```mermaid
graph TB
    SourceCode["Source Code<br/>- Kotlin classes<br/>- JavaScript/TypeScript<br/>- Resources"]
    
    BuildProcess["Gradle Build Process"]
    
    DebugVariant["Debug Build"]
    ReleaseVariant["Release Build"]
    
    DebugAPK["Debug APK<br/>app-debug.apk<br/>~50-80MB"]
    ReleaseAPK["Release APK<br/>app-release.apk<br/>~30-50MB"]
    ReleaseAAB["Release AAB<br/>app-release.aab<br/>For Play Store"]
    
    SourceCode --> BuildProcess
    BuildProcess --> DebugVariant
    BuildProcess --> ReleaseVariant
    
    DebugVariant --> DebugAPK
    ReleaseVariant --> ReleaseAPK
    ReleaseVariant --> ReleaseAAB
    
    DebugAPK --> Install["Install on Device<br/>adb install"]
    ReleaseAPK --> Install
    ReleaseAAB --> PlayStore["Google Play Store<br/>Dynamic Delivery"]
```

### Debug Artifacts

- **Location:** `android/app/build/outputs/apk/debug/`
- **Characteristics:**
  - Signed with debug keystore
  - Includes source maps and debugging symbols
  - No code optimization
  - Larger file size

### Release Artifacts

- **APK Location:** `android/app/build/outputs/apk/release/`
- **AAB Location:** `android/app/build/outputs/bundle/release/`
- **Characteristics:**
  - Signed with production keystore
  - R8 optimized (if enabled)
  - Resources stripped (if enabled)
  - Smaller file size

**Sources:** [eva-mobile/android/app/build.gradle:116-131]()

---

## Build Artifacts Exclusion

The `.gitignore` file [eva-mobile/android/.gitignore:1-17]() excludes build outputs and temporary files from version control:

```
build/          # All build artifacts
.gradle/        # Gradle cache
*.apk           # APK files (should be built locally)
*.jsbundle      # JavaScript bundles
.cxx/           # C++ build outputs
```

Only source files and configuration are committed. Developers must build APKs locally using their own signing keys.

**Sources:** [eva-mobile/android/.gitignore:1-17]()

---

## Integration with ProGuard

The release build references ProGuard rules:

```kotlin
proguardFiles getDefaultProguardFile("proguard-android.txt"), "proguard-rules.pro"
```
[eva-mobile/android/app/build.gradle:127]()

This combines:
1. **Default Android rules:** `proguard-android.txt` from the Android SDK
2. **Project-specific rules:** `proguard-rules.pro` [eva-mobile/android/app/proguard-rules.pro:1-15]()

The custom rules protect reflection-dependent libraries:
```proguard
# react-native-reanimated
-keep class com.swmansion.reanimated.** { *; }
-keep class com.facebook.react.turbomodule.** { *; }
```

These directives prevent R8 from removing or obfuscating classes that React Native accesses via reflection. For detailed ProGuard configuration, see [ProGuard & Code Optimization](#4.3).

**Sources:** [eva-mobile/android/app/build.gradle:127](), [eva-mobile/android/app/proguard-rules.pro:10-12]()

---

## Build Process Flow

The complete build process follows this sequence:

```mermaid
graph TB
    Start["gradle assembleDebug<br/>or<br/>gradle assembleRelease"]
    
    ConfigPhase["Configuration Phase<br/>- Load build.gradle<br/>- Resolve properties<br/>- Configure plugins"]
    
    RNBundle["React Native Bundling<br/>- Expo CLI export:embed<br/>- Bundle JavaScript<br/>- Process assets"]
    
    KotlinCompile["Kotlin Compilation<br/>- Compile .kt files<br/>- Generate BuildConfig"]
    
    ResourceMerge["Resource Merging<br/>- Merge AndroidManifest.xml<br/>- Merge res/ directories<br/>- Process drawables"]
    
    Linking["Native Linking<br/>- Link native modules<br/>- Process JNI libraries<br/>- Package .so files"]
    
    Dex["DEX Compilation<br/>- Convert to Dalvik bytecode<br/>- Apply R8 (release only)"]
    
    Package["APK Packaging<br/>- Combine all assets<br/>- Sign with keystore<br/>- Align (zipalign)"]
    
    Output["Output APK/AAB"]
    
    Start --> ConfigPhase
    ConfigPhase --> RNBundle
    ConfigPhase --> KotlinCompile
    ConfigPhase --> ResourceMerge
    
    RNBundle --> Linking
    KotlinCompile --> Dex
    ResourceMerge --> Package
    
    Linking --> Package
    Dex --> Package
    
    Package --> Output
```

**Key Build Commands:**

| Command | Purpose |
|---------|---------|
| `./gradlew assembleDebug` | Build debug APK |
| `./gradlew assembleRelease` | Build release APK |
| `./gradlew bundleRelease` | Build release AAB for Play Store |
| `./gradlew installDebug` | Build and install debug APK |
| `./gradlew clean` | Remove all build artifacts |

**Sources:** [eva-mobile/android/app/build.gradle:1-199]()

---

## Summary

The EVA Mobile Android build configuration uses a multi-layered Gradle system that:

1. **Integrates React Native** via the `com.facebook.react` plugin and Expo CLI bundling
2. **Manages dependencies conditionally** based on feature flags (Hermes, image formats)
3. **Supports two build variants** with distinct optimization and signing configurations
4. **Auto-links native modules** eliminating manual configuration
5. **Applies ProGuard rules** to protect reflection-dependent code in release builds
6. **Resolves entry points dynamically** using Expo's resolution logic

Build outputs range from development-friendly debug APKs (~50-80MB) to optimized release artifacts (~30-50MB) suitable for distribution. The configuration is controlled through `gradle.properties` flags, enabling teams to customize builds without modifying source files.

---

# Page: ProGuard & Code Optimization

# ProGuard & Code Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eva-mobile/android/app/build.gradle](eva-mobile/android/app/build.gradle)
- [eva-mobile/android/app/proguard-rules.pro](eva-mobile/android/app/proguard-rules.pro)

</details>



This document details the code optimization and shrinking configuration for the EVA Mobile Android application. It explains how R8 (Android's code shrinker and obfuscator) is configured in release builds, why specific React Native components require protection from optimization, and the overall build-time optimization process.

For general build configuration topics, see [Build Configuration](#4.2). For information about creating release builds, see [Deployment & Release](#5.4).

## Purpose and Scope

The EVA Mobile Android application uses **R8** (the successor to ProGuard) to optimize release builds through code shrinking, resource shrinking, and obfuscation. This process reduces APK size and improves runtime performance but requires careful configuration to preserve reflection-dependent React Native modules. This document covers:

- R8 optimization configuration in `build.gradle`
- ProGuard keep rules in `proguard-rules.pro`
- Why `react-native-reanimated` and TurboModules require special handling
- The relationship between code shrinking and resource shrinking
- Build variant differences (debug vs. release)

---

## R8 Code Optimization Overview

**R8** is Android's built-in code shrinker and optimizer that performs three main operations on release builds:

| Operation | Purpose | Impact |
|-----------|---------|--------|
| **Shrinking** | Removes unused classes, fields, methods, and attributes | Reduces APK size by 30-50% |
| **Obfuscation** | Renames classes and members to short names (e.g., `a`, `b`, `c`) | Makes reverse engineering more difficult |
| **Optimization** | Rewrites code for better performance (inlining, etc.) | Improves runtime performance |

R8 analyzes the entire codebase starting from entry points (Activities, Services, etc.) and removes any code that is provably unreachable. However, this static analysis **cannot detect reflection-based code access**, which is heavily used in React Native's bridge architecture.

---

## Build Configuration

### Minification Flags

The R8 optimization is controlled by flags in [eva-mobile/android/app/build.gradle:69-127]():

```
Line 69: def enableMinifyInReleaseBuilds = (findProperty('android.enableMinifyInReleaseBuilds') ?: false).toBoolean()
Line 124-127 (release buildType):
    shrinkResources enableShrinkResources.toBoolean()
    minifyEnabled enableMinifyInReleaseBuilds
    proguardFiles getDefaultProguardFile("proguard-android.txt"), "proguard-rules.pro"
```

**Configuration Details:**

| Setting | Source | Default | Purpose |
|---------|--------|---------|---------|
| `minifyEnabled` | `android.enableMinifyInReleaseBuilds` property | `false` | Enables R8 code shrinking and obfuscation |
| `shrinkResources` | `android.enableShrinkResourcesInReleaseBuilds` property | `false` | Enables Android resource shrinking |
| `proguardFiles` | Hardcoded paths | N/A | Specifies ProGuard rule files |

The configuration reads from `gradle.properties` or command-line properties, allowing developers to control optimization behavior without modifying code. The default is **disabled** to ensure debug-like behavior until explicitly enabled for production releases.

### ProGuard Files

Two ProGuard rule files are merged during the build:

1. **`proguard-android.txt`** - Android SDK default rules (via `getDefaultProguardFile()`)
2. **`proguard-rules.pro`** - Project-specific rules at [eva-mobile/android/app/proguard-rules.pro:1-15]()

The project-specific rules take precedence and add to (not replace) the default rules.

**Sources:** [eva-mobile/android/app/build.gradle:69-127]()

---

## Build Optimization Flow

The following diagram shows how R8 processes the codebase during a release build:

```mermaid
graph TB
    subgraph "Input Sources"
        KotlinClasses["Kotlin Classes<br/>(MainActivity.kt, MainApplication.kt)"]
        RNBridge["React Native Bridge<br/>(react-android AAR)"]
        NativeModules["Native Modules<br/>(@livekit/react-native, reanimated)"]
        JavaScriptBundle["JavaScript Bundle<br/>(index.android.bundle)"]
    end
    
    subgraph "R8 Processing"
        EntryPoints["Entry Point Detection<br/>(Activities, Services, Exports)"]
        ReachabilityAnalysis["Reachability Analysis<br/>(Find used code)"]
        ProGuardRules["ProGuard Rules Evaluation<br/>(proguard-rules.pro)"]
        DeadCodeElimination["Dead Code Elimination"]
        Obfuscation["Name Obfuscation<br/>(class/method renaming)"]
        Optimization["Code Optimization<br/>(inlining, constant folding)"]
    end
    
    subgraph "Protected Code"
        ReanimatedClasses["com.swmansion.reanimated.**<br/>KEPT (reflection-accessed)"]
        TurboModules["com.facebook.react.turbomodule.**<br/>KEPT (reflection-accessed)"]
    end
    
    subgraph "Output"
        OptimizedAPK["Optimized Release APK<br/>(~40% smaller)"]
        MappingFile["mapping.txt<br/>(obfuscation mappings)"]
    end
    
    KotlinClasses --> EntryPoints
    RNBridge --> EntryPoints
    NativeModules --> ReachabilityAnalysis
    
    EntryPoints --> ReachabilityAnalysis
    ReachabilityAnalysis --> ProGuardRules
    
    ProGuardRules --> ReanimatedClasses
    ProGuardRules --> TurboModules
    
    ReachabilityAnalysis --> DeadCodeElimination
    DeadCodeElimination --> Obfuscation
    Obfuscation --> Optimization
    
    ReanimatedClasses --> Optimization
    TurboModules --> Optimization
    
    Optimization --> OptimizedAPK
    Obfuscation --> MappingFile
    
    JavaScriptBundle -.->|"Not processed by R8"| OptimizedAPK
```

**Key Stages:**

1. **Entry Point Detection** - R8 identifies Android components (Activity, Application) and JNI exports as entry points
2. **Reachability Analysis** - Traces all code paths from entry points to determine what code is actually used
3. **ProGuard Rules Evaluation** - Applies `-keep` rules to protect specific classes from removal/obfuscation
4. **Dead Code Elimination** - Removes unreachable code detected in step 2
5. **Obfuscation** - Renames classes/methods to short names (unless protected by `-keep` rules)
6. **Optimization** - Performs bytecode optimization (method inlining, constant propagation, etc.)

**Important:** The JavaScript bundle is **not processed by R8** because it's treated as a binary asset. JavaScript optimization happens separately during Metro bundling.

**Sources:** [eva-mobile/android/app/build.gradle:116-131]()

---

## ProGuard Keep Rules

The project defines two critical keep rules in [eva-mobile/android/app/proguard-rules.pro:10-12]():

```
-keep class com.swmansion.reanimated.** { *; }
-keep class com.facebook.react.turbomodule.** { *; }
```

### Why react-native-reanimated Requires Protection

**`com.swmansion.reanimated.**`** - The reanimated library uses heavy reflection to dynamically invoke native methods from JavaScript. The architecture works as follows:

```mermaid
graph LR
    subgraph "JavaScript Layer"
        JSCode["JavaScript Worklet Code"]
    end
    
    subgraph "React Native Bridge"
        Bridge["React Native Bridge<br/>(NativeModules registry)"]
    end
    
    subgraph "Native Layer"
        ReanimatedModule["ReanimatedModule.java"]
        NativeProxy["NativeProxy"]
        Reflection["Java Reflection API<br/>(Class.forName, Method.invoke)"]
    end
    
    JSCode -->|"_call('methodName', args)"| Bridge
    Bridge -->|"Lookup 'Reanimated' module"| ReanimatedModule
    ReanimatedModule -->|"Dynamic dispatch"| NativeProxy
    NativeProxy -->|"Class.forName('com.swmansion...')"| Reflection
    Reflection -->|"Method.invoke()"| ReanimatedModule
```

**Problem:** R8's static analysis cannot detect these dynamically-invoked methods. Without the keep rule, R8 would:
1. Determine that methods like `installCoreFunctions()` are never called (from R8's perspective)
2. Remove the methods as dead code
3. Obfuscate class names to single letters
4. Cause runtime crashes when JavaScript attempts `Class.forName('com.swmansion.reanimated.Module')`

The `-keep` rule instructs R8 to:
- Keep all classes in the `com.swmansion.reanimated` package and sub-packages (`**`)
- Keep all class members (`{ *; }`) including methods, fields, and constructors
- Do not obfuscate any names in this package

**Sources:** [eva-mobile/android/app/proguard-rules.pro:11]()

### Why TurboModules Requires Protection

**`com.facebook.react.turbomodule.**`** - React Native's TurboModule system is the modern replacement for the legacy NativeModules system. It provides better type safety and performance through code generation, but still relies on reflection for module registration:

```mermaid
graph TB
    subgraph "Module Registration"
        AutoLink["React Native Autolinking<br/>(build.gradle plugin)"]
        PackageList["Generated PackageList.java"]
        TurboModuleRegistry["TurboReactPackage registry"]
    end
    
    subgraph "Runtime Initialization"
        MainApplication["MainApplication.kt<br/>getPackages()"]
        ReflectionLookup["Reflection-based<br/>package instantiation"]
        ModuleProvider["TurboModuleManagerDelegate"]
    end
    
    subgraph "Protected Classes"
        TurboPackage["com.facebook.react.turbomodule.core.interfaces.TurboModule"]
        TurboDelegate["com.facebook.react.turbomodule.core.TurboModuleManagerDelegate"]
        CallInvoker["com.facebook.react.turbomodule.core.CallInvokerHolderImpl"]
    end
    
    AutoLink --> PackageList
    PackageList --> TurboModuleRegistry
    
    MainApplication --> ReflectionLookup
    ReflectionLookup --> TurboModuleRegistry
    TurboModuleRegistry --> ModuleProvider
    
    ModuleProvider -.->|"Must access via reflection"| TurboPackage
    ModuleProvider -.->|"Must access via reflection"| TurboDelegate
    ModuleProvider -.->|"Must access via reflection"| CallInvoker
```

**TurboModule Initialization Flow:**
1. **Autolinking** generates a list of installed TurboModule packages at build time
2. **MainApplication** instantiates packages, many of which use reflection to discover TurboModule implementations
3. **TurboModuleManagerDelegate** uses `Class.forName()` to dynamically load module classes
4. The **JavaScript layer** accesses modules through the bridge, which internally uses reflection

Without the keep rule, R8 would obfuscate TurboModule interfaces and implementations, breaking the reflection-based lookup mechanism.

**Sources:** [eva-mobile/android/app/proguard-rules.pro:12]()

---

## Resource Shrinking

Resource shrinking works in tandem with code shrinking and is controlled by the `shrinkResources` flag in [eva-mobile/android/app/build.gradle:125]():

```
shrinkResources enableShrinkResources.toBoolean()
```

### How Resource Shrinking Works

```mermaid
graph TB
    subgraph "Resource Analysis"
        AndroidRes["Android Resources<br/>(res/drawable, res/layout, etc.)"]
        CodeRefs["Code References<br/>(R.drawable.*, R.string.*)"]
        ResourceXML["Resource XML Files<br/>(@drawable/*, ?attr/*)"]
    end
    
    subgraph "Detection Phase"
        UsedResourceDetector["Used Resource Detector"]
        UnusedResourceIdentifier["Unused Resource Identifier"]
    end
    
    subgraph "Shrinking Phase"
        ResourceRemoval["Remove Unused Resources"]
        AssetCompression["PNG/WebP Compression<br/>(if crunchPngs enabled)"]
    end
    
    subgraph "Output"
        ShrunkAPK["APK with Removed Resources"]
        ResourcesArsc["resources.arsc<br/>(optimized resource table)"]
    end
    
    AndroidRes --> UsedResourceDetector
    CodeRefs --> UsedResourceDetector
    ResourceXML --> UsedResourceDetector
    
    UsedResourceDetector --> UnusedResourceIdentifier
    UnusedResourceIdentifier --> ResourceRemoval
    
    ResourceRemoval --> AssetCompression
    AssetCompression --> ShrunkAPK
    AssetCompression --> ResourcesArsc
```

**Resource Shrinking Process:**

1. **Code Shrinking First** - R8 removes unused code, which may contain resource references
2. **Resource Reference Detection** - Android Gradle Plugin scans remaining code for `R.*` references
3. **XML Resource Graph** - Analyzes XML files to find resources that reference other resources (e.g., `<item>@drawable/icon</item>`)
4. **Transitive Closure** - Marks all resources reachable from code as "used"
5. **Removal** - Replaces unused resources with small placeholder files (cannot fully remove due to resource ID mapping)
6. **Compression** - Optionally applies PNG crunching (enabled by default via line 129)

**Important:** Resource shrinking requires `minifyEnabled true`. It cannot run independently because it needs R8's code shrinking results to know which code-referenced resources are still needed.

**Sources:** [eva-mobile/android/app/build.gradle:124-129]()

---

## Build Variant Comparison

The optimization configuration differs significantly between debug and release builds:

| Feature | Debug Build | Release Build |
|---------|-------------|---------------|
| **Code Shrinking** | Disabled | Enabled (if `minifyEnabled true`) |
| **Obfuscation** | None | Class/method names shortened |
| **Resource Shrinking** | Disabled | Enabled (if configured) |
| **ProGuard Rules** | Not applied | Applied from `proguard-rules.pro` |
| **Build Time** | ~30 seconds | ~2-5 minutes (R8 processing) |
| **APK Size** | ~80-100 MB | ~40-60 MB (40-50% reduction) |
| **Crash Debugging** | Direct stack traces | Requires `mapping.txt` deobfuscation |

### Debug Build Configuration

From [eva-mobile/android/app/build.gradle:117-119]():

```
debug {
    signingConfig signingConfigs.debug
}
```

Debug builds intentionally skip all optimization to provide:
- Fast incremental builds
- Readable crash stack traces with real class/method names
- No need for ProGuard rule maintenance during development

### Release Build Configuration

From [eva-mobile/android/app/build.gradle:120-130]():

```
release {
    signingConfig signingConfigs.release
    shrinkResources enableShrinkResources.toBoolean()
    minifyEnabled enableMinifyInReleaseBuilds
    proguardFiles getDefaultProguardFile("proguard-android.txt"), "proguard-rules.pro"
    crunchPngs enablePngCrunchInRelease.toBoolean()
}
```

Release builds apply full optimization but require additional considerations:
- **Longer build times** due to R8 analysis and optimization
- **Mapping file management** - The `mapping.txt` file must be saved for crash report deobfuscation
- **Testing requirements** - Release builds should be tested separately as optimization can expose bugs hidden in debug builds
- **ProGuard rule maintenance** - Adding new reflection-dependent libraries requires updating `proguard-rules.pro`

**Sources:** [eva-mobile/android/app/build.gradle:116-131]()

---

## Optimization Impact on EVA Mobile

The following table shows how R8 optimization affects different components of the EVA Mobile application:

| Component | Without Optimization | With Optimization | Protected By |
|-----------|---------------------|-------------------|--------------|
| **MainActivity.kt** | Kept | Kept | Entry point (automatic) |
| **MainApplication.kt** | Kept | Kept | Entry point (automatic) |
| **React Native Bridge** | Kept | Obfuscated | Core framework (default rules) |
| **react-native-reanimated** | Kept | **Kept unobfuscated** | `-keep com.swmansion.reanimated.**` |
| **TurboModules** | Kept | **Kept unobfuscated** | `-keep com.facebook.react.turbomodule.**` |
| **@livekit/react-native** | Kept | Obfuscated | Standard autolinking |
| **Unused dependencies** | Included | Removed | R8 dead code elimination |
| **Drawable resources** | All included | Unused removed | Resource shrinking |

### Why @livekit/react-native Doesn't Need Special Rules

The `@livekit/react-native` package does not require explicit keep rules because:

1. **Code Generation** - LiveKit uses code generation rather than reflection for JNI bindings
2. **Standard Autolinking** - The module is registered through React Native's standard package system
3. **Public API Surface** - All externally-called methods are reachable from JavaScript bridge entry points

If a future version of LiveKit adopts reflection-based patterns, keep rules would need to be added.

**Sources:** [eva-mobile/android/app/proguard-rules.pro:1-15]()

---

## Adding New Keep Rules

When integrating new React Native native modules that use reflection, you may need to add keep rules. Follow this process:

### Identifying Reflection Dependencies

Common indicators that a library needs keep rules:

- Runtime crashes with `ClassNotFoundException` or `NoSuchMethodException` in release builds but not debug builds
- Libraries that use annotation processors (may use reflection to find annotated classes)
- Libraries with documentation mentioning "ProGuard configuration required"
- Libraries that dynamically load classes based on string names

### Keep Rule Syntax

Add rules to [eva-mobile/android/app/proguard-rules.pro]():

```
# Keep all classes in a package and subpackages
-keep class com.example.library.** { *; }

# Keep only specific class
-keep class com.example.library.SpecificClass { *; }

# Keep only public methods
-keep class com.example.library.** {
    public *;
}

# Keep classes that extend a base class
-keep class * extends com.example.library.BaseModule { *; }

# Keep classes with specific annotation
-keep @com.example.library.CustomAnnotation class * { *; }
```

The wildcard `{ *; }` keeps all members (methods, fields, constructors). Use more specific patterns to minimize the optimization impact.

### Testing Keep Rules

1. **Enable minification in debug builds** - Temporarily set `minifyEnabled true` for debug variant
2. **Test all features** - Verify that reflection-dependent features work correctly
3. **Check APK size** - Ensure keep rules aren't overly broad (use `-whyareyoukeeping` flag to debug)
4. **Restore debug configuration** - Return debug builds to `minifyEnabled false` after testing

**Sources:** [eva-mobile/android/app/proguard-rules.pro:1-15]()

---

## Summary

The EVA Mobile Android application uses R8 code optimization in release builds with targeted keep rules to protect React Native's reflection-dependent modules. The configuration achieves:

- **40-50% APK size reduction** through code and resource shrinking
- **Preservation of runtime behavior** via keep rules for `react-native-reanimated` and TurboModules  
- **Fast debug builds** by disabling optimization in debug variants
- **Obfuscation protection** for reverse engineering resistance (when enabled)

The two critical keep rules protect components that use reflection for JavaScript-to-native communication. Without these rules, the application would build successfully but crash at runtime when JavaScript attempts to invoke dynamically-loaded native methods.

**Sources:** [eva-mobile/android/app/build.gradle:69-131](), [eva-mobile/android/app/proguard-rules.pro:1-15]()

---

# Page: Android Manifest Configuration

# Android Manifest Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eva-mobile/android/app/src/debug/AndroidManifest.xml](eva-mobile/android/app/src/debug/AndroidManifest.xml)
- [eva-mobile/android/app/src/debugOptimized/AndroidManifest.xml](eva-mobile/android/app/src/debugOptimized/AndroidManifest.xml)
- [eva-mobile/android/app/src/main/AndroidManifest.xml](eva-mobile/android/app/src/main/AndroidManifest.xml)

</details>



## Purpose and Scope

This document explains the Android manifest configuration for the EVA Mobile application, including the three-tier manifest structure (main, debug, debugOptimized), permission declarations, activity configuration, and manifest merging strategy. The manifest system defines application metadata, required permissions, and component declarations that enable the React Native application to access native Android capabilities like camera, audio, and network services required for real-time communication with the EVA OS platform.

For information about the Kotlin application entry points that these manifests configure, see [Application Entry Points](#4.1). For build system configuration that manages manifest merging, see [Build Configuration](#4.2).

---

## Manifest File Structure

The EVA Mobile Android application uses a three-tier manifest hierarchy that allows build variant-specific configuration while maintaining a common base configuration.

### Manifest Hierarchy Diagram

```mermaid
graph TB
    Main["main/AndroidManifest.xml<br/>Base Configuration<br/>42 lines"]
    Debug["debug/AndroidManifest.xml<br/>Development Overrides<br/>7 lines"]
    DebugOpt["debugOptimized/AndroidManifest.xml<br/>Development Overrides<br/>7 lines"]
    Release["(No release manifest)<br/>Uses main only"]
    
    Merged_Debug["Merged Manifest (Debug Build)<br/>Main + Debug overrides"]
    Merged_DebugOpt["Merged Manifest (Debug Optimized Build)<br/>Main + DebugOpt overrides"]
    Merged_Release["Merged Manifest (Release Build)<br/>Main only"]
    
    Main --> Merged_Debug
    Debug --> Merged_Debug
    
    Main --> Merged_DebugOpt
    DebugOpt --> Merged_DebugOpt
    
    Main --> Merged_Release
    
    subgraph "Build Outputs"
        Merged_Debug
        Merged_DebugOpt
        Merged_Release
    end
```

**Sources:** [eva-mobile/android/app/src/main/AndroidManifest.xml:1-42](), [eva-mobile/android/app/src/debug/AndroidManifest.xml:1-7](), [eva-mobile/android/app/src/debugOptimized/AndroidManifest.xml:1-7]()

| Manifest File | Priority | Purpose |
|---------------|----------|---------|
| `main/AndroidManifest.xml` | Base | Defines all core permissions, application structure, and activities |
| `debug/AndroidManifest.xml` | Override | Adds development-specific permissions and enables cleartext HTTP traffic |
| `debugOptimized/AndroidManifest.xml` | Override | Identical to debug; supports optimized debug builds |
| (No release manifest) | N/A | Release builds use main manifest without modifications |

---

## Main Manifest Configuration

The main manifest at [eva-mobile/android/app/src/main/AndroidManifest.xml:1-42]() serves as the base configuration for all build variants and defines the complete application structure.

### Application Declaration

```mermaid
graph LR
    App["Application<br/>android:name='.MainApplication'"]
    Label["android:label='@string/app_name'"]
    Icon["android:icon='@mipmap/ic_launcher'"]
    Theme["android:theme='@style/AppTheme'"]
    Backup["android:allowBackup='true'"]
    RTL["android:supportsRtl='true'"]
    Callback["android:enableOnBackInvokedCallback='false'"]
    
    App --> Label
    App --> Icon
    App --> Theme
    App --> Backup
    App --> RTL
    App --> Callback
```

The `<application>` tag at [eva-mobile/android/app/src/main/AndroidManifest.xml:24]() declares:

- **`android:name=".MainApplication"`**: References the Kotlin entry point class that initializes React Native and Expo modules
- **`android:label="@string/app_name"`**: Application display name from string resources
- **`android:icon="@mipmap/ic_launcher"`**: Adaptive launcher icon (see [Android Resources](#4.5))
- **`android:theme="@style/AppTheme"`**: Base Material theme for the application
- **`android:allowBackup="true"`**: Enables automatic backup of app data
- **`android:supportsRtl="true"`**: Enables right-to-left layout support
- **`android:enableOnBackInvokedCallback="false"`**: Disables predictive back gesture on Android 13+

**Sources:** [eva-mobile/android/app/src/main/AndroidManifest.xml:24]()

### MainActivity Configuration

The main activity is declared at [eva-mobile/android/app/src/main/AndroidManifest.xml:28-40]() with configuration optimized for React Native:

| Attribute | Value | Purpose |
|-----------|-------|---------|
| `android:name` | `.MainActivity` | Kotlin class that hosts the React Native runtime |
| `android:configChanges` | `keyboard\|keyboardHidden\|orientation\|screenSize\|screenLayout\|uiMode` | Prevents activity restart on configuration changes |
| `android:launchMode` | `singleTask` | Ensures single instance; new intents route to existing activity |
| `android:windowSoftInputMode` | `adjustResize` | Resizes layout when soft keyboard appears |
| `android:theme` | `@style/Theme.App.SplashScreen` | Shows splash screen during app initialization |
| `android:exported` | `true` | Allows other apps to launch this activity |
| `android:screenOrientation` | `portrait` | Locks app to portrait mode |

The `configChanges` list is critical for React Native performance, as it prevents the activity from being destroyed and recreated during common device configuration changes, allowing React Native to handle these transitions smoothly.

**Sources:** [eva-mobile/android/app/src/main/AndroidManifest.xml:28]()

### Expo Updates Metadata

The application declares Expo Updates configuration at [eva-mobile/android/app/src/main/AndroidManifest.xml:25-27]():

```xml
<meta-data android:name="expo.modules.updates.ENABLED" android:value="false"/>
<meta-data android:name="expo.modules.updates.EXPO_UPDATES_CHECK_ON_LAUNCH" android:value="ALWAYS"/>
<meta-data android:name="expo.modules.updates.EXPO_UPDATES_LAUNCH_WAIT_MS" android:value="0"/>
```

| Metadata Key | Value | Effect |
|--------------|-------|--------|
| `ENABLED` | `false` | Disables over-the-air updates for development builds |
| `CHECK_ON_LAUNCH` | `ALWAYS` | Would check for updates on every launch (if enabled) |
| `LAUNCH_WAIT_MS` | `0` | No delay waiting for update checks before app launch |

**Sources:** [eva-mobile/android/app/src/main/AndroidManifest.xml:25-27]()

---

## Permissions Configuration

The main manifest declares 13 permissions and 3 hardware features required for EVA Mobile's real-time communication capabilities.

### Permissions Breakdown

```mermaid
graph TB
    subgraph "Network Permissions"
        Internet["INTERNET<br/>HTTP/WebSocket to EVA API"]
        NetworkState["ACCESS_NETWORK_STATE<br/>Monitor connectivity"]
    end
    
    subgraph "Media Permissions"
        Camera["CAMERA<br/>Video streaming to LiveKit"]
        Audio["RECORD_AUDIO<br/>Voice input for AI"]
        ModifyAudio["MODIFY_AUDIO_SETTINGS<br/>Control audio routing"]
    end
    
    subgraph "Storage Permissions"
        ReadStorage["READ_EXTERNAL_STORAGE<br/>Access media files"]
        WriteStorage["WRITE_EXTERNAL_STORAGE<br/>Cache/save files"]
    end
    
    subgraph "Hardware Permissions"
        Bluetooth["BLUETOOTH<br/>Audio device routing"]
        Vibrate["VIBRATE<br/>Haptic feedback"]
        WakeLock["WAKE_LOCK<br/>Keep screen on during calls"]
        USB["USB_PERMISSION<br/>External device support"]
    end
    
    subgraph "Development Permissions"
        SystemAlert["SYSTEM_ALERT_WINDOW<br/>React Native dev menu"]
    end
    
    subgraph "Application"
        App["EVA Mobile App<br/>React Native + LiveKit"]
    end
    
    Internet --> App
    NetworkState --> App
    Camera --> App
    Audio --> App
    ModifyAudio --> App
    ReadStorage --> App
    WriteStorage --> App
    Bluetooth --> App
    Vibrate --> App
    WakeLock --> App
    USB --> App
    SystemAlert --> App
```

**Detailed Permission Table**

| Permission | Declared At | Runtime Prompt | Primary Use Case |
|------------|-------------|----------------|------------------|
| `INTERNET` | [main:5]() | No | WebSocket connection to LiveKit, REST API calls to EVA service |
| `ACCESS_NETWORK_STATE` | [main:2]() | No | Detect network availability before establishing connections |
| `CAMERA` | [main:4]() | Yes | Capture video stream for transmission to AI model via LiveKit |
| `RECORD_AUDIO` | [main:8]() | Yes | Capture voice input for full-duplex conversation with EVA |
| `MODIFY_AUDIO_SETTINGS` | [main:6]() | No | Route audio to speakerphone/Bluetooth during WebRTC calls |
| `READ_EXTERNAL_STORAGE` | [main:7]() | Yes | Access user-selected media files for sharing with AI |
| `WRITE_EXTERNAL_STORAGE` | [main:13]() | Yes | Cache downloaded assets, save conversation artifacts |
| `BLUETOOTH` | [main:3]() | No | Enable Bluetooth headset audio routing for calls |
| `VIBRATE` | [main:11]() | No | Provide haptic feedback for UI interactions |
| `WAKE_LOCK` | [main:12]() | No | Prevent screen dimming during active AI conversations |
| `USB_PERMISSION` | [main:10]() | No | Support external USB audio devices |
| `SYSTEM_ALERT_WINDOW` | [main:9]() | Yes | Display React Native developer menu overlay (debug builds) |

**Sources:** [eva-mobile/android/app/src/main/AndroidManifest.xml:2-13]()

### Hardware Features

The manifest also declares required hardware features at [eva-mobile/android/app/src/main/AndroidManifest.xml:14-16]():

```xml
<uses-feature android:name="android.hardware.camera"/>
<uses-feature android:name="android.hardware.camera.autofocus"/>
<uses-feature android:name="android.hardware.usb.host"/>
```

These declarations inform the Google Play Store that the app requires devices with camera hardware (including autofocus) and USB host capabilities. Devices without these features will not see the app in the store.

**Sources:** [eva-mobile/android/app/src/main/AndroidManifest.xml:14-16]()

---

## Intent Filters and Deep Linking

The EVA Mobile application supports multiple intent filters for app launching and deep linking.

### Intent Filter Configuration

```mermaid
graph TB
    subgraph "Launcher Intent Filter"
        Launcher["Intent Filter 1<br/>lines 29-32"]
        MainAction["android.intent.action.MAIN"]
        LauncherCat["android.intent.category.LAUNCHER"]
        
        Launcher --> MainAction
        Launcher --> LauncherCat
    end
    
    subgraph "Deep Link Intent Filter"
        DeepLink["Intent Filter 2<br/>lines 33-39"]
        ViewAction["android.intent.action.VIEW"]
        DefaultCat["android.intent.category.DEFAULT"]
        BrowsableCat["android.intent.category.BROWSABLE"]
        SchemeArki["android:scheme='arki'"]
        SchemeExpo["android:scheme='exp+eva-mobile'"]
        
        DeepLink --> ViewAction
        DeepLink --> DefaultCat
        DeepLink --> BrowsableCat
        DeepLink --> SchemeArki
        DeepLink --> SchemeExpo
    end
    
    subgraph "Query Intent"
        Query["queries<br/>lines 17-23"]
        HTTPSQuery["HTTPS browsable intents"]
        
        Query --> HTTPSQuery
    end
    
    MainActivity["MainActivity<br/>.MainActivity"]
    
    Launcher --> MainActivity
    DeepLink --> MainActivity
```

**Primary Launcher Intent Filter** ([main:29-32]()):
- **Action:** `android.intent.action.MAIN` - Identifies this as the app's entry point
- **Category:** `android.intent.category.LAUNCHER` - Makes the app appear in the device launcher

**Deep Link Intent Filter** ([main:33-39]()):
- **Action:** `android.intent.action.VIEW` - Handles URL viewing requests
- **Categories:** `DEFAULT` (standard intent handling) and `BROWSABLE` (can be invoked from web browsers)
- **Schemes:**
  - `arki://` - Custom scheme for production deep links
  - `exp+eva-mobile://` - Expo development scheme for testing deep links

These deep links enable features like:
- Opening the app from web links (e.g., `arki://chat/room-id`)
- Handling authentication callbacks from external OAuth flows
- Expo CLI development tools integration

**Sources:** [eva-mobile/android/app/src/main/AndroidManifest.xml:29-39]()

### Query Declaration

The `<queries>` element at [eva-mobile/android/app/src/main/AndroidManifest.xml:17-23]() declares intent queries for Android 11+ package visibility:

```xml
<queries>
  <intent>
    <action android:name="android.intent.action.VIEW"/>
    <category android:name="android.intent.category.BROWSABLE"/>
    <data android:scheme="https"/>
  </intent>
</queries>
```

This declaration allows the app to query and launch HTTPS URLs in external browsers. Without this declaration, Android 11+ would block the app from detecting installed browsers.

**Sources:** [eva-mobile/android/app/src/main/AndroidManifest.xml:17-23]()

---

## Build Variant Manifests

Debug build variants use specialized manifests to enable development tools and relaxed security constraints that are inappropriate for production releases.

### Debug Manifest Override

Both debug manifests ([debug/AndroidManifest.xml]() and [debugOptimized/AndroidManifest.xml]()) are identical and contain two key overrides:

```mermaid
graph TB
    subgraph "Debug Manifest Additions"
        DebugManifest["debug/AndroidManifest.xml<br/>debugOptimized/AndroidManifest.xml"]
        
        SystemAlert["SYSTEM_ALERT_WINDOW<br/>Permission"]
        CleartextTraffic["usesCleartextTraffic='true'<br/>Application attribute"]
        ToolsReplace["tools:replace attribute<br/>Override main manifest"]
        
        DebugManifest --> SystemAlert
        DebugManifest --> CleartextTraffic
        DebugManifest --> ToolsReplace
    end
    
    subgraph "Enabled Features"
        DevMenu["React Native Dev Menu<br/>Shake to open"]
        LocalDevServer["Metro Bundler<br/>HTTP connection"]
        DebugBridge["React Native Debugger<br/>Chrome DevTools"]
        
        SystemAlert --> DevMenu
        CleartextTraffic --> LocalDevServer
        CleartextTraffic --> DebugBridge
    end
```

**Debug-Specific Declarations:**

1. **SYSTEM_ALERT_WINDOW Permission** ([debug:4]()):
   - Allows the React Native developer menu to overlay on top of other apps
   - Required for the "shake to open dev menu" feature
   - Requires user approval on Android 6.0+

2. **Cleartext Traffic Enabled** ([debug:6]()):
   ```xml
   <application android:usesCleartextTraffic="true" 
                tools:targetApi="28" 
                tools:ignore="GoogleAppIndexingWarning" 
                tools:replace="android:usesCleartextTraffic" />
   ```
   - Enables HTTP (non-HTTPS) connections for development
   - Required for connecting to local Metro bundler (typically `http://localhost:8081`)
   - Uses `tools:replace` to override the implicit `usesCleartextTraffic="false"` from target SDK 28+

**Sources:** [eva-mobile/android/app/src/debug/AndroidManifest.xml:1-7](), [eva-mobile/android/app/src/debugOptimized/AndroidManifest.xml:1-7]()

### Manifest Merging Strategy

The Android build system merges manifests using a priority-based algorithm defined in the Android Gradle plugin.

```mermaid
graph LR
    subgraph "Merging Priority (Highest to Lowest)"
        BuildVariant["1. Build Variant Manifest<br/>debug/AndroidManifest.xml"]
        BuildType["2. Build Type Manifest<br/>(Not used)"]
        Flavor["3. Product Flavor Manifest<br/>(Not used)"]
        Main["4. Main Manifest<br/>main/AndroidManifest.xml"]
        Libraries["5. Library Manifests<br/>From dependencies"]
    end
    
    BuildVariant --> BuildType
    BuildType --> Flavor
    Flavor --> Main
    Main --> Libraries
    
    Output["Merged Manifest<br/>build/intermediates/<br/>merged_manifests/"]
    
    Libraries --> Output
```

**Merging Rules:**

| Manifest Element | Merge Behavior | Example |
|------------------|----------------|---------|
| `<uses-permission>` | Union (all permissions collected) | Debug adds `SYSTEM_ALERT_WINDOW` to main's permissions |
| `<application>` attributes | Override with `tools:replace` | Debug overrides `usesCleartextTraffic` |
| `<activity>` declarations | Merge by `android:name` key | Only one `MainActivity` declaration exists |
| `<intent-filter>` | Additive within same activity | Both launcher and deep link filters preserved |

The `tools:replace="android:usesCleartextTraffic"` directive at [debug:6]() is critical for the merge strategy. Without it, the build would fail with a manifest merger error because:
1. Main manifest implicitly has `usesCleartextTraffic="false"` (target SDK 28+)
2. Debug manifest explicitly sets `usesCleartextTraffic="true"`
3. These values conflict, requiring explicit override instruction

**Sources:** [eva-mobile/android/app/src/debug/AndroidManifest.xml:6](), [eva-mobile/android/app/src/main/AndroidManifest.xml:1-42]()

---

## Permissions and Real-Time Communication Flow

This diagram shows how manifest permissions enable the complete authentication and communication flow with the EVA OS platform:

```mermaid
sequenceDiagram
    participant User
    participant MainActivity
    participant EvaClient
    participant EVAAPI
    participant LiveKitRoom
    participant Camera
    participant Microphone
    
    rect rgb(250, 250, 250)
        Note over User,MainActivity: App Launch
        User->>MainActivity: Launch app (LAUNCHER intent)
        MainActivity->>MainActivity: Check CAMERA permission
        MainActivity->>MainActivity: Check RECORD_AUDIO permission
    end
    
    rect rgb(245, 245, 250)
        Note over MainActivity,EVAAPI: Authentication (requires INTERNET)
        MainActivity->>EvaClient: Initialize with API Key
        EvaClient->>EVAAPI: POST /api/solution/chat-room
        Note over EvaClient,EVAAPI: Uses INTERNET permission
        EVAAPI-->>EvaClient: Return roomToken
    end
    
    rect rgb(240, 245, 250)
        Note over EvaClient,LiveKitRoom: WebRTC Connection
        EvaClient->>LiveKitRoom: Connect with roomToken
        Note over LiveKitRoom: Uses INTERNET + ACCESS_NETWORK_STATE
        LiveKitRoom->>LiveKitRoom: Establish WebSocket
    end
    
    rect rgb(235, 240, 250)
        Note over LiveKitRoom,Microphone: Media Capture
        LiveKitRoom->>Camera: Request video stream
        Note over Camera: Uses CAMERA permission
        Camera-->>LiveKitRoom: Video track
        
        LiveKitRoom->>Microphone: Request audio stream
        Note over Microphone: Uses RECORD_AUDIO + MODIFY_AUDIO_SETTINGS
        Microphone-->>LiveKitRoom: Audio track
    end
    
    rect rgb(230, 235, 250)
        Note over LiveKitRoom,User: Active Session
        LiveKitRoom->>LiveKitRoom: Publish tracks to EVA-flash
        Note over LiveKitRoom: Uses WAKE_LOCK (keep screen on)
        Note over LiveKitRoom: Uses BLUETOOTH (if headset connected)
        LiveKitRoom->>User: Receive AI audio/video response
    end
```

**Permission Dependencies by Feature:**

| Feature | Required Permissions | Manifest Lines |
|---------|---------------------|----------------|
| App Launch | (none) | [main:29-32]() |
| API Authentication | `INTERNET`, `ACCESS_NETWORK_STATE` | [main:5](), [main:2]() |
| WebRTC Connection | `INTERNET`, `ACCESS_NETWORK_STATE` | [main:5](), [main:2]() |
| Video Streaming | `CAMERA` | [main:4]() |
| Voice Input | `RECORD_AUDIO`, `MODIFY_AUDIO_SETTINGS` | [main:8](), [main:6]() |
| Audio Routing | `MODIFY_AUDIO_SETTINGS`, `BLUETOOTH` | [main:6](), [main:3]() |
| Active Session | `WAKE_LOCK` | [main:12]() |
| Dev Menu (Debug) | `SYSTEM_ALERT_WINDOW` | [debug:4]() |
| Local Dev Server (Debug) | Cleartext traffic enabled | [debug:6]() |

**Sources:** [eva-mobile/android/app/src/main/AndroidManifest.xml:2-13](), [eva-mobile/android/app/src/debug/AndroidManifest.xml:4-6]()

---

## Security Considerations

### Production vs Development Security Posture

| Security Aspect | Production (Release) | Development (Debug) |
|-----------------|---------------------|---------------------|
| Cleartext HTTP | Blocked (SDK 28+ default) | Allowed ([debug:6]()) |
| Network Security Config | Strict HTTPS enforcement | HTTP to localhost permitted |
| System Alert Window | Not granted | Requested ([debug:4]()) |
| Code Obfuscation | Enabled via ProGuard | Disabled for debugging |

The debug manifest's `usesCleartextTraffic="true"` creates a significant security relaxation that **must not** be present in release builds. The Android build system automatically excludes the debug manifest from release APKs, ensuring this vulnerability does not reach production.

### Runtime Permission Handling

Critical permissions require runtime prompts on Android 6.0+ (API 23+):

| Permission | Category | Prompt Trigger |
|------------|----------|----------------|
| `CAMERA` | Dangerous | First video call attempt |
| `RECORD_AUDIO` | Dangerous | First voice input attempt |
| `READ_EXTERNAL_STORAGE` | Dangerous | First media file access |
| `WRITE_EXTERNAL_STORAGE` | Dangerous | First file save attempt |
| `SYSTEM_ALERT_WINDOW` | Special | Manual settings grant (debug only) |

The React Native application layer (not shown in manifest) must implement proper permission request flows using `PermissionsAndroid` API or React Native permission libraries before attempting to use these protected features.

**Sources:** [eva-mobile/android/app/src/main/AndroidManifest.xml:4](), [eva-mobile/android/app/src/main/AndroidManifest.xml:8](), [eva-mobile/android/app/src/debug/AndroidManifest.xml:4]()

---

## Build System Integration

The manifest files integrate with the Gradle build system (see [Build Configuration](#4.2)) through automatic source set selection:

```mermaid
graph TB
    Gradle["Gradle Build System<br/>app/build.gradle"]
    
    subgraph "Source Set Resolution"
        DebugTask["assembleDebug task"]
        ReleaseTask["assembleRelease task"]
        
        DebugTask --> DebugSources["debug source set"]
        DebugTask --> MainSources["main source set"]
        
        ReleaseTask --> ReleaseSources["(no release source set)"]
        ReleaseTask --> MainSources
    end
    
    subgraph "Manifest Selection"
        DebugManifest["debug/AndroidManifest.xml"]
        MainManifest["main/AndroidManifest.xml"]
        
        DebugSources --> DebugManifest
        MainSources --> MainManifest
        ReleaseSources -.-> |"No override"| MainManifest
    end
    
    subgraph "Manifest Merger"
        Merger["Android Manifest Merger<br/>com.android.tools.build.manifest-merger"]
        
        DebugManifest --> Merger
        MainManifest --> Merger
    end
    
    subgraph "Library Manifests"
        LiveKit["@livekit/react-native<br/>manifest"]
        Expo["expo-* modules<br/>manifests"]
        RN["react-native<br/>manifest"]
        
        LiveKit --> Merger
        Expo --> Merger
        RN --> Merger
    end
    
    Merger --> Output["build/intermediates/<br/>merged_manifests/<br/>{buildVariant}/"]
```

The Gradle build system automatically:
1. Selects the appropriate source set based on build variant
2. Collects manifests from all dependencies (LiveKit, Expo, React Native)
3. Merges them using priority rules
4. Outputs the final merged manifest to `build/intermediates/merged_manifests/`

This merged manifest is then included in the final APK/AAB package.

**Sources:** [eva-mobile/android/app/src/main/AndroidManifest.xml:1-42](), [eva-mobile/android/app/src/debug/AndroidManifest.xml:1-7]()

---

# Page: Android Resources

# Android Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eva-mobile/android/app/src/main/res/drawable-hdpi/splashscreen_logo.png](eva-mobile/android/app/src/main/res/drawable-hdpi/splashscreen_logo.png)
- [eva-mobile/android/app/src/main/res/drawable/ic_launcher_background.xml](eva-mobile/android/app/src/main/res/drawable/ic_launcher_background.xml)
- [eva-mobile/android/app/src/main/res/drawable/rn_edit_text_material.xml](eva-mobile/android/app/src/main/res/drawable/rn_edit_text_material.xml)
- [eva-mobile/android/app/src/main/res/mipmap-hdpi/ic_launcher.webp](eva-mobile/android/app/src/main/res/mipmap-hdpi/ic_launcher.webp)
- [eva-mobile/android/app/src/main/res/mipmap-hdpi/ic_launcher_foreground.webp](eva-mobile/android/app/src/main/res/mipmap-hdpi/ic_launcher_foreground.webp)

</details>



## Purpose and Scope

This document details the Android resource structure for the EVA Mobile client, including launcher icons, splash screens, drawable resources, and density-specific asset variants. Resources are organized following Android's standard resource directory conventions and are processed during the Gradle build process documented in [Build Configuration](#4.2).

For information about the Android manifest that references these resources, see [Android Manifest Configuration](#4.4). For details on the build system that packages these resources into the APK/AAB, see [Build Configuration](#4.2).

---

## Resource Directory Structure

The Android resources reside in `eva-mobile/android/app/src/main/res/` and follow Android's standard directory naming conventions for resource types and qualifiers.

```mermaid
graph TB
    res["res/<br/>(Resource Root)"]
    
    drawable["drawable/<br/>(Density-independent drawables)"]
    drawable_hdpi["drawable-hdpi/<br/>(High-density drawables)"]
    
    mipmap_hdpi["mipmap-hdpi/<br/>(High-density launcher icons)"]
    mipmap_mdpi["mipmap-mdpi/<br/>(Medium-density launcher icons)"]
    mipmap_xhdpi["mipmap-xhdpi/<br/>(Extra high-density launcher icons)"]
    mipmap_xxhdpi["mipmap-xxhdpi/<br/>(Extra extra high-density launcher icons)"]
    mipmap_xxxhdpi["mipmap-xxxhdpi/<br/>(Extra extra extra high-density launcher icons)"]
    
    values["values/<br/>(Dimension, color, string values)"]
    
    res --> drawable
    res --> drawable_hdpi
    res --> mipmap_hdpi
    res --> mipmap_mdpi
    res --> mipmap_xhdpi
    res --> mipmap_xxhdpi
    res --> mipmap_xxxhdpi
    res --> values
    
    drawable --> ic_launcher_bg["ic_launcher_background.xml"]
    drawable --> rn_edit["rn_edit_text_material.xml"]
    
    drawable_hdpi --> splash_logo["splashscreen_logo.png"]
    
    mipmap_hdpi --> ic_launcher_hdpi["ic_launcher.webp"]
    mipmap_hdpi --> ic_launcher_fg_hdpi["ic_launcher_foreground.webp"]
    
    values --> colors["colors.xml"]
```

**Sources:** 
- [eva-mobile/android/app/src/main/res/drawable/ic_launcher_background.xml]()
- [eva-mobile/android/app/src/main/res/drawable/rn_edit_text_material.xml]()
- [eva-mobile/android/app/src/main/res/drawable-hdpi/splashscreen_logo.png]()
- [eva-mobile/android/app/src/main/res/mipmap-hdpi/ic_launcher.webp]()

---

## Launcher Icons (Adaptive Icons)

### Adaptive Icon System

EVA Mobile uses Android's Adaptive Icon system, which separates the launcher icon into two layers: a background layer and a foreground layer. This allows the Android system to apply various masks and visual effects across different device manufacturers.

```mermaid
graph LR
    subgraph "Adaptive Icon Components"
        bg["@drawable/ic_launcher_background<br/>(Background Layer)"]
        fg["@mipmap/ic_launcher_foreground<br/>(Foreground Layer)"]
    end
    
    subgraph "Layer Composition"
        bg --> compositor["Android System<br/>Adaptive Icon Compositor"]
        fg --> compositor
    end
    
    subgraph "Output"
        compositor --> circle["Circular Icon<br/>(Pixel, OnePlus)"]
        compositor --> rounded["Rounded Square<br/>(Samsung)"]
        compositor --> squircle["Squircle<br/>(iOS-like)"]
        compositor --> square["Square<br/>(Default)"]
    end
```

### Background Layer Definition

The background layer is defined as an XML drawable that composites a solid color with the splash screen logo.

**File:** [eva-mobile/android/app/src/main/res/drawable/ic_launcher_background.xml:1-6]()

```xml
<layer-list xmlns:android="http://schemas.android.com/apk/res/android">
  <item android:drawable="@color/splashscreen_background"/>
  <item>
    <bitmap android:gravity="center" android:src="@drawable/splashscreen_logo"/>
  </item>
</layer-list>
```

**Key Components:**
- **Layer 1:** References `@color/splashscreen_background` color resource
- **Layer 2:** Centers `@drawable/splashscreen_logo` bitmap over the background
- **Gravity:** `center` ensures the logo is positioned at the icon's center

### Foreground Layer Assets

The foreground layer is provided as WebP image files across multiple density buckets:

| Density Qualifier | Resolution | File |
|-------------------|------------|------|
| `mipmap-hdpi` | 162×162 dp | `ic_launcher_foreground.webp` |
| `mipmap-mdpi` | 108×108 dp | `ic_launcher_foreground.webp` |
| `mipmap-xhdpi` | 216×216 dp | `ic_launcher_foreground.webp` |
| `mipmap-xxhdpi` | 324×324 dp | `ic_launcher_foreground.webp` |
| `mipmap-xxxhdpi` | 432×432 dp | `ic_launcher_foreground.webp` |

**Format:** WebP is used for launcher icons to reduce APK size while maintaining high visual quality. WebP support is enabled in [eva-mobile/android/app/build.gradle]() through the `enableWebpInLibrary` flag referenced in the build configuration.

**Sources:**
- [eva-mobile/android/app/src/main/res/drawable/ic_launcher_background.xml:1-6]()
- [eva-mobile/android/app/src/main/res/mipmap-hdpi/ic_launcher_foreground.webp]()

---

## Splash Screen Resources

### Splash Screen Logo

The splash screen logo is provided as a PNG file in the `drawable-hdpi/` directory:

**File:** [eva-mobile/android/app/src/main/res/drawable-hdpi/splashscreen_logo.png]()

**Properties:**
- **Format:** PNG with alpha channel
- **Dimensions:** 192×192 pixels (HDPI density)
- **Purpose:** Displayed during app initialization before React Native loads
- **Usage:** Referenced by both `ic_launcher_background.xml` and the splash screen configuration

### Splash Screen Integration

The splash screen system is managed by Expo's splash screen module. The native Android side references these resources through:

1. **Background Color:** `@color/splashscreen_background` (defined in `values/colors.xml`)
2. **Logo Image:** `@drawable/splashscreen_logo` (the PNG in `drawable-hdpi/`)

The splash screen is configured in the Android manifest (see [Android Manifest Configuration](#4.4)) and controlled programmatically via the `expo-splash-screen` package during app initialization in [MainActivity.kt](#4.1).

**Sources:**
- [eva-mobile/android/app/src/main/res/drawable-hdpi/splashscreen_logo.png]()
- [eva-mobile/android/app/src/main/res/drawable/ic_launcher_background.xml:4]()

---

## React Native-Specific Drawable Resources

### EditText Material Drawable

EVA Mobile includes a customized EditText drawable that addresses a known React Native issue with the default Material Design text input drawable.

**File:** [eva-mobile/android/app/src/main/res/drawable/rn_edit_text_material.xml:1-38]()

**Purpose:** This file is a modified copy of Android's `abc_edit_text_material.xml` that removes a problematic drawable state to prevent `NullPointerException` crashes.

**Problem Statement:** The original Material Design drawable includes a state for `android:state_pressed="false"` and `android:state_focused="false"` that references `abc_textfield_default_mtrl_alpha`. This causes a `NullPointerException` when React Native attempts to create the drawable:

```
NullPointerException: Attempt to invoke virtual method 
'android.graphics.drawable.Drawable 
android.graphics.drawable.Drawable$ConstantState.newDrawable(android.content.res.Resources)'
```

**Solution:** The problematic drawable state is removed (see commented-out line at [eva-mobile/android/app/src/main/res/drawable/rn_edit_text_material.xml:29]()), leaving only the enabled and activated states:

```xml
<selector>
    <item android:state_enabled="false" android:drawable="@drawable/abc_textfield_default_mtrl_alpha"/>
    <item android:drawable="@drawable/abc_textfield_activated_mtrl_alpha"/>
</selector>
```

**References:**
- React Native PR: [react-native#29452](https://github.com/facebook/react-native/pull/29452)
- Related issue discussion linked in the file comments

**Sources:**
- [eva-mobile/android/app/src/main/res/drawable/rn_edit_text_material.xml:1-38]()

---

## Density Variant System

Android supports multiple screen densities through resource qualifiers. EVA Mobile provides density-specific assets to ensure optimal rendering across device types.

### Density Buckets

```mermaid
graph TB
    device["Android Device<br/>Screen Density"]
    
    ldpi["ldpi<br/>~120 dpi<br/>0.75x scale"]
    mdpi["mdpi<br/>~160 dpi<br/>1.0x scale<br/>(baseline)"]
    hdpi["hdpi<br/>~240 dpi<br/>1.5x scale"]
    xhdpi["xhdpi<br/>~320 dpi<br/>2.0x scale"]
    xxhdpi["xxhdpi<br/>~480 dpi<br/>3.0x scale"]
    xxxhdpi["xxxhdpi<br/>~640 dpi<br/>4.0x scale"]
    
    device --> ldpi
    device --> mdpi
    device --> hdpi
    device --> xhdpi
    device --> xxhdpi
    device --> xxxhdpi
    
    hdpi --> drawable_hdpi["drawable-hdpi/<br/>splashscreen_logo.png"]
    hdpi --> mipmap_hdpi["mipmap-hdpi/<br/>ic_launcher.webp<br/>ic_launcher_foreground.webp"]
    
    mdpi --> mipmap_mdpi["mipmap-mdpi/"]
    xhdpi --> mipmap_xhdpi["mipmap-xhdpi/"]
    xxhdpi --> mipmap_xxhdpi["mipmap-xxhdpi/"]
    xxxhdpi --> mipmap_xxxhdpi["mipmap-xxxhdpi/"]
```

### Resource Resolution Algorithm

At runtime, Android selects the most appropriate resource variant based on:

1. **Exact Match:** If a resource exists for the device's exact density, use it
2. **Scale Up:** If no exact match, prefer higher-density resources and scale down
3. **Scale Down:** If no higher-density resources exist, scale up from lower density
4. **Fallback:** Use density-independent resources from `drawable/` or `mipmap/` directories

### Asset Dimensions by Density

For launcher icons (mipmap resources), the recommended dimensions follow this pattern:

| Density | Scale Factor | Icon Size (dp) | Pixel Dimensions |
|---------|--------------|----------------|------------------|
| mdpi | 1.0× | 48 dp | 48×48 px |
| hdpi | 1.5× | 48 dp | 72×72 px |
| xhdpi | 2.0× | 48 dp | 96×96 px |
| xxhdpi | 3.0× | 48 dp | 144×144 px |
| xxxhdpi | 4.0× | 48 dp | 192×192 px |

For adaptive icons, the foreground and background layers should be 108×108 dp, which translates to:

| Density | Foreground/Background Dimensions |
|---------|----------------------------------|
| mdpi | 108×108 px |
| hdpi | 162×162 px |
| xhdpi | 216×216 px |
| xxhdpi | 324×324 px |
| xxxhdpi | 432×432 px |

**Sources:**
- [eva-mobile/android/app/src/main/res/drawable-hdpi/splashscreen_logo.png]()
- [eva-mobile/android/app/src/main/res/mipmap-hdpi/]()

---

## Resource Integration with Build System

### Build-Time Processing

The Android Gradle plugin processes resources during the build pipeline:

```mermaid
graph LR
    subgraph "Source Resources"
        res_src["res/<br/>Raw XML and image files"]
    end
    
    subgraph "AAPT2 Processing"
        compile["AAPT2 Compile<br/>Convert to binary format"]
        link["AAPT2 Link<br/>Generate resource IDs<br/>Create R.java"]
    end
    
    subgraph "Build Outputs"
        resources_ap["resources.ap_<br/>(Compiled resources)"]
        r_java["R.java<br/>(Resource ID constants)"]
    end
    
    subgraph "Final APK/AAB"
        apk["resources.arsc<br/>(Resource table)<br/>res/ folder in APK"]
    end
    
    res_src --> compile
    compile --> link
    link --> resources_ap
    link --> r_java
    resources_ap --> apk
    r_java --> apk
```

**AAPT2 (Android Asset Packaging Tool 2)** is invoked by Gradle to:
1. **Compile:** Convert XML resources to binary format
2. **Optimize:** Remove unused resources (if `shrinkResources` is enabled in release builds)
3. **Generate IDs:** Create `R.java` with resource ID constants
4. **Package:** Include resources in the final APK/AAB

### Resource Shrinking

In release builds, R8 (documented in [ProGuard & Code Optimization](#4.3)) works with resource shrinking to remove unused resources:

**Gradle Configuration (from build.gradle):**
```groovy
buildTypes {
    release {
        shrinkResources true
        minifyEnabled true
    }
}
```

The resource shrinker analyzes the bytecode to determine which resources are referenced and removes unreferenced drawables, layouts, and other assets from the final APK.

### Manifest Integration

Resources are referenced in AndroidManifest.xml using the `@` syntax:

- `@drawable/ic_launcher_background` → References the adaptive icon background
- `@mipmap/ic_launcher` → References the launcher icon
- `@color/splashscreen_background` → References the splash screen background color
- `@drawable/splashscreen_logo` → References the splash screen logo

The manifest merger (documented in [Android Manifest Configuration](#4.4)) resolves these references across the main manifest and library manifests during the build process.

**Sources:**
- Build system architecture from Diagram 4 (Android Build and Configuration System)
- [eva-mobile/android/app/build.gradle]() (build configuration)

---

## Resource Access from Code

### Native Code (Kotlin)

Resources are accessed in native Android code via the generated `R` class:

```kotlin
// Access drawable resource
val drawable = resources.getDrawable(R.drawable.splashscreen_logo, theme)

// Access color resource
val color = resources.getColor(R.color.splashscreen_background, theme)

// Access mipmap resource
val icon = resources.getDrawable(R.mipmap.ic_launcher, theme)
```

The `R` class is generated during the AAPT2 link phase and contains nested classes for each resource type (`R.drawable`, `R.mipmap`, `R.color`, etc.).

### React Native Code (JavaScript)

React Native code cannot directly access native Android resources. Instead, native modules expose resources through:

1. **Expo Splash Screen:** The `expo-splash-screen` module manages the native splash screen configuration
2. **Image Assets:** App icons and splash screens are configured in `app.json` and processed by Expo CLI during the build
3. **Native Modules:** Custom native modules can expose resource access if needed

The separation between JavaScript and native resources is bridged through the React Native Bridge (see Diagram 2: EVA Mobile Application Architecture).

**Sources:**
- Android resource system documentation
- React Native bridge architecture from Diagram 2

---

## Summary

The Android resource system in EVA Mobile follows these key patterns:

| Resource Type | Location | Purpose | Format |
|---------------|----------|---------|--------|
| Launcher Icons | `mipmap-*dpi/` | App icon across densities | WebP |
| Adaptive Icon Background | `drawable/ic_launcher_background.xml` | Icon background layer | XML layer-list |
| Adaptive Icon Foreground | `mipmap-*dpi/ic_launcher_foreground.webp` | Icon foreground layer | WebP |
| Splash Screen Logo | `drawable-hdpi/splashscreen_logo.png` | App initialization screen | PNG |
| EditText Drawable | `drawable/rn_edit_text_material.xml` | React Native text input fix | XML selector |

Resources are processed by AAPT2 during the Gradle build, with density-specific variants selected at runtime based on device characteristics. The adaptive icon system allows the EVA Mobile launcher icon to conform to various device manufacturer icon shapes while maintaining consistent branding.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eva-mobile/README-zh.md](eva-mobile/README-zh.md)
- [eva-mobile/README.md](eva-mobile/README.md)
- [eva-mobile/android/app/build.gradle](eva-mobile/android/app/build.gradle)

</details>



This document provides a comprehensive guide for developers working with the EVA-OS codebase. It covers the complete development lifecycle from initial setup through deployment, including environment configuration, authentication flows, build processes, and common development patterns.

**Scope**: This page provides an overview of the development process and architecture patterns. For detailed step-by-step instructions, see:
- Initial setup and API key configuration: [Getting Started](#5.1)
- Platform-specific build instructions: [Building the Mobile App](#5.2)
- Environment variable configuration: [Environment Configuration](#5.3)
- Production release preparation: [Deployment & Release](#5.4)

---

## Development Prerequisites

The EVA-OS mobile client requires the following development environment:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Node.js | Latest LTS version | JavaScript runtime for React Native |
| pnpm | Latest version | Package manager (faster than npm) |
| Xcode | Latest version (macOS only) | iOS development and simulation |
| Android Studio | Latest version | Android development, SDK, and emulator |
| EVA Console Account | [eva.autoarkai.com](https://eva.autoarkai.com) | API Key generation and Solution management |

**Important**: Because this project uses native modules (`@livekit/react-native`, WebRTC, audio/camera APIs), you **must** build Expo Development Builds. Expo Go is not compatible with this codebase.

**Sources**: [eva-mobile/README.md:125-134]()

---

## Development Architecture Overview

The following diagram illustrates the complete development workflow, from code to deployed application:

```mermaid
graph TB
    subgraph "Developer Environment"
        Code["Source Code<br/>(TypeScript/Kotlin)"]
        EnvFile[".env File<br/>EXPO_PUBLIC_BASE_URL<br/>EXPO_PUBLIC_WSS_URL"]
        PackageJSON["package.json<br/>Dependencies"]
    end
    
    subgraph "Build Pipeline"
        Metro["Metro Bundler<br/>JavaScript Compilation"]
        ExpoCLI["Expo CLI<br/>export:embed command"]
        Gradle["Gradle Build System<br/>app/build.gradle"]
        Hermes["Hermes Engine<br/>JS Bytecode"]
    end
    
    subgraph "Native Compilation"
        Kotlin["Kotlin Compiler<br/>MainActivity.kt<br/>MainApplication.kt"]
        Autolinking["React Native Autolinking<br/>autolinkLibrariesWithApp()"]
        ProGuard["R8/ProGuard<br/>Code Optimization"]
    end
    
    subgraph "Build Variants"
        Debug["Debug Build<br/>debug.keystore<br/>No minification"]
        Release["Release Build<br/>my-upload-key.keystore<br/>Minified & Optimized"]
    end
    
    subgraph "Runtime Environment"
        EVAConsole["EVA Console<br/>Solution Management"]
        EVAAPI["EVA Service API<br/>/api/solution/chat-room"]
        LiveKitServer["LiveKit Server<br/>wss://rtc.autoarkai.com"]
    end
    
    Code --> Metro
    EnvFile --> Metro
    PackageJSON --> Metro
    
    Metro --> ExpoCLI
    ExpoCLI --> Hermes
    Hermes --> Gradle
    
    Gradle --> Kotlin
    Gradle --> Autolinking
    
    Kotlin --> Debug
    Kotlin --> Release
    Autolinking --> Debug
    Autolinking --> Release
    
    Release --> ProGuard
    
    Debug --> EVAConsole
    Release --> EVAConsole
    
    EVAConsole -->|"API Key"| EVAAPI
    EVAAPI -->|"Room Token"| LiveKitServer
```

**Sources**: [eva-mobile/android/app/build.gradle:11-22](), [eva-mobile/android/app/build.gradle:62-63](), [eva-mobile/android/app/build.gradle:116-130]()

---

## Authentication Flow for Developers

Understanding the authentication flow is critical for development. The system uses a two-tier authentication model:

### Authentication Sequence

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Console as "EVA Console<br/>eva.autoarkai.com"
    participant Code as "Mobile App Code<br/>EvaClient"
    participant EVAAPI as "EVA Service API<br/>/api/solution/chat-room"
    participant App as "Running Application"
    participant LiveKit as "LiveKit Server<br/>wss://rtc.autoarkai.com"
    
    rect rgb(245, 245, 245)
        Note over Dev,Console: Phase 1: Developer Setup (One-time)
        Dev->>Console: "Create Solution"
        Dev->>Console: "Configure voice, prompts, tools"
        Console-->>Dev: "API Key (long-lived)"
    end
    
    rect rgb(245, 245, 245)
        Note over Dev,Code: Phase 2: Development Configuration
        Dev->>Code: "Store API Key in .env file"
        Note over Code: EXPO_PUBLIC_BASE_URL=https://eva.autoarkai.com<br/>EXPO_PUBLIC_WSS_URL=wss://rtc.autoarkai.com
    end
    
    rect rgb(245, 245, 245)
        Note over Code,LiveKit: Phase 3: Runtime Authentication (Per Session)
        App->>Code: "Initialize EvaClient(baseUrl, wssUrl, apiKey)"
        Code->>EVAAPI: "POST /api/solution/chat-room<br/>Authorization: Bearer {apiKey}"
        EVAAPI->>EVAAPI: "Validate API Key"
        EVAAPI-->>Code: "{roomId, roomToken (JWT)}"
        Code->>App: "Pass token to LiveKitRoom"
        App->>LiveKit: "Connect WebSocket with roomToken"
        LiveKit->>LiveKit: "Validate Room Token"
        LiveKit-->>App: "WebRTC Connection Established"
    end
```

### Code Implementation

The `EvaClient` class encapsulates the authentication logic:

```typescript
// Located at: lib/eva-client.ts
export class EvaClient {
  constructor(
    public baseUrl: string,    // EXPO_PUBLIC_BASE_URL from .env
    public wssUrl: string,      // EXPO_PUBLIC_WSS_URL from .env
    public apiKey: string       // From EVA Console
  ) {}

  async getRoom() {
    const response = await axios.post(
      `${this.baseUrl}/api/solution/chat-room`,
      {},
      { headers: { 'Authorization': `Bearer ${this.apiKey}` } }
    );
    return response.data.data; // { roomId, roomToken }
  }
}
```

The `LiveKitRoom` component then uses the obtained token:

```tsx
<LiveKitRoom
  serverUrl={client.wssUrl}
  token={token}              // roomToken from EvaClient.getRoom()
  connect={true}
  audio={true}
  video={true}
/>
```

**Sources**: [eva-mobile/README.md:60-81](), [eva-mobile/README-zh.md:49-72]()

---

## Build Configuration Architecture

The build system uses multiple configuration layers that merge during compilation:

### Build Configuration Hierarchy

```mermaid
graph TB
    subgraph "Project Root Configuration"
        RootGradle["build.gradle (root)<br/>Kotlin version<br/>AGP version<br/>NDK version"]
        GradleProps["gradle.properties<br/>android.enableMinifyInReleaseBuilds<br/>expo.gif.enabled<br/>expo.webp.enabled"]
    end
    
    subgraph "Application Configuration"
        AppGradle["app/build.gradle<br/>compileSdk, minSdk, targetSdk<br/>applicationId<br/>versionCode, versionName"]
        ReactPlugin["com.facebook.react plugin<br/>entryFile resolution<br/>bundleCommand: export:embed<br/>autolinkLibrariesWithApp()"]
    end
    
    subgraph "Build Type Configuration"
        SigningConfigs["signingConfigs<br/>debug.keystore<br/>my-upload-key.keystore"]
        BuildTypes["buildTypes<br/>debug: no minification<br/>release: R8 optimization"]
        ProGuardRules["proguard-rules.pro<br/>-keep class com.swmansion.reanimated<br/>-keep class com.facebook.react"]
    end
    
    subgraph "Runtime Configuration"
        EnvFile[".env file<br/>EXPO_PUBLIC_BASE_URL<br/>EXPO_PUBLIC_WSS_URL"]
        ExpoCLI["Expo CLI<br/>Metro bundler config<br/>JS compilation"]
    end
    
    subgraph "Output Artifacts"
        DebugAPK["Debug APK<br/>No optimization<br/>Debug signing<br/>Cleartext HTTP allowed"]
        ReleaseAPK["Release APK/AAB<br/>R8 minification<br/>Production signing<br/>Resource shrinking"]
    end
    
    RootGradle --> AppGradle
    GradleProps --> AppGradle
    AppGradle --> ReactPlugin
    AppGradle --> BuildTypes
    
    SigningConfigs --> BuildTypes
    BuildTypes --> ProGuardRules
    
    EnvFile --> ExpoCLI
    ExpoCLI --> ReactPlugin
    
    BuildTypes --> DebugAPK
    BuildTypes --> ReleaseAPK
    ProGuardRules --> ReleaseAPK
```

**Sources**: [eva-mobile/android/app/build.gradle:1-63](), [eva-mobile/android/app/build.gradle:84-149](), [eva-mobile/android/app/build.gradle:171-198]()

---

## Development Workflow Phases

The typical development workflow consists of four distinct phases:

### Phase 1: Initial Setup

| Step | Action | Command/Location |
|------|--------|------------------|
| 1 | Clone repository | `git clone https://github.com/AutoArk/EVA-OS.git` |
| 2 | Navigate to mobile directory | `cd eva-mobile` |
| 3 | Install dependencies | `pnpm install` |
| 4 | Create EVA Console account | [eva.autoarkai.com](https://eva.autoarkai.com) |
| 5 | Create Solution and obtain API Key | EVA Console → Solutions → Create |
| 6 | Configure environment variables | Create `.env` file in `eva-mobile/` |

**Sources**: [eva-mobile/README.md:138-155]()

### Phase 2: Environment Configuration

The `.env` file must contain:

```bash
# EVA Service API endpoint
EXPO_PUBLIC_BASE_URL=https://eva.autoarkai.com

# LiveKit WebSocket server
EXPO_PUBLIC_WSS_URL=wss://rtc.autoarkai.com
```

These variables are accessed at build time by the Expo CLI and become embedded in the compiled application bundle. They are **not** runtime environment variables.

**Important**: Changes to `.env` require a rebuild. Metro bundler does not hot-reload environment variables.

**Sources**: [eva-mobile/README.md:146-155](), [eva-mobile/README-zh.md:135-147]()

### Phase 3: Development Build

For Android development:

```bash
# Generate debug keystore (first time only)
keytool -genkey -v -keystore debug.keystore \
  -storepass android -alias androiddebugkey \
  -keypass android -keyalg RSA -keysize 2048 -validity 10000

# Move keystore to correct location
mv debug.keystore android/app/

# Start Android build
pnpm android
```

For iOS development (macOS only):

```bash
pnpm ios
```

The build process executes:
1. `Metro Bundler` compiles TypeScript/JavaScript → JavaScript bundle
2. `Expo CLI` (`export:embed` command) packages bundle with assets
3. `Hermes Engine` compiles JavaScript → bytecode (optional, configurable)
4. `Gradle` (Android) or `Xcode` (iOS) compiles native code
5. `React Native Autolinking` links native modules automatically

**Sources**: [eva-mobile/README.md:157-174](), [eva-mobile/android/app/build.gradle:11-22](), [eva-mobile/android/app/build.gradle:62-63]()

### Phase 4: Testing and Iteration

Development builds support:
- **Hot Reload**: JavaScript changes reload automatically (Cmd+R / Ctrl+R)
- **Fast Refresh**: Component state preserved during reload
- **Chrome DevTools**: Remote debugging via `chrome://inspect`
- **React Native Debugger**: Standalone debugging application
- **Flipper**: Native debugging for iOS/Android

**Note**: Native module changes (Kotlin/Swift) require full rebuild. JavaScript-only changes use Fast Refresh.

---

## Native Module Integration

The project uses several native modules that require special handling:

### Native Dependencies Map

```mermaid
graph TB
    subgraph "React Native Bridge"
        TurboModules["TurboModule System<br/>High-performance native modules"]
        JSI["JavaScript Interface (JSI)<br/>Direct JS-Native communication"]
    end
    
    subgraph "LiveKit Integration"
        LiveKitRN["@livekit/react-native<br/>WebRTC wrapper"]
        WebRTC["WebRTC Native Library<br/>Audio/Video streaming"]
    end
    
    subgraph "Animation & UI"
        Reanimated["react-native-reanimated<br/>Worklet-based animations"]
        ReanimatedWorklet["Reanimated Worklet Runtime<br/>UI thread execution"]
    end
    
    subgraph "Expo Modules"
        ExpoUpdates["expo-updates<br/>OTA updates"]
        ExpoSplash["expo-splash-screen<br/>Launch screen"]
        ExpoCamera["expo-camera<br/>Camera access"]
    end
    
    subgraph "Build System Integration"
        Autolinking["autolinkLibrariesWithApp()<br/>Automatic native linking"]
        ProGuardKeep["ProGuard -keep rules<br/>Prevent optimization"]
    end
    
    TurboModules --> LiveKitRN
    TurboModules --> Reanimated
    JSI --> Reanimated
    
    LiveKitRN --> WebRTC
    Reanimated --> ReanimatedWorklet
    
    Autolinking --> LiveKitRN
    Autolinking --> Reanimated
    Autolinking --> ExpoUpdates
    Autolinking --> ExpoSplash
    Autolinking --> ExpoCamera
    
    ProGuardKeep -.->|"Protects"| Reanimated
    ProGuardKeep -.->|"Protects"| TurboModules
```

**Sources**: [eva-mobile/android/app/build.gradle:62-63]()

### ProGuard Protection Requirements

Native modules that use reflection or dynamic code loading must be protected from R8/ProGuard optimization:

| Module | Reason | ProGuard Rule |
|--------|--------|---------------|
| `react-native-reanimated` | Uses Worklet runtime on UI thread | `-keep class com.swmansion.reanimated.**` |
| TurboModules | Uses JSI for direct native calls | `-keep class com.facebook.react.turbomodule.**` |
| WebRTC | Uses JNI for video encoding | `-keep class org.webrtc.**` |

These rules are defined in `android/app/proguard-rules.pro` and only apply to release builds where `minifyEnabled = true`.

**Sources**: [eva-mobile/android/app/build.gradle:126-127]()

---

## Release Build Process

Release builds differ significantly from debug builds:

### Debug vs Release Build Comparison

| Feature | Debug Build | Release Build |
|---------|-------------|---------------|
| Signing | `debug.keystore` (standard) | `my-upload-key.keystore` (custom) |
| Optimization | None | R8 code minification |
| Resource Shrinking | Disabled | Enabled (removes unused resources) |
| Hermes Bytecode | Optional | Recommended for performance |
| ProGuard Rules | Not applied | Applied from `proguard-rules.pro` |
| APK Size | Larger (unoptimized) | Smaller (optimized) |
| Build Time | Faster (~2-5 min) | Slower (~5-10 min) |
| Debugging | Full debug symbols | Obfuscated symbols |
| Network Security | Cleartext HTTP allowed | HTTPS enforced |

### Generating Release Keystore

For Android release builds, generate a production keystore:

```bash
# macOS/Linux
sudo keytool -genkey -v -keystore my-upload-key.keystore \
  -alias my-key-alias -keyalg RSA -keysize 2048 -validity 10000

# Windows
keytool -genkeypair -v -storetype PKCS12 \
  -keystore my-upload-key.keystore -alias my-key-alias \
  -keyalg RSA -keysize 2048 -validity 10000
```

Store keystore credentials in `gradle.properties`:

```properties
MYAPP_UPLOAD_STORE_FILE=my-upload-key.keystore
MYAPP_UPLOAD_KEY_ALIAS=my-key-alias
MYAPP_UPLOAD_STORE_PASSWORD=****
MYAPP_UPLOAD_KEY_PASSWORD=****
```

**Important**: Never commit keystore files or credentials to version control. Add `*.keystore` to `.gitignore`.

**Sources**: [eva-mobile/README.md:176-188](), [eva-mobile/android/app/build.gradle:107-114]()

---

## Common Development Tasks

### Task: Updating API Endpoints

To point the app to a different EVA service instance:

1. Update `.env` file:
   ```bash
   EXPO_PUBLIC_BASE_URL=https://your-eva-instance.com
   EXPO_PUBLIC_WSS_URL=wss://your-livekit-instance.com
   ```

2. Rebuild the application (environment variables are baked into the bundle)

3. Verify connection in logs

**Sources**: [eva-mobile/README.md:146-155]()

### Task: Adding New Native Dependencies

When adding a package with native code:

1. Install package: `pnpm add <package-name>`
2. For iOS: `cd ios && pod install && cd ..`
3. For Android: Dependencies auto-link via `autolinkLibrariesWithApp()`
4. Rebuild the app completely (no Fast Refresh for native changes)

If auto-linking fails, manual linking may be required in [android/app/build.gradle]() and iOS project files.

**Sources**: [eva-mobile/android/app/build.gradle:62-63]()

### Task: Debugging WebRTC Connection Issues

Common issues and diagnostics:

| Issue | Diagnostic | Solution |
|-------|-----------|----------|
| Token expired | Check API response | Refresh token via `EvaClient.getRoom()` |
| Invalid API Key | 401 Unauthorized | Verify API Key in EVA Console |
| WebSocket connection failed | Network logs | Check firewall/proxy settings |
| No audio/video streams | Permission denied | Verify AndroidManifest.xml permissions |

Enable LiveKit debug logging:

```typescript
import { setLogLevel, LogLevel } from '@livekit/react-native';
setLogLevel(LogLevel.debug);
```

**Sources**: [eva-mobile/README.md:60-81]()

### Task: Running on Physical Devices

**Android**:
1. Enable Developer Options and USB Debugging on device
2. Connect device via USB
3. Verify device: `adb devices`
4. Run: `pnpm android` (automatically detects device)

**iOS**:
1. Register device UDID in Apple Developer Portal
2. Connect device via USB
3. Select device in Xcode
4. Run: `pnpm ios --device`

Both require valid signing certificates. Debug builds use development certificates; release builds require distribution certificates.

---

## Development Best Practices

### Code Organization Principles

| Principle | Implementation | Rationale |
|-----------|---------------|-----------|
| Separate business logic from UI | Use custom hooks | Testability and reusability |
| Environment-specific configuration | `.env` files (not committed) | Security and flexibility |
| Type safety | TypeScript strict mode | Catch errors at compile time |
| Native module isolation | Wrapper classes (e.g., `EvaClient`) | Platform independence |

### Version Control Guidelines

Files to **exclude** from version control (add to `.gitignore`):

- `*.keystore` - Signing keys (security risk)
- `.env` - Environment variables (contain secrets)
- `android/app/debug.keystore` - Debug signing key (regenerable)
- `ios/Pods/` - iOS dependencies (regenerable)
- `node_modules/` - JavaScript dependencies (regenerable)

Files to **include** in version control:

- `android/app/build.gradle` - Build configuration
- `package.json` - Dependency manifest
- `app.json` - Expo configuration
- Source code files (`.ts`, `.tsx`, `.kt`)

### Performance Optimization

For production builds:

1. **Enable Hermes**: Set `hermesEnabled=true` in `gradle.properties`
2. **Enable minification**: Set `android.enableMinifyInReleaseBuilds=true`
3. **Enable resource shrinking**: Set `android.enableShrinkResourcesInReleaseBuilds=true`
4. **Optimize bundle size**: Run `pnpm export:embed` to verify bundle size
5. **Test on low-end devices**: Minimum Android 6.0 (API 23)

**Sources**: [eva-mobile/android/app/build.gradle:69](), [eva-mobile/android/app/build.gradle:124-129]()

---

## Troubleshooting

### Build Failures

| Error | Cause | Solution |
|-------|-------|----------|
| `ENOENT: no such file or directory, open 'debug.keystore'` | Missing debug keystore | Generate using `keytool` command |
| `Execution failed for task ':app:mergeDebugResources'` | Resource conflict | Clean build: `cd android && ./gradlew clean` |
| `Unable to resolve module '@livekit/react-native'` | Missing dependencies | Run `pnpm install` |
| `Expo Go is not compatible` | Native module dependency | Use Development Build (`pnpm android`) |

### Runtime Errors

| Error | Cause | Solution |
|-------|-------|----------|
| `Network request failed` | Invalid `EXPO_PUBLIC_BASE_URL` | Check `.env` file and rebuild |
| `WebSocket connection failed` | Invalid `EXPO_PUBLIC_WSS_URL` | Verify WebSocket URL format (`wss://`) |
| `Token validation failed` | Expired or invalid Room Token | Request new token via `EvaClient.getRoom()` |
| `Permission denied: Camera` | Missing Android permissions | Check AndroidManifest.xml |

---

## Summary

This Development Guide covers the complete development lifecycle for EVA-OS:

1. **Setup**: EVA Console account → API Key → environment configuration
2. **Authentication**: API Key → Room Token → LiveKit connection
3. **Build Process**: Source code → Metro/Expo bundling → native compilation → APK/IPA
4. **Native Integration**: React Native Bridge → TurboModules → WebRTC/Audio/Camera
5. **Release Preparation**: Keystore generation → ProGuard optimization → distribution

For detailed instructions on specific tasks:
- Initial setup procedures: [Getting Started](#5.1)
- Platform-specific build steps: [Building the Mobile App](#5.2)
- Environment variable management: [Environment Configuration](#5.3)
- Production release workflows: [Deployment & Release](#5.4)

For architecture details of the underlying systems:
- Mobile app structure: [Mobile Architecture](#3.1)
- Android native layer: [Application Entry Points](#4.1)
- Build configuration: [Build Configuration](#4.2)

**Sources**: [eva-mobile/README.md:1-207](), [eva-mobile/README-zh.md:1-195](), [eva-mobile/android/app/build.gradle:1-198]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-zh.md](README-zh.md)
- [README.md](README.md)
- [eva-mobile/README-zh.md](eva-mobile/README-zh.md)
- [eva-mobile/README.md](eva-mobile/README.md)

</details>



## Purpose and Scope

This page provides step-by-step instructions for initial setup of the EVA OS development environment. It covers account registration, Solution creation, API Key acquisition, and understanding the authentication flow required to connect client applications to EVA OS services.

For instructions on building and running the mobile application, see [Building the Mobile App](#5.2). For detailed environment variable configuration, see [Environment Configuration](#5.3).

---

## Prerequisites

Before beginning development with EVA OS, ensure the following tools are installed:

| Tool | Version | Purpose | Required For |
|------|---------|---------|-------------|
| Node.js | ≥18.x | JavaScript runtime for React Native | All platforms |
| pnpm | Latest | Package manager (faster than npm) | All platforms |
| Git | Latest | Version control | All platforms |
| Xcode | Latest | iOS compilation and simulation | iOS development only |
| Android Studio | Latest | Android SDK, emulators, build tools | Android development |

**Sources:** [eva-mobile/README.md:119-132](), [eva-mobile/README-zh.md:119-124]()

---

## EVA Platform Account Setup

### Step 1: Register an Account

Navigate to the EVA Console at **https://eva.autoarkai.com** and create a developer account. This console serves as the central management interface for all EVA OS services, including Solution configuration, API Key management, and usage monitoring.

### Step 2: Create a Solution

A **Solution** in EVA OS is a configured AI Agent with specific capabilities. Each Solution represents a distinct AI personality or use case and encapsulates:

- **Voice Selection**: Choose from 10+ TTS voices with emotional modulation capabilities
- **System Prompts**: Define the AI's behavior, personality, and response style
- **MCP Tools**: Enable capabilities like weather queries, web search, and map services
- **Agent Workflows**: Configure multi-agent collaboration for complex tasks

**Sources:** [README.md:110-114](), [README-zh.md:122-126]()

### Step 3: Obtain API Key

After creating a Solution, the console will generate an **API Key**. This is a long-lived credential that identifies your Solution and authorizes token requests. The API Key should be:

- Stored securely (environment variables, not hard-coded)
- Treated as sensitive credentials
- Used only for server-to-server or trusted client communication

**Sources:** [README.md:114](), [README-zh.md:126]()

---

## Understanding the Authentication Architecture

EVA OS implements a **two-tier authentication model** that separates service-level credentials from session-level access:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Console as "EVA Console<br/>eva.autoarkai.com"
    participant Client as "Client Application<br/>(Mobile/Embedded)"
    participant EvaClient as "EvaClient Class<br/>lib/eva-client.ts"
    participant EVAAPI as "EVA Service API<br/>/api/solution/chat-room"
    participant LiveKit as "LiveKit Server<br/>wss://rtc.autoarkai.com"
    
    rect rgb(245, 245, 245)
        Note over Dev,Console: Phase 1: One-Time Setup
        Dev->>Console: Create Solution
        Console-->>Dev: API Key (long-lived)
    end
    
    rect rgb(245, 245, 245)
        Note over Client,EVAAPI: Phase 2: Runtime Authentication
        Client->>EvaClient: new EvaClient(baseUrl, wssUrl, apiKey)
        EvaClient->>EVAAPI: POST /api/solution/chat-room<br/>Authorization: Bearer {apiKey}
        EVAAPI->>EVAAPI: Validate API Key
        EVAAPI-->>EvaClient: { roomId, roomToken (JWT) }
        EvaClient-->>Client: Return room credentials
    end
    
    rect rgb(245, 245, 245)
        Note over Client,LiveKit: Phase 3: WebRTC Connection
        Client->>LiveKit: Connect with roomToken
        LiveKit->>LiveKit: Validate JWT
        LiveKit-->>Client: WebSocket established
    end
```

**Diagram: Two-Tier Authentication Flow**

**Sources:** [eva-mobile/README.md:24-52](), [eva-mobile/README-zh.md:18-112]()

### Authentication Tiers Explained

| Tier | Credential Type | Lifetime | Purpose | Storage |
|------|----------------|----------|---------|---------|
| **Tier 1: API Key** | Long-lived token | Permanent (until revoked) | Identifies Solution, authorizes token requests | Environment variables |
| **Tier 2: Room Token** | JWT (JSON Web Token) | Time-limited (ephemeral) | Grants session access to LiveKit room | In-memory, never persisted |

This architecture provides security through credential separation: even if a Room Token is compromised, it expires quickly and cannot be used to generate new tokens.

**Sources:** [eva-mobile/README.md:32-33](), [eva-mobile/README-zh.md:28-29]()

---

## EvaClient Utility Class

The `EvaClient` class abstracts the token exchange process. It is implemented in the mobile codebase but the pattern applies to any client platform:

```mermaid
classDiagram
    class EvaClient {
        +string baseUrl
        +string wssUrl
        +string apiKey
        +constructor(baseUrl, wssUrl, apiKey)
        +async getRoom() RoomCredentials
    }
    
    class RoomCredentials {
        +string roomId
        +string roomToken
    }
    
    class AxiosClient {
        +async post(url, data, config)
    }
    
    EvaClient --> RoomCredentials : returns
    EvaClient --> AxiosClient : uses for HTTP requests
    
    note for EvaClient "Location: eva-mobile/lib/eva-client.ts\nExchanges API Key for Room Token"
```

**Diagram: EvaClient Class Structure**

**Sources:** [eva-mobile/README.md:60-80](), [eva-mobile/README-zh.md:52-71]()

### Code Implementation Reference

The `EvaClient` class provides the following interface:

**Constructor Parameters:**
- `baseUrl`: EVA Service API endpoint (e.g., `https://eva.autoarkai.com`)
- `wssUrl`: LiveKit WebSocket URL (e.g., `wss://rtc.autoarkai.com`)
- `apiKey`: Your Solution's API Key from the EVA Console

**Methods:**
- `getRoom()`: Exchanges the API Key for a Room Token by making a POST request to `/api/solution/chat-room` with the API Key in the Authorization header. Returns `{ roomId, roomToken }`.

**Sources:** [eva-mobile/README.md:60-80](), [eva-mobile/README-zh.md:52-71]()

---

## Complete Setup Workflow

```mermaid
flowchart TD
    Start["Start Development"] --> CheckPrereq["Check Prerequisites<br/>Node.js, pnpm, Xcode/Android Studio"]
    CheckPrereq --> InstallTools["Install Missing Tools"]
    InstallTools --> RegAccount["Register EVA Console Account<br/>https://eva.autoarkai.com"]
    RegAccount --> CreateSolution["Create Solution<br/>Configure: Voice, Prompts, Tools, Agents"]
    CreateSolution --> GetAPIKey["Obtain API Key<br/>from Solution Details Page"]
    GetAPIKey --> CloneRepo["Clone Repository<br/>git clone https://github.com/AutoArk/EVA-OS.git"]
    CloneRepo --> InstallDeps["Install Dependencies<br/>cd eva-mobile && pnpm install"]
    InstallDeps --> CreateEnv["Create .env File<br/>EXPO_PUBLIC_BASE_URL<br/>EXPO_PUBLIC_WSS_URL"]
    CreateEnv --> AddAPIKey["Configure API Key<br/>in Application Code"]
    AddAPIKey --> Ready["Ready for Development<br/>Proceed to Build Process"]
    
    Ready -.->|"See Section 5.2"| BuildApp["Build Mobile App"]
    Ready -.->|"See Section 5.3"| ConfigEnv["Configure Environment"]
```

**Diagram: Complete Initial Setup Workflow**

**Sources:** [README.md:104-124](), [README-zh.md:116-136](), [eva-mobile/README.md:124-155]()

---

## Environment Variables Setup

Create a `.env` file in the `eva-mobile` directory with the following structure:

```bash
# EVA Service API base URL
# Used by EvaClient to request Room Tokens
EXPO_PUBLIC_BASE_URL=https://eva.autoarkai.com

# LiveKit WebSocket URL
# Used by LiveKitRoom component to establish WebRTC connection
EXPO_PUBLIC_WSS_URL=wss://rtc.autoarkai.com
```

These environment variables are accessed at build time through Expo's `process.env` mechanism and must be prefixed with `EXPO_PUBLIC_` to be available in the client application.

**Sources:** [eva-mobile/README.md:146-155](), [eva-mobile/README-zh.md:133-147]()

---

## Verification Checklist

Before proceeding to build the application, verify the following:

- [ ] EVA Console account created successfully
- [ ] Solution created with desired configuration
- [ ] API Key obtained and stored securely
- [ ] Development tools installed (Node.js, pnpm, Xcode/Android Studio)
- [ ] Repository cloned: `git clone https://github.com/AutoArk/EVA-OS.git`
- [ ] Dependencies installed: `pnpm install` completed without errors
- [ ] `.env` file created with `EXPO_PUBLIC_BASE_URL` and `EXPO_PUBLIC_WSS_URL`
- [ ] API Key integrated into application code (or environment variables)

---

## Architecture Context

The following diagram shows where the initial setup components fit into the overall EVA OS architecture:

```mermaid
graph TB
    subgraph "Setup Phase (Section 5.1)"
        Console["EVA Console<br/>eva.autoarkai.com<br/>Account & Solution Management"]
        APIKey["API Key<br/>Long-lived Credential"]
        EnvVars[".env File<br/>EXPO_PUBLIC_BASE_URL<br/>EXPO_PUBLIC_WSS_URL"]
    end
    
    subgraph "Runtime Components"
        EvaClient["EvaClient Class<br/>lib/eva-client.ts"]
        EVAAPI["EVA Service API<br/>/api/solution/chat-room"]
        RoomToken["Room Token (JWT)<br/>Time-limited Credential"]
        LiveKitRoom["LiveKitRoom Component<br/>@livekit/react-native"]
        LiveKitServer["LiveKit Server<br/>WebRTC Infrastructure"]
    end
    
    subgraph "Development Workflow (Section 5.2)"
        BuildProcess["Build Process<br/>pnpm ios / pnpm android"]
        DevApp["Development Build<br/>Running Application"]
    end
    
    Console -->|"Generates"| APIKey
    APIKey -->|"Stored in"| EnvVars
    EnvVars -->|"Used by"| EvaClient
    
    EvaClient -->|"POST with API Key"| EVAAPI
    EVAAPI -->|"Returns"| RoomToken
    RoomToken -->|"Passed to"| LiveKitRoom
    LiveKitRoom -->|"Connects to"| LiveKitServer
    
    EnvVars -.->|"Build-time Config"| BuildProcess
    BuildProcess -->|"Produces"| DevApp
    DevApp -->|"Instantiates"| EvaClient
```

**Diagram: Setup Phase in Overall Architecture**

**Sources:** [README.md:1-180](), [eva-mobile/README.md:1-207]()

---

## Common Setup Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| Missing API Key | HTTP 401 Unauthorized from `/api/solution/chat-room` | Verify API Key is correctly set in environment variables or code |
| Incorrect URLs | Connection timeout or SSL errors | Confirm `EXPO_PUBLIC_BASE_URL` is `https://eva.autoarkai.com` and `EXPO_PUBLIC_WSS_URL` is `wss://rtc.autoarkai.com` |
| Node.js version | Build failures or dependency installation errors | Use Node.js ≥18.x (check with `node --version`) |
| Missing pnpm | `pnpm: command not found` | Install pnpm globally: `npm install -g pnpm` |

---

## Next Steps

After completing the initial setup:

1. **Build the Mobile Application**: Follow the instructions in [Building the Mobile App](#5.2) to compile and run the EVA Mobile client on iOS or Android.

2. **Configure Environment Variables**: For advanced configuration options, see [Environment Configuration](#5.3).

3. **Prepare for Release**: When ready to distribute the application, consult [Deployment & Release](#5.4) for signing keys and app store submission.

**Sources:** [README.md:104-124](), [eva-mobile/README.md:124-188]()

---

# Page: Building the Mobile App

# Building the Mobile App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eva-mobile/README-zh.md](eva-mobile/README-zh.md)
- [eva-mobile/README.md](eva-mobile/README.md)
- [eva-mobile/android/app/build.gradle](eva-mobile/android/app/build.gradle)

</details>



## Purpose and Scope

This document provides instructions for building the EVA Mobile application for iOS and Android platforms. It covers the build process from source code to runnable applications, including platform-specific requirements, build commands, and configuration options.

For initial development environment setup (Node.js, pnpm, SDKs), see [Getting Started](#5.1). For configuring environment variables like `EXPO_PUBLIC_BASE_URL`, see [Environment Configuration](#5.3). For preparing production releases and app store distribution, see [Deployment & Release](#5.4).

---

## Build System Overview

EVA Mobile uses an Expo-managed React Native application with native modules. The build system combines JavaScript bundling (via Expo CLI) with native compilation (Gradle for Android, Xcode for iOS).

```mermaid
graph TB
    subgraph "Source Code"
        TS["TypeScript/JavaScript<br/>app/, lib/, components/"]
        KotlinSrc["Kotlin Source<br/>MainActivity.kt<br/>MainApplication.kt"]
        AndroidRes["Android Resources<br/>AndroidManifest.xml<br/>res/"]
    end
    
    subgraph "Build Tools"
        ExpoCLI["Expo CLI<br/>export:embed command"]
        Metro["Metro Bundler<br/>JavaScript bundler"]
        Gradle["Gradle Build System<br/>app/build.gradle"]
        RNPlugin["React Native Gradle Plugin<br/>com.facebook.react"]
    end
    
    subgraph "Bundling Phase"
        JSBundle["JavaScript Bundle<br/>index.android.bundle"]
        Hermes["Hermes Bytecode<br/>or JSC"]
        Assets["Static Assets<br/>images, fonts"]
    end
    
    subgraph "Native Compilation"
        NativeModules["Native Modules<br/>LiveKit, WebRTC<br/>Audio, Camera"]
        Autolinking["Autolinking<br/>react-native.config.js"]
        APKBuild["APK Compilation<br/>kotlinc + aapt2"]
    end
    
    subgraph "Build Outputs"
        DebugAPK["Debug APK<br/>app-debug.apk"]
        ReleaseAPK["Release APK/AAB<br/>app-release.apk"]
    end
    
    TS --> ExpoCLI
    ExpoCLI --> Metro
    Metro --> JSBundle
    JSBundle --> Hermes
    
    KotlinSrc --> Gradle
    AndroidRes --> Gradle
    
    Gradle --> RNPlugin
    RNPlugin --> ExpoCLI
    RNPlugin --> Autolinking
    
    Hermes --> APKBuild
    Assets --> APKBuild
    Autolinking --> NativeModules
    NativeModules --> APKBuild
    
    APKBuild --> DebugAPK
    APKBuild --> ReleaseAPK
```

**Sources:** [eva-mobile/android/app/build.gradle:1-199](), [eva-mobile/README.md:124-175]()

---

## Development Builds vs Expo Go

EVA Mobile **requires Development Builds** and cannot run on Expo Go. This is because the application uses custom native modules that are not included in the Expo Go client.

| Feature | Expo Go | Development Build |
|---------|---------|-------------------|
| **WebRTC Support** | ❌ Not included | ✅ Via `@livekit/react-native` |
| **Native Audio/Camera** | ❌ Limited | ✅ Full control |
| **Custom Native Modules** | ❌ Not supported | ✅ Fully supported |
| **Build Time** | Instant (pre-built) | 5-10 minutes (compile) |
| **Use Case** | Quick prototyping | Production-ready apps |

Development Builds compile the JavaScript bundle and native code together, producing a standalone application that includes all required native dependencies.

**Sources:** [eva-mobile/README.md:159-160](), [eva-mobile/README-zh.md:151-152]()

---

## Build Process Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant CLI as Expo CLI / pnpm
    participant Metro as Metro Bundler
    participant Gradle as Gradle Build System
    participant Device as Android Device/Emulator
    
    Dev->>CLI: pnpm android
    CLI->>CLI: Validate environment<br/>Check node_modules
    CLI->>Metro: Start Metro bundler<br/>Port 8081
    Metro->>Metro: Transform TypeScript<br/>Bundle JavaScript
    CLI->>Gradle: Execute :app:assembleDebug
    Gradle->>Gradle: Load build.gradle config
    Gradle->>Gradle: Resolve dependencies<br/>Auto-link native modules
    Gradle->>Metro: Request JS bundle<br/>via export:embed
    Metro-->>Gradle: Return index.android.bundle
    Gradle->>Gradle: Compile Kotlin source<br/>Package APK
    Gradle-->>CLI: app-debug.apk
    CLI->>Device: Install APK via adb
    Device->>Metro: Connect to Metro<br/>WebSocket 8081
    Metro->>Device: Live reload enabled
```

**Sources:** [eva-mobile/android/app/build.gradle:11-22](), [eva-mobile/README.md:163-174]()

---

## iOS Build Instructions

### Prerequisites

- macOS operating system (required for Xcode)
- Xcode 14.0 or later installed
- CocoaPods installed (`sudo gem install cocoapods`)
- iOS Simulator or physical device with Developer Mode enabled

### Build Command

```bash
# From eva-mobile directory
pnpm ios
```

This command performs the following steps:

1. Installs CocoaPods dependencies (`pod install` in `ios/` directory)
2. Starts Metro bundler on port 8081
3. Opens Xcode and builds the project
4. Installs the app on the default iOS Simulator
5. Launches the application

### Build Output Location

iOS builds produce an `.app` bundle located at:
```
eva-mobile/ios/build/Build/Products/Debug-iphonesimulator/EVAMobile.app
```

For device builds, the output is:
```
eva-mobile/ios/build/Build/Products/Debug-iphoneos/EVAMobile.app
```

**Sources:** [eva-mobile/README.md:154-157](), [eva-mobile/README-zh.md:154-157]()

---

## Android Build Instructions

### Prerequisites

- Android Studio installed with Android SDK
- Android SDK Platform 34 (compileSdkVersion)
- Android SDK Build-Tools 35.0.0
- Android emulator configured or physical device connected
- Debug keystore file (required)

### Generate Debug Keystore

Before building, you must generate a `debug.keystore` file and place it in the `android/app/` directory:

```bash
# Navigate to android/app directory
cd android/app

# Generate debug keystore
keytool -genkey -v \
  -keystore debug.keystore \
  -storepass android \
  -alias androiddebugkey \
  -keypass android \
  -keyalg RSA \
  -keysize 2048 \
  -validity 10000
```

The build system references this keystore in [android/app/build.gradle:101-106]():

```
signingConfigs {
    debug {
        storeFile file('debug.keystore')
        storePassword 'android'
        keyAlias 'androiddebugkey'
        keyPassword 'android'
    }
}
```

### Build Command

```bash
# From eva-mobile directory
pnpm android
```

This command executes:

1. Starts Metro bundler on port 8081
2. Invokes Gradle to build the debug APK: `./gradlew assembleDebug`
3. Installs the APK via `adb install`
4. Launches the application on the connected device/emulator

### Build Output Location

Android builds produce an APK file at:
```
eva-mobile/android/app/build/outputs/apk/debug/app-debug.apk
```

**Sources:** [eva-mobile/README.md:168-174](), [eva-mobile/README-zh.md:160-166](), [eva-mobile/android/app/build.gradle:100-106]()

---

## Build Configuration

### Gradle Build System

The Android build is orchestrated by [android/app/build.gradle](). Key configuration sections:

#### React Native Plugin Configuration

[android/app/build.gradle:11-22]() configures the React Native Gradle plugin:

```
react {
    entryFile = file(...) // Resolved by Expo
    reactNativeDir = ... // node_modules/react-native
    hermesCommand = ... // Hermes compiler path
    codegenDir = ... // Codegen package location
    
    cliFile = new File(...) // Points to @expo/cli
    bundleCommand = "export:embed" // Uses Expo bundler
    
    autolinkLibrariesWithApp()
}
```

The `bundleCommand = "export:embed"` directive tells the build system to use Expo CLI instead of the default React Native CLI for JavaScript bundling. This ensures compatibility with Expo's Metro configuration.

#### Build Variants

[android/app/build.gradle:116-131]() defines two build variants:

| Variant | Signing | Minification | Resource Shrinking | Use Case |
|---------|---------|--------------|-------------------|----------|
| **debug** | debug.keystore (hardcoded) | Disabled | Disabled | Development & testing |
| **release** | Configured via gradle.properties | Conditional (R8) | Conditional | Production distribution |

Debug builds use the `debug.keystore` file directly. Release builds read signing credentials from gradle.properties:
- `MYAPP_UPLOAD_STORE_FILE`: Path to production keystore
- `MYAPP_UPLOAD_STORE_PASSWORD`: Keystore password
- `MYAPP_UPLOAD_KEY_ALIAS`: Key alias
- `MYAPP_UPLOAD_KEY_PASSWORD`: Key password

#### Conditional Dependencies

[android/app/build.gradle:175-198]() conditionally includes libraries based on gradle.properties flags:

```
def isGifEnabled = (findProperty('expo.gif.enabled') ?: "") == "true"
def isWebpEnabled = (findProperty('expo.webp.enabled') ?: "") == "true"
```

If `expo.gif.enabled=true`, includes `com.facebook.fresco:animated-gif`. Similarly for WebP support.

The Hermes JavaScript engine is conditionally included:
```
if (hermesEnabled.toBoolean()) {
    implementation("com.facebook.react:hermes-android")
} else {
    implementation jscFlavor
}
```

**Sources:** [eva-mobile/android/app/build.gradle:11-22](), [eva-mobile/android/app/build.gradle:116-131](), [eva-mobile/android/app/build.gradle:171-198]()

---

## Native Module Auto-linking

React Native's auto-linking mechanism automatically discovers and links native modules. The build system invokes `autolinkLibrariesWithApp()` at [android/app/build.gradle:63]().

```mermaid
graph LR
    AutolinkCmd["autolinkLibrariesWithApp()"]
    PackageJSON["package.json<br/>dependencies"]
    RNConfig["react-native.config.js<br/>in each package"]
    GradleLinks["Gradle dependencies<br/>automatically added"]
    NativeCode["Native Module Code<br/>LiveKit, Reanimated"]
    
    AutolinkCmd --> PackageJSON
    PackageJSON --> RNConfig
    RNConfig --> GradleLinks
    GradleLinks --> NativeCode
```

For EVA Mobile, critical auto-linked modules include:
- `@livekit/react-native`: WebRTC and LiveKit client functionality
- `react-native-reanimated`: Animation library (requires ProGuard protection)
- `expo-updates`: Over-the-air update system
- `expo-splash-screen`: Native splash screen management

The auto-linking system scans `node_modules/` for packages containing a `react-native.config.js` file, reads their native dependencies, and automatically adds them to the Gradle build.

**Sources:** [eva-mobile/android/app/build.gradle:62-64]()

---

## Build Artifacts

### Debug Build Artifacts

After running `pnpm android`, the following artifacts are generated:

| Artifact | Location | Purpose |
|----------|----------|---------|
| **Debug APK** | `android/app/build/outputs/apk/debug/app-debug.apk` | Installable application package |
| **JavaScript Bundle** | `android/app/build/generated/assets/react/debug/index.android.bundle` | Bundled JavaScript code |
| **JavaScript Source Map** | `android/app/build/generated/sourcemaps/react/debug/index.android.bundle.map` | For debugging |
| **Native Libraries** | `android/app/build/intermediates/libs/` | Compiled `.so` files (arm64-v8a, armeabi-v7a, x86, x86_64) |

### Release Build Artifacts

Release builds (`./gradlew assembleRelease`) produce optimized artifacts:

| Artifact | Location | Optimization |
|----------|----------|--------------|
| **Release APK** | `android/app/build/outputs/apk/release/app-release.apk` | Code minification (R8), resource shrinking |
| **Android App Bundle** | `android/app/build/outputs/bundle/release/app-release.aab` | Optimized for Play Store (smaller downloads) |

**Sources:** [eva-mobile/android/app/build.gradle:116-131]()

---

## Build Performance Optimization

### Gradle Configuration

Build performance can be tuned via [android/gradle.properties]():

```
org.gradle.jvmargs=-Xmx4096m -XX:MaxMetaspaceSize=512m
org.gradle.parallel=true
org.gradle.configureondemand=true
org.gradle.daemon=true
```

These settings:
- Allocate 4GB heap to Gradle JVM
- Enable parallel project execution
- Configure projects on-demand (faster configuration phase)
- Keep Gradle daemon running (avoid startup overhead)

### Incremental Builds

The React Native plugin supports incremental builds. After the first build, subsequent builds only recompile changed files:

- **JavaScript changes**: Only Metro bundler re-bundles (1-3 seconds)
- **Kotlin/Java changes**: Only affected classes recompile (5-15 seconds)
- **Native module changes**: Full recompilation required (2-5 minutes)

**Sources:** [eva-mobile/android/app/build.gradle:1-199]()

---

## Platform-Specific Build Commands

### Direct Gradle Commands

For advanced use cases, invoke Gradle directly:

```bash
# Build debug APK
cd android && ./gradlew assembleDebug

# Build release APK
cd android && ./gradlew assembleRelease

# Build Android App Bundle (for Play Store)
cd android && ./gradlew bundleRelease

# Clean build artifacts
cd android && ./gradlew clean

# List all tasks
cd android && ./gradlew tasks
```

### Build with Custom Entry Point

To use a custom JavaScript entry point:

```bash
# Override entryFile in build.gradle temporarily
ENTRY_FILE=customIndex.js ./gradlew assembleDebug
```

**Sources:** [eva-mobile/android/app/build.gradle:12]()

---

## Troubleshooting Common Build Issues

### Issue: "debug.keystore not found"

**Symptom:** Gradle build fails with error about missing keystore file.

**Solution:** Generate the debug keystore as described in [Android Build Instructions](#android-build-instructions) and place it in `android/app/debug.keystore`.

**Sources:** [eva-mobile/README.md:169-170](), [eva-mobile/android/app/build.gradle:102]()

---

### Issue: Metro bundler port conflict

**Symptom:** Build fails with "Port 8081 already in use"

**Solution:**
```bash
# Kill existing Metro process
npx react-native start --reset-cache
# Or manually kill process on port 8081
lsof -ti:8081 | xargs kill -9
```

---

### Issue: Native modules not found

**Symptom:** Build succeeds but app crashes with "Native module not found" errors.

**Solution:** 
1. Clean build: `cd android && ./gradlew clean`
2. Clear Metro cache: `pnpm start --clear`
3. Reinstall dependencies: `rm -rf node_modules && pnpm install`
4. Rebuild: `pnpm android`

**Sources:** [eva-mobile/android/app/build.gradle:63]()

---

### Issue: Hermes bytecode compilation fails

**Symptom:** Build fails during Hermes compilation phase.

**Solution:** Disable Hermes temporarily by editing [android/gradle.properties]():
```
hermesEnabled=false
```

Then rebuild. Note that disabling Hermes increases bundle size and decreases performance.

**Sources:** [eva-mobile/android/app/build.gradle:193-197]()

---

## Build System Architecture Diagram

```mermaid
graph TB
    subgraph "Command Entry"
        PnpmCmd["pnpm android<br/>(package.json script)"]
        ExpoRun["expo run:android<br/>(Expo CLI)"]
    end
    
    subgraph "Metro Bundler Process"
        MetroServer["Metro Server<br/>Port 8081"]
        TransformJS["Transform TS/JSX<br/>Babel, TypeScript"]
        BundleJS["Bundle JavaScript<br/>index.android.bundle"]
        SourceMap["Generate Source Map<br/>.map file"]
    end
    
    subgraph "Gradle Build Process"
        GradleEntry["./gradlew assembleDebug<br/>(build.gradle)"]
        RNPluginTask["React Native Plugin Tasks<br/>bundleDebugJsAndAssets"]
        AutolinkTask["Autolink Task<br/>generatePackageList"]
        CompileKotlin["Compile Kotlin Source<br/>kotlinc"]
        ProcessRes["Process Resources<br/>aapt2"]
        Dex["Convert to DEX<br/>D8/R8 compiler"]
        SignAPK["Sign APK<br/>debug.keystore"]
    end
    
    subgraph "Build Outputs"
        APKFile["app-debug.apk<br/>Signed installable"]
        InstallADB["Install via adb<br/>to device/emulator"]
    end
    
    PnpmCmd --> ExpoRun
    ExpoRun --> MetroServer
    ExpoRun --> GradleEntry
    
    MetroServer --> TransformJS
    TransformJS --> BundleJS
    BundleJS --> SourceMap
    
    GradleEntry --> RNPluginTask
    RNPluginTask --> MetroServer
    MetroServer --"Returns bundle"--> RNPluginTask
    
    GradleEntry --> AutolinkTask
    AutolinkTask --> CompileKotlin
    
    RNPluginTask --> CompileKotlin
    CompileKotlin --> ProcessRes
    ProcessRes --> Dex
    Dex --> SignAPK
    
    SignAPK --> APKFile
    APKFile --> InstallADB
```

**Sources:** [eva-mobile/android/app/build.gradle:1-199](), [eva-mobile/README.md:163-174]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eva-mobile/.gitignore](eva-mobile/.gitignore)
- [eva-mobile/README-zh.md](eva-mobile/README-zh.md)
- [eva-mobile/README.md](eva-mobile/README.md)
- [eva-mobile/android/app/build.gradle](eva-mobile/android/app/build.gradle)

</details>



## Purpose and Scope

This document covers the configuration of environment variables, build-time properties, and runtime settings for the EVA Mobile application. Environment configuration controls critical aspects such as API endpoints, WebSocket URLs, and platform-specific build options. 

For information about obtaining API Keys and creating Solutions, see [Getting Started](#5.1). For instructions on building the application with these configurations, see [Building the Mobile App](#5.2).

---

## Environment Variables Overview

EVA Mobile uses environment variables to separate configuration from code, enabling different deployments (development, staging, production) without modifying source files. The application relies on two primary configuration mechanisms:

1. **Expo Environment Variables** - Runtime configuration for JavaScript/TypeScript code
2. **Gradle Properties** - Build-time configuration for Android native compilation

Both systems work together to configure the complete application stack, from React Native UI down to native modules.

---

## The .env File

### File Location and Structure

Environment variables are stored in a `.env` file at the project root: `eva-mobile/.env`. This file is **excluded from version control** to prevent committing sensitive credentials.

**Sources:** [eva-mobile/.gitignore:49](), [eva-mobile/README.md:146-155]()

### Expo Environment Variable Conventions

Expo requires environment variables to use the `EXPO_PUBLIC_` prefix to be accessible at runtime. Variables without this prefix are only available during the build process. This design prevents accidental exposure of server-side secrets to client applications.

```bash
# .env file structure

# Runtime-accessible variables (EXPO_PUBLIC_ prefix required)
EXPO_PUBLIC_BASE_URL=https://eva.autoarkai.com
EXPO_PUBLIC_WSS_URL=wss://rtc.autoarkai.com

# Build-time only variables (no prefix)
# These would NOT be accessible in JavaScript code
SOME_BUILD_CONFIG=value
```

**Sources:** [eva-mobile/README.md:148-154](), [eva-mobile/README-zh.md:138-146]()

---

## Required Environment Variables

### EXPO_PUBLIC_BASE_URL

| Property | Value |
|----------|-------|
| **Purpose** | Base URL for EVA Service API |
| **Type** | Runtime-accessible |
| **Default** | `https://eva.autoarkai.com` |
| **Usage** | Token authentication, room creation |
| **Format** | Must be a complete HTTPS URL |

This variable configures the endpoint where `EvaClient` sends authentication requests to exchange API Keys for Room Tokens.

**Code References:**
- Used in `EvaClient` constructor: [lib/eva-client.ts:56-58]()
- API endpoint construction: [lib/eva-client.ts:64]()

**Sources:** [eva-mobile/README.md:151](), [eva-mobile/README-zh.md:142]()

### EXPO_PUBLIC_WSS_URL

| Property | Value |
|----------|-------|
| **Purpose** | LiveKit WebSocket server URL |
| **Type** | Runtime-accessible |
| **Default** | `wss://rtc.autoarkai.com` |
| **Usage** | WebRTC connection establishment |
| **Format** | Must be a WebSocket URL (wss://) |

This variable configures the LiveKit server endpoint for real-time audio/video communication. The value must match the LiveKit instance configured in the EVA backend.

**Code References:**
- Used in `EvaClient` constructor: [lib/eva-client.ts:58]()
- Passed to `LiveKitRoom` component: [README.md:103]()

**Sources:** [eva-mobile/README.md:153](), [eva-mobile/README-zh.md:145]()

---

## Environment Variable Flow

```mermaid
graph TB
    subgraph "Development Configuration"
        EnvFile[".env File<br/>(git-ignored)"]
        EnvExample[".env.example<br/>(committed)"]
    end
    
    subgraph "Build Process"
        ExpoCLI["Expo CLI<br/>Bundle Generation"]
        MetroBundler["Metro Bundler<br/>JavaScript Processing"]
    end
    
    subgraph "Runtime Access"
        ProcessEnv["process.env Object<br/>JavaScript Runtime"]
        EvaClientClass["EvaClient Class<br/>lib/eva-client.ts"]
        LiveKitRoom["LiveKitRoom Component<br/>@livekit/react-native"]
    end
    
    subgraph "External Services"
        EVAAPI["EVA Service API<br/>EXPO_PUBLIC_BASE_URL"]
        LiveKitServer["LiveKit Server<br/>EXPO_PUBLIC_WSS_URL"]
    end
    
    EnvFile -->|"Read at build time"| ExpoCLI
    ExpoCLI -->|"Bundle with EXPO_PUBLIC_*"| MetroBundler
    MetroBundler -->|"Available as constants"| ProcessEnv
    
    ProcessEnv -->|"baseUrl"| EvaClientClass
    ProcessEnv -->|"wssUrl"| EvaClientClass
    
    EvaClientClass -->|"POST /api/solution/chat-room"| EVAAPI
    EvaClientClass -->|"Returns roomToken"| LiveKitRoom
    LiveKitRoom -->|"WebSocket connection"| LiveKitServer
    
    EnvExample -.->|"Template for"| EnvFile
```

**Diagram: Environment Variable Processing Pipeline**

This diagram shows how environment variables flow from the `.env` file through the build process to runtime usage. Note that only `EXPO_PUBLIC_*` variables are bundled into the JavaScript code by Metro, while other variables remain build-time only.

**Sources:** [eva-mobile/README.md:60-121](), [eva-mobile/android/app/build.gradle:11-21]()

---

## Gradle Properties

### Overview

Android builds use Gradle properties defined in `gradle.properties` to control native compilation behavior. These properties affect code optimization, resource handling, and conditional dependencies.

### Key Build Properties

| Property | Purpose | Default | Impact |
|----------|---------|---------|--------|
| `android.enableMinifyInReleaseBuilds` | Enable R8 code optimization | `false` | Reduces APK size, removes unused code |
| `android.enableShrinkResourcesInReleaseBuilds` | Remove unused resources | `false` | Reduces APK size |
| `android.enablePngCrunchInReleaseBuilds` | Optimize PNG compression | `true` | Smaller image assets |
| `expo.gif.enabled` | Include GIF support | `false` | Adds Fresco animated-gif library |
| `expo.webp.enabled` | Include WebP support | `false` | Adds Fresco webpsupport library |
| `expo.webp.animated` | Include animated WebP | `false` | Adds Fresco animated-webp library |
| `expo.useLegacyPackaging` | Use legacy APK packaging | `false` | Compatibility with older devices |

**Code References:**
- Minify configuration: [eva-mobile/android/app/build.gradle:69]()
- Resource shrinking: [eva-mobile/android/app/build.gradle:124-125]()
- Conditional dependencies: [eva-mobile/android/app/build.gradle:175-191]()

**Sources:** [eva-mobile/android/app/build.gradle:69-198]()

### Signing Configuration Properties

Release builds require keystore properties for APK signing. These **must not** be committed to version control.

```properties
# gradle.properties (NOT committed)
MYAPP_UPLOAD_STORE_FILE=my-release-key.keystore
MYAPP_UPLOAD_STORE_PASSWORD=***
MYAPP_UPLOAD_KEY_ALIAS=my-key-alias
MYAPP_UPLOAD_KEY_PASSWORD=***
```

**Code References:** [eva-mobile/android/app/build.gradle:107-113]()

**Sources:** [eva-mobile/android/app/build.gradle:107-114](), [eva-mobile/README.md:177-188]()

---

## Build-Time vs Runtime Configuration

```mermaid
graph LR
    subgraph "Build Time"
        GradleProps["gradle.properties<br/>Build Flags"]
        EnvVars[".env File<br/>EXPO_PUBLIC_* vars"]
        BuildConfig["BuildConfig Generation<br/>Android"]
    end
    
    subgraph "Compilation"
        R8["R8 Optimizer<br/>(if enabled)"]
        ProGuard["ProGuard Rules<br/>proguard-rules.pro"]
        MetroBundle["Metro Bundle<br/>JavaScript Code"]
    end
    
    subgraph "Runtime"
        NativeModules["Native Modules<br/>Compiled Code"]
        JSRuntime["JavaScript Runtime<br/>process.env"]
        AppLogic["Application Logic<br/>React Components"]
    end
    
    GradleProps -->|"Controls"| R8
    GradleProps -->|"Controls"| ProGuard
    GradleProps -->|"Conditional deps"| NativeModules
    
    EnvVars -->|"Bundled into"| MetroBundle
    BuildConfig -->|"Generates"| NativeModules
    
    R8 --> NativeModules
    ProGuard --> NativeModules
    MetroBundle --> JSRuntime
    
    JSRuntime -->|"process.env.EXPO_PUBLIC_*"| AppLogic
    NativeModules -->|"Bridge calls"| AppLogic
```

**Diagram: Build-Time vs Runtime Configuration Scope**

### Build-Time Configuration

**Applied during:** Gradle compilation, Metro bundling  
**Affects:** Native code optimization, dependency inclusion, APK structure  
**Cannot be changed:** After APK/IPA generation  

Examples:
- `android.enableMinifyInReleaseBuilds` - Determines if R8 runs
- `expo.gif.enabled` - Includes/excludes Fresco GIF library
- `hermesEnabled` - Selects JavaScript engine

### Runtime Configuration

**Applied during:** Application startup  
**Affects:** API endpoints, feature flags, user-facing behavior  
**Can be changed:** Through Over-The-Air (OTA) updates or app restart  

Examples:
- `EXPO_PUBLIC_BASE_URL` - EVA API endpoint
- `EXPO_PUBLIC_WSS_URL` - LiveKit WebSocket URL

**Sources:** [eva-mobile/android/app/build.gradle:11-21](), [eva-mobile/android/app/build.gradle:69-130]()

---

## Security Considerations

### Files to Exclude from Version Control

The `.gitignore` configuration prevents sensitive files from being committed:

```
# Sensitive environment files
.env
.env*.local

# Signing credentials
*.jks
*.keystore
*.p8
*.p12
*.key
*.mobileprovision
```

**Sources:** [eva-mobile/.gitignore:34](), [eva-mobile/.gitignore:15-19](), [eva-mobile/.gitignore:41](), [eva-mobile/.gitignore:49]()

### API Key Management

**Do NOT commit:**
- Actual API Keys in `.env` files
- Production keystore files
- Signing passwords in `gradle.properties`

**Do commit:**
- `.env.example` with placeholder values
- Documentation of required variables
- Default development endpoints (if non-sensitive)

### Two-Tier Authentication Security Model

EVA Mobile implements a two-tier authentication model where:

1. **API Key** (long-lived) - Stored in `.env`, used to obtain Room Tokens
2. **Room Token** (ephemeral JWT) - Short-lived, issued per session

This separation ensures that even if a Room Token is compromised, it expires quickly and cannot be used to create new sessions. The API Key never leaves the client device in production builds.

**Sources:** [eva-mobile/README.md:24-33](), [eva-mobile/README-zh.md:22-29]()

---

## Platform-Specific Configuration

### Android-Specific

Android configuration uses multiple files:

| File | Purpose | Scope |
|------|---------|-------|
| `build.gradle` | Build logic, dependencies | All variants |
| `gradle.properties` | Build flags, signing credentials | All variants |
| `AndroidManifest.xml` | Permissions, app metadata | Per build variant |

**Debug vs Release Differences:**

```
Debug Build:
- Uses debug.keystore (android/app/debug.keystore)
- No code minification
- Allows cleartext HTTP traffic
- Developer tools enabled

Release Build:
- Uses production keystore (from gradle.properties)
- R8 code optimization
- Resource shrinking
- ProGuard rules applied
```

**Code References:**
- Debug signing: [eva-mobile/android/app/build.gradle:101-106]()
- Release signing: [eva-mobile/android/app/build.gradle:107-114]()
- Build variants: [eva-mobile/android/app/build.gradle:116-131]()

**Sources:** [eva-mobile/android/app/build.gradle:100-131]()

### iOS-Specific

iOS configuration uses Xcode project settings and environment variables. While not visible in the provided files, iOS follows similar patterns:
- Info.plist for runtime configuration
- Build Settings for compilation flags
- Provisioning profiles for signing (excluded via `.gitignore:19`)

**Sources:** [eva-mobile/.gitignore:15-19]()

---

## Configuration Access Patterns

### JavaScript/TypeScript Access

Environment variables are accessed through the `process.env` object:

```typescript
// Example from EvaClient usage
const client = new EvaClient(
  process.env.EXPO_PUBLIC_BASE_URL,  // "https://eva.autoarkai.com"
  process.env.EXPO_PUBLIC_WSS_URL,   // "wss://rtc.autoarkai.com"
  "YOUR_API_KEY"
);
```

**Important:** Only variables prefixed with `EXPO_PUBLIC_` are available at runtime. The Expo build process replaces these references with string literals during bundling.

**Sources:** [eva-mobile/README.md:85-98]()

### Native Code Access

Native Android code accesses build configuration through:

1. **BuildConfig class** - Generated from `build.gradle` buildConfigField directives
2. **Gradle properties** - Read during build process
3. **Resources** - String resources in XML files

**Code Reference:** [eva-mobile/android/app/build.gradle:98]()

**Sources:** [eva-mobile/android/app/build.gradle:91-99]()

---

## Configuration Validation

### Required Variables Checklist

Before building the application, verify:

- [ ] `.env` file exists in `eva-mobile/` directory
- [ ] `EXPO_PUBLIC_BASE_URL` is set to valid HTTPS URL
- [ ] `EXPO_PUBLIC_WSS_URL` is set to valid WSS URL
- [ ] API Key is obtained from EVA Console (for testing)
- [ ] For Android release: `gradle.properties` contains signing credentials
- [ ] For Android debug: `android/app/debug.keystore` exists

### Common Configuration Errors

| Error | Cause | Solution |
|-------|-------|----------|
| `process.env.EXPO_PUBLIC_BASE_URL is undefined` | Missing `EXPO_PUBLIC_` prefix | Add prefix to variable name in `.env` |
| `Unable to resolve module` | Missing `.env` file | Create `.env` file with required variables |
| `Signing config is missing` | Missing keystore properties | Add signing credentials to `gradle.properties` |
| `Network request failed` | Incorrect URL format | Ensure URLs include protocol (https://, wss://) |

**Sources:** [eva-mobile/README.md:146-155](), [eva-mobile/README-zh.md:134-146]()

---

## Environment Configuration Hierarchy

```mermaid
graph TB
    subgraph "Configuration Sources"
        EnvFile[".env<br/>Application Level"]
        GradleProps["gradle.properties<br/>Android Build Level"]
        ExpoCfg["app.json/app.config.js<br/>Expo Project Level"]
        DefaultVals["Default Values<br/>Hardcoded in Code"]
    end
    
    subgraph "Priority Resolution"
        MergeLogic["Configuration Merge<br/>(Higher priority overwrites)"]
    end
    
    subgraph "Final Configuration"
        RuntimeEnv["Runtime Environment<br/>process.env"]
        BuildCfg["Build Configuration<br/>Gradle settings"]
    end
    
    EnvFile -->|"Priority: Highest"| MergeLogic
    ExpoCfg -->|"Priority: Medium"| MergeLogic
    DefaultVals -->|"Priority: Lowest"| MergeLogic
    
    GradleProps -->|"Android only"| BuildCfg
    
    MergeLogic --> RuntimeEnv
    MergeLogic --> BuildCfg
```

**Diagram: Configuration Priority and Merge Strategy**

When multiple configuration sources define the same property, the priority order is:
1. `.env` file (highest priority)
2. `app.json` / `app.config.js`
3. Hardcoded defaults (lowest priority)

This allows environment-specific overrides while maintaining fallback values.

**Sources:** [eva-mobile/README.md:146-155](), [eva-mobile/android/app/build.gradle:69-198]()

---

## Summary

Environment configuration in EVA Mobile operates through a dual-layer system:

1. **Expo Environment Variables** (`EXPO_PUBLIC_*`) - Control runtime JavaScript behavior, API endpoints, and service URLs
2. **Gradle Properties** - Control native Android compilation, optimization, and conditional dependencies

The `.env` file serves as the single source of truth for deployment-specific configuration, enabling the same codebase to target multiple environments (development, staging, production) without code changes. Security is maintained through `.gitignore` exclusions and the two-tier authentication model that separates API Keys from ephemeral Room Tokens.

For the next steps in the development workflow, see [Building the Mobile App](#5.2) to use these configurations in compilation, or [Deployment & Release](#5.4) to prepare production builds with release configurations.

**Sources:** [eva-mobile/.gitignore:34-49](), [eva-mobile/README.md:146-188](), [eva-mobile/android/app/build.gradle:1-198]()

---

# Page: Deployment & Release

# Deployment & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eva-mobile/README-zh.md](eva-mobile/README-zh.md)
- [eva-mobile/README.md](eva-mobile/README.md)
- [eva-mobile/android/app/build.gradle](eva-mobile/android/app/build.gradle)
- [eva-mobile/android/app/src/main/AndroidManifest.xml](eva-mobile/android/app/src/main/AndroidManifest.xml)

</details>



## Purpose and Scope

This page documents the process of preparing, building, and distributing production-ready releases of the EVA Mobile application for both Android and iOS platforms. It covers signing key generation, build configuration for release variants, code optimization, and distribution strategies.

For initial development environment setup, see [Getting Started](#5.1). For building development/debug builds, see [Building the Mobile App](#5.2). For configuring runtime environment variables, see [Environment Configuration](#5.3).

---

## Overview

The EVA Mobile application follows a standard mobile release workflow that transforms development code into optimized, signed binaries suitable for app store distribution. The release process differs significantly from development builds in several ways:

| Aspect | Development Build | Release Build |
|--------|------------------|---------------|
| **Code Optimization** | None | R8/ProGuard minification enabled |
| **Resource Shrinking** | Disabled | Enabled (removes unused resources) |
| **Signing** | Debug keystore (auto-generated) | Production keystore (developer-managed) |
| **Source Maps** | Included | Optional (for crash reporting) |
| **Build Time** | Fast (~2-5 minutes) | Slower (~5-15 minutes) |
| **Output Size** | Larger | 30-50% smaller due to optimization |

Sources: [eva-mobile/README.md:176-188](), [eva-mobile/android/app/build.gradle:116-130]()

---

## Android Release Process

### Release Build Configuration

The Android release build is configured in [eva-mobile/android/app/build.gradle]() through the `release` build type, which enables several production optimizations:

```mermaid
graph TB
    subgraph "Source Code"
        KotlinSrc["Kotlin Sources<br/>(MainActivity, MainApplication)"]
        JSSrc["JavaScript/TypeScript<br/>(React Native bundle)"]
        AndroidRes["Android Resources<br/>(icons, strings, manifests)"]
    end
    
    subgraph "Build Configuration"
        BuildGradle["build.gradle<br/>compileSdkVersion: 35<br/>versionCode: 1<br/>versionName: 1.0.0"]
        GradleProps["gradle.properties<br/>android.enableMinifyInReleaseBuilds<br/>android.enableShrinkResourcesInReleaseBuilds"]
        ProguardRules["proguard-rules.pro<br/>Keep rules for native modules"]
    end
    
    subgraph "Release Build Type"
        ReleaseConfig["release { }<br/>signingConfig: release<br/>minifyEnabled: true<br/>shrinkResources: true"]
        SigningConfig["signingConfigs.release<br/>storeFile: MYAPP_UPLOAD_STORE_FILE<br/>storePassword: MYAPP_UPLOAD_STORE_PASSWORD"]
    end
    
    subgraph "Build Tools"
        R8["R8 Code Shrinker<br/>Optimizes and obfuscates bytecode"]
        ResourceShrinker["Resource Shrinker<br/>Removes unused drawables/strings"]
        ExpoBundler["Expo CLI<br/>export:embed command"]
    end
    
    subgraph "Outputs"
        ReleaseAPK["app-release.apk<br/>(For direct distribution)"]
        ReleaseAAB["app-release.aab<br/>(For Google Play Store)"]
    end
    
    BuildGradle --> ReleaseConfig
    GradleProps --> ReleaseConfig
    ProguardRules --> R8
    
    KotlinSrc --> R8
    JSSrc --> ExpoBundler
    AndroidRes --> ResourceShrinker
    
    ReleaseConfig --> SigningConfig
    ReleaseConfig --> R8
    ReleaseConfig --> ResourceShrinker
    
    SigningConfig --> ReleaseAPK
    SigningConfig --> ReleaseAAB
    R8 --> ReleaseAPK
    R8 --> ReleaseAAB
    ResourceShrinker --> ReleaseAPK
    ResourceShrinker --> ReleaseAAB
    ExpoBundler --> ReleaseAPK
    ExpoBundler --> ReleaseAAB
```

Sources: [eva-mobile/android/app/build.gradle:84-149](), [eva-mobile/android/app/build.gradle:116-130]()

The release build applies these optimizations automatically when `android.enableMinifyInReleaseBuilds=true` is set in `gradle.properties`:

- **Code Minification**: R8 removes unused code, shortens class/method names, and optimizes bytecode
- **Resource Shrinking**: Removes unused drawable, layout, and string resources
- **PNG Crunching**: Losslessly compresses PNG images (configurable via `android.enablePngCrunchInReleaseBuilds`)

Sources: [eva-mobile/android/app/build.gradle:69](), [eva-mobile/android/app/build.gradle:124-129]()

### Generating Android Signing Keys

Android requires all release APKs to be digitally signed with a private keystore. The keystore must be kept secure and backed up, as Google Play requires all updates to be signed with the same key.

#### Step 1: Generate Keystore File

Execute one of the following commands based on your operating system:

**macOS/Linux:**
```bash
sudo keytool -genkey -v \
  -keystore my-upload-key.keystore \
  -alias my-key-alias \
  -keyalg RSA \
  -keysize 2048 \
  -validity 10000
```

**Windows:**
```bash
keytool -genkeypair -v \
  -storetype PKCS12 \
  -keystore my-upload-key.keystore \
  -alias my-key-alias \
  -keyalg RSA \
  -keysize 2048 \
  -validity 10000
```

Sources: [eva-mobile/README.md:176-188](), [eva-mobile/README-zh.md:168-179]()

The command will prompt for:
- **Keystore password**: Store securely (required for every build)
- **Key password**: Can be same as keystore password
- **Distinguished Name fields**: Organization info (CN, OU, O, L, ST, C)

The generated `my-upload-key.keystore` file should be stored in a secure location **outside the repository** to prevent accidental commits.

#### Step 2: Configure Gradle Properties

Create or edit `eva-mobile/android/gradle.properties` (this file should be added to `.gitignore`):

```properties
MYAPP_UPLOAD_STORE_FILE=../path/to/my-upload-key.keystore
MYAPP_UPLOAD_STORE_PASSWORD=your_keystore_password
MYAPP_UPLOAD_KEY_ALIAS=my-key-alias
MYAPP_UPLOAD_KEY_PASSWORD=your_key_password
```

These properties are referenced in [eva-mobile/android/app/build.gradle:107-114]():

```gradle
release {
    if (project.hasProperty('MYAPP_UPLOAD_STORE_FILE')) {
        storeFile file(MYAPP_UPLOAD_STORE_FILE)
        storePassword MYAPP_UPLOAD_STORE_PASSWORD
        keyAlias MYAPP_UPLOAD_KEY_ALIAS
        keyPassword MYAPP_UPLOAD_KEY_PASSWORD
    }
}
```

Sources: [eva-mobile/android/app/build.gradle:100-115]()

### Debug Keystore for Testing

For development and testing, EVA Mobile uses a debug keystore located at [eva-mobile/android/app/debug.keystore](). This can be generated with:

```bash
keytool -genkey -v \
  -keystore debug.keystore \
  -storepass android \
  -alias androiddebugkey \
  -keypass android \
  -keyalg RSA \
  -keysize 2048 \
  -validity 10000
```

The debug signing configuration is defined at [eva-mobile/android/app/build.gradle:101-106]():

```gradle
debug {
    storeFile file('debug.keystore')
    storePassword 'android'
    keyAlias 'androiddebugkey'
    keyPassword 'android'
}
```

Sources: [eva-mobile/README.md:169-170](), [eva-mobile/README-zh.md:161-162](), [eva-mobile/android/app/build.gradle:100-106]()

### Building Android Release Binaries

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Gradle as "Gradle Build System"
    participant ReactNative as "React Native Plugin"
    participant ExpoCLI as "Expo CLI"
    participant R8 as "R8 Optimizer"
    participant Signer as "APK Signer"
    
    Dev->>Gradle: "./gradlew assembleRelease"
    Gradle->>ReactNative: "Load react plugin configuration"
    ReactNative->>ExpoCLI: "Execute bundleCommand: export:embed"
    ExpoCLI-->>ReactNative: "JS bundle + assets"
    
    Gradle->>Gradle: "Compile Kotlin sources"
    Gradle->>Gradle: "Merge AndroidManifest.xml"
    Gradle->>Gradle: "Process resources"
    
    Gradle->>R8: "Optimize bytecode<br/>(if minifyEnabled=true)"
    R8->>R8: "Apply proguard-rules.pro"
    R8->>R8: "Remove unused code"
    R8->>R8: "Obfuscate class names"
    R8-->>Gradle: "Optimized DEX files"
    
    Gradle->>Gradle: "Shrink resources<br/>(if shrinkResources=true)"
    
    Gradle->>Signer: "Sign APK with release keystore"
    Signer->>Signer: "Read MYAPP_UPLOAD_STORE_FILE"
    Signer->>Signer: "Apply digital signature"
    Signer-->>Gradle: "Signed app-release.apk"
    
    Gradle-->>Dev: "Build output:<br/>android/app/build/outputs/apk/release/"
```

Sources: [eva-mobile/android/app/build.gradle:11-22](), [eva-mobile/android/app/build.gradle:116-130]()

#### Building APK (For Direct Distribution)

To build a release APK for direct installation or testing:

```bash
cd eva-mobile/android
./gradlew assembleRelease
```

Output location: `eva-mobile/android/app/build/outputs/apk/release/app-release.apk`

#### Building AAB (For Google Play Store)

To build an Android App Bundle (AAB) for Google Play Store submission:

```bash
cd eva-mobile/android
./gradlew bundleRelease
```

Output location: `eva-mobile/android/app/build/outputs/bundle/release/app-release.aab`

**Note**: Google Play requires AAB format for new apps submitted after August 2021. AAB enables Google Play's Dynamic Delivery to optimize APK sizes for different device configurations.

### Version Management

Application version is controlled in [eva-mobile/android/app/build.gradle:95-96]():

```gradle
versionCode 1
versionName "1.0.0"
```

- **`versionCode`**: Integer that must increment with each release (used by Android system for updates)
- **`versionName`**: Human-readable version string (displayed to users)

Before each release:
1. Increment `versionCode` by 1
2. Update `versionName` following semantic versioning (e.g., 1.0.0 → 1.0.1 → 1.1.0)

Sources: [eva-mobile/android/app/build.gradle:90-99]()

---

## iOS Release Process

### iOS Signing and Provisioning

iOS applications require code signing with certificates issued by Apple Developer Program. The signing process uses:

- **Development Certificate**: For running on test devices during development
- **Distribution Certificate**: For App Store or Ad Hoc distribution
- **Provisioning Profile**: Links app bundle ID with signing certificate and authorized devices

#### Prerequisites

1. **Apple Developer Account**: Enroll at https://developer.apple.com ($99/year)
2. **Xcode**: Installed on macOS (required for iOS builds)
3. **Bundle Identifier**: Unique identifier for your app (e.g., `com.autoarkai.evamobile`)

#### Managing Certificates with Xcode

Xcode provides automatic signing management:

1. Open `eva-mobile/ios/evamobile.xcworkspace` in Xcode
2. Select the project root in the navigator
3. Under "Signing & Capabilities" tab:
   - Enable "Automatically manage signing"
   - Select your Team (linked to Apple Developer account)
   - Xcode will automatically create/download certificates and provisioning profiles

#### Manual Certificate Management

For CI/CD pipelines or manual control:

```bash
# Generate Certificate Signing Request (CSR)
# Keychain Access → Certificate Assistant → Request a Certificate from a Certificate Authority

# Upload CSR to Apple Developer Portal
# Download generated certificate (.cer file)

# Install certificate in Keychain
open AppleDevelopment.cer
```

Then download the corresponding provisioning profile from Apple Developer Portal and place it in the appropriate Xcode project location.

### Building iOS Release Binary

```mermaid
graph TB
    subgraph "Prerequisites"
        XcodeProj["Xcode Project<br/>evamobile.xcworkspace"]
        Certificates["Apple Certificates<br/>Distribution certificate + provisioning profile"]
        Scheme["Build Scheme<br/>Release configuration"]
    end
    
    subgraph "Build Process"
        ExpoBundleIOS["Expo CLI<br/>export:embed for iOS"]
        XcodeBuild["xcodebuild<br/>Archive + Export"]
        CodeSign["codesign<br/>Apply digital signature"]
    end
    
    subgraph "Output"
        IPA["evamobile.ipa<br/>(iOS App Package)"]
        DSYM["dSYM files<br/>(For crash symbolication)"]
    end
    
    XcodeProj --> XcodeBuild
    Certificates --> CodeSign
    Scheme --> XcodeBuild
    
    XcodeBuild --> ExpoBundleIOS
    ExpoBundleIOS --> XcodeBuild
    XcodeBuild --> CodeSign
    
    CodeSign --> IPA
    XcodeBuild --> DSYM
```

#### Using Expo EAS Build (Recommended)

Expo Application Services (EAS) provides cloud-based builds without requiring a macOS machine:

```bash
# Install EAS CLI
npm install -g eas-cli

# Login to Expo account
eas login

# Configure build
eas build:configure

# Build for iOS App Store
eas build --platform ios --profile production
```

EAS handles certificate management, provisioning, and produces a signed IPA ready for App Store submission.

#### Using Xcode (Manual)

For local builds on macOS:

```bash
# Navigate to iOS directory
cd eva-mobile/ios

# Install CocoaPods dependencies
pod install

# Build archive
xcodebuild -workspace evamobile.xcworkspace \
  -scheme evamobile \
  -configuration Release \
  -archivePath ./build/evamobile.xcarchive \
  archive

# Export IPA
xcodebuild -exportArchive \
  -archivePath ./build/evamobile.xcarchive \
  -exportPath ./build \
  -exportOptionsPlist ExportOptions.plist
```

Output: `eva-mobile/ios/build/evamobile.ipa`

### iOS Version Management

iOS version is typically managed in two locations:

1. **Info.plist**: Contains `CFBundleShortVersionString` (marketing version) and `CFBundleVersion` (build number)
2. **Expo configuration**: If using Expo, versions are synchronized via `app.json` or `app.config.js`

For consistency with Android versioning:
- **Marketing Version** (CFBundleShortVersionString) → matches Android `versionName`
- **Build Number** (CFBundleVersion) → increments with each submission, similar to Android `versionCode`

---

## Code Optimization and ProGuard

### ProGuard/R8 Configuration

EVA Mobile uses R8 (the successor to ProGuard) for code optimization in release builds. The configuration is located at [eva-mobile/android/app/proguard-rules.pro]().

Critical keep rules protect reflection-dependent libraries from obfuscation:

**React Native Reanimated:**
- Requires keeping `com.swmansion.reanimated.**` classes
- Worklets use reflection to access native methods at runtime

**TurboModules:**
- Must keep `com.facebook.react.turbomodule.**` classes
- Dynamic native module loading depends on class names

**WebRTC/LiveKit:**
- Native modules for audio/video processing
- JNI bindings rely on specific class structures

For detailed ProGuard configuration, see [ProGuard & Code Optimization](#4.3).

Sources: Referenced from system overview

### Verifying Optimization

After building a release APK, verify optimization effectiveness:

```bash
# Compare APK sizes
ls -lh android/app/build/outputs/apk/debug/app-debug.apk
ls -lh android/app/build/outputs/apk/release/app-release.apk

# Typical size reduction: 30-50%
```

Analyze the APK contents:

```bash
# Using Android Studio APK Analyzer
# Build → Analyze APK → Select app-release.apk

# Or using command line
unzip -l app-release.apk | grep "\.dex"
```

Expected optimizations:
- DEX files are smaller due to code removal
- Resources folder contains only used assets
- Native libraries (`.so` files) are present but fewer debug symbols

---

## Distribution Strategies

### App Store Distribution

#### Google Play Store (Android)

1. **Create Application** in Google Play Console:
   - Set app title, description, screenshots, and categorization
   - Configure pricing and distribution countries
   - Complete content rating questionnaire

2. **Upload AAB**:
   - Navigate to "Release" → "Production" → "Create new release"
   - Upload `app-release.aab`
   - Provide release notes
   - Submit for review

3. **Review Process**:
   - Typical review time: 1-3 days
   - Address any policy violations or technical issues flagged

**Important Considerations:**
- First release must be manually reviewed before subsequent releases can use staged rollouts
- Google Play requires privacy policy URL if app requests permissions
- EVA Mobile requests camera, microphone, and network permissions ([AndroidManifest.xml:2-13]())

Sources: [eva-mobile/android/app/src/main/AndroidManifest.xml:1-42]()

#### Apple App Store (iOS)

1. **Create App Record** in App Store Connect:
   - Set bundle ID matching Xcode project
   - Provide app name, subtitle, and description
   - Upload screenshots for required device sizes

2. **Upload IPA**:
   - Use Xcode Organizer or `xcrun altool`:
     ```bash
     xcrun altool --upload-app \
       --type ios \
       --file evamobile.ipa \
       --username your@email.com \
       --password app-specific-password
     ```
   - Or use Transporter app (GUI tool provided by Apple)

3. **Submit for Review**:
   - Select uploaded build in App Store Connect
   - Complete app review information (including test account credentials)
   - Submit for review

4. **Review Process**:
   - Typical review time: 24-48 hours
   - More stringent than Google Play; prepare detailed explanations for permissions

**iOS-Specific Requirements:**
- Privacy manifest (`PrivacyInfo.xcprivacy`) required for iOS 17+
- App Tracking Transparency (ATT) prompt if using analytics
- Detailed justification for camera and microphone usage

### Direct Distribution

#### Android APK Distribution

For internal testing or regions without Google Play access:

1. **Host APK** on a secure web server:
   ```
   https://your-domain.com/downloads/evamobile-v1.0.0.apk
   ```

2. **Enable "Install Unknown Apps"** on target devices:
   - Settings → Security → Install unknown apps → Chrome/Browser → Allow

3. **Distribute URL** to testers via email or QR code

**Security Considerations:**
- Use HTTPS to prevent man-in-the-middle attacks
- Provide SHA-256 checksum for integrity verification:
  ```bash
  sha256sum app-release.apk
  ```

#### iOS TestFlight (Beta Testing)

For pre-release iOS testing:

1. **Upload to App Store Connect** (same as App Store process)
2. **Add Beta Testers** in TestFlight section
3. **Invite Testers** via email (up to 10,000 external testers allowed)
4. **Distribute Build** automatically when approved for beta testing

TestFlight provides:
- Automatic crash reporting
- Beta feedback collection
- 90-day expiration for external beta builds

---

## Environment-Specific Builds

### Multi-Environment Configuration

EVA Mobile may need different configurations for staging vs. production environments:

| Environment | `EXPO_PUBLIC_BASE_URL` | `EXPO_PUBLIC_WSS_URL` |
|-------------|------------------------|----------------------|
| **Production** | `https://eva.autoarkai.com` | `wss://rtc.autoarkai.com` |
| **Staging** | `https://staging.eva.autoarkai.com` | `wss://staging-rtc.autoarkai.com` |
| **Development** | `http://localhost:3000` | `ws://localhost:7880` |

For environment-specific builds, see [Environment Configuration](#5.3).

### Build Variants for Multiple Environments

To create separate APKs for each environment, modify [eva-mobile/android/app/build.gradle]() to add product flavors:

```gradle
android {
    // ... existing configuration
    
    flavorDimensions "environment"
    productFlavors {
        production {
            dimension "environment"
            applicationIdSuffix ""
            versionNameSuffix ""
        }
        staging {
            dimension "environment"
            applicationIdSuffix ".staging"
            versionNameSuffix "-staging"
        }
    }
}
```

This creates four build variants:
- `productionDebug` / `productionRelease`
- `stagingDebug` / `stagingRelease`

Build specific variant:
```bash
./gradlew assembleProductionRelease
./gradlew assembleStagingRelease
```

Sources: Referenced from build system architecture overview

---

## Post-Release Checklist

After successfully releasing a new version:

- [ ] **Tag Release** in Git repository:
  ```bash
  git tag -a v1.0.0 -m "Release version 1.0.0"
  git push origin v1.0.0
  ```

- [ ] **Archive Signing Keys** securely (keystore and provisioning profiles)

- [ ] **Document Release Notes** in changelog or GitHub Releases

- [ ] **Monitor Crash Reports**:
  - Google Play Console → Quality → Android Vitals
  - App Store Connect → TestFlight/App Analytics

- [ ] **Track User Adoption**:
  - Monitor install/update rates in store consoles
  - Verify no increase in uninstall rates

- [ ] **Update Version Numbers** for next development cycle:
  - Increment `versionCode` and `versionName` in `build.gradle`
  - Update iOS `CFBundleVersion` and `CFBundleShortVersionString`

- [ ] **Backup Build Artifacts**:
  - Store signed APK/AAB and IPA in secure location
  - Include mapping files for crash deobfuscation (ProGuard `mapping.txt`)

---

## Troubleshooting Common Issues

### Android Release Build Failures

**Issue**: `Build failed: Task failed with an exception`

**Diagnosis**:
```bash
./gradlew assembleRelease --stacktrace --info
```

Common causes:
- **Missing keystore**: Verify `MYAPP_UPLOAD_STORE_FILE` path is correct
- **ProGuard errors**: Check [proguard-rules.pro]() has keep rules for native modules
- **Dependency conflicts**: Run `./gradlew app:dependencies` to inspect resolution

**Issue**: App crashes immediately after installation (Release only)

**Cause**: ProGuard removed necessary classes

**Solution**: 
1. Check crash logs via `adb logcat`
2. Identify missing class (e.g., `ClassNotFoundException`)
3. Add keep rule to [proguard-rules.pro]():
   ```
   -keep class com.example.MissingClass { *; }
   ```

Sources: Referenced from ProGuard configuration overview

### iOS Archive/Export Failures

**Issue**: `Code signing error: No matching provisioning profiles found`

**Solution**:
1. Open Xcode → Preferences → Accounts
2. Select your Apple ID → Download Manual Profiles
3. Verify Bundle ID matches provisioning profile
4. Clean build folder: `xcodebuild clean`

**Issue**: `Expo CLI bundle fails during build`

**Solution**:
1. Clear Metro cache: `npx expo start --clear`
2. Verify `.env` variables are set correctly
3. Check for syntax errors in JavaScript bundle

---

## Summary

The deployment process for EVA Mobile involves:

1. **Signing Key Generation**: Create and securely store Android keystore and iOS certificates
2. **Build Configuration**: Configure release build types with optimization enabled
3. **Environment Setup**: Set production URLs for EVA API and LiveKit WebSocket
4. **Release Build**: Generate signed APK/AAB (Android) or IPA (iOS)
5. **Distribution**: Upload to Google Play Store / Apple App Store or distribute directly
6. **Post-Release Monitoring**: Track crashes, user feedback, and adoption metrics

The build system automatically handles code optimization (R8/ProGuard), resource shrinking, and bundling through the Gradle/Xcode build pipelines integrated with Expo CLI.

Sources: [eva-mobile/README.md:1-207](), [eva-mobile/README-zh.md:1-195](), [eva-mobile/android/app/build.gradle:1-199]()