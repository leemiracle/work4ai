<!-- source: DeepWiki mcp.deepwiki.com · repo GVCLab/PersonaLive · page 8 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



## Purpose and Scope

This guide is intended for developers who want to understand, modify, or extend the PersonaLive codebase. It provides an overview of the repository structure, key architectural patterns, development workflows, and extension points. This page serves as a starting point for technical contributors.

For detailed information about specific subsystems:
- **Project structure and code organization**: See [Project Structure](#8.1)
- **Dependencies and technology stack**: See [Dependencies and Technology Stack](#8.2)
- **Adding features or custom models**: See [Extending the System](#8.3)

For information about configuration and parameters, see [Configuration](#7). For understanding the architecture from a user perspective, see [System Architecture](#3).

---

## Development Workflow Overview

PersonaLive development follows a modular architecture where components are loosely coupled through well-defined interfaces. The typical development workflow involves:

1. **Environment Setup**: Installing dependencies and downloading weights
2. **Local Testing**: Running offline inference to validate changes
3. **Optimization**: Converting models to ONNX/TensorRT if needed
4. **Integration Testing**: Testing online inference and web UI
5. **Deployment**: Building frontend and starting services

```mermaid
graph TB
    subgraph "Development Cycle"
        Setup["1. Environment Setup<br/>conda, pip, weights"]
        Code["2. Code Changes<br/>src/, pipelines/"]
        TestOffline["3. Test Offline<br/>inference_offline.py"]
        TestOnline["4. Test Online<br/>inference_online.py"]
        Optimize["5. Optimize (Optional)<br/>torch2trt.py"]
        Deploy["6. Deploy<br/>web_start.sh"]
    end
    
    Setup --> Code
    Code --> TestOffline
    TestOffline --> TestOnline
    TestOnline --> Optimize
    Optimize --> Deploy
    Deploy -.iterate.-> Code
    
    TestOffline -.bugs.-> Code
    TestOnline -.bugs.-> Code
```

**Sources**: [README.md:40-175]()

---

## Repository Structure

The PersonaLive repository is organized into logical modules with clear separation of concerns:

```
PersonaLive/
├── configs/              # Configuration files (YAML)
├── src/                  # Core model wrappers and utilities
├── pipelines/            # Video generation pipelines
├── webcam/               # Web interface (FastAPI + Svelte)
│   ├── frontend/         # Svelte UI components
│   └── util.py           # WebSocket and queue management
├── tools/                # Utility scripts (download_weights.py)
├── pretrained_weights/   # Model storage directory
├── inference_offline.py  # Offline batch processing entry point
├── inference_online.py   # Online real-time entry point
└── torch2trt.py         # TensorRT conversion script
```

### Key Entry Points

The codebase has four primary entry points for different use cases:

| Entry Point | Purpose | Target User |
|-------------|---------|-------------|
| `inference_offline.py` | Batch video generation | Users, developers testing changes |
| `inference_online.py` | Real-time web streaming | End users, integration testing |
| `torch2trt.py` | Model optimization | Performance-focused developers |
| `tools/download_weights.py` | Weight management | First-time setup, CI/CD |

**Sources**: [README.md:40-175]()

---

## Code Organization Patterns

### Separation of Concerns

PersonaLive uses a layered architecture where each layer has specific responsibilities:

```mermaid
graph TB
    subgraph "Entry Layer"
        InfOffline["inference_offline.py<br/>CLI argument parsing<br/>Config loading"]
        InfOnline["inference_online.py<br/>FastAPI server<br/>WebSocket management"]
    end
    
    subgraph "Pipeline Layer"
        P2V["pipelines/pose2video_pipeline.py<br/>Pose2VideoPipeline class<br/>Batch processing logic"]
        V2V["pipelines/vid2vid.py<br/>Pipeline class<br/>Real-time processing"]
        V2VTRT["pipelines/vid2vid_trt.py<br/>Pipeline class (TensorRT)<br/>Optimized processing"]
    end
    
    subgraph "Wrapper Layer"
        WrapperPT["src/wrapper.py<br/>PersonaLive class<br/>PyTorch inference"]
        WrapperTRT["src/wrapper_trt.py<br/>PersonaLive class<br/>TensorRT inference"]
    end
    
    subgraph "Model Layer"
        Models["Model Components<br/>VAE, UNet, MotEncoder<br/>PoseGuider, CLIP"]
    end
    
    subgraph "Utility Layer"
        Config["configs/<br/>OmegaConf YAML"]
        Utils["webcam/util.py<br/>Queue, WebSocket utils"]
        Tools["tools/<br/>download_weights.py"]
    end
    
    InfOffline --> P2V
    InfOnline --> V2V
    InfOnline --> V2VTRT
    
    P2V --> WrapperPT
    V2V --> WrapperPT
    V2VTRT --> WrapperTRT
    
    WrapperPT --> Models
    WrapperTRT --> Models
    
    InfOffline --> Config
    InfOnline --> Config
    V2V --> Utils
    V2VTRT --> Utils
```

**Sources**: [README.md:96-159]()

### Interface Design Principle

PersonaLive uses consistent interfaces across similar components:

1. **Pipeline Interface**: All pipeline classes expose `__init__()`, setup methods, and generation methods
2. **Wrapper Interface**: Both `src/wrapper.py` and `src/wrapper_trt.py` implement the same high-level API
3. **Configuration Interface**: All scripts load configuration via OmegaConf from YAML files

This consistency allows swapping implementations (e.g., PyTorch ↔ TensorRT) without changing calling code.

---

## Key Code Entities and Their Roles

### Core Classes

```mermaid
graph LR
    subgraph "Pipeline Classes"
        P2V["Pose2VideoPipeline<br/>(pose2video_pipeline.py)"]
        P2VS["Pose2VideoPipeline_Stream<br/>(pose2video_pipeline.py)"]
        PipelineV2V["Pipeline<br/>(vid2vid.py)"]
        PipelineTRT["Pipeline<br/>(vid2vid_trt.py)"]
    end
    
    subgraph "Wrapper Classes"
        PLWrapper["PersonaLive<br/>(wrapper.py)"]
        PLWrapperTRT["PersonaLive<br/>(wrapper_trt.py)"]
    end
    
    subgraph "Model Components"
        VAE["AutoencoderKL"]
        RUNet["ReferenceUNet2DConditionModel"]
        DUNet["UNet3DConditionModel"]
        MotEnc["MotEncoder"]
        PoseG["PoseGuider"]
        CLIP["CLIPVisionModelWithProjection"]
    end
    
    P2V --> PLWrapper
    P2VS --> PLWrapper
    PipelineV2V --> PLWrapper
    PipelineTRT --> PLWrapperTRT
    
    PLWrapper --> VAE
    PLWrapper --> RUNet
    PLWrapper --> DUNet
    PLWrapper --> MotEnc
    PLWrapper --> PoseG
    PLWrapper --> CLIP
    
    PLWrapperTRT --> VAE
    PLWrapperTRT --> MotEnc
    PLWrapperTRT --> PoseG
    PLWrapperTRT --> CLIP
    PLWrapperTRT -.TensorRT Engine.-> RUNet
    PLWrapperTRT -.TensorRT Engine.-> DUNet
```

**Sources**: Inferred from system diagrams and [README.md:66-94]()

### Multiprocessing Architecture

PersonaLive uses Python's `multiprocessing` module for concurrent execution in online mode:

```mermaid
graph TB
    subgraph "Main Process"
        FastAPI["FastAPI Server<br/>inference_online.py"]
        ConnMgr["ConnectionManager<br/>Per-user queues"]
        PredLoop["prediction_loop()<br/>Background thread"]
    end
    
    subgraph "Worker Process (per user)"
        GenProc["generate_process()<br/>Daemon process"]
        PLModel["PersonaLive model<br/>GPU inference"]
        
        GenProc --> PLModel
    end
    
    subgraph "Communication"
        InputQ["input_queue<br/>multiprocessing.Queue"]
        OutputQ["output_queue<br/>multiprocessing.Queue"]
        EventReset["event_reset<br/>multiprocessing.Event"]
        EventFuse["event_fuse<br/>multiprocessing.Event"]
    end
    
    FastAPI --> ConnMgr
    ConnMgr --> PredLoop
    
    PredLoop --> InputQ
    InputQ --> GenProc
    GenProc --> OutputQ
    OutputQ --> PredLoop
    
    FastAPI --> EventReset
    FastAPI --> EventFuse
    EventReset --> GenProc
    EventFuse --> GenProc
```

This architecture enables:
- **Isolation**: Each user's processing runs in a separate process
- **Non-blocking**: Main server remains responsive while workers process frames
- **Resource management**: GPU memory is allocated per-process
- **Graceful shutdown**: Events coordinate clean termination

**Sources**: Inferred from system diagrams

---

## Configuration Management

PersonaLive uses OmegaConf for hierarchical configuration management:

### Configuration Files

| File | Purpose | Key Sections |
|------|---------|--------------|
| `configs/personalive_offline.yaml` | Offline inference settings | `data`, `pipeline`, `weight` |
| `configs/personalive_online.yaml` | Online inference settings | `data`, `pipeline`, `weight`, `server` |

### Configuration Loading Pattern

All entry points follow this pattern:

1. Load base configuration from YAML
2. Override with command-line arguments
3. Pass to pipeline constructors

```python
# Typical pattern used in inference_offline.py and inference_online.py
cfg = OmegaConf.load("configs/personalive_offline.yaml")
cfg = OmegaConf.merge(cfg, OmegaConf.from_cli())
pipeline = Pose2VideoPipeline(cfg)
```

**Sources**: [README.md:97-107](), inferred from system patterns

---

## Testing and Debugging Strategies

### Local Testing Workflow

For testing model changes:

1. **Modify source files** in `src/` or `pipelines/`
2. **Run offline inference** with a short video:
   ```bash
   python inference_offline.py -L 10
   ```
3. **Inspect output** in `output/` directory
4. **Check console logs** for errors or warnings

### Debugging Online Mode

For debugging real-time inference:

1. **Start server** with verbose logging:
   ```bash
   python inference_online.py --acceleration none
   ```
2. **Open browser** to `http://localhost:7860`
3. **Check server logs** for WebSocket messages
4. **Use browser DevTools** to inspect network traffic
5. **Monitor GPU memory** with `nvidia-smi`

### Performance Profiling

To identify bottlenecks:

1. Add timing instrumentation:
   ```python
   import time
   start = time.time()
   # ... code to profile ...
   print(f"Operation took {time.time() - start:.3f}s")
   ```
2. Use PyTorch profiler for GPU operations
3. Monitor queue sizes in multiprocessing pipelines

**Sources**: [README.md:160-164](), general development practices

---

## Common Development Tasks

### Adding a New Configuration Parameter

1. Add parameter to relevant YAML file in `configs/`
2. Access in code via `cfg.section.parameter`
3. Document in configuration reference (see [Parameter Reference](#7.2))

### Modifying Model Components

1. Locate component in `src/` or model definitions
2. Make changes while preserving interface
3. Test with offline inference first
4. Rebuild TensorRT engines if affected: `python torch2trt.py`

### Extending Web Interface

1. Modify Svelte components in `webcam/frontend/src/`
2. Add API endpoints in [inference_online.py]()
3. Rebuild frontend: `source web_start.sh`
4. Test in browser

**Sources**: [README.md:40-175]()

---

## Version Control and Collaboration

### Repository Structure for Contributors

When contributing:

1. **Fork repository** on GitHub
2. **Create feature branch**: `git checkout -b feature/my-feature`
3. **Make changes** following code organization patterns
4. **Test thoroughly** using both offline and online modes
5. **Submit pull request** with clear description

### Code Style Guidelines

PersonaLive follows standard Python conventions:

- **PEP 8** for code formatting
- **Type hints** for function signatures
- **Docstrings** for public APIs
- **Clear variable names** that match domain concepts

---

## Weight Management for Developers

### Weight Directory Structure

```
pretrained_weights/
├── personalive/              # Custom PersonaLive components
│   ├── denoising_unet.pth
│   ├── motion_encoder.pth
│   ├── motion_extractor.pth
│   ├── pose_guider.pth
│   ├── reference_unet.pth
│   └── temporal_module.pth
├── sd-image-variations-diffusers/  # Base Stable Diffusion
├── sd-vae-ft-mse/                  # VAE weights
├── onnx/                           # ONNX intermediate format
└── tensorrt/                       # TensorRT optimized engines
    └── unet_work.engine
```

### Modifying Weight Loading

Weight loading logic is centralized in the wrapper classes:

- **PyTorch weights**: Loaded in [src/wrapper.py]()
- **TensorRT engines**: Loaded in [src/wrapper_trt.py]()
- **Download logic**: Implemented in [tools/download_weights.py]()

When adding new model components, update these files to handle loading.

**Sources**: [README.md:56-94]()

---

## Optimization Pipeline

### Converting Models to TensorRT

The conversion process is handled by `torch2trt.py`:

```mermaid
graph LR
    PTModel["PyTorch Model<br/>.pth files"]
    ONNX["ONNX Model<br/>pretrained_weights/onnx/"]
    TRT["TensorRT Engine<br/>pretrained_weights/tensorrt/"]
    
    PTModel -->|"torch.onnx.export()"| ONNX
    ONNX -->|"trtexec / polygraphy"| TRT
    
    TRT -.used by.-> WrapperTRT["src/wrapper_trt.py<br/>PersonaLive class"]
```

Key points for developers:

1. **Device-specific**: TensorRT engines are optimized for specific GPUs
2. **Build time**: Takes ~20 minutes on typical hardware
3. **Precision**: Uses FP16 by default for performance
4. **Compatibility**: Some operations may have slight numerical differences

**Sources**: [README.md:125-148]()

---

## Frontend Development

### Svelte Component Structure

The web frontend uses Svelte with the following key components:

| Component | File | Purpose |
|-----------|------|---------|
| Main page | `webcam/frontend/src/routes/+page.svelte` | Application shell |
| Video input | `webcam/frontend/src/lib/VideoInput.svelte` | Webcam capture |
| Image input | `webcam/frontend/src/lib/ImageInput.svelte` | Reference upload |
| Image player | `webcam/frontend/src/lib/ImagePlayer.svelte` | Result display |

### Build Process

Frontend building is automated via `web_start.sh`:

1. Install Node.js dependencies
2. Build Svelte application
3. Copy build artifacts to `webcam/frontend/build/`
4. FastAPI serves static files from build directory

**Sources**: [README.md:116-123]()

---

## Multiprocessing and Concurrency

### Queue-Based Communication

PersonaLive uses multiprocessing queues for inter-process communication:

```python
# Pattern used in vid2vid.py and vid2vid_trt.py
input_queue = multiprocessing.Queue(maxsize=max_queue_size)
output_queue = multiprocessing.Queue(maxsize=max_queue_size)

# Main process puts frames
input_queue.put(driving_frame)

# Worker process gets frames
frame = input_queue.get(timeout=1.0)

# Worker process puts results
output_queue.put(result_frame)

# Main process gets results
result = output_queue.get(timeout=1.0)
```

### Event Synchronization

Events coordinate state changes between processes:

- `event_reset`: Signals worker to clear internal state
- `event_fuse`: Signals worker to process reference image

**Sources**: Inferred from system diagrams and [README.md:160-164]()

---

## Error Handling Patterns

### Common Error Scenarios

| Error Type | Location | Handling Strategy |
|------------|----------|-------------------|
| Missing weights | Wrapper initialization | Fail fast with clear message |
| CUDA out of memory | Model inference | Use streaming strategy or xformers |
| Queue timeout | WebSocket communication | Log warning, continue processing |
| Invalid input | API endpoints | Return HTTP error with details |

### Graceful Degradation

PersonaLive implements fallbacks for robustness:

1. **TensorRT unavailable**: Falls back to PyTorch
2. **xformers unavailable**: Uses standard attention (RTX 50-series)
3. **Reference not uploaded**: Blocks streaming until provided

**Sources**: [README.md:109-114](), [README.md:160-164]()

---

## Extending for Custom Use Cases

Common extension points:

1. **Custom driving sources**: Modify input processing in pipelines
2. **Alternative pose extractors**: Replace motion extractor module
3. **Custom attention mechanisms**: Modify UNet implementations
4. **New inference modes**: Create new pipeline classes following existing patterns

For detailed guidance on extensions, see [Extending the System](#8.3).

---

## Summary

PersonaLive's codebase follows a modular, layered architecture that separates concerns and enables flexible development. Key principles:

- **Entry points** provide clear usage patterns for different modes
- **Pipelines** orchestrate high-level workflows
- **Wrappers** abstract model inference details
- **Configuration** centralizes tunable parameters
- **Multiprocessing** enables concurrent real-time processing

For detailed information about specific aspects of development:
- [Project Structure](#8.1) - Detailed directory organization
- [Dependencies and Technology Stack](#8.2) - Technology choices and rationale
- [Extending the System](#8.3) - Guidelines for adding features

**Sources**: [README.md:1-255](), system architecture diagrams

---

