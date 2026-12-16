<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/gemini-webrtc-web-simple · page 2 Architecture · fetched 2026-11-25 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [server/server.py](server/server.py)
- [src/app.ts](src/app.ts)

</details>



## Purpose and Scope

This document outlines the overall system architecture of the Gemini WebRTC Web Simple project, a voice AI application that enables real-time conversation with Google's Gemini AI models. We cover the high-level architectural design, communication flow, component interactions, and deployment considerations.

For detailed information about specific components:
- Client-side implementation details, see [Client Architecture](#2.1)
- Server-side implementation details, see [Server Architecture](#2.2) 
- Pipecat pipeline processing details, see [Pipeline Architecture](#2.3)

## System Overview

The Gemini WebRTC Web Simple project implements a "smart proxy" architecture pattern:

1. The web client sends/receives audio and events using WebRTC
2. The server-side Pipecat pipeline processes and relays audio to the Gemini Multimodal Live API
3. AI responses are sent back through the same pipeline to the client

This design provides lower latency and better resilience for real-world users compared to direct WebSocket connections to AI APIs.

### High-Level Architecture Diagram

```mermaid
graph TB
    subgraph "Client Side"
        RTVIClient["RTVIClient (app.ts)"]
        DailyTransport["DailyTransport"]
        AudioIn["User Microphone"]
        AudioOut["Audio Playback"]
        ChatUI["Chat Interface"]
    end
    
    subgraph "Server Side"
        FastAPI["FastAPI Server (server.py)"]
        BotProcess["Bot Process (bot-gemini.py)"]
        PipecatPipeline["Pipecat Pipeline"]
        DailyHelper["DailyRESTHelper"]
    end
    
    subgraph "External Services"
        DailyAPI["Daily.co API"]
        GeminiAPI["Google Gemini API"]
    end
    
    RTVIClient -- "init/connect" --> DailyTransport
    AudioIn --> DailyTransport
    DailyTransport --> AudioOut
    RTVIClient -- "RTVI Events" --> ChatUI
    
    DailyTransport <-- "WebRTC" --> BotProcess
    
    FastAPI -- "create_room_and_token()" --> DailyHelper
    FastAPI -- "subprocess.Popen()" --> BotProcess
    DailyHelper -- "API calls" --> DailyAPI
    
    BotProcess --> PipecatPipeline
    PipecatPipeline -- "Audio/Events" --> GeminiAPI
```

Sources: [README.md:63-76](), [server/server.py:7-21]()

## Communication Flow

The system establishes a bidirectional communication channel that enables real-time conversation between the user and the AI.

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant Client as "RTVIClient (app.ts)"
    participant Server as "FastAPI Server (server.py)"
    participant Bot as "Bot Process (bot-gemini.py)"
    participant Gemini as "Gemini API"
    
    User->>Client: Initiates connection
    Client->>Server: POST /connect
    Server->>Server: create_room_and_token()
    Server->>Bot: Start bot process
    Server-->>Client: {room_url, token}
    
    Client->>Client: RTVIClient.connect()
    
    User->>Client: Speaks (audio input)
    Client->>Bot: Audio via WebRTC
    Client->>Client: UserStartedSpeaking event
    
    Bot->>Gemini: Process audio stream
    Gemini-->>Bot: Generate AI response
    
    Bot->>Client: AI audio via WebRTC
    Bot->>Client: RTVI events (transcripts, speaking state)
    
    Client->>User: Play AI audio
    Client->>User: Update UI with transcripts
```

Sources: [src/app.ts:21-48](), [server/server.py:156-186]()

## Key Components

### Client Components

The client-side implementation is primarily in [src/app.ts]():

- **RTVIClient**: Main client object that manages the connection, audio, and events
- **DailyTransport**: WebRTC transport plugin that handles media streaming
- **Event Handlers**: Process RTVI events to update the UI and manage conversation flow

### Server Components

The server-side implementation is split between:

- **FastAPI Server**: [server/server.py]() - Handles connection requests, room creation, and bot process management
- **Bot Process**: A separate Python process that runs the Pipecat pipeline for each connection
- **DailyRESTHelper**: Interfaces with Daily.co API to create rooms and tokens

### External Services

- **Daily.co API**: Provides WebRTC infrastructure for audio streaming
- **Google Gemini API**: Processes audio and generates AI responses

### Component Interaction Diagram

```mermaid
flowchart TD
    subgraph "Client (src/app.ts)"
        startBot["startBot()"] --> transport["new DailyTransport()"]
        transport --> rtviClient["new RTVIClient()"]
        rtviClient --> setupEventHandlers["setupEventHandlers()"]
        rtviClient --> initDevices["initDevices()"]
        rtviClient --> connect["connect()"]
    end
    
    subgraph "Server (server/server.py)"
        connectEndpoint["/connect endpoint"] --> createRoom["create_room_and_token()"]
        createRoom --> startBotProc["subprocess.Popen()"]
        startBotProc --> returnCreds["Return {room_url, token}"]
    end
    
    connect --> connectEndpoint
    returnCreds --> connect
```

Sources: [src/app.ts:21-48](), [server/server.py:156-186]()

## WebRTC vs WebSockets

The project uses WebRTC instead of WebSockets for client-server communication due to several important advantages:

| Feature | WebRTC | WebSockets |
|---------|--------|------------|
| Transport Protocol | UDP-based | TCP-based |
| Head-of-line Blocking | No | Yes |
| Audio Codec | Opus (optimized) | Not optimized for media |
| Packet Loss | Forward error correction | Resends (adds latency) |
| Network Adaptation | Bandwidth estimation and congestion control | None |
| Audio Processing | Echo cancellation, noise reduction | None |
| Connection Recovery | Robust reconnection | Complex to implement |
| Observability | Media quality statistics | Limited |

Sources: [README.md:124-148]()

## RTVI Event System

The Real-Time Voice Interface (RTVI) standard defines events that coordinate the conversation flow:

| Event Type | Purpose | Implementation |
|------------|---------|----------------|
| Transport Events | Connection state updates | `TransportStateChanged`, `Connected`, `Disconnected` |
| Bot Events | Bot status notifications | `BotConnected`, `BotDisconnected`, `BotReady` |
| Media Events | Audio handling | `TrackStarted` |
| Speech Events | Speech detection | `UserStartedSpeaking`, `UserStoppedSpeaking`, `BotStartedSpeaking`, `BotStoppedSpeaking` |
| Transcript Events | Text from speech | `UserTranscript`, `BotTranscript` |
| Diagnostic Events | Error handling and metrics | `Error`, `MessageError`, `Metrics` |

The client implementation in [src/app.ts:61-136]() sets up handlers for these events to manage the conversation UI.

```mermaid
flowchart LR
    subgraph "RTVI Events Flow"
        Server["Server Side"] -- "BotTranscript" --> Client["Client Side"]
        Server -- "BotStartedSpeaking" --> Client
        Server -- "BotStoppedSpeaking" --> Client
        Client -- "UserStartedSpeaking" --> Handler["Event Handlers (setupEventHandlers)"]
        Client -- "UserTranscript" --> Handler
        Handler --> UI["Chat UI Updates"]
    end
```

Sources: [src/app.ts:61-136]()

## Deployment Options

The system supports different deployment models:

### Development Setup

```mermaid
graph LR
    subgraph "Local Machine"
        Client["Web App (npm run dev)"]
        Server["FastAPI Server (python server.py)"]
    end
    
    subgraph "External APIs"
        Daily["Daily.co API"]
        Gemini["Google Gemini API"]
    end
    
    Client <--> Server
    Server <--> Daily
    Server <--> Gemini
```

### Production Setup

For production with moderate traffic (~100 concurrent connections):

```mermaid
graph LR
    subgraph "Cloud Infrastructure"
        WebServer["Web Server"]
        FastAPI["FastAPI Server (server.py)"]
        BotProcesses["Bot Processes"]
    end
    
    subgraph "External Services"
        Daily["Daily.co WebRTC Network"]
        Gemini["Google Gemini API"]
    end
    
    Users["End Users"] -- "HTTPS" --> WebServer
    Users -- "WebRTC" --> Daily
    Daily <--> BotProcesses
    FastAPI --> BotProcesses
    BotProcesses <--> Gemini
```

For higher traffic volumes, managed platforms like Daily Bots can handle infrastructure needs.

Sources: [README.md:119-122]()

## Advantages and Limitations

### Advantages

1. **Lower Latency**: WebRTC provides reduced latency compared to WebSockets for real-time conversations
2. **Network Resilience**: Better handling of network fluctuations and packet loss
3. **Extensibility**: The Pipecat pipeline allows adding custom processing logic
4. **Standardized Events**: RTVI provides a consistent framework for voice AI applications

### Limitations

1. **Implementation Complexity**: WebRTC is more complex to set up than WebSockets
2. **Infrastructure Requirements**: Production deployment requires WebRTC infrastructure
3. **Cost Model**: WebRTC infrastructure providers typically charge per-minute or per-gigabyte

Sources: [README.md:77-81]()

## Initialization Flow

```mermaid
sequenceDiagram
    participant Client as "Client (app.ts)"
    participant Server as "Server (server.py)"
    participant Daily as "Daily.co API"
    participant Bot as "Bot Process"
    
    Client->>Server: POST /connect
    Server->>Daily: create_room()
    Daily-->>Server: room_url
    Server->>Daily: get_token(room_url)
    Daily-->>Server: token
    Server->>Server: subprocess.Popen(bot-gemini.py)
    Server-->>Client: {room_url, token}
    Client->>Client: RTVIClient.connect()
    Client->>Bot: WebRTC connection via Daily
```

Sources: [server/server.py:97-114](), [src/app.ts:30-48]()

## Conclusion

The Gemini WebRTC Web Simple project demonstrates an effective architecture for voice AI applications using WebRTC and the Gemini Multimodal Live API. The "smart proxy" pattern, with the Pipecat server mediating between client and AI, provides optimal performance and flexibility while leveraging WebRTC's strengths for real-time audio communication.

The implementation follows the RTVI standard for client-server events, making it easier to develop and maintain a responsive voice interaction experience with Google's Gemini AI models.

---

