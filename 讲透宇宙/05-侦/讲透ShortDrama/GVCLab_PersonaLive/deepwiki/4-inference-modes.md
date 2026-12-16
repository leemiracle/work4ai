<!-- source: DeepWiki mcp.deepwiki.com · repo GVCLab/PersonaLive · page 4 Inference Modes · fetched 2026-11-12 -->

# Inference Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



## Purpose and Scope

This document provides an overview of PersonaLive's two operational modes: **offline** batch video generation and **online** real-time streaming. It explains the architectural differences, entry points, and how configuration parameters control pipeline behavior. For detailed usage instructions, see [Offline Inference](#4.1) and [Online Inference](#4.2). For performance optimization strategies including xformers and TensorRT, see [Acceleration and Optimization](#4.3).

---

## Mode Overview

PersonaLive supports two distinct inference modes designed for different use cases:

| Mode | Purpose | Input Source | Output Format | Latency Requirements |
|------|---------|--------------|---------------|---------------------|
| **Offline** | Batch video generation | Pre-recorded video files | Fixed-length video file (MP4) | None (post-processing) |
| **Online** | Real-time animation | Live webcam stream | Continuous WebSocket stream | Low (<100ms target) |

Both modes use the same core PersonaLive models but differ in their pipeline implementations, memory management strategies, and I/O handling. Offline mode processes complete videos in a single run, while online mode maintains persistent model state and processes frames incrementally as they arrive from a webcam.

**Sources:** [README.md:96-153]()

---

## Entry Points and Code Organization

### Offline Mode Entry Point

The offline mode is invoked through `inference_offline.py`, which loads configuration from `configs/personalive_offline.yaml` and instantiates one of two pipeline classes based on the `stream_gen` parameter:

```mermaid
graph TB
    User["User Invocation"]
    Script["inference_offline.py"]
    Config["configs/personalive_offline.yaml"]
    
    subgraph "Pipeline Selection"
        StreamParam["stream_gen parameter"]
        StandardPipe["Pose2VideoPipeline<br/>(src/pipelines/pipeline_pose2vid.py)"]
        StreamPipe["Pose2VideoPipeline_Stream<br/>(src/pipelines/pipeline_pose2vid_stream.py)"]
    end
    
    subgraph "Wrapper Layer"
        Wrapper["PersonaLive<br/>(src/wrapper.py)"]
    end
    
    subgraph "Output"
        VideoFile["output/results/video.mp4"]
    end
    
    User --> Script
    Script --> Config
    Config --> StreamParam
    
    StreamParam -->|"stream_gen=False"| StandardPipe
    StreamParam -->|"stream_gen=True"| StreamPipe
    
    StandardPipe --> Wrapper
    StreamPipe --> Wrapper
    
    Wrapper --> VideoFile
```

**Diagram: Offline Mode Architecture and Code Entities**

The `Pose2VideoPipeline` class loads the entire driving video into memory and processes all frames in sequence. The `Pose2VideoPipeline_Stream` variant uses a sliding window approach to reduce peak memory consumption, enabling generation of longer videos on GPUs with limited VRAM (e.g., 12GB).

**Sources:** [README.md:96-113](), [inference_offline.py]()

---

### Online Mode Entry Point

The online mode is invoked through `inference_online.py`, which starts a FastAPI server and selects a wrapper implementation based on the `--acceleration` command-line argument:

```mermaid
graph TB
    User["User Invocation"]
    Script["inference_online.py"]
    AccelArg["--acceleration argument"]
    
    subgraph "Server Layer"
        FastAPI["FastAPI Server<br/>(inference_online.py)"]
        WSEndpoint["/api/ws/{user_id}<br/>WebSocket Endpoint"]
    end
    
    subgraph "Pipeline Layer"
        ConfigOnline["configs/personalive_online.yaml"]
        
        subgraph "Acceleration Paths"
            PathNone["vid2vid.py<br/>Pipeline class"]
            PathXF["vid2vid.py<br/>Pipeline class"]
            PathTRT["vid2vid_trt.py<br/>Pipeline class"]
        end
    end
    
    subgraph "Wrapper Selection"
        WrapperStd["PersonaLive<br/>(src/wrapper.py)"]
        WrapperTRT["PersonaLive_TRT<br/>(src/wrapper_trt.py)"]
    end
    
    subgraph "Process Management"
        GenProc["generate_process<br/>(daemon process)"]
    end
    
    User --> Script
    Script --> AccelArg
    Script --> FastAPI
    
    FastAPI --> ConfigOnline
    FastAPI --> WSEndpoint
    
    AccelArg -->|"none"| PathNone
    AccelArg -->|"xformers"| PathXF
    AccelArg -->|"tensorrt"| PathTRT
    
    PathNone --> WrapperStd
    PathXF --> WrapperStd
    PathTRT --> WrapperTRT
    
    WrapperStd --> GenProc
    WrapperTRT --> GenProc
    
    GenProc --> WSEndpoint
```

