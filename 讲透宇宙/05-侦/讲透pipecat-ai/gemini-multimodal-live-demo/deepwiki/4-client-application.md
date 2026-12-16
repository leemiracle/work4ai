<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/gemini-multimodal-live-demo · page 4 Client Application · fetched 2026-11-25 -->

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

