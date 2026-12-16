<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/rtvi-web-demo · page 1 Overview · fetched 2026-11-25 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [env.example](env.example)
- [index.html](index.html)
- [package.json](package.json)
- [public/social.png](public/social.png)
- [src/components/Setup/Configure.tsx](src/components/Setup/Configure.tsx)
- [src/components/ui/header.tsx](src/components/ui/header.tsx)

</details>



The RTVI Web Demo is a browser-based application that showcases Real-Time Voice Inference (RTVI) technology, providing a platform for natural voice conversations with AI assistants. This demonstration implements a complete voice processing pipeline from microphone input to AI-generated voice responses with minimal latency.

## What is RTVI?

RTVI (Real-Time Voice [and Video] Inference) is an open standard for creating interactive, real-time voice conversations with AI systems. The web demo implements this standard as a client application that:

1. Captures user speech through the microphone
2. Detects voice activity to determine when users are speaking
3. Streams audio to a backend service for processing
4. Receives and plays AI-generated responses
5. Provides performance metrics to demonstrate real-time capabilities

```mermaid
flowchart TD
    subgraph "User Interface"
        splash["Splash Component"]
        config["Configure Component"]
        session["Session Component"]
    end

    subgraph "Core Client"
        rtviClient["RTVIClient"]
        vadSystem["Voice Activity Detection"]
        audioProcessing["Audio Processing"]
    end

    subgraph "Backend Service"
        llmProcessing["LLM Processing"]
        tts["Text-to-Speech Engine"]
    end

    splash -->|"User clicks 'Try demo'"| config
    config -->|"User configures settings"| session
    session -->|"Captures audio"| rtviClient
    rtviClient -->|"Processes audio"| vadSystem
    vadSystem -->|"Detects speaking"| audioProcessing
    audioProcessing -->|"Streams to backend"| llmProcessing
    llmProcessing -->|"Generates response"| tts
    tts -->|"Audio response"| session

    classDef default stroke-width:1px;
```

Sources: [index.html:10-12](), [package.json:15-30]()

## System Architecture

The RTVI Web Demo follows a client-centric architecture where the browser application handles user interaction, audio capture, and communication with a backend service.

```mermaid
flowchart TD
    main["main.tsx"] -->|"initializes"| rtvi["RTVIClient"]
    main -->|"renders"| app["App Component"]
    
    app -->|"initial view"| splash["Splash Screen"]
    app -->|"user configuring"| configure["Configure Component"]
    app -->|"transport ready"| session["Session Component"]
    
    session -->|"renders"| agent["Agent Component"]
    session -->|"renders"| userMic["UserMicBubble"]
    session -->|"shows"| latency["Latency Component"]
    
    rtvi -->|"manages connection"| backend["RTVI Backend API"]
    rtvi -->|"handles events"| agent
    rtvi -->|"reports metrics"| latency
    rtvi -->|"controls"| userMic
    
    vad["web-vad Library"] -->|"provides"| vadSystem["Voice Activity Detection"]
    vadSystem -->|"signals"| rtvi
    
    backend -->|"processes with"| llm["Large Language Model"]
    backend -->|"generates audio via"| tts["Text-to-Speech"]
    
    classDef default stroke-width:1px;
```

Sources: [src/components/Setup/Configure.tsx:1-40](), [env.example:1]()

## Key Components

The RTVI Web Demo consists of several key components that work together to create the voice conversation experience:

1. **RTVIClient**: Core client that manages the connection to the backend RTVI service
2. **App Component**: Main React component that orchestrates the user experience
3. **Session Component**: Manages the active conversation session 
4. **Agent Component**: Represents the AI assistant in the conversation
5. **Voice Activity Detection**: Detects when the user is speaking
6. **Configuration System**: Allows customization of models, voices and audio settings

### Component Hierarchy

