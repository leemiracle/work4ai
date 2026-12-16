<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/pipecat-client-web · page 3 React Client · fetched 2026-11-25 -->

# React Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client-js/README.md](client-js/README.md)
- [client-js/package.json](client-js/package.json)
- [client-react/README.md](client-react/README.md)
- [client-react/package.json](client-react/package.json)
- [client-react/src/index.ts](client-react/src/index.ts)
- [package-lock.json](package-lock.json)

</details>



The `@pipecat-ai/client-react` package provides React-specific abstractions, components, and hooks for building voice and video AI applications with Pipecat. It wraps the core `@pipecat-ai/client-js` functionality with React patterns including Context API, custom hooks, and pre-built UI components.

This page covers the architecture and components of the React client. For detailed information about:
- Setting up providers and context, see [Provider Setup](#3.1)
- Managing device and connection state, see [State Management](#3.2)  
- Rendering audio and video, see [Media Components](#3.3)
- Headless control components, see [Control Components](#3.4)
- Custom hooks for accessing client functionality, see [Hooks](#3.5)
- The underlying JavaScript client, see [Core JavaScript Client](#2)

## Package Structure

The React client is published as `@pipecat-ai/client-react` and has peer dependencies on `@pipecat-ai/client-js`, `react` (>=18), and `react-dom` (>=18). It uses Jotai for reactive state management.

```
@pipecat-ai/client-react
├── PipecatClientProvider      (Root context provider)
├── Components                  (UI components)
│   ├── PipecatClientAudio
│   ├── PipecatClientVideo
│   ├── PipecatClientCamToggle
│   ├── PipecatClientMicToggle
│   ├── PipecatClientScreenShareToggle
│   └── VoiceVisualizer
└── Hooks                       (Custom React hooks)
    ├── usePipecatClient
    ├── usePipecatClientCamControl
    ├── usePipecatClientMicControl
    ├── usePipecatClientMediaDevices
    ├── usePipecatClientMediaTrack
    ├── usePipecatClientScreenShareControl
    ├── usePipecatClientTransportState
    └── useRTVIClientEvent
```

**Sources:** [client-react/package.json:1-45](), [client-react/src/index.ts:1-40](), [client-react/README.md:1-299]()

## Relationship to Core Client

The React client is a thin wrapper around `PipecatClient` from `@pipecat-ai/client-js`. It does not reimplement client functionality, but instead provides React-friendly access patterns to the underlying client instance.

### Core Client Wrapping Pattern

```mermaid
graph TB
    subgraph "Application Layer"
        App["React Application"]
    end
    
    subgraph "@pipecat-ai/client-react"
        Provider["PipecatClientProvider"]
        Hooks["Custom Hooks<br/>- usePipecatClient<br/>- usePipecatClientMicControl<br/>- usePipecatClientMediaDevices<br/>etc."]
        Components["React Components<br/>- PipecatClientAudio<br/>- PipecatClientVideo<br/>- PipecatClientCamToggle<br/>etc."]
    end
    
    subgraph "@pipecat-ai/client-js"
        Client["PipecatClient"]
        Events["RTVIEvent System"]
    end
    
    App -->|"provides client instance"| Provider
    Provider -->|"React.Context"| Hooks
    Provider -->|"React.Context"| Components
    
    Hooks -->|"access & control"| Client
    Components -->|"access & control"| Client
    
    Client -->|"emits"| Events
    Events -->|"useRTVIClientEvent"| Hooks
    Events -->|"subscription"| Components
    
    style Provider fill:#ffe1f5
    style Client fill:#e1f5ff
```

**Sources:** [README.md:12-15](), [client-react/README.md:1-299]()

## Architecture Overview

The React client follows a provider-consumer pattern with centralized state management. The architecture consists of three main layers:

### React Client Layer Architecture

```mermaid
graph TB
    subgraph "Provider Layer"
        PCP["PipecatClientProvider<br/>(client-react/src/PipecatClientProvider)"]
        PCSP["PipecatClientStateProvider<br/>(client-react/src/PipecatClientState)"]
        RTVICP["RTVIEventContext<br/>(client-react/src/RTVIClientProvider)"]
    end
    
    subgraph "State Layer - Jotai Atoms"
        MicAtom["micEnabledAtom"]
        CamAtom["camEnabledAtom"]
        ScreenAtom["screenShareEnabledAtom"]
        TransportAtom["transportStateAtom"]
        DeviceAtoms["Device State Atoms<br/>- availableMicsAtom<br/>- availableCamsAtom<br/>- selectedMicAtom<br/>etc."]
    end
    
    subgraph "Consumer Layer"
        HooksLayer["React Hooks<br/>- usePipecatClient<br/>- usePipecatClientMicControl<br/>- usePipecatClientMediaDevices<br/>- useRTVIClientEvent<br/>etc."]
        ComponentsLayer["React Components<br/>- PipecatClientAudio<br/>- PipecatClientVideo<br/>- PipecatClientCamToggle<br/>- PipecatClientMicToggle<br/>etc."]
    end
    
    subgraph "Core Client"
        PCClient["PipecatClient<br/>(@pipecat-ai/client-js)"]
    end
    
    PCP -->|"wraps"| PCClient
    PCP -->|"provides"| RTVICP
    PCSP -->|"manages"| MicAtom
    PCSP -->|"manages"| CamAtom
    PCSP -->|"manages"| ScreenAtom
    PCSP -->|"manages"| TransportAtom
    PCSP -->|"manages"| DeviceAtoms
    
    RTVICP -->|"event subscriptions"| PCClient
    PCSP -->|"syncs with"| PCClient
    
    HooksLayer -->|"useContext"| RTVICP
    HooksLayer -->|"useAtom"| MicAtom
    HooksLayer -->|"useAtom"| CamAtom
    HooksLayer -->|"useAtom"| DeviceAtoms
    
    ComponentsLayer -->|"uses"| HooksLayer
    ComponentsLayer -->|"accesses"| PCClient
```

**Sources:** [client-react/src/index.ts:1-40](), [package-lock.json:48-73]()

## Provider System

The React client uses a hierarchical provider system to make the `PipecatClient` instance and related state available throughout the component tree.

### Provider Hierarchy

| Provider | Purpose | Context Provided |
|----------|---------|------------------|
| `PipecatClientProvider` | Root provider that wraps the `PipecatClient` instance | Client instance access |
| `PipecatClientStateProvider` | Manages device and connection state using Jotai | Reactive device state atoms |
| `RTVIEventContext` | Enables event subscription throughout the tree | Event handler registration |

### Typical Provider Setup

Applications must wrap their component tree with `PipecatClientProvider` and pass a `PipecatClient` instance:

```
<PipecatClientProvider client={pcClient}>
  <App />
  <PipecatClientAudio />
</PipecatClientProvider>
```

The provider automatically sets up:
- React Context for client access
- Event subscription infrastructure
- Jotai atoms for reactive state
- Cleanup on unmount

**Sources:** [client-react/README.md:47-59](), [README.md:27-36]()

## Component Categories

The React client provides two categories of components:

### Media Rendering Components

These components handle audio and video track rendering:

| Component | Purpose | Track Source |
|-----------|---------|--------------|
| `PipecatClientAudio` | Renders bot audio track to `<audio>` element | Bot audio from transport |
| `PipecatClientVideo` | Renders video track to `<video>` element | Bot or local camera |
| `VoiceVisualizer` | Renders audio level visualization to `<canvas>` | Bot or local audio |

### Control Components (Headless)

These are headless components that provide state and handlers via render props:

| Component | Purpose | State Exposed |
|-----------|---------|---------------|
| `PipecatClientCamToggle` | Camera enable/disable control | `isCamEnabled`, `onClick`, `disabled` |
| `PipecatClientMicToggle` | Microphone enable/disable control | `isMicEnabled`, `onClick`, `disabled` |
| `PipecatClientScreenShareToggle` | Screen share enable/disable control | `isScreenShareEnabled`, `onClick`, `disabled` |

**Sources:** [client-react/README.md:45-160](), [client-react/src/index.ts:7-12]()

## Hook System

The React client exposes custom hooks for accessing client functionality and state. All hooks must be used within a `PipecatClientProvider`.

### Hook Categories and Mapping

```mermaid
graph LR
    subgraph "Client Access"
        UseClient["usePipecatClient"]
    end
    
    subgraph "Device Control"
        UseMic["usePipecatClientMicControl"]
        UseCam["usePipecatClientCamControl"]
        UseScreen["usePipecatClientScreenShareControl"]
        UseDevices["usePipecatClientMediaDevices"]
    end
    
    subgraph "Media Tracks"
        UseTrack["usePipecatClientMediaTrack"]
    end
    
    subgraph "State & Events"
        UseTransport["usePipecatClientTransportState"]
        UseEvent["useRTVIClientEvent"]
    end
    
    UseClient -->|"returns"| ClientInstance["PipecatClient instance"]
    
    UseMic -->|"controls"| MicState["enableMic, isMicEnabled"]
    UseCam -->|"controls"| CamState["enableCam, isCamEnabled"]
    UseScreen -->|"controls"| ScreenState["enableScreenShare, isScreenShareEnabled"]
    UseDevices -->|"provides"| DeviceState["availableMics, availableCams,<br/>selectedMic, selectedCam,<br/>updateMic, updateCam"]
    
    UseTrack -->|"returns"| Track["MediaStreamTrack | null"]
    
    UseTransport -->|"returns"| TransportState["TransportState enum"]
    UseEvent -->|"subscribes to"| EventEmitter["RTVIEvent emissions"]
```

**Sources:** [client-react/README.md:161-299](), [client-react/src/index.ts:13-20]()

## State Management with Jotai

The React client uses Jotai for reactive state management. Jotai atoms track:

- Microphone enabled state (`micEnabledAtom`)
- Camera enabled state (`camEnabledAtom`)
- Screen share enabled state (`screenShareEnabledAtom`)
- Transport connection state (`transportStateAtom`)
- Available and selected media devices (various device atoms)

Hooks access these atoms using `useAtom` and `useAtomValue`, providing automatic re-renders when state changes. The `PipecatClientStateProvider` synchronizes these atoms with the underlying `PipecatClient` instance by subscribing to relevant events.

**Sources:** [package-lock.json:52-53](), [client-react/package.json:42-44]()

## Integration Pattern

### Typical Integration Flow

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Provider as "PipecatClientProvider"
    participant Hook as "Custom Hook<br/>(e.g., usePipecatClient)"
    participant Client as "PipecatClient"
    participant Transport as "Transport"
    
    App->>Client: new PipecatClient({ transport })
    App->>Provider: <PipecatClientProvider client={client}>
    Provider->>Provider: Setup React Context
    Provider->>Provider: Initialize Jotai atoms
    Provider->>Client: Subscribe to events
    
    Note over App,Transport: User interaction
    App->>Hook: const client = usePipecatClient()
    Hook->>Provider: useContext()
    Provider-->>Hook: client instance
    Hook-->>App: client
    
    App->>Client: client.startBotAndConnect()
    Client->>Transport: connect()
    Transport-->>Client: Connected
    Client->>Provider: Emit RTVIEvent.Connected
    Provider->>Provider: Update Jotai atoms
    Provider-->>App: Re-render consumers
```

**Sources:** [README.md:86-135](), [client-react/README.md:14-43]()

## Type Safety

The React client maintains full TypeScript type safety by re-exporting types from `@pipecat-ai/client-js`. Components and hooks are fully typed, including:

- Generic parameters for hook return types
- Strongly-typed event handlers
- Typed render prop parameters
- MediaStreamTrack types for video and audio tracks

This ensures compile-time safety when using the React client with TypeScript applications.

**Sources:** [client-react/package.json:35-36](), [client-js/package.json:1-48]()

---