**Diagram: Online Mode Architecture and Acceleration Selection**

The `Pipeline` class in `vid2vid.py` or `vid2vid_trt.py` manages multiprocessing, maintaining separate input/output queues for each connected user. The `generate_process` function runs as a daemon process, pulling frames from the input queue, processing them through the PersonaLive wrapper, and pushing results to the output queue. The FastAPI server mediates WebSocket communication between the browser and these queues.

**Sources:** [README.md:115-153](), [inference_online.py]()

---

## Configuration System

Both inference modes are controlled by YAML configuration files that specify model paths, inference parameters, and pipeline behavior:

| Configuration File | Mode | Key Parameters |
|-------------------|------|----------------|
| `configs/personalive_offline.yaml` | Offline | `stream_gen`, `num_frames`, `use_xformers`, `reference_image_path`, `driving_video_path` |
| `configs/personalive_online.yaml` | Online | `acceleration`, `num_frames`, `motion_bank_threshold`, `port` |

### Critical Configuration Parameters

**Offline Mode Parameters:**

- `stream_gen` (boolean): Enables `Pose2VideoPipeline_Stream` for memory-efficient processing. Default: `True`
- `num_frames` (integer): Number of frames to generate per window. Default: 16
- `use_xformers` (boolean): Enables xformers memory-efficient attention. Default: `True`

**Online Mode Parameters:**

- `acceleration` (string): Selection of wrapper implementation. Options: `"none"`, `"xformers"`, `"tensorrt"`
- `motion_bank_threshold` (float): Distance threshold for triggering history keyframe updates. Default: 0.5
- `port` (integer): FastAPI server port. Default: 7860

Command-line arguments can override configuration file values. For example, `python inference_offline.py -L 200 --stream_gen False` overrides the frame limit and disables streaming.

**Sources:** [README.md:100-113](), [README.md:150-152]()

---

## Pipeline Implementation Differences

### Offline Pipeline Characteristics

The offline pipeline implementations (`Pose2VideoPipeline` and `Pose2VideoPipeline_Stream`) follow a synchronous processing model:

1. Load complete driving video from disk
2. Extract pose keypoints for all frames upfront
3. Process frames sequentially or in sliding windows
4. Accumulate all output frames
5. Write final video file to disk

The standard `Pose2VideoPipeline` loads all frames into memory simultaneously, requiring peak VRAM proportional to video length. The `Pose2VideoPipeline_Stream` variant processes frames in overlapping windows, maintaining only the current window in VRAM at any time. This enables generation of videos exceeding 1000 frames on 12GB GPUs.

### Online Pipeline Characteristics

The online pipeline implementations (`Pipeline` in `vid2vid.py` or `vid2vid_trt.py`) follow an asynchronous streaming model:

1. Initialize persistent model state on GPU
2. Wait for frames to arrive via input queue
3. Process each frame immediately upon arrival
4. Push results to output queue without accumulation
5. Maintain state indefinitely for continuous streaming

The multiprocessing architecture isolates the compute-heavy generation loop from the FastAPI server, preventing blocking. Each user session gets dedicated input/output queues, enabling concurrent multi-user support with shared GPU resources. The daemon process automatically terminates when the parent server exits.

**Sources:** [inference_offline.py](), [inference_online.py](), [webcam/vid2vid.py](), [webcam/vid2vid_trt.py]()

---

## Choosing an Inference Mode

The following decision matrix guides mode selection based on use case requirements:

