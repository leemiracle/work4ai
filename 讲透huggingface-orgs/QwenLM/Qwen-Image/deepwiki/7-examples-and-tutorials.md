<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Image · page 7 Examples and Tutorials · fetched 2026-11-18 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides practical code examples and step-by-step tutorials for using Qwen-Image in various scenarios. The examples demonstrate both basic usage patterns and advanced deployment configurations, from simple script-based generation to scalable multi-GPU web services.

For detailed information about the core DiffusionPipeline interface and parameters, see [Core Usage](#2). For advanced prompt optimization techniques, see [Prompt Enhancement](#3). For production deployment considerations, see [Multi-GPU Deployment](#4).

## Available Examples

The Qwen-Image repository includes two primary example implementations that demonstrate different usage patterns and deployment scenarios:

| Example | File Path | Purpose | Complexity |
|---------|-----------|---------|------------|
| Basic Generation | `src/examples/generate_w_prompt_enhance.py` | Simple image generation with prompt enhancement | Beginner |
| Multi-GPU Web Demo | `src/examples/demo.py` | Production-ready web interface with queue management | Advanced |

## Basic Usage Pattern

The fundamental usage pattern for Qwen-Image follows a straightforward pipeline initialization and generation flow. The basic example in [src/examples/generate_w_prompt_enhance.py:1-32]() demonstrates this core workflow:

```mermaid
flowchart TD
    A["User Input"] --> B["rewrite()"]
    B --> C["DiffusionPipeline.from_pretrained()"]
    C --> D["pipe.to('cuda')"]
    D --> E["pipe()"]
    E --> F["image.save()"]
    
    G["aspect_ratios dict"] --> E
    H["torch.Generator"] --> E
    I["Configuration Parameters"] --> E
    
    subgraph "Core Components"
        C
        E
    end
    
    subgraph "Enhancement Pipeline"
        B
    end
    
    subgraph "Output Processing"
        F
    end
```

**Basic Generation Flow**
Sources: src/examples/generate_w_prompt_enhance.py:1-32

The basic example demonstrates several key concepts:

- **Pipeline Initialization**: Uses `DiffusionPipeline.from_pretrained("Qwen/Qwen-Image", torch_dtype=torch.bfloat16)` as defined in [src/examples/generate_w_prompt_enhance.py:6]()
- **Prompt Enhancement**: Applies `rewrite()` function from `tools.prompt_utils` as shown in [src/examples/generate_w_prompt_enhance.py:19]()
- **Aspect Ratio Configuration**: Defines standard aspect ratios in dictionary format [src/examples/generate_w_prompt_enhance.py:10-16]()
- **Generation Parameters**: Configures `num_inference_steps`, `true_cfg_scale`, and deterministic seeding [src/examples/generate_w_prompt_enhance.py:23-30]()

## Advanced Multi-GPU Architecture

The web demo example implements a sophisticated multi-GPU processing system designed for production environments. The architecture separates concerns between web interface, task management, and GPU processing:

```mermaid
graph TB
    subgraph "Web Interface Layer"
        A["gr.Blocks"] --> B["infer()"]
        B --> C["gpu_manager.submit_task_with_progress()"]
    end
    
    subgraph "Task Management Layer"
        D["MultiGPUManager"] --> E["Queue"]
        E --> F["task_queue"]
        E --> G["result_queue"]
        D --> H["pending_tasks dict"]
    end
    
    subgraph "GPU Worker Processes"
        I["GPUWorker (GPU 0)"] --> J["DiffusionPipeline"]
        K["GPUWorker (GPU 1)"] --> L["DiffusionPipeline"]
        M["GPUWorker (GPU N)"] --> N["DiffusionPipeline"]
    end
    
    subgraph "Configuration"
        O["NUM_GPUS_TO_USE"]
        P["TASK_QUEUE_SIZE"]
        Q["TASK_TIMEOUT"]
    end
    
    C --> F
    F --> I
    F --> K
    F --> M
    
    J --> G
    L --> G
    N --> G
    
    G --> H
    H --> B
    
    O --> D
    P --> D
    Q --> D
```

**Multi-GPU Demo Architecture**
Sources: src/examples/demo.py:32-286, src/examples/demo.py:138-286

## Core Components and Classes

The multi-GPU demo implements several key classes that handle different aspects of the system:

### GPUWorker Class

The `GPUWorker` class defined in [src/examples/demo.py:32-131]() manages individual GPU processes:

- **Initialization**: Sets up device-specific pipeline with `torch.cuda.set_device(self.gpu_id)` [src/examples/demo.py:45]()
- **Model Loading**: Creates `DiffusionPipeline.from_pretrained()` instance per GPU [src/examples/demo.py:51]()
- **Task Processing**: Handles individual generation requests with progress callbacks [src/examples/demo.py:59-102]()
- **Error Handling**: Provides robust exception handling and result packaging [src/examples/demo.py:96-102]()

### MultiGPUManager Class

The `MultiGPUManager` class in [src/examples/demo.py:138-286]() orchestrates the entire system:

- **Process Management**: Spawns worker processes using `Process(target=gpu_worker_process)` [src/examples/demo.py:156]()
- **Queue Management**: Implements task and result queues with configurable sizes [src/examples/demo.py:142-143]()
- **Task Coordination**: Manages task submission and result collection [src/examples/demo.py:188-257]()
- **Resource Cleanup**: Provides graceful shutdown and resource management [src/examples/demo.py:268-286]()

## Configuration and Environment Variables

Both examples support extensive configuration through environment variables and parameters:

```mermaid
flowchart LR
    subgraph "Environment Configuration"
        A["NUM_GPUS_TO_USE"] --> B["torch.cuda.device_count()"]
        C["TASK_QUEUE_SIZE"] --> D["100 (default)"]
        E["TASK_TIMEOUT"] --> F["300 seconds"]
        G["DASHSCOPE_API_KEY"] --> H["prompt enhancement"]
    end
    
    subgraph "Runtime Parameters"
        I["aspect_ratio"] --> J["get_image_size()"]
        K["guidance_scale"] --> L["true_cfg_scale"]
        M["num_inference_steps"] --> N["diffusion steps"]
        O["seed"] --> P["torch.Generator"]
    end
    
    subgraph "Hardware Configuration"
        B --> Q["MultiGPUManager"]
        Q --> R["GPUWorker instances"]
    end
    
    J --> S["width, height"]
    L --> T["DiffusionPipeline"]
    N --> T
    P --> T
    S --> T
```

**Configuration Flow**
Sources: src/examples/demo.py:25-27, src/examples/demo.py:316-329

## Web Interface Implementation

The Gradio interface provides a production-ready web application with comprehensive controls:

### Interface Components

The web interface defined in [src/examples/demo.py:433-511]() includes:

- **Prompt Input**: Text input with support for both Chinese and English [src/examples/demo.py:442-447]()
- **Advanced Settings**: Collapsible accordion with generation parameters [src/examples/demo.py:452-492]()
- **Aspect Ratio Selection**: Radio buttons for common aspect ratios [src/examples/demo.py:471-475]()
- **Example Gallery**: Pre-defined examples with multilingual support [src/examples/demo.py:414-424]()

### Progress Tracking

The system implements sophisticated progress tracking through callback mechanisms:

- **Task Submission**: Initial progress update during queue submission [src/examples/demo.py:368]()
- **GPU Processing**: Step-by-step progress during diffusion [src/examples/demo.py:72-74]()
- **Result Processing**: Final progress updates during image saving [src/examples/demo.py:384-389]()

Sources: src/examples/demo.py:331-396, src/examples/demo.py:433-511

## Error Handling and Resource Management

Both examples implement comprehensive error handling and resource management:

### Graceful Degradation

The multi-GPU demo provides multiple fallback mechanisms:

- **GPU Manager Initialization**: Falls back to error image if initialization fails [src/examples/demo.py:349-354]()
- **Task Timeout**: Implements configurable timeout with cleanup [src/examples/demo.py:239-242]()
- **Queue Management**: Handles full queues and worker failures [src/examples/demo.py:251-253]()

### Resource Cleanup

The demo implements proper cleanup procedures:

- **Signal Handling**: Registers handlers for SIGINT and SIGTERM [src/examples/demo.py:527-528]()
- **Process Management**: Ensures worker processes are properly terminated [src/examples/demo.py:281-285]()
- **Memory Management**: Implements device-specific memory management [src/examples/demo.py:78]()

Sources: src/examples/demo.py:514-538, src/examples/demo.py:268-286

## Running the Examples

### Basic Example Execution

The basic example can be run directly with minimal setup:

1. Install dependencies (diffusers, torch)
2. Ensure CUDA availability
3. Set DASHSCOPE_API_KEY environment variable for prompt enhancement
4. Execute script: `python src/examples/generate_w_prompt_enhance.py`

### Multi-GPU Demo Deployment

The web demo requires additional configuration:

1. Set environment variables: `NUM_GPUS_TO_USE`, `TASK_QUEUE_SIZE`, `TASK_TIMEOUT`
2. Ensure sufficient GPU memory for multiple pipeline instances
3. Configure network access for web interface
4. Launch with: `python src/examples/demo.py`

The demo automatically binds to `0.0.0.0` as configured in [src/examples/demo.py:531](), making it accessible across the network.

Sources: src/examples/generate_w_prompt_enhance.py:1-32, src/examples/demo.py:513-537

---