```mermaid
graph TD
    root["DOM Root"] --> app["App Component"]
    app --> splash["Splash Screen"]
    app -->|"if configuring"| configure["Configure Component"]
    app -->|"if connected"| session["Session Component"]
    
    configure --> deviceSelect["DeviceSelect"]
    configure --> configuration["Configuration Component"]
    configuration --> modelSelect["ModelSelect"]
    configuration --> voiceSelect["VoiceSelect"]
    
    session --> agent["Agent Component"]
    session --> userMic["UserMicBubble"]
    session --> rtviAudio["RTVIClientAudio"]
    session --> buttons["Session Controls"]
    
    agent --> avatar["Avatar"]
    agent --> modelBadge["ModelBadge"]
    agent --> latency["Latency Component"]
    
    latency --> statsAgg["StatsAggregator"]
    
    classDef default stroke-width:1px;
```

Sources: [src/components/ui/header.tsx:1-16](), [src/components/Setup/Configure.tsx:1-40]()

## User Flow

The typical user flow in the RTVI Web Demo follows these steps:

1. **Initial Splash Screen**: Users start at a splash screen that requires interaction before requesting microphone access
2. **Device Configuration**: Users configure microphone and other settings
3. **Session Initiation**: Users start a conversation session with the AI assistant
4. **Voice Conversation**: Users speak with the AI in real-time, with voice activity detection managing turn-taking
5. **Session End**: Users can end the session and return to the configuration or splash screen

```mermaid
sequenceDiagram
    participant User
    participant Splash
    participant Configure
    participant Session
    participant RTVIClient
    participant Backend

    User->>Splash: Click "Try demo"
    Splash->>Configure: Show configuration screen
    User->>Configure: Select microphone, model, voice
    Configure->>RTVIClient: Initialize with settings
    RTVIClient->>Backend: Establish connection
    Configure->>Session: Start conversation session
    
    loop Conversation
        User->>Session: Speak into microphone
        Session->>RTVIClient: Stream audio
        RTVIClient->>Backend: Process audio
        Backend->>RTVIClient: Return AI response
        RTVIClient->>Session: Play response audio
    end
    
    User->>Session: End conversation
    Session->>Splash: Return to splash screen
    
```

Sources: [src/components/Setup/Configure.tsx:1-40](), [README.md:36-38]()

## Audio Processing Pipeline

The audio processing pipeline is a key component of the RTVI Web Demo, handling the capture, processing, and playback of audio:

```mermaid
flowchart LR
    mic["Browser Microphone API"] -->|"raw audio"| vad["Voice Activity Detection"]
    vad -->|"speech segments"| rtviClient["RTVIClient"]
    rtviClient -->|"audio stream"| backend["RTVI Backend API"]
    backend -->|"processes with"| llm["Large Language Model"]
    llm -->|"generated text"| tts["Text-to-Speech"]
    tts -->|"audio response"| audioPlayer["Browser Audio API"]
    
    classDef default stroke-width:1px;
```

Sources: [package.json:15-30]()

## Performance Monitoring

The RTVI Web Demo includes comprehensive performance monitoring to track metrics like latency, which are critical for real-time voice interactions:

```mermaid
flowchart TD
    session["Session Component"] -->|"sends events to"| latency["Latency Component"]
    rtviClient["RTVIClient"] -->|"reports metrics to"| statsAgg["StatsAggregator"]
    latency -->|"displays"| metrics["Latency Metrics Display"]
    statsAgg -->|"provides data to"| latency
    
    classDef default stroke-width:1px;
```

Sources: [src/components/ui/header.tsx:1-3]()

## Technology Stack

The RTVI Web Demo uses a modern web technology stack:

| Category | Technologies |
|----------|--------------|
| Frontend Framework | React, Vite |
| Styling | Tailwind CSS |
| UI Components | Radix UI |
| Audio Processing | web-vad |
| AI Integration | realtime-ai, realtime-ai-react |
| Communication | WebRTC (via @daily-co libraries) |
| Machine Learning | onnxruntime-web |

Sources: [package.json:14-30](), [README.md:41-52]()

## Getting Started

For information on setting up and running the RTVI Web Demo locally, see the [Getting Started](#2) guide.

For more detailed information about the application architecture, refer to the [Application Architecture](#3) page.

---