```mermaid
graph TD
    Start["Use Case Requirements"]
    
    Q1{"Real-time<br/>interaction<br/>needed?"}
    Q2{"Input<br/>source?"}
    Q3{"VRAM<br/>constraint?"}
    
    ModeOnline["Online Mode<br/>inference_online.py"]
    ModeOfflineStd["Offline Standard<br/>stream_gen=False"]
    ModeOfflineStream["Offline Streaming<br/>stream_gen=True"]
    
    UseWebcam["Use webcam feed"]
    UseVideoFile["Use pre-recorded video"]
    
    Start --> Q1
    
    Q1 -->|"Yes"| UseWebcam
    Q1 -->|"No"| Q2
    
    UseWebcam --> ModeOnline
    
    Q2 -->|"Webcam"| ModeOnline
    Q2 -->|"Video file"| Q3
    
    Q3 -->|"< 12GB"| ModeOfflineStream
    Q3 -->|"> 12GB"| ModeOfflineStd
```

**Diagram: Mode Selection Decision Tree**

### Mode Comparison Table

| Aspect | Offline Standard | Offline Streaming | Online |
|--------|-----------------|-------------------|--------|
| **Script** | `inference_offline.py` | `inference_offline.py --stream_gen True` | `inference_online.py` |
| **Memory Usage** | High (all frames) | Low (windowed) | Low (single frame) |
| **Processing Speed** | Full GPU batch | Slightly slower | Frame-by-frame |
| **Max Video Length** | Limited by VRAM | Unlimited | Unlimited |
| **Latency** | N/A | N/A | ~50-100ms target |
| **Output** | Single video file | Single video file | WebSocket stream |
| **Use Case** | High-quality batch | Long video on limited VRAM | Live streaming, webcam |

**Sources:** [README.md:96-153]()

---

## Memory and Performance Considerations

### VRAM Requirements

All modes require approximately 12GB VRAM for the base models. Memory consumption varies based on configuration:

- **Offline Standard**: Peak VRAM = `base_models + (num_frames * frame_memory)`
- **Offline Streaming**: Peak VRAM = `base_models + (window_size * frame_memory)` (constant)
- **Online**: Peak VRAM = `base_models + single_frame_memory` (constant)

### Acceleration Impact

The `--acceleration` parameter (online mode) and `--use_xformers` flag (offline mode) affect memory and speed:

| Acceleration | Memory Reduction | Speed Improvement | Compatibility |
|--------------|------------------|-------------------|---------------|
| `none` | Baseline | Baseline | All GPUs (RTX 50-series) |
| `xformers` | ~20% | ~10% | Most GPUs (not RTX 50-series) |
| `tensorrt` | ~5% | ~2x | All GPUs (requires local build) |

TensorRT provides the largest speed improvement but requires running `torch2trt.py` to build device-specific engine files (~20 minutes). xformers offers moderate memory savings with minimal setup but is incompatible with Blackwell architecture (RTX 50-series).

**Sources:** [README.md:109-113](), [README.md:125-148]()

---

## Command-Line Interface Summary

### Offline Mode CLI

```bash
# Basic usage
python inference_offline.py

# With parameters
python inference_offline.py \
    -L 200 \
    --stream_gen True \
    --use_xformers True \
    --reference_image path/to/image.png \
    --driving_video path/to/video.mp4
```

**Key Parameters:**
- `-L`: Maximum number of frames to generate (overrides config)
- `--stream_gen`: Enable streaming pipeline for memory efficiency
- `--use_xformers`: Enable xformers attention (disable for RTX 50-series)
- `--reference_image`: Path to reference portrait
- `--driving_video`: Path to driving video

### Online Mode CLI

```bash
# Basic usage (select one acceleration mode)
python inference_online.py --acceleration none
python inference_online.py --acceleration xformers
python inference_online.py --acceleration tensorrt

# Server will start at http://0.0.0.0:7860
```

**Key Parameters:**
- `--acceleration`: Wrapper selection (`none`, `xformers`, or `tensorrt`)

The online mode does not accept video/image paths via CLI; these are provided through the WebUI upload interface after the server starts.

**Sources:** [README.md:96-113](), [README.md:149-153]()

---

