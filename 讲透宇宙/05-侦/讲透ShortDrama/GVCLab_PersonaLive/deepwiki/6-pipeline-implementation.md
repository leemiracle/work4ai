<!-- source: DeepWiki mcp.deepwiki.com · repo GVCLab/PersonaLive · page 6 Pipeline Implementation · fetched 2026-11-12 -->

# Pipeline Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webcam/vid2vid.py

</details>



## Purpose and Scope

This document describes the pipeline integration layer that wraps PersonaLive for real-time processing in the web interface. Specifically, it covers the `vid2vid.py` and `vid2vid_trt.py` modules that expose PersonaLive through a standardized `Pipeline` interface, manage multiprocessing for concurrent inference, and handle queue-based communication between the web server and model worker.

For information about the FastAPI server and WebSocket handling, see [Backend Architecture](#6.1). For details on the frontend implementation, see [Frontend Setup](#6.3).

## Overview

The pipeline integration layer serves as an adapter between the web server's request-response cycle and PersonaLive's video generation capabilities. It implements a multiprocessing architecture where:

- **Main Process**: Handles web requests, manages queues, and coordinates the worker process
- **Worker Process**: Runs PersonaLive model inference in isolation to avoid GIL bottlenecks
- **Queue Communication**: Three queues facilitate bidirectional data flow between processes

Two implementations exist with identical interfaces but different backend models:
- `vid2vid.py`: Uses standard PyTorch PersonaLive wrapper
- `vid2vid_trt.py`: Uses TensorRT-optimized PersonaLive wrapper

Sources: [webcam/vid2vid.py:1-141](), [webcam/vid2vid_trt.py:1-140]()

## Architecture Overview

```mermaid
graph TB
    subgraph MainProcess["Main Process (FastAPI Server)"]
        PipelineClass["Pipeline Class"]
        InputQueue["input_queue<br/>(Queue)"]
        OutputQueue["output_queue<br/>(Queue)"]
        RefQueue["reference_queue<br/>(Queue)"]
        PrepareEvent["prepare_event<br/>(Event)"]
        StopEvent["stop_event<br/>(Event)"]
        RestartEvent["restart_event<br/>(Event)"]
    end
    
    subgraph WorkerProcess["Worker Process (daemon=True)"]
        GenerateFunc["generate_process()"]
        PersonaLiveWrapper["PersonaLive<br/>(wrapper or wrapper_trt)"]
        ChunkProcessor["Chunk Processing<br/>(chunk_size=4)"]
    end
    
    PipelineClass -->|"initialize"| InputQueue
    PipelineClass -->|"initialize"| OutputQueue
    PipelineClass -->|"initialize"| RefQueue
    PipelineClass -->|"initialize"| PrepareEvent
    PipelineClass -->|"initialize"| StopEvent
    PipelineClass -->|"initialize"| RestartEvent
    
    PipelineClass -->|"spawn daemon"| GenerateFunc
    
    InputQueue -->|"frames (tensors)"| GenerateFunc
    RefQueue -->|"reference image"| GenerateFunc
    GenerateFunc -->|"generated frames"| OutputQueue
    
    PrepareEvent -.->|"signal ready"| PipelineClass
    StopEvent -.->|"signal shutdown"| GenerateFunc
    RestartEvent -.->|"signal reset"| GenerateFunc
    
    GenerateFunc --> PersonaLiveWrapper
    PersonaLiveWrapper --> ChunkProcessor
    ChunkProcessor -->|"fuse_reference()"| PersonaLiveWrapper
    ChunkProcessor -->|"process_input()"| PersonaLiveWrapper
```

**Diagram: Multiprocessing Pipeline Architecture**

This diagram shows how the Pipeline class coordinates between the main process and worker process using queues and events for synchronization.

Sources: [webcam/vid2vid.py:50-71](), [webcam/vid2vid.py:111-141]()

## Pipeline Class Structure

Both `vid2vid.py` and `vid2vid_trt.py` define an identical `Pipeline` class with nested data models and methods for lifecycle management.

### Class Hierarchy

```mermaid
classDiagram
    class Pipeline {
        +Args args
        +torch.device device
        +Queue input_queue
        +Queue output_queue
        +Queue reference_queue
        +Event prepare_event
        +Event stop_event
        +Event restart_event
        +Process process
        +prepare()
        +accept_new_params(params)
        +fuse_reference(ref_image)
        +produce_outputs() List~Image~
        +close()
    }
    
    class Info {
        +str name
        +str input_mode
        +str page_content
    }
    
    class InputParams {
        +int width
        +int height
    }
    
    Pipeline ..> Info : nested class
    Pipeline ..> InputParams : nested class
    Pipeline --> Queue : manages 3 instances
    Pipeline --> Event : manages 3 instances
    Pipeline --> Process : spawns daemon
```

**Diagram: Pipeline Class Structure**

Sources: [webcam/vid2vid.py:36-110]()

### Nested Classes

#### Pipeline.Info

Provides metadata about the pipeline for the web interface.

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | "PersonaLive" | Display name for UI |
| `input_mode` | "image" | Specifies input type (frame-by-frame) |
| `page_content` | HTML string | Content displayed on web UI |

Sources: [webcam/vid2vid.py:37-40]()

#### Pipeline.InputParams

Defines configurable parameters, though currently both are disabled in the UI.

| Field | Type | Default | Constraints |
|-------|------|---------|-------------|
| `width` | `int` | 512 | disabled=True, hide=True |
| `height` | `int` | 512 | disabled=True, hide=True |

Sources: [webcam/vid2vid.py:42-48]()

## Multiprocessing Initialization

The `prepare()` method sets up the multiprocessing infrastructure.

```mermaid
sequenceDiagram
    participant Main as Main Process
    participant Q1 as input_queue
    participant Q2 as output_queue
    participant Q3 as reference_queue
    participant E as Events
    participant Worker as Worker Process
    
    Main->>Q1: Queue()
    Main->>Q2: Queue()
    Main->>Q3: Queue()
    Main->>E: Create Events (prepare, stop, restart)
    Main->>Worker: Process(target=generate_process, daemon=True)
    Main->>Worker: process.start()
    Worker->>Worker: Load PersonaLive model
    Worker->>E: prepare_event.set()
    E-->>Main: prepare_event.wait() returns
    Main->>Main: Pipeline ready
```

**Diagram: Pipeline Initialization Sequence**

The initialization follows these steps:

1. **Queue Creation** [webcam/vid2vid.py:56-58](): Three `Queue` objects are instantiated for bidirectional communication
2. **Event Creation** [webcam/vid2vid.py:60-62](): Three `Event` objects for process synchronization
3. **Process Spawn** [webcam/vid2vid.py:64-69](): A daemon process is created with `generate_process` as target
4. **Wait for Ready** [webcam/vid2vid.py:71](): Main process blocks until worker signals readiness via `prepare_event`

Sources: [webcam/vid2vid.py:55-71]()

## Worker Process Implementation

The `generate_process()` function runs in the isolated worker process and handles model inference.

### Initialization Phase

```python
# Worker process entry point signature
def generate_process(
    config_path,       # Path to PersonaLive config YAML
    prepare_event,     # Signal when model loaded
    restart_event,     # Signal to clear state
    stop_event,        # Signal to terminate
    input_queue,       # Receive frames from main
    output_queue,      # Send results to main
    reference_queue,   # Receive reference image
    device             # torch.device for inference
):
```

Sources: [webcam/vid2vid.py:111-119]()

### Execution Flow

```mermaid
stateDiagram-v2
    [*] --> LoadModel: Worker starts
    LoadModel --> WaitReference: torch.set_grad_enabled(False)<br/>PersonaLive(config_path, device)
    WaitReference --> FuseReference: reference_queue.get()
    FuseReference --> Ready: pipeline.fuse_reference()
    Ready --> CheckStop: prepare_event.set()
    
    CheckStop --> CheckRestart: stop_event not set
    CheckStop --> [*]: stop_event.is_set()
    
    CheckRestart --> ClearQueue: restart_event.is_set()
    CheckRestart --> WaitFrames: restart_event not set
    ClearQueue --> WaitFrames: clear_queue(input_queue)
    
    WaitFrames --> ReadFrames: read_images_from_queue()
    ReadFrames --> ProcessFrames: chunk_size=4 frames
    ProcessFrames --> PutResults: pipeline.process_input()
    PutResults --> CheckStop: output_queue.put()
```

**Diagram: Worker Process State Machine**

The worker follows this execution pattern:

1. **Disable Gradients** [webcam/vid2vid.py:120](): Inference-only mode
2. **Load Model** [webcam/vid2vid.py:121](): Instantiate `PersonaLive` wrapper (standard or TRT)
3. **Wait for Reference** [webcam/vid2vid.py:126](): Block until reference image provided
4. **Fuse Reference** [webcam/vid2vid.py:127](): Pre-process reference image for attention control
5. **Main Loop** [webcam/vid2vid.py:131-141]():
   - Check for stop signal
   - Check for restart signal (clear input queue if set)
   - Read 4 frames from input queue
   - Concatenate frames into batch
   - Process through PersonaLive
   - Put output frames into output queue

Sources: [webcam/vid2vid.py:111-141]()

## Queue-Based Communication

### Data Flow Through Queues

```mermaid
graph LR
    subgraph "Main Process Operations"
        AcceptParams["accept_new_params()"]
        FuseRef["fuse_reference()"]
        ProduceOut["produce_outputs()"]
    end
    
    subgraph "Queues"
        IQ["input_queue"]
        OQ["output_queue"]
        RQ["reference_queue"]
    end
    
    subgraph "Worker Operations"
        ReadRef["reference_queue.get()"]
        ReadFrames["read_images_from_queue()"]
        PutFrames["output_queue.put()"]
    end
    
    AcceptParams -->|"tensor (1,C,H,W)"| IQ
    FuseRef -->|"reference image"| RQ
    
    IQ -->|"blocking read<br/>chunk_size=4"| ReadFrames
    RQ -->|"blocking get<br/>once at startup"| ReadRef
    
    PutFrames -->|"numpy array<br/>per frame"| OQ
    OQ -->|"non-blocking<br/>qsize() iterations"| ProduceOut
```

**Diagram: Queue Data Flow**

### Input Queue

**Purpose**: Transfer webcam frames from main process to worker

**Data Format**: PyTorch tensors of shape `(1, 3, H, W)` with values in range `[-1, 1]`

**Producer**: `accept_new_params()` method [webcam/vid2vid.py:73-78]()
```python
if hasattr(params, "image"):
    image_pil = params.image.to(self.device).float() / 255.0
    image_pil = image_pil * 2. - 1.  # Normalize to [-1, 1]
    image_pil = image_pil.permute(2, 0, 1).unsqueeze(0)
    self.input_queue.put(image_pil)
```

**Consumer**: `read_images_from_queue()` utility [webcam/util.py:64-81]()
- Blocks until `chunk_size=4` frames are available
- Returns list of 4 tensors or None if stop event set

Sources: [webcam/vid2vid.py:73-78](), [webcam/vid2vid.py:136-137](), [webcam/util.py:64-81]()

### Output Queue

**Purpose**: Transfer generated frames from worker to main process

**Data Format**: NumPy arrays of shape `(H, W, 3)` with pixel values `[0, 255]`

**Producer**: Worker process [webcam/vid2vid.py:139-141]()
```python
video = pipeline.process_input(images)
for image in video:
    output_queue.put(image)
```

**Consumer**: `produce_outputs()` method [webcam/vid2vid.py:87-93]()
```python
qsize = self.output_queue.qsize()
results = []
for _ in range(qsize):
    results.append(array_to_image(self.output_queue.get()))
return results
```

Sources: [webcam/vid2vid.py:87-93](), [webcam/vid2vid.py:139-141]()

### Reference Queue

**Purpose**: Transfer reference portrait image for one-time initialization

**Data Format**: Image in format compatible with `PersonaLive.fuse_reference()`

**Producer**: `fuse_reference()` method [webcam/vid2vid.py:84-85]()

**Consumer**: Worker initialization [webcam/vid2vid.py:126-129]()
```python
reference_img = reference_queue.get()  # Blocking, one-time read
pipeline.fuse_reference(reference_img)
```

Sources: [webcam/vid2vid.py:84-85](), [webcam/vid2vid.py:126-129]()

## Event-Based Synchronization

### Event Types

| Event | Type | Direction | Purpose |
|-------|------|-----------|---------|
| `prepare_event` | `Event` | Worker → Main | Signal model loaded and ready |
| `stop_event` | `Event` | Main → Worker | Signal graceful shutdown requested |
| `restart_event` | `Event` | Main → Worker | Signal to reset state (clear queues) |

Sources: [webcam/vid2vid.py:60-62]()

### Event Usage Patterns

```mermaid
sequenceDiagram
    participant Main as Main Process
    participant Worker as Worker Process
    
    Note over Main,Worker: Initialization
    Main->>Worker: Start process
    Worker->>Worker: Load PersonaLive
    Worker->>Main: prepare_event.set()
    Main->>Main: prepare_event.wait() unblocks
    
    Note over Main,Worker: Normal Operation
    Main->>Worker: Put frames in input_queue
    Worker->>Main: Put results in output_queue
    
    Note over Main,Worker: Restart Requested
    Main->>Worker: restart_event.set()
    Worker->>Worker: Check restart_event.is_set()
    Worker->>Worker: clear_queue(input_queue)
    Worker->>Worker: restart_event.clear()
    
    Note over Main,Worker: Shutdown
    Main->>Worker: stop_event.set()
    Worker->>Worker: Check stop_event.is_set()
    Worker->>Worker: Exit main loop
```

**Diagram: Event Synchronization Patterns**

Sources: [webcam/vid2vid.py:60-62](), [webcam/vid2vid.py:71](), [webcam/vid2vid.py:131-134]()

## Image Format Conversions

The pipeline performs multiple format conversions to bridge web interface and model requirements.

### Conversion Pipeline

```mermaid
graph LR
    WebcamBytes["Webcam Frame<br/>(bytes from WebSocket)"]
    PILImage["PIL Image<br/>(RGB)"]
    TorchTensor["PyTorch Tensor<br/>(1,3,H,W)<br/>[-1,1]"]
    ModelOutput["Model Output<br/>NumPy Array<br/>(H,W,3)<br/>[0,255]"]
    OutputPIL["PIL Image<br/>(for JPEG encoding)"]
    
    WebcamBytes -->|"bytes_to_pil()"| PILImage
    PILImage -->|"accept_new_params()<br/>normalize & permute"| TorchTensor
    TorchTensor -->|"process_input()"| ModelOutput
    ModelOutput -->|"array_to_image()"| OutputPIL
```

**Diagram: Image Format Conversion Flow**

### Utility Functions

#### bytes_to_pil()

Converts WebSocket byte stream to PIL Image [webcam/util.py:25-27]():
```python
def bytes_to_pil(image_bytes: bytes) -> Image.Image:
    image = Image.open(io.BytesIO(image_bytes))
    return image
```

#### image_to_array()

Converts PIL Image to normalized NumPy array [webcam/util.py:100-110]():
```python
def image_to_array(
        image: Image.Image,
        width: int,
        height: int,
        normalize: bool = True
    ) -> np.ndarray:
        image = image.convert("RGB").resize((width, height))
        image_array = np.array(image)
        if normalize:
            image_array = image_array / 127.5 - 1.0  # [0,255] → [-1,1]
        return image_array
```

#### array_to_image()

Converts NumPy array to PIL Image [webcam/util.py:113-118]():
```python
def array_to_image(image_array: np.ndarray, normalize: bool = True) -> Image.Image:
    if normalize:
        image_array = image_array * 255.0
    image_array = image_array.astype(np.uint8)
    image = Image.fromarray(image_array)
    return image
```

Sources: [webcam/util.py:25-27](), [webcam/util.py:100-118]()

## Lifecycle Management

### Graceful Shutdown

The `close()` method ensures clean process termination [webcam/vid2vid.py:95-109]():

```mermaid
stateDiagram-v2
    [*] --> SetStopEvent: close() called
    SetStopEvent --> JoinWithTimeout: stop_event.set()
    JoinWithTimeout --> CheckAlive: join(timeout=1.0)
    
    CheckAlive --> Success: Process terminated
    CheckAlive --> Terminate: Still alive
    
    Terminate --> JoinAgain: process.terminate()
    JoinAgain --> CheckAlive2: join(timeout=0.5)
    
    CheckAlive2 --> Success: Process terminated
    CheckAlive2 --> Kill: Still alive
    
    Kill --> Success: process.kill()
    Success --> [*]
```

**Diagram: Process Shutdown State Machine**

The shutdown follows a three-tier approach:

1. **Graceful Signal** [webcam/vid2vid.py:96-97](): Set `stop_event` and wait 1.0s
2. **SIGTERM** [webcam/vid2vid.py:103-104](): Send terminate signal and wait 0.5s
3. **SIGKILL** [webcam/vid2vid.py:107-108](): Force kill if still alive

Sources: [webcam/vid2vid.py:95-109]()

### State Reset

The restart mechanism allows clearing accumulated state without reloading the model [webcam/vid2vid.py:80-82]():

```python
if hasattr(params, "restart") and params.restart:
    self.restart_event.set()
    clear_queue(self.output_queue)
```

Worker process handles restart [webcam/vid2vid.py:132-134]():
```python
if restart_event.is_set():
    clear_queue(input_queue)
    restart_event.clear()
```

The `clear_queue()` utility drains all pending items [webcam/util.py:95-97]():
```python
def clear_queue(queue):
    while queue.qsize() > 0:
        queue.get()
```

Sources: [webcam/vid2vid.py:80-82](), [webcam/vid2vid.py:132-134](), [webcam/util.py:95-97]()

## Standard vs TensorRT Implementation

The two pipeline implementations are functionally identical with one critical difference:

| Aspect | vid2vid.py | vid2vid_trt.py |
|--------|-----------|----------------|
| **Import** | `from src.wrapper import PersonaLive` | `from src.wrapper_trt import PersonaLive` |
| **Backend** | PyTorch native models | TensorRT engines |
| **Performance** | Baseline speed | ~2x faster inference |
| **Setup Required** | Model weights only | TensorRT engine build (~20 min) |
| **GPU Requirement** | Any CUDA GPU | NVIDIA GPU with TensorRT support |
| **Code Structure** | Lines 1-141 identical | Lines 1-140 identical |

Sources: [webcam/vid2vid.py:20](), [webcam/vid2vid_trt.py:20]()

### When to Use Each

**Use vid2vid.py** when:
- Quick setup is priority
- TensorRT build time is prohibitive
- Testing or development
- Non-NVIDIA GPU

**Use vid2vid_trt.py** when:
- Maximum performance required
- Production deployment
- Real-time streaming critical
- NVIDIA GPU available

For TensorRT optimization details, see [TensorRT Optimization](#4.3).

## Pipeline Discovery

The web server uses dynamic pipeline loading through `get_pipeline_class()` [webcam/util.py:11-22]():

```python
def get_pipeline_class(pipeline_name: str) -> ModuleType:
    try:
        module = import_module(f"pipelines.{pipeline_name}")
    except ModuleNotFoundError:
        raise ValueError(f"Pipeline {pipeline_name} module not found")

    pipeline_class = getattr(module, "Pipeline", None)

    if pipeline_class is None:
        raise ValueError(f"'Pipeline' class not found in module '{pipeline_name}'.")

    return pipeline_class
```

This allows selecting between implementations at runtime by specifying:
- `pipeline_name="vid2vid"` for standard PyTorch
- `pipeline_name="vid2vid_trt"` for TensorRT

Sources: [webcam/util.py:11-22]()

## Summary

The pipeline integration layer provides a clean abstraction over PersonaLive's video generation capabilities, enabling:

1. **Process Isolation**: Model inference runs in dedicated worker process to avoid GIL bottlenecks
2. **Asynchronous Communication**: Three queues enable non-blocking data transfer between processes
3. **Lifecycle Management**: Events coordinate initialization, restart, and graceful shutdown
4. **Format Translation**: Utilities handle conversions between web formats and model requirements
5. **Flexible Backend**: Identical interface supports both PyTorch and TensorRT backends

The architecture ensures that the web server remains responsive while PersonaLive performs computationally intensive video generation, with the chunk size of 4 frames balancing latency and throughput for real-time streaming.

Sources: [webcam/vid2vid.py:1-141](), [webcam/vid2vid_trt.py:1-140](), [webcam/util.py:1-118]()

---

