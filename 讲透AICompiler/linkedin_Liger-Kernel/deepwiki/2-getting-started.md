<!-- source: DeepWiki mcp.deepwiki.com · repo linkedin/Liger-Kernel · page 2 Getting Started · fetched 2026-11-17 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [dev/fmt-requirements.txt](dev/fmt-requirements.txt)
- [examples/huggingface/README.md](examples/huggingface/README.md)
- [examples/huggingface/callback.py](examples/huggingface/callback.py)
- [examples/huggingface/config/fsdp_config.json](examples/huggingface/config/fsdp_config.json)
- [examples/huggingface/training.py](examples/huggingface/training.py)
- [examples/huggingface/training_multimodal.py](examples/huggingface/training_multimodal.py)
- [examples/lightning/README.md](examples/lightning/README.md)
- [examples/lightning/requirements.txt](examples/lightning/requirements.txt)
- [examples/lightning/training.py](examples/lightning/training.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [src/liger_kernel/transformers/__init__.py](src/liger_kernel/transformers/__init__.py)
- [src/liger_kernel/transformers/monkey_patch.py](src/liger_kernel/transformers/monkey_patch.py)
- [test/convergence/bf16/test_mini_models.py](test/convergence/bf16/test_mini_models.py)
- [test/convergence/bf16/test_mini_models_multimodal.py](test/convergence/bf16/test_mini_models_multimodal.py)
- [test/convergence/bf16/test_mini_models_with_logits.py](test/convergence/bf16/test_mini_models_with_logits.py)
- [test/convergence/fp32/test_mini_models.py](test/convergence/fp32/test_mini_models.py)
- [test/convergence/fp32/test_mini_models_multimodal.py](test/convergence/fp32/test_mini_models_multimodal.py)
- [test/convergence/fp32/test_mini_models_with_logits.py](test/convergence/fp32/test_mini_models_with_logits.py)
- [test/transformers/test_monkey_patch.py](test/transformers/test_monkey_patch.py)
- [test/utils.py](test/utils.py)

</details>



## Purpose and Scope

This page guides you through installing Liger Kernel and running your first optimized model. It provides a quick-start path to begin using optimized Triton kernels with HuggingFace Transformers models.

For detailed installation instructions including hardware-specific configurations, see [Installation and Setup](#2.1). For comprehensive information about different ways to integrate Liger Kernel into your code, see [Integration Patterns](#2.2). For architecture details about how the optimizations work, see [Core Architecture](#3).

## System Requirements

Liger Kernel requires PyTorch and Triton, with specific versions depending on your hardware. The build system dynamically resolves these dependencies during installation [setup.py:11-30]().

| Platform | Core Dependencies | Minimum Versions |
|----------|------------------|------------------|
| **CUDA (NVIDIA)** | `torch`, `triton` | `torch>=2.1.2`, `triton>=2.3.1` |
| **ROCm (AMD)** | `triton` | `triton>=3.0.0` |
| **XPU (Intel)** | `torch` | `torch>=2.6.0` |
| **NPU (Ascend)** | `torch`, `torch_npu`, `triton-ascend` | `torch==2.7.1`, `torch_npu==2.7.1`, `triton-ascend==3.2.1` |
| **CPU** | `torch`, `triton` | `torch>=2.1.2`, `triton>=2.3.1` |

The `transformers` library is **optional** but required if you want to use the model patching APIs. The minimum supported version is `transformers>=4.52.0` [src/liger_kernel/transformers/monkey_patch.py:53-58]().

**Sources:** [setup.py:11-30](), [README.md:119-143](), [src/liger_kernel/transformers/monkey_patch.py:53-58]()

## Installation

### Quick Install

For most users with NVIDIA GPUs:

```bash
pip install liger-kernel
```

### Install from Source

```bash
git clone https://github.com/linkedin/Liger-Kernel.git
cd Liger-Kernel
pip install -e .
```

The `setup.py` script automatically detects your hardware platform via `get_platform()` which checks for `nvidia-smi`, `rocm-smi`, `xpu-smi`, or `npu-smi` to determine the correct dependencies [setup.py:106-131]().

**Sources:** [README.md:145-172](), [setup.py:106-131]()

## Installation Architecture

```mermaid
graph TB
    USER["pip install liger-kernel"]
    SETUP["setup.py::get_platform()"]
    
    USER --> SETUP
    
    SETUP --> CHECK_NVIDIA["subprocess.run(['nvidia-smi'])"]
    CHECK_NVIDIA -->|success| CUDA_DEPS["torch>=2.1.2<br/>triton>=2.3.1"]
    
    CHECK_NVIDIA -->|fail| CHECK_ROCM["subprocess.run(['rocm-smi'])"]
    CHECK_ROCM -->|success| ROCM_DEPS["triton>=3.0.0"]
    
    CHECK_ROCM -->|fail| CHECK_XPU["is_xpu_available()"]
    CHECK_XPU -->|success| XPU_DEPS["torch>=2.6.0"]
    
    CHECK_XPU -->|fail| CHECK_NPU["is_ascend_available()"]
    CHECK_NPU -->|success| NPU_DEPS["torch==2.7.1<br/>torch_npu==2.7.1<br/>triton-ascend==3.2.1"]
    
    CHECK_NPU -->|fail| CPU_DEPS["torch>=2.1.2<br/>triton>=2.3.1"]
    
    CUDA_DEPS --> INSTALL["Package Installation"]
    ROCM_DEPS --> INSTALL
    XPU_DEPS --> INSTALL
    NPU_DEPS --> INSTALL
    CPU_DEPS --> INSTALL
```

**Dynamic Dependency Resolution**: The installation process uses hardware detection to select appropriate dependencies at install time, ensuring a single package works across all platforms [setup.py:11-30]().

**Sources:** [setup.py:11-131](), [pyproject.toml:1-12]()

## Your First Liger-Optimized Model

The simplest way to use Liger Kernel is with `AutoLigerKernelForCausalLM`, which automatically detects and patches supported models:

```python
from liger_kernel.transformers import AutoLigerKernelForCausalLM

# Automatically applies Liger optimizations
model = AutoLigerKernelForCausalLM.from_pretrained("meta-llama/Llama-3-8B")

# Use the model normally - optimizations are transparent
output = model.generate(**inputs)
```

This approach:
1. Detects the model type from `config.model_type`.
2. Looks up the appropriate patching function in `MODEL_TYPE_TO_APPLY_LIGER_FN` [src/liger_kernel/transformers/monkey_patch.py:43]().
3. Applies all default optimizations (RoPE, RMSNorm, SwiGLU, FusedLinearCrossEntropy).
4. Returns a fully patched model ready for training or inference.

**Sources:** [README.md:179-189](), [src/liger_kernel/transformers/auto_model.py](), [src/liger_kernel/transformers/monkey_patch.py:43]()

## Integration Patterns Overview

Liger Kernel provides three integration patterns with increasing levels of control:

```mermaid
graph TB
    subgraph "Pattern 1: AutoModel (Simplest)"
        AUTO["AutoLigerKernelForCausalLM.from_pretrained()"]
        AUTO_DESC["• Auto-detects model type<br/>• Applies all default optimizations<br/>• Zero configuration required"]
        AUTO --> AUTO_DESC
    end
    
    subgraph "Pattern 2: Explicit Patching (Flexible)"
        PATCH["apply_liger_kernel_to_llama()"]
        PATCH_DESC["• Choose which kernels to apply<br/>• Configure kernel-specific parameters<br/>• Patch before or after model instantiation"]
        PATCH --> PATCH_DESC
    end
    
    subgraph "Pattern 3: Direct Import (Advanced)"
        DIRECT["from liger_kernel.transformers import<br/>LigerFusedLinearCrossEntropyLoss"]
        DIRECT_DESC["• Import individual kernels<br/>• Build custom model architectures<br/>• Maximum flexibility"]
        DIRECT --> DIRECT_DESC
    end
    
    USER["User Code"]
    USER --> AUTO
    USER --> PATCH
    USER --> DIRECT
```

**Sources:** [README.md:175-235](), [src/liger_kernel/transformers/__init__.py:1-86]()

### Pattern 1: AutoModel (Recommended for Most Users)

This pattern uses `AutoLigerKernelForCausalLM` which wraps `AutoModelForCausalLM.from_pretrained()`, extracts `model_type`, and calls the appropriate `apply_liger_kernel_to_*` function automatically [src/liger_kernel/transformers/auto_model.py]().

**Sources:** [README.md:179-189](), [test/transformers/test_monkey_patch.py:227-252]()

### Pattern 2: Explicit Patching (Control Over Optimizations)

Selective optimization allows you to pass boolean flags for each kernel type. The `model` parameter enables patching an already-instantiated model [src/liger_kernel/transformers/monkey_patch.py:219-295]().

```python
from liger_kernel.transformers import apply_liger_kernel_to_llama
import transformers

# Patch BEFORE model instantiation (patches the class globally)
apply_liger_kernel_to_llama(
    rope=True,
    swiglu=True,
    rms_norm=True
)
model = transformers.AutoModelForCausalLM.from_pretrained("meta-llama/Llama-3-8B")
```

**Sources:** [README.md:192-213](), [src/liger_kernel/transformers/monkey_patch.py:219-295]()

### Pattern 3: Direct Kernel Import (Custom Architectures)

This pattern imports individual kernel implementations directly from `liger_kernel.transformers` [src/liger_kernel/transformers/__init__.py:6-37](), allowing you to compose custom models or use kernels in non-standard ways.

**Sources:** [README.md:216-234](), [src/liger_kernel/transformers/__init__.py:6-37]()

## Integration Pattern Selection Guide

| Use Case | Recommended Pattern | Reason |
|----------|-------------------|---------|
| Training standard HF models | Pattern 1 (AutoModel) | Zero configuration, all optimizations enabled |
| Fine-tuning with selective kernels | Pattern 2 (Explicit Patching) | Control over which kernels are applied |
| Custom model architectures | Pattern 3 (Direct Import) | Maximum flexibility to compose custom models |
| Multimodal models (Llava, Qwen2-VL) | Pattern 2 | Requires specific patching for vision/multimodal components |

**Sources:** [README.md:100-118](), [test/transformers/test_monkey_patch.py:386-413]()

## Verification

After installation, you can check your environment with the environment report utility [src/liger_kernel/env_report.py]():

```bash
python -m liger_kernel.env_report
```

This prints detailed information about your system, including PyTorch version, hardware backend, and Liger Kernel configuration.

**Sources:** [src/liger_kernel/env_report.py](), [test/convergence/bf16/test_mini_models.py:1-93]()

## Supported Models

Liger Kernel supports a wide range of architectures via the `MODEL_TYPE_TO_APPLY_LIGER_FN` registry [src/liger_kernel/transformers/monkey_patch.py:43]().

| Model Family | Patching Function | Supported Kernels |
|-------------|------------------|-------------------|
| **Llama (2, 3, 4)** | `apply_liger_kernel_to_llama` | RoPE, RMSNorm, SwiGLU, CrossEntropy, FusedLinearCE |
| **Mistral / Mixtral** | `apply_liger_kernel_to_mistral` | RoPE, RMSNorm, SwiGLU, CrossEntropy, FusedLinearCE |
| **Qwen2 / Qwen2.5** | `apply_liger_kernel_to_qwen2` | RoPE, RMSNorm, SwiGLU, CrossEntropy, FusedLinearCE |
| **Gemma (1, 2, 3, 4)** | `apply_liger_kernel_to_gemma` | RoPE, RMSNorm, GeGLU, CrossEntropy, FusedLinearCE |
| **Multimodal (Llava, VL)** | `apply_liger_kernel_to_llava` | Vision-specific RoPE, RMSNorm, FusedLinearCE |

**Sources:** [README.md:247-273](), [src/liger_kernel/transformers/monkey_patch.py:19-46]()

## Next Steps

- **Installation Details**: See [Installation and Setup](#2.1) for platform-specific configuration (ROCm, XPU, NPU).
- **Integration Patterns**: See [Integration Patterns](#2.2) for comprehensive coverage of patching mechanics and HuggingFace Trainer integration.
- **Architecture Deep Dive**: See [Core Architecture](#3) to understand how monkey patching works and how multimodal support is handled.
- **Kernel Documentation**: See [Optimized Kernels](#4) for detailed documentation of each kernel implementation.

**Sources:** [README.md:1-400](), [src/liger_kernel/transformers/monkey_patch.py:1-100]()

---

