<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/oslo · page 5 Performance Optimizations · fetched 2026-11-18 -->

# Performance Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oslo/torch/_C/__init__.py](oslo/torch/_C/__init__.py)
- [oslo/torch/_C/csrc/includes/compat.h](oslo/torch/_C/csrc/includes/compat.h)
- [oslo/torch/_C/csrc/includes/tqdm.h](oslo/torch/_C/csrc/includes/tqdm.h)
- [oslo/torch/_C/csrc/includes/type_shim.h](oslo/torch/_C/csrc/includes/type_shim.h)
- [oslo/torch/nn/__init__.py](oslo/torch/nn/__init__.py)
- [oslo/torch/nn/modules/__init__.py](oslo/torch/nn/modules/__init__.py)
- [oslo/torch/nn/modules/functional.py](oslo/torch/nn/modules/functional.py)
- [oslo/torch/optim/__init__.py](oslo/torch/optim/__init__.py)
- [oslo/torch/optim/cpu_adam.py](oslo/torch/optim/cpu_adam.py)
- [oslo/torch/optim/fused_novograd.py](oslo/torch/optim/fused_novograd.py)

</details>



This document covers OSLO's performance optimization features, including fused operations, custom kernels, and optimized optimizers. These optimizations provide significant speedups for large-scale transformer training by reducing memory overhead and computational bottlenecks.

