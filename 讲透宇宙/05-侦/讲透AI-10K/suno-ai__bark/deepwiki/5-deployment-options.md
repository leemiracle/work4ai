<!-- source: DeepWiki mcp.deepwiki.com · repo suno-ai/bark · page 5 Deployment Options · fetched 2026-11-19 -->

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bark/generation.py](bark/generation.py)

</details>



This document outlines the various deployment configurations for Bark and their respective resource requirements. It covers hardware options, memory management strategies, and environment variables that affect deployment behavior. For information about performance optimization techniques, see [Performance Optimization](#5.1).

## Overview of Deployment Options

Bark offers flexible deployment configurations to accommodate various hardware setups, from high-end GPUs to CPU-only environments. The system prioritizes device selection in the following order: CUDA GPU > Apple Metal (MPS) > CPU.

```mermaid
flowchart TD
    User([User]) --> Options{"Deployment\nOptions"}
    
    Options --> FullModel["Full Model\n~12GB VRAM"]
    Options --> SmallModel["Small Model\n~8GB VRAM\nSUNO_USE_SMALL_MODELS=True"]
    Options --> CPUOffload["CPU Offload\nSUNO_OFFLOAD_CPU=True"]
    
    subgraph "Hardware Requirements"
        FullModel --> EnterpriseGPU["Enterprise GPU\n~Realtime Generation"]
        FullModel --> StandardGPU["Standard GPU\nSlower Generation"]
        SmallModel --> StandardGPU
        SmallModel --> OlderGPU["Older/Smaller GPU\n~2GB VRAM required"]
        CPUOffload --> OlderGPU
        CPUOffload --> CPU["CPU Only\nSlowest Generation"]
    end
    
    subgraph "Model Loading"
        ModelLoader["_load_model()"] --> TextModel["Text Model"]
        ModelLoader --> CoarseModel["Coarse Model"]
        ModelLoader --> FineModel["Fine Model"]
        ModelLoader --> CodecModel["EnCodec Model"]
    end
```

Sources: [bark/generation.py:80-133](), [README.md:232-241]()

## Hardware Requirements and Performance Expectations

Bark's performance varies significantly based on the available hardware:

| Hardware | VRAM Requirement | Configuration | Performance |
|----------|------------------|---------------|------------|
| Enterprise GPU | 12GB+ | Full models | Near real-time generation |
| Standard GPU | 8GB+ | Small models | Slower than real-time |
| Older/Smaller GPU | 2-8GB | Small models + CPU offload | Significantly slower |
| CPU only | N/A | Small models + CPU offload | Very slow, not recommended for production |

The PyTorch version also impacts performance. Bark performs best with:
- PyTorch 2.0+ with CUDA 11.7 or CUDA 12.0
- PyTorch nightly builds with flash attention support

Sources: [README.md:232-241](), [bark/generation.py:125-129]()

## Environment Variables for Deployment Configuration

Bark uses environment variables to control deployment behavior:

```mermaid
flowchart LR
    subgraph "Environment Variables"
        SMALL["SUNO_USE_SMALL_MODELS\nBoolean - Default: False"] --> ModelSize["Model Size Selection"]
        MPS["SUNO_ENABLE_MPS\nBoolean - Default: False"] --> DeviceSelection["Device Selection"]
        CPU["SUNO_OFFLOAD_CPU\nBoolean - Default: False"] --> MemoryManagement["Memory Management"]
    end
    
    ModelSize --> LoadModel["load_model()"]
    DeviceSelection --> GrabDevice["_grab_best_device()"]
    MemoryManagement --> ModelOffload["Model CPU Offloading"]
    
    LoadModel --> preload_models
    GrabDevice --> preload_models
    ModelOffload --> preload_models
    
    preload_models["preload_models()"] --> Generation["Generation Pipeline"]
```

Sources: [bark/generation.py:88-94](), [bark/generation.py:132-139]()

### Key Environment Variables

1. **`SUNO_USE_SMALL_MODELS`**: When set to "True", loads smaller model variants that require less VRAM.

2. **`SUNO_ENABLE_MPS`**: When set to "True", enables the use of Apple Metal Performance Shaders for Mac users with Apple Silicon.

3. **`SUNO_OFFLOAD_CPU`**: When set to "True", offloads models to CPU when not in use, reducing VRAM requirements but increasing model switching time.

Sources: [bark/generation.py:92-94](), [README.md:319-325]()

## Model Loading and Device Management

Bark uses a sophisticated model loading and device management system to optimize memory usage:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant LoadFunc as "load_model()"
    participant DeviceFunc as "_grab_best_device()"
    participant Cache as "models (Global Cache)"
    participant Mem as "Memory Management"
    
    User->>LoadFunc: Call with model_type, use_gpu, use_small
    LoadFunc->>DeviceFunc: Get appropriate device
    DeviceFunc-->>LoadFunc: Return device (cuda/mps/cpu)
    
    alt OFFLOAD_CPU=True
        LoadFunc->>Mem: Store target device in models_devices
        LoadFunc->>Mem: Set device="cpu" for loading
    end
    
    alt Model not in cache
        LoadFunc->>Cache: Download model if needed
        LoadFunc->>Cache: Load model to specified device
        LoadFunc->>Cache: Store in global models dictionary
    end
    
    LoadFunc->>Mem: Move model to target device
    LoadFunc-->>User: Return model reference
```

Sources: [bark/generation.py:261-281](), [bark/generation.py:303-330]()

### Global Model Management

Bark maintains models in a global dictionary for efficient reuse across generation calls:

```python
# Global variables for model management
global models  # Dictionary storing loaded models
models = {}

global models_devices  # Dictionary storing target devices for models
models_devices = {}
```

Key functions for model management:

- `preload_models()`: Pre-loads all necessary models with specified device preferences
- `load_model()`: Loads a specific model type with device targeting
- `clean_models()`: Removes models from memory and clears CUDA cache

Sources: [bark/generation.py:35-39](), [bark/generation.py:185-192](), [bark/generation.py:303-330]()

## Low Memory Deployment

For hardware with limited VRAM (down to ~2GB), you can enable both small models and CPU offloading:

```python
import os
os.environ["SUNO_OFFLOAD_CPU"] = "True"
os.environ["SUNO_USE_SMALL_MODELS"] = "True"
```

This configuration:
1. Uses smaller variants of the models
2. Offloads models to CPU when not actively generating
3. Moves only the currently used model to GPU during generation

The tradeoff is significantly slower generation time, as models are moved between CPU and GPU during the generation process.

Sources: [README.md:319-325](), [bark/generation.py:268-272](), [bark/generation.py:414-416]()

## Device Selection Logic

Bark uses a prioritized device selection mechanism:

```mermaid
flowchart TD
    Start["_grab_best_device()"] --> CUDACheck{"torch.cuda.device_count() > 0\nand use_gpu=True?"}
    CUDACheck -->|Yes| CUDA["Return 'cuda'"]
    CUDACheck -->|No| MPSCheck{"torch.backends.mps.is_available()\nand use_gpu=True\nand GLOBAL_ENABLE_MPS=True?"}
    MPSCheck -->|Yes| MPS["Return 'mps'"]
    MPSCheck -->|No| CPU["Return 'cpu'"]
    
    CUDA --> DeviceSelected["Device Selected"]
    MPS --> DeviceSelected
    CPU --> DeviceSelected
    
    subgraph "Special Case for EnCodec"
        CodecDevice["load_codec_model()"] --> CodecCheck{"device == 'mps'?"}
        CodecCheck -->|Yes| CodecCPU["Force device = 'cpu'\n(EnCodec doesn't support MPS)"]
        CodecCheck -->|No| UseSelected["Use selected device"]
    end
```

Sources: [bark/generation.py:132-139](), [bark/generation.py:288-290]()

## Key Implementation Details

### Model Paths and Variants

Bark maintains both standard and small model variants:

```python
REMOTE_MODEL_PATHS = {
    "text_small": {
        "repo_id": "suno/bark",
        "file_name": "text.pt",
    },
    "coarse_small": {
        "repo_id": "suno/bark",
        "file_name": "coarse.pt",
    },
    "fine_small": {
        "repo_id": "suno/bark",
        "file_name": "fine.pt",
    },
    "text": {
        "repo_id": "suno/bark",
        "file_name": "text_2.pt",
    },
    "coarse": {
        "repo_id": "suno/bark",
        "file_name": "coarse_2.pt",
    },
    "fine": {
        "repo_id": "suno/bark",
        "file_name": "fine_2.pt",
    },
}
```

Sources: [bark/generation.py:97-122]()

### CUDA Optimization Settings

When CUDA is available, Bark enables TF32 precision for improved performance:

```python
if torch.cuda.is_available():
    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.allow_tf32 = True
```

Sources: [bark/generation.py:168-170]()

### BFloat16 Autocast Support

Bark uses bfloat16 precision when supported to accelerate generation:

```python
if (
    torch.cuda.is_available() and
    hasattr(torch.cuda, "amp") and
    hasattr(torch.cuda.amp, "autocast") and
    hasattr(torch.cuda, "is_bf16_supported") and
    torch.cuda.is_bf16_supported()
):
    autocast = funcy.partial(torch.cuda.amp.autocast, dtype=torch.bfloat16)
else:
    @contextlib.contextmanager
    def autocast():
        yield
```

Sources: [bark/generation.py:20-31]()

## Conclusion

Bark offers flexible deployment options adaptable to a wide range of hardware configurations. For optimal performance, an enterprise-grade GPU with at least 12GB VRAM is recommended. However, Bark can function on hardware with as little as 2GB VRAM by enabling small models and CPU offloading, albeit with significantly longer generation times.

For further information on optimizing performance beyond basic deployment configuration, refer to the [Performance Optimization](#5.1) page.

---

