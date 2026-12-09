<!-- source: DeepWiki mcp.deepwiki.com · repo bitsandbytes-foundation/bitsandbytes · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/build-rocm.sh](.github/scripts/build-rocm.sh)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [bitsandbytes/__init__.py](bitsandbytes/__init__.py)
- [docs/source/_toctree.yml](docs/source/_toctree.yml)
- [docs/source/explanations/optimizers.mdx](docs/source/explanations/optimizers.mdx)
- [docs/source/explanations/resources.mdx](docs/source/explanations/resources.mdx)
- [docs/source/index.mdx](docs/source/index.mdx)
- [docs/source/integrations.mdx](docs/source/integrations.mdx)
- [docs/source/optimizers.mdx](docs/source/optimizers.mdx)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This page provides a comprehensive technical overview of the `bitsandbytes` library architecture, core components, and system design. `bitsandbytes` is a modular quantization and optimization library for PyTorch designed to dramatically reduce memory consumption for large language model (LLM) inference and training without sacrificing model fidelity [README.md:11-17]().

The library implements three foundational pillars:
- **8-bit Optimizers**: Uses block-wise quantization to maintain 32-bit optimization performance at roughly 25% of the standard memory cost [README.md:13]().
- **LLM.int8()**: Enables vector-wise 8-bit quantization for inference, separating high-magnitude outliers into 16-bit precision matrix multiplications [README.md:14]().
- **QLoRA (4-bit Quantization)**: Combines 4-bit NormalFloat (NF4) and Float4 (FP4) quantization with Low-Rank Adaptation (LoRA) to enable efficient fine-tuning [README.md:15]().

Sources: [README.md:11-17](), [bitsandbytes/__init__.py:12-22]()

---

## Core Features and Capabilities

The library exposes low-level quantization primitives, custom `torch.nn.Module` wrappers, and drop-in 8-bit optimizers [README.md:17]().

| Feature | Algorithm / Technique | Memory Reduction | Key Implementation Classes / Functions |
|---|---|---|---|
| **8-bit Optimizers** | Block-wise quantization (`block_size=256`) | ~75% vs 32-bit | `Adam8bit`, `AdamW8bit`, `PagedAdamW32bit` in `bitsandbytes.optim` [README.md:13](), [docs/source/integrations.mdx:37]() |
| **LLM.int8()** | Vector-wise quantization + 16-bit outlier handling | ~50% vs 16-bit | `Linear8bitLt`, `MatMul8bitLt` in `bitsandbytes.nn` & `bitsandbytes.autograd` [README.md:14]() |
| **QLoRA (4-bit)** | NF4 / FP4 quantization with Double Quantization | ~75% vs 16-bit | `Linear4bit`, `Params4bit`, `MatMul4Bit` in `bitsandbytes.nn` & `bitsandbytes.autograd` [README.md:15]() |

Sources: [README.md:11-18](), [docs/source/integrations.mdx:37]()

---

## System Architecture and Five-Layer Design

`bitsandbytes` is structured around a strict five-layer architectural hierarchy. This design decouples high-level user APIs from platform-specific compiled CUDA, ROCm, XPU, and CPU binary kernels.

```mermaid
graph TB
    subgraph Layer1["1. User Interface Layer"]
        PythonAPI["Python API<br/>bitsandbytes.nn.Linear4bit<br/>bitsandbytes.optim.Adam8bit"]
        CLI["CLI Diagnostics<br/>python -m bitsandbytes"]
    end
    
    subgraph Layer2["2. Neural Network Layer"]
        Modules["Quantized Modules<br/>Linear8bitLt, Linear4bit<br/>Embedding8bit, Embedding4bit"]
        Autograd["Autograd Functions<br/>MatMul8bitLt, MatMul4Bit<br/>backward implementations"]
        Optimizers["8-bit Optimizers<br/>Adam8bit, AdamW8bit<br/>PagedAdamW, AdEMAMix8bit"]
    end
    
    subgraph Layer3["3. Functional Core"]
        Functional["bitsandbytes.functional<br/>quantize_4bit / quantize_8bit<br/>dequantize_4bit / dequantize_8bit<br/>gemm / gemv operations"]
        State["State Management<br/>QuantState<br/>MatmulLtState"]
    end
    
    subgraph Layer4["4. Native Backend Layer"]
        OpRegistry["torch.ops.bitsandbytes.*<br/>Custom operator registration"]
        LibLoader["Dynamic Library Loader<br/>Backend detection"]
    end
    
    subgraph Layer5["5. Compiled Binaries"]
        CUDA["libbitsandbytes_cuda*.so<br/>CUDA Toolkit variants"]
        CPU["libbitsandbytes_cpu.so<br/>AVX2 / AVX512 kernels"]
        Other["libbitsandbytes_xpu.so<br/>libbitsandbytes_rocm*.so"]
    end
    
    PythonAPI --> Modules
    PythonAPI --> Optimizers
    CLI --> LibLoader
    
    Modules --> Autograd
    Autograd --> Functional
    Optimizers --> Functional
    
    Functional --> State
    Functional --> OpRegistry
    
    OpRegistry --> LibLoader
    LibLoader --> CUDA
    LibLoader --> CPU
    LibLoader --> Other
```
**Five-Layer Architecture**

