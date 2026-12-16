<!-- source: DeepWiki mcp.deepwiki.com · repo hacksider/Deep-Live-Cam · page 4 Technical Architecture · fetched 2026-11-19 -->

# Technical Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/core.py](modules/core.py)
- [modules/processors/frame/core.py](modules/processors/frame/core.py)

</details>



## Purpose and Scope

This document provides an in-depth technical overview of Deep-Live-Cam's system architecture, describing how components are organized, how they interact, and the fundamental design patterns employed throughout the codebase. This page serves as the entry point for understanding the technical implementation details.

For detailed information about specific subsystems, refer to the child pages:
- [System Architecture Overview](#4.1)
- [Application Lifecycle and Entry Points](#4.2)
- [Configuration and State Management](#4.3)
- [User Interface System](#4.4)
- [Processing Pipeline Architecture](#4.5)
- [Face Detection and Analysis](#4.6)
- [Face Swapping Implementation](#4.7)
- [Face Enhancement System](#4.8)
- [Face Masking Techniques](#4.9)
- [Video Capture and I/O](#4.10)
- [Hardware Acceleration](#4.11)
- [NSFW Content Filtering](#4.12)
- [Internationalization System](#4.13)

---

## System Architecture Overview

Deep-Live-Cam employs a five-layer architecture designed to support multiple operational modes (image, video, webcam), hardware acceleration backends, and modular processing pipelines.

### Architectural Layers

```mermaid
graph TB
    subgraph Layer1["Entry Layer"]
        run_py["run.py"]
    end
    
    subgraph Layer2["Application Core Layer"]
        parse_args["core.parse_args()"]
        start_fn["core.start()"]
        destroy_fn["core.destroy()"]
        globals_mod["modules.globals"]
        metadata_mod["modules.metadata"]
    end
    
    subgraph Layer3["User Interface Layer"]
        ui_init["modules.ui"]
    end
    
    subgraph Layer4["Processing Pipeline Layer"]
        get_frame_processors["frame.core.get_frame_processors_modules()"]
        process_video["frame.core.process_video_in_memory()"]
        multi_process["frame.core.multi_process_frame()"]
    end
    
    subgraph Layer5["Analysis & Utilities Layer"]
        get_one_face["face_analyser.get_one_face()"]
        extract_frames["utilities.extract_frames()"]
        create_video["utilities.create_video()"]
        restore_audio["utilities.restore_audio()"]
    end
    
    run_py --> parse_args
    parse_args --> globals_mod
    parse_args --> ui_init
    get_frame_processors --> process_video
    process_video --> multi_process
```

**Sources:** [modules/core.py:40-113](), [modules/globals.py:1-73](), [modules/processors/frame/core.py:32-56](), [modules/utilities.py:30]()

---

## Module Organization

The codebase is organized into a `modules` package containing specialized subsystems.

### Core Module Structure

```mermaid
graph LR
    subgraph modules["modules/"]
        core_mod["core.py"]
        globals_mod["globals.py"]
        ui_mod["ui.py"]
        metadata_mod["metadata.py"]
        
        subgraph processors["processors/"]
            subgraph frame_proc["frame/"]
                frame_core["core.py"]
            end
        end
        
        face_analyser_mod["face_analyser.py"]
        utilities_mod["utilities.py"]
    end
    
    core_mod --> globals_mod
    core_mod --> ui_mod
    core_mod --> frame_core
```

**Sources:** [modules/core.py:26-31](), [modules/processors/frame/core.py:1-30]()

### Key Module Responsibilities

| Module | Primary Responsibility | Key Functions/Classes |
|--------|------------------------|----------------------|
| `modules/core.py` | Application lifecycle, CLI parsing, resource management | `parse_args()` [modules/core.py:40](), `suggest_max_memory()` [modules/core.py:59]() |
| `modules/globals.py` | Global state repository, configuration variables | `source_path`, `target_path`, `execution_providers`, `source_target_map`, `fp_ui` |
| `modules/processors/frame/core.py` | Frame processor orchestration | `load_frame_processor_module()` [modules/core.py:32](), `get_frame_processors_modules()` [modules/core.py:48](), `multi_process_frame()` [modules/core.py:84](), `process_video_in_memory()` [modules/core.py:118]() |
| `modules/utilities.py` | FFmpeg operations, file management | `extract_frames()`, `create_video()`, `restore_audio()`, `create_temp()`, `clean_temp()` [modules/core.py:30]() |

**Sources:** [modules/core.py:40-113](), [modules/processors/frame/core.py:32-118](), [modules/utilities.py:30]()

---

## Execution Flow

The application follows a defined execution flow from initialization through processing to cleanup.

### Application Lifecycle Execution Flow

```mermaid
graph TD
    start["Application Start"] --> parse_args_call["core.parse_args()"]
    parse_args_call --> populate_globals["Populate modules.globals"]
    populate_globals --> headless_check{"headless check"}
    headless_check -->|"True"| start_direct["core.start()"]
    headless_check -->|"False"| ui_init["ui init"]
```

**Sources:** [modules/core.py:40-113]()

---

## State Management Architecture

Deep-Live-Cam uses a centralized state management pattern through `modules.globals`, which acts as a single source of truth for all configuration and runtime state.

### Global State Variables

```mermaid
graph TB
    subgraph globals_mod["modules/globals.py"]
        subgraph paths_group["Paths"]
            source_path["source_path"]
            target_path["target_path"]
            output_path["output_path"]
        end
        
        subgraph system_group["System"]
            execution_providers["execution_providers"]
            execution_threads["execution_threads"]
            max_memory["max_memory"]
        end
    end
```

**Sources:** [modules/globals.py:1-73]()

---

## Frame Processor Architecture

Frame processors implement a plugin-like architecture allowing modular addition of processing capabilities. Each processor must implement a standard interface defined in `modules/processors/frame/core.py` including `pre_check`, `pre_start`, `process_frame`, `process_image`, and `process_video` [modules/processors/frame/core.py:17-23]().

**Allowed Processors:**
- `face_swapper`: The primary engine for swapping source faces onto targets [modules/processors/frame/core.py:26]().
- `face_enhancer`: Uses GFPGAN for facial restoration [modules/processors/frame/core.py:27]().
- `face_enhancer_gpen256`: GPEN model variant with 256px resolution [modules/processors/frame/core.py:28]().
- `face_enhancer_gpen512`: GPEN model variant with 512px resolution [modules/processors/frame/core.py:29]().

**Sources:** [modules/processors/frame/core.py:17-30]()

---

## Hardware Acceleration Architecture

The system supports multiple execution providers for hardware acceleration, managed through ONNX Runtime and PyTorch.

### Supported Execution Providers

| Provider | Hardware | Logic Site |
|----------|----------|------------|
| **CUDAExecutionProvider** | NVIDIA GPU | [modules/core.py:4-5]() |
| **ROCMExecutionProvider** | AMD GPU | [modules/core.py:32-34]() |
| **CPUExecutionProvider** | Any CPU | [modules/core.py:60]() |

**Sources:** [modules/core.py:4-5](), [modules/core.py:32-34](), [modules/core.py:60]()

---

## Resource Management

The system implements platform-specific resource management to optimize performance and prevent memory issues.

1. **Thread Optimization**: Sets `OMP_NUM_THREADS` to `6` prior to PyTorch imports when execution providers are detected [modules/core.py:4-5]().
2. **Log Level Minimization**: Reduces TensorFlow log verbosity via `TF_CPP_MIN_LOG_LEVEL` [modules/core.py:7]().
3. **ROCm Handling**: Explicitly deletes torch references when ROCm execution providers are targeted [modules/core.py:32-34]().
4. **Memory Limits**: Users can specify `max_memory` via argument parsing to cap RAM usage [modules/core.py:59]().

**Sources:** [modules/core.py:4-7](), [modules/core.py:32-34](), [modules/core.py:59]()

---

## Temporary File Management

The system uses utility functions for video processing to manage individual frames and cleanup operations.

- **Extraction & Creation**: Frames are managed using `extract_frames()` and `create_video()` [modules/core.py:30]().
- **Cleanup**: Workspace files are handled via `clean_temp()` [modules/core.py:30]().

**Sources:** [modules/core.py:30]()

---

