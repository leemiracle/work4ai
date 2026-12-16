<!-- source: DeepWiki mcp.deepwiki.com · repo AutoArk/EVA-OS · page 3 EVA Mobile Client · fetched 2026-11-16 -->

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

