<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Image · page 4 Multi-GPU Deployment · fetched 2026-11-18 -->

# Multi-GPU Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/examples/demo.py](src/examples/demo.py)

</details>



## Purpose and Scope

This document describes the deployment infrastructure for production use of Qwen-Image models, focusing on the multi-GPU server architecture that enables concurrent request handling and resource optimization. The system provides two primary deployment modes:

1. **Multi-GPU API Server** - Production-ready server with queue-based task distribution across multiple GPUs
2. **Single-GPU Demo** - Lightweight Gradio demo for development and HuggingFace Spaces deployment

For detailed pipeline usage and model initialization, see [Core Usage](#2). For platform-specific deployment configurations, see [Platform Integration](#5).

**Sources:** [README.md:327-350](), [src/examples/demo.py:1-30]()

---

## Deployment Architecture Overview

The Qwen-Image repository supports two distinct deployment modes, each optimized for different use cases and resource constraints.

### Deployment Options Comparison

| Feature | Multi-GPU Server | Single-GPU Demo |
|---------|------------------|-----------------|
| **File** | `src/examples/demo.py` | `src/examples/edit_demo.py` |
| **Concurrency** | Queue-based, configurable | Single request at a time |
| **GPU Usage** | Multiple GPUs with load balancing | Single GPU |
| **Queue Management** | Task queue with timeout protection | No queue |
| **Configuration** | Environment variables | HuggingFace Spaces decorators |
| **Use Case** | Production API server | Development/HF Spaces |
| **Complexity** | Multiprocessing with IPC | Simple single-process |

**Deployment Architecture: System Components**

```mermaid
graph TB
    subgraph "Multi-GPU Deployment"
        MGR["MultiGPUManager<br/>(demo.py:138-286)"]
        TQ["task_queue<br/>Queue(TASK_QUEUE_SIZE)"]
        RQ["result_queue<br/>Queue()"]
        SE["stop_event<br/>Event()"]
        
        W1["GPUWorker Process 0<br/>(demo.py:32-131)"]
        W2["GPUWorker Process 1"]
        W3["GPUWorker Process N-1"]
        
        PIPE1["DiffusionPipeline<br/>cuda:0"]
        PIPE2["DiffusionPipeline<br/>cuda:1"]
        PIPE3["DiffusionPipeline<br/>cuda:N-1"]
    end
    
    subgraph "Single-GPU Deployment"
        SINGLE["edit_demo.py<br/>@spaces.GPU"]
        SINGLE_PIPE["QwenImageEditPipeline<br/>cuda:0"]
    end
    
    subgraph "Configuration"
        ENV1["NUM_GPUS_TO_USE"]
        ENV2["TASK_QUEUE_SIZE=100"]
        ENV3["TASK_TIMEOUT=300"]
    end
    
    MGR --> TQ
    MGR --> RQ
    MGR --> SE
    
    TQ --> W1
    TQ --> W2
    TQ --> W3
    
    W1 --> PIPE1
    W2 --> PIPE2
    W3 --> PIPE3
    
    RQ --> MGR
    
    ENV1 -.configures.-> MGR
    ENV2 -.configures.-> TQ
    ENV3 -.configures.-> MGR
    
    SINGLE --> SINGLE_PIPE
```

**Sources:** [src/examples/demo.py:25-28](), [src/examples/demo.py:138-168](), [README.md:339-343]()

---

## Multi-GPU Server Architecture

The multi-GPU server implements a producer-consumer pattern with the following core components:

### Core Components

**MultiGPUManager**
- Manages the overall task distribution lifecycle
- Maintains `task_queue` (multiprocessing.Queue) and `result_queue` 
- Spawns GPU worker processes using `multiprocessing.Process`
- Implements timeout protection via threading events
- Located at [src/examples/demo.py:138-286]()

**GPUWorker** 
- Independent process running on a dedicated GPU device
- Initializes `DiffusionPipeline.from_pretrained()` on assigned GPU
- Consumes tasks from `task_queue`, processes inference, publishes to `result_queue`
- Each worker runs the `gpu_worker_process()` function at [src/examples/demo.py:133-135]()
- Worker implementation at [src/examples/demo.py:32-131]()

**Task Flow**

```mermaid
sequenceDiagram
    participant G as "Gradio Interface<br/>(infer function)"
    participant M as "MultiGPUManager"
    participant TQ as "task_queue<br/>(Queue)"
    participant W as "GPUWorker Process"
    participant P as "DiffusionPipeline"
    participant RQ as "result_queue<br/>(Queue)"
    
    G->>G: "rewrite(prompt)"
    G->>M: "submit_task_with_progress()"
    M->>M: "Generate task_id"
    M->>TQ: "task_queue.put(task)"
    
    Note over W,P: "Worker loop on GPU device"
    W->>TQ: "task_queue.get(timeout=1)"
    W->>P: "pipe(prompt, ...)"
    P-->>W: "images[0]"
    W->>RQ: "result_queue.put(result)"
    
    Note over M: "Result processing thread"
    M->>RQ: "result_queue.get()"
    M->>M: "pending_tasks[task_id]['event'].set()"
    M-->>G: "Return result image"
```

**Sources:** [src/examples/demo.py:188-258](), [src/examples/demo.py:59-102](), [src/examples/demo.py:104-130]()

---

## Configuration

The multi-GPU deployment is controlled via environment variables read at startup:

### Environment Variables

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `NUM_GPUS_TO_USE` | int | `torch.cuda.device_count()` | Number of GPU workers to spawn |
| `TASK_QUEUE_SIZE` | int | 100 | Maximum tasks in queue before blocking |
| `TASK_TIMEOUT` | int | 300 | Task timeout in seconds |

Configuration is loaded at [src/examples/demo.py:25-28]():

```python
NUM_GPUS_TO_USE = int(os.environ.get("NUM_GPUS_TO_USE", torch.cuda.device_count()))  
TASK_QUEUE_SIZE = int(os.environ.get("TASK_QUEUE_SIZE", 100))  
TASK_TIMEOUT = int(os.environ.get("TASK_TIMEOUT", 300))
```

### Initialization Flow

The `MultiGPUManager` is lazily initialized when the first request arrives via the `initialize_gpu_manager()` function at [src/examples/demo.py:291-309](). This approach:

- Avoids CUDA initialization in the main process
- Ensures proper multiprocessing context (`spawn` mode set at line 15)
- Enables each worker to independently initialize CUDA on its assigned device

**MultiGPUManager Initialization**

```mermaid
graph LR
    START["First Request"]
    CHECK{"gpu_manager<br/>== None?"}
    INIT["initialize_gpu_manager()"]
    CREATE["MultiGPUManager()"]
    SPAWN["start_workers()"]
    
    WORKERS["Spawn N processes:<br/>gpu_worker_process(gpu_id, ...)"]
    LOAD["Each worker:<br/>torch.cuda.set_device(gpu_id)<br/>pipe.from_pretrained()"]
    THREAD["Start result_thread:<br/>_process_results()"]
    READY["Ready for inference"]
    
    START --> CHECK
    CHECK -->|Yes| INIT
    CHECK -->|No| READY
    INIT --> CREATE
    CREATE --> SPAWN
    SPAWN --> WORKERS
    SPAWN --> THREAD
    WORKERS --> LOAD
    LOAD --> READY
```

**Sources:** [src/examples/demo.py:291-309](), [src/examples/demo.py:152-168](), [src/examples/demo.py:42-54]()

---

## Queue Management and Timeout Protection

The system implements robust queue management to handle high concurrency scenarios:

### Task Queue Mechanics

1. **Task Submission** - When `submit_task_with_progress()` is called at [src/examples/demo.py:194-258]():
   - Creates unique `task_id` with timestamp
   - Attempts `task_queue.put(task, timeout=10)` 
   - Returns error if queue is full (queue.Full exception)

2. **Worker Processing** - Each `GPUWorker` at [src/examples/demo.py:104-130]():
   - Polls `task_queue.get(timeout=1)` in loop
   - Processes task via `process_task()` method
   - Publishes result to `result_queue`

3. **Result Collection** - Background thread `_process_results()` at [src/examples/demo.py:170-186]():
   - Continuously polls `result_queue.get(timeout=1)`
   - Matches `task_id` to `pending_tasks` dictionary
   - Sets threading.Event to wake waiting client

### Timeout Protection

The system implements a **300-second default timeout** for tasks. The timeout mechanism at [src/examples/demo.py:228-242]() works as follows:

```python
# Wait for result, with progress update
start_time = time.time()
while not result_event.is_set():
    if result_event.wait(timeout=2):  # Check every 2 seconds
        break
        
    if time.time() - start_time > timeout:
        # Timeout
        del self.pending_tasks[task_id]
        return {'success': False, 'error': 'Task timeout'}
```

This prevents resource leaks from stalled tasks and provides clear error messages to clients.

**Sources:** [src/examples/demo.py:194-258](), [src/examples/demo.py:104-130](), [src/examples/demo.py:170-186]()

---

## Gradio Web Interface Integration

The multi-GPU backend integrates with Gradio to provide a web UI with progress tracking. The main inference function at [src/examples/demo.py:331-396]() coordinates between the UI and GPU workers:

### Key Integration Points

1. **Lazy Initialization** - GPU manager is initialized on first request to avoid blocking server startup
2. **Progress Callbacks** - The `progress` parameter (gr.Progress) is passed through to workers via `progress_callback` in tasks
3. **Prompt Enhancement** - Automatic prompt rewriting via `rewrite(prompt)` at line 364 before GPU submission
4. **Concurrency Limiting** - Gradio's `concurrency_limit=NUM_GPUS_TO_USE` at line 509 prevents queue overflow

### Web Interface Components

The Gradio interface is defined at [src/examples/demo.py:433-511]() with:

- Text input for prompts
- Aspect ratio selector (1:1, 16:9, 9:16, 4:3, 3:4)
- Advanced settings accordion:
  - Seed control with randomization
  - Guidance scale (0.0-7.5, default 4.0)
  - Inference steps (1-50, default 50)
- Example prompts for quick testing

**Sources:** [src/examples/demo.py:331-396](), [src/examples/demo.py:433-511](), [src/examples/demo.py:316-328]()

---

## Starting the Multi-GPU Server

### Prerequisites

1. Install dependencies:
```bash
pip install git+https://github.com/huggingface/diffusers
```

2. Set DashScope API key for prompt enhancement:
```bash
export DASHSCOPE_API_KEY=sk-xxxxxxxxxxxxxxxxxxxx
```

### Launch Command

Navigate to the `src` directory and run:

```bash
cd src
export NUM_GPUS_TO_USE=4
export TASK_QUEUE_SIZE=100
export TASK_TIMEOUT=300
python examples/demo.py
```

The server will:
1. Print configuration summary at [src/examples/demo.py:29]()
2. Start Gradio server on `0.0.0.0:7860` (line 531)
3. Spawn GPU workers on first request
4. Accept concurrent requests up to queue capacity

### Resource Cleanup

The demo implements cleanup handlers at [src/examples/demo.py:514-537]() to ensure proper shutdown:

- `atexit.register(cleanup)` for normal termination
- Signal handlers for SIGINT and SIGTERM
- `gpu_manager.stop()` sends poison pills to workers and joins processes

**Sources:** [README.md:346-350](), [src/examples/demo.py:514-538](), [src/examples/demo.py:268-286]()

---

## System Monitoring

The `get_queue_status()` method at [src/examples/demo.py:259-266]() provides runtime metrics:

```python
{
    'task_queue_size': self.task_queue.qsize(),
    'result_queue_size': self.result_queue.qsize(),
    'pending_tasks': len(self.pending_tasks),
    'active_workers': len(self.worker_processes)
}
```

These metrics can be exposed via the `get_system_status()` function at [src/examples/demo.py:399-412]() for operational monitoring.

**Sources:** [src/examples/demo.py:259-266](), [src/examples/demo.py:399-412]()

---

