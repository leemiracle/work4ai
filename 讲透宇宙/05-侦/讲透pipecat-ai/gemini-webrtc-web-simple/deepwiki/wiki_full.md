# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [server/bot-gemini.py](server/bot-gemini.py)
- [src/app.ts](src/app.ts)

</details>



This document provides an introduction to the Gemini WebRTC Web Simple project, a lightweight voice AI application that demonstrates real-time voice conversations with Google's Gemini AI using WebRTC technology. This overview explains the project's purpose, architecture, and key components, serving as a foundation for understanding the entire system.

For detailed information about specific architectural components, see [Architecture](#2).

## Project Purpose

The Gemini WebRTC Web Simple project demonstrates how to build a voice-based AI application with minimal code and dependencies. It enables real-time conversations between users and a Gemini-powered AI assistant through a simple web interface.

The project showcases:
- WebRTC for low-latency audio streaming
- Integration with Google's Gemini Multimodal Live API
- The RTVI (Real-Time Voice Interface) event standard for client-server communication
- A simple client implementation with minimal dependencies

Sources: [README.md:1-25]()

## High-Level Architecture

The system follows a client-server architecture with WebRTC for media transport and the Gemini Multimodal Live API for AI processing.

```mermaid
graph TB
    subgraph "Client Side"
        WebApp["Web App (app.ts)"]
        RTVIClient["RTVIClient"]
        DailyTransport["DailyTransport"]
        AudioIn["User Microphone"]
        AudioOut["Audio Playback"]
        ChatUI["Chat Interface"]
    end
    
    subgraph "Server Side"
        FastAPI["FastAPI Server (server.py)"]
        PipecatPipeline["Pipecat Pipeline"]
        ServerDailyTransport["Daily Server Transport"]
        GeminiLLM["GeminiMultimodalLiveLLMService"]
        FlashTranscription["Gemini Flash Transcription"]
        ContextManager["OpenAILLMContext"]
        RTVIProcessors["RTVI Event Processors"]
    end
    
    subgraph "External Services"
        DailyAPI["Daily.co API"]
        GeminiAPI["Google Gemini API"]
    end
    
    WebApp --> RTVIClient
    RTVIClient --> DailyTransport
    AudioIn --> DailyTransport
    DailyTransport --> AudioOut
    RTVIClient --> ChatUI
    
    DailyTransport <--> ServerDailyTransport
    
    FastAPI --> PipecatPipeline
    FastAPI --> DailyAPI
    PipecatPipeline --> ServerDailyTransport
    PipecatPipeline --> GeminiLLM
    PipecatPipeline --> FlashTranscription
    PipecatPipeline --> ContextManager
    PipecatPipeline --> RTVIProcessors
    
    GeminiLLM <--> GeminiAPI
    FlashTranscription <--> GeminiAPI
    
    RTVIProcessors --> RTVIClient
```

Sources: [README.md:86-116](), [server/bot-gemini.py:144-156]()

## Core Components

### Client Components

| Component | Description | Implementation |
|-----------|-------------|---------------|
| RTVIClient | Main client interface for RTVI communication | From Pipecat JavaScript SDK |
| DailyTransport | WebRTC transport layer using Daily.co | Pipecat transport plugin |
| Event Handlers | Process RTVI events to update UI | Functions in app.ts |
| UI Elements | Chat interface with speech bubbles | HTML/DOM manipulation in app.ts |

Sources: [src/app.ts:21-48](), [README.md:5-9]()

### Server Components

| Component | Description | Implementation |
|-----------|-------------|---------------|
| FastAPI Server | Web server for handling connections | Python FastAPI framework |
| Pipecat Pipeline | Audio processing pipeline | Pipeline class from Pipecat |
| GeminiMultimodalLiveLLMService | Integration with Gemini API | Pipecat service |
| DailyTransport | WebRTC server-side interface | Pipecat transport |
| OpenAILLMContext | Conversation history management | Context aggregator |
| RTVI Processors | Generate UI events | Speaking, transcription, metrics processors |

Sources: [server/bot-gemini.py:88-104](), [server/bot-gemini.py:132-142]()

## Data Flow

The system's data flow illustrates how audio and events move through the system.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Client as "Web Client (app.ts)"
    participant Server as "Pipecat Server (bot-gemini.py)"
    participant Gemini as "Gemini Multimodal Live API"
    
    User->>Client: Initiates connection
    Client->>Server: WebRTC connection request
    Server->>Client: Connection established
    
    User->>Client: Speaks (audio input)
    Client->>Server: Audio stream via WebRTC
    Server->>Gemini: Audio stream
    Server->>Server: Transcribe user audio
    
    Gemini->>Server: AI response (audio)
    Server->>Server: Transcribe AI audio
    Server->>Client: AI audio via WebRTC
    Server->>Client: RTVI events (transcripts, speaking state)
    
    Client->>User: Play AI audio
    Client->>User: Update UI with transcripts
```

Sources: [README.md:64-76](), [src/app.ts:61-136]()

## Server Pipeline Architecture

The server-side pipeline shows how data flows through various processing components.

```mermaid
flowchart LR
    Input["transport.input()"] --> UserContext["context_aggregator.user()"]
    UserContext --> LLM["llm (GeminiMultimodalLiveLLMService)"]
    LLM --> Speaking["rtvi_speaking (RTVISpeakingProcessor)"]
    Speaking --> UserTranscription["rtvi_user_transcription"]
    UserTranscription --> Filter["UserTranscriptionFrameFilter"]
    Filter --> BotTranscription["rtvi_bot_transcription"]
    BotTranscription --> Metrics["rtvi_metrics"]
    Metrics --> Output["transport.output()"]
    Output --> AssistantContext["context_aggregator.assistant()"]
```

Sources: [server/bot-gemini.py:144-156]()

## Client Implementation

The client-side code is intentionally simple, with the core functionality contained in a single file (app.ts).

```mermaid
graph TD
    startBot["startBot(profileChoice)"] --> CreateTransport["new DailyTransport()"]
    CreateTransport --> CreateRTVIClient["new RTVIClient()"]
    CreateRTVIClient --> SetupEvents["setupEventHandlers()"]
    CreateRTVIClient --> InitDevices["rtviClient.initDevices()"]
    InitDevices --> Connect["rtviClient.connect()"]
    
    SetupEvents --> EventHandlers["Event Handlers"]
    
    EventHandlers --> TransportState["RTVIEvent.TransportStateChanged"]
    EventHandlers --> UserSpeaking["RTVIEvent.UserStartedSpeaking"]
    EventHandlers --> UserTranscript["RTVIEvent.UserTranscript"] 
    EventHandlers --> BotSpeaking["RTVIEvent.BotStartedSpeaking"]
    EventHandlers --> BotTranscript["RTVIEvent.BotTranscript"]
    EventHandlers --> TrackStarted["RTVIEvent.TrackStarted"]
    
    UserSpeaking --> startUserSpeechBubble
    UserTranscript --> handleUserFinalTranscription
    BotSpeaking --> startBotSpeechBubble
    BotTranscript --> handleBotLLMText
    TrackStarted --> createAudioElement
```

Sources: [src/app.ts:21-48](), [src/app.ts:61-136]()

## Why WebRTC?

The project uses WebRTC instead of WebSockets for several important technical reasons:

1. **Lower latency**: WebRTC avoids TCP's head-of-line blocking
2. **Better resilience**: Handles packet loss with forward error correction
3. **Media optimization**: Uses Opus codec with bandwidth estimation
4. **Edge connectivity**: Connects to nearby media routers for improved performance
5. **Audio processing**: Provides echo cancellation and noise reduction

Sources: [README.md:124-150]()

## Setup Requirements

The system requires:

| Requirement | Purpose | Configuration |
|-------------|---------|--------------|
| Google Gemini API Key | Access to Gemini API | Set in server/.env |
| Daily.co API Key | WebRTC infrastructure | Set in server/.env |
| Python 3.12+ | Server runtime | For running Pipecat server |
| Node.js | Client runtime | For running web application |

Sources: [README.md:37-42](), [README.md:46-50]()

## Deployment Options

The system supports three primary deployment models:

```mermaid
flowchart TD
    Start["Deployment Decision"] --> Environment{"Environment Type?"}
    
    Environment -->|"Development"| Local["Local Deployment"]
    Environment -->|"Production (Low Traffic)"| VM["Single VM Deployment"]
    Environment -->|"Production (High Traffic)"| Hosted["Hosted Pipecat Platform"]
    
    Local --> LocalClient["npm run dev (Client)"]
    Local --> LocalServer["python server.py (Server)"]
    
    VM --> DeployServer["Deploy Server Directory"]
    VM --> MidRangeCloudVM["Mid-range Cloud VM"]
    VM --> ScaleLimits["Scales to ~100 Connections"]
    
    Hosted --> DailyBots["Daily Bots"]
    Hosted --> ManagedInfra["Managed Infrastructure"]
    Hosted --> NoDevOps["No Infrastructure Management"]
```

Sources: [README.md:120-122]()

## Summary

The Gemini WebRTC Web Simple project demonstrates:

1. A minimal implementation of a voice AI application using WebRTC and Gemini
2. A two-hop architecture with WebRTC client → Pipecat server → Gemini API
3. The RTVI open standard for AI client-server events
4. Lightweight client code with minimal dependencies
5. Flexible deployment options from development to production

For more detailed information about specific system components, refer to the other sections of this wiki.

Sources: [README.md:3-10](), [README.md:64-76]()

---

# Page: Architecture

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

# Page: Client Architecture

# Client Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.html](index.html)
- [package.json](package.json)
- [src/app.ts](src/app.ts)
- [src/styles.css](src/styles.css)

</details>



## Purpose and Scope

This document details the client-side architecture of the Gemini WebRTC Web Simple project. It covers the RTVIClient implementation, WebRTC transport mechanism through the DailyTransport, event handling system, and UI components that enable real-time voice interaction with the Gemini Multimodal Live API. For information about the server-side implementation, see [Server Architecture](#2.2), and for details about the Pipecat pipeline, see [Pipeline Architecture](#2.3).

## Component Overview

The client architecture is built around the RTVIClient from the Pipecat JavaScript SDK, which manages communication with the server-side Pipecat pipeline through a WebRTC transport layer.

```mermaid
graph TD
    subgraph "Client Architecture"
        A["RTVIClient"] --> B["DailyTransport"]
        A --> C["Event Handlers"]
        C --> D["UI Components"]
        B --> E["WebRTC Audio"]
        E --> F["Microphone Input"]
        E --> G["Speaker Output"]
    end

    classDef default stroke:#333
```

Sources: [src/app.ts:1-38](), [package.json:14-18]()

## Client Initialization Flow

The client initialization process begins when a user clicks the start button and follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant DOM as "DOM Elements"
    participant Transport as "DailyTransport"
    participant RTVI as "RTVIClient"
    participant Server as "Pipecat Server"

    User->>DOM: Click "start-webrtc-transport-session"
    DOM->>Transport: Create new DailyTransport()
    Transport->>RTVI: Pass transport to RTVIClient constructor
    RTVI->>RTVI: Configure with parameters
    RTVI->>RTVI: Set up event handlers
    RTVI->>RTVI: initDevices()
    RTVI->>Transport: connect()
    Transport->>Server: Establish WebRTC connection
    Server->>Transport: Connection established
    Transport->>RTVI: Trigger Connected event
    RTVI->>DOM: Update UI status
```

Sources: [src/app.ts:21-48](), [src/app.ts:61-136]()

## RTVIClient Configuration

The RTVIClient is the central component that manages the voice interaction session. It is configured with transport settings, server parameters, and media options.

### Client Creation and Configuration

The client is created with the following configuration:

```javascript
const rtviClient = new RTVIClient({
  transport,                  // DailyTransport instance
  params: {
    baseUrl: "http://localhost:7860/",  // Server URL
  },
  enableMic: true,            // Enable microphone input
  enableCam: false,           // Disable camera (audio-only)
  timeout: 30 * 1000,         // 30-second connection timeout
});
```

Sources: [src/app.ts:27-38]()

## WebRTC Transport Layer

The DailyTransport class provides the WebRTC transport implementation, handling audio streaming between the client and server.

### Transport Creation

```javascript
transport = new DailyTransport();
```

The DailyTransport handles:
- WebRTC connection establishment
- Audio track management
- Media stream handling for microphone input and speaker output

Sources: [src/app.ts:28](), [package.json:16]()

## Event Handling System

The client architecture implements a comprehensive event-driven design using the RTVI event system. Event handlers are set up to manage various states and interactions.

```mermaid
flowchart TD
    subgraph "RTVI Event System"
        RTVIClient["RTVIClient"] --> EventEmitter["Event Emitter"]
        EventEmitter --> |"TransportStateChanged"| A["Update Transport UI"]
        EventEmitter --> |"Connected/Disconnected"| B["Connection Status"]
        EventEmitter --> |"BotConnected/BotDisconnected"| C["Bot Connection Status"]
        EventEmitter --> |"UserStartedSpeaking"| D["Create User Speech Bubble"]
        EventEmitter --> |"UserTranscript"| E["Update Transcript"]
        EventEmitter --> |"BotStartedSpeaking"| F["Create Bot Speech Bubble"]
        EventEmitter --> |"TrackStarted"| G["Create Audio Element"]
        EventEmitter --> |"Error/MessageError"| H["Error Handling"]
        EventEmitter --> |"Metrics"| I["Log Performance Metrics"]
    end

    classDef default stroke:#333
```

### Key Event Handlers

1. **Transport State Changes**
   - Updates UI based on transport connection state
   - `RTVIEvent.TransportStateChanged`

2. **Connection Events**
   - Handles user and bot connection/disconnection
   - `RTVIEvent.Connected`, `RTVIEvent.Disconnected`, `RTVIEvent.BotConnected`, `RTVIEvent.BotDisconnected`

3. **Audio Track Management**
   - Creates and manages audio elements for playback
   - `RTVIEvent.TrackStarted`

4. **Speech Detection Events**
   - Manages the UI for speech detection
   - `RTVIEvent.UserStartedSpeaking`, `RTVIEvent.UserStoppedSpeaking`,
   - `RTVIEvent.BotStartedSpeaking`, `RTVIEvent.BotStoppedSpeaking`

5. **Transcription Events**
   - Updates UI with transcribed text
   - `RTVIEvent.UserTranscript`, `RTVIEvent.BotTranscript`

6. **Error Handling**
   - Logs and handles errors
   - `RTVIEvent.Error`, `RTVIEvent.MessageError`

7. **Performance Metrics**
   - Logs metrics like time to first byte (TTFB)
   - `RTVIEvent.Metrics`

Sources: [src/app.ts:61-136]()

## UI Components and Interaction

The client architecture includes UI components for displaying conversation and managing audio playback.

### Speech Bubble Management

The client manages two types of speech bubbles:
1. **User Speech Bubbles** - Created when the user starts speaking
2. **Bot Speech Bubbles** - Created when the bot starts speaking

```mermaid
flowchart TD
    subgraph "Speech Bubble Lifecycle"
        UserStarted["UserStartedSpeaking Event"] --> CreateUser["Create User Speech Bubble"]
        UserTranscript["UserTranscript Event"] --> UpdateUser["Update Transcript in Bubble"]
        BotStarted["BotStartedSpeaking Event"] --> CreateBot["Create Bot Speech Bubble"]
        BotTranscript["BotTranscript Event"] --> UpdateBot["Update Bot Speech Bubble"]
    end

    classDef default stroke:#333
```

Sources: [src/app.ts:139-201](), [src/styles.css:13-50]()

### Transcription Handling

The client handles two types of transcriptions:
1. **Interim Transcriptions** - Displayed with a different style while speaking (currently disabled for Gemini Multimodal Live)
2. **Final Transcriptions** - Displayed when a speech segment is complete

Sources: [src/app.ts:171-192]()

### Audio Element Management

When a new audio track is received, the client creates an audio element and adds it to the DOM:

```javascript
rtviClient.on(RTVIEvent.TrackStarted, (track: MediaStreamTrack, participant: Participant) => {
  if (participant.local) {
    return;
  }
  let audio = document.createElement("audio");
  audio.srcObject = new MediaStream([track]);
  audio.autoplay = true;
  audioDiv.appendChild(audio);
});
```

Sources: [src/app.ts:90-99]()

## Data Flow in Client Operations

The client architecture follows this data flow pattern for user-bot interactions:

```mermaid
sequenceDiagram
    participant User
    participant Mic as "Microphone"
    participant RTVI as "RTVIClient"
    participant Transport as "DailyTransport"
    participant Server as "Pipecat Server"
    participant UI as "User Interface"
    
    User->>Mic: Speaks
    Mic->>Transport: Audio data
    Transport->>Server: WebRTC audio stream
    
    Server->>Server: Process audio with Gemini
    
    Server->>Transport: UserStartedSpeaking event
    Transport->>RTVI: Forward event
    RTVI->>UI: Create user speech bubble
    
    Server->>Transport: UserTranscript event
    Transport->>RTVI: Forward event
    RTVI->>UI: Update user transcript
    
    Server->>Transport: Bot audio stream
    Transport->>RTVI: TrackStarted event
    RTVI->>UI: Create audio element
    
    Server->>Transport: BotStartedSpeaking event
    Transport->>RTVI: Forward event
    RTVI->>UI: Create bot speech bubble
    
    Server->>Transport: BotTranscript event
    Transport->>RTVI: Forward event
    RTVI->>UI: Update bot transcript
```

Sources: [src/app.ts:61-201]()

## DOM Structure

The client architecture uses a simple DOM structure for the UI:

1. **Join Div** (`#join-div`) - Initial screen with a button to start the session
2. **Chat Text Div** (`#chat-text`) - Container for conversation bubbles
3. **Audio Div** (`#audio`) - Container for audio elements

Speech bubbles are created dynamically as DOM elements with specific classes:
- `.user-message` - For user speech
- `.assistant-message` - For bot speech

Sources: [index.html:11-23](), [src/styles.css:13-50]()

## Conclusion

The client architecture of the Gemini WebRTC Web Simple project provides a responsive, event-driven interface for voice interactions with the Gemini Multimodal Live API. It leverages the RTVIClient from the Pipecat JavaScript SDK and the DailyTransport for WebRTC communication, managing the audio streams, UI updates, and event handling required for a seamless conversational experience.

The architecture follows a clean separation of concerns:
- The RTVIClient handles the communication protocol
- The DailyTransport manages WebRTC connections
- Event handlers process server messages
- UI components display the conversation state

This design allows for real-time voice interaction with minimal latency, supporting both audio streaming and text transcriptions in a user-friendly interface.

---

# Page: Server Architecture

# Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/requirements.txt](server/requirements.txt)
- [server/runner.py](server/runner.py)
- [server/server.py](server/server.py)

</details>



This document outlines the server-side architecture of the Gemini WebRTC Web Simple project. It focuses on the FastAPI server implementation that manages WebRTC rooms, bot instances, and client connections. For details about the Pipecat pipeline that processes audio and interacts with Gemini, see [Pipeline Architecture](#2.3).

## 1. Server Overview

The server component serves as the orchestration layer for the entire voice AI application. It manages the lifecycle of bot instances, creates and provides WebRTC room credentials, and handles connection requests from clients. The server is built using FastAPI and integrates with Daily's API for WebRTC communication.

```mermaid
graph TB
    Client["Client Web Application"]
    Server["FastAPI Server (server.py)"]
    BotProcess["Bot Processes (bot-gemini)"]
    DailyAPI["Daily.co API"]
    
    Client -->|"1. POST /connect"| Server
    Server -->|"2. Create Room"| DailyAPI
    Server -->|"3. Spawn Process"| BotProcess
    Server -->|"4. Return Credentials"| Client
    BotProcess -->|"5. Join Room"| DailyAPI
    Client -->|"6. Join Room"| DailyAPI

    subgraph "Server Components"
        Server
        BotProcess
    end
```

The server orchestrates the connection flow, creating rooms through the Daily API, spawning bot processes, and returning connection credentials to clients.

Sources: [server/server.py:1-235]()

## 2. Core Components

### 2.1 FastAPI Server

The server is implemented using FastAPI, a modern Python web framework. It provides HTTP endpoints for client connections, manages bot processes, and handles resource cleanup during shutdown.

```mermaid
classDiagram
    class FastAPIServer {
        +aiohttp_session: ClientSession
        +daily_helpers: Dict
        +bot_procs: Dict
        +lifespan()
        +start_agent()
        +rtvi_connect()
        +get_status()
    }
    
    class DailyRESTHelper {
        +daily_api_key: str
        +daily_api_url: str
        +aiohttp_session: ClientSession
        +create_room()
        +get_token()
    }
    
    class BotProcess {
        +pid: int
        +process: Popen
        +room_url: str
    }
    
    FastAPIServer --> DailyRESTHelper: uses
    FastAPIServer --> BotProcess: manages
```

Key server components:
- **HTTP Endpoints**: Handles client requests and provides connection credentials
- **Lifespan Management**: Sets up and tears down resources during startup/shutdown
- **CORS Configuration**: Allows cross-origin requests from clients
- **Bot Process Management**: Creates and tracks bot instances

Sources: [server/server.py:7-21](), [server/server.py:64-94]()

### 2.2 API Endpoints

The server exposes several HTTP endpoints to manage connections and bot instances:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/` | GET | Creates a room, starts a bot, redirects browser to Daily room |
| `/connect` | POST | Creates room and returns credentials for RTVI clients |
| `/status/{pid}` | GET | Retrieves status of a specific bot process |

```mermaid
graph TB
    Client["Client"]
    
    subgraph "FastAPI Server Endpoints"
        Root["/"]
        Connect["/connect"]
        Status["/status/{pid}"]
    end
    
    Client -->|"Browser Access"| Root
    Client -->|"RTVI Client Connection"| Connect
    Client -->|"Process Status Check"| Status
    
    Root -->|"RedirectResponse"| DailyRoom["Daily Room URL"]
    Connect -->|"JSONResponse"| Credentials["room_url, token"]
    Status -->|"JSONResponse"| ProcessStatus["bot_id, status"]
```

Sources: [server/server.py:117-211]()

## 3. Bot Process Management

The server manages separate Python processes for each bot instance, which allows for isolation and independent lifecycle management.

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Server as "FastAPI Server"
    participant Daily as "Daily API"
    participant BotProc as "Bot Process"
    
    Client->>Server: Request connection
    Server->>Daily: Create room
    Daily-->>Server: Return room URL
    Server->>Daily: Generate token
    Daily-->>Server: Return token
    
    Server->>BotProc: Spawn subprocess
    Note over Server,BotProc: python3 -m bot-gemini -u room_url -t token
    
    Server->>Server: Track process in bot_procs dictionary
    Server-->>Client: Return credentials
    
    Note over Client,BotProc: Both join the same Daily room
```

Key aspects of bot process management:
- **Process Spawning**: Each bot runs in its own Python subprocess
- **Resource Tracking**: The server maintains a dictionary of active processes
- **Cleanup**: Processes are terminated when the server shuts down
- **Limitation**: A maximum of one bot is allowed per room (`MAX_BOTS_PER_ROOM`)

Sources: [server/server.py:42-63](), [server/server.py:143-151](), [server/server.py:175-183]()

## 4. Daily WebRTC Integration

The server integrates with Daily's API to create WebRTC rooms and authentication tokens for real-time audio communication.

```mermaid
graph TB
    subgraph "Server"
        DailyRESTHelper["DailyRESTHelper"]
        CreateRoomAndToken["create_room_and_token()"]
    end
    
    subgraph "Daily.co API"
        CreateRoom["POST /rooms"]
        CreateToken["POST /meeting-tokens"]
    end
    
    DailyRESTHelper -->|"create_room()"| CreateRoom
    DailyRESTHelper -->|"get_token()"| CreateToken
    CreateRoomAndToken -->|"Uses"| DailyRESTHelper
    
    CreateRoom -->|"Returns"| RoomURL["Room URL"]
    CreateToken -->|"Returns"| Token["JWT Token"]
    
    RoomURL -->|"Stored"| ProcessDict["bot_procs Dictionary"]
    Token -->|"Passed to"| BotProcess["Bot Process"]
```

The Daily integration provides:
- **Room Creation**: Creates ephemeral WebRTC rooms through Daily's API
- **Token Generation**: Creates authentication tokens with appropriate permissions
- **Helper Functions**: Abstracts Daily API interactions through the `DailyRESTHelper` class

Sources: [server/server.py:97-114](), [server/runner.py:15-56]()

## 5. Server Configuration and Startup

The server is configured using environment variables and command-line arguments, allowing for flexible deployment options.

```mermaid
graph LR
    subgraph "Configuration Sources"
        EnvFile[".env File"]
        EnvVars["Environment Variables"]
        CmdArgs["Command Line Arguments"]
    end
    
    subgraph "Server Configuration"
        Host["host (default: 0.0.0.0)"]
        Port["port (default: 7860)"]
        DailyKey["DAILY_API_KEY"]
        DailyAPIURL["DAILY_API_URL"]
        Reload["reload flag"]
    end
    
    EnvFile -->|"load_dotenv()"| EnvVars
    EnvVars -->|"os.getenv()"| Host
    EnvVars -->|"os.getenv()"| Port
    EnvVars -->|"os.getenv()"| DailyKey
    EnvVars -->|"os.getenv()"| DailyAPIURL
    
    CmdArgs -->|"argparse"| Host
    CmdArgs -->|"argparse"| Port
    CmdArgs -->|"argparse"| Reload
    
    Host --> UvicornConfig["Uvicorn Configuration"]
    Port --> UvicornConfig
    Reload --> UvicornConfig
    
    UvicornConfig -->|"uvicorn.run()"| ServerStart["Server Start"]
```

Key configuration aspects:
- **Environment Variables**: Loaded from `.env` file using python-dotenv
- **Command-Line Arguments**: Parsed using argparse for host, port, and reload options
- **Required Settings**: Daily API key is required for room creation
- **Default Values**: Sensible defaults for host and port configuration

Sources: [server/server.py:216-234](), [server/requirements.txt:1-4]()

## 6. Integration with Pipecat Pipeline

While the server manages connections and bot instances, the actual conversation logic and Gemini integration is handled by the Pipecat pipeline running in each bot process.

```mermaid
graph TB
    subgraph "FastAPI Server (server.py)"
        Endpoints["HTTP Endpoints"]
        BotManager["Bot Process Manager"]
    end
    
    subgraph "Bot Process (bot-gemini)"
        PipecatPipeline["Pipecat Pipeline"]
        DailyTransport["Daily Transport"]
        GeminiLLM["Gemini Multimodal Live"]
    end
    
    BotManager -->|"Spawns"| PipecatPipeline
    PipecatPipeline -->|"Uses"| DailyTransport
    PipecatPipeline -->|"Uses"| GeminiLLM
    
    Endpoints -->|"Creates Daily Room"| DailyRoom["Daily Room"]
    DailyTransport -->|"Connects to"| DailyRoom
```

The server acts as the orchestration layer, while the actual AI conversation logic runs in separate bot processes using the Pipecat pipeline.

Sources: [server/server.py:142-143](), [server/server.py:174-175](), [server/requirements.txt:4]()

## 7. Error Handling and Resource Management

The server includes robust error handling and resource management to ensure reliable operation.

```mermaid
graph TD
    Start["Server Start"] --> Lifespan["@asynccontextmanager lifespan()"]
    Lifespan -->|"Create"| AiohttpSession["aiohttp.ClientSession"]
    Lifespan -->|"Initialize"| DailyHelper["DailyRESTHelper"]
    
    AiohttpSession -->|"yield"| ServerRunning["Server Running"]
    
    ServerRunning -->|"Server Shutdown"| Cleanup["cleanup()"]
    ServerRunning -->|"Server Shutdown"| CloseSession["Close aiohttp_session"]
    
    Cleanup -->|"Terminate"| BotProcesses["Bot Processes"]
    
    subgraph "Exception Handling"
        TryCatch["try/except blocks"]
        HTTPExceptions["HTTPException responses"]
    end
    
    ServerRunning -->|"On Error"| TryCatch
    TryCatch -->|"Raise"| HTTPExceptions
```

Key aspects of error handling and resource management:
- **Lifespan Management**: FastAPI's lifespan feature manages resource setup and cleanup
- **Process Cleanup**: All bot processes are terminated on server shutdown
- **HTTP Exceptions**: Structured error responses using FastAPI's exception handling
- **Session Management**: Proper closing of aiohttp session to prevent resource leaks

Sources: [server/server.py:50-63](), [server/server.py:65-81](), [server/server.py:150-151](), [server/server.py:182-183]()

## Summary

The server architecture of the Gemini WebRTC Web Simple project provides a robust foundation for managing WebRTC connections between clients and AI bot instances. The FastAPI server handles room creation, authentication, bot process management, and client connections, while each bot process runs a Pipecat pipeline that interacts with the Gemini Multimodal Live API.

This architecture allows for clean separation of concerns, with the server handling infrastructure and connection management, while the bot processes focus on AI interaction logic. The use of separate processes for each bot instance provides isolation and independent lifecycle management, making the system more robust and easier to scale.

---

# Page: Pipeline Architecture

# Pipeline Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [server/bot-gemini.py](server/bot-gemini.py)

</details>



This page explains the server-side Pipecat pipeline architecture that powers the Gemini WebRTC Web Simple project. This pipeline orchestrates audio processing, Gemini model integration, and real-time communication between the client and the AI service. For information about the client architecture, see [Client Architecture](#2.1), and for the overall server architecture, see [Server Architecture](#2.2).

## Overview

The pipeline is the central processing system that handles audio streams and events between the WebRTC client and the Gemini Multimodal Live API. It's implemented as a linear chain of specialized processors that transform frames (data packets) as they flow through the system.

```mermaid
flowchart LR
    subgraph "Pipeline Architecture"
        Transport["DailyTransport"] -- "Audio input" --> Processors
        Processors -- "Audio output + Events" --> Transport
        
        subgraph "Processors"
            direction TB
            Input["transport.input()"] --> UserContext["context_aggregator.user()"]
            UserContext --> LLM["GeminiMultimodalLiveLLMService"]
            LLM --> RTVIEvents["RTVI Event Processors"]
            RTVIEvents --> Output["transport.output()"]
            Output --> AssistantContext["context_aggregator.assistant()"]
        end
        
        Gemini["Gemini Multimodal Live API"] <--> LLM
    end
```

Sources: [server/bot-gemini.py:144-157](), [README.md:84-117]()

## Core Concepts

### Frames

Frames are the fundamental data units flowing through the pipeline. Different frame types include:

| Frame Type | Description | Source |
|------------|-------------|--------|
| `Frame` | Base frame type for all data | [server/bot-gemini.py:31]() |
| `EndFrame` | Signals session termination | [server/bot-gemini.py:31]() |
| `TranscriptionFrame` | Contains speech transcription text | [server/bot-gemini.py:31]() |

Each frame travels in a specific direction (`INPUT` or `OUTPUT`) through the pipeline.

### Frame Processors

Frame processors form the building blocks of the pipeline. Each processor:
1. Receives frames from the previous processor
2. Performs specific operations on the frame data
3. Outputs transformed frames to the next processor in the chain

```mermaid
flowchart LR
    subgraph "Frame Processing"
        direction LR
        Frame1["Input Frame"] --> Processor["FrameProcessor"]
        Processor --> Frame2["Transformed Frame"]
    end
```

Sources: [server/bot-gemini.py:32](), [server/bot-gemini.py:63-72]()

## Pipeline Components

The pipeline is constructed from the following components, in sequence:

```mermaid
flowchart TD
    subgraph "Pipeline Components"
        direction TB
        A["transport.input()"] --> B["context_aggregator.user()"]
        B --> C["GeminiMultimodalLiveLLMService"]
        C --> D["RTVISpeakingProcessor"]
        D --> E["RTVIUserTranscriptionProcessor"]
        E --> F["UserTranscriptionFrameFilter"]
        F --> G["RTVIBotTranscriptionProcessor"]
        G --> H["RTVIMetricsProcessor"]
        H --> I["transport.output()"]
        I --> J["context_aggregator.assistant()"]
    end
```

Sources: [server/bot-gemini.py:144-157]()

### DailyTransport

The `DailyTransport` provides the WebRTC connection for audio input and output. It's configured with specific parameters for optimal interaction with the Gemini API:

```mermaid
flowchart TD
    subgraph "DailyTransport Configuration"
        direction TB
        Transport["DailyTransport"] --> Params["DailyParams"]
        Params --> AudioIn["audio_in_sample_rate: 16000"]
        Params --> AudioOut["audio_out_sample_rate: 24000"]
        Params --> VAD["vad_enabled: true"]
        Params --> VADPass["vad_audio_passthrough: true"]
        Params --> VADAnalyzer["SileroVADAnalyzer"]
        VADAnalyzer --> StopParam["stop_secs: 0.5"]
    end
```

Sources: [server/bot-gemini.py:89-104]()

The transport has input and output endpoints that connect to the pipeline:
- `transport.input()`: Receives audio from the client and converts it to frames
- `transport.output()`: Converts frames to audio and sends it back to the client

### Context Management

Conversation context is managed by two components:

1. `OpenAILLMContext`: Stores conversation history as messages
2. `context_aggregator`: Created by the LLM service to update the context

The context aggregator has two endpoints in the pipeline:
- `context_aggregator.user()`: Updates context with user messages
- `context_aggregator.assistant()`: Updates context with assistant (bot) messages

Sources: [server/bot-gemini.py:125-126]()

### Gemini Multimodal Live LLM Service

The `GeminiMultimodalLiveLLMService` is the core processor that integrates with Google's Gemini API:

```mermaid
flowchart TD
    subgraph "GeminiMultimodalLiveLLMService"
        direction TB
        LLM["GeminiMultimodalLiveLLMService"] --> APIKey["api_key: GOOGLE_API_KEY"]
        LLM --> VoiceID["voice_id: 'Puck'"]
        LLM --> UserAudio["transcribe_user_audio: true"]
        LLM --> ModelAudio["transcribe_model_audio: true"]
        LLM --> SysInst["system_instruction: SYSTEM_INSTRUCTION"]
        LLM --> Tools["tools: google_search, code_execution"]
    end
```

Sources: [server/bot-gemini.py:107-114]()

This service:
1. Sends audio streams to the Gemini Multimodal Live API
2. Receives and processes responses
3. Handles transcription of both user and model audio
4. Applies system instructions to guide the model's behavior

### RTVI Event Processors

The pipeline includes multiple processors for handling RTVI (Real-Time Voice Interface) events:

| Processor | Purpose | Source |
|-----------|---------|--------|
| `RTVISpeakingProcessor` | Emits speaking state events (`user-started-speaking`, `bot-started-speaking`, etc.) | [server/bot-gemini.py:133]() |
| `RTVIUserTranscriptionProcessor` | Generates `UserTranscript` events with transcribed user speech | [server/bot-gemini.py:136]() |
| `RTVIBotTranscriptionProcessor` | Generates `BotTranscript` events with transcribed bot speech | [server/bot-gemini.py:139]() |
| `RTVIMetricsProcessor` | Sends performance metrics events | [server/bot-gemini.py:142]() |

Sources: [server/bot-gemini.py:132-142]()

### Custom Processors

The pipeline includes a custom processor:

- `UserTranscriptionFrameFilter`: Filters out `TranscriptionFrame` objects where `user_id` is "user"

This allows selective processing of transcription frames based on their origin.

Sources: [server/bot-gemini.py:63-72]()

## Frame Flow Through Pipeline

```mermaid
sequenceDiagram
    participant Client
    participant In as transport.input()
    participant CtxUser as context_aggregator.user()
    participant LLM as GeminiMultimodalLiveLLMService
    participant Speaking as RTVISpeakingProcessor
    participant UserTrans as RTVIUserTranscriptionProcessor
    participant Filter as UserTranscriptionFrameFilter
    participant BotTrans as RTVIBotTranscriptionProcessor
    participant Metrics as RTVIMetricsProcessor
    participant Out as transport.output()
    participant CtxAssist as context_aggregator.assistant()
    participant Gemini as Gemini API

    Client->>In: Audio data
    In->>CtxUser: Audio frames
    CtxUser->>LLM: Audio frames + Context
    LLM->>Gemini: Audio stream
    Gemini->>LLM: AI response
    LLM->>Speaking: Response frames
    Speaking->>UserTrans: Speaking events + Frames
    UserTrans->>Filter: User transcript events + Frames
    Filter->>BotTrans: Filtered frames
    BotTrans->>Metrics: Bot transcript events + Frames
    Metrics->>Out: Metrics events + Frames
    Out->>Client: Audio output + Events
    Out->>CtxAssist: Response frames
    CtxAssist->>CtxUser: Updated context
```

Sources: [server/bot-gemini.py:144-157](), [README.md:84-117]()

## Pipeline Configuration and Initialization

The pipeline is initialized in the `main()` function with specific parameters:

```mermaid
flowchart TD
    subgraph "Pipeline Initialization"
        direction TB
        Pipeline["Pipeline creation"] --> Components["Add components in sequence"]
        Components --> Task["Create PipelineTask"]
        Task --> Params["PipelineParams"]
        Params --> Interruptions["allow_interruptions: true"]
        Params --> Metrics1["enable_metrics: true"]
        Params --> Metrics2["enable_usage_metrics: true"]
        Task --> Runner["PipelineRunner"]
        Runner --> Run["Execute pipeline"]
    end
```

Sources: [server/bot-gemini.py:159-166](), [server/bot-gemini.py:178-180]()

## Event Handling

The pipeline includes event handlers for transport events:

1. `on_first_participant_joined`: Triggered when a participant joins
   - Starts capturing transcription for the participant
   - Queues the initial context frame

2. `on_participant_left`: Triggered when a participant leaves
   - Logs the event
   - Queues an `EndFrame` to terminate the session

Sources: [server/bot-gemini.py:168-176]()

## Integration with the Overall System

The pipeline serves as the central processing component of the server, connecting the client-side WebRTC transport with the Gemini Multimodal Live API:

```mermaid
flowchart LR
    subgraph "System Integration"
        direction LR
        Client["Web Client"] <-->|"WebRTC"| Server["Server"]
        
        subgraph "Server"
            direction TB
            FastAPI["FastAPI Server"] --> PipelineTask["PipelineTask"]
            PipelineTask --> Pipeline["Pipeline"]
            Pipeline <-->|"API Calls"| Gemini["Gemini API"]
        end
    end
```

Sources: [README.md:61-76]()

## Summary

The pipeline architecture provides a flexible and powerful framework for processing audio streams and facilitating communication between the client and the Gemini Multimodal Live API. By using a series of specialized processors arranged in a linear chain, it efficiently handles:

- Real-time audio streaming via WebRTC
- Speech-to-text and text-to-speech processing
- Integration with Google's Gemini AI models
- RTVI event generation for the client interface
- Conversation context management

This architecture enables the creation of responsive, natural voice interactions with the Gemini AI while maintaining low latency and high reliability.

---

# Page: Technical Implementation

# Technical Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [server/bot-gemini.py](server/bot-gemini.py)
- [src/app.ts](src/app.ts)

</details>



## Purpose and Scope

This document provides detailed technical information about the key components of the Gemini WebRTC Web Simple system. It focuses on how these components interact to enable real-time voice conversations between users and the Gemini AI model. For a higher-level overview of the system, see [Overview](#1) and [Architecture](#2). For specific implementation details of individual subsystems, see the related pages on [WebRTC Transport System](#3.1), [Gemini Multimodal Live Integration](#3.2), and [RTVI Event System](#3.3).

## Core Technical Components

The system consists of several interconnected technical components that work together to provide a real-time voice AI experience:

```mermaid
graph TB
    subgraph "Client-Side Components"
        RTVIClient["RTVIClient"]
        DailyTransportClient["DailyTransport (Client)"]
        EventHandlers["Event Handlers"]
        UIComponents["UI Components"]
    end
    
    subgraph "Server-Side Components"
        PipecatPipeline["Pipecat Pipeline"]
        DailyTransportServer["DailyTransport (Server)"]
        GeminiLLM["GeminiMultimodalLiveLLMService"]
        RTVIProcessors["RTVI Event Processors"]
        ContextAggregator["OpenAILLMContext"]
    end
    
    subgraph "External Services"
        DailyAPI["Daily.co API"]
        GeminiAPI["Google Gemini API"]
    end
    
    RTVIClient --> DailyTransportClient
    RTVIClient --> EventHandlers
    EventHandlers --> UIComponents
    
    DailyTransportClient <--> DailyTransportServer
    DailyTransportServer --> PipecatPipeline
    PipecatPipeline --> GeminiLLM
    PipecatPipeline --> RTVIProcessors
    PipecatPipeline --> ContextAggregator
    
    DailyTransportClient <--> DailyAPI
    DailyTransportServer <--> DailyAPI
    GeminiLLM <--> GeminiAPI
```

Sources: [README.md:65-116](), [server/bot-gemini.py:144-157]()

## Client-Side Implementation

The client implementation is contained primarily in a single TypeScript file that initializes the RTVIClient, configures the WebRTC transport, and handles UI updates based on events.

### RTVIClient and Transport Initialization

```mermaid
sequenceDiagram
    participant User
    participant App as "app.ts"
    participant RTVIClient as "RTVIClient"
    participant Transport as "DailyTransport"
    participant Server
    
    User->>App: Click "Start" button
    App->>App: startBot()
    App->>Transport: new DailyTransport()
    App->>RTVIClient: new RTVIClient({transport, ...})
    App->>RTVIClient: setupEventHandlers()
    App->>RTVIClient: initDevices()
    App->>RTVIClient: connect()
    RTVIClient->>Transport: connectToServer()
    Transport->>Server: Establish WebRTC connection
    Server->>Transport: Connection successful
    Transport->>RTVIClient: TransportStateChanged event
    RTVIClient->>App: Update UI
```

The client initialization process begins in the `startBot` function:

```typescript
// Create transport
transport = new DailyTransport();

// Initialize RTVIClient with the transport
const rtviClient = new RTVIClient({
  transport,
  params: {
    baseUrl: "http://localhost:7860/", 
  },
  enableMic: true,
  enableCam: false,
  timeout: 30 * 1000,
});
```

Sources: [src/app.ts:21-48]()

### Event Handling System

The client uses an event-driven architecture with a comprehensive set of event handlers defined in the `setupEventHandlers` function:

```mermaid
graph TD
    RTVIClient["RTVIClient"] --> Events["RTVI Events"]
    
    Events --> Connection["Connection Events"]
    Connection --> Connected["Connected"]
    Connection --> Disconnected["Disconnected"]
    Connection --> BotConnected["BotConnected"]
    Connection --> BotDisconnected["BotDisconnected"]
    
    Events --> Media["Media Events"]
    Media --> TrackStarted["TrackStarted"]
    
    Events --> Speaking["Speaking Events"]
    Speaking --> UserStartedSpeaking["UserStartedSpeaking"]
    Speaking --> UserStoppedSpeaking["UserStoppedSpeaking"]
    Speaking --> BotStartedSpeaking["BotStartedSpeaking"]
    Speaking --> BotStoppedSpeaking["BotStoppedSpeaking"]
    
    Events --> Transcript["Transcript Events"]
    Transcript --> UserTranscript["UserTranscript"]
    Transcript --> BotTranscript["BotTranscript"]
    
    Events --> Error["Error Events"]
    Error --> ErrorEvent["Error"]
    Error --> MessageError["MessageError"]
    
    Events --> Metrics["Metrics"]
    
    UserStartedSpeaking --> startUserSpeechBubble["startUserSpeechBubble()"]
    UserStoppedSpeaking --> finishUserSpeechBubble["finishUserSpeechBubble()"]
    BotStartedSpeaking --> startBotSpeechBubble["startBotSpeechBubble()"]
    BotStoppedSpeaking --> finishBotSpeechBubble["finishBotSpeechBubble()"]
    UserTranscript --> handleUserTranscription["handleUserTranscription()"]
    BotTranscript --> handleBotLLMText["handleBotLLMText()"]
```

The event handlers control the UI flow based on the conversation state:

- Transport state events update connection status
- Speaking events create speech bubbles in the UI
- Transcript events update the content of speech bubbles
- Track events set up audio playback

Sources: [src/app.ts:61-136](), [src/app.ts:139-201]()

## Server-Side Implementation

The server implements a Pipecat pipeline that processes audio, interacts with Gemini, and generates RTVI events.

### Pipecat Pipeline Architecture

```mermaid
graph LR
    TransportInput["transport.input()"] --> ContextAggregatorUser["context_aggregator.user()"]
    ContextAggregatorUser --> LLM["llm (GeminiMultimodalLiveLLMService)"]
    LLM --> RTVISpeaking["rtvi_speaking"]
    RTVISpeaking --> RTVIUserTranscription["rtvi_user_transcription"]
    RTVIUserTranscription --> TranscriptionFilter["UserTranscriptionFrameFilter"]
    TranscriptionFilter --> RTVIBotTranscription["rtvi_bot_transcription"]
    RTVIBotTranscription --> RTVIMetrics["rtvi_metrics"]
    RTVIMetrics --> TransportOutput["transport.output()"]
    TransportOutput --> ContextAggregatorAssistant["context_aggregator.assistant()"]
```

The pipeline is configured in the `main` function of the server:

```python
pipeline = Pipeline(
    [
        transport.input(),
        context_aggregator.user(),
        llm,
        rtvi_speaking,
        rtvi_user_transcription,
        UserTranscriptionFrameFilter(),
        rtvi_bot_transcription,
        rtvi_metrics,
        transport.output(),
        context_aggregator.assistant(),
    ]
)
```

Sources: [server/bot-gemini.py:144-157]()

### Gemini Integration

The server integrates with Google's Gemini Multimodal Live API through the `GeminiMultimodalLiveLLMService`:

```mermaid
graph TD
    GeminiService["GeminiMultimodalLiveLLMService"] --> Config["Configuration"]
    Config --> ApiKey["API Key"]
    Config --> VoiceID["Voice ID (Puck)"]
    Config --> TranscriptionFlags["Transcription Settings"]
    Config --> SystemInstruction["System Instruction"]
    Config --> Tools["Tools Configuration"]
    
    GeminiService --> Functions["Core Functions"]
    Functions --> TranscribeUser["Transcribe User Audio"]
    Functions --> ProcessResponse["Process Gemini Response"]
    Functions --> TranscribeModel["Transcribe Model Audio"]
    Functions --> GenerateSpeech["Generate Speech"]
    
    GeminiService --> ContextManagement["Context Management"]
    ContextManagement --> AggregateContext["Aggregate Context"]
    ContextManagement --> MaintainHistory["Maintain Conversation History"]
```

Sources: [server/bot-gemini.py:107-114]()

### RTVI Event Processing

The server includes several RTVI processors to generate events for the client:

```mermaid
graph TD
    PipecatPipeline["Pipecat Pipeline"] --> RTVIProcessors["RTVI Processors"]
    
    RTVIProcessors --> RTVISpeaking["RTVISpeakingProcessor"]
    RTVISpeaking --> UserSpeakingEvents["User Speaking Events"]
    RTVISpeaking --> BotSpeakingEvents["Bot Speaking Events"]
    
    RTVIProcessors --> RTVIUserTranscription["RTVIUserTranscriptionProcessor"]
    RTVIUserTranscription --> UserTranscriptEvents["User Transcript Events"]
    
    RTVIProcessors --> RTVIBotTranscription["RTVIBotTranscriptionProcessor"]
    RTVIBotTranscription --> BotTranscriptEvents["Bot Transcript Events"]
    
    RTVIProcessors --> RTVIMetrics["RTVIMetricsProcessor"]
    RTVIMetrics --> MetricsEvents["Metrics Events"]
```

Sources: [server/bot-gemini.py:132-142]()

## Audio Processing Flow

The complete audio processing flow from user input to AI response is as follows:

```mermaid
sequenceDiagram
    participant User
    participant Client as "Client (RTVIClient)"
    participant Server as "Server (Pipecat Pipeline)"
    participant Gemini as "Gemini Multimodal Live API"
    
    User->>Client: Speaks (audio input)
    Client->>Client: Capture microphone audio
    Client->>Server: Stream audio via WebRTC
    Server->>Server: Process with VAD
    Server->>Client: UserStartedSpeaking event
    
    Server->>Gemini: Stream audio to Gemini API
    Gemini->>Gemini: Process audio input
    Gemini->>Server: Return transcription
    Server->>Client: UserTranscript event
    
    Gemini->>Gemini: Generate AI response
    Gemini->>Server: Return AI response text
    Server->>Client: BotStartedSpeaking event
    
    Gemini->>Server: Stream synthesized audio
    Server->>Client: Stream audio via WebRTC
    Client->>User: Play audio output
    
    Server->>Client: BotTranscript event
    Client->>Client: Update UI with transcripts
```

This flow demonstrates how audio travels through the system and how RTVI events coordinate the conversation experience.

Sources: [README.md:25-25](), [README.md:65-77](), [server/bot-gemini.py:76-184]()

## Technical Advantages of the Architecture

The technical implementation offers several advantages:

| Feature | Technical Benefit |
|---------|------------------|
| WebRTC Transport | Lower latency, better packet loss handling, resilient to network issues |
| Server-Side Processing | Enables complex audio processing without client-side overhead |
| RTVI Event System | Standardized events for coordinating UI updates and conversation flow |
| Pipecat Pipeline | Modular architecture that can be extended with additional processors |
| Context Management | Maintains conversation history for contextual responses |

Sources: [README.md:124-146]()

## Technical Design Considerations

Several technical design decisions shaped the implementation:

1. **Single Client File**: The client is implemented in a single TypeScript file for simplicity, making it easy to understand the full client implementation.

2. **Event-Driven Architecture**: The system uses events extensively for communication between components, providing clean separation of concerns.

3. **Pipeline Processing**: The server uses a pipeline architecture that processes audio and events sequentially, allowing each stage to focus on a specific task.

4. **Modular Transport**: The transport layer is abstracted, allowing different transport mechanisms to be swapped in (though this example focuses on WebRTC via Daily).

5. **Voice Activity Detection**: The server uses VAD to detect when users are speaking, which improves the conversation flow and reduces unnecessary processing.

Sources: [README.md:5-23](), [server/bot-gemini.py:99-103]()

## Connection and Authentication Flow

The system uses a specific flow for establishing connections and authenticating with external services:

```mermaid
sequenceDiagram
    participant Client
    participant Server
    participant DailyAPI
    participant GeminiAPI
    
    Server->>DailyAPI: Create room with API key
    DailyAPI->>Server: Return room URL
    Server->>DailyAPI: Generate token for room
    DailyAPI->>Server: Return token
    
    Client->>Server: Request connection
    Server->>Client: Return room URL and token
    
    Client->>DailyAPI: Connect to room using token
    DailyAPI->>Client: WebRTC connection established
    
    Server->>GeminiAPI: Authenticate with API key
    GeminiAPI->>Server: Authentication successful
    
    Client->>Server: Stream audio via WebRTC
    Server->>GeminiAPI: Stream audio to Gemini
    GeminiAPI->>Server: Return AI response
    Server->>Client: Stream audio response
```

Sources: [README.md:33-51](), [server/bot-gemini.py:84-114]()

## Conclusion

The technical implementation of the Gemini WebRTC Web Simple system demonstrates how to build a real-time voice AI application using modern web technologies. By leveraging WebRTC for transport, Pipecat for processing, and the RTVI event system for coordination, the system provides a responsive and reliable voice conversation experience with minimal code complexity.

The modular design allows for extensions and customizations, while the event-driven architecture ensures clean separation between components. The use of WebRTC provides superior performance for real-time media compared to alternatives like WebSockets, especially in challenging network conditions.

Sources: [README.md:25-25](), [README.md:62-77](), [README.md:124-146]()

---

# Page: WebRTC Transport System

# WebRTC Transport System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [server/runner.py](server/runner.py)
- [src/app.ts](src/app.ts)

</details>



## Purpose and Scope

This page documents the WebRTC transport system used in the Gemini WebRTC Web Simple application. It explains how WebRTC is implemented to provide low-latency, reliable audio streaming between the client web application and the Pipecat server, which in turn connects to the Gemini Multimodal Live API. 

This page focuses specifically on the WebRTC transport layer implementation using Daily.co's infrastructure. For information about the RTVI event system that works over this transport, see [RTVI Event System](#3.3). For information about how the server connects to Gemini's API, see [Gemini Multimodal Live Integration](#3.2).

## Overview

The application uses WebRTC as its primary communication protocol for streaming audio between the client and server. WebRTC (Web Real-Time Communication) is an open standard providing web browsers and mobile applications with real-time communication capabilities through simple APIs without requiring plugins or native applications.

In this project, WebRTC is implemented using Daily.co's infrastructure, which provides a managed WebRTC service with global coverage and optimized routing. This choice offers several advantages over WebSockets for real-time voice AI applications, as detailed in the architecture rationale section below.

Sources: [README.md:124-151]()

## System Architecture

### WebRTC Transport Architecture

```mermaid
flowchart TB
    subgraph "Client Side"
        WebApp["Web App Client"]
        RTVIClient["RTVIClient"]
        DailyTransport["DailyTransport (WebRTC)"]
        UserMic["User Microphone"]
        AudioPlayback["Audio Playback Elements"]
    end
    
    subgraph "WebRTC Infrastructure"
        DailyNetwork["Daily.co WebRTC Network"]
    end
    
    subgraph "Server Side"
        DailyRESTHelper["DailyRESTHelper"]
        ServerTransport["Daily Transport (Server-side)"]
        PipecatPipeline["Pipecat Pipeline"]
    end
    
    UserMic -->|"Audio Input"| DailyTransport
    WebApp -->|"Creates"| RTVIClient
    WebApp -->|"Sets up audio elements"| AudioPlayback
    RTVIClient -->|"Initializes/Configures"| DailyTransport
    DailyTransport -->|"User Audio Stream"| DailyNetwork
    DailyNetwork -->|"Bot Audio Stream"| AudioPlayback
    DailyNetwork <-->|"WebRTC Stream"| ServerTransport
    ServerTransport -->|"Audio Input"| PipecatPipeline
    PipecatPipeline -->|"Audio Output"| ServerTransport
    DailyRESTHelper -->|"Room Creation & Token Generation"| DailyNetwork
```

The diagram above shows how the WebRTC transport is structured within the application:

1. The client-side `DailyTransport` connects to Daily.co's WebRTC network
2. The server-side Daily transport receives and processes audio streams
3. Both sides use the same WebRTC protocol but with different implementations
4. Audio flows bidirectionally between user and AI through this transport layer

Sources: [src/app.ts:27-38](), [README.md:84-117]()

## Client-Side Implementation

The client implementation of the WebRTC transport is straightforward, leveraging the Daily.co transport plugin for the Pipecat client JavaScript SDK.

### Transport Initialization

The client creates a `DailyTransport` instance and passes it to the `RTVIClient` constructor:

```mermaid
sequenceDiagram
    participant App as "app.js"
    participant DailyTransport as "DailyTransport"
    participant RTVIClient as "RTVIClient"
    participant WebRTC as "WebRTC API"
    participant Daily as "Daily.co Service"
    
    App->>DailyTransport: "new DailyTransport()"
    DailyTransport->>WebRTC: "Initialize WebRTC components"
    
    App->>RTVIClient: "new RTVIClient({ transport, params })"
    App->>RTVIClient: "initDevices()"
    RTVIClient->>WebRTC: "Request microphone access"
    WebRTC-->>RTVIClient: "Media stream from mic"
    
    App->>RTVIClient: "connect()"
    RTVIClient->>DailyTransport: "Connect to server"
    DailyTransport->>Daily: "Connect to Daily.co room"
    Daily-->>DailyTransport: "Connection established"
    DailyTransport-->>RTVIClient: "Transport connected"
    RTVIClient-->>App: "Connection successful"
```

Key code:
```javascript
// Create Daily WebRTC transport
transport = new DailyTransport();

// Initialize RTVIClient with the transport
const rtviClient = new RTVIClient({
  transport,
  params: {
    baseUrl: "http://localhost:7860/", 
  },
  enableMic: true,
  enableCam: false,
  timeout: 30 * 1000,
});
```

This code initializes the WebRTC transport and configures it to enable the microphone but not the camera.

Sources: [src/app.ts:27-38]()

### Media Track Handling

Once connected, the transport handles incoming media tracks through the `TrackStarted` event:

```javascript
rtviClient.on(RTVIEvent.TrackStarted, (track: MediaStreamTrack, participant: Participant) => {
  if (participant.local) {
    return;
  }
  let audio = document.createElement("audio");
  audio.srcObject = new MediaStream([track]);
  audio.autoplay = true;
  audioDiv.appendChild(audio);
});
```

This event handler:
1. Ignores local tracks (user's own microphone)
2. Creates HTML audio elements for each incoming audio track
3. Sets the track as the source for the audio element
4. Enables autoplay to immediately play the AI's voice

Sources: [src/app.ts:90-99]()

## Server-Side Implementation

The server-side of the WebRTC transport system handles room creation, authentication, and connecting the WebRTC stream to the Pipecat pipeline.

### Daily Room Configuration

The server uses Daily.co's REST API to create and manage WebRTC rooms:

```mermaid
flowchart LR
    Server["Server Application"]
    DailyRESTHelper["DailyRESTHelper"]
    DailyAPI["Daily.co API"]
    
    Server -->|"Environment Variables\n(DAILY_API_KEY, DAILY_SAMPLE_ROOM_URL)"| DailyRESTHelper
    DailyRESTHelper -->|"Create room or\ngenerate token"| DailyAPI
    DailyAPI -->|"Room URL and\nAuthentication Token"| DailyRESTHelper
    DailyRESTHelper -->|"Return token"| Server
```

The server configuration flow:
1. Loads environment variables for Daily API keys and room URLs
2. Creates a `DailyRESTHelper` instance to interact with Daily's API
3. Generates an authentication token for the specified room
4. Returns the room URL and token for client connection

Sources: [server/runner.py:15-56]()

## Connection Establishment Process

The following sequence diagram shows the complete connection process from client initialization to audio streaming:

```mermaid
sequenceDiagram
    participant Client as "Client Web App"
    participant Transport as "DailyTransport"
    participant RTVI as "RTVIClient"
    participant DailyAPI as "Daily.co Service"
    participant Server as "Pipecat Server"
    participant GeminiAPI as "Gemini Multimodal Live API"
    
    Client->>Transport: "Create transport"
    Client->>RTVI: "Initialize with transport"
    Client->>RTVI: "initDevices()"
    RTVI->>Client: "Request microphone permission"
    Client->>RTVI: "connect()"
    
    RTVI->>Transport: "Establish connection"
    Transport->>Server: "Request connection parameters"
    Server->>DailyAPI: "Get room token"
    DailyAPI-->>Server: "Return authentication token"
    Server-->>Transport: "Return connection parameters"
    
    Transport->>DailyAPI: "Connect to WebRTC room"
    DailyAPI-->>Transport: "Connection established"
    Transport-->>RTVI: "TransportStateChanged: connected"
    RTVI-->>Client: "Connected event"
    
    Client->>Transport: "Send audio from microphone"
    Transport->>DailyAPI: "Stream audio packets"
    DailyAPI->>Server: "Deliver audio stream"
    Server->>GeminiAPI: "Forward processed audio"
    
    GeminiAPI-->>Server: "AI response audio"
    Server-->>DailyAPI: "Stream response audio"
    DailyAPI-->>Transport: "Deliver audio track"
    Transport-->>RTVI: "TrackStarted event"
    RTVI-->>Client: "Create audio element for playback"
```

This sequence illustrates:
1. How the client initializes the transport and establishes a connection
2. The authentication flow using Daily.co's API
3. The bidirectional audio streaming between client and server
4. How audio is eventually processed by the Gemini API

Sources: [src/app.ts:21-48](), [server/runner.py:15-56]()

## Benefits of WebRTC for AI Voice Applications

The project uses WebRTC instead of WebSockets for several technical reasons that improve the user experience when interacting with voice AI:

| Feature | WebRTC | WebSockets |
|---------|--------|------------|
| Transport Protocol | UDP-based (with DTLS for security) | TCP-based |
| Packet Handling | Can drop stale packets, prioritizing fresh audio | Head-of-line blocking causes latency |
| Error Correction | Built-in forward error correction in Opus codec | No native audio error correction |
| Network Adaptation | Bandwidth estimation and congestion control | No built-in network adaptation |
| Audio Processing | Echo cancellation, noise reduction, and gain control | No built-in audio processing |
| Time Synchronization | Automatic timestamps for audio samples | Must implement timing manually |
| Connectivity | ICE protocol for NAT traversal | Limited by firewalls and proxies |
| Analytics | Detailed media quality statistics | Limited network statistics |

These advantages make WebRTC the preferred choice for production voice AI applications where low latency and high audio quality are critical.

Sources: [README.md:124-151]()

## Daily.co Integration Details

The application uses Daily.co's WebRTC infrastructure, which provides:

1. **Global Edge Network**: Connects users to the closest server for lower latency
2. **Managed Infrastructure**: Handles the complexity of WebRTC server deployment
3. **Authentication**: Token-based security for WebRTC connections 
4. **Reliability**: Optimized packet routing and network traversal

### Implementation Components

Daily.co integration consists of:

1. **Client-side transport**: The `DailyTransport` class from the `@pipecat-ai/daily-transport` package
2. **Server-side helper**: The `DailyRESTHelper` from Pipecat for authentication and room management
3. **Configuration**: Environment variables for API keys and room URLs

Sources: [README.md:37-42](), [server/runner.py:44-48]()

## Conclusion

The WebRTC transport system is a critical component of the Gemini WebRTC Web Simple application, providing reliable, low-latency audio streaming between the client and server. By leveraging Daily.co's WebRTC infrastructure, the application simplifies the complex task of establishing real-time media connections while ensuring optimal performance for voice AI interactions.

The transport layer works seamlessly with the RTVI event system to enable rich voice interactions with the Gemini Multimodal Live API. This architecture provides a solid foundation for building responsive voice AI applications with high-quality audio streaming.

---

# Page: Gemini Multimodal Live Integration

# Gemini Multimodal Live Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [server/bot-gemini.py](server/bot-gemini.py)
- [server/env.example](server/env.example)

</details>



## Purpose and Scope
This page documents how the Gemini WebRTC Web Simple system integrates with Google's Gemini Multimodal Live API. It covers the technical implementation details of the connection, data flow, and configuration mechanisms that enable real-time, voice-based interaction between users and the Gemini AI model.

For information about the underlying WebRTC transport mechanism, see [WebRTC Transport System](#3.1). For details on how RTVI events are used for client-server communication, see [RTVI Event System](#3.3).

## Integration Architecture

The Gemini Multimodal Live integration is primarily implemented on the server side through a Pipecat pipeline that acts as a bridge between the WebRTC client and the Gemini API.

```mermaid
flowchart TB
    subgraph "Client Side"
        WebApp["Web App Client"]
        RTVIClient["RTVIClient"]
        DailyTransport["DailyTransport"]
        Audio["Audio In/Out"]
    end

    subgraph "Server Side"
        PipecatPipeline["Pipecat Pipeline"]
        subgraph "Gemini Integration"
            GeminiService["GeminiMultimodalLiveLLMService"]
            FlashTranscription["Gemini Flash Transcription"]
            Context["OpenAILLMContext"]
        end
        RTVIEvents["RTVI Event Processors"]
    end

    subgraph "External Service"
        GeminiAPI["Gemini Multimodal Live API"]
    end

    WebApp --> RTVIClient
    RTVIClient --> DailyTransport
    DailyTransport <--> Audio
    
    DailyTransport <--> PipecatPipeline
    
    PipecatPipeline --> GeminiService
    GeminiService <--> GeminiAPI
    
    PipecatPipeline --> FlashTranscription
    FlashTranscription <--> GeminiAPI
    
    GeminiService --> Context
    Context --> GeminiService
    
    GeminiService --> RTVIEvents
    RTVIEvents --> RTVIClient
```

Sources: [README.md:84-116](), [server/bot-gemini.py:107-114]()

## Core Integration Components

### GeminiMultimodalLiveLLMService

The primary component responsible for Gemini integration is the `GeminiMultimodalLiveLLMService` class from the Pipecat framework. This service:

1. Establishes and maintains the connection to Gemini's API
2. Handles audio streaming in both directions
3. Manages the conversation context
4. Configures model behavior through system instructions
5. Enables additional capabilities through tools configuration

```mermaid
classDiagram
    class GeminiMultimodalLiveLLMService {
        +api_key: str
        +voice_id: str
        +transcribe_user_audio: bool
        +transcribe_model_audio: bool
        +system_instruction: str
        +tools: list
        +create_context_aggregator(context)
    }
```

Sources: [server/bot-gemini.py:107-114]()

### Conversation Context Management

The system uses `OpenAILLMContext` (despite the name, it works with Gemini) to maintain conversation state:

```mermaid
flowchart LR
    UserInput["User Input"] --> UserAggregator["context_aggregator.user()"]
    UserAggregator --> GeminiLLM["GeminiMultimodalLiveLLMService"]
    GeminiLLM --> AssistantAggregator["context_aggregator.assistant()"]
    AssistantAggregator --> Context["OpenAILLMContext"]
    Context --> UserAggregator
```

Sources: [server/bot-gemini.py:125-126](), [server/bot-gemini.py:146-156]()

## Pipeline Configuration

The Gemini integration is configured through a sequential Pipecat pipeline that processes the audio stream:

```mermaid
flowchart TB
    Transport["DailyTransport.input()"] --> UserContext["context_aggregator.user()"]
    UserContext --> LLM["GeminiMultimodalLiveLLMService"]
    LLM --> Speaking["RTVISpeakingProcessor"]
    Speaking --> UserTranscription["RTVIUserTranscriptionProcessor"]
    UserTranscription --> Filter["UserTranscriptionFrameFilter"]
    Filter --> BotTranscription["RTVIBotTranscriptionProcessor"]
    BotTranscription --> Metrics["RTVIMetricsProcessor"]
    Metrics --> Output["DailyTransport.output()"]
    Output --> AssistantContext["context_aggregator.assistant()"]
```

Sources: [server/bot-gemini.py:144-157]()

## Authentication and Initialization

The Gemini integration is initialized with an API key stored as an environment variable:

```
GOOGLE_API_KEY=your_api_key_here
```

This key is loaded and passed to the `GeminiMultimodalLiveLLMService` constructor:

```python
llm = GeminiMultimodalLiveLLMService(
    api_key=os.getenv("GOOGLE_API_KEY"),
    # Additional parameters...
)
```

Sources: [env.example:1](), [server/bot-gemini.py:107-108]()

## Configuration Parameters

The integration supports various configuration parameters to customize behavior:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `api_key` | Google API key for Gemini | `os.getenv("GOOGLE_API_KEY")` |
| `voice_id` | Voice used for Gemini responses | `"Puck"` (Options: Aoede, Charon, Fenrir, Kore, Puck) |
| `transcribe_user_audio` | Enable transcription of user audio | `True` |
| `transcribe_model_audio` | Enable transcription of model audio | `True` |
| `system_instruction` | Instructions for the Gemini model | Custom system prompt |
| `tools` | Tools available to the model | `[{"google_search": {}}, {"code_execution": {}}]` |

Sources: [server/bot-gemini.py:107-114]()

## Data Flow

The following sequence diagram illustrates how data flows between components during a conversation:

```mermaid
sequenceDiagram
    participant Client as "Web Client"
    participant Transport as "DailyTransport"
    participant Pipeline as "Pipecat Pipeline"
    participant GeminiService as "GeminiMultimodalLiveLLMService"
    participant GeminiAPI as "Gemini Multimodal Live API"
    participant RTVIProc as "RTVI Processors"
    
    Client->>Transport: User audio via WebRTC
    Transport->>Pipeline: Audio frames
    Pipeline->>GeminiService: Process audio frames
    GeminiService->>GeminiAPI: Stream audio to Gemini
    GeminiAPI->>GeminiService: Stream audio response
    GeminiService->>Pipeline: Process response frames
    Pipeline->>RTVIProc: Generate RTVI events
    RTVIProc->>Transport: Send RTVI events
    Transport->>Client: Audio and RTVI events
```

Sources: [README.md:84-116](), [server/bot-gemini.py:144-157]()

## RTVI Event Integration

Gemini responses are integrated with the RTVI event system to provide real-time UI updates through these processors:

```mermaid
classDiagram
    class RTVISpeakingProcessor {
        +process_frame()
    }
    
    class RTVIUserTranscriptionProcessor {
        +process_frame()
    }
    
    class RTVIBotTranscriptionProcessor {
        +process_frame()
    }
    
    class RTVIMetricsProcessor {
        +process_frame()
    }
    
    RTVISpeakingProcessor -- "user-started-speaking\nuser-stopped-speaking\nbot-started-speaking\nbot-stopped-speaking"
    RTVIUserTranscriptionProcessor -- "user-transcript"
    RTVIBotTranscriptionProcessor -- "bot-transcript"
    RTVIMetricsProcessor -- "metrics"
```

Sources: [server/bot-gemini.py:132-142]()

## System Instruction Configuration

The bot's behavior is guided by a system instruction that defines its personality and response style:

```
"You are Gemini Chatbot, a friendly, helpful robot.

Your goal is to demonstrate your capabilities in a succinct way.

Your output will be converted to audio so don't include special characters in your answers.

Respond to what the user said in a creative and helpful way. Keep your responses brief. One or two sentences at most.

Today is {current_date}"
```

This instruction is passed to the `GeminiMultimodalLiveLLMService` constructor as the `system_instruction` parameter.

Sources: [server/bot-gemini.py:50-60](), [server/bot-gemini.py:112]()

## Tools Integration

The Gemini integration supports tools that extend the model's capabilities:

```python
tools=[{"google_search": {}}, {"code_execution": {}}]
```

In the example implementation, two tools are enabled:
1. **Google Search**: Allows Gemini to search the web for information
2. **Code Execution**: Enables Gemini to execute code snippets

These tools are passed to the `GeminiMultimodalLiveLLMService` constructor as the `tools` parameter.

Sources: [server/bot-gemini.py:113]()

## Transcription Configuration

The integration supports transcription of both user and model audio through Gemini:

```python
transcribe_user_audio=True
transcribe_model_audio=True
```

These transcriptions are used to:
- Generate RTVI events for client UI updates
- Maintain conversation context
- Create a text record of the conversation

Sources: [server/bot-gemini.py:110-112]()

## Pipeline Components for Gemini Integration

The complete Pipecat pipeline for Gemini integration includes these key components:

1. `DailyTransport.input()`: Receives audio from the WebRTC client
2. `context_aggregator.user()`: Aggregates user messages into conversation context
3. `GeminiMultimodalLiveLLMService`: Processes user input and generates Gemini responses
4. `RTVISpeakingProcessor`: Detects speaking states and emits RTVI events
5. `RTVIUserTranscriptionProcessor`: Processes user speech transcriptions
6. `UserTranscriptionFrameFilter`: Filters transcription frames as needed
7. `RTVIBotTranscriptionProcessor`: Processes bot speech transcriptions
8. `RTVIMetricsProcessor`: Generates metrics events
9. `DailyTransport.output()`: Sends audio and events back to the client
10. `context_aggregator.assistant()`: Aggregates assistant (Gemini) responses into conversation context

Sources: [server/bot-gemini.py:144-157]()

## Summary

The Gemini Multimodal Live integration enables real-time, bidirectional audio communication between the client and Google's Gemini model through:

1. A WebRTC transport layer for low-latency audio streaming
2. The `GeminiMultimodalLiveLLMService` to connect with Gemini's API
3. Context management to maintain conversation state
4. RTVI event processors to update the client UI
5. Configurable system instructions and tools

This architecture provides a responsive and natural voice AI experience while allowing for flexible customization of the bot's behavior and capabilities.

---

# Page: RTVI Event System

# RTVI Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [server/bot-gemini.py](server/bot-gemini.py)
- [src/app.ts](src/app.ts)

</details>



## Purpose and Scope

The RTVI (Real-Time Voice Interface) Event System is the communication framework that enables real-time interaction between client applications and server components in the Gemini WebRTC Web Simple project. This document describes how RTVI events are structured, generated, and consumed to manage the conversation flow between users and AI assistants. For information about the transport layer that carries these events, see [WebRTC Transport System](#3.1).

## RTVI Event System Overview

The RTVI Event System provides a standardized way to communicate speech states, transcriptions, and other critical information between the client and server. It follows a publisher-subscriber pattern where server-side components generate events through the Pipecat pipeline, and client-side handlers consume these events to update the UI and manage the conversation flow.

```mermaid
flowchart TD
    subgraph "Server Side"
        direction TB
        PipecatPipeline["Pipecat Pipeline"]
        RTVISpeaking["RTVISpeakingProcessor"]
        RTVIUserTranscription["RTVIUserTranscriptionProcessor"]
        RTVIBotTranscription["RTVIBotTranscriptionProcessor"]
        RTVIMetrics["RTVIMetricsProcessor"]
    end
    
    subgraph "Transport Layer"
        WebRTC["WebRTC (Daily)"]
    end
    
    subgraph "Client Side"
        direction TB
        RTVIClient["RTVIClient"]
        EventHandlers["Event Handlers"]
        UIUpdates["UI Updates"]
    end
    
    PipecatPipeline --> RTVISpeaking
    PipecatPipeline --> RTVIUserTranscription
    PipecatPipeline --> RTVIBotTranscription
    PipecatPipeline --> RTVIMetrics
    
    RTVISpeaking --> WebRTC
    RTVIUserTranscription --> WebRTC
    RTVIBotTranscription --> WebRTC
    RTVIMetrics --> WebRTC
    
    WebRTC --> RTVIClient
    RTVIClient --> EventHandlers
    EventHandlers --> UIUpdates
```

Sources: [server/bot-gemini.py:132-142](), [src/app.ts:61-136]()

## RTVI Event Types

The RTVI event system defines multiple event types to handle different aspects of the voice conversation:

```mermaid
classDiagram
    class "RTVIEvent" {
        <<enumeration>>
        TransportStateChanged
        Connected
        Disconnected
        BotConnected
        BotDisconnected
        BotReady
        TrackStarted
        UserStartedSpeaking
        UserStoppedSpeaking  
        BotStartedSpeaking
        BotStoppedSpeaking
        UserTranscript
        BotTranscript
        Error
        MessageError
        Metrics
    }

    class "EventHandlers" {
        setupEventHandlers(RTVIClient)
    }

    class "RTVIClient" {
        on(event, callback)
        connect()
        initDevices()
    }

    RTVIEvent <-- RTVIClient: uses
    RTVIClient <-- EventHandlers: registers
```

Sources: [src/app.ts:1](), [src/app.ts:61-136]()

### Event Categories

RTVI events can be categorized into several functional groups:

| Category | Events | Purpose |
|----------|--------|---------|
| Connection | TransportStateChanged, Connected, Disconnected, BotConnected, BotDisconnected, BotReady | Track connection status between client and server |
| Media | TrackStarted | Handle audio/video media tracks |
| Speaking Status | UserStartedSpeaking, UserStoppedSpeaking, BotStartedSpeaking, BotStoppedSpeaking | Indicate when participants are speaking |
| Transcription | UserTranscript, BotTranscript | Provide real-time transcriptions of speech |
| Diagnostics | Error, MessageError, Metrics | Report errors and performance metrics |

Sources: [src/app.ts:65-135]()

## Client-Side Implementation

The client-side implementation of the RTVI event system is primarily handled through the `RTVIClient` class from the Pipecat JavaScript SDK.

```mermaid
sequenceDiagram
    participant App as "app.ts"
    participant RTVIClient as "RTVIClient"
    participant Transport as "DailyTransport"
    participant Server as "Server"
    participant UI as "UI Elements"
    
    App->>RTVIClient: new RTVIClient(transport, params)
    App->>RTVIClient: setupEventHandlers()
    RTVIClient->>Transport: connect()
    Transport->>Server: establish WebRTC connection
    
    Server->>Transport: emit("UserStartedSpeaking")
    Transport->>RTVIClient: propagate event
    RTVIClient->>UI: startUserSpeechBubble()
    
    Server->>Transport: emit("UserTranscript", text)
    Transport->>RTVIClient: propagate event
    RTVIClient->>UI: handleUserInterimTranscription(text)
    
    Server->>Transport: emit("BotStartedSpeaking")
    Transport->>RTVIClient: propagate event
    RTVIClient->>UI: startBotSpeechBubble()
    
    Server->>Transport: emit("BotTranscript", text)
    Transport->>RTVIClient: propagate event
    RTVIClient->>UI: handleBotLLMText(text)
```

Sources: [src/app.ts:21-48](), [src/app.ts:61-136]()

### Event Handler Registration

The client registers handlers for different RTVI events using the `on` method of the `RTVIClient` instance. This is set up in the `setupEventHandlers` function:

```typescript
rtviClient.on(RTVIEvent.UserStartedSpeaking, startUserSpeechBubble);
rtviClient.on(RTVIEvent.UserTranscript, (transcript: TranscriptData) => {
  if (transcript.final) {
    handleUserFinalTranscription(transcript.text);
  } else {
    handleUserInterimTranscription(transcript.text);
  }
});
```

Sources: [src/app.ts:101-117]()

## Server-Side Event Generation

On the server side, RTVI events are generated by specialized processors within the Pipecat pipeline:

```mermaid
flowchart TD
    Input["Transport Input"] --> Context["User Context Aggregator"]
    Context --> LLM["Gemini Multimodal Live LLM"]
    LLM --> RTVISpeaking["RTVISpeakingProcessor"]
    RTVISpeaking --> RTVIUserTranscription["RTVIUserTranscriptionProcessor"]
    RTVIUserTranscription --> Filter["UserTranscriptionFrameFilter"]
    Filter --> RTVIBotTranscription["RTVIBotTranscriptionProcessor"]
    RTVIBotTranscription --> RTVIMetrics["RTVIMetricsProcessor"]
    RTVIMetrics --> Output["Transport Output"]
    Output --> AssistantContext["Assistant Context Aggregator"]
```

Sources: [server/bot-gemini.py:144-156]()

### RTVI Processors

The server implements several RTVI processors, each responsible for generating specific types of events:

| Processor | Purpose | Generated Events |
|-----------|---------|------------------|
| RTVISpeakingProcessor | Tracks speaking state | UserStartedSpeaking, UserStoppedSpeaking, BotStartedSpeaking, BotStoppedSpeaking |
| RTVIUserTranscriptionProcessor | Transcribes user speech | UserTranscript |
| RTVIBotTranscriptionProcessor | Transcribes bot speech | BotTranscript |
| RTVIMetricsProcessor | Collects performance metrics | Metrics |

Sources: [server/bot-gemini.py:132-142]()

## UI Integration

The RTVI event system is designed to easily integrate with UI components. In the Gemini WebRTC Web Simple project, events are used to update speech bubbles, display transcriptions, and manage media elements:

```mermaid
flowchart TD
    UserStartedSpeaking["UserStartedSpeaking"] --> CreateUserBubble["Create user speech bubble"]
    UserTranscript["UserTranscript"] --> UpdateUserText["Update speech bubble text"]
    BotStartedSpeaking["BotStartedSpeaking"] --> CreateBotBubble["Create bot speech bubble"]
    BotTranscript["BotTranscript"] --> UpdateBotText["Update bot speech bubble text"]
    TrackStarted["TrackStarted"] --> CreateAudio["Create audio element for playback"]
    
    CreateUserBubble --> ChatTextDiv["chat-text div"]
    UpdateUserText --> ChatTextDiv
    CreateBotBubble --> ChatTextDiv
    UpdateBotText --> ChatTextDiv
    CreateAudio --> AudioDiv["audio div"]
```

Sources: [src/app.ts:139-201]()

## Example: Conversation Flow

A typical conversation flow involves multiple RTVI events:

1. User starts speaking → `UserStartedSpeaking` event → Create user speech bubble
2. Interim transcriptions → `UserTranscript` events with `final: false` → Update user bubble
3. Final transcription → `UserTranscript` event with `final: true` → Finalize user bubble
4. Bot starts speaking → `BotStartedSpeaking` event → Create bot speech bubble
5. Bot transcription → `BotTranscript` events → Update bot bubble
6. Bot stops speaking → `BotStoppedSpeaking` event → Finalize bot bubble

Sources: [src/app.ts:139-201]()

## Performance Monitoring

The RTVI event system includes built-in performance monitoring through the `Metrics` event. This provides critical timing information like Time To First Byte (TTFB):

```javascript
rtviClient.on(RTVIEvent.Metrics, (data) => {
  // Filter for TTFB metrics
  if (!data.ttfb) {
    return;
  }
  data.ttfb.map((metric) => {
    console.log(`[METRICS] ${metric.processor} ttfb: ${metric.value}`);
  });
});
```

Sources: [src/app.ts:127-135]()

## Conclusion

The RTVI Event System is a crucial component of the Gemini WebRTC Web Simple architecture, enabling real-time communication between client and server components. By standardizing event types and providing clear handler patterns, it simplifies the development of responsive voice AI applications.

For more information on how this system integrates with the WebRTC transport layer and Gemini's API, refer to the [WebRTC Transport System](#3.1) and [Gemini Multimodal Live Integration](#3.2) documentation.

---

# Page: Setup and Usage

# Setup and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [server/requirements.txt](server/requirements.txt)

</details>



This document provides comprehensive instructions for setting up, configuring, and deploying the Gemini WebRTC Web Simple application. It covers everything from prerequisite API keys to installation steps and deployment options for various environments.

For information about the system architecture, see [Architecture](#2). For technical details about specific components, see [Technical Implementation](#3).

## Prerequisites

Before setting up the Gemini WebRTC Web Simple application, ensure you have the necessary API keys and software requirements.

### Required API Keys

| API Key | Purpose | Where to Get |
|---------|---------|-------------|
| Gemini API Key | Access to Google's Gemini Multimodal Live API | [AI Studio](https://aistudio.google.com/) |
| Daily API Key | WebRTC communication infrastructure | [Daily Dashboard](https://dashboard.daily.co/u/signup) |

### System Requirements

- **Node.js**: For running the client web application
- **Python 3.10+**: For running the server component
- **Git**: For cloning the repository

Sources: [README.md:37-42]()

## Installation Process

The application consists of two components that need to be set up separately:

```mermaid
flowchart LR
    subgraph "Installation Process"
        Clone["Clone Repository"] --> Server["Setup Server"]
        Clone --> Client["Setup Client"]
        
        subgraph "Server Setup"
            CreateEnv["Create .env file"] --> SetAPIKeys["Set API keys"]
            SetAPIKeys --> VenvCreate["Create Python venv"]
            VenvCreate --> InstallDeps["Install dependencies"]
        end
        
        subgraph "Client Setup"
            NPMInstall["Run npm install"] --> NPMDev["Run npm run dev"]
        end
    end
```

### Server Installation

1. Clone the repository and navigate to the server directory:
   ```bash
   cd server
   ```

2. Create and configure the environment file:
   ```bash
   cp env.example .env
   ```

3. Edit the `.env` file to add your API keys:
   ```
   GOOGLE_API_KEY=your_gemini_api_key
   DAILY_API_KEY=your_daily_api_key
   ```

4. Create and activate a Python virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

5. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

Sources: [README.md:31-51](), [server/requirements.txt:1-4]()

### Client Installation

From the project root directory:
```bash
npm install
```

This installs the necessary dependencies defined in package.json:
- @pipecat-ai/client-js: The Pipecat JavaScript SDK
- @pipecat-ai/daily-transport: The Daily WebRTC transport plugin
- ts-node-dev: For TypeScript development
- vite: For building and serving the web application

Sources: [README.md:53-58](), [package.json:14-19]()

## Configuration

### Server Configuration

The server component uses environment variables for configuration, loaded from the `.env` file in the server directory.

| Environment Variable | Description | Required |
|---------------------|-------------|----------|
| GOOGLE_API_KEY | API key for Google's Gemini services | Yes |
| DAILY_API_KEY | API key for Daily.co WebRTC services | Yes |
| DAILY_SAMPLE_ROOM_URL | Predefined Daily room URL (optional) | No |

Sources: [README.md:37-42]()

### Client Configuration

The client configuration is primarily handled through the RTVIClient initialization in the application code. The main configurable parameters include:

```javascript
const rtviClient = new RTVIClient({
  transport,
  params: {
    baseUrl: "http://localhost:7860/",  // Server URL
  },
  enableMic: true,  // Enable microphone
  enableCam: false, // Disable camera
  timeout: 30 * 1000, // Connection timeout in milliseconds
});
```

You can modify these parameters in the `src/app.ts` file.

Sources: [README.md:13-23]()

## Running the Application

### Server Startup

```mermaid
flowchart LR
    subgraph "Server Startup"
        ActivateVenv["Activate virtual environment"] --> RunServer["Run server.py"]
        RunServer --> ServerReady["Server running on http://localhost:7860"]
    end
```

1. Navigate to the server directory and ensure your virtual environment is activated:
   ```bash
   cd server
   source venv/bin/activate
   ```

2. Start the server:
   ```bash
   python server.py
   ```

3. The server should start and be available at http://localhost:7860

Sources: [README.md:46-51]()

### Client Startup

```mermaid
flowchart LR
    subgraph "Client Startup"
        NPMDev["Run npm run dev"] --> ClientReady["Client accessible at http://localhost:5173"]
    end
```

1. From the project root directory:
   ```bash
   npm run dev
   ```

2. Open the local URL displayed in the console (typically http://localhost:5173) in your web browser

Sources: [README.md:53-60]()

## Connection Flow

When you open the application in a web browser, the following connection process takes place:

```mermaid
sequenceDiagram
    participant User as "User/Browser"
    participant Client as "Web Client (RTVIClient)"
    participant Server as "Pipecat Server"
    participant Daily as "Daily.co API"
    participant Gemini as "Gemini API"

    User->>Client: Open application
    Client->>Server: Connection request
    Server->>Daily: Create/join room
    Daily->>Server: Return room token
    Server->>Client: Connection established
    User->>Client: Enable microphone
    Client->>Server: Audio stream via WebRTC
    Server->>Gemini: Process audio with Gemini API
    Gemini->>Server: AI response
    Server->>Client: Audio response and RTVI events
    Client->>User: Display conversation and play audio
```

The connection process demonstrates how the RTVIClient establishes a WebRTC connection with the server, which then relays audio to and from the Gemini API.

Sources: [README.md:62-77]()

## Deployment Options

The application can be deployed in different ways depending on your needs:

```mermaid
flowchart TD
    subgraph "Deployment Options"
        Decision["Deployment Decision"] --> Environment{"Environment Type?"}
        
        Environment -->|"Development"| Local["Local Deployment"]
        Environment -->|"Production - Low Traffic"| VM["Single VM Deployment"]
        Environment -->|"Production - High Traffic"| Hosted["Hosted Pipecat Platform"]
        
        Local --> LocalServer["Run server.py locally"]
        Local --> LocalClient["Run npm run dev locally"]
        
        VM --> DeployServer["Deploy server directory"]
        VM --> CloudVM["Mid-range Cloud VM"]
        VM --> Scale["Scales to ~100 connections"]
        
        Hosted --> DailyBots["Daily Bots"]
        Hosted --> ManagedInfra["Managed infrastructure"]
    end
```

### Local Development

For development and testing, run both the server and client locally as described in the "Running the Application" section.

### Single VM Deployment

For small to medium production deployments:

1. Deploy the `/server` directory to a mid-range cloud VM
2. Set up environment variables and install dependencies
3. Run the server using a production-ready WSGI server
4. Build the client application using `npm run build`
5. Deploy the built client files to a web server

This approach can handle approximately 100 concurrent connections.

### Hosted Solution

For larger deployments or to avoid infrastructure management:

1. Consider using a hosted Pipecat platform such as Daily Bots
2. These platforms provide managed infrastructure and can scale to handle higher volumes
3. They often include additional features like analytics and monitoring

Sources: [README.md:118-122]()

## Troubleshooting Common Issues

| Issue | Possible Solution |
|-------|------------------|
| Server fails to start | Verify Python dependencies are installed correctly and API keys are set in `.env` |
| Client fails to connect | Ensure the server is running and the baseUrl in client configuration points to the correct address |
| No audio input | Check that microphone permissions are granted in the browser |
| No audio output | Verify that the audio output device is working and not muted |
| High latency | Could be related to network conditions; WebRTC is optimized for low-latency as explained in the README |

### Verifying API Key Status

If experiencing issues with API integrations:

1. **Gemini API Key**: Test it using the Gemini API Playground
2. **Daily API Key**: Verify it in the Daily developer dashboard

Sources: [README.md:123-150]()

## Additional Resources

For more information about the components used in this application:

- The Gemini Multimodal Live API: https://ai.google.dev/api/multimodal-live
- Pipecat SDK for Gemini and WebRTC: https://github.com/pipecat-ai/pipecat-client-web
- Full-featured multimodal chat application: https://github.com/pipecat-ai/gemini-multimodal-live-demo

For detailed configuration options for specific deployment scenarios, see [Configuration](#4.2) and [Deployment Options](#4.3).

Sources: [README.md:153-186]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [server/requirements.txt](server/requirements.txt)
- [tsconfig.json](tsconfig.json)

</details>



## Purpose and Scope

This document provides step-by-step instructions for setting up a local development environment for the Gemini WebRTC Web Simple project. It covers both the server-side (Python) and client-side (TypeScript/JavaScript) environment configuration. For information about configuring the application with environment variables and other settings, see [Configuration](#4.2). For production deployment options, see [Deployment Options](#4.3).

## Prerequisites

Before setting up the development environment, ensure you have the following tools installed:

- Node.js (v14 or later)
- npm (v6 or later)
- Python 3.12 or later
- Git

You will also need API keys from:
- Google Gemini API - Create a free key at [https://aistudio.google.com/](https://aistudio.google.com/)
- Daily.co API - Create a free account at [https://dashboard.daily.co/u/signup](https://dashboard.daily.co/u/signup)

Sources: [README.md:38-41]()

## Development Environment Overview

```mermaid
flowchart TB
    subgraph "Development Environment"
        direction TB
        subgraph "Client Side (Terminal 1)"
            direction TB
            npmInstall["npm install"] --> npmRunDev["npm run dev"]
            npmRunDev --> clientRunning["Client Running on http://localhost:5173"]
        end

        subgraph "Server Side (Terminal 2)"
            direction TB
            setupEnv["Copy env.example to .env"] --> configureEnv["Configure API keys"]
            configureEnv --> createVenv["Create Python venv"]
            createVenv --> activateVenv["Activate venv"]
            activateVenv --> pipInstall["pip install requirements"]
            pipInstall --> runPython["python server.py"]
            runPython --> serverRunning["Server Running on http://localhost:7860"]
        end

        clientRunning -. "Connect via\nWebRTC" .-> serverRunning
    end
```

Sources: [README.md:27-60]()

## Setup Process

The development setup requires running two separate processes:
1. The server application (Python-based Pipecat pipeline)
2. The client web application (TypeScript/JavaScript)

### Server Setup

#### 1. Clone the Repository

```bash
git clone https://github.com/pipecat-ai/gemini-webrtc-web-simple.git
cd gemini-webrtc-web-simple
```

#### 2. Configure Environment Variables

Navigate to the server directory and create a `.env` file based on the provided example:

```bash
cd server
cp env.example .env
```

Edit the `.env` file to add your API keys:

```
GOOGLE_API_KEY=your_gemini_api_key
DAILY_API_KEY=your_daily_api_key
```

Sources: [README.md:32-42]()

#### 3. Set Up Python Environment

Create and activate a Python virtual environment, then install dependencies:

```bash
python3.12 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

The `requirements.txt` file includes the following dependencies:
- python-dotenv: For loading environment variables
- fastapi[all]: Web framework for the server
- uvicorn: ASGI server
- pipecat-ai[daily,silero,google,openai]: Pipecat framework with plugins for Daily.co, Silero, Google, and OpenAI

Sources: [README.md:44-51](), [server/requirements.txt:1-4]()

#### 4. Run the Server

Start the server application:

```bash
python server.py
```

The server will start on http://localhost:7860 by default.

Sources: [README.md:50-51]()

### Client Setup

#### 1. Install Dependencies

From the root directory of the project:

```bash
npm install
```

This will install the following dependencies:
- @pipecat-ai/client-js: Pipecat JavaScript SDK
- @pipecat-ai/daily-transport: Daily WebRTC transport plugin
- ts-node-dev: TypeScript node development environment
- vite: Web development server and bundler

Sources: [README.md:53-58](), [package.json:14-19]()

#### 2. Run the Development Server

Start the client development server:

```bash
npm run dev
```

This runs Vite's development server, which provides features like hot module replacement for a better development experience.

Sources: [README.md:57-58](), [package.json:6-9]()

#### 3. Access the Application

Open a web browser and navigate to the local URL printed in the console, typically http://localhost:5173.

Sources: [README.md:60]()

## Development Environment Architecture

```mermaid
flowchart LR
    subgraph "Client (Browser)"
        direction TB
        appTs["src/app.ts\n(Main Application)"] --> rtviClient["RTVIClient\nfrom @pipecat-ai/client-js"]
        rtviClient --> transport["DailyTransport\nfrom @pipecat-ai/daily-transport"]
        appTs --> eventHandlers["UI Event Handlers"]
    end

    subgraph "Server (Python)"
        direction TB
        serverPy["server.py\n(FastAPI Server)"] --> pipecatPipeline["Pipecat Pipeline"]
        pipecatPipeline --> dailyTransport["Daily WebRTC Transport"]
        pipecatPipeline --> geminiAPI["Gemini Multimodal Live API"]
        pipecatPipeline --> flashTranscription["Gemini Flash Transcription"]
    end

    transport <--> dailyTransport
```

Sources: [README.md:3-67](), [README.md:86-116]()

## TypeScript Configuration

The project uses TypeScript with modern ES2020 features. The `tsconfig.json` file is configured for a bundler-based workflow using Vite.

Key configuration aspects:
- Target: ES2020
- Module: ESNext
- Module Resolution: bundler
- No emit (compilation handled by Vite)

Sources: [tsconfig.json:1-24]()

## Development Workflow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Client as Client (Browser)
    participant Server as Server (Python)
    participant Gemini as Gemini API
    participant Daily as Daily.co API

    Dev->>Client: Make UI changes in src/app.ts
    Note over Client: Hot Module Replacement updates UI

    Dev->>Server: Modify pipeline configuration
    Note over Server: Restart server to apply changes

    Client->>Server: WebRTC connection (via Daily)
    Server->>Daily: Create/join room
    Daily-->>Server: Room created/joined
    
    Client->>Server: Audio stream
    Server->>Gemini: Forward audio to Gemini API
    Gemini-->>Server: AI response
    Server-->>Client: Audio and RTVI events
```

Sources: [README.md:62-74]()

## Verifying Setup

To verify your setup is working correctly:

1. Ensure both the server and client are running in separate terminals
2. Navigate to the client URL (typically http://localhost:5173)
3. Allow microphone access when prompted
4. Speak into your microphone and verify you receive responses from the AI

If the bot connects successfully, you should see the connection status change in the UI, and when you speak, the bot should respond.

## Troubleshooting Common Issues

| Issue | Possible Solution |
|-------|-------------------|
| Server fails to start | Check that your `.env` file contains valid API keys for Gemini and Daily.co |
| Client can't connect to server | Ensure the server is running and verify the baseUrl in RTVIClient configuration is correct (http://localhost:7860/) |
| No audio output | Check browser permissions for microphone access and verify your audio devices are working |
| TypeScript errors | Run `npm install` to ensure all dependencies are properly installed |
| Python dependency errors | Ensure you're using Python 3.12+ and have installed all requirements with `pip install -r requirements.txt` |

Sources: [README.md:32-60]()

## Next Steps

Once your development environment is running properly, you can:

1. Explore the client code in `src/app.ts` to understand how the UI and WebRTC connections are implemented
2. Review the server's Pipecat pipeline to understand how audio is processed and sent to Gemini
3. Experiment with different configurations in the `.env` file
4. Modify the client UI or server pipeline to customize the behavior

For more information on configuring the application, see [Configuration](#4.2).

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [server/env.example](server/env.example)
- [server/runner.py](server/runner.py)

</details>



This document explains how to configure the Gemini WebRTC Web Simple application using environment variables and command-line arguments. It covers the required API keys, how to obtain them, and the various configuration options available. For information about setting up the development environment, see [Development Environment Setup](#4.1).

## Configuration Overview

The application requires two essential API keys to function:

1. **Google Gemini API Key** - Authenticates requests to Google's Gemini Multimodal Live API
2. **Daily API Key** - Authenticates with Daily's WebRTC platform for audio streaming

Additionally, a Daily room URL can be configured to determine where the voice conversation will take place.

```mermaid
flowchart TD
    Start["Application Start"] --> LoadEnv["Load Environment Variables"]
    LoadEnv --> GoogleKey["GOOGLE_API_KEY"]
    LoadEnv --> DailyKey["DAILY_API_KEY"] 
    LoadEnv --> RoomURL["DAILY_SAMPLE_ROOM_URL (optional)"]
    
    GoogleKey --> GeminiService["Initialize Gemini Service"]
    DailyKey --> DailyRESTHelper["Initialize DailyRESTHelper"]
    RoomURL --> Room["Use Provided Room URL"]
    
    RoomURL -. "If not provided" .-> CreateRoom["Create Daily Room"]
    DailyRESTHelper --> CreateRoom
    CreateRoom --> GetToken["Get Meeting Token"]
    Room --> GetToken
    
    GetToken --> PipecatPipeline["Configure Pipecat Pipeline"]
    GeminiService --> PipecatPipeline
    PipecatPipeline --> RTVIConnection["Establish RTVI Connection"]
```

Sources: [server/runner.py:15-56](), [README.md:32-42]()

## Environment Variables

The server component uses environment variables stored in a `.env` file. To set up the configuration:

1. Navigate to the server directory
2. Copy the example file to create your own `.env` file:

```bash
cd server
cp env.example .env
```

3. Edit the `.env` file to include your API keys

### Required Environment Variables

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| GOOGLE_API_KEY | Google Gemini API key | Yes | None |
| DAILY_API_KEY | Daily API key | Yes | None |
| DAILY_SAMPLE_ROOM_URL | Pre-configured Daily room URL | No | None |
| DAILY_API_URL | Daily API endpoint | No | https://api.daily.co/v1 |

Sources: [server/env.example:1-4](), [server/runner.py:46-47]()

### Obtaining API Keys

#### Google Gemini API Key

1. Visit [https://aistudio.google.com/](https://aistudio.google.com/)
2. Create an account or sign in
3. Navigate to the API section to generate an API key
4. Copy the key and add it to your `.env` file as `GOOGLE_API_KEY=your_key_here`

#### Daily API Key

1. Create an account at [https://dashboard.daily.co/u/signup](https://dashboard.daily.co/u/signup)
2. Once logged in, navigate to the Developers section
3. Generate a new API key
4. Copy the key and add it to your `.env` file as `DAILY_API_KEY=your_key_here`

Sources: [README.md:38-42]()

## Command-Line Arguments

The server application also supports configuration via command-line arguments, which take precedence over environment variables:

```bash
python server.py --url "https://your-domain.daily.co/room-name" --apikey "your-daily-api-key"
```

| Argument | Description | Equivalent Environment Variable |
|----------|-------------|--------------------------------|
| -u, --url | Daily room URL | DAILY_SAMPLE_ROOM_URL |
| -k, --apikey | Daily API key | DAILY_API_KEY |

Sources: [server/runner.py:18-27]()

## Configuration Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant Server as "Server (runner.py)"
    participant ENV as "Environment Variables"
    participant CLI as "Command-line Arguments"
    participant Daily as "Daily API"
    participant Gemini as "Gemini API"
    
    User->>Server: Start server
    Server->>CLI: Parse command-line arguments
    Server->>ENV: Read environment variables
    
    alt Command-line args provided
        Server->>Server: Use command-line arguments
    else No command-line args
        Server->>Server: Fall back to environment variables
    end
    
    Server->>Server: Validate configuration
    
    alt Missing required configuration
        Server->>User: Raise error with helpful message
    end
    
    Server->>Daily: Initialize DailyRESTHelper
    
    alt DAILY_SAMPLE_ROOM_URL provided
        Server->>Daily: Use existing room
    else No room URL
        Server->>Daily: Create new room
    end
    
    Server->>Daily: Generate meeting token (1 hour expiry)
    Daily->>Server: Return token
    
    Server->>Gemini: Initialize Gemini service with API key
    
    Server->>User: Start Pipecat pipeline with configuration
```

Sources: [server/runner.py:15-56]()

## Client-Side Configuration

The web client connects to the server using a hardcoded base URL. For local development, this defaults to `http://localhost:7860/`. For production deployment, you'll need to modify this URL in the client code.

The client initialization is configured in the main application file with the following parameters:

```javascript
const rtviClient = new RTVIClient({
  transport,
  params: {
    baseUrl: "http://localhost:7860/", 
  },
  enableMic: true,
  enableCam: false,
  timeout: 30 * 1000,
});
```

This configures the RTVIClient to:
- Connect to the local server
- Enable microphone input
- Disable camera input
- Set a 30-second timeout for connection attempts

Sources: [README.md:13-23]()

## System Configuration Relationships

```mermaid
graph TD
    subgraph "Client Configuration"
        clientConfig["RTVIClient Config"]
        baseUrl["baseUrl: 'http://localhost:7860/'"]
        enableMic["enableMic: true"]
        enableCam["enableCam: false"]
        timeout["timeout: 30 * 1000"]
    end
    
    subgraph "Server Configuration"
        serverConfig["Server Config"]
        googleApiKey["GOOGLE_API_KEY"]
        dailyApiKey["DAILY_API_KEY"]
        dailyRoomUrl["DAILY_SAMPLE_ROOM_URL"]
        dailyApiUrl["DAILY_API_URL"]
    end
    
    subgraph "External Services"
        geminiApi["Gemini Multimodal Live API"]
        dailyApi["Daily.co API"]
        dailyRoom["Daily Room"]
    end
    
    googleApiKey --> geminiApi
    dailyApiKey --> dailyApi
    dailyRoomUrl --> dailyRoom
    dailyApiUrl --> dailyApi
    
    baseUrl --> serverConfig
    
    serverConfig --> PipecatPipeline["Pipecat Pipeline"]
    clientConfig --> RTVIClient["RTVI Client"]
    
    RTVIClient <--> PipecatPipeline
```

Sources: [README.md:32-42](), [server/runner.py:15-56]()

## Validation and Error Handling

The application validates configuration settings during startup and provides clear error messages:

- If no Daily room URL is specified: "No Daily room specified. use the -u/--url option from the command line, or set DAILY_SAMPLE_ROOM_URL in your environment..."
- If no Daily API key is specified: "No Daily API key specified. use the -k/--apikey option from the command line, or set DAILY_API_KEY in your environment..."

The validation logic ensures all required configurations are present before attempting to initialize the connection to external services.

Sources: [server/runner.py:34-42]()

## Advanced Configuration

### Token Expiration

When creating a Daily room token, the application sets an expiration time of 1 hour (3600 seconds). This is hardcoded in the server configuration:

```python
expiry_time: float = 60 * 60  # 1 hour in seconds
```

Sources: [server/runner.py:52-54]()

## Summary

The Gemini WebRTC Web Simple application requires configuration of two API keys (Google Gemini and Daily) and optionally a Daily room URL. Configuration is managed primarily through environment variables in a `.env` file, with command-line arguments available for overriding these settings.

For information about deploying the configured application, see [Deployment Options](#4.3).

---

# Page: Deployment Options

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [server/server.py](server/server.py)

</details>



This document outlines the various deployment options available for the Gemini WebRTC Web Simple system. It provides guidance on how to deploy the application for different scenarios, from local development to production environments with varying traffic requirements. For information about setting up a development environment, see [Development Environment Setup](#4.1), and for configuration details, see [Configuration](#4.2).

## Deployment Overview

The Gemini WebRTC Web Simple application consists of two main components:
1. A web client application that runs in the browser
2. A Pipecat server that manages WebRTC connections and interfaces with the Gemini Multimodal Live API

Depending on your requirements, you can deploy these components in different ways.

```mermaid
flowchart TD
    start["Deployment Decision"]
    envType["Environment Type?"]
    devOpt["Local Development"]
    lowProdOpt["Production - Low Traffic"]
    highProdOpt["Production - High Traffic"]
    
    localClient["Client: Local Web Server (Vite)"]
    localServer["Server: Local Python Process"]
    
    vmServer["Server: Single VM Deployment"]
    staticClient["Client: Static Web Hosting"]
    
    hostedPlatform["Hosted Pipecat Platform (e.g., Daily Bots)"]
    managedClient["Client: Static Web Hosting"]
    
    start --> envType
    envType --> devOpt
    envType --> lowProdOpt
    envType --> highProdOpt
    
    devOpt --> localClient
    devOpt --> localServer
    
    lowProdOpt --> staticClient
    lowProdOpt --> vmServer
    
    highProdOpt --> managedClient
    highProdOpt --> hostedPlatform
```

*Diagram: Deployment Decision Tree*

Sources: [README.md:119-122]()

## Local Development Deployment

For development and testing purposes, both the client and server components can be run locally on your development machine.

### Client Deployment

The client application is a web app built with TypeScript and bundled using Vite. To run it locally:

```
npm i
npm run dev
```

This starts a local development server (typically at http://localhost:5173) that serves the client application.

### Server Deployment

The server component is a Python application using FastAPI. To run it locally:

```
cd server
python server.py
```

The server will be available at http://localhost:7860 by default.

```mermaid
sequenceDiagram
    participant "Developer" as dev
    participant "Client (localhost:5173)" as client
    participant "Server (localhost:7860)" as server
    participant "Daily.co API" as daily
    participant "Gemini API" as gemini
    
    dev->>client: Access web app
    client->>server: Request connection (/connect)
    server->>daily: Create Daily room
    daily-->>server: Return room URL & token
    server->>server: Start "bot-gemini" process
    server-->>client: Return room URL & token
    client->>daily: Join WebRTC room
    server->>daily: Join WebRTC room
    client->>server: Send audio via WebRTC
    server->>gemini: Forward audio to Gemini API
    gemini-->>server: Return AI response
    server-->>client: Stream AI audio & events
```

*Diagram: Local Development Data Flow*

Sources: [README.md:27-61](), [server/server.py:6-24](), [server/server.py:214-234]()

## Production Deployment - Low to Medium Traffic

For production environments with low to medium traffic (up to approximately 100 concurrent connections), you can deploy the server component on a single virtual machine (VM) in the cloud.

### Server Deployment

1. Set up a mid-range cloud VM with Python 3.10+ installed
2. Clone the repository and navigate to the server directory
3. Install dependencies: `pip install -r requirements.txt`
4. Configure environment variables (see [Configuration](#4.2))
5. Run the server application: `python server.py --host 0.0.0.0 --port 7860`

For production use, it's recommended to:
- Use a process manager like Supervisor or PM2 to ensure the application stays running
- Set up proper logging
- Use a reverse proxy like Nginx in front of the FastAPI server
- Implement TLS/SSL for secure communication

### Client Deployment

The client application can be built as a static web application and hosted on any static web hosting service:

1. Build the client: `npm run build`
2. Deploy the resulting files (from the `dist` directory) to your web hosting service
3. Configure the client to connect to your deployed server instance

```mermaid
graph TD
    subgraph "Cloud Infrastructure"
        vm["Mid-range Cloud VM"]
        
        subgraph "FastAPI Server"
            server["server.py"]
            botProcs["Bot Processes"]
            dailyHelper["DailyRESTHelper"]
        end
        
        nginx["NGINX Reverse Proxy"]
        ssl["SSL/TLS Certificate"]
    end
    
    subgraph "Static Web Hosting"
        webServer["Web Server"]
        clientFiles["Client Files (dist/)"]
    end
    
    subgraph "External Services"
        dailyAPI["Daily.co API"]
        geminiAPI["Google Gemini API"]
    end
    
    endUser["End User"]
    
    endUser --> webServer
    webServer --> clientFiles
    clientFiles --> nginx
    nginx --> ssl
    ssl --> server
    server --> botProcs
    server --> dailyHelper
    dailyHelper --> dailyAPI
    botProcs --> dailyAPI
    botProcs --> geminiAPI
```

*Diagram: Single VM Production Deployment*

Sources: [README.md:119-122](), [server/server.py:214-234]()

## Production Deployment - High Traffic

For high-traffic production environments (more than 100 concurrent connections), it's recommended to use a hosted Pipecat platform such as Daily Bots.

### Hosted Platform Benefits

1. **Managed Infrastructure**: No need to manage WebRTC infrastructure, which is complex and resource-intensive
2. **Automatic Scaling**: Handles scaling for high traffic automatically
3. **Global Distribution**: Optimized edge networking for lower latency
4. **Reliability**: Built-in redundancy and failover mechanisms
5. **Monitoring and Analytics**: Detailed performance monitoring

### Client Integration

When using a hosted platform, the client integration remains similar, but you'll need to:

1. Update the connection parameters to point to the hosted service
2. Configure any platform-specific authentication
3. Deploy the client as a static web application

```mermaid
flowchart TD
    subgraph "Client Side"
        user["End User Browser"]
        rtviClient["RTVIClient"]
        dailyTransport["DailyTransport"]
    end
    
    subgraph "Hosted Pipecat Platform"
        loadBalancer["Load Balancer"]
        
        subgraph "Geo-distributed Edge Servers"
            edge1["Edge Server 1"]
            edge2["Edge Server 2"]
            edgeN["Edge Server N"]
        end
        
        subgraph "Core Processing"
            pipecatCore["Pipecat Pipeline"]
            botInstances["Bot Instances"]
        end
        
        monitoring["Monitoring & Analytics"]
    end
    
    subgraph "External APIs"
        dailyAPI["Daily.co API"]
        geminiAPI["Google Gemini API"]
    end
    
    user --> rtviClient
    rtviClient --> dailyTransport
    dailyTransport --> loadBalancer
    loadBalancer --> edge1
    loadBalancer --> edge2
    loadBalancer --> edgeN
    edge1 --> pipecatCore
    edge2 --> pipecatCore
    edgeN --> pipecatCore
    pipecatCore --> botInstances
    botInstances --> dailyAPI
    botInstances --> geminiAPI
    
    pipecatCore -.-> monitoring
    botInstances -.-> monitoring
    edge1 -.-> monitoring
    edge2 -.-> monitoring
    edgeN -.-> monitoring
```

*Diagram: Hosted Platform Deployment Architecture*

Sources: [README.md:119-122](), [README.md:123-147]()

## Deployment Comparison

| Deployment Option | Capacity | Infrastructure Management | Setup Complexity | Cost | Use Case |
|-------------------|----------|---------------------------|------------------|------|----------|
| Local Development | 1 user | Manual | Low | Free | Development & Testing |
| Single VM | ~100 concurrent connections | Manual | Medium | Medium (VM costs) | Small to medium applications |
| Hosted Platform | Unlimited | Managed | Low | Higher (per-minute/GB) | High traffic, production applications |

Sources: [README.md:119-122]()

## Infrastructure Requirements

### Server Hardware Requirements

For a single VM deployment, the following specifications are recommended:

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| CPU | 2 cores | 4+ cores |
| RAM | 4 GB | 8+ GB |
| Storage | 20 GB SSD | 40+ GB SSD |
| Network | 100 Mbps | 1 Gbps |

### API Requirements

The deployment requires the following external API keys:

1. **Google Gemini API Key**: For accessing the Gemini Multimodal Live API
2. **Daily API Key**: For creating and managing WebRTC rooms

These must be configured as environment variables on the server (see [Configuration](#4.2)).

Sources: [README.md:33-42]()

## Deployment Process Flow

```mermaid
stateDiagram-v2
    [*] --> LocalDevelopment
    
    LocalDevelopment --> TestEnvironment: Basic functionality confirmed
    TestEnvironment --> ProductionPreparation: Integration tests passed
    
    ProductionPreparation --> SingleVMDeployment: Low traffic expected
    ProductionPreparation --> HostedPlatformDeployment: High traffic expected
    
    state SingleVMDeployment {
        [*] --> VMProvisioning
        VMProvisioning --> EnvironmentSetup
        EnvironmentSetup --> ServerDeployment
        ServerDeployment --> ReverseProxyConfiguration
        ReverseProxyConfiguration --> SSLSetup
        SSLSetup --> ClientDeployment
        ClientDeployment --> [*]
    }
    
    state HostedPlatformDeployment {
        [*] --> PlatformAccountSetup
        PlatformAccountSetup --> APIKeyConfiguration
        APIKeyConfiguration --> ServiceProvisioning
        ServiceProvisioning --> ClientIntegration
        ClientIntegration --> ClientDeployment
        ClientDeployment --> [*]
    }
    
    SingleVMDeployment --> Monitoring
    HostedPlatformDeployment --> Monitoring
    
    Monitoring --> [*]: Production system running
```

*Diagram: Deployment Process Flow*

Sources: [README.md:27-61](), [README.md:119-122]()

## Server Component Relationships

The following diagram shows the key components of the server deployment and their relationships:

```mermaid
classDiagram
    class FastAPIServer {
        +lifespan()
        +start_agent()
        +rtvi_connect()
        +get_status()
    }
    
    class BotProcess {
        +pid
        +process
        +room_url
    }
    
    class DailyRESTHelper {
        +daily_api_key
        +daily_api_url
        +create_room()
        +get_token()
    }
    
    class GeminiBotModule {
        +rtvi_pipeline
        +daily_transport
        +gemini_service
    }
    
    FastAPIServer --> BotProcess: "manages"
    FastAPIServer --> DailyRESTHelper: "uses"
    BotProcess --> GeminiBotModule: "runs"
    DailyRESTHelper --> "Daily.co API": "communicates with"
    GeminiBotModule --> "Gemini API": "communicates with"
```

*Diagram: Server Component Relationships*

Sources: [server/server.py:11-58](), [server/server.py:92-115]()

## Conclusion

The Gemini WebRTC Web Simple system offers flexible deployment options to accommodate different requirements:

1. **Local Development**: For development and testing, run both client and server locally
2. **Single VM Production**: For low to medium traffic (up to ~100 concurrent connections), deploy on a mid-range cloud VM
3. **Hosted Platform**: For high traffic or to avoid infrastructure management, use a hosted Pipecat platform such as Daily Bots

Choose the deployment option that best matches your traffic expectations, budget, and technical capabilities. For most production use cases, the hosted platform option provides the best balance of performance, reliability, and ease of management.

Sources: [README.md:119-122](), [README.md:123-147]()