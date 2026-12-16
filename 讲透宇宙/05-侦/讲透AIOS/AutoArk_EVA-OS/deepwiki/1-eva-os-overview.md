<!-- source: DeepWiki mcp.deepwiki.com · repo AutoArk/EVA-OS · page 1 EVA OS Overview · fetched 2026-11-16 -->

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

