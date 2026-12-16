<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/DiffSynth-Studio · page 2 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diffsynth/core/attention/attention.py](diffsynth/core/attention/attention.py)
- [diffsynth/core/data/operators.py](diffsynth/core/data/operators.py)
- [diffsynth/core/device/__init__.py](diffsynth/core/device/__init__.py)
- [diffsynth/core/device/npu_compatible_device.py](diffsynth/core/device/npu_compatible_device.py)
- [diffsynth/core/vram/layers.py](diffsynth/core/vram/layers.py)
- [diffsynth/models/ace_step_conditioner.py](diffsynth/models/ace_step_conditioner.py)
- [diffsynth/models/ace_step_dit.py](diffsynth/models/ace_step_dit.py)
- [diffsynth/models/demucs.py](diffsynth/models/demucs.py)
- [diffsynth/pipelines/ace_step.py](diffsynth/pipelines/ace_step.py)
- [docs/en/Pipeline_Usage/GPU_support.md](docs/en/Pipeline_Usage/GPU_support.md)
- [docs/en/Pipeline_Usage/Setup.md](docs/en/Pipeline_Usage/Setup.md)
- [docs/zh/Pipeline_Usage/GPU_support.md](docs/zh/Pipeline_Usage/GPU_support.md)
- [docs/zh/Pipeline_Usage/Setup.md](docs/zh/Pipeline_Usage/Setup.md)
- [examples/qwen_image/model_training/special/npu_training/Qwen-Image-Edit-2509-NPU.sh](examples/qwen_image/model_training/special/npu_training/Qwen-Image-Edit-2509-NPU.sh)
- [pyproject.toml](pyproject.toml)

</details>



This page covers the requirements and procedures for setting up DiffSynth-Studio. The project is designed to be cross-platform, supporting NVIDIA GPUs, AMD GPUs (via ROCm), and Ascend NPUs (via CANN).

## Installation Requirements

DiffSynth-Studio requires **Python 3.10.1** or higher [pyproject.toml:11-11](). The core dependencies include modern deep learning libraries and media processing tools.

### Core Dependencies
The following base packages are required for all installations:
*   `torch >= 2.0.0`
*   `transformers`, `accelerate`, `peft` (HuggingFace ecosystem)
*   `modelscope` (Model Hub integration)
*   `safetensors`, `einops` (Tensor operations)
*   `imageio[ffmpeg]` (Media I/O)
*   `sentencepiece`, `protobuf` (Tokenization)

Sources: [pyproject.toml:12-28]()

## Installation Methods

### 1. From Source (Recommended)
Installing from source ensures you have the latest features and architectural updates.
```bash
git clone https://github.com/modelscope/DiffSynth-Studio.git
cd DiffSynth-Studio
pip install -e .
```
Sources: [docs/en/Pipeline_Usage/Setup.md:3-9]()

### 2. From PyPI
For stable releases, use the standard pip installer:
```bash
pip install diffsynth
```
Sources: [docs/en/Pipeline_Usage/Setup.md:11-15]()

---

## Hardware-Specific Setup

DiffSynth-Studio utilizes an abstraction layer to support different compute backends.

### NVIDIA GPU
Standard installation via `pip install -e .` includes all necessary components for NVIDIA hardware. All sample code supports NVIDIA GPUs by default [docs/en/Pipeline_Usage/GPU_support.md:7-9]().

### AMD GPU
AMD support is provided through PyTorch's ROCm integration. Users must install the specific ROCm-compatible torch wheels.
```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/rocm6.4
```
Sources: [docs/en/Pipeline_Usage/Setup.md:23-29]()

### Ascend NPU
NPU support requires the Huawei CANN (Compute Architecture for Neural Networks) toolkit [docs/en/Pipeline_Usage/Setup.md:31-33]().

**Installation Commands:**
*   **ARM/aarch64:** `pip install -e .[npu_aarch64]` [pyproject.toml:40-44]()
*   **x86:** `pip install -e .[npu] --extra-index-url "https://download.pytorch.org/whl/cpu"` [pyproject.toml:45-49]()

**NPU Optimization (USP):**
For large model inference (e.g., Wan2.1) using Unified Sequence Parallel, additional libraries are required:
```bash
pip install git+https://github.com/feifeibear/long-context-attention.git
pip install git+https://github.com/xdit-project/xDiT.git
```
Sources: [docs/en/Pipeline_Usage/GPU_support.md:61-66]()