Each layer fulfills a specialized architectural contract:
- **Layer 1 (User Interface)**: Exposes standard PyTorch-compliant classes and modules alongside maintenance and diagnostic command-line tools.
- **Layer 2 (Neural Network & Training)**: Implements drop-in replacement layers (`bitsandbytes.nn`) and autograd functions (`bitsandbytes.autograd`) that manage forward passes, backward gradient computations, and optimizer state updates.
- **Layer 3 (Functional Core)**: Houses raw quantization/dequantization primitives, tensor packing utilities, and metadata containers like `QuantState` and `MatmulLtState` [bitsandbytes/__init__.py:12-17]().
- **Layer 4 (Native Backend & Dispatch)**: Detects hardware capabilities at runtime, registers custom operators under `torch.ops.bitsandbytes`, and handles dynamic library loading (`bitsandbytes._ops`) [bitsandbytes/__init__.py:12]().
- **Layer 5 (Compiled Binaries)**: Contains compiled C++/CUDA/HIP/SYCL shared objects (`.so`, `.dll`, `.dylib`) optimized for specific hardware architectures [.github/scripts/build-rocm.sh:102]().

Sources: [bitsandbytes/__init__.py:12-70](), [.github/scripts/build-rocm.sh:100-102]()

---

## Component Mapping and Code Entity Space

To bridge natural language descriptions to concrete codebase entities, the following diagram maps core subsystem names directly to their defining files, classes, and function signatures.

```mermaid
graph TB
    subgraph CodeEntitySpace["Code Entity Space"]
        ModulesFile["bitsandbytes/nn/modules.py<br/>Linear4bit, Linear8bitLt<br/>Embedding4bit, Params4bit"]
        OptimFile["bitsandbytes/optim/adam.py<br/>Adam8bit, PagedAdamW32bit"]
        AutogradFile["bitsandbytes/autograd/_functions.py<br/>MatMul8bitLt, MatMul4Bit<br/>MatmulLtState"]
        FunctionalFile["bitsandbytes/functional.py<br/>quantize_4bit, dequantize_4bit<br/>quantize_blockwise, gemv_4bit"]
        BackendFile["bitsandbytes/_ops.py<br/>get_native_library()<br/>Backend Loading"]
    end
    
    ModulesFile --> AutogradFile
    OptimFile --> FunctionalFile
    AutogradFile --> FunctionalFile
    FunctionalFile --> BackendFile
```
**Component to Code Entity Mapping**

- `Linear4bit` and `Linear8bitLt` (defined in `bitsandbytes/nn/modules.py`) interact directly with custom autograd functions such as `MatMul4Bit` and `MatMul8bitLt` (defined in `bitsandbytes/autograd/_functions.py`) [bitsandbytes/__init__.py:13-17]().
- Optimizer implementations like `Adam8bit` (defined in `bitsandbytes/optim/adam.py`) invoke low-level tensor operations exposed by `bitsandbytes.functional` [bitsandbytes/__init__.py:21]().
- Dynamic loading and hardware backend routing are centralized in `bitsandbytes/_ops.py`.

Sources: [bitsandbytes/__init__.py:12-21](), [bitsandbytes/autograd/_functions.py:13-17]()

---

## Multi-Backend System and Hardware Detection

`bitsandbytes` features a dynamic multi-backend dispatch mechanism initialized upon package import [bitsandbytes/__init__.py:52-70](). 

```mermaid
flowchart TD
    Import["import bitsandbytes"] --> CheckCUDA{"torch.cuda.is_available()"}
    
    CheckCUDA -->|Yes| LoadCUDA["from .backends.cuda import ops as cuda_ops"]
    CheckCUDA -->|No| CheckXPU{"torch.xpu.is_available()"}
    
    LoadCUDA --> RegisterOps["Register torch.ops.bitsandbytes.*"]
    
    CheckXPU -->|Yes| LoadXPU["from .backends.xpu import ops as xpu_ops"]
    CheckXPU -->|No| CheckHabana{"habana_frameworks / torch.hpu"}
    
    LoadXPU --> RegisterOps
    
    CheckHabana -->|Yes| LoadHPU["from .backends.hpu import ops as hpu_ops"]
    CheckHabana -->|No| DiscoverPlugins["_import_backends()<br/>entrypoint discovery"]
    
    LoadHPU --> RegisterOps
    DiscoverPlugins --> RegisterOps
    
    RegisterOps --> FallbackCPU["CPU Backend Fallback<br/>(bitsandbytes.backends.cpu)"]
```
**Backend Detection and Loading Workflow**

At runtime, `bitsandbytes` inspects active PyTorch runtimes (`cuda`, `xpu`, `hpu`, `mps`, `cpu`) and queries Python entry points under the `bitsandbytes.backends` group to discover third-party compute backends [bitsandbytes/__init__.py:26-70]().

Supported device types declared in `bitsandbytes.supported_torch_devices` include `cpu`, `cuda`, `xpu`, `hpu`, `npu`, and `mps` [bitsandbytes/__init__.py:26-33]().

Sources: [bitsandbytes/__init__.py:25-70]()

---

## Build, Distribution, and Framework Integration

The library distribution packages pre-compiled shared libraries (`.so`, `.dll`) inside standard Python wheels [setup.py:15-49](), [.github/scripts/build-rocm.sh:102]().

### Ecosystem Integrations
`bitsandbytes` is natively integrated across the Hugging Face and PyTorch ecosystem:
- **🤗 Transformers**: Configured via `BitsAndBytesConfig` for on-the-fly 4-bit and 8-bit model quantization during `from_pretrained` [docs/source/integrations.mdx:10-25]().
- **🤗 PEFT**: Used with `prepare_model_for_kbit_training` and `LoraConfig` for QLoRA training [docs/source/integrations.mdx:50-79]().
- **🤗 Accelerate**: Supports `BnbQuantizationConfig` and `load_and_quantize_model` [docs/source/integrations.mdx:86-114]().
- **PyTorch FSDP**: Supports Fully Sharded Data Parallel training workflows with pre-quantized weights and alternative storage formats [CHANGELOG.md:82-85]().

Sources: [setup.py:14-49](), [docs/source/integrations.mdx:10-114](), [CHANGELOG.md:82-85]()

---

