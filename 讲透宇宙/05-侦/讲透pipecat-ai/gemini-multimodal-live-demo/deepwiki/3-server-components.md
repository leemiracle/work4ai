<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/gemini-multimodal-live-demo · page 3 Server Components · fetched 2026-11-25 -->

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