---

## Basic Configuration and Implementation

### VRAM Management Configuration
DiffSynth-Studio uses a `vram_config` dictionary to manage model states across different devices and precisions. The `AutoTorchModule` and `AutoWrappedModule` classes implement a state machine to transition between these configurations [diffsynth/core/vram/layers.py:8-34]().

| Stage | Description | Common Values |
| :--- | :--- | :--- |
| `offload` | State 0: Model is not in use | `device: "cpu"` or `"disk"`, `dtype: torch.float8_e5m2` |
| `onload` | State 1: Model is loaded but idle | `device: "cpu"`, `dtype: torch.bfloat16` |
| `preparing` | State 2: Data movement/casting | `device: "cuda"` or `"npu"`, `dtype: torch.bfloat16` |
| `computation`| Active inference execution | `device: "cuda"`, `dtype: torch.bfloat16` |

Sources: [diffsynth/core/vram/layers.py:150-188](), [docs/en/Pipeline_Usage/GPU_support.md:27-38]()

### Hardware Abstraction Flow
The following diagram shows how the system bridges high-level pipeline calls to hardware-specific implementations.

**Natural Language to Code Entity Space: Device Abstraction**
```mermaid
graph TD
    User["'npu' or 'cuda' string"] -- "Passed to" --> Pipe["BasePipeline.from_pretrained(device=...)"]
    Pipe -- "Initializes" --> MC["ModelConfig(computation_device=...)"]
    MC -- "Queries" --> NPUComp["diffsynth.core.device.npu_compatible_device"]
    NPUComp -- "Calls" --> TorchNPU["torch.npu.mem_get_info()"]
    NPUComp -- "Calls" --> TorchCUDA["torch.cuda.mem_get_info()"]
    
    subgraph "Hardware Backend"
        TorchNPU --> Ascend["Ascend 910B/310P"]
        TorchCUDA --> NVIDIA["NVIDIA A100/H100/RTX"]
    end
```
Sources: [docs/en/Pipeline_Usage/GPU_support.md:17-51](), [diffsynth/core/device/npu_compatible_device.py:1-10](), [diffsynth/core/device/__init__.py:1-3]()

### Environment Configuration for Training
For high-performance training on NPU, specific environment variables manage memory fragmentation and CPU affinity. For models like Wan 14B or Qwen-Image, the `--initialize_model_on_cpu` flag is required during NPU training [docs/en/Pipeline_Usage/GPU_support.md:89-94]().

```bash
# Enable virtual memory pool for NPU
export PYTORCH_NPU_ALLOC_CONF=expandable_segments:True

# Set CPU kernel binding (1 for coarse-grained)
export CPU_AFFINITY_CONF=1
```
Sources: [docs/en/Pipeline_Usage/GPU_support.md:75-86](), [examples/qwen_image/model_training/special/npu_training/Qwen-Image-Edit-2509-NPU.sh:2-3]()

### Data Processing Pipeline
The library provides a modular data processing system using `DataProcessingOperator` and `DataProcessingPipeline`. Operators can be chained using the `>>` operator [diffsynth/core/data/operators.py:30-53]().

**Natural Language to Code Entity Space: Data Flow**
```mermaid
graph LR
    Input["'path/to/image.jpg'"] -- "LoadImage" --> ImageObj["PIL.Image"]
    ImageObj -- "ImageCropAndResize" --> Processed["Resized Tensor"]
    
    subgraph "diffsynth.core.data.operators"
        LoadImage["LoadImage(convert_RGB=True)"]
        Crop["ImageCropAndResize(max_pixels=...)"]
        Pipe["DataProcessingPipeline"]
    end
    
    LoadImage -- "chain" --> Pipe
    Crop -- "chain" --> Pipe
```
Sources: [diffsynth/core/data/operators.py:79-129]()

### Audio/Video I/O Setup
If using models with audio capabilities (like ACE-Step), the `audio` optional dependency is required [pyproject.toml:50-55](). Media processing is handled by specialized utilities like `LoadVideo` which interface with `imageio` [diffsynth/core/data/operators.py:176-183]().

Sources: [pyproject.toml:50-55](), [diffsynth/core/data/operators.py:176-183](), [diffsynth/pipelines/ace_step.py:55-56]()

---

