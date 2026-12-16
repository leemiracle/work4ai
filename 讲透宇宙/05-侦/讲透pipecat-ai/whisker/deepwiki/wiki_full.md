# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [pipecat/src/pipecat_whisker/observer.py](pipecat/src/pipecat_whisker/observer.py)
- [ui/src/state.store.ts](ui/src/state.store.ts)

</details>



This document describes the technical architecture of Whisker, including the core components, their interactions, and the data flow between the Python observer and React UI. This covers the system-level design and component relationships.

For installation and setup instructions, see [Installation & Setup](#2.1). For detailed API documentation, see [API Reference](#2.2). For UI component details, see [UI Components](#3.2).

## Architecture Overview

Whisker implements a client-server architecture with real-time communication between a Python observer component and a React-based visualization interface. The system is designed to provide non-intrusive monitoring of Pipecat pipeline operations.

### High-Level Component Diagram

```mermaid
graph TB
    subgraph "Python Application Process"
        Pipeline["Pipeline"] --> PipelineTask["PipelineTask"]
        PipelineTask --> FrameProcessor1["FrameProcessor"]
        PipelineTask --> FrameProcessor2["FrameProcessor"] 
        PipelineTask --> FrameProcessorN["..."]
        
        WhiskerObserver["WhiskerObserver<br/>(BaseObserver)"] --> WebSocketServer["WebSocket Server<br/>localhost:9090"]
        
        PipelineTask -.->|"observes via<br/>on_process_frame()<br/>on_push_frame()"| WhiskerObserver
    end
    
    subgraph "Browser Process"
        ReactApp["React Application<br/>localhost:5173"] --> WebSocketClient["WebSocket Client"]
        ReactApp --> ZustandStore["useStore<br/>(Zustand)"]
        ReactApp --> CytoscapeGraph["Graph Visualization<br/>(Cytoscape.js)"]
        
        ZustandStore --> ProcessorState["processors: Record<string, Processor>"]
        ZustandStore --> FrameState["frames: Record<string, FrameMessage[]>"]
        ZustandStore --> ConnectionState["connections: Connection[]"]
    end
    
    WebSocketServer <-->|"JSON Messages<br/>pipeline, frame events"| WebSocketClient
```

**Sources**: [pipecat/src/pipecat_whisker/observer.py:85-351](), [ui/src/state.store.ts:12-115]()

## Core Components

### WhiskerObserver (Python Backend)

The `WhiskerObserver` class is the primary backend component responsible for monitoring pipeline operations and serving data to clients.

#### Key Responsibilities

| Component | Class/Function | Purpose |
|-----------|----------------|---------|
| Observer Core | `WhiskerObserver` | Extends `BaseObserver` to monitor frame events |
| WebSocket Server | `_start_task_handler()` | Manages WebSocket server lifecycle |
| Client Handler | `_server_handler()` | Handles individual client connections |
| Data Serialization | `dataclass_serializer()` | Converts frame data to JSON |
| Batch Processing | `_send_task_handler()` | Batches messages for performance |
| Pipeline Discovery | `_send_pipeline()` | Traverses and serializes pipeline structure |

```mermaid
graph LR
    subgraph "WhiskerObserver Internal Architecture"
        Init["__init__()<br/>pipeline, host, port<br/>exclude_frames"] --> ServerTask["_server_task<br/>(asyncio.Task)"]
        Init --> SendTask["_send_task<br/>(asyncio.Task)"]
        Init --> SendQueue["_send_queue<br/>(asyncio.Queue)"]
        
        FrameEvents["on_process_frame()<br/>on_push_frame()"] --> SendQueue
        SendQueue --> BatchHandler["_send_task_handler()"]
        BatchHandler --> BatchLogic["_maybe_send_batch()<br/>MAX_BATCH_SIZE_BYTES"]
        
        ServerTask --> ServerHandler["_server_handler()"]
        ServerHandler --> PipelineStructure["_send_pipeline()<br/>processors, connections"]
        
        BatchLogic --> WebSocketSend["_send()<br/>client.send()"]
        PipelineStructure --> WebSocketSend
    end
```

**Sources**: [pipecat/src/pipecat_whisker/observer.py:92-351]()

#### Frame Event Processing Flow

The observer captures two types of events from the Pipecat pipeline:

1. **Frame Processing Events**: When a `FrameProcessor` processes a frame internally
2. **Frame Push Events**: When a `FrameProcessor` pushes a frame to the next processor

```mermaid
sequenceDiagram
    participant FP as "FrameProcessor"
    participant WO as "WhiskerObserver"
    participant Q as "_send_queue"
    participant ST as "_send_task_handler"
    participant WS as "WebSocket Client"
    
    FP->>WO: "on_process_frame(FrameProcessed)"
    WO->>WO: "Check exclude_frames filter"
    WO->>WO: "_send_process_frame()"
    WO->>Q: "Put frame message"
    
    FP->>WO: "on_push_frame(FramePushed)"
    WO->>WO: "Check exclude_frames filter"
    WO->>WO: "_send_push_frame()"
    WO->>Q: "Put frame message"
    
    loop "Continuous batching"
        ST->>Q: "Get message (timeout=0.5s)"
        ST->>ST: "Add to _batch[]"
        ST->>ST: "_maybe_send_batch()"
        ST->>WS: "Send JSON batch"
    end
```

**Sources**: [pipecat/src/pipecat_whisker/observer.py:129-146](), [pipecat/src/pipecat_whisker/observer.py:183-218]()

### React UI State Management

The frontend uses Zustand for centralized state management, organizing data into logical domains:

#### State Structure

```mermaid
graph TB
    subgraph "useStore (Zustand State)"
        UIState["UI State<br/>theme: Theme<br/>connected: boolean<br/>wsUrl: string"]
        
        PipelineData["Pipeline Data<br/>processors: Record<string, Processor><br/>connections: Connection[]"]
        
        FrameData["Frame Data<br/>frames: Record<string, FrameMessage[]><br/>framePaths: Record<number, Processor[]>"]
        
        SelectionState["Selection State<br/>selectedProcessor?: Processor<br/>selectedFrame?: FrameMessage<br/>selectedFramePath?: FrameMessage"]
    end
    
    subgraph "State Actions"
        PipelineActions["setPipeline(PipelineMessage)<br/>pushFrames(FrameMessage[])"]
        SelectionActions["setSelectedProcessorById(id?: string)<br/>setSelectedFrame(f?: FrameMessage)<br/>setSelectedFramePath(f?: FrameMessage)"]
        UIActions["setTheme(Theme)<br/>setWsUrl(string)<br/>setConnected(boolean)"]
    end
    
    PipelineActions --> PipelineData
    PipelineActions --> FrameData
    SelectionActions --> SelectionState
    UIActions --> UIState
```

**Sources**: [ui/src/state.store.ts:12-39](), [ui/src/state.store.ts:63-115]()

## Data Serialization and Transport

### JSON Message Protocol

Communication between the observer and UI uses a structured JSON protocol over WebSocket:

#### Message Types

| Message Type | Structure | Purpose |
|-------------|-----------|---------|
| `pipeline` | `{type: "pipeline", processors: Processor[], connections: Connection[]}` | Initial pipeline structure |
| `frame` | `{type: "frame", id: number, name: string, from: string, event: "process"\|"push", ...}` | Real-time frame events |

#### Frame Message Structure

```mermaid
graph LR
    subgraph "Frame Event Message"
        FrameMsg["FrameMessage"] --> Type["type: 'frame'"]
        FrameMsg --> ID["id: number<br/>(incrementing counter)"]
        FrameMsg --> Name["name: string<br/>(frame class name)"]
        FrameMsg --> From["from: string<br/>(processor name)"]
        FrameMsg --> Event["event: 'process' | 'push'"]
        FrameMsg --> Direction["direction: 'upstream' | 'downstream'"]
        FrameMsg --> Timestamp["timestamp: number<br/>(time.time_ns() / 1_000_000)"]
        FrameMsg --> Payload["payload: string<br/>(JSON serialized frame)"]
    end
```

**Sources**: [pipecat/src/pipecat_whisker/observer.py:302-336]()

### Serialization Engine

The `dataclass_serializer()` function handles complex object serialization:

```mermaid
graph TD
    Input["Python Object"] --> Check1{{"is_dataclass(obj)?"}}
    Check1 -->|Yes| DataClass["Recursively serialize<br/>asdict() + filter None values"]
    Check1 -->|No| Check2{{"isinstance(obj, bytes)?"}}
    
    Check2 -->|Yes| BytesPlaceholder["Return 'bytes(...)'"]
    Check2 -->|No| Check3{{"isinstance(obj, (list, tuple, set))?"}}
    
    Check3 -->|Yes| ListSerialization["Recursively serialize items"]
    Check3 -->|No| Check4{{"isinstance(obj, dict)?"}}
    
    Check4 -->|Yes| DictSerialization["Recursively serialize values"]
    Check4 -->|No| Check5{{"isinstance(obj, BaseModel)?"}}
    
    Check5 -->|Yes| PydanticModel["obj.model_dump(exclude_none=True)"]
    Check5 -->|No| Check6{{"isinstance(obj, OpenAILLMContext)?"}}
    
    Check6 -->|Yes| LLMContext["obj.get_messages()"]
    Check6 -->|No| Check7{{"isinstance(obj, (int, float, bool, str))?"}}
    
    Check7 -->|Yes| Primitives["Return as-is"]
    Check7 -->|No| TypeName["type(obj).__name__"]
    
    DataClass --> JSONOutput["JSON-serializable dict"]
    BytesPlaceholder --> JSONOutput
    ListSerialization --> JSONOutput
    DictSerialization --> JSONOutput
    PydanticModel --> JSONOutput
    LLMContext --> JSONOutput
    Primitives --> JSONOutput
    TypeName --> JSONOutput
```

**Sources**: [pipecat/src/pipecat_whisker/observer.py:44-83]()

## Performance and Memory Management

### Batching Strategy

The observer implements intelligent message batching to optimize WebSocket performance:

- **Batch Size Limit**: `MAX_BATCH_SIZE_BYTES = 10000` bytes per batch
- **Timeout Flush**: 0.5 second timeout forces batch transmission
- **Memory Management**: Frames are buffered when clients disconnect (noted in changelog)

```mermaid
graph LR
    subgraph "Message Batching Flow"
        FrameEvent["Frame Event"] --> Queue["_send_queue.put()"]
        Queue --> BatchTask["_send_task_handler()"]
        BatchTask --> Batch["_batch.append(msg)"]
        
        Batch --> SizeCheck{{"Size >= MAX_BATCH_SIZE_BYTES?"}}
        SizeCheck -->|Yes| SendBatch["_maybe_send_batch()"]
        SizeCheck -->|No| TimeoutCheck{{"Timeout (0.5s)?"}}
        
        TimeoutCheck -->|Yes| FlushBatch["_maybe_send_batch(flush=True)"]
        TimeoutCheck -->|No| BatchTask
        
        SendBatch --> WebSocket["client.send()"]
        FlushBatch --> WebSocket
    end
```

**Sources**: [pipecat/src/pipecat_whisker/observer.py:183-231](), [CHANGELOG.md:12-13]()

### Frame Filtering

To reduce noise and improve performance, the observer excludes certain high-frequency frame types by default:

- **Default Exclusions**: `InputAudioRawFrame`, `BotSpeakingFrame`
- **Configurable**: `exclude_frames` parameter in constructor
- **Filter Logic**: Applied in both `on_process_frame()` and `on_push_frame()`

**Sources**: [pipecat/src/pipecat_whisker/observer.py:98](), [pipecat/src/pipecat_whisker/observer.py:135](), [pipecat/src/pipecat_whisker/observer.py:144]()

## Pipeline Structure Discovery

The observer automatically discovers and serializes the complete pipeline structure by traversing the processor graph:

```mermaid
graph TB
    subgraph "Pipeline Traversal Algorithm"
        Start["traverse(curr, prev, parent)"] --> AddProcessor["Add processor to list<br/>{id, name, parent, type}"]
        AddProcessor --> CheckConnections{{"prev && !curr.entry_processors?"}}
        CheckConnections -->|Yes| AddConnections["Add connections<br/>{from: p.name, to: curr.name}"]
        CheckConnections -->|No| CheckEntry{{"curr.entry_processors?"}}
        
        CheckEntry -->|Yes| TraverseEntry["Traverse each entry_processor"]
        CheckEntry -->|No| SetCurrent["new_prev = [curr]"]
        
        TraverseEntry --> CombineResults["Combine entry results"]
        CombineResults --> CheckNext{{"curr.next?"}}
        SetCurrent --> CheckNext
        
        CheckNext -->|Yes| TraverseNext["traverse(curr.next, new_prev, parent)"]
        CheckNext -->|No| Return["Return new_prev"]
        
        TraverseNext --> Return
    end
```

**Sources**: [pipecat/src/pipecat_whisker/observer.py:243-283]()

---

# Page: WhiskerObserver (Python Component)

# WhiskerObserver (Python Component)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pipecat/src/pipecat_whisker/__init__.py](pipecat/src/pipecat_whisker/__init__.py)
- [pipecat/src/pipecat_whisker/observer.py](pipecat/src/pipecat_whisker/observer.py)

</details>



This page documents the `WhiskerObserver` class, which is the core Python component that enables live debugging of Pipecat pipelines. The `WhiskerObserver` integrates with Pipecat's observer system to capture frame processing events and streams this data to connected clients via WebSocket.

For information about setting up and using the observer, see [Installation & Setup](#2.1). For complete API details, see [API Reference](#2.2). For the frontend visualization interface, see [Whisker UI (Frontend)](#3).

## Core Architecture

The `WhiskerObserver` extends Pipecat's `BaseObserver` to non-intrusively monitor pipeline operations. It operates as a WebSocket server that accepts a single client connection and streams real-time pipeline data.

```mermaid
graph TB
    subgraph "Pipecat Pipeline"
        PT["PipelineTask"]
        FP1["FrameProcessor A"]
        FP2["FrameProcessor B"] 
        FP3["FrameProcessor C"]
        
        PT --> |"observers=[whisker]"| FP1
        FP1 --> FP2
        FP2 --> FP3
    end
    
    subgraph "WhiskerObserver"
        WO["WhiskerObserver"]
        SM["_server_handler()"]
        STM["_send_task_handler()"]
        SQ["_send_queue"]
        B["_batch[]"]
    end
    
    subgraph "Event Processing"
        OPF["on_process_frame()"]
        OPS["on_push_frame()"]
        SPF["_send_process_frame()"]
        SPS["_send_push_frame()"]
    end
    
    subgraph "WebSocket Client"
        WC["Whisker UI"]
    end
    
    FP1 --> |"FrameProcessed events"| OPF
    FP2 --> |"FramePushed events"| OPS
    FP3 --> |"FrameProcessed events"| OPF
    
    OPF --> SPF
    OPS --> SPS
    SPF --> SQ
    SPS --> SQ
    
    WO --> SM
    WO --> STM
    STM --> |"poll queue"| SQ
    STM --> |"batch messages"| B
    SM --> |"WebSocket :9090"| WC
    STM --> |"send batched data"| WC
```

*Sources: [pipecat/src/pipecat_whisker/observer.py:85-120]()*

## Observer Integration

The `WhiskerObserver` implements Pipecat's observer pattern by extending `BaseObserver` and implementing frame event handlers. When integrated with a `PipelineTask`, it receives notifications for all frame processing operations.

```mermaid
graph LR
    subgraph "Pipecat Observer System"
        BO["BaseObserver"]
        FPE["FrameProcessed"]
        FPU["FramePushed"]
    end
    
    subgraph "WhiskerObserver Implementation"
        WO["WhiskerObserver"]
        OPF["on_process_frame(data: FrameProcessed)"]
        OPUF["on_push_frame(data: FramePushed)"]
    end
    
    subgraph "Frame Filtering"
        EF["_exclude_frames"]
        IAF["InputAudioRawFrame"]
        BSF["BotSpeakingFrame"]
    end
    
    BO --> WO
    FPE --> OPF
    FPU --> OPUF
    
    OPF --> |"isinstance() check"| EF
    OPUF --> |"isinstance() check"| EF
    EF --> IAF
    EF --> BSF
```

*Sources: [pipecat/src/pipecat_whisker/observer.py:129-146](), [pipecat/src/pipecat_whisker/observer.py:92-113]()*

## Frame Serialization System

The observer includes a sophisticated serialization system to convert Pipecat frames into JSON-transmittable format. The `dataclass_serializer` function handles various Python types commonly found in frames.

| Type | Serialization Strategy |
|------|----------------------|
| `dataclass` | Recursive conversion via `asdict()` |
| `bytes` | Replaced with `"bytes(...)"` string |
| `BaseModel` (Pydantic) | Uses `model_dump(exclude_none=True)` |
| `OpenAILLMContext` | Extracts messages via `get_messages()` |
| `list`, `tuple`, `set` | Recursive element processing |
| `dict` | Recursive key-value processing |
| Unknown types | Type name string (`type(obj).__name__`) |

```mermaid
graph TB
    subgraph "Frame Processing Pipeline"
        F["Frame Object"]
        DS["dataclass_serializer()"]
        DTJ["dataclass_to_json()"]
        JSON["JSON String"]
    end
    
    subgraph "Type Handlers"
        DC["is_dataclass()"]
        BM["isinstance(BaseModel)"]
        OAI["isinstance(OpenAILLMContext)"]
        BY["isinstance(bytes)"]
        PRIM["int, float, bool, str"]
    end
    
    F --> DS
    DS --> DC
    DS --> BM
    DS --> OAI
    DS --> BY
    DS --> PRIM
    DS --> DTJ
    DTJ --> |"json.dumps()"| JSON
```

*Sources: [pipecat/src/pipecat_whisker/observer.py:44-83]()*

## WebSocket Server Architecture

The `WhiskerObserver` runs two primary async tasks: `_start_task_handler` manages the WebSocket server lifecycle, while `_send_task_handler` processes the message queue and handles batching.

```mermaid
sequenceDiagram
    participant WO as "WhiskerObserver.__init__()"
    participant STH as "_start_task_handler"
    participant SH as "_server_handler"
    participant SETH as "_send_task_handler"
    participant Client as "WebSocket Client"
    
    WO->>STH: "asyncio.create_task()"
    WO->>SETH: "asyncio.create_task()"
    STH->>STH: "serve(host, port)"
    
    Client->>SH: "WebSocket connect"
    SH->>SH: "Check _client is None"
    SH->>Client: "Send pipeline structure"
    
    loop "Frame Events"
        WO->>SETH: "_send_queue.put(msg)"
        SETH->>SETH: "Batch messages"
        SETH->>Client: "Send batch via WebSocket"
    end
    
    Client->>SH: "Connection closed"
    SH->>WO: "_client = None"
```

*Sources: [pipecat/src/pipecat_whisker/observer.py:147-182](), [pipecat/src/pipecat_whisker/observer.py:183-197]()*

## Message Batching Strategy

To optimize WebSocket performance, the observer implements message batching with size-based constraints. The `_send_task_handler` accumulates messages and sends them when the batch reaches `MAX_BATCH_SIZE_BYTES` (10KB) or after a 0.5-second timeout.

```mermaid
graph TB
    subgraph "Batching Logic"
        SQ["_send_queue"]
        WT["asyncio.wait_for(timeout=0.5)"]
        B["_batch[]"]
        CBI["_compute_batch_index()"]
        MSB["_maybe_send_batch()"]
    end
    
    subgraph "Batch Size Control"
        MAX["MAX_BATCH_SIZE_BYTES = 10000"]
        SIZE["Cumulative message size"]
        IDX["Split index calculation"]
    end
    
    SQ --> WT
    WT --> |"Message received"| B
    WT --> |"TimeoutError"| MSB
    B --> CBI
    CBI --> SIZE
    SIZE --> |"size >= MAX"| IDX
    IDX --> MSB
    CBI --> |"return -1 or index"| MSB
    MSB --> |"WebSocket send"| Client["Connected Client"]
```

*Sources: [pipecat/src/pipecat_whisker/observer.py:198-232](), [pipecat/src/pipecat_whisker/observer.py:41]()*

## Pipeline Structure Discovery

When a client connects, the observer traverses the pipeline structure using a recursive `traverse` function to build the processor graph and connection mapping that gets sent as the initial pipeline message.

```mermaid
graph TB
    subgraph "Pipeline Traversal"
        T["traverse(curr, prev, parent)"]
        EP["curr.entry_processors"]
        N["curr.next"]
        PROC["processors[] list"]
        CONN["connections[] list"]
    end
    
    subgraph "Generated Data"
        PMSG["Pipeline Message"]
        PID["processor.id = processor.name"]
        PTYPE["processor.type = __class__.__name__"]
        CFROM["connection.from"]
        CTO["connection.to"]
    end
    
    T --> EP
    T --> N
    T --> PROC
    T --> CONN
    
    PROC --> PID
    PROC --> PTYPE
    CONN --> CFROM
    CONN --> CTO
    
    PID --> PMSG
    PTYPE --> PMSG
    CFROM --> PMSG
    CTO --> PMSG
```

*Sources: [pipecat/src/pipecat_whisker/observer.py:233-290]()*

## Configuration Options

The `WhiskerObserver.__init__` method provides several configuration parameters:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `pipeline` | `Pipeline` | Required | Pipeline instance to observe |
| `host` | `str` | `"localhost"` | WebSocket server bind address |
| `port` | `int` | `9090` | WebSocket server port |
| `exclude_frames` | `Tuple[Type[Frame], ...]` | `(InputAudioRawFrame, BotSpeakingFrame)` | Frame types to filter out |

The `exclude_frames` parameter allows filtering high-frequency frames that would create excessive WebSocket traffic without providing debugging value.

*Sources: [pipecat/src/pipecat_whisker/observer.py:92-113]()*

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pipecat/pyproject.toml](pipecat/pyproject.toml)

</details>



This document covers the installation of the `pipecat-ai-whisker` Python package and integration of `WhiskerObserver` into your Pipecat applications. This enables the backend observation and WebSocket server components that feed data to the Whisker UI.

For information about setting up and running the React-based debugging UI, see [Getting Started with UI](#3.1). For detailed API documentation of WhiskerObserver methods and configuration, see [API Reference](#2.2).

## Requirements

Whisker requires the following system dependencies:

| Component | Version Requirement | Purpose |
|-----------|-------------------|---------|
| Python | ≥3.10 | Runtime for WhiskerObserver |
| Pipecat | ≥0.0.81 | Core conversational AI framework |
| WebSockets | 13.1-15.0 | Real-time communication |
| Loguru | ~0.7.3 | Logging framework |

**Installation Prerequisites**

```mermaid
graph LR
    PythonEnv["Python 3.10+"] --> PipecatApp["Pipecat Application"]
    PipecatApp --> WhiskerInstall["Install pipecat-ai-whisker"]
    WhiskerInstall --> Integration["Integrate WhiskerObserver"]
    Integration --> UIConnection["Connect Whisker UI"]
```

Sources: [pipecat/pyproject.toml:12](), [README.md:27-31]()

## Package Installation

### Using uv (Recommended)

```bash
uv pip install pipecat-ai-whisker
```

### Using pip

```bash
pip install pipecat-ai-whisker
```

The package name `pipecat-ai-whisker` is defined in the project configuration and includes all necessary dependencies automatically.

Sources: [README.md:35-37](), [pipecat/pyproject.toml:6]()

## Basic Integration

### WhiskerObserver Setup

The core integration involves importing `WhiskerObserver` and adding it to your `PipelineTask`:

```python
from pipecat_whisker import WhiskerObserver

pipeline = Pipeline(...)

whisker = WhiskerObserver(pipeline)

task = PipelineTask(..., observers=[whisker])
```

**Integration Architecture**

```mermaid
graph TD
    Pipeline["Pipeline"] --> WhiskerObserver["WhiskerObserver"]
    WhiskerObserver --> WebSocketServer["WebSocket Server<br/>ws://localhost:9090"]
    WhiskerObserver --> FrameCapture["Frame Event Capture"]
    WhiskerObserver --> Serialization["Data Serialization"]
    
    PipelineTask["PipelineTask"] --> ObserversList["observers=[whisker]"]
    ObserversList --> WhiskerObserver
    
    WebSocketServer --> WhiskerUI["Whisker UI<br/>(React App)"]
```

Sources: [README.md:39-49]()

### Observer Pattern Integration

WhiskerObserver uses the observer pattern to monitor pipeline events without interfering with frame processing:

```mermaid
sequenceDiagram
    participant PT as "PipelineTask"
    participant Pipeline as "Pipeline"
    participant FP as "Frame Processor"
    participant WO as "WhiskerObserver"
    participant WS as "WebSocket Server"
    
    PT->>Pipeline: "Start pipeline execution"
    Pipeline->>FP: "Process frame"
    FP->>WO: "Notify frame event"
    WO->>WO: "Serialize frame data"
    WO->>WS: "Queue for transmission"
    WS->>WS: "Broadcast to connected clients"
```

Sources: [README.md:41-48]()

## Server Configuration

### Default WebSocket Server

WhiskerObserver automatically starts a WebSocket server when instantiated:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| Host | localhost | Server bind address |
| Port | 9090 | WebSocket port |
| Protocol | WebSocket | Communication protocol |
| URL | `ws://localhost:9090` | Client connection endpoint |

### Connection Verification

After integration, the WebSocket server will be available for UI connections. You can verify the setup by checking that:

1. Your Pipecat application starts without errors
2. WebSocket server initializes on port 9090
3. Pipeline events are being captured and queued

**Component Dependencies**

```mermaid
graph LR
    subgraph "Python Dependencies"
        loguru["loguru~=0.7.3<br/>(Logging)"]
        pipecat["pipecat-ai>=0.0.81<br/>(Core Framework)"]
        websockets["websockets 13.1-15.0<br/>(Communication)"]
    end
    
    subgraph "WhiskerObserver"
        WO["WhiskerObserver<br/>Class"]
        WSServer["WebSocket Server<br/>Component"]
        Serializer["Frame Serializer<br/>Component"]
    end
    
    loguru --> WO
    pipecat --> WO
    websockets --> WSServer
    WSServer --> WO
    Serializer --> WO
```

Sources: [README.md:51-55](), [pipecat/pyproject.toml:22-26]()

## Next Steps

Once WhiskerObserver is integrated into your Pipecat application:

1. **Start your Pipecat application** - The WebSocket server will automatically initialize
2. **Set up the Whisker UI** - See [Getting Started with UI](#3.1) for frontend setup
3. **Connect and debug** - Use the React interface to visualize your pipeline in real-time

For advanced configuration options and API details, refer to [API Reference](#2.2). For practical integration examples, see [Basic Pipeline Example](#4.1).

Sources: [README.md:57-78]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pipecat/src/pipecat_whisker/__init__.py](pipecat/src/pipecat_whisker/__init__.py)
- [pipecat/src/pipecat_whisker/observer.py](pipecat/src/pipecat_whisker/observer.py)

</details>



This document provides comprehensive API documentation for the WhiskerObserver Python component. It covers class constructors, methods, configuration options, and data serialization utilities. For installation and integration guidance, see [Installation & Setup](#2.1).

## WhiskerObserver Class

The `WhiskerObserver` class is the core component that monitors Pipecat pipelines and streams real-time data to connected WebSocket clients.

### Class Hierarchy and Structure

```mermaid
classDiagram
    class BaseObserver {
        +cleanup()
        +on_process_frame(data)
        +on_push_frame(data)
    }
    
    class WhiskerObserver {
        -Pipeline _pipeline
        -str _host
        -int _port
        -Tuple _exclude_frames
        -int _id
        -WebSocketServerProtocol _client
        -Task _server_task
        -Task _send_task
        -Queue _send_queue
        -List _batch
        +__init__(pipeline, host, port, exclude_frames)
        +cleanup()
        +on_process_frame(data)
        +on_push_frame(data)
        -_start_task_handler()
        -_server_handler(client)
        -_send_task_handler()
        -_send_pipeline()
        -_send_process_frame(data)
        -_send_push_frame(data)
        -_send(msg)
        -_maybe_send_batch(flush)
        -_compute_batch_index()
    }
    
    BaseObserver <|-- WhiskerObserver
```

**Sources:** [pipecat/src/pipecat_whisker/observer.py:85-351]()

### Constructor

```python
WhiskerObserver(
    pipeline: Pipeline,
    *,
    host: str = "localhost",
    port: int = 9090,
    exclude_frames: Tuple[Type[Frame], ...] = (InputAudioRawFrame, BotSpeakingFrame)
)
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `pipeline` | `Pipeline` | *required* | The Pipecat pipeline to observe and monitor |
| `host` | `str` | `"localhost"` | Host address to bind the WebSocket server |
| `port` | `int` | `9090` | Port number for the WebSocket server |
| `exclude_frames` | `Tuple[Type[Frame], ...]` | `(InputAudioRawFrame, BotSpeakingFrame)` | Frame types to exclude from observation |

**Sources:** [pipecat/src/pipecat_whisker/observer.py:92-108]()

## Event Handling Methods

### Frame Processing Events

#### `on_process_frame(data: FrameProcessed)`

Handles frame processing events from pipeline processors. Filters out excluded frame types and forwards valid frames to the WebSocket client.

**Parameters:**
- `data`: `FrameProcessed` - Event data containing the frame and processor information

**Sources:** [pipecat/src/pipecat_whisker/observer.py:129-136]()

#### `on_push_frame(data: FramePushed)`

Handles frame push events when processors push frames to the next stage in the pipeline.

**Parameters:**
- `data`: `FramePushed` - Event data containing the frame and source processor

**Sources:** [pipecat/src/pipecat_whisker/observer.py:138-145]()

## WebSocket Communication

### Connection Management

```mermaid
sequenceDiagram
    participant Observer as "WhiskerObserver"
    participant Server as "_start_task_handler"
    participant Handler as "_server_handler"
    participant Client as "WebSocket Client"
    participant Sender as "_send_task_handler"
    
    Observer->>Server: "Start WebSocket server"
    Server->>Handler: "Accept client connection"
    Handler->>Client: "Check single client limit"
    alt "Client allowed"
        Handler->>Client: "Set _client connection"
        Handler->>Client: "_send_pipeline()"
        Client->>Handler: "Keep connection alive"
    else "Client rejected"
        Handler->>Client: "Log warning and close"
    end
    
    Observer->>Sender: "Start batch sender task"
    Sender->>Client: "_maybe_send_batch()"
```

**Sources:** [pipecat/src/pipecat_whisker/observer.py:147-182](), [pipecat/src/pipecat_whisker/observer.py:183-196]()

### Message Batching System

The observer implements an efficient batching system to optimize WebSocket communication:

#### `_send_task_handler()`

Continuously processes the send queue and manages message batching with a 0.5-second timeout for automatic flushing.

**Sources:** [pipecat/src/pipecat_whisker/observer.py:183-196]()

#### `_maybe_send_batch(flush: bool = False)`

Sends batched messages to the client when size limits are exceeded or flush is requested.

**Parameters:**
- `flush`: `bool` - Force immediate sending of current batch

**Sources:** [pipecat/src/pipecat_whisker/observer.py:198-218]()

#### `_compute_batch_index()`

Calculates the optimal split point for batches based on the `MAX_BATCH_SIZE_BYTES` constraint (10,000 bytes).

**Returns:** `int` - Index to split batch, or -1 if no split needed

**Sources:** [pipecat/src/pipecat_whisker/observer.py:220-231](), [pipecat/src/pipecat_whisker/observer.py:41]()

## Data Serialization

### Core Serialization Functions

```mermaid
flowchart TD
    Input["Input Object"] --> Serializer["dataclass_serializer()"]
    
    Serializer --> IsDataclass{"is_dataclass(obj)"}
    IsDataclass -->|"Yes"| DataclassPath["asdict() + recursive serialize"]
    IsDataclass -->|"No"| TypeCheck["Check object type"]
    
    TypeCheck --> Bytes{"isinstance(obj, bytes)"}
    Bytes -->|"Yes"| BytesResult["'bytes(...)'"]
    
    TypeCheck --> Collections{"list, tuple, set"}
    Collections -->|"Yes"| RecursiveList["Recursive serialize items"]
    
    TypeCheck --> Dict{"isinstance(obj, dict)"}
    Dict -->|"Yes"| RecursiveDict["Recursive serialize values"]
    
    TypeCheck --> Pydantic{"isinstance(obj, BaseModel)"}
    Pydantic -->|"Yes"| ModelDump["obj.model_dump(exclude_none=True)"]
    
    TypeCheck --> OpenAI{"isinstance(obj, OpenAILLMContext)"}
    OpenAI -->|"Yes"| GetMessages["obj.get_messages()"]
    
    TypeCheck --> Primitives{"int, float, bool, str"}
    Primitives -->|"Yes"| PassThrough["Return as-is"]
    
    TypeCheck --> Unknown{"Unknown type"}
    Unknown -->|"Yes"| TypeName["type(obj).__name__"]
    
    DataclassPath --> Output["JSON-serializable object"]
    BytesResult --> Output
    RecursiveList --> Output
    RecursiveDict --> Output
    ModelDump --> Output
    GetMessages --> Output
    PassThrough --> Output
    TypeName --> Output
    
    Output --> JSONConverter["dataclass_to_json()"]
    JSONConverter --> JSONString["JSON string"]
```

**Sources:** [pipecat/src/pipecat_whisker/observer.py:44-69](), [pipecat/src/pipecat_whisker/observer.py:72-82]()

#### `dataclass_serializer(obj: Any) -> Any`

Recursively converts dataclasses and complex objects to JSON-serializable format.

**Special Handling:**
- `bytes` objects → `"bytes(...)"`
- `BaseModel` (Pydantic) → `model_dump(exclude_none=True)`
- `OpenAILLMContext` → `get_messages()`
- Unknown types → `type(obj).__name__`

**Sources:** [pipecat/src/pipecat_whisker/observer.py:44-69]()

#### `dataclass_to_json(obj: Any, **json_kwargs) -> str`

Converts objects to JSON strings using the serializer.

**Parameters:**
- `obj`: Object to serialize
- `**json_kwargs`: Additional arguments passed to `json.dumps()`

**Sources:** [pipecat/src/pipecat_whisker/observer.py:72-82]()

## Message Protocol

### Pipeline Structure Message

Sent when a client first connects, containing the complete pipeline graph:

```mermaid
graph TD
    Pipeline["_send_pipeline()"] --> Traverse["traverse(curr, prev, parent)"]
    
    Traverse --> ProcessorLoop["For each processor"]
    ProcessorLoop --> ProcessorData["Collect processor info"]
    ProcessorData --> Connections["Build connections"]
    
    Connections --> Message["Build pipeline message"]
    Message --> Send["_send(json.dumps(msg))"]
    
    subgraph "Message Structure"
        Type["type: 'pipeline'"]
        Processors["processors: [{id, name, parent, type}]"]
        ConList["connections: [{from, to}]"]
    end
```

**Sources:** [pipecat/src/pipecat_whisker/observer.py:233-290]()

### Frame Event Messages

#### Process Frame Message Structure

Generated by `_send_process_frame()`:

| Field | Type | Description |
|-------|------|-------------|
| `type` | `str` | Always `"frame"` |
| `id` | `int` | Incremental frame ID |
| `name` | `str` | Frame class name |
| `from` | `str` | Processor name |
| `event` | `str` | Always `"process"` |
| `direction` | `str` | Processing direction (`"up"` or `"down"`) |
| `timestamp` | `float` | Timestamp in milliseconds |
| `payload` | `str` | Serialized frame data |

**Sources:** [pipecat/src/pipecat_whisker/observer.py:292-313]()

#### Push Frame Message Structure  

Generated by `_send_push_frame()`:

| Field | Type | Description |
|-------|------|-------------|
| `type` | `str` | Always `"frame"` |
| `id` | `int` | Incremental frame ID |
| `name` | `str` | Frame class name |
| `from` | `str` | Source processor name |
| `event` | `str` | Always `"push"` |
| `direction` | `str` | Push direction (`"up"` or `"down"`) |
| `timestamp` | `float` | Timestamp in milliseconds |
| `payload` | `str` | Serialized frame data |

**Sources:** [pipecat/src/pipecat_whisker/observer.py:315-336]()

## Resource Management

### `cleanup()`

Asynchronously cleans up resources and shuts down the WebSocket server.

```python
await observer.cleanup()
```

**Sources:** [pipecat/src/pipecat_whisker/observer.py:122-127]()

## Constants and Configuration

| Constant | Value | Description |
|----------|-------|-------------|
| `MAX_BATCH_SIZE_BYTES` | `10000` | Maximum batch size for WebSocket messages |

**Default Excluded Frames:**
- `InputAudioRawFrame` - Raw audio input data
- `BotSpeakingFrame` - Bot speech indicators

**Sources:** [pipecat/src/pipecat_whisker/observer.py:41](), [pipecat/src/pipecat_whisker/observer.py:98]()

---

# Page: Whisker UI (Frontend)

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

# Page: Getting Started with UI

# Getting Started with UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ui/index.html](ui/index.html)
- [ui/package.json](ui/package.json)

</details>



This document covers the setup and initial configuration of the Whisker UI, a React-based web application that provides live visualization of Pipecat pipelines. The UI connects to the `WhiskerObserver` backend via WebSocket to display real-time pipeline graphs and frame inspection capabilities.

For information about integrating the Python backend component, see [Installation & Setup](#2.1). For detailed UI component documentation, see [UI Components](#3.2).

## Prerequisites

Before setting up the Whisker UI, ensure you have:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Node.js | 20+ | Runtime for the React application |
| npm | Latest | Package manager |
| Git | Any | Repository cloning |
| Running `WhiskerObserver` | Any | Backend WebSocket server |

The UI application expects a `WhiskerObserver` WebSocket server to be running on `ws://localhost:9090` for live data streaming.

## UI Setup Workflow

This diagram shows the complete setup process from repository cloning to running application:

```mermaid
flowchart TD
    Start["Start Setup Process"] --> Clone["git clone repository"]
    Clone --> Navigate["cd ui/"]
    Navigate --> Install["npm install"]
    Install --> DevServer["npm run dev"]
    DevServer --> Browser["Open localhost:5173"]
    Browser --> Connect["Connect to ws://localhost:9090"]
    Connect --> Visualize["Live Pipeline Visualization"]
    
    Install --> BuildDeps["Install Dependencies:<br/>- react: ^19.1.1<br/>- cytoscape: ^3.33.1<br/>- zustand: ^5.0.8<br/>- vite: ^7.1.3"]
    DevServer --> ViteConfig["Vite Dev Server<br/>Port: 5173<br/>Hot Module Reload"]
```

Sources: [README.md:59-73](), [ui/package.json:1-30]()

## Installation Steps

### 1. Clone the Repository

```bash
git clone https://github.com/pipecat-ai/whisker.git
```

### 2. Navigate to UI Directory

```bash
cd whisker/ui
```

### 3. Install Dependencies

```bash
npm install
```

This installs the core dependencies defined in `package.json`, including:
- `react` and `react-dom` for the UI framework
- `cytoscape` for graph visualization 
- `zustand` for state management
- `vite` for the development server

### 4. Start Development Server

```bash
npm run dev
```

The `dev` script in `package.json` runs the Vite development server, which typically starts on port 5173.

Sources: [README.md:59-73](), [ui/package.json:6-7]()

## UI Architecture and Connection Flow

This diagram illustrates how the UI components connect to the backend and manage data flow:

```mermaid
graph TB
    subgraph "Browser Environment"
        ViteDevServer["vite dev server<br/>localhost:5173"] --> ReactApp["React Application<br/>main.tsx"]
        ReactApp --> ZustandStore["Zustand State Store<br/>- processors<br/>- frames<br/>- connections"]
        ZustandStore --> CytoscapeGraph["Cytoscape Graph<br/>Pipeline Visualization"]
        ZustandStore --> FrameInspector["Frame Inspector<br/>Frame Details"]
    end
    
    subgraph "WebSocket Connection"
        WSClient["WebSocket Client"] --> WSServer["WhiskerObserver Server<br/>localhost:9090"]
    end
    
    subgraph "Backend Python"
        WSServer --> Observer["WhiskerObserver<br/>Frame Capture"]
        Observer --> PipecatPipeline["Pipecat Pipeline<br/>Frame Processing"]
    end
    
    ReactApp --> WSClient
    WSClient --> |"Real-time frame data"| ZustandStore
```

Sources: [ui/package.json:12-21](), [ui/main.tsx:11](), [README.md:51-56]()

## Accessing the Application

Once the development server starts successfully:

1. **Open your web browser**
2. **Navigate to** `http://localhost:5173`
3. **Verify connection status** in the UI TopBar component

The application will attempt to connect to the WebSocket server at `ws://localhost:9090`. The connection status is displayed in the UI, and you should see pipeline visualization once a Pipecat application with `WhiskerObserver` is running.

## Verifying the Setup

### Connection Status Indicators

The UI provides visual feedback about the WebSocket connection:

| Status | Indication | Action Required |
|--------|------------|-----------------|
| Connected | Green indicator in TopBar | None - ready to debug |
| Disconnected | Red indicator | Start WhiskerObserver backend |
| Connecting | Yellow/pending indicator | Wait for connection |

### Expected UI Elements

After successful setup, the UI displays:
- **TopBar**: Connection controls and theme switcher
- **Graph Canvas**: Cytoscape-powered pipeline visualization  
- **Frame Inspector**: Panel for examining frame details
- **Filter Controls**: Frame type and name filtering

## Troubleshooting Common Issues

### Port Conflicts

If port 5173 is unavailable, Vite will automatically try the next available port. Check the console output for the actual URL.

### WebSocket Connection Failures

Common causes and solutions:

| Issue | Cause | Solution |
|-------|-------|----------|
| Connection refused | No WhiskerObserver running | Start Python backend first |
| Wrong port | Non-default port configuration | Update WebSocket URL in UI |
| Network restrictions | Firewall/proxy blocking | Check network configuration |

### Dependency Installation Issues

If `npm install` fails:
1. Verify Node.js version (20+)
2. Clear npm cache: `npm cache clean --force`
3. Delete `node_modules` and `package-lock.json`, then retry

Sources: [ui/package.json:23-29](), [README.md:67-73]()

## Development Server Configuration

The Vite configuration provides:

| Feature | Benefit |
|---------|---------|
| Hot Module Reload | Instant updates during development |
| TypeScript Support | Type checking and compilation |
| React Fast Refresh | Component state preservation |
| Automatic port selection | Avoids port conflicts |

The `package.json` also includes additional scripts:
- `build`: Production build with TypeScript compilation
- `preview`: Preview production build locally  
- `mock-server`: Run WebSocket mock server for testing

Sources: [ui/package.json:6-10](), [ui/index.html:1-13]()

---

# Page: UI Components

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/src/App.tsx](ui/src/App.tsx)
- [ui/src/components/FrameInspector.tsx](ui/src/components/FrameInspector.tsx)
- [ui/src/components/TopBar.tsx](ui/src/components/TopBar.tsx)

</details>



This document describes the React components that make up the Whisker user interface. It covers the core UI components responsible for connection management, pipeline visualization, and frame inspection. For information about setting up and running the UI application, see [Getting Started with UI](#3.1). For details about how components interact with application state, see [State Management](#3.3).

## Component Architecture

The Whisker UI is built using React with TypeScript and follows a modular component architecture. The main application assembles specialized components for different debugging functions, each with specific responsibilities for displaying pipeline data and managing user interactions.

### Component Hierarchy

```mermaid
graph TD
    App["App"] --> TopBar["TopBar"]
    App --> Graph["Graph"]
    App --> FrameInspector["FrameInspector"]
    App --> FramePath["FramePath"]
    
    FrameInspector --> FrameItem["FrameItem"]
    
    TopBar --> usePipecatSocket["usePipecatSocket()"]
    TopBar --> useStore["useStore()"]
    
    FrameInspector --> useStoreFrames["useStore(frames)"]
    FrameInspector --> useStoreSelected["useStore(selectedProcessor)"]
    
    App --> usePipecatSocket
    App --> useStoreSelections["useStore(selections)"]
```

Sources: [ui/src/App.tsx:1-58](), [ui/src/components/TopBar.tsx:1-68](), [ui/src/components/FrameInspector.tsx:1-126]()

### Data Flow Architecture

```mermaid
sequenceDiagram
    participant User
    participant TopBar
    participant Graph
    participant FrameInspector
    participant StateStore as "useStore"
    participant Socket as "usePipecatSocket"
    
    User->>TopBar: "Change wsUrl input"
    TopBar->>StateStore: "setWsUrl()"
    
    User->>TopBar: "Click Connect"
    TopBar->>Socket: "connect()"
    Socket->>StateStore: "update connected state"
    
    User->>Graph: "Click processor node"
    Graph->>StateStore: "setSelectedProcessor()"
    StateStore->>FrameInspector: "trigger re-render"
    
    User->>FrameInspector: "Click frame item"
    FrameInspector->>StateStore: "setSelectedFrame()"
    FrameInspector->>StateStore: "setSelectedFramePath()"
```

Sources: [ui/src/components/TopBar.tsx:12-67](), [ui/src/components/FrameInspector.tsx:11-66]()

## TopBar Component

The `TopBar` component serves as the primary control interface for WebSocket connection management and application settings. It displays connection status, provides controls for connecting/disconnecting, and offers theme switching functionality.

### Core Functionality

| Feature | Implementation | State Hook |
|---------|---------------|------------|
| Connection Status | Status pill with dynamic styling | `useStore(s => s.connected)` |
| WebSocket URL | Input field for endpoint configuration | `useStore(s => s.wsUrl)` |
| Connect/Disconnect | Toggle button based on connection state | `usePipecatSocket()` |
| Theme Switching | Light/dark mode toggle + keyboard shortcut | `useStore(s => s.theme)` |

The component implements keyboard shortcuts for theme switching, listening for the 'D' key to toggle between light and dark themes [ui/src/components/TopBar.tsx:20-27]().

### Connection Management

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    Disconnected --> Connected : "connect()"
    Connected --> Disconnected : "disconnect()"
    
    state Disconnected {
        [*] --> ShowConnectButton
        ShowConnectButton --> [*]
    }
    
    state Connected {
        [*] --> ShowDisconnectButton
        ShowDisconnectButton --> [*]
    }
```

The TopBar conditionally renders connection controls based on the `connected` state from the store [ui/src/components/TopBar.tsx:44-52](), displaying either a "Connect" button (primary styling) or "Disconnect" button (danger styling).

Sources: [ui/src/components/TopBar.tsx:12-68]()

## FrameInspector Component

The `FrameInspector` component provides detailed frame inspection capabilities for selected processors. It displays a filtered, sortable list of frames and allows users to select individual frames for detailed payload examination.

### Frame Filtering and Display

The component implements real-time filtering through a search input that matches frame names case-insensitively [ui/src/components/FrameInspector.tsx:19-26](). Frames are automatically sorted by timestamp to provide chronological ordering.

```mermaid
graph LR
    FilterInput["filter input"] --> FilterLogic["toLowerCase() match"]
    FramesStore["frames[selectedProcessor.id]"] --> FilterLogic
    FilterLogic --> SortLogic["sort by timestamp"]
    SortLogic --> RenderedList["rendered frame list"]
    
    SelectedProcessor["selectedProcessor"] --> FramesStore
    RenderedList --> FrameItem["FrameItem components"]
```

### FrameItem Component

Each frame in the list is rendered using the `FrameItem` component [ui/src/components/FrameInspector.tsx:69-126](), which displays:

| Element | Description | Styling |
|---------|-------------|---------|
| Direction Arrow | `⬆️` for upstream, `⬇️` for downstream | Based on `frame.direction` |
| Event Type | "PROCESS ⚙️" or "PUSH 🚀" | Based on `frame.event` |
| Frame Name | `#{frame.name}` | Bold formatting |
| Timestamp | ISO string format | Footer note styling |
| Payload | JSON formatted when selected | Expandable pre-wrap display |

### Frame Selection Behavior

When a user clicks a `FrameItem`, the component updates two related state values [ui/src/components/FrameInspector.tsx:56-59]():

- `setSelectedFrame()` - Updates the currently selected frame
- `setSelectedFramePath()` - Updates the frame path visualization

The component implements scroll-into-view behavior for selected frames to ensure they remain visible [ui/src/components/FrameInspector.tsx:82-85]().

Sources: [ui/src/components/FrameInspector.tsx:11-126]()

## Layout Integration

The main `App` component orchestrates all UI components within a structured layout that provides optimal space utilization for debugging workflows.

### Layout Structure

```mermaid
graph TD
    AppDiv["div.app"] --> TopBarComp["TopBar"]
    AppDiv --> LayoutDiv["div.layout"]
    
    LayoutDiv --> PipelineCard["div.card (Pipeline)"]
    LayoutDiv --> InspectorCard["div.card (Inspector)"]
    
    PipelineCard --> GraphH3["h3: Pipeline"]
    PipelineCard --> GraphDiv["div.graph"]
    PipelineCard --> GraphFooter["footer-note"]
    
    GraphDiv --> GraphComp["Graph component"]
    
    InspectorCard --> FramesCard["div.card (Frames)"]
    InspectorCard --> PathCard["div.card (Frame path)"]
    
    FramesCard --> FrameInspectorComp["FrameInspector"]
    PathCard --> FramePathComp["FramePath"]
```

The layout uses flexbox styling with specific flex ratios - the frames section uses `flex: 2` while the frame path section uses `flex: 1`, providing a 2:1 space allocation [ui/src/App.tsx:34-43]().

### Dynamic Content Display

The App component displays contextual information in section headings based on current selections:

- Pipeline section shows static "Pipeline" title
- Frames section shows selected processor name: `Frames (processor: ${selectedProcessor.name})`
- Frame path section shows selected frame name: `Frame path (frame: ${selectedFrame.name})`

These dynamic titles are updated through state subscriptions [ui/src/App.tsx:16-17]() and provide immediate visual feedback about current selections.

Sources: [ui/src/App.tsx:14-58]()

## Component Interactions

### State-Driven Updates

All components interact through the centralized state store rather than direct prop passing. This architecture enables loose coupling and ensures consistent state updates across the application.

```mermaid
graph LR
    StateStore[("useStore()")] 
    
    TopBar --> |"setWsUrl, setTheme"| StateStore
    Graph --> |"setSelectedProcessor"| StateStore  
    FrameInspector --> |"setSelectedFrame, setSelectedFramePath"| StateStore
    
    StateStore --> |"connected, theme, wsUrl"| TopBar
    StateStore --> |"processors, selectedProcessor"| Graph
    StateStore --> |"frames, selectedProcessor, selectedFrame"| FrameInspector
    StateStore --> |"selectedFrame, framePath"| FramePath
```

### User Interaction Patterns

The UI supports several key interaction patterns optimized for debugging workflows:

1. **Processor Selection Flow**: User clicks processor node → Graph updates state → FrameInspector shows relevant frames
2. **Frame Inspection Flow**: User clicks frame → FrameInspector expands payload → FramePath shows frame route  
3. **Connection Management Flow**: User configures URL → clicks connect → TopBar manages WebSocket lifecycle

These patterns are supported by keyboard shortcuts and visual feedback to enhance the debugging experience [ui/src/App.tsx:28-53]().

Sources: [ui/src/App.tsx:14-58](), [ui/src/components/TopBar.tsx:12-68](), [ui/src/components/FrameInspector.tsx:11-66]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/src/components/TopBar.tsx](ui/src/components/TopBar.tsx)
- [ui/src/state.store.ts](ui/src/state.store.ts)

</details>



This document describes how the Whisker UI manages application state using Zustand. It covers the centralized state store structure, different categories of state data, update patterns, and how React components interact with the state.

For information about the UI components that consume this state, see [UI Components](#3.2). For details about WebSocket communication that drives state updates, see [System Architecture](#1.1).

## State Store Architecture

The Whisker UI uses Zustand to manage all application state in a single centralized store. The store is defined in [ui/src/state.store.ts:41-115]() as the `useStore` hook, which provides both state values and update functions to React components.

### State Store Structure

```mermaid
graph TD
    subgraph "useStore (Zustand Store)"
        subgraph "UI State"
            theme["theme: Theme"]
            setTheme["setTheme()"]
        end
        
        subgraph "Connection State"
            wsUrl["wsUrl: string"]
            connected["connected: boolean"]
            setWsUrl["setWsUrl()"]
            setConnected["setConnected()"]
        end
        
        subgraph "Pipeline Data"
            processors["processors: Record<string, Processor>"]
            connections["connections: Connection[]"]
            setPipeline["setPipeline()"]
        end
        
        subgraph "Frame Data"
            frames["frames: Record<string, FrameMessage[]>"]
            framePaths["framePaths: Record<number, Processor[]>"]
            pushFrames["pushFrames()"]
        end
        
        subgraph "Selection State"
            selectedProcessor["selectedProcessor?: Processor"]
            selectedFrame["selectedFrame?: FrameMessage"]
            selectedFramePath["selectedFramePath?: FrameMessage"]
            setSelectedProcessorById["setSelectedProcessorById()"]
            setSelectedFrame["setSelectedFrame()"]
            setSelectedFramePath["setSelectedFramePath()"]
        end
    end
```

Sources: [ui/src/state.store.ts:12-39]()

## State Categories

The application state is organized into five logical categories, each serving a specific purpose in the debugging workflow.

### UI Preferences State

| Property | Type | Purpose | Persistence |
|----------|------|---------|-------------|
| `theme` | `"light" \| "dark"` | Current UI theme | DOM attribute |
| `setTheme` | Function | Updates theme and DOM | N/A |

The theme state is initialized from the DOM's `data-theme` attribute and persists changes back to it for CSS styling.

### Connection State

| Property | Type | Purpose | Persistence |
|----------|------|---------|-------------|
| `wsUrl` | `string` | WebSocket server URL | localStorage |
| `connected` | `boolean` | Current connection status | Runtime only |
| `setWsUrl` | Function | Updates URL and localStorage | N/A |
| `setConnected` | Function | Updates connection status | N/A |

Connection state tracks the WebSocket URL (defaulting to `ws://localhost:9090`) and current connection status. The URL persists across browser sessions via localStorage.

### Pipeline Structure State

| Property | Type | Purpose |
|----------|------|---------|
| `processors` | `Record<string, Processor>` | Indexed processor definitions |
| `connections` | `Connection[]` | Pipeline connection graph |
| `setPipeline` | Function | Replaces entire pipeline structure |

Pipeline state represents the static structure of the Pipecat pipeline, received via `PipelineMessage` from the WebSocket server. The `setPipeline` function clears all frame data and selections when a new pipeline is loaded.

### Frame Data State

```mermaid
graph LR
    subgraph "Frame Data Organization"
        frames["frames: Record<string, FrameMessage[]>"]
        framePaths["framePaths: Record<number, Processor[]>"]
        
        frames --> |"keyed by processor.id"| framesByProcessor["FrameMessage[] per processor"]
        framePaths --> |"keyed by frame.name"| pathsByFrameName["Processor[] per frame type"]
    end
    
    subgraph "pushFrames() Updates"
        newFrames["New FrameMessage[]"] --> frameUpdate["Add to processor's frame list"]
        newFrames --> pathUpdate["Update frame path tracking"]
    end
    
    frameUpdate --> frames
    pathUpdate --> framePaths
```

Frame data state tracks all received frame messages and their path through the pipeline:
- `frames`: Groups frames by the processor ID they originated from
- `framePaths`: Tracks which processors have handled each frame type

Sources: [ui/src/state.store.ts:80-102]()

### Selection State

| Property | Type | Purpose |
|----------|------|---------|
| `selectedProcessor` | `Processor \| undefined` | Currently selected processor node |
| `selectedFrame` | `FrameMessage \| undefined` | Currently selected frame for inspection |
| `selectedFramePath` | `FrameMessage \| undefined` | Currently selected frame for path tracing |

Selection state manages user interactions with the graph visualization and frame inspector components.

Sources: [ui/src/state.store.ts:31-38](), [ui/src/state.store.ts:104-115]()

## State Update Patterns

### Pipeline Updates

When a new pipeline is received from the WebSocket server, `setPipeline` performs a complete state reset:

```mermaid
sequenceDiagram
    participant WS as WebSocket
    participant Store as useStore
    participant UI as React Components
    
    WS->>Store: PipelineMessage
    Store->>Store: "setPipeline()"
    Note over Store: Clear frames: {}
    Note over Store: Clear framePaths: {}
    Note over Store: Clear all selections
    Note over Store: Index processors by ID
    Note over Store: Set connections array
    Store->>UI: "State update triggers re-render"
```

This ensures the UI starts fresh when connecting to a different pipeline or when the pipeline structure changes.

Sources: [ui/src/state.store.ts:63-78]()

### Frame Updates

Frame messages are accumulated incrementally via `pushFrames`, which processes batches of frames efficiently:

```mermaid
graph TD
    newFramesBatch["FrameMessage[] batch"] --> frameLoop{"For each frame"}
    frameLoop --> updateFramesList["Add to frames[f.from]"]
    frameLoop --> updateFramePaths["Update framePaths[f.name]"]
    updateFramePaths --> checkDuplicate{"Processor already in path?"}
    checkDuplicate -->|No| addToPath["Add processor to path"]
    checkDuplicate -->|Yes| skipPath["Keep existing path"]
    addToPath --> nextFrame["Next frame"]
    skipPath --> nextFrame
    updateFramesList --> nextFrame
    nextFrame --> frameLoop
```

This pattern maintains frame history per processor and tracks the unique processors that have handled each frame type.

Sources: [ui/src/state.store.ts:80-102]()

## Component Integration

React components access state through selective subscriptions to avoid unnecessary re-renders:

### TopBar Component Integration

```mermaid
graph LR
    subgraph "TopBar Component"
        useTheme["useStore(s => s.theme)"]
        useConnected["useStore(s => s.connected)"]
        useWsUrl["useStore(s => s.wsUrl)"]
        useSetters["useStore(s => s.setTheme, s.setWsUrl)"]
    end
    
    subgraph "State Store"
        themeState["theme state"]
        connectionState["connection state"]
        setterFunctions["setter functions"]
    end
    
    useTheme --> themeState
    useConnected --> connectionState
    useWsUrl --> connectionState
    useSetters --> setterFunctions
    
    subgraph "User Actions"
        themeButton["Theme toggle button"]
        urlInput["WebSocket URL input"]
        connectButton["Connect/Disconnect button"]
    end
    
    themeButton --> useSetters
    urlInput --> useSetters
    connectButton --> useSetters
```

The TopBar component demonstrates selective state subscription, only re-rendering when the specific state slices it uses change.

Sources: [ui/src/components/TopBar.tsx:13-17](), [ui/src/components/TopBar.tsx:44-52]()

### State Persistence

Two types of state persistence are implemented:

| State | Storage | Mechanism |
|-------|---------|-----------|
| Theme | DOM attribute | `document.documentElement.setAttribute("data-theme", t)` |
| WebSocket URL | localStorage | `localStorage.setItem("wsUrl", u)` |

The theme persists via DOM attribute to enable CSS theme switching, while the WebSocket URL uses localStorage for cross-session persistence.

Sources: [ui/src/state.store.ts:44-53]()

## Data Flow

The complete data flow shows how external events update state and trigger UI updates:

```mermaid
sequenceDiagram
    participant Backend as WhiskerObserver
    participant WS as WebSocket
    participant Store as Zustand Store
    participant Components as React Components
    participant User as User Interactions
    
    Backend->>WS: "Pipeline structure"
    WS->>Store: "setPipeline()"
    Store->>Components: "State change notification"
    Components->>Components: "Re-render with new pipeline"
    
    Backend->>WS: "Frame messages batch"
    WS->>Store: "pushFrames()"
    Store->>Components: "State change notification"
    Components->>Components: "Update visualizations"
    
    User->>Components: "Click processor node"
    Components->>Store: "setSelectedProcessorById()"
    Store->>Components: "State change notification"
    Components->>Components: "Highlight selection"
    
    User->>Components: "Change theme"
    Components->>Store: "setTheme()"
    Store->>Store: "Update DOM attribute"
    Store->>Components: "State change notification"
    Components->>Components: "Apply new theme"
```

This architecture ensures unidirectional data flow and maintains consistency between the backend pipeline state and frontend visualization.

Sources: [ui/src/state.store.ts:41-115](), [ui/src/components/TopBar.tsx:12-68]()

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pipecat/examples/basic-pipeline.py](pipecat/examples/basic-pipeline.py)
- [pipecat/examples/switch-languages.py](pipecat/examples/switch-languages.py)

</details>



This page demonstrates practical examples of integrating Whisker into Pipecat applications for live debugging and visualization. It covers common integration patterns, debugging workflows, and real-world scenarios using the example applications provided in the repository.

For detailed API documentation of the WhiskerObserver component, see [WhiskerObserver (Python Component)](#2). For UI setup and operation details, see [Getting Started with UI](#3.1).

## Integration Pattern Overview

Whisker follows a consistent integration pattern across all Pipecat applications. The core workflow involves adding a `WhiskerObserver` instance to monitor your pipeline and including it in the `PipelineTask` observers list.

```mermaid
graph TB
    subgraph "Standard Integration Flow"
        Pipeline["Pipeline([processors])"]
        Observer["WhiskerObserver(pipeline)"]
        Task["PipelineTask(pipeline, observers=[whisker])"]
        WSServer["WebSocket Server :9090"]
    end
    
    subgraph "UI Connection"
        Browser["npm run dev :5173"]
        Connect["ws://localhost:9090"]
    end
    
    Pipeline --> Observer
    Observer --> Task
    Observer --> WSServer
    WSServer --> Connect
    Connect --> Browser
    
    style Pipeline fill:#f9f9f9
    style Observer fill:#e3f2fd
    style Task fill:#e8f5e8
```

**Integration Steps in Code**

| Step | Code Entity | Purpose |
|------|-------------|---------|
| 1 | `WhiskerObserver(pipeline)` | Creates observer instance |
| 2 | `PipelineTask(..., observers=[whisker])` | Attaches observer to pipeline task |
| 3 | `npm run dev` in UI directory | Starts visualization interface |
| 4 | Connect to `ws://localhost:9090` | Establishes real-time data connection |

Sources: [README.md:25-55](), [pipecat/examples/basic-pipeline.py:85-95]()

## Basic Conversational AI Pipeline

The most common Whisker use case involves debugging standard conversational AI pipelines with speech-to-text, language model, and text-to-speech components.

### Pipeline Architecture Visualization

```mermaid
graph LR
    subgraph "Transport Layer"
        TransportInput["transport.input()"]
        TransportOutput["transport.output()"]
    end
    
    subgraph "Core Processing Chain"
        STT["DeepgramSTTService"]
        ContextUser["context_aggregator.user()"]
        LLM["OpenAILLMService"] 
        TTS["CartesiaTTSService"]
        ContextAssistant["context_aggregator.assistant()"]
    end
    
    subgraph "Whisker Integration"
        WhiskerObs["WhiskerObserver"]
        PipeTask["PipelineTask"]
    end
    
    TransportInput --> STT
    STT --> ContextUser
    ContextUser --> LLM
    LLM --> TTS
    TTS --> TransportOutput
    TransportOutput --> ContextAssistant
    
    WhiskerObs -.-> STT
    WhiskerObs -.-> ContextUser
    WhiskerObs -.-> LLM
    WhiskerObs -.-> TTS
    WhiskerObs -.-> ContextAssistant
    
    PipeTask --> WhiskerObs
```

**Key Code Entities and Their Roles**

| Component | Class/Function | Debug Purpose |
|-----------|----------------|---------------|
| Speech Recognition | `DeepgramSTTService` | Monitor audio → text conversion |
| Context Management | `OpenAILLMContext` | Track conversation state |
| Language Model | `OpenAILLMService` | Observe reasoning and responses |
| Speech Synthesis | `CartesiaTTSService` | Monitor text → audio conversion |
| Observer | `WhiskerObserver` | Capture all frame events |

Sources: [pipecat/examples/basic-pipeline.py:73-83](), [pipecat/examples/basic-pipeline.py:85-95]()

## Advanced Pipeline with Parallel Processing

More complex applications use parallel pipelines and function calling, which create branching frame paths that are particularly valuable to visualize with Whisker.

### Language Switching Pipeline Architecture  

```mermaid
graph TB
    subgraph "Main Pipeline Flow"
        TransIn["transport.input()"]
        STTMulti["DeepgramSTTService(multi-language)"]
        ContextAgg["context_aggregator.user()"]
        LLMFunc["OpenAILLMService + Functions"]
    end
    
    subgraph "SwitchLanguage (ParallelPipeline)"
        EnglishFilter["FunctionFilter(english_filter)"]
        SpanishFilter["FunctionFilter(spanish_filter)"]
        EnglishTTS["CartesiaTTSService(British)"]
        SpanishTTS["CartesiaTTSService(Spanish)"]
        SwitchFunc["switch_language() function"]
    end
    
    subgraph "Whisker Monitoring"
        WhiskerAdvanced["WhiskerObserver"]
        TaskAdvanced["PipelineTask"]
    end
    
    TransIn --> STTMulti
    STTMulti --> ContextAgg  
    ContextAgg --> LLMFunc
    LLMFunc --> EnglishFilter
    LLMFunc --> SpanishFilter
    LLMFunc --> SwitchFunc
    
    EnglishFilter --> EnglishTTS
    SpanishFilter --> SpanishTTS
    
    SwitchFunc -.-> EnglishFilter
    SwitchFunc -.-> SpanishFilter
    
    WhiskerAdvanced -.-> STTMulti
    WhiskerAdvanced -.-> LLMFunc
    WhiskerAdvanced -.-> EnglishFilter
    WhiskerAdvanced -.-> SpanishFilter
    WhiskerAdvanced -.-> EnglishTTS
    WhiskerAdvanced -.-> SpanishTTS
    
    TaskAdvanced --> WhiskerAdvanced
```

**Advanced Debugging Features Demonstrated**

| Feature | Implementation | Whisker Benefit |
|---------|----------------|-----------------|
| Function Calls | `llm.register_function("switch_language")` | Trace function invocation frames |
| Parallel Processing | `ParallelPipeline([english_branch, spanish_branch])` | Visualize frame routing decisions |
| Dynamic Filtering | `FunctionFilter(self.english_filter)` | Monitor conditional frame processing |
| State Management | `self._current_language` | Track processor internal state changes |

Sources: [pipecat/examples/switch-languages.py:37-56](), [pipecat/examples/switch-languages.py:104-107](), [pipecat/examples/switch-languages.py:150-160]()

## Common Debugging Workflows

### Frame Path Tracing Workflow

When debugging conversational AI applications, understanding how frames flow through processors is crucial for identifying bottlenecks and processing errors.

```mermaid
sequenceDiagram
    participant User as "User Interface"
    participant Whisker as "WhiskerObserver"
    participant Pipeline as "Pipecat Pipeline" 
    participant UI as "Whisker UI"
    
    Note over Pipeline: Audio input received
    Pipeline->>Whisker: Frame processed event
    Whisker->>UI: Stream frame data via WebSocket
    UI->>UI: Highlight active processor
    
    Note over Pipeline: STT conversion complete
    Pipeline->>Whisker: TextFrame processed
    Whisker->>UI: Update frame inspector
    UI->>User: Display frame content
    
    User->>UI: Select frame for tracing
    UI->>UI: Highlight frame path through pipeline
    UI->>User: Show end-to-end frame journey
```

### Performance Bottleneck Identification

| Debug Scenario | Visual Indicators | Code Investigation Points |
|----------------|-------------------|---------------------------|
| STT Delays | `DeepgramSTTService` flashing frequency | API key validity, network latency |
| LLM Timeouts | `OpenAILLMService` extended highlighting | Model parameters, context length |
| TTS Stuttering | `CartesiaTTSService` irregular patterns | Voice model selection, audio buffering |
| Context Issues | `OpenAILLMContext` frame accumulation | Message history management |

Sources: [pipecat/examples/basic-pipeline.py:54-61](), [pipecat/examples/switch-languages.py:100-107]()

## Frame Filtering and Inspection

Whisker's frame filtering capabilities allow focused debugging of specific frame types and processor interactions.

### Common Frame Types to Monitor

| Frame Type | Source Processor | Debug Use Case |
|------------|------------------|----------------|
| `AudioRawFrame` | Transport input | Audio quality issues |
| `TranscriptionFrame` | STT services | Speech recognition accuracy |
| `LLMMessagesFrame` | Context aggregators | Conversation context tracking |
| `TTSAudioRawFrame` | TTS services | Audio synthesis monitoring |
| `FunctionCallRequestFrame` | LLM services | Function call debugging |

### Processor-Specific Debugging

Each processor type provides different debugging insights when monitored with Whisker:

**STT Service Monitoring**
- Frame timing between audio input and text output
- Transcription accuracy validation
- Language detection performance (in multi-language setups)

**LLM Service Monitoring** 
- Context window usage and management
- Function call request and response cycles
- Response generation latency

**TTS Service Monitoring**
- Text-to-speech conversion timing
- Audio quality and voice consistency
- Multi-language voice switching behavior

Sources: [pipecat/examples/switch-languages.py:100-102](), [pipecat/examples/switch-languages.py:41-49]()

## Running the Examples

Both provided examples follow the same execution pattern and Whisker integration approach:

### Setup Steps

1. **Install Dependencies**
   ```bash
   uv pip install pipecat-ai-whisker
   ```

2. **Configure Environment Variables**
   - `DEEPGRAM_API_KEY` for speech-to-text
   - `CARTESIA_API_KEY` for text-to-speech  
   - `OPENAI_API_KEY` for language model

3. **Start Pipeline with Whisker**
   ```bash
   python pipecat/examples/basic-pipeline.py
   # or
   python pipecat/examples/switch-languages.py
   ```

4. **Launch Whisker UI**
   ```bash
   cd ui && npm install && npm run dev
   ```

### Expected Debugging Experience

When running either example with Whisker, you can observe:

- **Real-time processor activation**: Watch processors flash as frames pass through them
- **Frame path visualization**: See how audio becomes text, then LLM response, then audio output
- **Parallel processing observation**: In the language switching example, observe how frames route to different TTS services based on language state
- **Function call tracing**: Monitor when and how language switching function calls modify pipeline behavior

Sources: [pipecat/examples/basic-pipeline.py:120-123](), [pipecat/examples/switch-languages.py:190-193]()

---

# Page: Basic Pipeline Example

# Basic Pipeline Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pipecat/README.md](pipecat/README.md)
- [pipecat/examples/basic-pipeline.py](pipecat/examples/basic-pipeline.py)

</details>



This page provides a step-by-step walkthrough of integrating Whisker into a basic conversational AI pipeline. It demonstrates the minimal setup required to add live debugging capabilities to a Pipecat application using the `WhiskerObserver` class.

For advanced debugging scenarios and more complex pipeline configurations, see [Advanced Features Example](#4.2). For detailed API documentation of `WhiskerObserver`, see [API Reference](#2.2).

## Prerequisites

Before integrating Whisker, ensure you have the following components available:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Python | 3.10+ | Runtime environment |
| Pipecat | Latest | AI pipeline framework |
| Node.js | 20+ | UI development server |
| API Keys | - | External services (Deepgram, OpenAI, Cartesia) |

## Step-by-Step Integration

### 1. Install Whisker Package

Install the Python package containing `WhiskerObserver`:

```bash
uv pip install pipecat-ai-whisker
```

### 2. Import WhiskerObserver

Add the import statement to your pipeline file:

```python
from pipecat_whisker import WhiskerObserver
```

*Sources: [pipecat/examples/basic-pipeline.py:25](), [pipecat/README.md:42]()*

### 3. Create Your Pipeline

Construct a standard Pipecat pipeline with the required processors. The basic pipeline typically includes:

- **Transport input/output**: User interface connection
- **STT**: Speech-to-text service (`DeepgramSTTService`) 
- **Context aggregator**: Message history management (`OpenAILLMContext`)
- **LLM**: Language model service (`OpenAILLMService`)
- **TTS**: Text-to-speech service (`CartesiaTTSService`)

### Pipeline Architecture Diagram

```mermaid
graph LR
    TransportInput["transport.input()"] --> STT["DeepgramSTTService"]
    STT --> UserAggregator["context_aggregator.user()"]
    UserAggregator --> LLM["OpenAILLMService"]
    LLM --> TTS["CartesiaTTSService"]
    TTS --> TransportOutput["transport.output()"]
    TransportOutput --> AssistantAggregator["context_aggregator.assistant()"]
    
    Pipeline["Pipeline([...])"] --> WhiskerObserver["WhiskerObserver(pipeline)"]
    WhiskerObserver --> PipelineTask["PipelineTask(pipeline, observers=[whisker])"]
```

*Sources: [pipecat/examples/basic-pipeline.py:73-83]()*

### 4. Integrate WhiskerObserver

After creating your pipeline, instantiate the `WhiskerObserver` with the pipeline object:

```python
whisker = WhiskerObserver(pipeline)
```

The `WhiskerObserver` automatically:
- Starts a WebSocket server on `localhost:9090`
- Begins monitoring frame events in the pipeline
- Serializes frame data for the UI

*Sources: [pipecat/examples/basic-pipeline.py:85](), [pipecat/README.md:46]()*

### 5. Create PipelineTask with Observer

Pass the `WhiskerObserver` instance to the `PipelineTask` constructor:

```python
task = PipelineTask(
    pipeline,
    params=PipelineParams(
        enable_metrics=True,
        enable_usage_metrics=True,
    ),
    observers=[whisker]
)
```

*Sources: [pipecat/examples/basic-pipeline.py:87-95]()*

## Component Integration Diagram

```mermaid
graph TD
    subgraph "Pipeline Creation"
        Pipeline["Pipeline([processors])"] 
        STTService["DeepgramSTTService"]
        LLMService["OpenAILLMService"] 
        TTSService["CartesiaTTSService"]
        ContextAggregator["OpenAILLMContext"]
    end
    
    subgraph "Whisker Integration"
        WhiskerObserver["WhiskerObserver(pipeline)"]
        WebSocketServer["WebSocket Server :9090"]
        FrameSerializer["Frame Serialization"]
    end
    
    subgraph "Task Execution"
        PipelineTask["PipelineTask(pipeline, observers=[whisker])"]
        PipelineRunner["PipelineRunner()"]
    end
    
    Pipeline --> WhiskerObserver
    WhiskerObserver --> WebSocketServer
    WhiskerObserver --> FrameSerializer
    
    Pipeline --> PipelineTask
    WhiskerObserver --> PipelineTask
    PipelineTask --> PipelineRunner
    
    STTService --> Pipeline
    LLMService --> Pipeline
    TTSService --> Pipeline
    ContextAggregator --> Pipeline
```

*Sources: [pipecat/examples/basic-pipeline.py:54-95]()*

## Key Components Table

| Component | Class/Function | Purpose | Configuration |
|-----------|---------------|---------|---------------|
| Observer | `WhiskerObserver` | Pipeline monitoring and data collection | Automatic WebSocket server on port 9090 |
| Pipeline | `Pipeline` | Frame processor orchestration | List of processors in execution order |
| Task | `PipelineTask` | Pipeline execution management | Accepts `observers` parameter |
| STT | `DeepgramSTTService` | Speech recognition | Requires `DEEPGRAM_API_KEY` |
| LLM | `OpenAILLMService` | Language model inference | Requires `OPENAI_API_KEY` |
| TTS | `CartesiaTTSService` | Speech synthesis | Requires `CARTESIA_API_KEY` |

*Sources: [pipecat/examples/basic-pipeline.py:54-94]()*

## Running the Example

### 1. Start Your Pipeline Application

Execute your Python script containing the integrated pipeline:

```bash
python basic-pipeline.py
```

The application will start the WebSocket server at `ws://localhost:9090` automatically.

### 2. Launch Whisker UI

In a separate terminal, start the Whisker development server:

```bash
cd ui
npm install
npm run dev
```

Navigate to `http://localhost:5173` to access the debugging interface.

### 3. Connect and Debug

The UI automatically attempts to connect to the WebSocket server. Once connected, you can:

- View the live pipeline graph
- Watch processors flash as frames pass through
- Select processors to inspect frames
- Filter and trace frame paths

*Sources: [pipecat/README.md:57-73]()*

## WebSocket Communication Flow

```mermaid
sequenceDiagram
    participant App as "Python Application"
    participant Observer as "WhiskerObserver"
    participant WSServer as "WebSocket Server :9090"
    participant UI as "Whisker UI :5173"
    
    App->>Observer: "Pipeline frame events"
    Observer->>Observer: "Serialize frame data"
    Observer->>WSServer: "Queue serialized data"
    
    UI->>WSServer: "Connect ws://localhost:9090"
    WSServer->>UI: "Stream pipeline structure"
    WSServer->>UI: "Stream frame events"
    
    Note over UI: "Real-time visualization updates"
```

*Sources: [pipecat/README.md:51-55]()*

---

# Page: Advanced Features Example

# Advanced Features Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pipecat/examples/switch-languages.py](pipecat/examples/switch-languages.py)
- [pipecat/src/pipecat_whisker/observer.py](pipecat/src/pipecat_whisker/observer.py)

</details>



This document demonstrates advanced debugging scenarios using Whisker's capabilities on a complex multi-language pipeline. It showcases debugging techniques for parallel pipelines, dynamic routing, function calling, and complex frame filtering patterns.

For basic integration steps, see [Basic Pipeline Example](#4.1). For detailed WhiskerObserver API documentation, see [API Reference](#2.2).

## Overview of the Language Switching Pipeline

The switch-languages example demonstrates a sophisticated conversational AI system that can dynamically switch between English and Spanish using parallel TTS services and function-based routing. This example showcases several advanced Pipecat patterns that benefit from visual debugging.

**Pipeline Architecture**

```mermaid
graph TD
    subgraph "Main Pipeline"
        Input["transport.input()"] --> STT["DeepgramSTTService"]
        STT --> UserCtx["context_aggregator.user()"]
        UserCtx --> LLM["OpenAILLMService"]
        LLM --> TTS["SwitchLanguage(ParallelPipeline)"]
        TTS --> Output["transport.output()"]
        Output --> AssistantCtx["context_aggregator.assistant()"]
    end
    
    subgraph "SwitchLanguage ParallelPipeline"
        TTS --> EnglishBranch["English Branch"]
        TTS --> SpanishBranch["Spanish Branch"]
        
        EnglishBranch --> EnglishFilter["FunctionFilter(english_filter)"]
        EnglishFilter --> EnglishTTS["CartesiaTTSService(British Lady)"]
        
        SpanishBranch --> SpanishFilter["FunctionFilter(spanish_filter)"]
        SpanishFilter --> SpanishTTS["CartesiaTTSService(Spanish Lady)"]
    end
    
    subgraph "Function Calling"
        LLM --> SwitchFunc["switch_language function"]
        SwitchFunc --> LangState["Update _current_language"]
    end
    
    subgraph "WhiskerObserver"
        Observer["WhiskerObserver"] --> WSServer["WebSocket Server :9090"]
        Observer --> FrameCapture["Frame Event Capture"]
        Observer --> PipelineStruct["Pipeline Structure"]
    end
    
    TTS -.-> Observer
    LLM -.-> Observer
    EnglishFilter -.-> Observer
    SpanishFilter -.-> Observer
```

Sources: [pipecat/examples/switch-languages.py:37-56](), [pipecat/examples/switch-languages.py:138-148](), [pipecat/examples/switch-languages.py:150-160]()

## Advanced Pipeline Components

### ParallelPipeline with Dynamic Routing

The `SwitchLanguage` class extends `ParallelPipeline` to create two parallel processing branches that are dynamically enabled based on the current language state. This creates complex frame routing patterns that are difficult to debug without visualization.

**Key Components:**

| Component | Type | Purpose | File Reference |
|-----------|------|---------|----------------|
| `SwitchLanguage` | `ParallelPipeline` | Routes frames to language-specific TTS | [pipecat/examples/switch-languages.py:37-56]() |
| `english_filter` | `FunctionFilter` | Filters frames for English processing | [pipecat/examples/switch-languages.py:68-69]() |
| `spanish_filter` | `FunctionFilter` | Filters frames for Spanish processing | [pipecat/examples/switch-languages.py:71-72]() |
| `switch_language` | Function | Changes language state via LLM function call | [pipecat/examples/switch-languages.py:62-66]() |

**Frame Filtering Logic**

```mermaid
flowchart TD
    Frame["Incoming Frame"] --> SwitchLang["SwitchLanguage.process_frame()"]
    SwitchLang --> EnglishBranch["English Branch"]
    SwitchLang --> SpanishBranch["Spanish Branch"]
    
    EnglishBranch --> EngFilter["english_filter(frame)"]
    SpanishBranch --> SpanFilter["spanish_filter(frame)"]
    
    EngFilter --> EngCheck{"current_language == 'English'?"}
    SpanFilter --> SpanCheck{"current_language == 'Spanish'?"}
    
    EngCheck -->|true| EngTTS["CartesiaTTSService(British)"]
    EngCheck -->|false| EngDrop["Drop Frame"]
    
    SpanCheck -->|true| SpanTTS["CartesiaTTSService(Spanish)"]
    SpanCheck -->|false| SpanDrop["Drop Frame"]
    
    EngTTS --> Output["Frame Output"]
    SpanTTS --> Output
```

Sources: [pipecat/examples/switch-languages.py:37-72]()

### WhiskerObserver Integration

The example demonstrates proper integration of `WhiskerObserver` with complex pipelines. The observer captures all frame events across parallel branches and function calls.

**Observer Configuration:**

```mermaid
graph LR
    Pipeline["Pipeline"] --> WhiskerObs["WhiskerObserver(pipeline)"]
    WhiskerObs --> Task["PipelineTask(observers=[whisker])"]
    
    WhiskerObs --> Host["host: localhost"]
    WhiskerObs --> Port["port: 9090"]
    WhiskerObs --> ExcludeFrames["exclude_frames: (InputAudioRawFrame, BotSpeakingFrame)"]
    
    Task --> Runner["PipelineRunner"]
```

Sources: [pipecat/examples/switch-languages.py:150](), [pipecat/examples/switch-languages.py:152-160]()

## Debugging Complex Frame Routing

### Visualizing Parallel Pipeline Execution

When debugging the language switching pipeline, Whisker reveals several advanced patterns:

1. **Parallel Branch Visualization**: The UI shows both English and Spanish branches simultaneously
2. **Dynamic Filter Behavior**: Frame filtering decisions are visible in real-time
3. **Function Call Integration**: LLM function calls that change pipeline behavior are captured
4. **State-Dependent Routing**: Changes in `_current_language` affect which branch processes frames

**Frame Event Types Captured:**

| Event Type | Source | Description |
|------------|---------|-------------|
| `process` | `FunctionFilter` | Filter decision (pass/drop) |
| `process` | `CartesiaTTSService` | TTS processing when filter passes |
| `push` | `OpenAILLMService` | Function call frames |
| `process` | `SwitchLanguage` | Parallel pipeline routing |

### Advanced WebSocket Message Structure

The `WhiskerObserver` sends detailed frame information that includes function call parameters and filter results:

**Function Call Frame Structure:**
```json
{
  "type": "frame",
  "id": 123,
  "name": "OpenAILLMContextFrame", 
  "from": "OpenAILLMService",
  "event": "push",
  "direction": "downstream",
  "timestamp": 1734567890123,
  "payload": {
    "tool_calls": [
      {
        "function": {
          "name": "switch_language",
          "arguments": "{\"language\": \"Spanish\"}"
        }
      }
    ]
  }
}
```

**Filter Decision Frame Structure:**
```json
{
  "type": "frame", 
  "id": 124,
  "name": "TextFrame",
  "from": "FunctionFilter",
  "event": "process",
  "direction": "downstream", 
  "timestamp": 1734567890124,
  "payload": {
    "text": "¡Hola! ¿Cómo estás?"
  }
}
```

Sources: [pipecat/src/pipecat_whisker/observer.py:292-314](), [pipecat/src/pipecat_whisker/observer.py:315-336]()

## Visualizing Dynamic Behavior Changes

### Language Switch Flow Visualization

The most powerful aspect of using Whisker with this example is seeing the dynamic language switching behavior in real-time:

**Language Switch Sequence**

```mermaid
sequenceDiagram
    participant User
    participant STT as "DeepgramSTTService"
    participant LLM as "OpenAILLMService" 
    participant Switch as "SwitchLanguage"
    participant EngFilter as "english_filter"
    participant SpanFilter as "spanish_filter"
    participant UI as "Whisker UI"

    User->>STT: "Switch to Spanish"
    STT->>LLM: TextFrame("Switch to Spanish")
    Note over LLM: Processes function call
    LLM->>Switch: FunctionCallResultFrame
    Note over Switch: Updates _current_language = "Spanish"
    LLM->>Switch: TextFrame("¡Hola!")
    
    Switch->>EngFilter: TextFrame("¡Hola!")
    Switch->>SpanFilter: TextFrame("¡Hola!")
    
    Note over EngFilter: current_language != "English"
    EngFilter->>UI: Frame dropped (visualized)
    
    Note over SpanFilter: current_language == "Spanish" 
    SpanFilter->>UI: Frame passed (visualized)
    SpanFilter->>STT: AudioFrame (Spanish TTS)
```

Sources: [pipecat/examples/switch-languages.py:62-72]()

### Real-Time State Monitoring

Whisker's frame inspector shows the internal state changes that drive the dynamic routing:

1. **Before Language Switch**: English filter passes frames, Spanish filter drops them
2. **Function Call Event**: `switch_language` function execution visible
3. **After Language Switch**: Spanish filter passes frames, English filter drops them
4. **Frame Path Changes**: Same input text routes to different TTS services

**Pipeline State Visualization:**

```mermaid
stateDiagram-v2
    [*] --> English_Active
    
    state English_Active {
        [*] --> English_Processing
        English_Processing --> English_TTS: frame passes english_filter
        Spanish_Processing --> Spanish_Drop: frame fails spanish_filter
    }
    
    English_Active --> Spanish_Active: switch_language("Spanish")
    
    state Spanish_Active {
        [*] --> Spanish_Processing  
        Spanish_Processing --> Spanish_TTS: frame passes spanish_filter
        English_Processing --> English_Drop: frame fails english_filter
    }
    
    Spanish_Active --> English_Active: switch_language("English")
```

Sources: [pipecat/examples/switch-languages.py:58-72]()

## Advanced Debugging Techniques

### Frame Path Tracing

With the parallel pipeline structure, frame path tracing becomes particularly valuable. Users can:

1. Select a text frame in the inspector
2. See which branch(es) it traveled through  
3. Identify why it was filtered out of one branch
4. Trace the complete path from STT through to audio output

### Performance Analysis

The language switching example demonstrates performance characteristics of parallel pipelines:

- **Frame Duplication**: Each frame is sent to both branches initially
- **Filter Efficiency**: Most frames are dropped by one filter
- **TTS Load Distribution**: Only one TTS service active per frame
- **Memory Usage**: Parallel branches increase frame processing overhead

Sources: [pipecat/src/pipecat_whisker/observer.py:129-146](), [pipecat/src/pipecat_whisker/observer.py:183-231]()

---

# Page: Development & Contributing

# Development & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/format.yaml](.github/workflows/format.yaml)

</details>



This document provides guidance for developers who want to contribute to Whisker or understand its development workflow. It covers the repository structure, development setup, build processes, code quality standards, and contribution guidelines.

For specific build and testing instructions, see [Building & Testing](#5.1). For contribution procedures and standards, see [Contributing Guidelines](#5.2). For release management information, see [Release Process](#5.3).

## Repository Structure

Whisker is organized as a monorepo containing two primary components:

| Component | Directory | Technology Stack | Purpose |
|-----------|-----------|------------------|---------|
| WhiskerObserver | `pipecat/` | Python 3.10+, uv | Pipeline observation and WebSocket server |
| Whisker UI | `ui/` | React, TypeScript, Vite | Frontend visualization interface |

### Development Workflow Overview

```mermaid
flowchart TD
    Developer["Developer"] --> Fork["Fork Repository"]
    Fork --> Clone["git clone whisker"]
    Clone --> Setup["Development Setup"]
    
    subgraph "Setup Process"
        PythonSetup["Python Setup<br/>uv sync --group dev"] 
        UISetup["UI Setup<br/>npm install"]
    end
    
    Setup --> PythonSetup
    Setup --> UISetup
    
    PythonSetup --> Develop["Code Development"]
    UISetup --> Develop
    
    subgraph "Development Loop"
        Code["Write Code"] --> Format["Format & Lint<br/>ruff format/check<br/>prettier --check"]
        Format --> Test["Test Changes"]
        Test --> Build["Build Project<br/>uv build"]
        Build --> Code
    end
    
    Develop --> Code
    
    Build --> PR["Create Pull Request"]
    PR --> CI["CI/CD Pipeline<br/>GitHub Actions"]
    
    subgraph "CI Checks"
        BuildCheck["build.yaml<br/>uv build & install"]
        FormatCheck["format.yaml<br/>ruff & prettier"]
    end
    
    CI --> BuildCheck
    CI --> FormatCheck
    
    BuildCheck --> Review["Code Review"]
    FormatCheck --> Review
    Review --> Merge["Merge to main"]
```

**Sources:** [.github/workflows/build.yaml:1-43](), [.github/workflows/format.yaml:1-68]()

## Build System Architecture

The project uses modern tooling for both Python and TypeScript components:

```mermaid
graph TB
    subgraph "Python Build System"
        uv["uv<br/>Package Manager"] --> sync["uv sync --group dev<br/>Install dependencies"]
        sync --> build["uv build<br/>Create wheel/sdist"]
        build --> install["uv pip install --editable .<br/>Development install"]
        
        sync --> ruff_format["uv run ruff format<br/>Code formatting"]
        sync --> ruff_check["uv run ruff check<br/>Linting"]
    end
    
    subgraph "TypeScript Build System"
        npm["npm<br/>Package Manager"] --> npm_install["npm install<br/>Install dependencies"]
        npm_install --> vite_dev["npm run dev<br/>Development server"]
        npm_install --> vite_build["npm run build<br/>Production build"]
        
        npm_install --> prettier["npx prettier --check<br/>src/**/*.{css,ts,tsx}"]
    end
    
    subgraph "CI/CD Integration"
        gh_actions["GitHub Actions"] --> build_workflow["build.yaml<br/>Build & Install"]
        gh_actions --> format_workflow["format.yaml<br/>Quality Checks"]
        
        build_workflow --> uv
        format_workflow --> uv
        format_workflow --> npm
    end
    
    subgraph "Output Artifacts"
        python_wheel["Python Wheel<br/>pipecat-ai-whisker"]
        ui_bundle["UI Bundle<br/>Static Assets"]
    end
    
    build --> python_wheel
    vite_build --> ui_bundle
```

**Sources:** [.github/workflows/build.yaml:24-42](), [.github/workflows/format.yaml:34-67]()

## Development Environment Setup

### Prerequisites

- **Python**: Version 3.10 or higher
- **Node.js**: Version 20
- **uv**: Latest version for Python package management
- **Git**: For version control

### Python Component Setup

The Python component uses `uv` for dependency management and is located in the `pipecat/` directory:

```bash
# Install uv package manager
# Navigate to Python component
cd pipecat/

# Install development dependencies
uv sync --group dev

# Install project in editable mode
uv pip install --editable .
```

### UI Component Setup

The UI component uses npm and is located in the `ui/` directory:

```bash
# Navigate to UI component
cd ui/

# Install dependencies
npm install

# Start development server
npm run dev
```

**Sources:** [.github/workflows/build.yaml:32-42](), [.github/workflows/format.yaml:60-62]()

## Code Quality Standards

### Python Code Standards

The project enforces Python code quality using `ruff` for both formatting and linting:

| Tool | Command | Purpose |
|------|---------|---------|
| `ruff format` | `uv run ruff format --diff` | Code formatting |
| `ruff check` | `uv run ruff check` | Linting (all rules) |

### TypeScript Code Standards

TypeScript code uses `prettier` for formatting:

| Tool | Command | Purpose |
|------|---------|---------|
| `prettier` | `npx prettier --check "src/**/*.{css,ts,tsx}"` | Code formatting |

**Sources:** [.github/workflows/format.yaml:38-46](), [.github/workflows/format.yaml:64-67]()

## Continuous Integration Pipeline

The CI/CD system uses GitHub Actions with two primary workflows:

### Build Workflow (`build.yaml`)

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant GH as "GitHub Actions"
    participant UV as "uv Package Manager"
    participant Python as "Python 3.10"
    
    Dev->>GH: "Push to main/PR"
    GH->>GH: "Trigger build workflow"
    GH->>UV: "Install uv latest"
    GH->>Python: "uv python install 3.10"
    GH->>UV: "uv sync --group dev"
    Note over UV: "Working directory: pipecat/"
    GH->>UV: "uv build"
    GH->>UV: "uv pip install --editable ."
    GH->>Dev: "Build status"
```

### Format Workflow (`format.yaml`)

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant GH as "GitHub Actions"
    participant Ruff as "ruff (Python)"
    participant Prettier as "prettier (TypeScript)"
    
    Dev->>GH: "Push to main/PR"
    
    par Python Quality Checks
        GH->>Ruff: "ruff format --diff"
        GH->>Ruff: "ruff check"
        Ruff->>GH: "Format/lint results"
    and TypeScript Quality Checks
        GH->>Prettier: "prettier --check src/**/*.{css,ts,tsx}"
        Prettier->>GH: "Format results"
    end
    
    GH->>Dev: "Quality check status"
```

**Sources:** [.github/workflows/build.yaml:17-43](), [.github/workflows/format.yaml:17-68]()

## Workflow Triggers and Concurrency

### Trigger Configuration

Both workflows are triggered by:
- **Manual dispatch**: `workflow_dispatch`
- **Push to main**: Direct pushes to the main branch
- **Pull requests**: All pull requests to any branch

### Concurrency Management

The project uses concurrency groups to prevent resource conflicts:

```yaml
concurrency:
  group: build-${{ github.event.pull_request.number || github.ref }}
  cancel-in-progress: true
```

This ensures that only one build runs per PR or branch at a time, canceling previous runs when new commits are pushed.

**Sources:** [.github/workflows/build.yaml:13-15](), [.github/workflows/format.yaml:14-16]()

## Development Best Practices

### Code Organization

- **Python code**: Place observer logic and WebSocket server code in `pipecat/`
- **TypeScript code**: Place React components and UI logic in `ui/src/`
- **Configuration**: Keep build and CI configuration in appropriate root-level files

### Testing Strategy

- Run format checks before committing: `uv run ruff format && uv run ruff check`
- Test UI changes: `npm run dev` for local development server
- Verify build process: `uv build` in `pipecat/` directory

### Pull Request Process

Use the provided pull request template to describe changes and reference related issues.

**Sources:** [.github/PULL_REQUEST_TEMPLATE.md:1](), [.github/workflows/format.yaml:38-67]()

---

# Page: Building & Testing

# Building & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/format.yaml](.github/workflows/format.yaml)
- [pipecat/pyproject.toml](pipecat/pyproject.toml)

</details>



This page covers how to build and test both components of Whisker: the Python observer package (`pipecat-ai-whisker`) and the React UI application. It includes development environment setup, build processes, testing procedures, and the automated CI/CD pipeline.

For information about contributing code changes, see [Contributing Guidelines](#5.2). For details about the release process, see [Release Process](#5.3).

## Development Environment Setup

Whisker consists of two separate components that require different development environments:

### Python Component Requirements

The Python observer component uses modern Python tooling:

| Tool | Purpose | Version |
|------|---------|---------|
| `uv` | Package management and virtual environments | Latest |
| Python | Runtime | ≥3.10 |
| `ruff` | Code formatting and linting | ~0.12.1 |
| `setuptools` | Build system | ≥64 |

### UI Component Requirements 

The React UI uses standard Node.js tooling:

| Tool | Purpose | Version |
|------|---------|---------|
| Node.js | JavaScript runtime | 20 |
| npm | Package management | Bundled with Node.js |
| Vite | Development server and bundler | Latest |
| Prettier | Code formatting | Latest |

**Development Environment Flow**

```mermaid
graph TD
    subgraph "Python Development"
        UV["uv"] --> PythonEnv["Python 3.10+ Environment"]
        PythonEnv --> DevDeps["Development Dependencies"]
        DevDeps --> Ruff["ruff (format/lint)"]
        DevDeps --> Build["setuptools (build)"]
    end
    
    subgraph "UI Development"  
        NodeJS["Node.js 20"] --> NPM["npm"]
        NPM --> UIDeps["UI Dependencies"]
        UIDeps --> Vite["Vite (dev server)"]
        UIDeps --> Prettier["Prettier (format)"]
    end
    
    subgraph "Shared"
        Git["Git Repository"] --> PythonEnv
        Git --> NodeJS
    end
```

Sources: [.github/workflows/build.yaml:24-42](), [.github/workflows/format.yaml:26-46](), [pipecat/pyproject.toml:32-42]()

## Building the Python Package

The Python package is located in the `pipecat/` directory and uses `uv` for dependency management and `setuptools` for building.

### Local Development Build

1. **Install uv**: Follow installation instructions from [astral-sh/uv](https://github.com/astral-sh/uv)

2. **Set up development environment**:
   ```bash
   cd pipecat
   uv python install 3.10
   uv sync --group dev
   ```

3. **Build the package**:
   ```bash
   uv build
   ```

4. **Install in editable mode** for development:
   ```bash
   uv pip install --editable .
   ```

### Package Configuration

The package configuration is defined in `pyproject.toml`:

- **Name**: `pipecat-ai-whisker`
- **Build System**: `setuptools` with dynamic versioning via `setuptools_scm`
- **Dependencies**: `pipecat-ai`, `websockets`, `loguru`
- **Python Version**: ≥3.10

**Python Build Process**

```mermaid
flowchart LR
    subgraph "Source"
        PySource["src/pipecat_whisker/"] --> PyConfig["pyproject.toml"]
    end
    
    subgraph "Build Process"
        PyConfig --> SetupToolsSCM["setuptools_scm<br/>(version from git)"]
        SetupToolsSCM --> SetupTools["setuptools<br/>(build wheel/sdist)"]
        PySource --> SetupTools
    end
    
    subgraph "Outputs"
        SetupTools --> Wheel["dist/*.whl"]
        SetupTools --> SourceDist["dist/*.tar.gz"]
    end
```

Sources: [pipecat/pyproject.toml:1-53](), [.github/workflows/build.yaml:32-42]()

## Building the UI

The React UI is located in the `ui/` directory and uses Vite for development and building.

### Local Development Server

1. **Install Node.js 20** from [nodejs.org](https://nodejs.org/)

2. **Install dependencies**:
   ```bash
   cd ui
   npm install
   ```

3. **Start development server**:
   ```bash
   npm run dev
   ```
   This starts the Vite dev server, typically on `http://localhost:5173`

### Production Build

```bash
cd ui
npm run build
```

The build output is generated in `ui/dist/` and contains static files ready for deployment.

**UI Build Process**

```mermaid
flowchart LR
    subgraph "Source"
        TSSource["src/**/*.{ts,tsx}"] --> ViteConfig["vite.config.ts"]
        CSSSource["src/**/*.css"] --> ViteConfig
        HTMLTemplate["index.html"] --> ViteConfig
    end
    
    subgraph "Build Process"
        ViteConfig --> TypeScript["TypeScript Compiler"]
        ViteConfig --> ViteBundle["Vite Bundler"]
        TypeScript --> ViteBundle
    end
    
    subgraph "Output"
        ViteBundle --> StaticFiles["dist/<br/>Static HTML/CSS/JS"]
    end
```

Sources: [.github/workflows/format.yaml:55-67]()

## Code Quality and Testing

### Python Code Quality

The Python component uses `ruff` for both formatting and linting:

**Formatting**:
```bash
cd pipecat
uv run ruff format .
```

**Linting**:
```bash
cd pipecat  
uv run ruff check .
```

**Ruff Configuration** in `pyproject.toml`:
- Line length: 100 characters
- Docstring convention: Google style
- Enabled rule groups: Docstring rules (D), Import rules (I)

### UI Code Quality

The UI uses Prettier for code formatting:

```bash
cd ui
npx prettier --check "src/**/*.{css,ts,tsx}"
```

To automatically fix formatting issues:
```bash
cd ui
npx prettier --write "src/**/*.{css,ts,tsx}"
```

**Quality Check Integration**

```mermaid
graph TD
    subgraph "Python Quality"
        RuffFormat["ruff format<br/>(code formatting)"] --> RuffCheck["ruff check<br/>(linting rules)"]
    end
    
    subgraph "UI Quality"  
        PrettierCheck["prettier --check<br/>(formatting)"] --> TypeCheck["TypeScript<br/>(type checking)"]
    end
    
    subgraph "CI Integration"
        RuffCheck --> CI["GitHub Actions"]
        TypeCheck --> CI
        CI --> PreCommit["Pre-commit Hooks"]
    end
```

Sources: [pipecat/pyproject.toml:55-76](), [.github/workflows/format.yaml:38-67]()

## CI/CD Pipeline

The project uses GitHub Actions for automated building and quality checks.

### Build Workflow

**Trigger**: Push to `main`, pull requests, manual dispatch

**Steps**:
1. Install `uv` and Python 3.10
2. Sync development dependencies
3. Build package with `uv build`
4. Install package in editable mode
5. Verify installation

### Format Workflow  

**Python Quality Checks**:
- Runs `ruff format --diff` to check formatting
- Runs `ruff check` for linting violations
- Triggers on pushes and PRs (excluding `ui/**` paths)

**TypeScript Quality Checks**:
- Installs Node.js 20 and npm dependencies  
- Runs `prettier --check` on TypeScript and CSS files
- Triggers on pushes and PRs

**CI/CD Architecture**

```mermaid
graph TB
    subgraph "Triggers"
        Push["Push to main"] --> BuildWF["build.yaml"]
        PR["Pull Request"] --> BuildWF
        Push --> FormatWF["format.yaml"]  
        PR --> FormatWF
    end
    
    subgraph "Build Workflow"
        BuildWF --> UVSetup["Setup uv + Python 3.10"]
        UVSetup --> SyncDeps["uv sync --group dev"]
        SyncDeps --> BuildPkg["uv build"]
        BuildPkg --> InstallPkg["uv pip install --editable ."]
    end
    
    subgraph "Format Workflow"
        FormatWF --> PythonJob["Python Quality Job"]
        FormatWF --> UIJob["UI Quality Job"]
        
        PythonJob --> RuffFmt["ruff format --diff"]
        RuffFmt --> RuffChk["ruff check"]
        
        UIJob --> NodeSetup["Setup Node.js 20"]  
        NodeSetup --> NPMInstall["npm install"]
        NPMInstall --> PrettierChk["prettier --check"]
    end
```

Sources: [.github/workflows/build.yaml:1-43](), [.github/workflows/format.yaml:1-68]()

## Development Workflow Summary

| Task | Python Component | UI Component |
|------|------------------|--------------|
| **Setup** | `uv sync --group dev` | `npm install` |
| **Dev Mode** | `uv pip install --editable .` | `npm run dev` |
| **Format** | `uv run ruff format .` | `npx prettier --write` |
| **Lint** | `uv run ruff check .` | Built into Prettier |  
| **Build** | `uv build` | `npm run build` |
| **Location** | `pipecat/` directory | `ui/` directory |

The development environment supports both components independently, allowing developers to work on the Python observer, React UI, or both simultaneously. The CI/CD pipeline ensures code quality and successful builds for both components on every change.

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/1-bug_report.yml](.github/ISSUE_TEMPLATE/1-bug_report.yml)
- [.github/ISSUE_TEMPLATE/2-question.yml](.github/ISSUE_TEMPLATE/2-question.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)

</details>



This document provides guidelines for contributing to the Whisker project, including bug reporting, feature requests, pull request submission, and community standards. It covers the processes and expectations for both the Python backend (`WhiskerObserver`) and React frontend components.

For information about building and testing the codebase locally, see [Building & Testing](#5.1). For details about the release process, see [Release Process](#5.3).

## Issue Reporting

### Bug Reports

Use the structured bug report template to ensure all necessary information is provided for effective debugging.

**Required Environment Information:**
- Whisker version (e.g., `0.0.1`)
- Pipecat version (e.g., `0.0.81`)
- Python version (e.g., `3.12.8`)
- Operating System (e.g., `Ubuntu 24.04`, `Windows 11`, `macOS 12.5`)
- Browser version (e.g., `Chrome 139.0.7258.127`)

**Bug Report Structure:**
1. **Issue Description**: Clear, concise description of the problem
2. **Reproduction Steps**: Numbered list of steps to reproduce the issue
3. **Expected Behavior**: What should happen
4. **Actual Behavior**: What actually happens
5. **Logs**: Relevant error messages or console output (optional)

### Questions and Help Requests

Use the question template for:
- Usage questions about `WhiskerObserver` integration
- UI connectivity or visualization issues
- General guidance on debugging Pipecat pipelines

Sources: [.github/ISSUE_TEMPLATE/1-bug_report.yml:1-106](), [.github/ISSUE_TEMPLATE/2-question.yml:1-86]()

## Pull Request Process

### PR Submission Workflow

```mermaid
flowchart TD
    Fork["Fork Repository"] --> Clone["Clone Fork Locally"]
    Clone --> Branch["Create Feature Branch"]
    Branch --> Develop["Make Changes"]
    Develop --> Test["Run Tests & Linting"]
    Test --> Commit["Commit with Clear Messages"]
    Commit --> Push["Push to Fork"]
    Push --> PR["Open Pull Request"]
    PR --> Review["Code Review Process"]
    Review --> Merge["Merge to Main"]
    
    Test --> |Tests Fail| Develop
    Review --> |Changes Requested| Develop
```

**Pull Request Requirements:**
- **Description**: Clear explanation of changes and their purpose
- **Issue Reference**: Link to related GitHub issue if applicable
- **Testing**: Evidence that changes have been tested locally
- **Documentation**: Update relevant documentation if needed

### Code Review Standards

**Python Component (`WhiskerObserver`):**
- Follow existing code patterns in the codebase
- Ensure WebSocket server functionality remains stable
- Maintain backward compatibility with Pipecat integration
- Add appropriate error handling for frame processing

**React Frontend:**
- Maintain TypeScript strict mode compliance
- Follow existing component structure and state management patterns
- Ensure WebSocket client connectivity remains robust
- Test UI changes across different browser environments

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-1]()

## Development Workflow

### Contribution Types and Code Areas

```mermaid
graph TB
    subgraph "Python Backend Contributions"
        WO["WhiskerObserver Class<br/>- Frame event handling<br/>- WebSocket server<br/>- Serialization logic"]
        Setup["Package Setup<br/>- pyproject.toml<br/>- Dependencies<br/>- CLI interface"]
        Tests["Python Tests<br/>- Unit tests<br/>- Integration tests<br/>- WebSocket tests"]
    end
    
    subgraph "React Frontend Contributions"
        UI["UI Components<br/>- TopBar<br/>- FrameInspector<br/>- Graph visualization"]
        State["State Management<br/>- Zustand stores<br/>- WebSocket client<br/>- Data processing"]
        Styling["Styling & UX<br/>- CSS modules<br/>- Theme system<br/>- Responsive design"]
    end
    
    subgraph "Documentation & Infrastructure"
        Docs["Documentation<br/>- API docs<br/>- Usage examples<br/>- Wiki content"]
        CI["CI/CD Pipeline<br/>- GitHub Actions<br/>- PyPI publishing<br/>- Quality checks"]
        Templates["Issue Templates<br/>- Bug reports<br/>- Questions<br/>- Feature requests"]
    end
    
    WO --> Tests
    Setup --> Tests
    UI --> State
    State --> Styling
    Docs --> CI
    CI --> Templates
```

### Branch Naming Conventions

- **Features**: `feature/descriptor-name`
- **Bug Fixes**: `fix/issue-description`
- **Documentation**: `docs/section-name`
- **Refactoring**: `refactor/component-name`

### Commit Message Format

Follow conventional commit format:
- `feat:` new features
- `fix:` bug fixes
- `docs:` documentation changes
- `refactor:` code refactoring
- `test:` adding or updating tests

Sources: Based on standard development practices and GitHub workflow patterns

## Code Standards

### Python Standards

**Code Quality Tools:**
- **Formatter**: `ruff` for code formatting
- **Linter**: `ruff` for code quality checks
- **Type Checking**: `mypy` for static type analysis
- **Testing**: `pytest` for unit and integration tests

**Key Standards:**
- Use type hints for all public methods
- Follow existing patterns in `WhiskerObserver` class
- Maintain compatibility with Pipecat observer interface
- Handle WebSocket connections gracefully

### TypeScript/React Standards

**Code Quality Tools:**
- **Formatter**: `prettier` for consistent formatting
- **Type Checking**: TypeScript strict mode
- **Linting**: ESLint configuration
- **Build System**: Vite for development and building

**Key Standards:**
- Use strict TypeScript configuration
- Follow existing Zustand store patterns
- Maintain consistent component structure
- Ensure WebSocket client error handling

### Component Interaction Standards

```mermaid
sequenceDiagram
    participant Contributor as "Contributor"
    participant Fork as "Fork Repository"
    participant Tests as "Local Testing"
    participant PR as "Pull Request"
    participant Review as "Code Review"
    participant CI as "CI Pipeline"
    participant Main as "Main Branch"
    
    Contributor->>Fork: "1. Fork & clone"
    Contributor->>Tests: "2. Run local tests"
    Tests->>Tests: "ruff check/format (Python)"
    Tests->>Tests: "prettier/eslint (TypeScript)"
    Tests->>Tests: "pytest (Python tests)"
    Tests->>Tests: "npm test (Frontend tests)"
    
    Contributor->>PR: "3. Submit PR"
    PR->>Review: "4. Request review"
    Review->>CI: "5. Trigger CI checks"
    CI->>CI: "Run quality checks"
    CI->>CI: "Build verification"
    
    Review->>Main: "6. Merge approved PR"
```

Sources: Development workflow patterns and tool configurations typical for Python/React projects

## Community Guidelines

### Communication Standards

- **Be Respectful**: Maintain professional and inclusive communication
- **Be Specific**: Provide detailed information in issues and PRs
- **Be Patient**: Allow time for maintainer response and review cycles
- **Be Collaborative**: Work together to find solutions and improvements

### Response Expectations

**Issue Response Times:**
- **Bug Reports**: Acknowledgment within 3 business days
- **Questions**: Response within 5 business days
- **Feature Requests**: Initial review within 1 week

**Pull Request Review:**
- **Small Changes**: Review within 3 business days
- **Large Changes**: Review within 1 week
- **Breaking Changes**: Extended review process with community discussion

### Contribution Recognition

Contributors are recognized through:
- GitHub contributor statistics
- Release notes acknowledgments
- Community discussions and issue resolution

This ensures that all contributions, whether code, documentation, or community support, are valued and acknowledged.

Sources: Standard open source community practices and GitHub collaboration patterns

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [CHANGELOG.md.template](CHANGELOG.md.template)
- [pipecat/pyproject.toml](pipecat/pyproject.toml)

</details>



This document covers the automated release workflow for publishing Whisker to PyPI, including version management, GitHub Actions configuration, and changelog maintenance. For information about building and testing the project locally, see [Building & Testing](#5.1). For contribution guidelines and pull request processes, see [Contributing Guidelines](#5.2).

## Overview

Whisker uses an automated release process built on GitHub Actions and `setuptools_scm` for version management. Releases are triggered manually through GitHub's workflow dispatch feature and automatically build, test, and publish the `pipecat-ai-whisker` package to PyPI.

## Release Workflow

The release process follows a tag-based workflow where releases are created from specific Git tags. The workflow is designed to be safe, repeatable, and require minimal manual intervention.

### Release Workflow Diagram

```mermaid
flowchart TD
    Developer["Developer"] --> CreateTag["Create Git Tag<br/>(e.g. v0.1.0)"]
    CreateTag --> PushTag["Push Tag to GitHub"]
    PushTag --> TriggerWorkflow["Trigger 'publish' Workflow<br/>via workflow_dispatch"]
    
    TriggerWorkflow --> CheckoutCode["Checkout Code at Tag"]
    CheckoutCode --> SetupEnv["Setup Python 3.10<br/>Install uv"]
    SetupEnv --> InstallDeps["Install Development<br/>Dependencies"]
    InstallDeps --> BuildPackage["Build Package<br/>(uv build)"]
    BuildPackage --> UploadArtifacts["Upload Wheel Artifacts"]
    
    UploadArtifacts --> DownloadArtifacts["Download Artifacts"]
    DownloadArtifacts --> PublishPyPI["Publish to PyPI<br/>(trusted publishing)"]
    
    PublishPyPI --> PackageAvailable["Package Available<br/>on PyPI"]
```

**Sources:** [.github/workflows/publish.yaml:1-63]()

## Version Management

Whisker uses `setuptools_scm` for automatic version management based on Git tags. The version is dynamically determined from the Git repository state and does not require manual updates to version strings in the codebase.

### Version Configuration

The version management is configured in the `pyproject.toml` file with the following settings:

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `local_scheme` | `"no-local-version"` | Prevents local version identifiers |
| `fallback_version` | `"0.0.0-dev"` | Default version for development builds |
| `root` | `".."` | Points to repository root from `pipecat/` directory |

**Sources:** [pipecat/pyproject.toml:50-53]()

### Version Determination Flow

```mermaid
flowchart TD
    GitRepo["Git Repository State"] --> HasTag{"Has Git Tag?"}
    HasTag -->|Yes| CleanTag["Clean Tag<br/>(e.g. v1.0.0)"]
    HasTag -->|No| DirtyState["Dirty/Development State"]
    
    CleanTag --> FinalVersion["Final Version<br/>(1.0.0)"]
    DirtyState --> FallbackVersion["Fallback Version<br/>(0.0.0-dev)"]
    
    FinalVersion --> PackageVersion["Package Version in<br/>pipecat-ai-whisker"]
    FallbackVersion --> PackageVersion
```

**Sources:** [pipecat/pyproject.toml:50-53]()

## GitHub Actions Workflow

The release process is implemented in the `publish.yaml` workflow file, which defines a two-job pipeline for building and publishing the package.

### Workflow Structure

```mermaid
flowchart LR
    subgraph "Build Job"
        Checkout["actions/checkout@v4"] --> SetupUV["astral-sh/setup-uv@v3"]
        SetupUV --> InstallPython["uv python install 3.10"]
        InstallPython --> SyncDeps["uv sync --group dev"]
        SyncDeps --> BuildPkg["uv build"]
        BuildPkg --> UploadWheels["actions/upload-artifact@v4"]
    end
    
    subgraph "Publish Job"
        DownloadWheels["actions/download-artifact@v4"] --> PublishAction["pypa/gh-action-pypi-publish@release/v1"]
    end
    
    UploadWheels --> DownloadWheels
```

**Sources:** [.github/workflows/publish.yaml:11-63]()

### Workflow Triggers

The workflow is triggered manually using `workflow_dispatch` with a required `gitref` input parameter:

```yaml
on:
  workflow_dispatch:
    inputs:
      gitref:
        type: string
        description: "what git tag to build (e.g. v0.0.1)"
        required: true
```

**Sources:** [.github/workflows/publish.yaml:3-9]()

### Build Environment

The build job runs on `ubuntu-latest` and uses the following tools:

| Tool | Version | Purpose |
|------|---------|---------|
| `uv` | latest | Python package manager and build tool |
| Python | 3.10 | Runtime environment |
| `actions/checkout@v4` | v4 | Repository checkout |
| `actions/upload-artifact@v4` | v4 | Artifact management |

**Sources:** [.github/workflows/publish.yaml:14-41]()

## PyPI Publishing Configuration

The package is published to PyPI using trusted publishing, which eliminates the need for API tokens by using OpenID Connect (OIDC) authentication.

### PyPI Environment Settings

| Setting | Value | Purpose |
|---------|-------|---------|
| Environment name | `pypi` | GitHub environment for secrets |
| PyPI URL | `https://pypi.org/p/pipecat-ai-whisker` | Package URL |
| Permissions | `id-token: write` | OIDC token generation |

**Sources:** [.github/workflows/publish.yaml:47-51]()

### Package Metadata

The package metadata is defined in `pyproject.toml`:

```toml
[project]
name = "pipecat-ai-whisker"
dynamic = ["version"]
description = "A real-time debugger for Pipecat"
license = "BSD-2-Clause"
requires-python = ">=3.10"
```

**Sources:** [pipecat/pyproject.toml:5-12]()

## Manual Release Steps

To create a new release, follow these steps:

### 1. Prepare Release

1. Ensure all changes are merged to the main branch
2. Update the changelog following the template format
3. Verify all tests pass locally

### 2. Create and Push Tag

```bash
# Create annotated tag
git tag -a v0.1.0 -m "Release version 0.1.0"

# Push tag to GitHub
git push origin v0.1.0
```

### 3. Trigger Workflow

1. Navigate to GitHub Actions tab
2. Select the "publish" workflow
3. Click "Run workflow"
4. Enter the git tag (e.g., `v0.1.0`) in the `gitref` field
5. Click "Run workflow"

### 4. Monitor Release

1. Watch the workflow execution in GitHub Actions
2. Verify the build job completes successfully
3. Confirm the publish job uploads to PyPI
4. Check that the package appears at `https://pypi.org/p/pipecat-ai-whisker`

## Changelog Management

Whisker follows the [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) format for documenting changes. The changelog template provides structured sections for different types of changes.

### Changelog Categories

| Category | Purpose | Example |
|----------|---------|---------|
| Added | New functionality | New WhiskerObserver methods |
| Changed | Modified functionality | Updated WebSocket protocol |
| Deprecated | Soon-to-be removed features | Legacy API methods |
| Removed | Deleted functionality | Removed deprecated classes |
| Fixed | Bug fixes | Frame serialization issues |
| Performance | Performance improvements | Optimized frame buffering |
| Security | Security-related changes | Updated dependencies |

**Sources:** [CHANGELOG.md.template:1-63]()

### Unreleased Section

Changes should first be added to the `[Unreleased]` section during development, then moved to a versioned section when creating a release:

```markdown
## [Unreleased]

### Added
- New frame filtering capabilities
- Enhanced error reporting

## [0.1.0] - 2024-01-15

Initial release.
```

**Sources:** [CHANGELOG.md.template:10-62]()