<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/gemini-multimodal-live-demo · page 2 System Architecture · fetched 2026-11-25 -->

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

