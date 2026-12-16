<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/whisker · page 3 Whisker UI (Frontend) · fetched 2026-11-25 -->

# Whisker UI (Frontend)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/package.json](ui/package.json)
- [ui/src/App.tsx](ui/src/App.tsx)
- [ui/src/state.store.ts](ui/src/state.store.ts)

</details>



The Whisker UI is a React-based web application that provides real-time visualization and debugging capabilities for Pipecat pipelines. It connects to the WhiskerObserver's WebSocket server to display live pipeline graphs, frame data, and processor activity.

This document covers the frontend React application architecture, components, and user interface. For information about the Python backend observer component, see [WhiskerObserver (Python Component)](#2). For setup and getting started instructions, see [Getting Started with UI](#3.1).

## Architecture Overview

The Whisker UI is built as a single-page React application using modern web technologies. It establishes a WebSocket connection to receive real-time pipeline data and renders an interactive debugging interface.

### Frontend Technology Stack

```mermaid
graph TB
    subgraph "React Application"
        App["App.tsx<br/>Main application component"]
        Store["useStore<br/>Zustand state management"]
        Socket["usePipecatSocket<br/>WebSocket hook"]
    end
    
    subgraph "Visualization Layer"
        Graph["Graph component<br/>Cytoscape.js integration"]
        Inspector["FrameInspector<br/>Frame data display"]
        Path["FramePath<br/>Frame routing display"]
    end
    
    subgraph "External Libraries"
        React["React 19.1.1"]
        Zustand["Zustand 5.0.8<br/>State management"]
        Cytoscape["Cytoscape 3.33.1<br/>Graph visualization"]
        WS["WebSocket API<br/>Real-time communication"]
    end
    
    App --> Store
    App --> Socket
    App --> Graph
    App --> Inspector
    App --> Path
    
    Store --> Zustand
    Socket --> WS
    Graph --> Cytoscape
    
    style App fill:#e3f2fd
    style Store fill:#e8f5e8
    style Socket fill:#fff3e0
```

**Sources:** [ui/package.json:12-21](), [ui/src/App.tsx:7-11]()

### Core Data Flow

The UI follows a unidirectional data flow pattern where WebSocket messages update the central state store, which then triggers component re-renders.

```mermaid
sequenceDiagram
    participant WS as "WebSocket Server<br/>:9090"
    participant Hook as "usePipecatSocket"
    participant Store as "useStore<br/>(Zustand)"
    participant Components as "React Components"
    participant User as "User Interface"
    
    WS->>Hook: "PipelineMessage"
    Hook->>Store: "setPipeline()"
    Store->>Store: "Update processors, connections"
    Store->>Components: "State change trigger"
    Components->>User: "Re-render UI"
    
    WS->>Hook: "FrameMessage[]"
    Hook->>Store: "pushFrames()"
    Store->>Store: "Update frames, framePaths"
    Store->>Components: "State change trigger"
    Components->>User: "Update visualizations"
    
    User->>Components: "Click processor node"
    Components->>Store: "setSelectedProcessorById()"
    Store->>Components: "selectedProcessor change"
    Components->>User: "Update inspector view"
```

**Sources:** [ui/src/state.store.ts:63-78](), [ui/src/state.store.ts:80-102]()

## State Management Architecture

The UI uses Zustand for centralized state management through the `useStore` hook. The state structure mirrors the debugging workflow and pipeline data model.

### State Schema

| State Property | Type | Purpose |
|----------------|------|---------|
| `theme` | `"light" \| "dark"` | UI theme preference |
| `wsUrl` | `string` | WebSocket server URL |
| `connected` | `boolean` | Connection status |
| `processors` | `Record<string, Processor>` | Pipeline processors by ID |
| `connections` | `Connection[]` | Processor connections |
| `frames` | `Record<string, FrameMessage[]>` | Frames by processor ID |
| `framePaths` | `Record<number, Processor[]>` | Frame routing paths |
| `selectedProcessor` | `Processor?` | Currently selected processor |
| `selectedFrame` | `FrameMessage?` | Currently selected frame |
| `selectedFramePath` | `FrameMessage?` | Frame for path tracing |

**Sources:** [ui/src/state.store.ts:12-39]()

### State Operations

The store provides specific operations for different types of data updates:

```mermaid
graph LR
    subgraph "Pipeline Operations"
        SetPipeline["setPipeline()<br/>Replaces entire pipeline"]
        PushFrames["pushFrames()<br/>Adds new frame data"]
    end
    
    subgraph "Selection Operations"
        SetProcessor["setSelectedProcessorById()<br/>Select processor node"]
        SetFrame["setSelectedFrame()<br/>Select frame instance"]
        SetPath["setSelectedFramePath()<br/>Select path frame"]
    end
    
    subgraph "Configuration Operations"
        SetTheme["setTheme()<br/>Switch light/dark mode"]
        SetUrl["setWsUrl()<br/>Change WebSocket URL"]
        SetConnected["setConnected()<br/>Update connection status"]
    end
    
    SetPipeline --> |"Clears selections"| SetProcessor
    PushFrames --> |"Updates frame lists"| SetFrame
    SetFrame --> |"Triggers path display"| SetPath
```

**Sources:** [ui/src/state.store.ts:63-78](), [ui/src/state.store.ts:105-114]()

## Component Architecture

The UI consists of specialized React components that handle different aspects of the debugging interface.

### Main Application Layout

The `App` component establishes the overall layout structure with a pipeline visualization on the left and frame inspection tools on the right.

```mermaid
graph TD
    subgraph "App Component Layout"
        TopBar["TopBar<br/>Connection controls, theme toggle"]
        
        subgraph "Left Panel - Pipeline"
            GraphCard["Graph Card<br/>Pipeline visualization"]
            Graph["Graph<br/>Cytoscape integration"]
            GraphTip["Keyboard shortcuts tip"]
        end
        
        subgraph "Right Panel - Inspector"
            FrameCard["Frame Card<br/>Frame data inspection"]
            FrameInspector["FrameInspector<br/>Frame list and details"]
            PathCard["Path Card<br/>Frame routing display"]
            FramePath["FramePath<br/>Processor path visualization"]
            PathTip["Navigation shortcuts tip"]
        end
    end
    
    TopBar --> GraphCard
    TopBar --> FrameCard
    
    GraphCard --> Graph
    GraphCard --> GraphTip
    
    FrameCard --> FrameInspector
    FrameCard --> PathCard
    PathCard --> FramePath
    PathCard --> PathTip
```

**Sources:** [ui/src/App.tsx:19-57]()

### Component Responsibilities

| Component | File | Primary Function |
|-----------|------|------------------|
| `App` | [ui/src/App.tsx]() | Main layout and component orchestration |
| `TopBar` | Referenced in App | Connection management, settings |
| `Graph` | Referenced in App | Pipeline visualization with Cytoscape |
| `FrameInspector` | Referenced in App | Frame data browsing and filtering |
| `FramePath` | Referenced in App | Frame routing path display |

The components are designed to be reactive to state changes, automatically updating when the WebSocket receives new data or when users make selections.

**Sources:** [ui/src/App.tsx:7-11](), [ui/src/App.tsx:16-17]()

## WebSocket Communication

The UI connects to the WhiskerObserver's WebSocket server for real-time data streaming. The connection is managed through the `usePipecatSocket` hook.

### Connection Management

The WebSocket connection uses configurable URL settings with local storage persistence:

```mermaid
graph LR
    subgraph "Connection Configuration"
        Default["Default URL<br/>ws://localhost:9090"]
        Storage["localStorage<br/>wsUrl persistence"]
        State["useStore.wsUrl<br/>Current URL"]
    end
    
    subgraph "Connection States"
        Disconnected["connected: false<br/>Show connect button"]
        Connecting["Establishing connection<br/>WebSocket opening"]
        Connected["connected: true<br/>Streaming data"]
    end
    
    Default --> Storage
    Storage --> State
    State --> Connecting
    Connecting --> Connected
    Connected --> |"Connection lost"| Disconnected
    Disconnected --> |"User reconnect"| Connecting
```

**Sources:** [ui/src/state.store.ts:49-53](), [ui/src/state.store.ts:55-56]()

The WebSocket URL can be customized by users and is persisted in browser local storage for convenience across sessions.

**Sources:** [ui/src/state.store.ts:49-53]()

---

