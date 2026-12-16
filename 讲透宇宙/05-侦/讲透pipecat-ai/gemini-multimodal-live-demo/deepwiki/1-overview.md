<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/gemini-multimodal-live-demo · page 1 Overview · fetched 2026-11-25 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The Gemini Multimodal Live Demo is a starter kit demonstrating how to build interactive AI applications using the Pipecat Web SDK and Google's Gemini Multimodal Live API. This repository showcases a complete, functional chat application that supports multiple communication modalities, persistent storage, and different conversation modes.

For detailed information about the system's architecture, see [System Architecture](#2), and for implementation details of specific components, see [Server Components](#3) and [Client Application](#4).

## Purpose and Capabilities

This demo application provides a foundation for developers to build AI-powered chat applications with advanced multimodal capabilities:

- Process and respond to text, images, voice, camera video, and screen sharing
- Support both single-turn and multi-turn conversations
- Store conversation history persistently 
- Implement multiple communication protocols for different use cases

```mermaid
graph TB
    subgraph "Purpose"
        Demo["Demonstration of AI Chat Capabilities"]
        Starter["Starter Kit for Developers"]
        Reference["Reference Implementation"]
    end
    
    subgraph "Key Capabilities"
        MultiModal["Multimodal Input/Output<br/>(Text, Image, Voice, Video, Screen)"]
        CommProtocols["Multiple Communication Protocols<br/>(HTTP, WebSocket, WebRTC)"]
        Persistence["Persistent Conversation History"]
    end
    
    Demo --> MultiModal
    Starter --> CommProtocols
    Reference --> Persistence
```

Sources: [README.md:1-13]()

## Communication Modes

The application implements three distinct communication modes, each with different characteristics and use cases:

1. **HTTP Text and Image Chat** - Single-turn conversations for simple text and image interactions
2. **Ephemeral WebSocket Voice Mode** - For prototyping voice interfaces
3. **WebRTC Voice, Camera, and Screenshare** - Production-ready multi-turn conversations with full multimedia support

```mermaid
graph LR
    subgraph "Client" 
        RTVIClient["RTVIClient"]
    end

    subgraph "Server"
        subgraph "Communication Modes"
            HTTP["HTTP Pipeline<br/>bot_pipeline.py"]
            WebSocket["WebSocket Pipeline"]
            WebRTC["WebRTC Pipeline<br/>bot_pipeline.py"]
        end
        
        DB[(SQLite<br/>sesame.db)]
    end
    
    subgraph "External Services"
        Gemini["Gemini Multimodal<br/>Live API"]
        Daily["Daily WebRTC API"]
    end
    
    RTVIClient -->|"/action<br/>Single-turn"| HTTP
    RTVIClient -->|"Ephemeral Voice<br/>Prototyping"| WebSocket
    RTVIClient -->|"/connect<br/>Multi-turn"| WebRTC
    
    HTTP --> Gemini
    WebSocket --> Gemini
    WebRTC --> Gemini
    WebRTC --> Daily
    
    HTTP <--> DB
    WebRTC <--> DB
```

Sources: [README.md:9-16](), [README.md:79-102]()

## System Architecture Overview

The application follows a client-server architecture with a React-based frontend and a FastAPI-based backend:

```mermaid
graph TB
    subgraph "Client Components"
        ClientPage["ClientPage.tsx<br/>Creates RTVIClient"]
        ChatControls["ChatControls.tsx<br/>User Input Handling"]
        ChatMessages["ChatMessages.tsx<br/>Display Messages"]
        LiveMessages["LiveMessages.tsx<br/>Real-time Responses"]
    end
    
    subgraph "Server Components"
        API["API Endpoints<br/>bots.py"]
        HTTPBot["HTTP Bot Pipeline<br/>http/bot_pipeline.py"]
        WebRTCBot["WebRTC Bot Pipeline<br/>webrtc/bot_pipeline.py"]
        PersistentContext["Persistent Context<br/>persistent_context.py"]
        Config["Configuration<br/>config.py"]
    end
    
    subgraph "Storage"
        SQLite[(SQLite Database<br/>sesame.db)]
    end
    
    subgraph "External Services"
        GeminiAPI["Gemini API"]
        DailyAPI["Daily WebRTC API"]
    end
    
    ClientPage --> ChatControls
    ClientPage --> ChatMessages
    ClientPage --> LiveMessages
    
    ChatControls -->|"client.action()"| API
    ChatControls -->|"client.connect()"| API
    
    API -->|"/action"| HTTPBot
    API -->|"/connect"| WebRTCBot
    
    HTTPBot --> PersistentContext
    WebRTCBot --> PersistentContext
    PersistentContext --> SQLite
    
    HTTPBot --> GeminiAPI
    WebRTCBot --> GeminiAPI
    WebRTCBot --> DailyAPI
    
    HTTPBot --> Config
    WebRTCBot --> Config
```

Sources: [README.md:75-102](), [README.md:104-117]()

## Data Flow

The application uses the RTVI (Real-Time Voice Interface) protocol for standardized communication between client and server:

```mermaid
sequenceDiagram
    participant Client as RTVIClient
    participant Server as API Endpoints
    participant HTTPBot as HTTP Pipeline
    participant WebRTCBot as WebRTC Pipeline 
    participant Gemini as Gemini API
    participant DB as SQLite (sesame.db)
    
    Note over Client, Server: HTTP Text & Image Mode
    
    Client->>Server: POST /api/bot/action with RTVI payload
    Server->>HTTPBot: Process RTVI action
    HTTPBot->>Gemini: Send prompt to Gemini API
    Gemini-->>HTTPBot: Return response
    HTTPBot->>DB: Store conversation
    HTTPBot-->>Server: Return RTVI events
    Server-->>Client: Return response to client
    
    Note over Client, Server: WebRTC Mode
    
    Client->>Server: POST /connect
    Server->>WebRTCBot: Launch bot process
    WebRTCBot->>Client: Establish WebRTC connection
    loop Conversation
        Client->>WebRTCBot: Stream audio/video
        WebRTCBot->>Gemini: Process multimedia
        Gemini-->>WebRTCBot: Generate response
        WebRTCBot->>DB: Store conversation
        WebRTCBot-->>Client: Stream response
    end
```

Sources: [README.md:118-165]()

## Key Components and Files

| Component | Description | Key Files |
|-----------|-------------|-----------|
| Server API | FastAPI endpoints for client communication | [webapp/api/bots.py]() |
| HTTP Pipeline | Single-turn text and image chat | [bots/http/bot_pipeline.py]() |
| WebRTC Pipeline | Multi-turn voice and video chat | [bots/webrtc/bot_pipeline.py](), [bots/webrtc/bot.py]() |
| Persistence Layer | Conversation storage and retrieval | [bots/persistent_context.py](), [common/models.py]() |
| Configuration | System configuration and prompts | [common/config.py]() |
| Client Interface | React-based user interface | [client/src/components/ClientPage.tsx](), [client/src/components/ChatControls.tsx]() |

Sources: [README.md:75-117]()

## Technologies Used

- **Server-side**: Python, FastAPI, SQLAlchemy, SQLite, Pipecat SDK
- **Client-side**: TypeScript, React, Pipecat Web SDK
- **External Services**: Google Gemini Multimodal Live API, Daily WebRTC API

## Getting Started

For instructions on setting up and running the application, refer to [Environment Setup](#5) and [Getting Started](#6).

Sources: [README.md:18-74]()

---

