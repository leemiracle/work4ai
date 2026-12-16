# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a high-level overview of the Gemini Multimodal Live Demo architecture, detailing the core components and their interactions. It covers the server-side and client-side architecture, communication patterns, and data flow. For details about specific communication modes, see [Communication Modes](#2.2). For server-side component details, see [Server Components](#3).

## Core Architecture

The Gemini Multimodal Live Demo is built as a client-server application that leverages the Pipecat SDK and Gemini Multimodal Live API to provide an interactive AI chat experience through multiple communication modes.

```mermaid
graph TB
    subgraph "Client Application"
        ReactUI["React UI Components"]
        RTVIClient["RTVIClient"]
    end
    
    subgraph "Server Application"
        FastAPI["FastAPI Server"]
        subgraph "Pipelines"
            HTTPPipeline["HTTP Bot Pipeline"]
            WebRTCPipeline["WebRTC Bot Pipeline"]
        end
        PersistentContext["Persistent Context"]
        SesameDB[(sesame.db)]
    end
    
    subgraph "External Services"
        GeminiAPI["Gemini Multimodal Live API"]
        DailyAPI["Daily WebRTC API"]
    end
    
    ReactUI <--> RTVIClient
    RTVIClient <-->|"/api/bot/action"| FastAPI
    RTVIClient <-->|"/api/bot/connect"| FastAPI
    
    FastAPI --> HTTPPipeline
    FastAPI --> WebRTCPipeline
    
    HTTPPipeline <--> GeminiAPI
    WebRTCPipeline <--> GeminiAPI
    WebRTCPipeline <--> DailyAPI
    
    HTTPPipeline <--> PersistentContext
    WebRTCPipeline <--> PersistentContext
    PersistentContext <--> SesameDB
```

Sources:
- [README.md:75-103]()
- [server/common/config.py]()
- [server/webapp/api/bots.py]()

## Key Components

### Server Components

The server is a FastAPI application that orchestrates the various pipelines and manages the persistent storage of conversations.

| Component | Description | Implementation |
|-----------|-------------|----------------|
| API Endpoints | Handles client requests for actions and connections | `webapp/api/bots.py` |
| HTTP Pipeline | Processes text and image chat in single-turn conversations | `bots/http/bot_pipeline.py` |
| WebRTC Pipeline | Processes voice, camera, and screenshare in multi-turn conversations | `bots/webrtc/bot_pipeline.py` |
| Persistent Context | Manages conversation storage and retrieval | `bots/persistent_context.py` |
| Database Models | Defines the schema for conversation storage | `common/models.py` |
| Configuration | Stores system instructions and parameters | `common/config.py` |

Sources:
- [README.md:87-102]()
- [server/bots/http/bot_pipeline.py]()
- [server/bots/webrtc/bot_pipeline.py]()
- [server/bots/persistent_context.py]()
- [server/common/models.py]()
- [server/common/config.py]()

### Client Components

The client is a React application that interfaces with the server through the Pipecat SDK's RTVIClient.

| Component | Description | Implementation |
|-----------|-------------|----------------|
| RTVIClient | Core client for communicating with the server | `client/src/components/ClientPage.tsx` |
| Chat Controls | Handles sending messages and switching modes | `client/src/components/ChatControls.tsx` |
| Chat Messages | Displays text messages in the conversation | `client/src/components/ChatMessages.tsx` |
| Live Messages | Manages real-time message display | `client/src/components/LiveMessages.tsx` |

Sources:
- [README.md:104-117]()
- [client/src/components/ClientPage.tsx]()
- [client/src/components/ChatControls.tsx]()
- [client/src/components/ChatMessages.tsx]()
- [client/src/components/LiveMessages.tsx]()

## Communication Flow

The system provides two main communication patterns: HTTP-based single-turn conversations and WebRTC-based multi-turn conversations.

### HTTP Communication Flow

```mermaid
sequenceDiagram
    participant Client as "RTVIClient"
    participant API as "FastAPI (/api/bot/action)"
    participant Pipeline as "bot_pipeline.py (HTTP)"
    participant Gemini as "Gemini API"
    participant DB as "sesame.db"
    
    Client->>API: POST with RTVI action
    API->>Pipeline: Process action
    Pipeline->>Gemini: Send request
    Gemini-->>Pipeline: Return response
    Pipeline->>DB: Store conversation
    Pipeline-->>API: Return RTVI events
    API-->>Client: Return response
```

Sources:
- [README.md:118-155]()
- [server/webapp/api/bots.py]()
- [server/bots/http/bot_pipeline.py]()

### WebRTC Communication Flow

```mermaid
sequenceDiagram
    participant Client as "RTVIClient"
    participant API as "FastAPI (/api/bot/connect)"
    participant Bot as "bot.py (bot_launch)"
    participant Pipeline as "bot_pipeline.py (WebRTC)"
    participant Gemini as "Gemini API"
    participant Daily as "Daily API"
    participant DB as "sesame.db"
    
    Client->>API: POST to connect
    API->>Bot: Launch bot process
    Bot->>Pipeline: Initialize pipeline
    Pipeline->>Daily: Create WebRTC session
    Daily-->>Pipeline: Session details
    Pipeline-->>Client: Connect to WebRTC session
    
    loop Continuous Interaction
        Client->>Pipeline: Stream media
        Pipeline->>Gemini: Process media
        Gemini-->>Pipeline: Generate response
        Pipeline->>DB: Store conversation
        Pipeline-->>Client: Stream response
    end
```

Sources:
- [README.md:157-166]()
- [server/webapp/api/bots.py]()
- [server/bots/webrtc/bot.py]()
- [server/bots/webrtc/bot_pipeline.py]()

## Data Storage Architecture

The application uses a SQLite database (`sesame.db`) to store conversation history for both HTTP and WebRTC modes.

```mermaid
erDiagram
    Conversation {
        string id PK
        string name
        timestamp created_at
        timestamp updated_at
    }
    
    Message {
        string id PK
        string conversation_id FK
        string role
        text content
        timestamp created_at
    }
    
    Conversation ||--o{ Message : contains
```

Sources:
- [README.md:81-86]()
- [server/common/models.py]()
- [server/bots/persistent_context.py]()

## Code Organization

The codebase is organized into distinct directories that reflect the system architecture:

```mermaid
graph TD
    Root["gemini-multimodal-live-demo"]
    
    Root --> Server["server/"]
    Root --> Client["client/"]
    
    Server --> Common["common/"]
    Server --> Bots["bots/"]
    Server --> WebApp["webapp/"]
    
    Bots --> HTTP["http/"]
    Bots --> WebRTC["webrtc/"]
    Bots --> PersistContext["persistent_context.py"]
    
    WebApp --> API["api/"]
    
    HTTP --> HTTPPipeline["bot_pipeline.py"]
    WebRTC --> WebRTCPipeline["bot_pipeline.py"]
    WebRTC --> WebRTCBot["bot.py"]
    
    Common --> Config["config.py"]
    Common --> Models["models.py"]
    
    API --> BotsAPI["bots.py"]
```

Sources:
- [README.md:75-166]()

## System Component Interactions

This diagram provides a detailed view of how the main system components interact with each other and with external services:

```mermaid
flowchart LR
    subgraph "Client Components"
        ClientPage["ClientPage.tsx\n(RTVIClient)"]
        ChatControls["ChatControls.tsx\n(action/connect)"]
        ChatMessages["ChatMessages.tsx\n(display)"]
        LiveMessages["LiveMessages.tsx\n(real-time)"]
    end
    
    subgraph "Server API"
        BotsAPI["bots.py\n(/action, /connect)"]
    end
    
    subgraph "Server Pipelines"
        HTTPPipeline["http/bot_pipeline.py"]
        WebRTCPipeline["webrtc/bot_pipeline.py"]
        BotLaunch["webrtc/bot.py\n(bot_launch)"]
    end
    
    subgraph "Persistence"
        PersistentContext["persistent_context.py"]
        Models["models.py"]
        SesameDB[(sesame.db)]
    end
    
    subgraph "External APIs"
        GeminiAPI["Gemini Multimodal Live API"]
        DailyAPI["Daily WebRTC API"]
    end
    
    ClientPage --> ChatControls
    ClientPage --> ChatMessages
    ClientPage --> LiveMessages
    
    ChatControls -->|"action()"| BotsAPI
    ChatControls -->|"connect()"| BotsAPI
    
    BotsAPI -->|"HTTP requests"| HTTPPipeline
    BotsAPI -->|"WebRTC"| BotLaunch
    BotLaunch --> WebRTCPipeline
    
    HTTPPipeline --> PersistentContext
    WebRTCPipeline --> PersistentContext
    
    PersistentContext --> Models
    Models --> SesameDB
    
    HTTPPipeline --> GeminiAPI
    WebRTCPipeline --> GeminiAPI
    WebRTCPipeline --> DailyAPI
```

Sources:
- [README.md:87-166]()
- [server/webapp/api/bots.py]()
- [server/bots/http/bot_pipeline.py]()
- [server/bots/webrtc/bot_pipeline.py]()
- [server/bots/webrtc/bot.py]()
- [server/bots/persistent_context.py]()
- [server/common/models.py]()
- [client/src/components/ClientPage.tsx]()
- [client/src/components/ChatControls.tsx]()
- [client/src/components/ChatMessages.tsx]()
- [client/src/components/LiveMessages.tsx]()

## System Configuration

The system is configured through various files:

1. Server configuration in `server/common/config.py` - Contains system instructions and parameters
2. Environment variables:
   - `.env` in the server directory for API keys
   - `.env.local` in the client directory for server URL configuration

Sources:
- [README.md:18-71]()
- [README.md:75-80]()
- [server/common/config.py]()

## Summary

The Gemini Multimodal Live Demo provides a flexible architecture for building chat applications with multiple communication modes. The system leverages Pipecat SDK and Gemini Multimodal Live API to process various input types (text, image, audio, video) and maintain conversation history across sessions. The separation of HTTP and WebRTC pipelines provides options for both simple single-turn interactions and complex multi-turn conversations with voice and video capabilities.

---

# Page: Client-Server Communication

# Client-Server Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client/env.example](client/env.example)

</details>



