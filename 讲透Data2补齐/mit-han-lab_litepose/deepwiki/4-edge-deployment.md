<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/litepose · page 4 Edge Deployment · fetched 2026-11-22 -->

# Edge Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nano_demo/README.md](nano_demo/README.md)
- [nano_demo/core/__init__.py](nano_demo/core/__init__.py)

</details>



This document provides an overview of the LitePose edge deployment system, focusing on the `nano_demo` implementation and TVM integration for real-time pose estimation on resource-constrained devices. The deployment system transforms trained PyTorch models into optimized executables capable of running efficiently on edge hardware like the Jetson Nano.

For detailed installation procedures, see [Environment Setup](#4.1). For technical implementation details of the inference processing, see [Inference Pipeline](#4.2). Training-related deployment preparation is covered in [Training System](#3).

## System Overview

The LitePose edge deployment system consists of a TVM-based compilation pipeline that converts trained models into hardware-optimized executables and a real-time inference framework designed for live pose estimation. The system achieves latencies ranging from 22-330ms on Jetson Nano hardware while maintaining competitive accuracy.

The deployment architecture separates model compilation (handled offline via TVM) from runtime inference (handled by the `nano_demo` system), enabling efficient real-time processing on edge devices with limited computational resources.

## Deployment Architecture

### High-Level System Architecture

```mermaid
graph TB
    subgraph "Model Compilation Pipeline"
        A["Trained PyTorch Model"] --> B["TVM Compilation"]
        B --> C["lite_pose_nano.tar<br/>Compiled Graph Module"]
    end
    
    subgraph "Runtime Environment"
        D["nano_demo System"] --> E["get_model_executor()"]
        E --> F["GraphModule Initialization"]
        F --> G["CUDA Device Setup"]
    end
    
    subgraph "Inference Pipeline"
        H["Input Frame"] --> I["process() Function"]
        I --> J["Multi-scale Processing"]
        J --> K["TVM Execution"]
        K --> L["Heatmap Parsing"]
        L --> M["Pose Visualization"]
        M --> N["Annotated Output"]
    end
    
    C --> F
    G --> K
    
    style C fill:#f9f9f9
    style F fill:#f9f9f9
    style I fill:#f9f9f9
```

**TVM Integration Flow**

```mermaid
graph LR
    subgraph "PyTorch Domain"
        A["torch.Tensor Input"] --> B["torch_to_dlpack()"]
    end
    
    subgraph "TVM Domain" 
        B --> C["tvm.nd.from_dlpack()"]
        C --> D["gmod.set_input()"]
        D --> E["gmod.run()"]
        E --> F["gmod.get_output()"]
        F --> G["output.to_dlpack()"]
    end
    
    subgraph "PyTorch Domain"
        G --> H["torch_from_dlpack()"]
        H --> I["torch.Tensor Output"]
    end
    
    style D fill:#f9f9f9
    style E fill:#f9f9f9
```

Sources: [nano_demo/core/__init__.py:83-103](), [nano_demo/core/__init__.py:93-101]()

## Key Components

### Model Executor System

The model executor provides the core interface between PyTorch tensors and the TVM-compiled model. The `get_model_executor()` function initializes the TVM runtime and returns an executor function that handles tensor conversion and model inference.

| Component | Function | Location |
|-----------|----------|----------|
| Model Loading | Downloads and loads compiled TVM module | `get_model_executor()` |
| Device Setup | Initializes CUDA device context | `tvm.cuda()` |
| Tensor Conversion | Converts between PyTorch and TVM formats | `torch_to_dlpack()`, `torch_from_dlpack()` |
| Graph Execution | Runs inference on TVM GraphModule | `gmod.run()` |

The executor function signature handles the conversion automatically:

```python
def executor(input: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]
```

Sources: [nano_demo/core/__init__.py:83-103]()

### Processing Pipeline

The `process()` function orchestrates the complete inference pipeline, handling multi-scale processing, pose parsing, and result visualization. It integrates several specialized components:

**Core Processing Components:**

```mermaid
graph TD
    A["process() Entry Point"] --> B["HeatmapParser Initialization"]
    A --> C["Image Preprocessing"]
    C --> D["get_multi_scale_size()"]
    D --> E["Multi-scale Loop"]
    E --> F["resize_align_multi_scale()"]
    F --> G["transforms Normalization"]
    G --> H["get_multi_stage_outputs()"]
    H --> I["aggregate_results()"]
    I --> J["parser.parse()"]
    J --> K["get_annotated_image()"]
    K --> L["Annotated Output"]
    
    style A fill:#f9f9f9
    style H fill:#f9f9f9
    style J fill:#f9f9f9
```

Sources: [nano_demo/core/__init__.py:35-80](), [nano_demo/core/__init__.py:14-21]()

### Configuration Management

The deployment system uses a pickled configuration object that adapts training configurations for inference requirements. The `get_cfg()` function loads and modifies these settings:

| Parameter | Training Value | Inference Value | Purpose |
|-----------|----------------|-----------------|---------|
| `INPUT_SIZE` | Variable | 448 | Fixed input resolution |
| `OUTPUT_SIZE` | Variable | [112, 224] | Multi-resolution outputs |
| `FLIP_TEST` | True | False | Disable augmentation for speed |
| `ADJUST` | True | False | Disable post-processing |
| `REFINE` | True | False | Disable refinement for speed |

Sources: [nano_demo/core/__init__.py:106-116]()

## Model Compilation and Distribution

### TVM Compilation Process

The system uses pre-compiled TVM modules distributed through HuggingFace Hub. The compilation process (handled offline) converts PyTorch models into optimized graph representations:

```mermaid
graph LR
    A["PyTorch Model"] --> B["TVM Relay IR"]
    B --> C["Graph Optimization"]
    C --> D["CUDA Code Generation"]
    D --> E["ARM Code Generation"]
    E --> F["lite_pose_nano.tar"]
    F --> G["HuggingFace Distribution"]
    
    style F fill:#f9f9f9
```

### Runtime Model Loading

The deployment system automatically downloads and loads the compiled model:

```python
# Automatic model download from HuggingFace
wget.download('https://huggingface.co/mit-han-lab/litepose/resolve/main/pretrained/lite_pose_nano.tar')

# TVM module loading
lib = tvm.runtime.load_module('checkpoints/lite_pose_nano.tar')
gmod = GraphModule(lib['default'](device))
```

Sources: [nano_demo/core/__init__.py:84-91]()

## Performance Characteristics

### Hardware Optimization

The deployment system is specifically optimized for Jetson Nano hardware with CUDA acceleration. The TVM compilation targets both CUDA kernels for GPU operations and ARM-optimized code for CPU processing.

**Latency Performance:**
- Jetson Nano: 22-330ms (depending on model variant)
- Raspberry Pi: 109-1414ms 
- Mobile devices: 27-289ms

### Memory Management

The system uses DLPack for zero-copy tensor sharing between PyTorch and TVM, minimizing memory overhead during inference. The `device.sync()` call ensures proper GPU synchronization.

Sources: [nano_demo/core/__init__.py:94-98]()

## Integration Points

The edge deployment system integrates with several core LitePose components:

| Module | Integration Point | Purpose |
|--------|------------------|---------|
| `fast_utils.group` | `HeatmapParser` | Pose parsing from heatmaps |
| `core.inference` | `get_multi_stage_outputs()` | Multi-scale inference |
| `utils.transforms` | `resize_align_multi_scale()` | Image preprocessing |
| `utils.vis` | `get_annotated_image()` | Result visualization |

The deployment system maintains compatibility with the training pipeline through shared utility functions while optimizing execution paths for real-time performance.

Sources: [nano_demo/core/__init__.py:14-20]()

---