For information about parallelization strategies that provide scaling optimizations, see [Parallelization Strategies](#2). For model-specific optimizations, see [Model Implementations](#4).

## Optimization System Architecture

The performance optimization system in OSLO consists of three main layers: fused operations that combine multiple neural network operations into single kernels, a custom kernel compilation system that builds optimized C++/CUDA implementations, and enhanced optimizers that leverage these kernels for faster parameter updates.

```mermaid
graph TB
    subgraph "User Interface Layer"
        FusedOps["Fused Operations<br/>fused_gelu, fused_layer_norm, etc."]
        FusedOptims["Optimized Optimizers<br/>FusedAdam, CPUAdam, etc."]
        ModuleAPI["Module Replacements<br/>FusedLayerNorm, etc."]
    end
    
    subgraph "Kernel Management Layer"
        KernelGetters["Kernel Getters<br/>get_adam_kernel(), get_layernorm_kernel()"]
        Binders["Kernel Binders<br/>FusedAdamBinder, FusedLayerNormBinder"]
        JITFusion["JIT Fusion Options<br/>_set_jit_fusion_options()"]
    end
    
    subgraph "Implementation Layer"
        CUDAKernels["CUDA Kernels<br/>*.cu files"]
        CPPBindings["C++ Bindings<br/>*Binder.cpp files"]
        TorchScript["TorchScript JIT<br/>@torch.jit.script functions"]
    end
    
    subgraph "Compilation Infrastructure"
        CPPExtension["torch.utils.cpp_extension<br/>Dynamic compilation"]
        NinjaBuilder["Ninja Build System<br/>Parallel compilation"]
        CacheDir["Extension Cache<br/>~/.cache/torch_extensions/oslo"]
    end
    
    FusedOps --> KernelGetters
    FusedOptims --> KernelGetters
    ModuleAPI --> KernelGetters
    
    KernelGetters --> Binders
    Binders --> JITFusion
    
    Binders --> CUDAKernels
    Binders --> CPPBindings
    FusedOps --> TorchScript
    
    Binders --> CPPExtension
    CPPExtension --> NinjaBuilder
    CPPExtension --> CacheDir
    
    style FusedOps fill:#f9f9f9
    style FusedOptims fill:#f9f9f9
    style KernelGetters fill:#e8f4f8
    style Binders fill:#e8f4f8
```

**Sources:** [oslo/torch/nn/modules/functional.py:1-299](), [oslo/torch/_C/__init__.py:1-681](), [oslo/torch/nn/__init__.py:1-54]()

## Fused Operations

Fused operations combine multiple element-wise operations into single optimized kernels, reducing memory bandwidth requirements and kernel launch overhead. OSLO provides both TorchScript-based fusions for simple operations and custom CUDA kernels for complex operations like LayerNorm.

### GeLU and Bias Operations

The framework provides fused implementations of GeLU activation with optional bias addition:

```mermaid
graph LR
    subgraph "TorchScript Fused Operations"
        FusedGeLU["_FusedGeLUFunction<br/>fused_gelu()"]
        FusedBiasGeLU["_FusedBiasGeLUFunction<br/>fused_bias_gelu()"]
        BiasDropout["fused_bias_dropout()"]
    end
    
    subgraph "Implementation Functions"
        GeluForward["_fused_gelu_fwb()<br/>@torch.jit.script"]
        GeluBackward["_fused_gelu_bwd()<br/>@torch.jit.script"]
        BiasGeluForward["_fused_bias_gelu_fwb()<br/>@torch.jit.script"]
        BiasGeluBackward["_fused_bias_gelu_bwd()<br/>@torch.jit.script"]
    end
    
    subgraph "Autograd Integration"
        AutocastHelper["_cast_if_autocast_enabled()<br/>Mixed precision support"]
        AutogradFunction["torch.autograd.Function<br/>Custom backward passes"]
    end
    
    FusedGeLU --> GeluForward
    FusedGeLU --> GeluBackward
    FusedBiasGeLU --> BiasGeluForward
    FusedBiasGeLU --> BiasGeluBackward
    
    FusedGeLU --> AutocastHelper
    FusedBiasGeLU --> AutocastHelper
    
    FusedGeLU --> AutogradFunction
    FusedBiasGeLU --> AutogradFunction
```

The implementations use optimized mathematical approximations and support automatic mixed precision training.

**Sources:** [oslo/torch/nn/modules/functional.py:23-84](), [oslo/torch/nn/modules/functional.py:287-298]()

### Normalization Operations

OSLO provides optimized LayerNorm and RMSNorm implementations with custom CUDA kernels:

| Operation | Function | Mixed Precision Variant | Module Wrapper |
|-----------|----------|------------------------|-----------------|
| LayerNorm | `fused_layer_norm_affine()` | `mixed_dtype_fused_layer_norm_affine()` | `FusedLayerNorm` |
| LayerNorm (no affine) | `fused_layer_norm()` | - | - |
| RMSNorm | `fused_rms_norm_affine()` | `mixed_dtype_fused_rms_norm_affine()` | `FusedRMSNorm` |
| RMSNorm (no affine) | `fused_rms_norm()` | - | - |

These operations use the `get_layernorm_kernel()` function to access optimized CUDA implementations that support forward and backward passes with proper gradient computation.

**Sources:** [oslo/torch/nn/modules/functional.py:87-285](), [oslo/torch/_C/__init__.py:193-206]()

## Custom Kernel System

The custom kernel system provides a sophisticated infrastructure for compiling and loading optimized C++/CUDA kernels at runtime. This system enables OSLO to deliver performance optimizations while maintaining compatibility across different hardware configurations.

### Kernel Compilation Architecture

```mermaid
graph TD
    subgraph "Kernel Access Layer"
        GetKernels["get_*_kernel() Functions<br/>Lazy loading with caching"]
        GlobalVars["Global Kernel Variables<br/>_ADAM_KERNEL, _LAYER_NORM_NORM_KERNEL"]
    end
    
    subgraph "Binder Classes"
        BaseBinder["Binder<br/>Base compilation class"]
        CPUBinder["CPUBinder<br/>CPU-specific compilation"]
        SpecificBinders["FusedAdamBinder<br/>FusedLayerNormBinder<br/>ExpertParallelBinder<br/>etc."]
    end
    
    subgraph "Compilation Configuration"
        SourceFiles["sources()<br/>*.cu, *.cpp files"]
        CompilerArgs["cxx_args(), nvcc_args()<br/>Optimization flags"]
        IncludePaths["includes()<br/>Header directories"]
        Libraries["extra_ldflags()<br/>Linked libraries"]
    end
    
    subgraph "Build System"
        TorchExt["torch.utils.cpp_extension.load<br/>Dynamic compilation"]
        NinjaBuild["Ninja Build System<br/>Parallel compilation"]
        CacheSystem["Extension Cache Directory<br/>~/.cache/torch_extensions/oslo"]
    end
    
    GetKernels --> GlobalVars
    GetKernels --> SpecificBinders
    SpecificBinders --> BaseBinder
    SpecificBinders --> CPUBinder
    
    SpecificBinders --> SourceFiles
    SpecificBinders --> CompilerArgs
    SpecificBinders --> IncludePaths
    SpecificBinders --> Libraries
    
    SpecificBinders --> TorchExt
    TorchExt --> NinjaBuild
    TorchExt --> CacheSystem
```

**Sources:** [oslo/torch/_C/__init__.py:33-239](), [oslo/torch/_C/__init__.py:249-394]()

### Kernel Binder Implementations

The framework includes specialized binders for different optimization categories:

| Binder Class | Purpose | Source Files | Kernel Type |
|-------------|---------|--------------|-------------|
| `FusedAdamBinder` | Adam optimizer | `multi_tensor_adam.cu` | Optimizer |
| `FusedLayerNormBinder` | LayerNorm operations | `fused_layer_norm.cu` | Normalization |
| `ExpertParallelBinder` | MoE operations | `expert_parallel_cuda_kernel.cu` | Parallelization |
| `CPUAdamBinder` | CPU-optimized Adam | `custom_cuda_kernel.cu` | Hybrid CPU/GPU |
| `FusedLambBinder` | LAMB optimizer | `multi_tensor_lamb.cu` | Optimizer |

Each binder handles device capability detection, compiler flag optimization, and library linking for its specific kernel type.

**Sources:** [oslo/torch/_C/__init__.py:531-681]()

### Compilation Features

The kernel system provides several advanced compilation features:

- **Device Capability Detection**: Automatically detects GPU compute capability and generates appropriate CUDA code
- **Mixed Precision Support**: Specialized kernels for FP16/BF16 operations with FP32 accumulation
- **CPU Vector Optimization**: Auto-detection of AVX2/AVX512 support for CPU kernels
- **ROCm Compatibility**: Support for AMD GPUs through ROCm backend detection

**Sources:** [oslo/torch/_C/__init__.py:274-522](), [oslo/torch/_C/csrc/includes/type_shim.h:17-237]()

## Optimized Optimizers

OSLO provides highly optimized implementations of popular optimizers that leverage custom kernels and efficient memory layouts for significant performance improvements over standard PyTorch optimizers.

### FusedAdam and Variants

The framework includes several Adam optimizer variants optimized for different scenarios:

```mermaid
graph TB
    subgraph "Adam Optimizer Family"
        FusedAdam["FusedAdam<br/>GPU-optimized Adam"]
        CPUAdam["CPUAdam<br/>CPU-optimized with GPU sync"]
        FusedLamb["FusedLamb<br/>Large batch training"]
        MixedPrecisionLamb["FusedMixedPrecisionLamb<br/>Mixed precision LAMB"]
    end
    
    subgraph "Underlying Kernels"
        AdamKernel["get_adam_kernel()<br/>multi_tensor_adam.cu"]
        CPUAdamKernel["get_cpu_adam_kernel()<br/>custom_cuda_kernel.cu"]
        LambKernel["get_lamb_kernel()<br/>multi_tensor_lamb.cu"]
        LambMPKernel["get_lamb_mp_kernel()<br/>multi_tensor_lamb_mp.cu"]
    end
    
    subgraph "Key Features"
        MultiTensor["Multi-tensor Operations<br/>Batch parameter updates"]
        MemoryEfficient["Memory Efficiency<br/>Reduced memory allocations"]
        MixedPrecision["Mixed Precision Support<br/>FP16/FP32 state handling"]
        CPUOffload["CPU Offloading<br/>ZeRO optimizer integration"]
    end
    
    FusedAdam --> AdamKernel
    CPUAdam --> CPUAdamKernel
    FusedLamb --> LambKernel
    MixedPrecisionLamb --> LambMPKernel
    
    FusedAdam --> MultiTensor
    CPUAdam --> CPUOffload
    FusedLamb --> MemoryEfficient
    MixedPrecisionLamb --> MixedPrecision
```

**Sources:** [oslo/torch/optim/__init__.py:1-7](), [oslo/torch/optim/cpu_adam.py:1-209]()

### CPUAdam Implementation

The `CPUAdam` optimizer is specifically designed for heterogeneous training scenarios where model parameters reside on CPU memory while maintaining GPU computation efficiency:

Key features:
- **5x-7x speedup** over standard PyTorch Adam when parameters are on CPU
- **ZeRO-Offload integration** for memory-efficient training
- **Vectorized operations** using CPU SIMD instructions (AVX2/AVX512)
- **Automatic state copying** between CPU and GPU to reduce communication overhead

The implementation automatically detects CPU capabilities and optimizes vector operations accordingly.

**Sources:** [oslo/torch/optim/cpu_adam.py:25-97](), [oslo/torch/optim/cpu_adam.py:108-208]()

### Other Specialized Optimizers

| Optimizer | Purpose | Key Features |
|-----------|---------|--------------|
| `FusedNovograd` | Gradient norm-based optimization | Layer-wise norm calculation, norm type selection |
| `FusedAdagrad` | Sparse gradient handling | Multi-tensor operations, memory efficient |
| `FusedSGD` | Simple gradient descent | Vectorized momentum updates |

These optimizers all leverage the multi-tensor application pattern for efficient batched operations across all model parameters.

**Sources:** [oslo/torch/optim/fused_novograd.py:7-264]()

## Integration with OSLO Framework

The performance optimizations integrate seamlessly with OSLO's parallelization strategies and training framework:

- **Tensor Parallelism**: Fused operations work correctly with distributed tensors across multiple GPUs
- **Mixed Precision Training**: All optimizations support automatic mixed precision with proper gradient scaling
- **Memory Optimization**: Optimized optimizers integrate with ZeRO optimizer states for memory efficiency
- **Module Replacement**: Fused operations are available as drop-in replacements for standard PyTorch modules

The optimization system is designed to be transparent to users while providing significant performance benefits across different training scales and hardware configurations.

**Sources:** [oslo/torch/nn/__init__.py:1-54](), [oslo/torch/_C/__init__.py:1-31]()

---