This document details the communication patterns and protocols between client and server components in the Gemini Multimodal Live Demo. Understanding these communication mechanisms is essential for developers working with the system. For specific information about different communication modes (HTTP, WebSocket, WebRTC), see [Communication Modes](#2.2).

## Overview of Communication Architecture

The Gemini Multimodal Live Demo uses a client-server architecture with multiple communication pathways. At its core, the system leverages the RTVI (Real-Time Voice Interface) framework from Pipecat SDK to standardize data exchange between components.

```mermaid
flowchart TD
    subgraph "Client Browser"
        ReactUI["React UI Components"]
        RTVIClient["RTVIClient"]
    end
    
    subgraph "Server Components"
        API["FastAPI Endpoints"]
        HTTP_Pipeline["HTTP Pipeline (bot_pipeline.py)"]
        WebRTC_Pipeline["WebRTC Pipeline (bot_pipeline.py)"]
        PersistentContext["Persistent Context"]
    end
    
    subgraph "External Services"
        Gemini["Gemini Multimodal Live API"]
        Daily["Daily WebRTC Service"]
    end
    
    ReactUI <--> RTVIClient
    
    RTVIClient -->|"HTTP POST /action"| API
    RTVIClient -->|"HTTP POST /connect"| API
    
    API -->|"Single-turn chat"| HTTP_Pipeline
    API -->|"Bot launch"| WebRTC_Pipeline
    
    HTTP_Pipeline <--> PersistentContext
    WebRTC_Pipeline <--> PersistentContext
    
    HTTP_Pipeline <--> Gemini
    WebRTC_Pipeline <--> Gemini
    WebRTC_Pipeline <--> Daily
    
    API -->|"RTVI Events"| RTVIClient
    WebRTC_Pipeline -->|"WebRTC Media Stream"| RTVIClient
```

Diagram: Client-Server Communication Architecture

Sources: [README.md:75-166](), [server/webapp/api/bots.py]()

## RTVI Communication Framework

The foundation of all client-server communication in this system is the RTVI (Real-Time Voice Interface) framework provided by the Pipecat SDK. RTVI serves as a standardized data structure for exchanging actions and events between client and server.

### Key RTVI Concepts

| Concept | Description | Used In |
|---------|-------------|---------|
| Actions | Commands sent from client to server | User messages, mode switching |
| Events  | Responses or notifications sent from server to client | Bot responses, status updates |
| Conversation ID | Unique identifier for a conversation session | Tracking conversation context |

Sources: [README.md:118-155]()

## HTTP Communication Path

The HTTP communication path is primarily used for text and image chat in single-turn conversations.

```mermaid
sequenceDiagram
    participant Client as "RTVIClient"
    participant Server as "FastAPI Server"
    participant HTTP_Bot as "HTTP Bot Pipeline"
    participant DB as "Persistent Context (SQLite)"
    participant Gemini as "Gemini API"
    
    Client->>+Server: POST /api/bot/action
    Note over Client,Server: RTVI action payload
    Server->>+HTTP_Bot: Process RTVI action
    HTTP_Bot->>+DB: Get conversation history
    DB-->>-HTTP_Bot: Return history
    HTTP_Bot->>+Gemini: Send context + prompt
    Gemini-->>-HTTP_Bot: Return response
    HTTP_Bot->>DB: Store conversation update
    HTTP_Bot-->>-Server: Return RTVI events
    Server-->>-Client: HTTP Response with RTVI events
```

Diagram: HTTP Single-Turn Conversation Flow

### Action Endpoint

The `/action` endpoint receives RTVI actions from the client and processes them through the HTTP bot pipeline.

- **Endpoint**: POST `/api/bot/action`
- **Implemented in**: [server/webapp/api/bots.py]()
- **Pipeline implementation**: [server/bots/http/bot_pipeline.py]()

### RTVI Action Format

The client sends structured RTVI actions to the server when a user sends a message:

```
{
  "conversation_id": "<UUID>",
  "actions": [
    {
      "label": "rtvi-ai",
      "type": "action",
      "data": {
        "service": "llm",
        "action": "append_to_messages",
        "arguments": [
          {
            "name": "messages",
            "value": [
              {
                "role": "user",
                "content": [
                  {
                    "type": "text",
                    "text": "User message here"
                  }
                ]
              }
            ]
          }
        ]
      },
      "id": "<action-id>"
    }
  ]
}
```

Sources: [README.md:118-155](), [server/webapp/api/bots.py]()

## WebRTC Communication Path

The WebRTC communication path is used for real-time voice, camera, and screenshare interactions in multi-turn conversations.

```mermaid
sequenceDiagram
    participant Client as "RTVIClient"
    participant Server as "FastAPI Server"
    participant BotLaunch as "bot_launch() Function"
    participant WebRTC_Bot as "WebRTC Bot Pipeline"
    participant DB as "Persistent Context (SQLite)"
    participant Daily as "Daily WebRTC Service"
    participant Gemini as "Gemini API"
    
    Client->>+Server: POST /connect
    Note over Client,Server: Connection request with conversation ID
    Server->>+BotLaunch: Start bot process
    BotLaunch->>+WebRTC_Bot: Initialize pipeline
    WebRTC_Bot->>+DB: Get conversation history
    DB-->>-WebRTC_Bot: Return history
    WebRTC_Bot->>+Daily: Setup WebRTC room
    Daily-->>-WebRTC_Bot: Room token
    WebRTC_Bot-->>-BotLaunch: Pipeline ready
    BotLaunch-->>-Server: Connection details
    Server-->>-Client: Return connection token
    
    Note over Client,WebRTC_Bot: WebRTC Connection Established
    
    loop Media Streaming
        Client->>WebRTC_Bot: Stream audio/video/screen
        WebRTC_Bot->>Gemini: Process media stream
        Gemini-->>WebRTC_Bot: Generate response
        WebRTC_Bot->>DB: Update conversation
        WebRTC_Bot-->>Client: Stream response
    end
```

Diagram: WebRTC Multi-Turn Conversation Flow

### Connect Endpoint

The `/connect` endpoint initiates a WebRTC session and launches a bot process.

- **Endpoint**: POST `/connect`
- **Implemented in**: [server/webapp/api/bots.py]()
- **Bot launch function**: [server/bots/webrtc/bot.py]() `bot_launch()`
- **Pipeline implementation**: [server/bots/webrtc/bot_pipeline.py]()

Sources: [README.md:158-166](), [server/webapp/api/bots.py](), [server/bots/webrtc/bot.py]()

## Client Implementation

The client-side communication is handled through the RTVIClient interface from the Pipecat SDK.

```mermaid
flowchart TD
    subgraph "React Client Structure"
        ClientPage["ClientPage.tsx"]
        ChatControls["ChatControls.tsx"]
        ChatMessages["ChatMessages.tsx"]
        LiveMessages["LiveMessages.tsx"]
        BotReadyAudio["BotReadyAudio.tsx"]
    end
    
    ClientPage -->|"Creates"| RTVIClient["RTVIClient"]
    
    ChatControls -->|"client.action()"| HTTP_Path["HTTP Path"]
    ChatControls -->|"client.connect()"| WebRTC_Path["WebRTC Path"]
    
    RTVIClient -->|"Emits events"| useRTVIClientEvent["useRTVIClientEvent hook"]
    
    useRTVIClientEvent --> ChatMessages
    useRTVIClientEvent --> LiveMessages
    useRTVIClientEvent --> BotReadyAudio
    useRTVIClientEvent --> ChatControls
```

Diagram: Client-Side Communication Structure

### RTVIClient Initialization

The RTVIClient is initialized in ClientPage.tsx with the server URL from environment variables:

- **Server URL configuration**: [client/env.example]()
- **Client initialization**: [client/src/components/ClientPage.tsx]()

### Client-Side Action Methods

The client exposes two primary methods for communication with the server:

1. `client.action()`: Used for sending HTTP-based RTVI actions (text/image chat)
   - Called from `sendTextMessage()` in [client/src/components/ChatControls.tsx]()

2. `client.connect()`: Used for establishing WebRTC connections (voice/video chat)
   - Called from `handleSwitchToVoiceMode()` in [client/src/components/ChatControls.tsx]()

### Event Handling

Client-side event handling is managed through the `useRTVIClientEvent` hook, which sets up event listeners for various RTVI events sent from the server:

- Used in [client/src/components/BotReadyAudio.tsx]()
- Used in [client/src/components/ChatControls.tsx]()
- Used in [client/src/components/ChatMessages.tsx]()
- Used in [client/src/components/LiveMessages.tsx]()

Sources: [README.md:104-117]()

## Connection Configuration

The client connects to the server using a URL specified in the environment configuration:

- Default server URL: `http://127.0.0.1:7860/api`
- Configuration file: [client/env.example]()

During initialization, the client uses this URL to establish communication with the server's API endpoints.

Sources: [client/env.example](), [README.md:42-61]()

---

# Page: Communication Modes

# Communication Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document explains the three distinct communication modes implemented in the Gemini Multimodal Live Demo: HTTP, WebSocket, and WebRTC. Each mode serves a specific purpose and offers different capabilities for interacting with the Gemini Multimodal Live API. This page covers the technical details, implementation differences, and appropriate use cases for each mode.

For information about the overall client-server communication patterns, see [Client-Server Communication](#2.1).

## Overview of Communication Modes

The demo implements three communication modes, each optimized for different interaction patterns:

```mermaid
graph TB
    Client["Client Browser"]
    
    subgraph "Communication Modes"
        HTTPMode["HTTP Mode<br>Text & Image Chat"]
        WebSocketMode["WebSocket Mode<br>Ephemeral Voice"]
        WebRTCMode["WebRTC Mode<br>Voice, Camera & Screenshare"]
    end
    
    subgraph "Server Components"
        HTTPPipeline["HTTP Pipeline<br>bot_http/bot_pipeline.py"]
        WebRTCPipeline["WebRTC Pipeline<br>bot_webrtc/bot_pipeline.py"]
        PersistentContext["Persistent Context"]
    end
    
    ExternalAPI["Gemini Multimodal Live API"]
    DailyAPI["Daily WebRTC Service"]
    SesameDB[(SQLite Database<br>sesame.db)]
    
    Client --> HTTPMode
    Client --> WebSocketMode
    Client --> WebRTCMode
    
    HTTPMode --> HTTPPipeline
    WebSocketMode -.-> WebRTCPipeline
    WebRTCMode --> WebRTCPipeline
    
    HTTPPipeline --> ExternalAPI
    WebRTCPipeline --> ExternalAPI
    WebRTCPipeline --> DailyAPI
    
    HTTPPipeline --> PersistentContext
    WebRTCPipeline --> PersistentContext
    PersistentContext --> SesameDB
```

Sources: [README.md:9-12](), [README.md:100-102]()

## HTTP Mode: Text and Image Chat

The HTTP mode provides a stateless, request-response pattern for text and image interactions. It's implemented as a single-turn conversation model where each interaction requires a complete HTTP request.

### Key Characteristics

- **Interaction Type**: Text and image chat
- **Conversation Model**: Single-turn (stateless)
- **Persistence**: Conversations stored in SQLite database
- **Implementation**: HTTP Pipeline in `bots/http/bot_pipeline.py`

### HTTP Mode Flow

```mermaid
sequenceDiagram
    participant Client as "React Client"
    participant Server as "FastAPI Server<br>/api/bot/action"
    participant Pipeline as "HTTP Bot Pipeline"
    participant DB as "SQLite DB<br>(sesame.db)"
    participant Gemini as "Gemini API"
    
    Client->>+Server: POST /api/bot/action (RTVI action payload)
    Server->>+Pipeline: Execute bot_pipeline
    Pipeline->>DB: Load conversation context
    Pipeline->>+Gemini: Submit request with context
    Gemini-->>-Pipeline: Return multimodal response
    Pipeline->>DB: Store conversation update
    Pipeline-->>-Server: Generate RTVI events
    Server-->>-Client: Return RTVI events
```

### Implementation Details

The HTTP mode is triggered by a POST request to the `/api/bot/action` endpoint, which accepts an RTVI action payload. The server processes this through the HTTP pipeline and returns RTVI events containing the response.

Sources: [README.md:118-155](), [server/webapp/api/bots.py]()

## WebSocket Mode: Ephemeral Voice

The WebSocket mode provides a lightweight, ephemeral voice chat capability primarily intended for prototyping. WebSockets offer a simpler implementation compared to WebRTC but with higher latency.

### Key Characteristics

- **Interaction Type**: Voice only
- **Conversation Model**: Ephemeral (not persistently stored)
- **Use Case**: Prototyping and development
- **Persistence**: Not saved to database

### When to Use WebSocket Mode

WebSocket mode is ideal for:
- Development and prototyping
- Server-to-server communication
- Environments where WebRTC is not supported
- Situations where lower audio quality is acceptable

Sources: [README.md:14-16]()

## WebRTC Mode: Full Multimodal Experience

The WebRTC mode offers the richest interactive experience, supporting voice, camera, and screen sharing in a continuous, multi-turn conversation model.

### Key Characteristics

- **Interaction Type**: Voice, camera, and screen sharing
- **Conversation Model**: Multi-turn (continuous session)
- **Persistence**: Conversations stored in SQLite database
- **Implementation**: WebRTC Pipeline in `bots/webrtc/bot_pipeline.py`
- **External Service**: Uses Daily.co for WebRTC functionality

### WebRTC Mode Flow

```mermaid
sequenceDiagram
    participant Client as "React Client"
    participant Server as "FastAPI Server<br>/api/bot/connect"
    participant Bot as "bot_launch() Process"
    participant Pipeline as "WebRTC Bot Pipeline"
    participant Daily as "Daily WebRTC Service"
    participant DB as "SQLite DB<br>(sesame.db)"
    participant Gemini as "Gemini API"
    
    Client->>+Server: POST /connect
    Server->>+Bot: Launch bot process
    Bot->>+Pipeline: Initialize pipeline
    Bot->>Daily: Create/join session
    Server-->>-Client: Return connection info
    Client->>Daily: Join WebRTC session
    
    loop Continuous Interaction
        Client->>Daily: Stream media (audio/video/screen)
        Daily->>Pipeline: Forward media streams
        Pipeline->>Gemini: Process with Gemini API
        Gemini-->>Pipeline: Generate responses
        Pipeline->>DB: Store conversation
        Pipeline->>Daily: Send response
        Daily->>Client: Stream response
    end
```

### Implementation Details

The WebRTC mode is initiated through the `/connect` endpoint. The server launches a dedicated bot process that establishes a WebRTC session using Daily.co's service. The client and bot communicate through this shared WebRTC session, enabling real-time, low-latency audio and video transmission.

Sources: [README.md:158-165](), [server/webapp/api/bots.py](), [server/bots/webrtc/bot.py]()

## Mode Comparison

| Feature | HTTP Mode | WebSocket Mode | WebRTC Mode |
|---------|-----------|---------------|-------------|
| **Media Types** | Text, Images | Voice only | Voice, Camera, Screen |
| **Interaction Pattern** | Request-Response | Semi-connected | Fully connected |
| **Persistence** | Yes (SQLite) | No | Yes (SQLite) |
| **Latency** | Higher | Medium | Lowest |
| **Use Case** | Text/image chat | Prototyping | Production voice/video |
| **Implementation** | `bots/http/bot_pipeline.py` | N/A | `bots/webrtc/bot_pipeline.py` |
| **External Dependencies** | None | None | Daily.co API |
| **Client Method** | `client.action()` | N/A | `client.connect()` |

Sources: [README.md:9-16](), [README.md:107-110]()

## Technical Implementation

The client initiates different modes using specific methods:

- **HTTP Mode**: Triggered by `client.action()` in `client/src/components/ChatControls.tsx`
- **WebRTC Mode**: Triggered by `client.connect()` in `client/src/components/ChatControls.tsx`

Each mode utilizes distinct server endpoints:

- **HTTP Mode**: `/api/bot/action` endpoint defined in `webapp/api/bots.py`
- **WebRTC Mode**: `/api/bot/connect` endpoint defined in `webapp/api/bots.py`

The pipelines for both HTTP and WebRTC modes are designed to be compatible with each other, both implemented as Pipecat pipelines using Gemini models.

Sources: [README.md:92-102](), [README.md:107-110]()

## RTVI Event Handling

All modes use Pipecat's RTVI (Real-Time Voice Interface) standard for structuring actions and events between client and server. RTVI event handlers are set up in the client using the `useRTVIClientEvent` hook in various components.

```mermaid
graph LR
    Client["RTVIClient"]
    
    subgraph "Client Components"
        BotReady["BotReadyAudio.tsx"]
        ChatControls["ChatControls.tsx"]
        ChatMessages["ChatMessages.tsx"]
        LiveMessages["LiveMessages.tsx"]
    end
    
    subgraph "Server Endpoints"
        ActionEndpoint["/api/bot/action"]
        ConnectEndpoint["/api/bot/connect"]
    end
    
    Client -- "action()" --> ActionEndpoint
    Client -- "connect()" --> ConnectEndpoint
    
    Client -- "useRTVIClientEvent" --> BotReady
    Client -- "useRTVIClientEvent" --> ChatControls
    Client -- "useRTVIClientEvent" --> ChatMessages
    Client -- "useRTVIClientEvent" --> LiveMessages
```

Sources: [README.md:111-117]()

## When to Use Each Mode

- **HTTP Mode**: Best for simple text and image interactions where a request-response pattern is sufficient. Good for applications where WebRTC complexity is not required.

- **WebSocket Mode**: Ideal for prototyping voice interactions or for server-to-server communication. Simpler to implement than WebRTC but with higher latency.

- **WebRTC Mode**: Recommended for production applications requiring real-time audio/video. Provides the lowest latency and highest quality for multimedia interactions. Essential for applications featuring voice, camera, or screen sharing capabilities.

Sources: [README.md:14-16]()

---

# Page: Server Components

# Server Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [server/webapp/requirements.txt](server/webapp/requirements.txt)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the server-side components in the Gemini Multimodal Live Demo. It covers the FastAPI server architecture, bot pipelines for different communication modes, persistent context system, and how these components interact to deliver multimodal AI experiences.

For details about how these components communicate with the client application, see [Client-Server Communication](#2.1). For information about the different communication protocols used, see [Communication Modes](#2.2).

## FastAPI Server Architecture

The server is built on FastAPI, providing a high-performance asynchronous API framework for handling both HTTP request/response patterns and WebRTC real-time communication.

```mermaid
graph TD
    subgraph "FastAPI_Server"["FastAPI Server"]
        API["API Endpoints (/action, /connect)"]
        
        subgraph "Bot_Components"["Bot Components"]
            HTTP_Bot["HTTP Bot Pipeline"]
            WebRTC_Bot["WebRTC Bot Pipeline"]
            BotLaunch["bot_launch() Function"]
        end
        
        PersistentContext["Persistent Context"]
        Config["Configuration"]
    end
    
    Database[("SQLite Database (sesame.db)")]
    Gemini["Gemini Multimodal API"]
    Daily["Daily WebRTC Service"]
    
    API --> HTTP_Bot
    API --> BotLaunch
    BotLaunch --> WebRTC_Bot
    
    HTTP_Bot --> PersistentContext
    WebRTC_Bot --> PersistentContext
    PersistentContext --> Database
    
    HTTP_Bot --> Gemini
    WebRTC_Bot --> Gemini
    WebRTC_Bot --> Daily
    
    Config -.-> HTTP_Bot
    Config -.-> WebRTC_Bot
```

Sources:
- [README.md:87-96]()
- [server/webapp/requirements.txt:1-11]()

## Key Server Components

### Bot Pipelines

The server implements two primary bot pipelines, both built with the Pipecat SDK:

1. **HTTP Bot Pipeline**: Processes text and image chat via HTTP
2. **WebRTC Bot Pipeline**: Handles real-time voice, camera, and screenshare communication

```mermaid
graph LR
    subgraph "HTTP_Pipeline"["HTTP Bot Pipeline (bots/http/bot_pipeline.py)"]
        HTTP_Input["Input Handling"]
        HTTP_Process["Gemini Processing"]
        HTTP_Output["Output Formatting"]
    end
    
    subgraph "WebRTC_Pipeline"["WebRTC Bot Pipeline (bots/webrtc/bot_pipeline.py)"]
        WebRTC_Input["Media Streams Input"]
        WebRTC_Process["Real-time Gemini Processing"]
        WebRTC_Output["Media Output & Events"]
    end
    
    HTTP_Input --> HTTP_Process --> HTTP_Output
    WebRTC_Input --> WebRTC_Process --> WebRTC_Output
    
    PersistentContext["Persistent Context (bots/persistent_context.py)"]
    
    HTTP_Output --> PersistentContext
    WebRTC_Output --> PersistentContext
```

Sources:
- [README.md:98-102]()

### API Endpoints

The server exposes two main API endpoints in `webapp/api/bots.py`:

| Endpoint | Method | Purpose | Implementation |
|----------|--------|---------|----------------|
| `/action` | POST | Process HTTP chat messages (text/image) | Invokes HTTP bot pipeline |
| `/connect` | POST | Establish WebRTC connections for voice/video | Launches WebRTC bot via `bot_launch()` |

```mermaid
graph TD
    Client["Client Application"]
    
    subgraph "API_Endpoints"["API Endpoints (webapp/api/bots.py)"]
        Action["/action Endpoint"]
        Connect["/connect Endpoint"]
    end
    
    Action --> HTTP_Bot["HTTP Bot Pipeline (bot_pipeline.py)"]
    Connect --> BotLaunch["bot_launch() Function (bot.py)"]
    BotLaunch --> WebRTC_Bot["WebRTC Bot Pipeline (bot_pipeline.py)"]
    
    Client -->|"POST /action"| Action
    Client -->|"POST /connect"| Connect
    
    HTTP_Bot -->|"RTVI Events"| Client
    WebRTC_Bot -->|"WebRTC Media & RTVI Events"| Client
```

Sources:
- [README.md:91-97]()
- [README.md:118-155]()
- [README.md:157-165]()

### Persistent Context System

The persistent context system stores conversation history in a SQLite database, enabling context retention across sessions.

```mermaid
graph TD
    HTTP_Bot["HTTP Bot Pipeline"] -->|"Store/Retrieve Context"| PersistentContext["Persistent Context Module (bots/persistent_context.py)"]
    WebRTC_Bot["WebRTC Bot Pipeline"] -->|"Store/Retrieve Context"| PersistentContext
    
    PersistentContext -->|"ORM Operations"| SQLAlchemy["SQLAlchemy ORM"]
    SQLAlchemy -->|"SQL Queries"| Database[("SQLite Database (sesame.db)")]
    
    subgraph "Database_Schema"["Database Schema (common/models.py)"]
        Conversations["Conversations Table"]
        Messages["Messages Table"]
    end
    
    Database --- Database_Schema
```

Sources:
- [README.md:81-86]()

### Configuration System

The system configuration in `common/config.py` includes:
- System instructions for the Gemini model
- API keys and credentials
- Model parameters
- Other configuration settings

Sources:
- [README.md:77-79]()

## Workflow Interactions

### HTTP Mode Workflow

```mermaid
sequenceDiagram
    participant Client
    participant API as "/action Endpoint"
    participant HTTPBot as "HTTP Bot Pipeline"
    participant PersistentContext
    participant Gemini as "Gemini Multimodal API"
    participant DB as "SQLite Database"
    
    Client->>API: POST /action with RTVI action
    API->>HTTPBot: Process action
    HTTPBot->>PersistentContext: Retrieve conversation history
    PersistentContext->>DB: Query database
    DB-->>PersistentContext: Return history
    PersistentContext-->>HTTPBot: Provide context
    HTTPBot->>Gemini: Send request with context
    Gemini-->>HTTPBot: Return response
    HTTPBot->>PersistentContext: Store conversation update
    PersistentContext->>DB: Update database
    HTTPBot-->>API: Return RTVI events
    API-->>Client: Return response
```

Sources:
- [README.md:118-155]()

### WebRTC Mode Workflow

```mermaid
sequenceDiagram
    participant Client
    participant API as "/connect Endpoint"
    participant BotLaunch as "bot_launch() Function"
    participant WebRTCBot as "WebRTC Bot Pipeline"
    participant PersistentContext
    participant Gemini as "Gemini Multimodal API"
    participant Daily as "Daily WebRTC Service"
    participant DB as "SQLite Database"
    
    Client->>API: POST /connect
    API->>BotLaunch: Initialize bot process
    BotLaunch->>WebRTCBot: Start pipeline
    BotLaunch->>Daily: Setup WebRTC session
    Daily-->>BotLaunch: Return session details
    BotLaunch-->>API: Return connection info
    API-->>Client: Return connection details
    
    Note over Client, DB: Real-time Communication Begins
    
    loop Continuous Interaction
        Client->>Daily: Stream media
        Daily->>WebRTCBot: Forward media streams
        WebRTCBot->>PersistentContext: Get conversation context
        PersistentContext->>DB: Query database
        DB-->>PersistentContext: Return context
        WebRTCBot->>Gemini: Process with context
        Gemini-->>WebRTCBot: Generate response
        WebRTCBot->>PersistentContext: Update conversation
        PersistentContext->>DB: Store in database
        WebRTCBot->>Daily: Send response media
        Daily->>Client: Stream response
    end
```

Sources:
- [README.md:157-165]()

## Component Details

### HTTP Bot Pipeline

The HTTP bot pipeline (`bots/http/bot_pipeline.py`) handles single-turn conversations:
- Processes RTVI actions sent via HTTP POST
- Supports text and image inputs
- Generates text responses
- Stores conversation in SQLite database
- Uses Pipecat SDK to integrate with Gemini Multimodal API

Example RTVI action payload:
```json
{
  "conversation_id": "59b50d76-a275-4293-b77f-34d8541cca8a",
  "actions": [
    {
      "label": "rtvi-ai",
      "type": "action",
      "data": {
        "service": "llm",
        "action": "append_to_messages",
        "arguments": [
          {
            "name": "messages",
            "value": [
              {
                "role": "user",
                "content": [
                  {
                    "type": "text",
                    "text": "Say \"success\""
                  }
                ]
              }
            ]
          }
        ]
      },
      "id": "7fb7ad3c"
    }
  ]
}
```

Sources:
- [README.md:100]()
- [README.md:118-155]()

### WebRTC Bot Pipeline

The WebRTC bot pipeline (`bots/webrtc/bot_pipeline.py`) enables real-time, multi-turn conversations:
- Launched by `bot_launch()` function in `bots/webrtc/bot.py`
- Establishes WebRTC connections using Daily's service
- Processes audio, video, and screen sharing streams
- Maintains conversation context across multiple turns
- Provides continuous interaction with Gemini model
- Stores conversation history in SQLite database

Sources:
- [README.md:102]()
- [README.md:157-165]()

## Dependencies

The server relies on several key dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| FastAPI | 0.115.0 | Web framework |
| Uvicorn | 0.30.6 | ASGI server |
| Pipecat-AI | 0.0.50 | AI pipeline management |
| SQLAlchemy | 2.0.35 | ORM for database operations |
| Python-dotenv | 1.0.1 | Environment variable management |
| Loguru | 0.7.2 | Logging |

Sources:
- [server/webapp/requirements.txt:1-11]()

## Summary

The server components form a comprehensive system for multimodal AI interaction through both HTTP and WebRTC protocols. The architecture provides:

1. **Dual Communication Pipelines**: HTTP for text/image and WebRTC for voice/video
2. **Persistent Context**: Conversation storage in SQLite database
3. **Standardized Interface**: RTVI-compatible actions and events
4. **Integration with External Services**: Gemini for AI and Daily for WebRTC

For more detailed information about specific components:
- HTTP Pipeline: See [HTTP Pipeline](#3.1)
- WebRTC Pipeline: See [WebRTC Pipeline](#3.2)
- Persistent Context System: See [Persistent Context System](#3.3)

Sources:
- [README.md:7-12]()
- [README.md:87-102]()

---

# Page: HTTP Pipeline

# HTTP Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [server/bots/requirements.txt](server/bots/requirements.txt)

</details>



## Purpose and Scope

The HTTP Pipeline is a core server-side component responsible for processing text and image chat in single-turn conversations. It provides the backend functionality for the HTTP chat mode in the Gemini Multimodal Live Demo. The pipeline handles RTVI actions sent from the client, processes them using the Gemini Multimodal Live API, and returns appropriate responses.

For information about the WebRTC Pipeline used for voice, camera, and screenshare functionality, see [WebRTC Pipeline](#3.2). For details on how conversation history is stored, see [Persistent Context System](#3.3).

Sources: [README.md:9-10](), [README.md:97-100]()

## HTTP Pipeline Overview

The HTTP Pipeline processes single-turn conversations, where each user input and corresponding AI response is handled as a discrete transaction. Unlike the WebRTC pipeline which maintains a continuous connection, the HTTP pipeline handles requests one at a time through standard HTTP POST requests.

```mermaid
flowchart TD
    subgraph "Client"
        RTVIClient["RTVIClient"]
        UI["React UI"]
    end
    
    subgraph "Server"
        API["API Endpoint (/action)"]
        
        subgraph "HTTP_Pipeline"
            BotPipeline["bot_pipeline.py"]
            GeminiConnector["Gemini Model Connector"]
        end
        
        PersistentContext["persistent_context.py"]
        DB[(SQLite Database)]
    end
    
    subgraph "External"
        GeminiAPI["Gemini Multimodal Live API"]
    end
    
    UI -->|"User Input"| RTVIClient
    RTVIClient -->|"RTVI Action\nPOST /action"| API
    API -->|"Execute Action"| BotPipeline
    BotPipeline -->|"Process Request"| GeminiConnector
    GeminiConnector -->|"API Request"| GeminiAPI
    GeminiAPI -->|"Response"| GeminiConnector
    BotPipeline -->|"Store Conversation"| PersistentContext
    PersistentContext -->|"Read/Write"| DB
    BotPipeline -->|"Response"| API
    API -->|"RTVI Events"| RTVIClient
    RTVIClient -->|"Display Results"| UI
```

Sources: [README.md:118-155](), [README.md:80-86]()

## Key Components

### 1. API Endpoint

The HTTP Pipeline is accessed through the `/api/bot/action` endpoint, which accepts POST requests containing RTVI actions from the client.

Sources: [README.md:120-121](), [README.md:93-96]()

### 2. Bot Pipeline

The core component of the HTTP Pipeline is defined in `bot_pipeline.py`, which:
- Processes incoming RTVI actions
- Communicates with the Gemini Multimodal Live API
- Handles different content types (text and images)
- Generates appropriate responses
- Maintains conversation context through the Persistent Context system

Sources: [README.md:100]()

### 3. Persistent Context

The HTTP Pipeline uses the Persistent Context system to store conversation history in a SQLite database, allowing for retrieval of past conversations by conversation ID.

Sources: [README.md:82-86]()

## Request-Response Flow

```mermaid
sequenceDiagram
    participant Client as "Client (RTVIClient)"
    participant API as "API Endpoint (/action)"
    participant Pipeline as "HTTP Bot Pipeline"
    participant Gemini as "Gemini API"
    participant DB as "Persistent Context/SQLite"
    
    Client->>API: POST /api/bot/action with RTVI action payload
    Note over Client, API: Includes conversation_id and message content
    
    API->>Pipeline: Forward action for processing
    
    Pipeline->>DB: Retrieve conversation history
    DB->>Pipeline: Return conversation context
    
    Pipeline->>Gemini: Send prompt with conversation context
    Note over Pipeline, Gemini: May include text and/or image content
    
    Gemini->>Pipeline: Return AI response
    
    Pipeline->>DB: Store user message and AI response
    
    Pipeline->>API: Generate RTVI events from response
    API->>Client: Return RTVI events
    
    Client->>Client: Update UI with response
```

Sources: [README.md:118-155]()

## RTVI Action Structure

The HTTP Pipeline processes RTVI actions with the following structure:

```json
{
  "conversation_id": "59b50d76-a275-4293-b77f-34d8541cca8a",
  "actions": [
    {
      "label": "rtvi-ai",
      "type": "action",
      "data": {
        "service": "llm",
        "action": "append_to_messages",
        "arguments": [
          {
            "name": "messages",
            "value": [
              {
                "role": "user",
                "content": [
                  {
                    "type": "text",
                    "text": "Say \"success\""
                  }
                ]
              }
            ]
          }
        ]
      },
      "id": "7fb7ad3c"
    }
  ]
}
```

The key elements in this structure are:
- `conversation_id`: Unique identifier for the conversation
- `actions`: Array of actions to perform
- `data.service`: Service to use (e.g., "llm")
- `data.action`: Action to perform (e.g., "append_to_messages")
- `data.arguments`: Arguments for the action, including messages with role and content

Sources: [README.md:124-155]()

## HTTP Pipeline Implementation

```mermaid
classDiagram
    class BotPipeline {
        +process_action(action)
        -handle_append_to_messages(arguments)
        -generate_response(messages)
        -format_response()
    }
    
    class PersistentContext {
        +get_conversation(conversation_id)
        +store_message(conversation_id, message)
        +get_messages(conversation_id)
    }
    
    class GeminiModelConnector {
        +generate_content(prompt)
        -format_messages(messages)
    }
    
    class SQLiteDatabase {
        -store_data()
        -retrieve_data()
    }
    
    BotPipeline --> PersistentContext: Uses
    BotPipeline --> GeminiModelConnector: Uses
    PersistentContext --> SQLiteDatabase: Reads/Writes
```

Sources: [README.md:100](), [README.md:82-86]()

## Multimodal Support

The HTTP Pipeline supports different content types in the RTVI action payload:

| Content Type | Description | Data Format |
|--------------|-------------|-------------|
| Text | Text messages from the user | `{"type": "text", "text": "Hello world"}` |
| Image | Image data (base64 encoded) | `{"type": "image", "image": {"mime_type": "image/jpeg", "data": "base64_encoded_data"}}` |

The pipeline processes these different content types and passes them to the Gemini Multimodal Live API in the appropriate format.

Sources: [README.md:9-10]()

## Integration with System Configuration

The HTTP Pipeline uses configuration parameters defined in `common/config.py`, including:
- System instructions for the AI
- Model parameters
- Rate limiting settings

This allows customization of the pipeline's behavior without changing the core code.

Sources: [README.md:77-79]()

## Relationship to Other System Components

```mermaid
flowchart TB
    subgraph "Client-Side Components"
        ClientPage["ClientPage.tsx"]
        ChatControls["ChatControls.tsx"]
        ChatMessages["ChatMessages.tsx"]
    end
    
    subgraph "Server API Layer"
        BotsAPI["bots.py API Endpoints"]
    end
    
    subgraph "Pipeline Components"
        direction LR
        HTTPPipeline["HTTP Pipeline\n(bot_pipeline.py)"]
        WebRTCPipeline["WebRTC Pipeline\n(bot_pipeline.py)"]
    end
    
    subgraph "Shared Components"
        PersistentContext["Persistent Context System"]
        Config["Configuration (config.py)"]
    end
    
    subgraph "External Services"
        GeminiAPI["Gemini Multimodal Live API"]
    end
    
    ChatControls -->|"sendTextMessage()"| ClientPage
    ClientPage -->|"client.action()"| BotsAPI
    BotsAPI -->|"/action"| HTTPPipeline
    HTTPPipeline --> PersistentContext
    HTTPPipeline --> Config
    HTTPPipeline --> GeminiAPI
    WebRTCPipeline --> PersistentContext
    WebRTCPipeline --> Config
    WebRTCPipeline --> GeminiAPI
    BotsAPI -->|"/connect"| WebRTCPipeline
```

Sources: [README.md:76-103](), [README.md:106-117]()

## Summary

The HTTP Pipeline is the backend component responsible for processing text and image chat in single-turn conversations. It handles RTVI actions from the client, processes them using the Gemini Multimodal Live API, and returns appropriate responses. The pipeline stores conversation history in a SQLite database through the Persistent Context system, allowing for continuity across multiple conversation turns despite using stateless HTTP requests.

Sources: [README.md:9-10](), [README.md:97-100](), [README.md:118-155]()

---

# Page: WebRTC Pipeline

# WebRTC Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [server/bots/requirements.txt](server/bots/requirements.txt)

</details>



## Purpose and Scope

This document details the WebRTC Pipeline implementation in the Gemini Multimodal Live Demo, which provides real-time, multi-turn conversations through voice, camera, and screenshare capabilities. Unlike the HTTP Pipeline which handles single-turn text and image exchanges, the WebRTC Pipeline maintains persistent connections for low-latency multimedia communication between users and the Gemini AI model.

For information about text and image-based communication, see [HTTP Pipeline](#3.1). For details on how conversation history is stored, see [Persistent Context System](#3.3).

Sources: [README.md:10-11](), [README.md:158-165]()

## Architecture Overview

The WebRTC Pipeline establishes and maintains WebRTC connections between clients and the bot process, handling real-time multimedia inputs and generating AI responses via the Gemini Multimodal Live API.

```mermaid
graph TB
    subgraph "Client Browser"
        RTVIClient["RTVIClient"]
        WebRTCMedia["Media Streams<br/>(Audio/Video/Screen)"]
    end
    
    subgraph "Server"
        subgraph "API Endpoint"
            ConnectEndpoint["/connect<br/>webapp/api/bots.py"]
        end
        
        subgraph "WebRTC Bot Process"
            BotLaunch["bot_launch()<br/>bots/webrtc/bot.py"]
            BotPipeline["bot_pipeline.py<br/>bots/webrtc/bot_pipeline.py"]
            PersistentContext["persistent_context.py"]
        end
    end
    
    subgraph "External Services"
        DailyWebRTC["Daily WebRTC Service"]
        GeminiAPI["Gemini Multimodal Live API"]
    end
    
    subgraph "Storage"
        SQLiteDB["sesame.db<br/>(SQLite Database)"]
    end
    
    RTVIClient --"1. client.connect()"-->ConnectEndpoint
    ConnectEndpoint --"2. Start Bot Process"-->BotLaunch
    BotLaunch --"3. Initialize"-->BotPipeline
    BotPipeline <--"4. WebRTC Session"-->DailyWebRTC
    RTVIClient <--"5. Media Exchange"-->DailyWebRTC
    BotPipeline --"6. Process Media"-->GeminiAPI
    GeminiAPI --"7. AI Responses"-->BotPipeline
    BotPipeline <--"8. Context Storage"-->PersistentContext
    PersistentContext <--"9. Read/Write"-->SQLiteDB
```

Sources: [README.md:98-102](), [README.md:158-165]()

## Connection and Bot Launch Process

The WebRTC connection process begins when a client calls `client.connect()`, which triggers a series of server-side operations to establish a real-time communication channel.

```mermaid
sequenceDiagram
    participant Client as "Client Browser"
    participant API as "FastAPI Server"
    participant BotLauncher as "bot_launch()"
    participant BotPipeline as "WebRTC Pipeline"
    participant Daily as "Daily WebRTC Service"
    participant Gemini as "Gemini Multimodal API"
    participant DB as "sesame.db"
    
    Client->>API: POST /connect (client.connect())
    Note over API: webapp/api/bots.py endpoint
    API->>BotLauncher: Start bot process
    Note over BotLauncher: bots/webrtc/bot.py
    BotLauncher->>BotPipeline: Initialize pipeline
    Note over BotPipeline: bots/webrtc/bot_pipeline.py
    BotPipeline->>DB: Load conversation history (if exists)
    BotPipeline->>Daily: Create/join WebRTC session
    Daily-->>BotPipeline: Session token
    API-->>Client: Connection details (token)
    Client->>Daily: Join WebRTC session
    
    loop Active WebRTC Session
        Client->>Daily: Stream media (audio/video/screen)
        Daily->>BotPipeline: Forward media streams
        BotPipeline->>Gemini: Process multimedia input
        Gemini-->>BotPipeline: Generate response
        BotPipeline->>DB: Store conversation update
        BotPipeline->>Daily: Stream response
        Daily->>Client: Deliver response
    end
```

Sources: [README.md:158-165]()

## WebRTC Pipeline Implementation

The WebRTC Pipeline is implemented in `bot_pipeline.py` and launched through the `bot_launch()` function. This implementation defines how different types of media are processed and how responses are generated.

### Key Components

| Component | Description | File Path |
|-----------|-------------|-----------|
| Bot Launch Function | Initiates the bot process when a client connects | bots/webrtc/bot.py |
| Pipeline Definition | Defines media processing flows and AI integration | bots/webrtc/bot_pipeline.py |
| Connect Endpoint | API endpoint that handles connection requests | webapp/api/bots.py |
| Persistent Context | Stores and retrieves conversation history | bots/persistent_context.py |

Sources: [README.md:162-165]()

### Media Processing Flow

The WebRTC Pipeline handles multiple types of media inputs simultaneously and coordinates their processing through the Pipecat SDK:

```mermaid
flowchart LR
    subgraph "Input Media"
        Audio["Audio Input"]
        Video["Video Input"]
        Screen["Screen Sharing"]
    end
    
    subgraph "Pipeline Components"
        PipecatSDK["Pipecat SDK<br/>pipecat-ai[daily]"]
        MediaProcessors["Media Processors"]
        Gemini["Gemini Multimodal<br/>API Integration"]
        ResponseGen["Response Generation"]
    end
    
    subgraph "Context Management"
        DB["persistent_context.py<br/>→ sesame.db"]
    end
    
    Audio --> PipecatSDK
    Video --> PipecatSDK
    Screen --> PipecatSDK
    
    PipecatSDK --> MediaProcessors
    MediaProcessors --> Gemini
    Gemini --> ResponseGen
    
    DB <--> PipecatSDK
    
    ResponseGen --> ClientResponse["Response to Client"]
```

Sources: [README.md:98-102](), [server/bots/requirements.txt:2]()

## Integration with External Services

### Daily WebRTC Service

The WebRTC Pipeline utilizes Daily's service to handle the complexities of WebRTC connections:

- Provides WebRTC session management
- Handles media stream transmission
- Manages peer connections and signaling
- Supports audio, video, and screen sharing capabilities

The integration with Daily is facilitated by the Pipecat SDK's Daily module as indicated in the requirements file (`pipecat-ai[daily]`).

### Gemini Multimodal Live API

The Gemini Multimodal Live API is the core AI engine that processes the various media inputs and generates responses:

- Processes and understands speech input
- Analyzes visual content from camera or screen sharing
- Maintains conversation context across turns
- Generates contextually relevant responses

Sources: [server/bots/requirements.txt:2](), [README.md:3]()

## Persistent Context and Storage

WebRTC conversations are stored in a SQLite database (`sesame.db`), allowing the bot to maintain context across multiple conversation turns:

| Data Stored | Purpose |
|-------------|---------|
| Conversation history | Maintains context between turns |
| User inputs | Records all user media interactions |
| Bot responses | Tracks what the bot has previously said |
| Metadata | Timestamps, session identifiers, etc. |

The persistent context implementation is in `bots/persistent_context.py` with the database schema defined in `common/models.py`.

Sources: [README.md:82-86]()

## Client-Server Communication

The communication between client and server follows the RTVI (Real-Time Voice Interface) protocol, using standardized actions and events:

| Client Operation | Server Handling | Flow |
|------------------|-----------------|------|
| `client.connect()` | `/connect` endpoint | Initiates WebRTC session |
| Media streaming | Pipeline processing | Client media → Daily → Pipeline → Gemini → Response |
| Event handling | RTVI events | Server sends events, client handles via `useRTVIClientEvent` hook |

Sources: [README.md:109-117](), [README.md:158-165]()

## Differences Between WebRTC and HTTP Pipelines

The WebRTC Pipeline differs significantly from the HTTP Pipeline in implementation and capabilities:

| Feature | WebRTC Pipeline | HTTP Pipeline |
|---------|----------------|---------------|
| Connection | Persistent WebRTC connection | Stateless HTTP requests |
| Implementation | bots/webrtc/bot_pipeline.py | bots/http/bot_pipeline.py |
| Media Support | Audio, video, screen sharing | Text and images only |
| Conversation Model | Multi-turn, real-time | Single-turn, request-response |
| Launch Process | bot_launch() function | Direct API call |
| Use Case | Voice conversations, visual interactions | Text chat, image sharing |

Sources: [README.md:9-12](), [README.md:98-102]()

## Technical Dependencies

The WebRTC Pipeline relies on the following key dependencies:

```
pipecat-ai[daily,google,openai,silero,websocket]==0.0.50
```

This dependency provides:
- `daily` module for WebRTC functionality
- `google` module for Gemini API integration
- `silero` for speech processing
- Core Pipecat SDK functionality for pipeline creation

Sources: [server/bots/requirements.txt:2]()

---

# Page: Persistent Context System

# Persistent Context System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The Persistent Context System provides conversation history storage and retrieval for the Gemini Multimodal Live Demo application. This system ensures conversations persist across sessions, supporting both HTTP text/image mode and WebRTC voice/video modes. For information about the specific chat pipelines, see [HTTP Pipeline](#3.1) and [WebRTC Pipeline](#3.2).

## Overview

The Persistent Context System maintains conversation continuity by storing all chat interactions in a SQLite database. It serves as the memory layer between the application's communication pipelines and the underlying storage, allowing users to continue conversations where they left off.

```mermaid
graph TD
    subgraph "Chat Pipelines"
        HTTPPipeline["HTTP Bot Pipeline"]
        WebRTCPipeline["WebRTC Bot Pipeline"]
    end
    
    subgraph "Persistent Context System"
        PContextModule["persistent_context.py"]
        ConversationManager["ConversationManager class"]
    end
    
    subgraph "Database"
        SQLite[("sesame.db")]
        Models["models.py (ORM Schema)"]
    end
    
    HTTPPipeline -->|"Store/Retrieve conversations"| PContextModule
    WebRTCPipeline -->|"Store/Retrieve conversations"| PContextModule
    PContextModule -->|"Contains"| ConversationManager
    ConversationManager -->|"SQLAlchemy operations"| Models
    Models -->|"Maps to"| SQLite
```

Sources: [README.md:82-86]()

## Database Schema

The Persistent Context System uses SQLAlchemy ORM to interact with the SQLite database. The schema is defined in the common/models.py file and consists of two primary entities:

```mermaid
erDiagram
    Conversation {
        string id PK
        string conversation_id
        datetime created_at
        datetime updated_at
        string title
        string mode
    }
    
    Message {
        string id PK
        string conversation_id FK
        datetime created_at
        string role
        text content
        string type
    }
    
    Conversation ||--o{ Message : "contains"
```

- **Conversation**: Stores metadata about each conversation, including a unique identifier, creation time, and conversation mode (HTTP or WebRTC)
- **Message**: Stores individual messages within a conversation, including the sender role (user/assistant), content, and message type

The database file is stored at `server/sesame.db` and contains all conversation history in plain text format.

Sources: [README.md:83-86]()

## Implementation

### Conversation Manager

The core of the Persistent Context System is implemented in `bots/persistent_context.py`. This module contains the `ConversationManager` class, which handles conversation storage and retrieval operations.

```mermaid
classDiagram
    class ConversationManager {
        +get_or_create_conversation(conversation_id, mode)
        +add_message(conversation_id, role, content, type)
        +get_messages(conversation_id)
        +get_conversations()
        +clear_conversation(conversation_id)
    }
    
    class SQLAlchemySession {
        +query()
        +add()
        +commit()
        +close()
    }
    
    class Conversation {
        +id
        +conversation_id
        +created_at
        +updated_at
        +title
        +mode
    }
    
    class Message {
        +id
        +conversation_id
        +created_at
        +role
        +content
        +type
    }
    
    ConversationManager --> SQLAlchemySession : "uses"
    SQLAlchemySession --> Conversation : "manages"
    SQLAlchemySession --> Message : "manages"
```

The `ConversationManager` provides methods to:

1. Create or retrieve conversations by ID
2. Add messages to existing conversations 
3. Retrieve all messages for a specific conversation
4. List all conversations
5. Clear conversation history

Sources: [README.md:85]()

## Data Flow

### Storing Conversations

```mermaid
sequenceDiagram
    participant ClientSide as "Client"
    participant BotPipeline as "Bot Pipeline"
    participant PContext as "Persistent Context"
    participant DB as "SQLite Database"
    
    ClientSide->>BotPipeline: Send message/action with conversation_id
    BotPipeline->>PContext: Store user message
    PContext->>DB: Save message to database
    
    BotPipeline->>BotPipeline: Generate response
    BotPipeline->>PContext: Store bot response
    PContext->>DB: Save response to database
    
    BotPipeline->>ClientSide: Return response
```

### Retrieving Conversation History

```mermaid
sequenceDiagram
    participant ClientSide as "Client"
    participant BotPipeline as "Bot Pipeline"
    participant PContext as "Persistent Context"
    participant DB as "SQLite Database"
    
    ClientSide->>BotPipeline: Send request with conversation_id
    BotPipeline->>PContext: Request conversation history
    PContext->>DB: Query messages by conversation_id
    DB-->>PContext: Return message records
    PContext-->>BotPipeline: Provide conversation context
    BotPipeline->>BotPipeline: Process with context
    BotPipeline->>ClientSide: Return contextualized response
```

Sources: [README.md:83-86]()

## Integration with Communication Pipelines

### HTTP Pipeline Integration

The HTTP pipeline (`bots/http/bot_pipeline.py`) interacts with the Persistent Context System for single-turn conversations:

1. Each HTTP request includes a conversation ID
2. The pipeline retrieves any existing conversation history using this ID
3. The new message and response are stored in the database
4. The updated context is used to generate a more coherent response

### WebRTC Pipeline Integration

The WebRTC pipeline (`bots/webrtc/bot_pipeline.py`) uses the Persistent Context System for multi-turn conversations:

1. When a WebRTC session starts, it loads any existing conversation with the provided ID
2. During the session, new utterances and responses are continuously stored
3. The conversation context is maintained even across different WebRTC sessions

The persistent storage provides continuity regardless of which communication mode is being used.

Sources: [README.md:96-102]()

## Security and Privacy Considerations

As noted in the README, the Persistent Context System stores all conversation data in plain text and is not designed for secure or private storage. Key considerations:

- The database file (`sesame.db`) contains all conversation data without encryption
- To clear conversation history, users can simply delete the database file
- No automatic data retention policy or expiration is implemented
- The system is designed for demonstration purposes rather than production security requirements

Sources: [README.md:83-84]()

## Summary

The Persistent Context System serves as the memory layer for the Gemini Multimodal Live Demo application. It:

1. Provides persistent storage of conversation history across sessions
2. Supports both HTTP and WebRTC communication modes
3. Maintains conversation context for improved response quality
4. Uses SQLAlchemy ORM and SQLite for simple, file-based storage
5. Stores all conversation data in plain text format

This system is a critical component that enables the application to maintain conversational context across different interaction methods and sessions, enhancing the overall user experience.

---

# Page: Client Application

# Client Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client/env.example](client/env.example)

</details>



This document provides a technical overview of the client-side React application in the Gemini Multimodal Live Demo. It covers the client architecture, components, and interaction mechanisms with the server. For information about server-side components, see [Server Components](#3).

## Overview

The client application is a React-based frontend that communicates with the FastAPI server using the Pipecat Web SDK. It supports three communication modes:
- Text and image chat via HTTP
- Ephemeral voice chat via WebSocket
- Voice, camera, and screenshare via WebRTC

At its core, the client uses the `RTVIClient` from the Pipecat SDK to handle all communication with the server through RTVI (Real-Time Voice Interface) actions and events.

## Client Architecture

The client architecture centers around several key React components that work together to provide the chat interface. The `RTVIClient` component provides the communication layer between these frontend components and the server.

### Component Structure

```mermaid
graph TD
    subgraph "Client Application"
        ClientPage["ClientPage.tsx - Creates RTVIClient"]
        ChatControls["ChatControls.tsx - Input & mode controls"]
        ChatMessages["ChatMessages.tsx - Chat history"]
        LiveMessages["LiveMessages.tsx - Real-time messages"]
        BotReadyAudio["BotReadyAudio.tsx - Audio feedback"]
    end
    
    ClientPage --> RTVIClient["RTVIClient instance"]
    ClientPage --> ChatControls
    ClientPage --> ChatMessages
    ClientPage --> LiveMessages
    ClientPage --> BotReadyAudio
    
    ChatControls -->|"sendTextMessage()"| RTVIClient
    ChatControls -->|"handleSwitchToVoiceMode()"| RTVIClient
    
    RTVIClient -->|"RTVI events"| ChatMessages
    RTVIClient -->|"RTVI events"| LiveMessages
    RTVIClient -->|"RTVI events"| BotReadyAudio
    RTVIClient -->|"RTVI events"| ChatControls
```

Sources: [README.md:106-107](), [README.md:108-109](), [README.md:111-116]()

### Key Components

The client consists of the following key React components:

| Component | File | Primary Responsibility |
|-----------|------|------------------------|
| ClientPage | `ClientPage.tsx` | Creates and manages the RTVIClient instance |
| ChatControls | `ChatControls.tsx` | Provides UI controls for sending messages and switching modes |
| ChatMessages | `ChatMessages.tsx` | Displays the message history for text and image conversations |
| LiveMessages | `LiveMessages.tsx` | Handles real-time message display during voice interactions |
| BotReadyAudio | `BotReadyAudio.tsx` | Manages audio feedback for bot status notifications |

Sources: [README.md:106-116]()

## Client-Server Communication

The client communicates with the server through two primary methods:

1. **HTTP Requests** (`client.action()`): Used for text and image chat, sending RTVI actions to the `/action` endpoint
2. **WebRTC Connection** (`client.connect()`): Used for voice, camera, and screenshare, establishing a persistent connection to the `/connect` endpoint

### Communication Flow

```mermaid
sequenceDiagram
    participant User
    participant ChatControls as "ChatControls.tsx"
    participant RTVIClient as "RTVIClient"
    participant Server as "FastAPI Server"
    
    Note over User, Server: HTTP Text & Image Chat Mode
    
    User->>ChatControls: Enter text/image message
    ChatControls->>RTVIClient: sendTextMessage()
    RTVIClient->>Server: client.action() to /api/bot/action
    Server-->>RTVIClient: RTVI events response
    RTVIClient-->>ChatMessages: Update UI with response
    
    Note over User, Server: WebRTC Voice/Camera/Screen Mode
    
    User->>ChatControls: Click "Switch to Voice"
    ChatControls->>RTVIClient: handleSwitchToVoiceMode()
    RTVIClient->>Server: client.connect() to /api/bot/connect
    Server-->>RTVIClient: Establish WebRTC connection
    
    loop Real-time interaction
        User->>RTVIClient: Media streams (audio/video/screen)
        RTVIClient->>Server: Stream media
        Server-->>RTVIClient: Stream responses
        RTVIClient-->>User: Display/play responses
    end
```

Sources: [README.md:108-109](), [README.md:118-155](), [README.md:158-165]()

## RTVI Event Handling

The client uses the `useRTVIClientEvent` hook to handle events from the server. This custom hook sets up event listeners for specific RTVI event types and executes callbacks when those events occur.

### Event Handling System

```mermaid
flowchart TD
    subgraph "RTVIClient Events"
        MessageEvents["Message Events"]
        AudioEvents["Audio Events"]
        StatusEvents["Status Events"]
        ErrorEvents["Error Events"]
    end
    
    subgraph "Component Event Handlers"
        ChatMessagesHandler["ChatMessages Handlers"]
        LiveMessagesHandler["LiveMessages Handlers"]
        BotReadyHandler["BotReadyAudio Handlers"]
        ControlsHandler["ChatControls Handlers"]
    end
    
    RTVIClient["RTVIClient instance"] --> useRTVIEventHook["useRTVIClientEvent hook"]
    useRTVIEventHook --> MessageEvents
    useRTVIEventHook --> AudioEvents
    useRTVIEventHook --> StatusEvents
    useRTVIEventHook --> ErrorEvents
    
    MessageEvents --> ChatMessagesHandler
    MessageEvents --> LiveMessagesHandler
    AudioEvents --> BotReadyHandler
    StatusEvents --> ControlsHandler
```

Sources: [README.md:111-116]()

The following components register event handlers using the `useRTVIClientEvent` hook:

- `BotReadyAudio.tsx`: Handles audio-related events
- `ChatControls.tsx`: Processes mode switching and status events
- `ChatMessages.tsx`: Manages message events for display in the chat history
- `LiveMessages.tsx`: Handles real-time message events during voice conversations

## Client Configuration

The client application is configured through environment variables in the `.env.local` file:

```
VITE_SERVER_URL=http://127.0.0.1:7860/api
```

This environment variable specifies the base URL for the server API endpoints.

### Configuration Workflow

```mermaid
flowchart LR
    Start(["Start Client Setup"]) --> Choice{"Setup Method"}
    
    Choice -->|"Automatic (CLI)"| InitClient["python sesame.py init-client"]
    Choice -->|"Manual"| ManualCreate["Create .env.local from env.example"]
    
    InitClient --> EnvFile[".env.local file"]
    ManualCreate --> EnvFile
    
    EnvFile -->|"VITE_SERVER_URL setting"| Client["Client Application"]
    Client --> Run["npm run dev"]
```

Sources: [README.md:42-61](), [client/env.example:1]()

## Running the Client

To run the client application:

1. Ensure the server is running first
2. Navigate to the client directory: `cd client`
3. Install dependencies: `npm install`
4. Start the development server: `npm run dev`
5. Visit the URL shown in the terminal (typically http://localhost:5173)

For more detailed setup instructions, see [Client Configuration](#5.2).

Sources: [README.md:63-73]()

---

# Page: Client Components

# Client Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document details the React client components used in the Gemini Multimodal Live Demo application. It covers the component architecture, responsibilities, and interactions that enable text, image, voice, and video communication with the Gemini Multimodal Live API.

For information about how these components communicate with the server, see [Client-Server Communication](#2.1). For details on how the client handles RTVI events, see [RTVI Client Events](#4.2).

## Component Architecture Overview

The client application is built using React and the Pipecat Web SDK's RTVIClient. It provides a unified interface for all communication modes while maintaining a clear separation of concerns between components.

```mermaid
graph TD
    subgraph "Client Application Components"
        ClientPage["ClientPage.tsx<br/>Initializes RTVIClient"]
        ChatControls["ChatControls.tsx<br/>User input & mode switching"]
        ChatMessages["ChatMessages.tsx<br/>Text & image messages display"]
        LiveMessages["LiveMessages.tsx<br/>Real-time voice/video messages"]
        BotReadyAudio["BotReadyAudio.tsx<br/>Audio state management"]
        
        ClientPage --> ChatControls
        ClientPage --> ChatMessages
        ClientPage --> LiveMessages
        ClientPage --> BotReadyAudio
        
        ChatControls -->|"sendTextMessage()<br/>client.action()"| RTVIClient
        ChatControls -->|"handleSwitchToVoiceMode()<br/>client.connect()"| RTVIClient
    end
    
    subgraph "Pipecat SDK"
        RTVIClient["RTVIClient<br/>API Communication Management"]
    end
    
    RTVIClient -->|"HTTP POST /api/bot/action"| ServerHTTP["Server HTTP Endpoint"]
    RTVIClient -->|"WebRTC /api/bot/connect"| ServerWebRTC["Server WebRTC Endpoint"]
```

Sources: [README.md:104-117]()

## Core Components and Responsibilities

The client application consists of several key React components, each with specific responsibilities:

| Component | File Path | Primary Responsibility |
|-----------|-----------|------------------------|
| ClientPage | `client/src/components/ClientPage.tsx` | Creates and initializes the RTVIClient instance |
| ChatControls | `client/src/components/ChatControls.tsx` | Handles user input, sending messages, and switching between communication modes |
| ChatMessages | `client/src/components/ChatMessages.tsx` | Displays text and image messages in the conversation |
| LiveMessages | `client/src/components/LiveMessages.tsx` | Manages real-time message display during voice/video interactions |
| BotReadyAudio | `client/src/components/BotReadyAudio.tsx` | Handles audio-related events and state |

Sources: [README.md:106-116]()

## Client Communication Flow

The diagram below illustrates how client components interact with the server using the RTVIClient:

```mermaid
sequenceDiagram
    participant ClientPage as "ClientPage.tsx"
    participant ChatControls as "ChatControls.tsx"
    participant RTVIClient as "RTVIClient"
    participant Server as "Server API"
    participant EventHandlers as "Component Event Handlers"
    
    ClientPage->>RTVIClient: Initialize RTVIClient
    ClientPage->>EventHandlers: Register useRTVIClientEvent hooks
    
    Note over ChatControls, Server: HTTP Text/Image Mode
    ChatControls->>RTVIClient: sendTextMessage() → client.action()
    RTVIClient->>Server: HTTP POST /api/bot/action
    Server-->>RTVIClient: RTVI response events
    RTVIClient-->>EventHandlers: Trigger event callbacks
    
    Note over ChatControls, Server: WebRTC Voice/Video Mode
    ChatControls->>RTVIClient: handleSwitchToVoiceMode() → client.connect()
    RTVIClient->>Server: POST /api/bot/connect
    Server-->>RTVIClient: WebRTC session information
    RTVIClient->>RTVIClient: Establish WebRTC connection
    RTVIClient-->>EventHandlers: Stream media & trigger events
```

Sources: [README.md:106-110](), [README.md:118-154](), [README.md:158-166]()

## Component Details

### ClientPage Component

The ClientPage component acts as the main container for the application and is responsible for:

1. Creating and initializing the RTVIClient instance
2. Passing the client instance to child components
3. Setting up the overall application layout

Sources: [README.md:106]()

### ChatControls Component

The ChatControls component manages user input and interactions through:

1. Text input field for messages
2. Controls for mode switching (text to voice)
3. Image upload functionality
4. Function implementations:
   - `sendTextMessage()`: Calls `client.action()` to send text messages
   - `handleSwitchToVoiceMode()`: Calls `client.connect()` to initiate voice mode

Sources: [README.md:108-109]()

### Message Display Components

Two components handle message display in different communication modes:

1. **ChatMessages**: Renders text and image messages during HTTP chat mode
2. **LiveMessages**: Displays real-time transcripts and responses during WebRTC sessions

Both components use RTVI event handlers to receive and display messages from the server.

Sources: [README.md:115-116]()

### BotReadyAudio Component

The BotReadyAudio component manages audio-related functionality:

1. Listens for audio events from the server
2. Controls audio playback
3. Manages audio state (playing, paused, etc.)

Sources: [README.md:113]()

## Event Handling System

All components use the `useRTVIClientEvent` hook to subscribe to and handle events from the RTVIClient:

```mermaid
graph TD
    subgraph "RTVI Event System"
        RTVIClient["RTVIClient"]
        Hook["useRTVIClientEvent Hook"]
        
        subgraph "Event Consumers"
            BotReadyAudio["BotReadyAudio.tsx"]
            ChatControls["ChatControls.tsx"]
            ChatMessages["ChatMessages.tsx"]
            LiveMessages["LiveMessages.tsx"]
        end
        
        RTVIClient -->|"Emit RTVI Events"| Hook
        Hook -->|"Event Callbacks"| BotReadyAudio
        Hook -->|"Event Callbacks"| ChatControls
        Hook -->|"Event Callbacks"| ChatMessages
        Hook -->|"Event Callbacks"| LiveMessages
    end
```

Sources: [README.md:111-116]()

## Communication Modes and Component Involvement

The client supports three communication modes, each utilizing different components:

### HTTP Text and Image Chat Mode

- **Primary Components**: ChatControls (input), ChatMessages (display)
- **Flow**: User input → `sendTextMessage()` → `client.action()` → HTTP request → server response → ChatMessages update

Sources: [README.md:108](), [README.md:120-155]()

### WebSocket Voice Mode (Ephemeral)

- **Primary Components**: ChatControls (mode switching), LiveMessages (real-time display)
- **Flow**: Mode switch → WebSocket connection → audio streaming → real-time transcription and response

### WebRTC Voice, Camera, and Screenshare Mode

- **Primary Components**: ChatControls (mode switching), LiveMessages (real-time display), BotReadyAudio (audio management)
- **Flow**: Mode switch → `handleSwitchToVoiceMode()` → `client.connect()` → WebRTC session → media streaming → real-time interaction

Sources: [README.md:109](), [README.md:158-166]()

## RTVI Action Structure

The client components communicate with the server using RTVI actions. When sending a text message, the action structure looks like:

```
{
  "conversation_id": "59b50d76-a275-4293-b77f-34d8541cca8a",
  "actions": [
    {
      "label": "rtvi-ai",
      "type": "action",
      "data": {
        "service": "llm",
        "action": "append_to_messages",
        "arguments": [
          {
            "name": "messages",
            "value": [
              {
                "role": "user",
                "content": [
                  {
                    "type": "text",
                    "text": "Say \"success\""
                  }
                ]
              }
            ]
          }
        ]
      },
      "id": "7fb7ad3c"
    }
  ]
}
```

Sources: [README.md:124-155]()

## Summary

The client components form a cohesive front-end architecture that enables multimodal communication with the Gemini API through the Pipecat SDK. Each component has clear responsibilities, from input handling and mode switching to message display and event processing. 

The modular design allows the application to seamlessly transition between different communication modes (HTTP text/image, WebSocket voice, WebRTC full multimedia) while maintaining a consistent user experience.

Sources: [README.md:7-12](), [README.md:104-117]()

---

# Page: RTVI Client Events

# RTVI Client Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page explains how the client-side application handles RTVI (Real-Time Voice Interface) events received from the server in the Gemini Multimodal Live Demo. RTVI events are standardized data structures that allow the server to communicate various types of information to the client, including model responses, status updates, and media control signals. For information about sending actions from the client to the server, see [Client-Server Communication](#2.1).

## RTVI Event Flow Overview

RTVI events flow from the server to the client as part of the bidirectional communication system. The client application uses the Pipecat Web SDK's `RTVIClient` class to receive and process these events.

```mermaid
sequenceDiagram
    participant Server
    participant RTVIClient["RTVIClient (client/src/components/ClientPage.tsx)"]
    participant EventHook["useRTVIClientEvent hook"]
    participant Components["React Components"]
    
    Server->>RTVIClient: Send RTVI Event
    RTVIClient->>EventHook: Process Event
    EventHook->>Components: Trigger Component-Specific Handlers
    Note over Components: Update UI based on event type
```

Sources: [README.md:106-117]()

## RTVI Client Setup

The `RTVIClient` instance is the core component responsible for receiving and handling events from the server. It's instantiated in the ClientPage component and made available to other components.

```mermaid
graph TD
    subgraph "Client Application"
        ClientPage["ClientPage.tsx\nInitializes RTVIClient"]
        ChatControls["ChatControls.tsx\nHandles user inputs"]
        ChatMessages["ChatMessages.tsx\nDisplays text messages"]
        LiveMessages["LiveMessages.tsx\nDisplays real-time messages"]
        BotReadyAudio["BotReadyAudio.tsx\nHandles audio events"]
        
        ClientPage -->|"Provides client instance"| ChatControls
        ClientPage -->|"Provides client instance"| ChatMessages
        ClientPage -->|"Provides client instance"| LiveMessages
        ClientPage -->|"Provides client instance"| BotReadyAudio
    end
    
    subgraph "RTVI Event Handlers"
        useRTVIClientEvent["useRTVIClientEvent Hook"]
        EventHandlers["Component-specific\nevent handlers"]
        
        useRTVIClientEvent -->|"Registers handlers for"| EventHandlers
    end
    
    ClientPage -->|"Uses"| useRTVIClientEvent
    ChatControls -->|"Uses"| useRTVIClientEvent
    ChatMessages -->|"Uses"| useRTVIClientEvent
    LiveMessages -->|"Uses"| useRTVIClientEvent
    BotReadyAudio -->|"Uses"| useRTVIClientEvent
```

Sources: [README.md:106-107]()

## The useRTVIClientEvent Hook

The `useRTVIClientEvent` is a custom React hook that provides a convenient way to register event handlers for specific RTVI events. Components use this hook to listen for relevant events and update their state accordingly.

```mermaid
graph LR
    subgraph "useRTVIClientEvent Hook"
        Hook["useRTVIClientEvent(client, eventType, handler)"]
    end
    
    subgraph "Component Using Hook"
        Component["React Component"]
        State["Component State"]
        UI["User Interface"]
    end
    
    subgraph "RTVIClient"
        Client["RTVIClient instance"]
        EventSystem["Event System"]
    end
    
    Component -->|"1. Calls"| Hook
    Hook -->|"2. Registers handler with"| Client
    Client -->|"3. Receives event from server"| EventSystem
    EventSystem -->|"4. Calls registered handler"| Component
    Component -->|"5. Updates"| State
    State -->|"6. Renders"| UI
```

Sources: [README.md:111-117]()

## Event Types and Component Handlers

The client application handles various types of RTVI events across different components. Each component registers handlers for specific event types relevant to its functionality.

| Component | Event Types | Purpose |
|-----------|-------------|---------|
| BotReadyAudio.tsx | Audio-related events | Manages audio playback when bot is ready |
| ChatControls.tsx | Connection status events | Updates UI based on connection state |
| ChatMessages.tsx | Message events | Displays text messages from the bot |
| LiveMessages.tsx | Real-time message events | Shows streaming responses in real-time |

Sources: [README.md:113-117]()

## Component-Specific Event Handling

### ChatControls Component

The ChatControls component handles user inputs and manages the conversation flow. It uses the `useRTVIClientEvent` hook to listen for events that affect the input controls, such as connection status changes or when the bot is processing a request.

This component is also responsible for:
- Sending text messages via `client.action()`
- Initiating voice mode via `client.connect()`

```mermaid
flowchart TD
    ChatControls["ChatControls.tsx"]
    RTVIClient["RTVIClient"]
    Server["Server"]
    
    subgraph "User Interactions"
        SendText["sendTextMessage()"]
        SwitchToVoice["handleSwitchToVoiceMode()"]
    end
    
    subgraph "Event Handlers"
        ConnectionHandler["Connection Status Handler"]
        ProcessingHandler["Processing Status Handler"]
    end
    
    ChatControls -->|"Registers"| ConnectionHandler
    ChatControls -->|"Registers"| ProcessingHandler
    
    SendText -->|"Calls"| RTVIClient
    SwitchToVoice -->|"Calls"| RTVIClient
    
    RTVIClient -->|"action()"| Server
    RTVIClient -->|"connect()"| Server
    
    Server -->|"RTVI Events"| RTVIClient
    RTVIClient -->|"Triggers"| ConnectionHandler
    RTVIClient -->|"Triggers"| ProcessingHandler
    
    ConnectionHandler -->|"Updates"| ChatControls
    ProcessingHandler -->|"Updates"| ChatControls
```

Sources: [README.md:108-109]()

### ChatMessages Component

The ChatMessages component is responsible for displaying text messages in the conversation history. It uses the `useRTVIClientEvent` hook to listen for message-related events from the server and updates the UI accordingly.

Sources: [README.md:115]()

### LiveMessages Component

The LiveMessages component handles the display of real-time streamed responses from the bot, particularly important during voice and WebRTC conversations. It uses the `useRTVIClientEvent` hook to register handlers for streaming content events.

Sources: [README.md:116]()

### BotReadyAudio Component

The BotReadyAudio component manages audio-related functionality, particularly notifications when the bot is ready to receive input. It uses the `useRTVIClientEvent` hook to listen for audio readiness events.

Sources: [README.md:114]()

## RTVI Event Structure

RTVI events follow a standard structure that includes information about the event type, data payload, and metadata. The client application parses these events to extract the relevant information and update the UI accordingly.

```mermaid
classDiagram
    class RTVIEvent {
        +String label
        +String type
        +Object data
        +String id
    }
    
    class EventData {
        +String service
        +String action
        +Array arguments
    }
    
    class EventArgument {
        +String name
        +Any value
    }
    
    RTVIEvent --> EventData : contains
    EventData --> EventArgument : contains many
```

This diagram shows the general structure of RTVI events. The specific content of the `data` field varies depending on the event type, but follows the pattern shown here.

Sources: [README.md:124-155]()

## Integration with Communication Modes

The RTVI event handling system works across all three communication modes supported by the application:

1. **HTTP Text & Image Chat Mode**: Events represent complete responses to user messages
2. **WebSocket Voice Mode**: Events represent ephemeral, real-time responses
3. **WebRTC Mode**: Events represent continuous, streaming responses for voice, camera, and screenshare

```mermaid
flowchart TB
    subgraph "Communication Modes"
        HTTP["HTTP Text & Image\nSingle-turn events"]
        WebSocket["WebSocket Voice\nEphemeral events"]
        WebRTC["WebRTC Voice/Camera/Screen\nStreaming events"]
    end
    
    subgraph "RTVIClient System"
        Client["RTVIClient"]
        EventHandlers["Event Handlers"]
    end
    
    subgraph "Component System"
        ChatControls["ChatControls.tsx"]
        ChatMessages["ChatMessages.tsx"]
        LiveMessages["LiveMessages.tsx"]
        BotReadyAudio["BotReadyAudio.tsx"]
    end
    
    HTTP -->|"Response events"| Client
    WebSocket -->|"Real-time events"| Client
    WebRTC -->|"Streaming events"| Client
    
    Client -->|"Dispatches to"| EventHandlers
    
    EventHandlers -->|"Updates"| ChatControls
    EventHandlers -->|"Updates"| ChatMessages
    EventHandlers -->|"Updates"| LiveMessages
    EventHandlers -->|"Updates"| BotReadyAudio
```

Sources: [README.md:9-12](), [README.md:118-166]()

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/env.example](client/env.example)
- [server/sesame.py](server/sesame.py)

</details>



This page provides instructions for setting up and configuring the Gemini Multimodal Live Demo application environment. It covers both server and client configuration necessary to run the application successfully.

For detailed instructions on running the server and client applications after setup, see [Running the Server](#6.1) and [Running the Client](#6.2).

## Environment Setup Overview

The Gemini Multimodal Live Demo uses a CLI tool called `sesame.py` to simplify environment configuration. This tool manages API keys, database setup, and application configuration through a series of interactive commands.

```mermaid
flowchart TD
    Start([Begin Setup]) --> InitServer["Initialize Server\nsesame.py init"]
    InitServer --> ConfigAPI["Configure API Keys\n- Gemini API Key (required)\n- Daily API Key (optional)"]
    ConfigAPI --> TestDB["Test Database\nsesame.py test_db"]
    TestDB --> InitClient["Initialize Client\nsesame.py init-client"]
    InitClient --> RunServer["Run Server\nsesame.py run"]
    RunServer --> RunClient["Run Client Application\n(See client documentation)"]
```

**Diagram: Environment Setup Process Flow**

Sources: [server/sesame.py:183-258](), [server/sesame.py:264-311](), [server/sesame.py:319-363](), [server/sesame.py:367-407]()

## Server Configuration

The server component requires configuration of API keys and database settings through an environment file (`.env`).

### Required API Keys

The application requires the following API keys:

| API Service | Environment Variable | Required? | Purpose |
|-------------|---------------------|-----------|---------|
| Google Gemini | `GEMINI_API_KEY` | Required | Powers the multimodal language model capabilities |
| Daily.co | `DAILY_API_KEY` | Optional | Enables WebRTC for voice, camera, and screen sharing |

### Setting Up the Server Environment

The server environment is set up using the `init` command in the `sesame.py` CLI:

```mermaid
flowchart TD
    Init["sesame.py init"] --> CheckEnv{"Existing .env?"}
    CheckEnv -- Yes --> Backup["Backup existing .env"]
    CheckEnv -- No --> GetGeminiKey["Get Gemini API Key"]
    Backup --> GetGeminiKey
    GetGeminiKey --> DailyPrompt{"Enable Daily.co?"}
    DailyPrompt -- Yes --> GetDailyKey["Get Daily API Key"]
    DailyPrompt -- No --> SkipDaily["Set empty Daily API Key"]
    GetDailyKey --> SaveKeys["Save to .env file"]
    SkipDaily --> SaveKeys
    SaveKeys --> DBPrompt{"Test database now?"}
    DBPrompt -- Yes --> TestDB["Run database tests"]
    DBPrompt -- No --> Skip["Skip (will be created on first run)"]
    TestDB --> Complete([Setup Complete])
    Skip --> Complete
```

**Diagram: Server Environment Setup Process**

Sources: [server/sesame.py:183-258]()

### Database Configuration

The application uses SQLite for persistent storage. The database URL is configured in the `.env` file as `DATABASE_URL`. By default, it's set to `sqlite+aiosqlite:///./sesame.db`, creating a database file in the server directory.

You can test the database connection and initialize the schema with:

```
python sesame.py test_db
```

This command:
1. Initializes the database schema
2. Tests the database connection
3. Displays the SQLite version
4. Shows the absolute path to the database file

Sources: [server/sesame.py:264-311]()

## Client Configuration

The client application needs to know the URL of the server API to communicate with it.

### Setting Up the Client Environment

The client is configured using the `init-client` command, which creates a `.env.local` file in the client directory:

```mermaid
flowchart TD
    InitClient["sesame.py init-client"] --> CheckDir{"Client directory exists?"}
    CheckDir -- Yes --> GetPort["Get server port\n(default: 7860)"]
    CheckDir -- No --> AskPath["Ask for client directory path"]
    AskPath --> ValidPath{"Path valid?"}
    ValidPath -- Yes --> GetPort
    ValidPath -- No --> RetryPath["Try again"]
    RetryPath --> AskPath
    GetPort --> BuildURL["Build server URL\nhttp://127.0.0.1:{port}/api"]
    BuildURL --> Confirm{"Confirm configuration"}
    Confirm -- Yes --> WriteEnv["Write .env.local file\nVITE_SERVER_URL={url}"]
    Confirm -- No --> Exit([Exit])
    WriteEnv --> Complete([Setup Complete])
```

**Diagram: Client Environment Setup Process**

Sources: [server/sesame.py:367-407](), [client/env.example:1]()

The client `.env.local` file contains the `VITE_SERVER_URL` variable that points to the server's API endpoint:

```
VITE_SERVER_URL=http://127.0.0.1:7860/api
```

Sources: [client/env.example:1]()

## Environment Components and Interactions

The following diagram shows how different components in the application environment interact with each other:

```mermaid
graph TD
    subgraph "Server Environment"
        EnvFile[".env file"]
        SQLiteDB["SQLite Database\n(sesame.db)"]
        API["API Keys\n- GEMINI_API_KEY\n- DAILY_API_KEY"]
        ServerConfig["Server Configuration\n- WEBAPP_PORT\n- DATABASE_URL"]
        
        EnvFile --> API
        EnvFile --> ServerConfig
        ServerConfig --> SQLiteDB
    end
    
    subgraph "Client Environment"
        ClientEnv[".env.local file"]
        ServerURL["VITE_SERVER_URL"]
        
        ClientEnv --> ServerURL
    end
    
    subgraph "CLI Tool"
        InitCmd["init command"]
        TestDBCmd["test_db command"]
        RunCmd["run command"]
        InitClientCmd["init-client command"]
    end
    
    InitCmd --> EnvFile
    TestDBCmd --> SQLiteDB
    RunCmd -.-> EnvFile
    RunCmd --> ServerInstance["FastAPI Server Instance"]
    InitClientCmd --> ClientEnv
    
    ServerConfig --> ServerInstance
    ServerURL --> ServerInstance
```

**Diagram: Environment Configuration Components**

Sources: [server/sesame.py:30-63](), [server/sesame.py:183-258](), [server/sesame.py:319-363](), [server/sesame.py:367-407]()

## Command Reference

The `sesame.py` CLI tool provides the following commands for environment setup and management:

| Command | Description | Usage |
|---------|-------------|-------|
| `init` | Initialize a new project environment, creating a `.env` file with necessary API keys | `python sesame.py init` |
| `test_db` | Test database connection and schema initialization | `python sesame.py test_db` |
| `run` | Start the FastAPI server | `python sesame.py run [--host HOST] [--port PORT] [--reload/--no-reload]` |
| `init-client` | Initialize the client `.env.local` file with the correct server URL | `python sesame.py init-client` |

Sources: [server/sesame.py:183-258](), [server/sesame.py:264-311](), [server/sesame.py:319-363](), [server/sesame.py:367-407]()

## Environment Variables Summary

The following table summarizes all environment variables used in the application:

| Environment Variable | Component | Required | Default | Description |
|----------------------|-----------|----------|---------|-------------|
| `GEMINI_API_KEY` | Server | Yes | None | Google Gemini API key for multimodal capabilities |
| `DAILY_API_KEY` | Server | No | Empty string | Daily.co API key for WebRTC features |
| `DATABASE_URL` | Server | Yes | `sqlite+aiosqlite:///./sesame.db` | Database connection URL |
| `WEBAPP_PORT` | Server | No | 7860 | Port for the FastAPI server |
| `VITE_SERVER_URL` | Client | Yes | `http://127.0.0.1:7860/api` | URL pointing to the server API |

Sources: [server/sesame.py:30-63](), [server/sesame.py:183-258](), [client/env.example:1]()

This environment setup forms the foundation for the application, ensuring that the server and client components can communicate properly and that the necessary external services are configured correctly.

---

# Page: Server Configuration

# Server Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/sesame.py](server/sesame.py)
- [server/webapp/requirements.txt](server/webapp/requirements.txt)

</details>



This page details the process of configuring the server environment for the Gemini Multimodal Live Demo. It covers environment variables setup, API key configuration, database initialization, and server settings. For client-side configuration, see [Client Configuration](#5.2).

## Configuration Overview

The server configuration is managed through environment variables stored in a `.env` file. The primary tool for setting up this configuration is the `sesame.py` CLI utility, which offers several commands for initialization and management.

```mermaid
flowchart TD
    subgraph "Configuration Components"
        EnvFile[".env file"] 
        EnvExample["env.example template"]
        SesameCLI["sesame.py CLI"]
        DB["SQLite Database (sesame.db)"]
    end

    subgraph "Required API Keys"
        GeminiKey["GEMINI_API_KEY"] --> EnvFile
        DailyKey["DAILY_API_KEY (optional)"] --> EnvFile 
    end

    subgraph "CLI Commands"
        InitCmd["init command"] --> SesameCLI
        TestDBCmd["test_db command"] --> SesameCLI
        RunCmd["run command"] --> SesameCLI
    end

    EnvExample --> EnvFile
    SesameCLI --> EnvFile
    TestDBCmd --> DB
    EnvFile --> RunCmd
```

Sources: [server/sesame.py:26-27](), [server/sesame.py:183-258]()

## Environment Variables

The server requires certain environment variables to function properly:

| Variable | Required | Description |
|----------|----------|-------------|
| `DATABASE_URL` | Yes | SQLite database connection string |
| `GEMINI_API_KEY` | Yes | API key for Google's Gemini Multimodal API |
| `DAILY_API_KEY` | Optional | API key for Daily.co WebRTC service (required for voice, camera, and screenshare) |
| `WEBAPP_PORT` | Optional | Port for the FastAPI server (defaults to 7860) |

The environment is checked for required variables using the `check_required_env_vars()` function, which ensures all necessary configuration is in place before running the application.

Sources: [server/sesame.py:30-63](), [server/sesame.py:201-225]()

## Initialization Process

### Setting Up with `sesame.py init`

The `init` command in `sesame.py` guides you through the server configuration process:

```mermaid
sequenceDiagram
    participant User
    participant "sesame.py init" as Init
    participant ".env file" as EnvFile
    participant "test_db" as TestDB
    participant "SQLite DB" as DB

    User->>Init: Execute command
    Init->>User: Request Gemini API key
    User->>Init: Provide Gemini API key
    Init->>User: Ask about Daily.co features
    
    alt Enable Daily features
        User->>Init: Confirm
        Init->>User: Request Daily API key
        User->>Init: Provide Daily API key
    else Skip Daily features
        User->>Init: Decline
    end
    
    Init->>User: Ask how to handle updates
    User->>Init: Select option (print/save/both/skip)
    
    alt Save option selected
        Init->>EnvFile: Create or update file
    end
    
    Init->>User: Ask about database initialization
    
    alt Initialize database
        User->>Init: Confirm
        Init->>TestDB: Execute test_db command
        TestDB->>DB: Initialize schema
        TestDB->>DB: Test connection
        TestDB->>User: Display results
    else Skip database initialization
        User->>Init: Decline
    end
    
    Init->>User: Display success banner
```

Sources: [server/sesame.py:183-258]()

### Command Execution Process

The initialization workflow is handled by the `init()` function, which:

1. Checks if an existing `.env` file exists and creates a backup if needed
2. Prompts for API keys (Gemini required, Daily optional)
3. Updates the environment variables
4. Offers to test the database connection
5. Displays a success message upon completion

Sources: [server/sesame.py:183-258]()

## Database Configuration

### SQLite Database Setup

The server uses SQLite for persistent storage, with the database typically located at `./sesame.db` (configurable via `DATABASE_URL`).

```mermaid
flowchart LR
    subgraph "Database Configuration"
        TestDB["test_db command"] --> SchemaInit["Initialize Schema"]
        TestDB --> ConnTest["Test Connection"]
        TestDB --> GetVersion["Get SQLite Version"]
    end

    subgraph "Database Components"
        SchemaInit --> SQLiteDB[("SQLite Database\n(sesame.db)")]
        ConnTest --> SQLiteDB
        GetVersion --> SQLiteDB
        
        SQLiteDB --> PersistentContext["Persistent Context Module"]
        PersistentContext --> HTTPBot["HTTP Bot Pipeline"]
        PersistentContext --> WebRTCBot["WebRTC Bot Pipeline"]
    end
```

Sources: [server/sesame.py:264-311]()

### Testing Database Connection

The `test_db` command:
1. Initializes the database schema
2. Tests the connection
3. Retrieves and displays the SQLite version
4. Shows the absolute path to the database file

This command ensures that the database is correctly configured before running the application.

Sources: [server/sesame.py:264-311]()

## Running the Server

After configuration, the server can be launched using the `run` command:

```mermaid
flowchart TD
    subgraph "Server Execution"
        RunCmd["run command"] --> LoadEnv["Load .env file"]
        LoadEnv --> BuildCmd["Build Uvicorn command"]
        BuildCmd --> StartServer["Start FastAPI server"]
    end

    subgraph "Configuration Inputs"
        EnvFile[".env file"] --> LoadEnv
        HostOpt["--host option"] --> BuildCmd
        PortOpt["--port option"] --> BuildCmd 
        ReloadOpt["--reload option"] --> BuildCmd
    end

    subgraph "Server Components"
        StartServer --> FastAPI["FastAPI App\n(webapp.main:app)"]
        FastAPI --> HTTPPipeline["HTTP Pipeline"]
        FastAPI --> WebRTCPipeline["WebRTC Pipeline"]
    end
```

Sources: [server/sesame.py:319-363]()

### Server Options

The `run` command accepts several options:

| Option | Description | Default |
|--------|-------------|---------|
| `--host`, `-h` | Bind socket to this host | None (localhost) |
| `--port`, `-p` | Bind socket to this port | From `WEBAPP_PORT` or 7860 |
| `--reload/--no-reload` | Enable auto-reload | True |

These options allow for customization of how the server runs, which can be particularly useful during development.

Sources: [server/sesame.py:319-363]()

## Dependencies

The server has several key dependencies which are needed for proper configuration and operation:

```
fastapi==0.115.0
uvicorn==0.30.6
python-dotenv==1.0.1
sqlalchemy[aiosqlite]==2.0.35
pipecat-ai==0.0.50
```

These dependencies handle web framework functionality, server operations, environment variable management, database access, and integration with the Pipecat AI system.

Sources: [server/webapp/requirements.txt:2-9]()

## Configuration Flow Diagram

This diagram shows the complete server configuration process from initialization to running:

```mermaid
flowchart TD
    Start([Start]) --> InitCmd["sesame.py init"]
    
    InitCmd --> EnvFile[".env file"]
    InitCmd -->|Optional| TestDBCmd["sesame.py test_db"]
    
    TestDBCmd --> DB[("SQLite Database\n(sesame.db)")]
    
    EnvFile --> RunCmd["sesame.py run"]
    DB --> RunCmd
    
    RunCmd --> Server["FastAPI Server\n(webapp.main:app)"]
    
    Server --> HTTP["HTTP Pipeline\n(bot_pipeline.py)"]
    Server --> WebRTC["WebRTC Pipeline\n(bot_pipeline.py)"]
    
    HTTP --> GEMINI["Gemini Multimodal API"]
    WebRTC --> GEMINI
    WebRTC --> DAILY["Daily.co WebRTC API"]
    
    subgraph "Required Configuration"
        EnvFile
        GEMINI_KEY["GEMINI_API_KEY"]
        DATABASE_URL["DATABASE_URL"]
    end
    
    subgraph "Optional Configuration"
        DAILY_KEY["DAILY_API_KEY"]
        WEBAPP_PORT["WEBAPP_PORT"]
        HOST_OPTION["--host"]
        PORT_OPTION["--port"]
        RELOAD_OPTION["--reload"]
    end
    
    GEMINI_KEY --> EnvFile
    DATABASE_URL --> EnvFile
    DAILY_KEY --> EnvFile
    WEBAPP_PORT --> EnvFile
    
    HOST_OPTION --> RunCmd
    PORT_OPTION --> RunCmd
    RELOAD_OPTION --> RunCmd
```

Sources: [server/sesame.py:183-363]()

## Verification and Troubleshooting

To verify that your server is properly configured:

1. Check that your `.env` file contains all required variables
2. Run `python sesame.py test_db` to ensure database connectivity
3. Attempt to start the server with `python sesame.py run`

If issues occur during configuration:
- The CLI provides color-coded error messages to help identify problems
- Check for accurate API keys
- Ensure the database URL is correctly set
- Verify all required dependencies are installed

Sources: [server/sesame.py:264-311](), [server/sesame.py:30-63]()

---

# Page: Client Configuration

# Client Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/env.example](client/env.example)
- [server/sesame.py](server/sesame.py)

</details>



This document explains how to configure the client application for the Gemini Multimodal Live Demo. It covers setting up the necessary environment variables to connect the client-side React application to the FastAPI server. For server-side configuration, see [Server Configuration](#5.1).

## Overview

The client application requires minimal configuration through environment variables to establish proper connection with the server. Configuration primarily involves setting the server URL endpoint that the client will communicate with for both HTTP requests and WebRTC connections.

```mermaid
flowchart LR
    subgraph "Client Configuration"
        EnvLocal[".env.local file"]
        VITE_SERVER_URL["VITE_SERVER_URL environment variable"]
    end
    
    subgraph "Client Application"
        ReactApp["React App"]
        RTVIClient["RTVIClient"]
    end
    
    subgraph "Server"
        API["API Endpoints"]
        HTTPEndpoint["/api/bot/action"]
        WebRTCEndpoint["/connect"]
    end
    
    EnvLocal --> VITE_SERVER_URL
    VITE_SERVER_URL --> RTVIClient
    RTVIClient --> HTTPEndpoint
    RTVIClient --> WebRTCEndpoint
    RTVIClient --> ReactApp
```

Sources: [client/env.example:1](), [server/sesame.py:367-407]()

## Required Environment Variables

The client requires only one environment variable to function properly:

| Environment Variable | Purpose | Example Value |
|----------------------|---------|---------------|
| VITE_SERVER_URL | Defines the base URL for all API requests | http://127.0.0.1:7860/api |

This variable is used by the client's RTVIClient component to establish connections with the server for both HTTP and WebRTC communication modes.

Sources: [client/env.example:1]()

## Configuration Methods

### Manual Configuration

You can manually configure the client by creating a `.env.local` file in the client directory with the following content:

```
VITE_SERVER_URL=http://127.0.0.1:7860/api
```

Replace the port number (7860) if your server is running on a different port.

Sources: [client/env.example:1]()

### Automated Configuration

The repository provides a command-line utility to automate client configuration:

```mermaid
flowchart TD
    Start["Start init-client command"] --> CheckDir["Check for client directory"]
    CheckDir -- "Found" --> GetPort["Get server port from env or use default 7860"]
    CheckDir -- "Not found" --> PromptPath["Prompt for client directory path"]
    PromptPath --> ValidatePath["Validate directory exists"]
    ValidatePath -- "Invalid" --> PromptPath
    ValidatePath -- "Valid" --> GetPort
    GetPort --> ConstructURL["Construct server URL: http://127.0.0.1:{port}/api"]
    ConstructURL --> Confirm["Confirm configuration"]
    Confirm -- "Yes" --> WriteFile["Write .env.local file"]
    Confirm -- "No" --> Exit["Exit"]
    WriteFile --> Done["Configuration complete"]
```

Sources: [server/sesame.py:367-407]()

To use the automated configuration utility:

1. Navigate to the server directory
2. Run the following command:

```
python sesame.py init-client
```

This command will:
- Look for the client directory (default: "../client")
- Prompt you to specify a different path if not found
- Detect the correct server port (from environment or default 7860)
- Create a `.env.local` file with the proper VITE_SERVER_URL configuration

Sources: [server/sesame.py:367-407]()

## Configuration Impact on Client-Server Communication

The client configuration directly affects how the client application connects to the server:

```mermaid
sequenceDiagram
    participant "Client Config" as Config
    participant "RTVIClient" as Client
    participant "Server" as Server
    
    Note over Config: .env.local with VITE_SERVER_URL
    Config->>Client: Initialize with server URL
    
    Note over Client, Server: HTTP Mode (Text & Image Chat)
    Client->>Server: POST {VITE_SERVER_URL}/bot/action
    Server-->>Client: Response with RTVI events
    
    Note over Client, Server: WebRTC Mode (Voice, Camera, Screen)
    Client->>Server: POST {VITE_SERVER_URL}/connect (without /bot prefix)
    Server-->>Client: WebRTC connection parameters
    Client->>Server: Establish WebRTC connection
```

Sources: [client/env.example:1](), [server/sesame.py:390-391]()

## Troubleshooting Client Configuration

If the client cannot connect to the server, check the following:

1. Ensure the `.env.local` file exists in the client directory
2. Verify the VITE_SERVER_URL points to the correct host and port where the server is running
3. Check that the server is actually running and accessible
4. Confirm there are no network restrictions preventing the client from reaching the server

If you need to change the server port or host after initial configuration, simply update the `.env.local` file or run the `init-client` command again.

Sources: [server/sesame.py:367-407]()

## Relationship to Server Configuration

The client configuration must align with the server configuration. Specifically:

- The port in VITE_SERVER_URL must match the server's WEBAPP_PORT setting
- If the server is running on a different host than localhost, VITE_SERVER_URL must be updated accordingly

When using the `init-client` command, the configuration automatically detects the server's port from the environment, ensuring consistency between client and server settings.

Sources: [server/sesame.py:388-390]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [server/sesame.py](server/sesame.py)

</details>



This page provides technical instructions for setting up and running the Gemini Multimodal Live Demo. It covers prerequisites, environment setup, server and client configuration, and launching procedures. For a deeper understanding of the system architecture, see [System Architecture](#2).

## Prerequisites

Before setting up the application, you need:

### Required API Keys

| API Key | Purpose | Requirement |
|---------|---------|-------------|
| Gemini API Key | Powers all LLM and multimodal capabilities | Required |
| Daily API Key | Enables WebRTC voice, camera, and screenshare | Optional |

### Software Requirements

* Python 3.10, 3.11, or 3.12 (due to dependency constraints)
* Node.js and npm (for client application)
* Git (for cloning the repository)

Sources: [README.md:20-22]()

## Setup Flow

The following diagram illustrates the complete setup process:

```mermaid
flowchart TD
    subgraph "Setup Process"
        Clone["Clone Repository"] --> ServerSetup
        
        subgraph ServerSetup["Server Setup"]
            Python["Create Python venv"] --> 
            PythonDeps["pip install requirements"] -->
            SesameInit["sesame.py init"] -->
            APIKeys["Configure API Keys"] -->
            DBInit["Database Initialization"]
        end
        
        subgraph ClientSetup["Client Setup"]
            ClientOption{{"Setup Method"}}
            CLIOption["sesame.py init-client"]
            ManualOption["Manual .env.local creation"]
            ClientOption -->|"Option 1: CLI"| CLIOption
            ClientOption -->|"Option 2: Manual"| ManualOption
            CLIOption --> NPMInstall
            ManualOption --> NPMInstall
            NPMInstall["npm install"]
        end
        
        subgraph Startup["Application Startup"]
            ServerRun["sesame.py run"] --> ClientRun["npm run dev"]
            ClientRun --> Access["Access application in browser"]
        end
        
        ServerSetup --> ClientSetup
        ClientSetup --> Startup
    end
```

Sources: [README.md:18-72](), [server/sesame.py:183-407]()

## Server Setup

The server component requires Python and several initialization steps:

1. **Create Python virtual environment**:
   ```bash
   cd server
   python3.12 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Initialize the server configuration**:
   ```bash
   python sesame.py init
   ```
   
   This command will:
   - Prompt for Gemini API key (required)
   - Ask if you want to enable WebRTC features with Daily API key (optional)
   - Create a `.env` file with these configurations
   - Optionally test and initialize the SQLite database

3. **Verify database setup** (if not done during initialization):
   ```bash
   python sesame.py test_db
   ```

Sources: [README.md:24-39](), [server/sesame.py:183-259](), [server/sesame.py:264-311]()

## Server Components Initialization Flow

The following diagram shows how the server components are initialized during setup:

```mermaid
graph TD
    subgraph "Sesame CLI Tool"
        init["init() function"] -->|"Configure API keys"| env_update["handle_env_updates()"]
        init -->|"Optional"| test_db["test_db() function"]
        test_db -->|"Initialize schema"| db_init["default_session_factory.initialize_schema()"]
        run["run() function"] -->|"Start FastAPI"| uvicorn["uvicorn webapp.main:app"]
    end
    
    subgraph "Configuration Files"
        env[".env file"] 
        db["sesame.db (SQLite)"]
    end
    
    env_update --> env
    db_init --> db
    env --> uvicorn
    db --> uvicorn
```

Sources: [server/sesame.py:183-259](), [server/sesame.py:264-311](), [server/sesame.py:319-363]()

## Client Setup

The client application needs to be configured to connect to your server instance.

### Option 1: Using the Sesame CLI (Recommended)

From the server directory with your virtual environment activated:
```bash
python sesame.py init-client
```

This command will:
- Locate the client directory (default: `../client`)
- Create a `.env.local` file with the correct server URL
- Configure the client to connect to your server

### Option 2: Manual Configuration

1. Create the `.env.local` file:
   ```bash
   cd client
   cp env.example .env.local
   ```

2. Edit `.env.local` to set the server URL:
   ```
   VITE_SERVER_URL=http://127.0.0.1:7860/api
   ```
   
   Note: Ensure the port matches your server (default: 7860)

Sources: [README.md:42-61](), [server/sesame.py:366-407]()

## Running the Application

### Start the Server

```bash
cd server
source venv/bin/activate  # If not already activated
python sesame.py run
```

The server will start on port 7860 by default. Look for the log message:
```
Uvicorn running on http://127.0.0.1:7860 (Press CTRL+C to quit)
```

### Start the Client

In a new terminal window:
```bash
cd client
npm install  # Only needed first time
npm run dev
```

Visit the URL displayed in the terminal (typically http://localhost:5173) to access the application.

Sources: [README.md:63-73](), [server/sesame.py:319-363]()

## Application Components and Communication Flow

This diagram shows how client and server components interact:

```mermaid
graph TD
    subgraph "Client Components"
        RTVIClient["RTVIClient (ClientPage.tsx)"]
        ChatControls["ChatControls.tsx"]
        ChatMessages["ChatMessages.tsx"]
        LiveMessages["LiveMessages.tsx"]
    end
    
    subgraph "Server Endpoints"
        API["bots.py API Endpoints"]
        ActionEP["/action endpoint"]
        ConnectEP["/connect endpoint"]
    end
    
    subgraph "Server Pipelines"
        HTTPPipeline["HTTP Pipeline (bot_pipeline.py)"]
        WebRTCPipeline["WebRTC Pipeline (bot_pipeline.py)"]
        PersistentContext["persistent_context.py"]
        DB["sesame.db (SQLite)"]
    end
    
    ChatControls -->|"client.action()"| ActionEP
    ChatControls -->|"client.connect()"| ConnectEP
    ActionEP --> HTTPPipeline
    ConnectEP --> WebRTCPipeline
    HTTPPipeline --> PersistentContext
    WebRTCPipeline --> PersistentContext
    PersistentContext --> DB
    HTTPPipeline -->|"RTVI events"| RTVIClient
    WebRTCPipeline -->|"RTVI events"| RTVIClient
    RTVIClient --> ChatMessages
    RTVIClient --> LiveMessages
```

Sources: [README.md:87-117](), [README.md:118-166]()

## Communication Modes

The application supports three communication modes:

```mermaid
graph LR
    User(["User"]) --> Modes
    
    subgraph "Communication Modes"
        HTTPMode["HTTP Text & Image Mode<br>(bots/http/bot_pipeline.py)"]
        WSMode["WebSocket Voice Mode<br>(Ephemeral)"]
        WebRTCMode["WebRTC Mode<br>(bots/webrtc/bot_pipeline.py)"]
    end
    
    subgraph "API Endpoints"
        ActionEP["/api/bot/action"]
        ConnectEP["/api/bot/connect"]
    end
    
    HTTPMode --> ActionEP
    WSMode --> ConnectEP
    WebRTCMode --> ConnectEP
    
    ActionEP --> Gemini["Gemini Multimodal Live API"]
    ConnectEP --> Gemini
    ConnectEP --> Daily["Daily WebRTC API"]
```

Sources: [README.md:7-12](), [README.md:91-102]()

## Verification and Troubleshooting

After setup, verify:

1. Server starts without errors
2. Client connects to server successfully
3. You can send and receive messages in text mode
4. If configured, you can use voice mode (requires Daily API key)

### Common Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Server won't start | Python version mismatch | Ensure Python 3.10-3.12 is used |
| API key errors | Missing or invalid keys | Run `python sesame.py init` again |
| Database errors | Permissions or corruption | Delete `sesame.db` and run `test_db` |
| Client connection failure | Server URL mismatch | Check port in `.env.local` |
| Voice mode unavailable | Missing Daily API key | Configure Daily API key |

## Next Steps

After successful setup:

- Explore the different conversation modes in the UI
- Read [HTTP Pipeline](#3.1) for details on text and image conversations
- See [WebRTC Pipeline](#3.2) for information about voice and video features
- Check [Client Components](#4.1) to understand the frontend architecture
- Refer to [Server Configuration](#5.1) for advanced configuration options

Sources: [README.md:74-86]()

---

# Page: Running the Server

# Running the Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/sesame.py](server/sesame.py)
- [server/webapp/requirements.txt](server/webapp/requirements.txt)

</details>



This document provides detailed instructions for starting and configuring the FastAPI server component of the Gemini Multimodal Live Demo. The server handles communication with the client application and integrates with the Gemini Multimodal Live API for processing various types of input (text, image, audio, video).

For information about running the client application, see [Running the Client](#6.2).

## Prerequisites

Before running the server, ensure you have:

1. Set up the environment as described in [Server Configuration](#5.1)
2. Installed all required dependencies
3. Configured your API keys and database connection

```mermaid
flowchart TD
    A["Start"] --> B{"Check Prerequisites"}
    B -->|"Missing"| C["Run Setup"]
    B -->|"Complete"| D["Run Server"]
    
    C --> E["Initialize Environment"]
    E --> F["Set API Keys"]
    F --> G["Test Database"]
    G --> D
    
    D --> H{"Server Running?"}
    H -->|"Yes"| I["Access API Endpoints"]
    H -->|"No"| J["Troubleshoot"]
    J --> B
```

Sources: [server/sesame.py:319-363](), [server/sesame.py:30-63]()

## Server Requirements

The server component requires the following Python packages:

| Package | Version | Purpose |
|---------|---------|---------|
| fastapi | 0.115.0 | Web framework for building APIs |
| uvicorn | 0.30.6 | ASGI server for running FastAPI applications |
| python-dotenv | 1.0.1 | Loading environment variables from .env files |
| pipecat-ai | 0.0.50 | SDK for building real-time AI pipelines |
| sqlalchemy | 2.0.35 | ORM for database operations |
| python-multipart | 0.0.19 | Handling form data and file uploads |
| loguru | 0.7.2 | Logging utility |

Sources: [server/webapp/requirements.txt:1-11]()

## Running the Server with Sesame CLI

The project includes a command-line tool called `sesame.py` that simplifies server management. This tool handles environment configuration, database initialization, and server startup.

### Basic Usage

To start the server with default settings:

```bash
python sesame.py run
```

This command will:
1. Check if required environment variables are set
2. Start the FastAPI server using uvicorn
3. Use the default port (7860)
4. Enable auto-reload for development

Sources: [server/sesame.py:319-363]()

### Server Startup Flow

```mermaid
sequenceDiagram
    participant User
    participant Sesame["sesame.py run"]
    participant Env[".env File"]
    participant Uvicorn["Uvicorn ASGI"]
    participant FastAPI["FastAPI App"]
    participant Database["SQLite Database"]
    
    User->>Sesame: Execute run command
    Sesame->>Env: Load environment variables
    Sesame->>Sesame: Check required variables
    
    alt Missing environment variables
        Sesame-->>User: Error: Missing variables
    else All variables present
        Sesame->>Uvicorn: Start server with app_path="webapp.main:app"
        Uvicorn->>FastAPI: Load application
        FastAPI->>Database: Initialize connection
        FastAPI-->>Uvicorn: Ready to handle requests
        Uvicorn-->>Sesame: Server running
        Sesame-->>User: Display server information
    end
```

Sources: [server/sesame.py:319-363](), [server/sesame.py:65-75]()

### Command Line Options

The `run` command supports several options to customize server behavior:

| Option | Description | Default | Example |
|--------|-------------|---------|---------|
| `--host`, `-h` | Bind socket to this host | None (uses uvicorn default) | `--host 0.0.0.0` |
| `--port`, `-p` | Bind socket to this port | 7860 (from env or default) | `--port 8000` |
| `--reload/--no-reload` | Enable/disable auto-reload | `--reload` (enabled) | `--no-reload` |

Example with custom port and host:

```bash
python sesame.py run --host 0.0.0.0 --port 8080
```

Sources: [server/sesame.py:319-363]()

## Server Components and Architecture

When the server starts, it initializes several key components that handle different aspects of the application.

```mermaid
flowchart TD
    subgraph "Server Runtime"
        FastAPI["FastAPI Application\n(webapp.main:app)"]
        HTTP_Pipeline["HTTP Pipeline\n(bot_pipeline.py)"]
        WebRTC_Pipeline["WebRTC Pipeline\n(bot_pipeline.py + bot.py)"]
        DB_Context["Persistent Context\n(SQLAlchemy ORM)"]
        SQLite[(SQLite Database\nsesame.db)]
    end
    
    subgraph "External Services"
        Gemini["Gemini Multimodal\nLive API"]
        Daily["Daily WebRTC API"]
    end
    
    subgraph "Client Interface"
        API_Endpoints["API Endpoints\n(/action, /connect)"]
    end
    
    Sesame["sesame.py run"] --> FastAPI
    FastAPI --> API_Endpoints
    
    API_Endpoints --> HTTP_Pipeline
    API_Endpoints --> WebRTC_Pipeline
    
    HTTP_Pipeline --> DB_Context
    WebRTC_Pipeline --> DB_Context
    DB_Context --> SQLite
    
    HTTP_Pipeline --> Gemini
    WebRTC_Pipeline --> Gemini
    WebRTC_Pipeline --> Daily
```

Sources: [server/sesame.py:319-363]()

## Environment Configuration

The server relies on environment variables defined in the `.env` file. These variables include API keys, database connection details, and server configuration options.

### Required Environment Variables

The server requires the following environment variables to be set:

- `DATABASE_URL`: The SQLite database connection string
- `GEMINI_API_KEY`: API key for Google's Gemini Multimodal Live API
- `DAILY_API_KEY`: (Optional) API key for Daily.co WebRTC service

If these variables are not set, the server will fail to start and display an error message.

Sources: [server/sesame.py:30-63](), [server/sesame.py:182-258]()

## Troubleshooting

### Common Issues

1. **Missing Environment Variables**: If the server fails to start with an error about missing environment variables, run the initialization command:
   ```bash
   python sesame.py init
   ```

2. **Database Connection Issues**: To test the database connection separately:
   ```bash
   python sesame.py test_db
   ```

3. **Port Already in Use**: If the default port is already in use, specify a different port:
   ```bash
   python sesame.py run --port 8080
   ```

Sources: [server/sesame.py:183-258](), [server/sesame.py:264-311]()

## Verifying Server Operation

After starting the server, you should see output indicating that the server is running, with messages similar to:

```
Starting development server...
Application: webapp.main:app
Port: 7860
Reload: enabled

Press CTRL+C to stop the server
```

The server is ready when you see Uvicorn's "Started server process" message.

Sources: [server/sesame.py:346-354]()

## Stopping the Server

To stop the server, press `CTRL+C` in the terminal where it's running. The server will gracefully shut down and release all resources.

Sources: [server/sesame.py:358-362]()

---

# Page: Running the Client

# Running the Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client/env.example](client/env.example)

</details>



This document provides comprehensive instructions for setting up and running the client application for the Gemini Multimodal Live Demo. For information about running the server component, see [Running the Server](#6.1).

## Prerequisites

Before running the client application, ensure you have the following:

1. Node.js and npm installed on your system
2. The server component properly configured and running (see [Running the Server](#6.1))
3. A note of the port where the server is running (default is 7860)

Sources: [README.md:19-41]()

## Client Configuration

The client requires proper configuration to communicate with the server. You have two options to set up the client environment:

### Option 1: Using the Sesame CLI (Recommended)

If you've already set up the server, you can use the Sesame CLI to configure the client:

1. Make sure you're in the `server` directory
2. Run the following command:
   ```bash
   python sesame.py init-client
   ```

This automatically creates a `.env.local` file in the client directory with the correct server URL configuration.

### Option 2: Manual Configuration

Alternatively, you can manually configure the client:

1. Navigate to the client directory:
   ```bash
   cd client
   ```
2. Create a `.env.local` file by copying the example file:
   ```bash
   cp env.example .env.local
   ```
3. Open the `.env.local` file and verify the server URL configuration:
   ```
   VITE_SERVER_URL=http://127.0.0.1:7860/api
   ```
   Make sure the port number (7860) matches the port where your server is running.

Sources: [README.md:42-61](), [client/env.example:1]()

## Client Setup Flow

```mermaid
flowchart TD
    Start([Start]) --> ServerRunning{"Is server running?"}
    ServerRunning -->|No| RunServer["Run server first\n(see Running the Server)"]
    ServerRunning -->|Yes| ConfigMethod{"Configuration method?"}
    
    ConfigMethod -->|Automated| SesameInit["Run 'python sesame.py init-client'\nin server directory"]
    ConfigMethod -->|Manual| ManualConfig["1. cd client\n2. cp env.example .env.local\n3. Edit .env.local if needed"]
    
    SesameInit --> EnvFileCreated["'.env.local' created in\nclient directory"]
    ManualConfig --> EnvFileCreated
    
    EnvFileCreated --> VerifyPortNumber["Verify server port in\nVITE_SERVER_URL setting"]
    VerifyPortNumber --> ClientReady["Client environment\nproperly configured"]
```

Sources: [README.md:42-61](), [client/env.example:1]()

## Running the Client

Once the client is properly configured, follow these steps to run the application:

1. Open a new terminal window (separate from the terminal running the server)
2. Navigate to the client directory:
   ```bash
   cd client
   ```
3. Install dependencies (if not done already):
   ```bash
   npm install
   ```
4. Start the development server:
   ```bash
   npm run dev
   ```
5. The terminal will display a URL (typically http://localhost:5173)
6. Open the displayed URL in your web browser

Sources: [README.md:63-73]()

## Client Architecture

The client application is a React application that communicates with the server using the Pipecat SDK's RTVIClient. The client supports multiple communication modes including HTTP text/image chat and WebRTC voice/camera/screenshare.

### Key Components

```mermaid
graph TD
    subgraph "Client Application"
        ClientPage["ClientPage.tsx\n(Creates RTVIClient)"]
        ChatControls["ChatControls.tsx\n(User input handling)"]
        ChatMessages["ChatMessages.tsx\n(Displays message history)"]
        LiveMessages["LiveMessages.tsx\n(Shows real-time messages)"]
        BotReadyAudio["BotReadyAudio.tsx\n(Audio handling)"]
        
        ClientPage --> ChatControls
        ClientPage --> ChatMessages
        ClientPage --> LiveMessages
        ClientPage --> BotReadyAudio
    end
    
    subgraph "Server Communication"
        RTVIClient["RTVIClient\n(Pipecat SDK)"]
        HTTP["HTTP Mode\n(/action endpoint)"]
        WebRTC["WebRTC Mode\n(/connect endpoint)"]
        
        RTVIClient --> HTTP
        RTVIClient --> WebRTC
    end
    
    ClientPage --> RTVIClient
    ChatControls -->|"client.action()"| RTVIClient
    ChatControls -->|"client.connect()"| RTVIClient
```

Sources: [README.md:104-117]()

### Client-Server Communication Flow

The client communicates with the server using two main methods:

1. **HTTP Chat Mode**: Uses `client.action()` to send text and image messages in a single-turn conversation pattern.
2. **WebRTC Voice Mode**: Uses `client.connect()` to establish a real-time connection for voice, camera, and screenshare in a multi-turn conversation pattern.

```mermaid
sequenceDiagram
    participant UI as "User Interface"
    participant Client as "RTVIClient"
    participant Server as "Server API"
    participant Bot as "Bot Pipeline"
    
    Note over UI, Client: HTTP Text & Image Chat Mode
    
    UI->>Client: User sends text/image message
    Client->>Server: client.action() → POST /api/bot/action
    Server->>Bot: Process message with Gemini API
    Bot->>Server: Response
    Server->>Client: RTVI events
    Client->>UI: Update UI with response
    
    Note over UI, Client: WebRTC Voice/Camera Mode
    
    UI->>Client: User switches to voice mode
    Client->>Server: client.connect() → POST /api/bot/connect
    Server->>Bot: Start bot_launch() process
    Server->>Client: WebRTC connection details
    Client->>UI: Establish WebRTC connection
    
    loop Real-time interaction
        UI->>Client: User speaks or shares camera
        Client->>Server: Stream media through WebRTC
        Server->>Bot: Process streams with Gemini API
        Bot->>Server: Generate responses
        Server->>Client: Send responses through WebRTC
        Client->>UI: Display/play bot responses
    end
```

Sources: [README.md:118-165]()

## Event Handling

The client application uses the `useRTVIClientEvent` hook to handle various events from the server. These event handlers are set up in different components:

| Component | Event Handling Responsibility |
|-----------|-------------------------------|
| BotReadyAudio.tsx | Handles audio-related events |
| ChatControls.tsx | Manages user input and mode switching events |
| ChatMessages.tsx | Processes and displays message events |
| LiveMessages.tsx | Handles real-time message events during voice mode |

Sources: [README.md:111-117]()

## Troubleshooting

### Common Issues

1. **Client can't connect to server**:
   - Verify that the server is running
   - Check that the port number in `.env.local` matches the server's port
   - Ensure your firewall isn't blocking the connection

2. **WebRTC mode not working**:
   - Verify that you have configured the Daily API key on the server
   - Check browser permissions for microphone and camera access
   - Ensure you are using a WebRTC-compatible browser (Chrome, Firefox, Edge)

3. **Blank screen or client errors**:
   - Check the browser console for error messages
   - Verify that all npm dependencies are installed
   - Try clearing your browser cache

If problems persist, ensure both server and client are running in separate terminal windows and all configurations are correct.

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [server/webapp/requirements.txt](server/webapp/requirements.txt)

</details>



This document provides comprehensive documentation of the API endpoints and interfaces used in the Gemini Multimodal Live Demo application. It covers both HTTP endpoints and WebRTC interfaces that allow developers to interact with the application's chat functionality and AI capabilities.

For information about system architecture, see [System Architecture](#2).

For details on client-server communication patterns, see [Client-Server Communication](#2.1).

## HTTP API Endpoints

The application exposes two primary API endpoints that handle different types of communication with the Gemini Multimodal Live API.

```mermaid
graph TD
    Client["Client Application"] -->|"POST /api/bot/action"| ActionEndpoint["Action Endpoint"]
    Client -->|"POST /api/bot/connect"| ConnectEndpoint["Connect Endpoint"]
    
    ActionEndpoint -->|"Execute RTVI actions"| HTTPPipeline["HTTP Bot Pipeline"]
    ConnectEndpoint -->|"Start bot process"| BotLaunch["bot_launch() Function"]
    
    HTTPPipeline -->|"Process with Gemini"| GeminiAPI["Gemini Multimodal API"]
    BotLaunch -->|"Launch"| WebRTCPipeline["WebRTC Bot Pipeline"]
    WebRTCPipeline -->|"Process with Gemini"| GeminiAPI
    
    HTTPPipeline -->|"Store/retrieve"| PersistentContext["Persistent Context"]
    WebRTCPipeline -->|"Store/retrieve"| PersistentContext
    PersistentContext -->|"Read/write"| SQLiteDB["sesame.db"]
```

*HTTP API Endpoints Overview*

Sources: [server/webapp/api/bots.py](), [server/bots/http/bot_pipeline.py](), [server/bots/webrtc/bot.py](), [README.md:92-96]()

### `/api/bot/action` Endpoint

This endpoint handles single-turn conversations through HTTP requests, allowing clients to send text and image messages to the Gemini API.

**Endpoint Details:**
- **URL**: `/api/bot/action`
- **Method**: POST
- **Content-Type**: application/json

**Request Payload:**

The request payload follows the RTVI (Real-Time Voice Interface) action format:

```json
{
  "conversation_id": "59b50d76-a275-4293-b77f-34d8541cca8a",
  "actions": [
    {
      "label": "rtvi-ai",
      "type": "action",
      "data": {
        "service": "llm",
        "action": "append_to_messages",
        "arguments": [
          {
            "name": "messages",
            "value": [
              {
                "role": "user",
                "content": [
                  {
                    "type": "text",
                    "text": "Say \"success\""
                  }
                ]
              }
            ]
          }
        ]
      },
      "id": "7fb7ad3c"
    }
  ]
}
```

**Response:**

The response includes RTVI events generated by the server in response to the action, such as model responses or system state updates.

**Implementation Notes:**
- Each request is processed by the HTTP pipeline defined in `bot_pipeline.py`
- Conversation history is maintained in the SQLite database through the Persistent Context system
- The endpoint supports multimodal content including text and images

Sources: [server/webapp/api/bots.py](), [server/bots/http/bot_pipeline.py](), [README.md:118-155]()

### `/api/bot/connect` Endpoint

This endpoint establishes a WebRTC connection for real-time voice, camera, and screenshare conversations with the AI.

**Endpoint Details:**
- **URL**: `/api/bot/connect`
- **Method**: POST
- **Content-Type**: application/json

**Request Payload:**

The request includes information needed to establish a WebRTC connection, including conversation ID and connection parameters.

**Response:**

The endpoint returns connection details that the client uses to establish the WebRTC session.

**Implementation Notes:**
- The endpoint triggers the `bot_launch()` function in `bot.py` to start a dedicated bot process
- The bot process runs the WebRTC pipeline defined in `bot_pipeline.py`
- Uses Daily.co WebRTC service for handling the media connections
- Supports multi-turn conversations with persistent context

Sources: [server/webapp/api/bots.py](), [server/bots/webrtc/bot.py](), [server/bots/webrtc/bot_pipeline.py](), [README.md:157-166]()

## RTVI Data Structures

The application uses the Pipecat RTVI (Real-Time Voice Interface) standard for client-server communication. Understanding these data structures is essential for working with the API.

```mermaid
classDiagram
    class RTVIAction {
        +string label
        +string type
        +object data
        +string id
    }
    
    class ActionData {
        +string service
        +string action
        +array arguments
    }
    
    class Argument {
        +string name
        +any value
    }
    
    class RTVIEvent {
        +string type
        +object data
        +string id
        +string action_id
    }
    
    class EventData {
        +string service
        +string event
        +object payload
    }
    
    RTVIAction --> ActionData: contains
    ActionData --> Argument: has many
    RTVIEvent --> EventData: contains
```

*RTVI Data Structure Overview*

Sources: [README.md:124-154]()

### RTVI Actions

Actions are requests sent from the client to the server to perform operations. The standard format is:

| Field | Type | Description |
|-------|------|-------------|
| `label` | string | Identifier for the target service (e.g., "rtvi-ai") |
| `type` | string | Always "action" for requests |
| `data` | object | Contains service, action, and arguments |
| `id` | string | Unique identifier for the action |

The `data` object contains:
- `service`: The service to use (e.g., "llm")
- `action`: The operation to perform (e.g., "append_to_messages")
- `arguments`: Array of name-value pairs for the operation

Sources: [README.md:124-154]()

### RTVI Events

Events are responses sent from the server to the client based on actions or internal state changes:

| Field | Type | Description |
|-------|------|-------------|
| `type` | string | Event type (e.g., "event") |
| `data` | object | Event payload including service and event information |
| `id` | string | Unique identifier for the event |
| `action_id` | string | ID of the action that triggered this event (if applicable) |

Sources: [client/src/components/ClientPage.tsx](), [client/src/components/ChatControls.tsx](), [README.md:111-117]()

## WebRTC Interface

The WebRTC interface enables real-time, multi-turn conversations with audio, video, and screen sharing capabilities.

```mermaid
sequenceDiagram
    participant Client as RTVIClient
    participant Server as FastAPI Server
    participant BotLaunch as bot_launch()
    participant Pipeline as WebRTC Pipeline
    participant Daily as Daily.co WebRTC API
    participant Gemini as Gemini Multimodal API
    
    Client->>Server: POST /api/bot/connect
    Server->>BotLaunch: Initialize bot process
    BotLaunch->>Pipeline: Create bot pipeline
    Pipeline->>Daily: Set up WebRTC session
    Daily-->>Pipeline: Session details
    Pipeline-->>Server: Connection information
    Server-->>Client: WebRTC connection details
    
    Client->>Daily: Establish WebRTC connection
    
    loop Streaming session
        Client->>Daily: Stream media (audio/video/screen)
        Daily->>Pipeline: Forward media streams
        Pipeline->>Gemini: Process with Gemini API
        Gemini-->>Pipeline: Generate responses
        Pipeline->>Daily: Stream response media
        Daily->>Client: Deliver response media
    end
    
    Client->>Daily: Disconnect
    Daily->>Pipeline: End session
    Pipeline->>BotLaunch: Clean up resources
```

*WebRTC Connection Flow*

Sources: [server/bots/webrtc/bot.py](), [server/bots/webrtc/bot_pipeline.py](), [README.md:157-166]()

### Connection Initiation

To establish a WebRTC connection:

1. The client calls the `client.connect()` method
2. This triggers a POST request to the `/api/bot/connect` endpoint
3. The server starts a dedicated bot process via `bot_launch()`
4. The WebRTC pipeline is initialized with the appropriate Gemini model
5. Connection details are returned to the client for establishing the WebRTC session

**Implementation Notes:**
- Uses Daily.co's WebRTC service for managing media connections
- Handles multiple media types (audio, video, screen share)
- Processes media streams through the Gemini Multimodal Live API

Sources: [server/webapp/api/bots.py](), [server/bots/webrtc/bot.py](), [README.md:157-166]()

### Media Stream Handling

The WebRTC pipeline supports the following media streams:

| Stream Type | Direction | Description |
|-------------|-----------|-------------|
| Audio | Client → Server | User's voice input processed by Gemini |
| Audio | Server → Client | AI-generated voice responses |
| Video | Client → Server | User's camera feed processed by Gemini |
| Video | Server → Client | AI-generated visual responses (if applicable) |
| Screen | Client → Server | User's screen share processed by Gemini |

Sources: [server/bots/webrtc/bot_pipeline.py](), [README.md:10-12]()

## Client Integration Examples

Examples of how a client application can integrate with the API endpoints:

### Using the `/action` Endpoint

```javascript
// Example of sending a text message using the action endpoint
async function sendTextMessage(text, conversationId) {
  const response = await fetch('/api/bot/action', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      conversation_id: conversationId,
      actions: [
        {
          label: 'rtvi-ai',
          type: 'action',
          data: {
            service: 'llm',
            action: 'append_to_messages',
            arguments: [
              {
                name: 'messages',
                value: [
                  {
                    role: 'user',
                    content: [
                      {
                        type: 'text',
                        text: text
                      }
                    ]
                  }
                ]
              }
            ]
          },
          id: generateUniqueId()
        }
      ]
    })
  });
  
  return await response.json();
}
```

### Establishing a WebRTC Connection

```javascript
// Example of initiating a WebRTC connection
async function connectToWebRTC(conversationId) {
  // Using RTVIClient from Pipecat SDK
  const client = new RTVIClient({
    serverUrl: 'http://127.0.0.1:7860/api'
  });
  
  // Connect to WebRTC session
  await client.connect({
    conversationId: conversationId,
    audio: true,
    video: true,
    screen: false
  });
  
  // Set up event handlers
  client.addEventListener('event', handleRTVIEvent);
  
  return client;
}
```

Sources: [client/src/components/ClientPage.tsx](), [client/src/components/ChatControls.tsx](), [README.md:106-110]()

## Dependencies and Requirements

The API implementation relies on the following key dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| pipecat-ai | 0.0.50 | Core SDK for building AI pipelines |
| fastapi | 0.115.0 | API framework |
| uvicorn | 0.30.6 | ASGI server |
| sqlalchemy | 2.0.35 | ORM for database operations |
| python-dotenv | 1.0.1 | Environment variable loading |

Sources: [server/webapp/requirements.txt]()

---

This API reference covers the main endpoints and interfaces provided by the Gemini Multimodal Live Demo application. For implementation details, refer to the source code in the GitHub repository.

---

# Page: HTTP Endpoints

# HTTP Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides detailed information about the HTTP endpoints in the Gemini Multimodal Live Demo. These endpoints serve as the communication interface between client applications and the server-side bot processing pipelines. For information about the WebRTC interface, see [WebRTC Interface](#7.2).

## Endpoints Overview

The Gemini Multimodal Live Demo exposes two primary HTTP endpoints:

1. `/api/bot/action` - Handles text and image-based chat interactions in HTTP mode
2. `/api/bot/connect` - Establishes WebRTC connections for voice, camera, and screenshare mode

```mermaid
graph TD
    subgraph "Client Application"
        RTVIClient["RTVIClient"]
        Client["React Components"]
    end
    
    subgraph "Server FastAPI Endpoints"
        ActionEndpoint["/api/bot/action"]
        ConnectEndpoint["/api/bot/connect"]
    end
    
    subgraph "Server Processing Pipelines"
        HTTPPipeline["HTTP Bot Pipeline"]
        WebRTCBotLaunch["bot_launch() Function"]
    end
    
    subgraph "Storage"
        PersistentContext["PersistentContext"]
        SQLiteDB["sesame.db (SQLite)"]
    end
    
    Client -->|"client.action()"| RTVIClient
    Client -->|"client.connect()"| RTVIClient
    
    RTVIClient -->|"POST request"| ActionEndpoint
    RTVIClient -->|"POST request"| ConnectEndpoint
    
    ActionEndpoint --> HTTPPipeline
    ConnectEndpoint --> WebRTCBotLaunch
    
    HTTPPipeline --> PersistentContext
    WebRTCBotLaunch --> PersistentContext
    
    PersistentContext --> SQLiteDB
```

Sources: [README.md:92-96](), [README.md:118-165]()

## `/api/bot/action` Endpoint

### Purpose
This endpoint enables single-turn HTTP conversations where the client sends a request containing an RTVI action and receives RTVI events in response.

### Endpoint Details
- **URL**: `/api/bot/action`
- **HTTP Method**: POST
- **Implementation**: Defined in [webapp/api/bots.py]()

### Request Format
The request payload must contain a valid RTVI action object:

```
{
  "conversation_id": "<UUID>",
  "actions": [
    {
      "label": "rtvi-ai",
      "type": "action",
      "data": {
        "service": "llm",
        "action": "append_to_messages",
        "arguments": [
          {
            "name": "messages",
            "value": [
              {
                "role": "user",
                "content": [
                  {
                    "type": "text",
                    "text": "<user message>"
                  }
                  // Can also include image content
                ]
              }
            ]
          }
        ]
      },
      "id": "<action_id>"
    }
  ]
}
```

Key components:
- `conversation_id`: Uniquely identifies the conversation
- `actions`: Array of RTVI actions to execute
- `action.data.service`: Service to use (typically "llm")
- `action.data.action`: Type of action (typically "append_to_messages")
- `action.data.arguments`: Content payload including messages

### Response Format
The endpoint returns RTVI events generated by the bot pipeline, which may include:
- Message content events
- Thinking/processing events
- Done events

### Processing Flow

```mermaid
sequenceDiagram
    participant Client as "Client (RTVIClient)"
    participant APIEndpoint as "/api/bot/action"
    participant BotPipeline as "HTTP Bot Pipeline"
    participant Gemini as "Gemini API"
    participant DB as "PersistentContext/SQLite"
    
    Client->>APIEndpoint: POST with RTVI action
    APIEndpoint->>BotPipeline: Forward action
    
    BotPipeline->>DB: Retrieve conversation history
    DB-->>BotPipeline: Return history
    
    BotPipeline->>Gemini: Process with Gemini API
    Gemini-->>BotPipeline: Generate response
    
    BotPipeline->>DB: Store updated conversation
    
    BotPipeline-->>APIEndpoint: Return RTVI events
    APIEndpoint-->>Client: Return response
```

Sources: [README.md:118-155](), [README.md:98-100]()

### Client Usage
The client application calls this endpoint using the `RTVIClient.action()` method:

```typescript
// Called from sendTextMessage() in client/src/components/ChatControls.tsx
client.action({
  service: 'llm',
  action: 'append_to_messages',
  arguments: [{
    name: 'messages',
    value: [
      {
        role: 'user',
        content: [
          {
            type: 'text',
            text: 'user message here'
          }
        ]
      }
    ]
  }]
});
```

Sources: [README.md:106-109]()

## `/api/bot/connect` Endpoint

### Purpose
This endpoint establishes a WebRTC connection for real-time voice, camera, and screenshare conversations. Unlike the `/action` endpoint which handles single-turn conversations, this endpoint initiates a persistent connection for multi-turn interactions.

### Endpoint Details
- **URL**: `/api/bot/connect`
- **HTTP Method**: POST
- **Implementation**: Defined in [webapp/api/bots.py]()

### Request Format
The request includes connection parameters and metadata:

```
{
  "conversation_id": "<UUID>",
  "connection_type": "webrtc",
  "parameters": {
    // Daily.co session parameters
  }
}
```

### Processing Flow

```mermaid
sequenceDiagram
    participant Client as "Client (RTVIClient)"
    participant ConnectEndpoint as "/api/bot/connect"
    participant BotLaunch as "bot_launch() Function"
    participant WebRTCPipeline as "WebRTC Bot Pipeline"
    participant Daily as "Daily.co WebRTC Service"
    participant DB as "PersistentContext/SQLite"
    
    Client->>ConnectEndpoint: POST connect request
    ConnectEndpoint->>BotLaunch: Start bot process
    
    BotLaunch->>WebRTCPipeline: Initialize pipeline
    WebRTCPipeline->>Daily: Establish WebRTC connection
    
    WebRTCPipeline->>DB: Initialize/retrieve conversation
    DB-->>WebRTCPipeline: Return conversation context
    
    WebRTCPipeline-->>Daily: Join WebRTC room
    Daily-->>Client: Complete WebRTC connection
    
    ConnectEndpoint-->>Client: Return connection details
    
    loop While connected
        Client->>Daily: Stream media (audio/video)
        Daily->>WebRTCPipeline: Forward media streams
        WebRTCPipeline->>WebRTCPipeline: Process with Gemini API
        WebRTCPipeline->>DB: Update conversation
        WebRTCPipeline->>Daily: Send responses
        Daily->>Client: Deliver bot responses
    end
```

Sources: [README.md:157-165]()

### Client Usage
The client application initiates a WebRTC connection using the `RTVIClient.connect()` method:

```typescript
// Called from handleSwitchToVoiceMode() in client/src/components/ChatControls.tsx
client.connect({
  type: 'webrtc',
  parameters: {
    // WebRTC connection parameters
  }
});
```

Sources: [README.md:106-110]()

## Technical Implementation Details

### HTTP Pipeline
The single-turn HTTP pipeline is defined in [bots/http/bot_pipeline.py]() and processes requests to the `/action` endpoint. This pipeline:

1. Receives RTVI actions from the client
2. Retrieves conversation history from the persistent context system
3. Processes the request using the Gemini Multimodal Live API
4. Stores updated conversation data
5. Returns RTVI events to the client

Sources: [README.md:98-100]()

### WebRTC Pipeline
The WebRTC pipeline is defined in [bots/webrtc/bot_pipeline.py]() and handles connections initiated through the `/connect` endpoint. The bot process is started by the `bot_launch()` function in [bots/webrtc/bot.py]().

Unlike the HTTP pipeline, the WebRTC pipeline:
- Maintains a persistent connection
- Handles streaming media (audio, video, screen)
- Supports real-time, multi-turn conversations

Sources: [README.md:102-165]()

### Persistent Storage
Both endpoints interact with the persistent context system implemented in [bots/persistent_context.py]() to store conversation data in a SQLite database (sesame.db).

Sources: [README.md:82-86]()

## Summary

The HTTP endpoints in the Gemini Multimodal Live Demo serve as the interface between client applications and server-side bot processing:

| Endpoint | Purpose | Mode | Implementation |
|---------|---------|------|----------------|
| `/api/bot/action` | Text and image chat | HTTP single-turn | [bots/http/bot_pipeline.py]() |
| `/api/bot/connect` | Voice, camera, and screenshare | WebRTC multi-turn | [bots/webrtc/bot_pipeline.py]() |

These endpoints enable different interaction patterns while sharing the same persistent context system, allowing for flexible and multimodal AI conversations.

---

# Page: WebRTC Interface

# WebRTC Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a technical overview of the WebRTC interface in the Gemini Multimodal Live Demo. The WebRTC interface enables real-time, multi-turn conversations with voice, camera, and screenshare capabilities, designed for production use cases requiring low-latency audio and video communication with the Gemini Multimodal Live API.

For information about text and image chat using HTTP, see [HTTP Endpoints](#7.1).

## Purpose and Integration

The WebRTC interface serves as one of three communication modes in the system, specifically optimized for real-time audio/video interaction:

| Communication Mode | Use Case | Implementation |
|-------------------|----------|----------------|
| HTTP | Text and image chat | Single-turn conversations |
| WebSocket | Ephemeral voice mode | Prototyping voice applications |
| WebRTC | Voice, camera, and screenshare | Production-ready multi-turn conversations |

WebRTC was chosen for its specialized design for low-latency media streaming, making it suitable for production applications requiring real-time interaction.

Sources: [README.md:10-16]()

## Architecture Overview

The WebRTC interface integrates multiple components to establish real-time communication between client and server:

```mermaid
graph TB
    subgraph "Client-Side"
        RTVIClient["RTVIClient"]
        ClientConnect["client.connect()"]
    end

    subgraph "Server-Side"
        ConnectEndpoint["/connect endpoint"]
        BotLaunch["bot_launch()"]
        WebRTCPipeline["WebRTC Pipeline"]
        PersistentContext["PersistentContext"]
    end

    subgraph "External Services"
        Daily["Daily.co WebRTC Service"]
        Gemini["Gemini Multimodal Live API"]
    end

    subgraph "Storage"
        SQLiteDB["sesame.db"]
    end

    ClientConnect --> ConnectEndpoint
    ConnectEndpoint --> BotLaunch
    BotLaunch --> WebRTCPipeline
    WebRTCPipeline --> Daily
    WebRTCPipeline --> Gemini
    WebRTCPipeline --> PersistentContext
    PersistentContext --> SQLiteDB
    Daily --> RTVIClient
```

Sources: [README.md:157-165](), [README.md:77-85]()

## Connection Flow

The WebRTC connection process follows a defined sequence to establish bidirectional communication:

```mermaid
sequenceDiagram
    participant Client as "RTVIClient (Browser)"
    participant API as "/connect Endpoint"
    participant BotLaunch as "bot_launch()"
    participant Pipeline as "WebRTC Pipeline"
    participant Daily as "Daily.co Service"
    participant Gemini as "Gemini Multimodal API"
    participant DB as "sesame.db"

    Client->>API: POST /connect
    API->>BotLaunch: Start bot process
    BotLaunch->>Pipeline: Initialize pipeline
    BotLaunch->>Daily: Create/join Daily room
    Daily-->>Client: Return WebRTC connection details
    Client->>Daily: Establish WebRTC connection
    
    note over Client, Daily: Connection Established

    loop Media Streaming
        Client->>Pipeline: Stream audio/video/screen
        Pipeline->>Gemini: Process media
        Gemini-->>Pipeline: Generate response
        Pipeline->>Client: Stream response
        Pipeline->>DB: Store conversation context
    end
```

Sources: [README.md:158-165]()

## Client-Side Implementation

The client-side implementation uses the Pipecat SDK's RTVIClient to manage WebRTC connections:

```mermaid
graph TD
    subgraph "Client Components"
        ClientPage["ClientPage.tsx\n(creates RTVIClient)"]
        ChatControls["ChatControls.tsx\n(handleSwitchToVoiceMode)"]
        EventHandlers["RTVI Event Handlers"]
    end

    ClientPage --> |"instantiates"| RTVIClient["RTVIClient"]
    ChatControls --> |"calls"| ClientConnect["client.connect()"]
    RTVIClient --> |"emits events to"| EventHandlers
```

The WebRTC connection is initiated when a user switches to voice mode, calling `client.connect()` from the `handleSwitchToVoiceMode()` function in ChatControls.tsx. Various components handle RTVI events from the established connection using the `useRTVIClientEvent` hook.

Sources: [README.md:104-117]()

## Server-Side Implementation

The server handles the WebRTC connection through several key components:

### Connect Endpoint

The `/connect` endpoint in the FastAPI server handles connection requests and launches the bot process:

```mermaid
graph LR
    ConnectEndpoint["/connect in webapp/api/bots.py"] --> BotLaunch["bot_launch() in bots/webrtc/bot.py"]
    BotLaunch --> WebRTCPipeline["bot_pipeline.py in bots/webrtc"]
```

### WebRTC Bot Pipeline

The WebRTC bot pipeline is a Pipecat pipeline that:
1. Establishes a WebRTC connection with the client via Daily.co
2. Processes incoming media streams (audio, video, screen)
3. Sends media to the Gemini Multimodal Live API
4. Streams responses back to the client
5. Maintains conversation context in the database

Sources: [README.md:102-103](), [README.md:158-165]()

## Data Flow and Persistent Context

WebRTC mode supports multi-turn conversations with persistent context:

```mermaid
graph TD
    subgraph "Media Flow"
        ClientMedia["Client Media\n(Audio/Video/Screen)"]
        ServerProcessing["WebRTC Pipeline Processing"]
        GeminiAPI["Gemini Multimodal Processing"]
        ResponseGeneration["AI Response Generation"]
        ClientDisplay["Client Response Display"]
    end

    subgraph "Persistent Context"
        ConversationState["Conversation State"]
        DatabaseStorage["SQLite Database (sesame.db)"]
    end

    ClientMedia --> ServerProcessing
    ServerProcessing --> GeminiAPI
    GeminiAPI --> ResponseGeneration
    ResponseGeneration --> ClientDisplay
    
    ServerProcessing --> ConversationState
    ConversationState --> DatabaseStorage
    DatabaseStorage --> ConversationState
    ConversationState --> GeminiAPI
```

The WebRTC mode stores conversation history in a SQLite database, allowing for multi-turn context to be maintained across interaction sessions. The storage is implemented by the PersistentContext module in `bots/persistent_context.py`.

Sources: [README.md:77-85]()

## Configuration Requirements

To use the WebRTC interface, specific configuration is required:

1. A Gemini API key for accessing the Gemini Multimodal Live API
2. A Daily API key for the WebRTC service
3. Server configuration in the `.env` file
4. Client configuration in the `.env.local` file pointing to the server address

The WebRTC functionality can be tested by following these steps:
1. Start the server with `python sesame.py run`
2. Start the client with `npm run dev`
3. In the client UI, switch to voice mode to initiate a WebRTC connection

Sources: [README.md:20-23](), [README.md:34-40](), [README.md:56-61]()

## Technical Limitations and Considerations

When using the WebRTC interface, be aware of these technical considerations:

1. WebRTC connections require proper firewall and network settings to work correctly
2. The Daily.co service has usage limits based on your account tier
3. All conversation data is stored in plain text in the SQLite database and is not secured for privacy
4. For development purposes, you may need to accept self-signed certificates in your browser

Sources: [README.md:84-85]()