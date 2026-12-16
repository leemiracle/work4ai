<!-- source: DeepWiki mcp.deepwiki.com · repo GVCLab/PersonaLive · page 5 Web Interface · fetched 2026-11-12 -->

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- inference_online.py

</details>



## Purpose and Scope

This document covers the web-based user interface for PersonaLive, which enables real-time portrait animation through a browser. The web interface consists of a FastAPI backend server that processes webcam frames and a Svelte frontend that handles user interactions and displays results. This page provides an overview of the complete web application stack.

For details on the underlying inference pipelines used by the web interface, see [Inference Modes](#4). For information on the specific backend API endpoints and connection handling, see [Backend Architecture](#5.1). For frontend component structure and interaction patterns, see [Frontend Architecture](#5.2). For WebSocket communication protocols and frame streaming, see [Real-time Communication](#5.3). For build and deployment instructions, see [Building and Deployment](#5.4).

## System Overview

The PersonaLive web interface implements a real-time streaming architecture that processes webcam input through a GPU-accelerated inference pipeline and displays animated results in the browser. The system is built on:

- **Backend**: FastAPI server (`inference_online.py`) with WebSocket support
- **Frontend**: Svelte application (located in `webcam/frontend/`)
- **Communication**: WebSocket protocol for bidirectional frame streaming
- **Processing**: Asynchronous pipeline with multiprocessing isolation

The web interface supports multiple concurrent users, each with isolated processing contexts and dedicated input/output queues.

Sources: [inference_online.py:1-329]()

## Architecture Diagram

```mermaid
graph TB
    subgraph Browser["Browser Process"]
        UI["Svelte UI Components"]
        WS_Client["WebSocket Client"]
        HTTP_Client["HTTP Client"]
    end
    
    subgraph FastAPI["FastAPI Server (inference_online.py)"]
        App["App Class"]
        WSEndpoint["/api/ws/{user_id}"]
        HTTPEndpoints["HTTP Endpoints<br/>/api/queue<br/>/api/settings<br/>/api/upload_reference_image<br/>/api/reset"]
        ConnMgr["ConnectionManager"]
        PredLoop["prediction_loop thread"]
    end
    
    subgraph Pipeline["Pipeline Worker"]
        PipelineClass["Pipeline Class<br/>(vid2vid.py or vid2vid_trt.py)"]
        GenProc["generate_process<br/>(daemon)"]
        Model["PersonaLive Model"]
    end
    
    UI --> WS_Client
    UI --> HTTP_Client
    WS_Client <--> WSEndpoint
    HTTP_Client --> HTTPEndpoints
    
    App --> ConnMgr
    App --> PipelineClass
    WSEndpoint --> ConnMgr
    HTTPEndpoints --> PipelineClass
    
    ConnMgr --> PredLoop
    PredLoop --> PipelineClass
    PipelineClass --> GenProc
    GenProc --> Model
    
    style Browser fill:#f9f9f9
    style FastAPI fill:#f5f5f5
    style Pipeline fill:#efefef
```

**System Architecture**: The web interface follows a three-tier architecture. The browser hosts the Svelte frontend, which communicates via WebSocket for frame streaming and HTTP for configuration. The FastAPI server manages connections through `ConnectionManager` and routes data to the `Pipeline` class. The pipeline worker runs in an isolated daemon process to prevent blocking, processing frames through the PersonaLive model.

Sources: [inference_online.py:32-329]()

## Application Lifecycle

```mermaid
sequenceDiagram
    participant Main as "Main Thread"
    participant App as "App.__init__"
    participant FA as "FastAPI"
    participant Pipeline as "Pipeline Class"
    participant Device as "CUDA Device"
    
    Main->>App: Initialize with config
    App->>FA: Create FastAPI()
    App->>App: ConnectionManager()
    App->>App: init_app()
    
    Main->>Device: Check CUDA availability
    
    alt acceleration == "tensorrt"
        Main->>Pipeline: Import vid2vid_trt.Pipeline
    else
        Main->>Pipeline: Import vid2vid.Pipeline
    end
    
    Main->>Pipeline: Pipeline(config, device)
    Pipeline->>Pipeline: Load models
    Pipeline->>Pipeline: Start generate_process
    
    Main->>App: App(config, pipeline)
    Main->>FA: uvicorn.run(app)
    
    Note over FA: Server running, accepting connections
    
    Main->>Main: signal_handler registered
    
    Note over Main: On SIGINT/SIGTERM
    Main->>App: cleanup()
    App->>App: Stop prediction tasks
    App->>App: ConnectionManager.disconnect_all()
    App->>Pipeline: Clean up resources
```

**Initialization Flow**: The application starts by checking CUDA availability and selecting the appropriate pipeline implementation (standard PyTorch or TensorRT). The `App` class initializes the FastAPI server, `ConnectionManager`, and registers all endpoints. The `Pipeline` class loads models and spawns a daemon process for inference. Signal handlers ensure graceful shutdown.

Sources: [inference_online.py:288-329](), [inference_online.py:32-43](), [inference_online.py:244-263]()

## Core Components

### App Class

The `App` class is the main application controller defined at [inference_online.py:32-263](). It encapsulates:

| Component | Type | Purpose |
|-----------|------|---------|
| `self.app` | `FastAPI` | HTTP and WebSocket server |
| `self.pipeline` | `Pipeline` | Video processing pipeline |
| `self.conn_manager` | `ConnectionManager` | Multi-user queue management |
| `self.produce_predictions_stop_event` | `threading.Event` | Control signal for prediction thread |
| `self.produce_predictions_task` | `asyncio.Task` | Background prediction loop task |
| `self.shutdown_event` | `asyncio.Event` | Application shutdown signal |

The class initializes CORS middleware to allow cross-origin requests from any domain [inference_online.py:46-52]() and mounts a static file server for the Svelte frontend at the root path [inference_online.py:236-238]().

Sources: [inference_online.py:32-52]()

### ConnectionManager

The `ConnectionManager` (imported from `webcam.connection_manager`) manages per-user state and queues. Key responsibilities include:

- Maintaining WebSocket connections for each `user_id`
- Managing input/output queues for frame data
- Enforcing `max_queue_size` limits to prevent memory overflow
- Coordinating multi-user access to shared GPU resources

Each user is identified by a UUID, allowing multiple concurrent sessions with isolated processing contexts.

Sources: [inference_online.py:24](), [inference_online.py:37](), [inference_online.py:54-82]()

## WebSocket Endpoint

```mermaid
graph TB
    Client["WebSocket Client<br/>(user_id: UUID)"]
    
    subgraph WS_Handler["websocket_endpoint"]
        Connect["await conn_manager.connect()"]
        Sender["sender_task = push_results_to_client()"]
        PredThread["start_prediction_thread()"]
        InputLoop["handle_websocket_input()"]
        Cleanup["finally: disconnect()"]
    end
    
    subgraph Tasks["Concurrent Tasks"]
        PushTask["push_results_to_client<br/>Sends frames to client"]
        HandleTask["handle_websocket_input<br/>Receives frames from client"]
    end
    
    Client -->|"WebSocket connection"| Connect
    Connect --> Sender
    Connect --> PredThread
    Connect --> InputLoop
    
    Sender --> PushTask
    InputLoop --> HandleTask
    
    PushTask -.->|"websocket.send_bytes()"| Client
    HandleTask -.->|"websocket.receive()"| Client
    
    InputLoop -->|"Exception/Disconnect"| Cleanup
    Cleanup -->|"sender_task.cancel()"| PushTask
    Cleanup -->|"conn_manager.disconnect()"| Connect
```

**WebSocket Flow**: The endpoint at `/api/ws/{user_id}` [inference_online.py:54-83]() establishes a bidirectional connection. Two concurrent tasks run: `push_results_to_client` sends generated frames to the browser, while `handle_websocket_input` receives driving frames from the webcam. On disconnect or error, cleanup cancels tasks and removes the user from the connection manager.

Sources: [inference_online.py:54-83]()

### Input Handling

The `handle_websocket_input` function [inference_online.py:84-118]() processes two types of messages:

**Text Messages** (JSON):
```python
{
    "status": "pause"  # or "resume"
}
```

- `"pause"`: Sets `restart=True` flag via `conn_manager.update_data()` [inference_online.py:98-100]()
- `"resume"`: Sends `{"status": "send_frame"}` to client [inference_online.py:101-102]()

**Binary Messages** (Image Data):

When the client sends webcam frame bytes, the handler:
1. Converts bytes to tensor via `bytes_to_tensor()` [inference_online.py:109]()
2. Wraps tensor in `SimpleNamespace` params object [inference_online.py:110-111]()
3. Calls `pipeline.accept_new_params(params)` [inference_online.py:112]()

Sources: [inference_online.py:84-118]()

### Output Delivery

The `push_results_to_client` function [inference_online.py:120-170]() implements adaptive frame rate control:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `MIN_FPS` | 10 | Minimum output frame rate |
| `MAX_FPS` | 30 | Maximum output frame rate |
| `SMOOTHING` | 0.8 | Exponential moving average factor |

**Adaptive FPS Algorithm**:

1. Monitor output queue size changes [inference_online.py:136-148]()
2. Calculate frame production rate: `raw_interval = elapsed / queue_size`
3. Apply EMA smoothing: `ema_frame_interval = 0.8 * old + 0.2 * new`
4. Clamp sleep time between `1/MAX_FPS` and `1/MIN_FPS` [inference_online.py:144]()
5. Adjust dynamically to match production rate without overflowing queues

The function continuously fetches frames from the user's output queue via `conn_manager.get_frame(user_id)` [inference_online.py:150]() and sends them as binary data over the WebSocket [inference_online.py:155]().

Sources: [inference_online.py:120-170]()

## Prediction Loop

```mermaid
graph LR
    subgraph Main["Main Thread"]
        WSHandler["WebSocket Handler"]
    end
    
    subgraph PredThread["Prediction Thread"]
        Loop["prediction_loop()"]
        Check["stop_event.is_set()?"]
        Produce["pipeline.produce_outputs()"]
        Convert["map(pil_to_frame, images)"]
        Queue["put_frames_to_output_queue()"]
    end
    
    subgraph Pipeline["Pipeline Process"]
        GenProc["generate_process"]
        Model["PersonaLive Model"]
    end
    
    WSHandler -->|"start_prediction_thread()"| Loop
    Loop --> Check
    Check -->|"False"| Produce
    Produce --> Convert
    Convert --> Queue
    Queue --> Check
    
    Check -->|"True"| End["Thread exits"]
    
    Produce --> GenProc
    GenProc --> Model
    Model -.->|"Generated frames"| Produce
    
    style Main fill:#f9f9f9
    style PredThread fill:#f5f5f5
    style Pipeline fill:#efefef
```

**Prediction Thread**: The `start_prediction_thread` function [inference_online.py:172-190]() spawns a background thread that continuously calls `pipeline.produce_outputs()` to retrieve generated frames. The thread runs until `stop_event` is set, converting PIL images to frame bytes via `pil_to_frame()` and pushing them to the user's output queue asynchronously.

Sources: [inference_online.py:172-190]()

The `prediction_loop` function [inference_online.py:175-186]() includes throttling: if `produce_outputs()` returns an empty list, it sleeps for `THROTTLE = 0.001` seconds [inference_online.py:29]() before retrying, preventing busy-waiting.

Sources: [inference_online.py:175-186](), [inference_online.py:29]()

## HTTP Endpoints

### GET /api/queue

Returns the current number of connected users [inference_online.py:192-195]():

```json
{
    "queue_size": 3
}
```

Uses `conn_manager.get_user_count()` to query active connections.

Sources: [inference_online.py:192-195]()

### GET /api/settings

Returns pipeline configuration and schema information [inference_online.py:197-212]():

```json
{
    "info": {...},              // Pipeline.Info.schema()
    "input_params": {...},      // Pipeline.InputParams.schema()
    "max_queue_size": 10,
    "page_content": "<html>..." // Markdown rendered to HTML
}
```

The endpoint retrieves schema definitions from the `Pipeline.Info` and `Pipeline.InputParams` classes, and renders `page_content` markdown to HTML using the `markdown2` library [inference_online.py:202]().

Sources: [inference_online.py:197-212]()

### POST /api/upload_reference_image

Accepts a reference portrait image upload [inference_online.py:214-223]():

1. Receives file via `UploadFile` parameter [inference_online.py:215]()
2. Reads bytes: `data = await ref_image.read()` [inference_online.py:217]()
3. Converts to PIL: `img = bytes_to_pil(data)` [inference_online.py:218]()
4. Fuses reference: `pipeline.fuse_reference(img)` [inference_online.py:219]()
5. Returns `{"status": "ok"}` on success [inference_online.py:220]()

This endpoint must be called before streaming begins, as it initializes the reference portrait that drives the animation.

Sources: [inference_online.py:214-223]()

### POST /api/reset

Resets the pipeline state [inference_online.py:225-231]():

```python
try:
    self.pipeline.reset()
except Exception as e:
    raise HTTPException(status_code=500, detail='Failed to reset pipeline')
```

Calls `pipeline.reset()` to clear internal state, including motion banks and history keyframes. This allows switching reference images or starting a fresh animation session.

Sources: [inference_online.py:225-231]()

## Static File Serving

The application serves the built Svelte frontend from `./webcam/frontend/public` [inference_online.py:233-238]():

```python
if not os.path.exists("./webcam/frontend/public"):
    os.makedirs("./webcam/frontend/public")

self.app.mount(
    "/", StaticFiles(directory="./webcam/frontend/public", html=True), name="public"
)
```

The directory is created if it doesn't exist, and FastAPI's `StaticFiles` middleware serves index.html and all assets at the root path. This requires the frontend to be built before running the server (see [Building and Deployment](#5.4)).

Sources: [inference_online.py:233-238]()

## Configuration

The web interface is configured through `webcam/config.py`, imported as `config` [inference_online.py:22](). Key configuration parameters include:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `config.host` | `str` | Server bind address (default: "0.0.0.0") |
| `config.port` | `int` | Server port (default: 7860) |
| `config.max_queue_size` | `int` | Maximum frames per user queue |
| `config.acceleration` | `str` | "tensorrt", "xformers", or "none" |
| `config.reload` | `bool` | Auto-reload on code changes |
| `config.ssl_certfile` | `str` | Optional SSL certificate path |
| `config.ssl_keyfile` | `str` | Optional SSL key path |

The `acceleration` setting determines which pipeline implementation to import [inference_online.py:295-298]():

```python
if config.acceleration == "tensorrt":
    from webcam.vid2vid_trt import Pipeline
else:
    from webcam.vid2vid import Pipeline
```

Sources: [inference_online.py:22](), [inference_online.py:295-316]()

## Multiprocessing Configuration

The application uses `spawn` method for multiprocessing [inference_online.py:292]():

```python
mp.set_start_method("spawn", force=True)
```

This ensures child processes start with fresh Python interpreters, preventing CUDA context issues and enabling clean isolation between the main server process and the pipeline worker process.

Sources: [inference_online.py:292]()

## Graceful Shutdown

```mermaid
sequenceDiagram
    participant OS as "Operating System"
    participant Signal as "signal_handler"
    participant App as "App Instance"
    participant CleanupThread as "Cleanup Thread"
    participant ConnMgr as "ConnectionManager"
    participant Pipeline as "Pipeline"
    
    OS->>Signal: SIGINT or SIGTERM
    Signal->>CleanupThread: Start cleanup thread
    
    CleanupThread->>App: cleanup()
    App->>App: shutdown_event.set()
    App->>App: Stop produce_predictions_stop_event
    App->>App: Cancel produce_predictions_task
    
    App->>ConnMgr: disconnect_all(pipeline)
    ConnMgr->>ConnMgr: For each user
    ConnMgr->>Pipeline: Clean user resources
    
    App->>CleanupThread: Cleanup complete
    CleanupThread->>Signal: Join with timeout=5s
    Signal->>OS: sys.exit(0)
```

**Shutdown Sequence**: The application registers signal handlers for SIGINT (Ctrl+C) and SIGTERM [inference_online.py:290-291]() that trigger graceful cleanup:

1. Set `shutdown_event` to signal all components [inference_online.py:246]()
2. Stop prediction threads via `produce_predictions_stop_event` [inference_online.py:248-249]()
3. Cancel async prediction task [inference_online.py:251-256]()
4. Disconnect all users and clean pipeline resources [inference_online.py:258-261]()

The cleanup runs in a separate thread with a 5-second timeout [inference_online.py:280-283]() to prevent hanging during shutdown.

Sources: [inference_online.py:267-285](), [inference_online.py:244-263](), [inference_online.py:288-291]()

## Error Handling

The WebSocket endpoint implements comprehensive error handling [inference_online.py:68-82]():

| Exception | Handler | Action |
|-----------|---------|--------|
| `ServerFullException` | Log error | Reject connection when `max_queue_size` exceeded |
| `WebSocketDisconnect` | Log info | Normal disconnection, trigger cleanup |
| Generic `Exception` | Log error | Unexpected errors, trigger cleanup |
| `finally` block | Always execute | Cancel sender task, disconnect user, cleanup |

The input loop [inference_online.py:84-118]() and output loop [inference_online.py:120-170]() also include error handling to log issues and propagate exceptions to the outer handler.

Sources: [inference_online.py:68-82](), [inference_online.py:103-104](), [inference_online.py:116-118](), [inference_online.py:169-170]()

## MIME Type Configuration

The application explicitly registers JavaScript MIME type [inference_online.py:27]():

```python
mimetypes.add_type("application/javascript", ".js")
```

This ensures JavaScript files are served with the correct `Content-Type` header, preventing browser issues with strict MIME type checking.

Sources: [inference_online.py:27]()

## Entry Point

The main entry point [inference_online.py:288-329]() follows this sequence:

1. Register signal handlers for graceful shutdown
2. Set multiprocessing start method to `"spawn"`
3. Check CUDA device availability
4. Import appropriate `Pipeline` class based on acceleration setting
5. Initialize `Pipeline` with config and device
6. Create `App` instance with config and pipeline
7. Store global `app_instance` reference for signal handler
8. Run `uvicorn` server with SSL options if configured
9. Handle `KeyboardInterrupt` to trigger cleanup

The server runs indefinitely until receiving a termination signal or keyboard interrupt.

Sources: [inference_online.py:288-329]()

## Related Components

The web interface integrates with several other system components:

- **Pipeline Classes**: `vid2vid.py` or `vid2vid_trt.py` provide the core inference functionality (see [Video-to-Video Pipeline](#6.1))
- **PersonaLive Wrappers**: `wrapper.py` or `wrapper_trt.py` encapsulate model execution (see [PersonaLive Wrappers](#6.2))
- **Configuration System**: `webcam/config.py` loads settings from YAML (see [Configuration System](#7.1))
- **Utility Functions**: `webcam/util.py` provides image conversion helpers
- **Frontend**: Svelte application in `webcam/frontend/` (see [Frontend Architecture](#5.2))

Sources: [inference_online.py:22-24](), [inference_online.py:295-298]()

---

