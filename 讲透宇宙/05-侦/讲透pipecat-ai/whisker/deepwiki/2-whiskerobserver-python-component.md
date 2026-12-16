<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/whisker · page 2 WhiskerObserver (Python Component) · fetched 2026-11-25 -->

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

