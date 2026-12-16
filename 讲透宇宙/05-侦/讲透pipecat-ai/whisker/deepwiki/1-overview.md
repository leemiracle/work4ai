<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/whisker · page 1 Overview · fetched 2026-11-25 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



This document provides a comprehensive overview of **Whisker**, a live graphical debugger for the Pipecat conversational AI framework. Whisker enables real-time visualization and debugging of Pipecat pipeline execution through a two-component architecture: a Python observer that monitors pipeline activity and a React-based UI that provides interactive visualization.

The scope of this document covers the high-level system architecture, core components, data flow patterns, and key debugging capabilities. For detailed installation and integration instructions, see [Installation & Setup](#2.1). For UI-specific functionality, see [Whisker UI (Frontend)](#3).

## System Architecture

Whisker implements a client-server architecture that separates data collection from visualization, enabling non-intrusive monitoring of live Pipecat applications.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Pipecat_Application" ["Pipecat Application (Python Process)"]
        Pipeline["Pipeline"] --> FrameProcessors["Frame Processors"]
        FrameProcessors --> PipelineTask["PipelineTask"]
    end
    
    subgraph "Whisker_Observer" ["WhiskerObserver (Python Component)"]
        Observer["WhiskerObserver"] --> WebSocketServer["WebSocket Server :9090"]
        Observer --> FrameBuffer["Frame Buffer"]
        Observer --> Serializer["Frame Serialization Engine"]
    end
    
    subgraph "Whisker_UI" ["Whisker UI (React Application :5173)"]
        WebSocketClient["WebSocket Client"] --> StateStore["Zustand State Store"]
        StateStore --> GraphViz["Cytoscape Graph Visualization"]
        StateStore --> FrameInspector["Frame Inspector"]
        StateStore --> TopBar["Connection Controls"]
    end
    
    PipelineTask -.->|"observer pattern"| Observer
    FrameProcessors -.->|"frame events"| Observer
    WebSocketServer -->|"real-time data stream"| WebSocketClient
    
    Observer --> FrameBuffer
    Observer --> Serializer
```

**Sources:** [README.md:1-79]()

### Component Integration

The system integrates with existing Pipecat applications through the observer pattern, requiring minimal code changes to enable debugging capabilities.

```mermaid
graph LR
    subgraph "Integration_Points" ["Integration Points"]
        PipecatApp["Pipecat Application"] --> WhiskerObserver["WhiskerObserver(pipeline)"]
        WhiskerObserver --> PipelineTaskObservers["PipelineTask(..., observers=[whisker])"]
    end
    
    subgraph "Communication_Layer" ["Communication Layer"]
        WSServer["WebSocket Server\nws://localhost:9090"] <--> WSClient["WebSocket Client\nhttp://localhost:5173"]
    end
    
    subgraph "Data_Processing" ["Data Processing Pipeline"]
        FrameCapture["Frame Event Capture"] --> Serialization["Frame Serialization"]
        Serialization --> Buffering["Event Buffering"]
        Buffering --> Streaming["Real-time Streaming"]
    end
    
    PipelineTaskObservers -.->|"frame events"| FrameCapture
    Streaming --> WSServer
```

**Sources:** [README.md:42-49]()

## Core Components

### WhiskerObserver (Python Component)

The `WhiskerObserver` class serves as the primary data collection component, implementing the observer pattern to monitor Pipecat pipeline execution without affecting performance.

| Component | Purpose | Key Responsibilities |
|-----------|---------|---------------------|
| `WhiskerObserver` | Pipeline monitoring | Frame event capture, WebSocket server management, client connection handling |
| WebSocket Server | Real-time communication | Streaming pipeline data to UI clients on port 9090 |
| Frame Serialization Engine | Data transformation | Converting Pipecat frames to JSON-serializable format |
| Frame Buffer | Memory management | Buffering frames when UI clients are disconnected |

### Whisker UI (React Frontend)

The React-based frontend provides interactive visualization and debugging tools through a modular component architecture.

| Component | Purpose | Implementation |
|-----------|---------|---------------|
| `TopBar` | Connection management | WebSocket URL configuration, theme switching, connection status |
| Graph Visualization | Pipeline visualization | Cytoscape.js integration for interactive node graphs |
| `FrameInspector` | Frame analysis | Detailed frame payload inspection, filtering, selection management |
| State Management | Data coordination | Zustand store for processors, frames, connections, and UI selections |

**Sources:** [README.md:13-21]()

## Data Flow Architecture

### Real-Time Frame Processing

```mermaid
sequenceDiagram
    participant PP as "Pipecat Pipeline"
    participant WO as "WhiskerObserver"
    participant WS as "WebSocket Server"
    participant UI as "Whisker UI"
    participant User as "Developer"
    
    Note over PP: "Frame processing begins"
    PP->>WO: "frame_processed() event"
    PP->>WO: "frame_pushed() event"
    
    WO->>WO: "Filter frame types"
    WO->>WO: "Serialize frame data"
    
    alt Client Connected
        WO->>WS: "Queue frame data"
        WS->>UI: "Stream real-time updates"
    else Client Disconnected
        WO->>WO: "Buffer frames (memory growth warning)"
    end
    
    UI->>UI: "Update state store"
    UI->>UI: "Render graph visualization"
    UI->>User: "Display processor activity"
    
    User->>UI: "Select processor/frame"
    UI->>UI: "Update inspector views"
```

**Sources:** [CHANGELOG.md:12-13](), [README.md:51-55]()

### Frame Type Handling

Whisker implements selective frame monitoring to manage data volume and focus on relevant debugging information.

```mermaid
graph TD
    subgraph "Frame_Types" ["Frame Type Processing"]
        AllFrames["All Pipeline Frames"] --> FrameFilter["Frame Type Filter"]
        
        FrameFilter --> IncludedFrames["Included Frame Types"]
        FrameFilter --> ExcludedFrames["Excluded Frame Types"]
        
        ExcludedFrames --> InputAudioRawFrame["InputAudioRawFrame\n(ignored by default)"]
        
        IncludedFrames --> TextFrame["Text Frames"]
        IncludedFrames --> AudioFrame["Audio Frames"]
        IncludedFrames --> CustomFrames["Custom Frame Types"]
    end
    
    subgraph "Processing_Pipeline" ["Frame Processing Pipeline"]
        IncludedFrames --> Serialization["JSON Serialization"]
        Serialization --> PathTracking["Frame Path Tracking"]
        PathTracking --> UIStreaming["UI Data Streaming"]
    end
```

**Sources:** [CHANGELOG.md:19-20]()

## Key Debugging Capabilities

### Live Pipeline Visualization

Whisker provides real-time visual feedback of pipeline execution through interactive graph components:

- **Processor Activity Monitoring**: Visual indication when frame processors are active
- **Frame Path Tracing**: Complete visualization of frame routing through pipeline components  
- **Interactive Node Selection**: Click-to-inspect functionality for detailed frame analysis
- **Real-time Graph Updates**: Dynamic graph modifications as pipeline structure changes

### Frame Inspection and Filtering

The debugging interface offers comprehensive frame analysis tools:

- **Frame Type Filtering**: Filter display by specific frame types for focused debugging
- **Payload Inspection**: Detailed view of frame contents and metadata
- **Event Timeline**: Historical view of frame processing events
- **Selection-based Analysis**: Context-sensitive frame information based on processor selection

**Sources:** [README.md:15-21](), [CHANGELOG.md:33-34]()

## Development and Deployment

### System Requirements

| Component | Requirements |
|-----------|-------------|
| Python Backend | Python 3.10+, Pipecat framework installed |
| UI Frontend | Node.js 20+, Modern web browser with WebSocket support |
| Network | Localhost ports 9090 (WebSocket) and 5173 (UI) available |

### Distribution Model

- **Python Component**: Distributed via PyPI as `pipecat-ai-whisker` package
- **UI Component**: Source-based deployment through Git repository cloning
- **Communication**: WebSocket protocol for real-time data streaming between components

**Sources:** [README.md:28-31](), [README.md:36-37]()

---

