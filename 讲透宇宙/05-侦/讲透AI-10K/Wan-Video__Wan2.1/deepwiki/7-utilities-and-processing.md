<!-- source: DeepWiki mcp.deepwiki.com · repo Wan-Video/Wan2.1 · page 7 Utilities and Processing · fetched 2026-11-19 -->

# Utilities and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wan/utils/__init__.py](wan/utils/__init__.py)
- [wan/utils/vace_processor.py](wan/utils/vace_processor.py)

</details>



This section covers the video and image processing utilities and data preparation tools that support the Wan2.1 video generation system. These utilities handle media preprocessing, format conversion, sampling schedulers, and other supporting functions required by the core generation models.

For detailed coverage of the core generation models that use these utilities, see [Core Generation Models](#6). For information about configuration systems, see [Configuration System](#9.1).

## Overview

The utilities system in Wan2.1 provides essential support functions organized into two main categories:

| Category | Purpose | Key Components |
|----------|---------|----------------|
| **Video and Image Processing** | Media preprocessing, resizing, format handling | `VaceVideoProcessor`, `VaceImageProcessor` |
| **Utility Functions** | Sampling schedulers, tokenizers, mathematical operations | `FlowDPMSolverMultistepScheduler`, `FlowUniPCMultistepScheduler` |

## Utilities Architecture

The following diagram shows the core utility components and their relationships within the system:

```mermaid
graph TB
    subgraph "wan/utils"
        INIT["__init__.py"]
        VACE_PROC["vace_processor.py"]
        FM_SOLVERS["fm_solvers.py"]
        FM_UNIPC["fm_solvers_unipc.py"]
    end
    
    subgraph "Processing Classes"
        VACE_VIDEO["VaceVideoProcessor"]
        VACE_IMAGE["VaceImageProcessor"]
        PREP_SOURCE["prepare_source()"]
    end
    
    subgraph "Sampling Schedulers"
        FLOW_DPM["FlowDPMSolverMultistepScheduler"]
        FLOW_UNIPC["FlowUniPCMultistepScheduler"]
        GET_SIGMAS["get_sampling_sigmas()"]
        RETRIEVE_TS["retrieve_timesteps()"]
    end
    
    subgraph "External Dependencies"
        DECORD["decord.VideoReader"]
        PIL["PIL.Image"]
        TORCH["torch.nn.functional"]
    end
    
    INIT --> VACE_PROC
    INIT --> FM_SOLVERS
    INIT --> FM_UNIPC
    
    VACE_PROC --> VACE_VIDEO
    VACE_PROC --> VACE_IMAGE
    VACE_PROC --> PREP_SOURCE
    
    FM_SOLVERS --> FLOW_DPM
    FM_SOLVERS --> GET_SIGMAS
    FM_SOLVERS --> RETRIEVE_TS
    
    FM_UNIPC --> FLOW_UNIPC
    
    VACE_VIDEO --> DECORD
    VACE_IMAGE --> PIL
    VACE_VIDEO --> TORCH
    VACE_IMAGE --> TORCH
```

**Sources:** [wan/utils/__init__.py:1-13](), [wan/utils/vace_processor.py:1-306]()

## Processing Pipeline Flow

This diagram illustrates how data flows through the processing utilities during video generation:

```mermaid
flowchart LR
    subgraph "Input Data"
        IMG_PATH["Image Paths"]
        VID_PATH["Video Paths"]
        RAW_FRAMES["Raw Frames"]
    end
    
    subgraph "VaceImageProcessor"
        LOAD_IMG["_load_image()"]
        RESIZE_CROP_IMG["_resize_crop()"]
        IMG_PREPROC["_image_preprocess()"]
    end
    
    subgraph "VaceVideoProcessor"
        LOAD_VID["load_video_batch()"]
        GET_FRAMEID["_get_frameid_bbox()"]
        RESIZE_CROP_VID["resize_crop()"]
        VID_PREPROC["_video_preprocess()"]
    end
    
    subgraph "Sampling Utilities"
        FLOW_DPM_SCHED["FlowDPMSolverMultistepScheduler"]
        FLOW_UNIPC_SCHED["FlowUniPCMultistepScheduler"]
        SIGMAS["get_sampling_sigmas()"]
    end
    
    subgraph "Output"
        PROC_TENSORS["Processed Tensors"]
        SAMPLE_PARAMS["Sampling Parameters"]
    end
    
    IMG_PATH --> LOAD_IMG
    LOAD_IMG --> RESIZE_CROP_IMG
    RESIZE_CROP_IMG --> IMG_PREPROC
    IMG_PREPROC --> PROC_TENSORS
    
    VID_PATH --> LOAD_VID
    LOAD_VID --> GET_FRAMEID
    GET_FRAMEID --> RESIZE_CROP_VID
    RESIZE_CROP_VID --> VID_PREPROC
    VID_PREPROC --> PROC_TENSORS
    
    RAW_FRAMES --> FLOW_DPM_SCHED
    RAW_FRAMES --> FLOW_UNIPC_SCHED
    FLOW_DPM_SCHED --> SIGMAS
    FLOW_UNIPC_SCHED --> SIGMAS
    SIGMAS --> SAMPLE_PARAMS
```

**Sources:** [wan/utils/vace_processor.py:63-88](), [wan/utils/vace_processor.py:227-271](), [wan/utils/__init__.py:1-6]()

## Video and Image Processing

The video and image processing utilities handle media preprocessing tasks essential for preparing input data for the generation models. The main components include:

### VaceVideoProcessor
The `VaceVideoProcessor` class handles video loading, frame sampling, and preprocessing operations. Key features:

- **Adaptive frame sampling**: Automatically adjusts frame selection based on video duration and target sequence length
- **Dynamic resizing**: Computes optimal output dimensions while respecting sequence length constraints
- **Temporal consistency**: Maintains proper frame timing relationships during processing

**Configuration Parameters:**
- `downsample`: Spatial and temporal downsampling factors
- `min_area`/`max_area`: Constraints on spatial resolution
- `min_fps`/`max_fps`: Frame rate boundaries
- `seq_len`: Maximum sequence length for processing

### VaceImageProcessor
The `VaceImageProcessor` class manages image loading and preprocessing operations:

- **Format conversion**: Handles various image formats with automatic color space conversion
- **Adaptive scaling**: Computes optimal dimensions based on sequence length constraints
- **Batch processing**: Supports processing multiple images simultaneously

For detailed implementation coverage, see [Video and Image Processing](#7.1).

**Sources:** [wan/utils/vace_processor.py:91-272](), [wan/utils/vace_processor.py:9-89]()

## Utility Functions

The utility functions provide mathematical operations and scheduling algorithms required by the generation models:

### Sampling Schedulers
- `FlowDPMSolverMultistepScheduler`: Multi-step DPM solver for diffusion sampling
- `FlowUniPCMultistepScheduler`: UniPC-based multistep scheduler with improved convergence
- `get_sampling_sigmas()`: Computes noise schedules for sampling processes
- `retrieve_timesteps()`: Manages timestep sequences for diffusion processes

### Support Functions
- `prepare_source()`: Prepares source video and mask data for video editing tasks
- Various tensor manipulation and format conversion utilities

For comprehensive coverage of utility functions, see [Utility Functions](#7.2).

**Sources:** [wan/utils/__init__.py:1-13](), [wan/utils/vace_processor.py:274-306]()

## Integration with Core Models

The utilities integrate seamlessly with the core generation models:

| Model | Primary Utilities Used |
|-------|----------------------|
| **WanT2V** | Sampling schedulers, tensor utilities |
| **WanI2V** | `VaceImageProcessor`, sampling schedulers |
| **WanFLF2V** | `VaceImageProcessor`, frame interpolation utilities |
| **WanVace** | `VaceVideoProcessor`, `prepare_source()` |

The utilities are designed to be modular and reusable across different generation tasks, providing consistent preprocessing and mathematical operations throughout the system.

**Sources:** [wan/utils/__init__.py:9-13]()

---

