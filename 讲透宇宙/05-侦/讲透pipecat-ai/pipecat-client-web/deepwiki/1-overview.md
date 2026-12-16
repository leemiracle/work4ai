<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/pipecat-client-web · page 1 Overview · fetched 2026-11-25 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client-js/README.md](client-js/README.md)
- [client-js/package.json](client-js/package.json)
- [client-react/README.md](client-react/README.md)
- [client-react/package.json](client-react/package.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



The Pipecat Client Web repository provides a client-side SDK for building web applications that interact with Pipecat's real-time AI services. The repository contains TypeScript libraries for managing communication with Pipecat servers, handling media streams, and building UI components.

For detailed information about architecture specifics, see [Architecture](1.1). For a breakdown of individual packages, see [Packages](1.2).

## Repository Structure

The Pipecat Client Web codebase is organized as a monorepo containing two primary packages:

```mermaid
graph TD
    Root["pipecat-client-web (Monorepo)"]
    ClientJS["@pipecat-ai/client-js (Core Library)"]
    ClientReact["@pipecat-ai/client-react (React Components)"]
    
    Root --> ClientJS
    Root --> ClientReact
    ClientReact -.->|"peer dependency"| ClientJS
```

Sources: [package.json:1-21](), [README.md:10-16]()

| Package | Description | Purpose |
|---------|-------------|---------|
| `@pipecat-ai/client-js` | Core JavaScript SDK | Provides the foundational client for communicating with Pipecat servers |
| `@pipecat-ai/client-react` | React component library | Offers React components and hooks for building UI interfaces |

## Core Components

The system revolves around several key components with the `RTVIClient` at its center:

```mermaid
graph TD
    RTVIClient["RTVIClient"]
    Transport["Transport (Abstract)"]
    MessageDispatcher["MessageDispatcher"]
    EventSystem["RTVIEvent System"]
    Config["RTVIClientConfigOption"]
    
    RTVIClient --> Transport
    RTVIClient --> MessageDispatcher
    RTVIClient --> EventSystem
    RTVIClient --> Config
    
    subgraph "@pipecat-ai/client-js"
        RTVIClient
        Transport
        MessageDispatcher
        EventSystem
        Config
        Helpers["LLM/TTS Helpers"]
    end
    
    RTVIClient --> Helpers
```

Sources: [README.md:17-56](), [CHANGELOG.md:10-90]()

The `RTVIClient` class provides methods for:
- Connecting to Pipecat servers
- Managing media streams (audio/video)
- Sending actions to bots
- Handling bot responses
- Managing configuration

## Communication Flow

This diagram illustrates the communication flow between the client application, Pipecat Client SDK, and server:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "RTVIClient"
    participant Trans as "Transport"
    participant Server as "Pipecat Server"
    participant AI as "AI Services"
    
    App->>Client: "new RTVIClient(options)"
    App->>Client: "connect()"
    Client->>Server: "HTTP Connect Request"
    Server-->>Client: "Auth Bundle"
    Client->>Trans: "connect(authBundle)"
    Trans->>Server: "Establish connection"
    Trans->>Server: "sendReadyMessage()"
    Server-->>Trans: "BOT_READY message"
    Trans-->>Client: "Message events"
    Client-->>App: "onBotReady callback/event"
    
    App->>Client: "action(actionData)"
    Client->>Trans: "sendMessage(actionMessage)"
    Trans->>Server: "Send action"
    Server->>AI: "Process with AI"
    AI-->>Server: "AI Response"
    Server-->>Trans: "ACTION_RESPONSE"
    Trans-->>Client: "handleMessage(ACTION_RESPONSE)"
    Client-->>App: "Return action response"
```

Sources: [README.md:77-173](), [client-js/README.md:16-105]()

## Transport System

The SDK requires a transport implementation to handle communication with the server. The transport abstraction is responsible for:

- Establishing and maintaining connections
- Sending and receiving messages
- Managing media streams

```mermaid
graph LR
    Client["RTVIClient"]
    AbstractTransport["Transport (Abstract Class)"]
    DailyTransport["DailyTransport"]
    CustomTransport["CustomTransport"]
    
    Client --> AbstractTransport
    AbstractTransport <|-- DailyTransport
    AbstractTransport <|-- CustomTransport
```

Sources: [README.md:38-56](), [CHANGELOG.md:35-44]()

## React Components and Hooks

The `@pipecat-ai/client-react` package provides React components and hooks for integrating with the SDK:

```mermaid
graph TD
    Provider["RTVIClientProvider"]
    
    Video["RTVIClientVideo"]
    Audio["RTVIClientAudio"]
    MicToggle["RTVIClientMicToggle"]
    CamToggle["RTVIClientCamToggle"]
    Visualizer["VoiceVisualizer"]
    
    UseClient["useRTVIClient"]
    UseEvent["useRTVIClientEvent"]
    UseDevices["useRTVIClientMediaDevices"]
    UseTrack["useRTVIClientMediaTrack"]
    UseTransport["useRTVIClientTransportState"]
    
    Provider --> UseClient
    
    Video --> UseTrack
    Audio --> UseTrack
    
    subgraph "Components"
        Provider
        Video
        Audio
        MicToggle
        CamToggle
        Visualizer
    end
    
    subgraph "Hooks"
        UseClient
        UseEvent
        UseDevices
        UseTrack
        UseTransport
    end
```

Sources: [client-react/README.md:46-234]()

## Event System

The SDK provides a comprehensive event system through the `RTVIEvent` enum:

| Event | Description |
|-------|-------------|
| `RTVIEvent.Connected` | User connected to the session |
| `RTVIEvent.Disconnected` | User disconnected from the session |
| `RTVIEvent.BotConnected` | Bot connected to the session |
| `RTVIEvent.BotDisconnected` | Bot disconnected from the session |
| `RTVIEvent.BotReady` | Bot is ready to interact |
| `RTVIEvent.TransportStateChanged` | Transport state has changed |
| `RTVIEvent.TrackStarted` | Media track has started |
| `RTVIEvent.TrackStopped` | Media track has stopped |
| `RTVIEvent.BotLlmStarted` | Bot LLM response started |
| `RTVIEvent.BotLlmStopped` | Bot LLM response stopped |
| `RTVIEvent.BotTtsStarted` | Bot TTS response started |
| `RTVIEvent.BotTtsStopped` | Bot TTS response stopped |

Sources: [CHANGELOG.md:121-129](), [client-js/README.md:94-105]()

## Basic Usage

To get started with the Pipecat Client Web SDK:

1. Install the required packages:

```bash
npm install @pipecat-ai/client-js
# For React applications
npm install @pipecat-ai/client-react
# Install a transport implementation
npm install @pipecat-ai/daily-transport
```

2. Initialize the client and connect to a bot:

```typescript
import { RTVIClient, RTVIEvent } from "@pipecat-ai/client-js";
import { DailyTransport } from "@pipecat-ai/daily-transport";

const dailyTransport = new DailyTransport();
const rtviClient = new RTVIClient({
  transport: dailyTransport,
  params: {
    baseUrl: "https://your-server-endpoint",
    services: {
      llm: "together",
      tts: "cartesia",
    },
    // Configuration options...
  },
  enableMic: true,
  enableCam: false,
  callbacks: {
    onBotReady: () => {
      console.log("Bot is ready to chat!");
    },
    // Other callbacks...
  },
});

// Connect to the bot
await rtviClient.connect();

// Listen for events
rtviClient.on(RTVIEvent.BotReady, () => {
  console.log("Bot is ready");
});
```

Sources: [README.md:77-173](), [client-js/README.md:16-105]()

3. For React applications, use the provided components and hooks:

```jsx
import { RTVIClientProvider, RTVIClientAudio, useRTVIClient } from "@pipecat-ai/client-react";

function App() {
  return (
    <RTVIClientProvider client={rtviClient}>
      <MyComponent />
      <RTVIClientAudio />
    </RTVIClientProvider>
  );
}

function MyComponent() {
  const client = useRTVIClient();
  return <button onClick={() => client.connect()}>Connect</button>;
}
```

Sources: [client-react/README.md:14-44]()

## Recent Changes

Recent notable changes to the library include:

- Added screen sharing methods (`startScreenShare` and `stopScreenShare`) - [CHANGELOG.md:36-39]()
- The library was renamed from RTVI to Pipecat, with updated package names - [CHANGELOG.md:54-58]()
- Added methods to get and control the underlying transport - [CHANGELOG.md:12-14]()
- Added support for handling fatal transport errors - [CHANGELOG.md:14-15]()

Sources: [CHANGELOG.md:10-60]()

## Related Documentation

For more detailed information about specific aspects of the SDK, refer to the following wiki pages:

- [Architecture](1.1) - Detailed architecture overview
- [Packages](1.2) - Information about the packages in the monorepo
- [Build Process](1.3) - How to build and use the libraries
- [Core JavaScript Client](2) - Documentation of the `@pipecat-ai/client-js` package
- [React Components](3) - Documentation of the `@pipecat-ai/client-react` package
- [Usage Guides](4) - Practical guides for using the library

---

