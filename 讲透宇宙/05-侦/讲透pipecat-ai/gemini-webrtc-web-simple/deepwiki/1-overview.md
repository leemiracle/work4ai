<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/gemini-webrtc-web-simple · page 1 Overview · fetched 2026-11-25 -->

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

