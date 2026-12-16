<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/rtvi-web-demo · page 6 Voice Processing Pipeline · fetched 2026-11-25 -->

# Voice Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/Latency/index.tsx](src/components/Latency/index.tsx)
- [src/config.ts](src/config.ts)

</details>



This document details the voice processing pipeline in the RTVI Web Demo, explaining how audio input is captured, processed, and transmitted to generate AI responses. For information about Voice Activity Detection specifically, see [Voice Activity Detection](#6.1). For details on performance measurement, see [Performance Monitoring](#7).

## Pipeline Overview

The voice processing pipeline is the core system that enables real-time voice conversations with the AI agent. It handles the complete journey of audio - from capturing user speech through the microphone to delivering the AI's spoken response.

```mermaid
flowchart LR
    subgraph "Client-Side Processing"
        mic["Microphone Input"]
        vad["Voice Activity Detection (VAD)"]
        client["RTVIClient"]
        audioOut["Audio Output"]
    end

    subgraph "Backend Processing"
        backend["RTVI Backend API"]
        llm["Large Language Model"]
        tts["Text-to-Speech"]
    end

    mic --> vad
    vad -->|"Speech Events"| client
    client -->|"Audio Stream"| backend
    backend --> llm
    llm -->|"Generated Text"| tts
    tts -->|"Synthesized Audio"| client
    client --> audioOut
```

Sources: [src/components/Latency/index.tsx:145-178](). [src/config.ts:10-14]()

## Pipeline Components

### 1. Microphone Input Capture

The pipeline begins with capturing audio from the user's microphone. The system obtains the user's media track and creates a MediaStream for processing.

```mermaid
flowchart TD
    userMic["User Microphone"]
    mediaTrack["MediaTrack (local audio)"]
    mediaStream["MediaStream"]
    
    userMic -->|"Captured by browser"| mediaTrack
    mediaTrack -->|"Added to"| mediaStream
    mediaStream -->|"Processed by"| vad["VAD System"]
```

Sources: [src/components/Latency/index.tsx:36](). [src/components/Latency/index.tsx:149]()

### 2. Voice Activity Detection

The VAD component analyzes the audio stream to determine when the user is speaking. It's configured with thresholds for speech detection and manages state transitions.

```mermaid
flowchart LR
    subgraph "VAD Configuration"
        posThreshold["Positive Speech Threshold: 0.8"]
        negThreshold["Negative Speech Threshold: 0.65"]
        minFrames["Min Speech Frames: 5"]
        redemption["Redemption Frames: 3"]
        padFrames["Pre-speech Pad Frames: 1"]
    end

    subgraph "VAD States"
        silent["Silent State"]
        speaking["Speaking State"]
    end

    mediaStream["MediaStream"] --> vad["VAD Processor"]
    
    posThreshold --> vad
    negThreshold --> vad
    minFrames --> vad
    redemption --> vad
    padFrames --> vad
    
    vad -->|"onSpeechStart"| speaking
    vad -->|"onSpeechEnd\nonVADMisfire"| silent
    
    speaking -->|"Triggers"| userSpeaking["UserStartedSpeaking Event"]
```

Sources: [src/components/Latency/index.tsx:151-168](). [src/config.ts:10-14]()

### 3. Client-Server Communication

Once speech is detected and processed, the RTVIClient handles communication with the backend services.

```mermaid
sequenceDiagram
    participant User
    participant VAD as Voice Activity Detection
    participant Client as RTVIClient
    participant Backend as RTVI Backend
    participant LLM
    participant TTS as Text-to-Speech

    User->>VAD: Speaks into microphone
    VAD->>Client: onSpeechStart event
    Client->>Client: Set state to Speaking
    Client->>Backend: Stream audio data
    Backend->>LLM: Process audio transcription
    LLM->>TTS: Generate response text
    TTS->>Backend: Synthesize speech
    Backend->>Client: Stream audio response
    Client->>User: Play audio response
    Client->>Client: Emit BotStartedSpeaking event
```

Sources: [src/components/Latency/index.tsx:102-106](). [src/components/Latency/index.tsx:95-100]()

## Speech State Management

The pipeline continuously tracks the speech state of both the user and the AI agent, which is essential for proper turn-taking in the conversation.

### User Speech State

```mermaid
stateDiagram-v2
    [*] --> Silent
    Silent --> Speaking: VAD.onSpeechStart
    Speaking --> Silent: VAD.onSpeechEnd
    Speaking --> Silent: VAD.onVADMisfire
```

Sources: [src/components/Latency/index.tsx:159-167]()

### Bot Speech State

```mermaid
stateDiagram-v2
    [*] --> Undefined
    Undefined --> Speaking: BotStartedSpeaking
    Speaking --> Silent: BotStoppedSpeaking
    Silent --> Speaking: BotStartedSpeaking
```

Sources: [src/components/Latency/index.tsx:95-106]()

## VAD Configuration Parameters

Voice Activity Detection is configured with several parameters that control its sensitivity and responsiveness:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| VAD_POSITIVE_SPEECH_THRESHOLD | 0.8 | Threshold for detecting speech |
| VAD_NEGATIVE_SPEECH_THRESHOLD | 0.65 | Threshold for detecting silence |
| VAD_MIN_SPEECH_FRAMES | 5 | Minimum frames needed to consider as speech |
| VAD_REDEMPTION_FRAMES | 3 | Frames to wait before finalizing speech end |
| VAD_PRESPEECH_PAD_FRAMES | 1 | Frames to include before speech start |

Sources: [src/config.ts:10-14](). [src/components/Latency/index.tsx:154-158]()

## Latency Measurement

The pipeline includes a sophisticated system for measuring and displaying the latency between user input and AI response.

```mermaid
flowchart TD
    userEnd["User Finishes Speaking"]
    startTimer["Start Timer"]
    botStart["Bot Starts Speaking"]
    stopTimer["Stop Timer"]
    calcLatency["Calculate Latency"]
    displayMetrics["Display Metrics"]
    
    userEnd -->|"VAD.onSpeechEnd"| startTimer
    startTimer --> waitState["Waiting for Response"]
    waitState --> botStart
    botStart -->|"BotStartedSpeaking Event"| stopTimer
    stopTimer --> calcLatency
    calcLatency -->|"lastDelta + median"| displayMetrics
```

Sources: [src/components/Latency/index.tsx:52-80](). [src/components/Latency/index.tsx:130-141]()

The latency measurement works as follows:
1. When the user stops speaking, a timer is started
2. When the bot begins speaking, the timer is stopped
3. The time difference is calculated and displayed
4. Values outside configured bounds (300ms-3000ms) are ignored
5. Both the latest latency and a running median are tracked

## Events and State Transitions

The pipeline relies on a series of events to coordinate state transitions between different components:

| Event | Source | Effect |
|-------|--------|--------|
| onSpeechStart | VAD | Sets user state to Speaking |
| onSpeechEnd | VAD | Sets user state to Silent, starts latency timer |
| onVADMisfire | VAD | Sets user state to Silent (false positive detection) |
| BotStartedSpeaking | RTVI Event | Sets bot state to Speaking, stops latency timer |
| BotStoppedSpeaking | RTVI Event | Sets bot state to Silent |
| UserStartedSpeaking | RTVI Event | Tracks that user has spoken at least once |
| RemoteAudioLevel | RTVI Event | Used to detect when bot is actually producing audio |

Sources: [src/components/Latency/index.tsx:83-116](). [src/components/Latency/index.tsx:159-167]()

## Integration with UI Components

The voice processing pipeline integrates with UI components to provide visual feedback on the conversation state:

```mermaid
flowchart TD
    subgraph "Voice Processing Pipeline"
        vad["VAD"]
        rtviClient["RTVIClient"]
    end
    
    subgraph "UI Components"
        latency["Latency Component"]
        userMicBubble["UserMicBubble"]
        agent["Agent Component"]
    end
    
    vad -->|"Speech Events"| latency
    rtviClient -->|"Bot Events"| latency
    rtviClient -->|"Events"| agent
    rtviClient -->|"Mic Control"| userMicBubble
    
    latency -->|"Display Status"| ui["UI Status Indicators"]
```

Sources: [src/components/Latency/index.tsx:193-214](). [src/components/Latency/index.tsx:215-253]()

## Summary

The Voice Processing Pipeline is the central nervous system of the RTVI Web Demo, handling the complete journey of voice data through the system. It combines Voice Activity Detection, real-time communication with backend services, and careful state management to create a seamless conversational experience with minimal latency.

---

