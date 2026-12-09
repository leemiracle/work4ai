<!-- source: DeepWiki mcp.deepwiki.com · repo bitsandbytes-foundation/bitsandbytes · page 9 Glossary · fetched 2026-11-28 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitsandbytes/functional.py](bitsandbytes/functional.py)
- [bitsandbytes/nn/__init__.py](bitsandbytes/nn/__init__.py)
- [bitsandbytes/nn/modules.py](bitsandbytes/nn/modules.py)
- [bitsandbytes/optim/ademamix.py](bitsandbytes/optim/ademamix.py)
- [bitsandbytes/optim/optimizer.py](bitsandbytes/optim/optimizer.py)
- [csrc/kernels.cu](csrc/kernels.cu)
- [csrc/ops.cu](csrc/ops.cu)
- [docs/source/_toctree.yml](docs/source/_toctree.yml)
- [docs/source/explanations/optimizers.mdx](docs/source/explanations/optimizers.mdx)
- [docs/source/explanations/resources.mdx](docs/source/explanations/resources.mdx)
- [docs/source/index.mdx](docs/source/index.mdx)
- [docs/source/integrations.mdx](docs/source/integrations.mdx)
- [docs/source/optimizers.mdx](docs/source/optimizers.mdx)
- [tests/test_functional.py](tests/test_functional.py)
- [tests/test_modules.py](tests/test_modules.py)
- [tests/test_optim.py](tests/test_optim.py)

</details>



## Purpose and Scope

This glossary defines codebase-specific terms, jargon, abbreviations, and domain concepts utilized across the `bitsandbytes` library. It bridges high-level deep learning terminology (such as 4-bit quantization, outlier handling, and paged memory) with their concrete implementations, classes, functions, and C++/CUDA kernel entry points in the codebase.

---

## Core Quantization Concepts and Data Types

### 4-bit NormalFloat (NF4)
A information-theoretically optimal 4-bit quantile quantization datatype for normally distributed weights (common in large language model weights). NF4 divides the standard normal distribution into 16 bins with equal probability mass, eliminating sign/exponent/mantissa decomposition in favor of an explicit lookup table (`nf4_dequantization_lut`).
- **Implementation**: Defined via `create_normal_map` in `bitsandbytes/functional.py:169-191` and dequantized in CUDA kernels via `dDequantizeNF4` in `csrc/kernels.cu:108-153` (`csrc/kernels.cu`).
- **Sources**: `bitsandbytes/functional.py:169-191` [bitsandbytes/functional.py](), `csrc/kernels.cu:26-43` [csrc/kernels.cu]()

### 4-bit Float (FP4)
A 4-bit floating-point data representation with a specific bias (bias of 3) and custom subnormal configuration used for lightweight weight compression.
- **Implementation**: Implemented via lookup tables and tree search in `csrc/kernels.cu:15-24` and `csrc/kernels.cu:64-106`.
- **Sources**: `csrc/kernels.cu:15-106` [csrc/kernels.cu]()

### absmax (Absolute Maximum)
The maximum absolute value in a tensor or quantization block, used as a scaling factor to normalize weights into the range $[-1.0, 1.0]$ before quantization, and inversely scaled during dequantization.
- **Implementation**: Computed and passed across C++ blockwise quantization kernels in `csrc/ops.cu:43-81`.
- **Sources**: `csrc/ops.cu:43-81` [csrc/ops.cu]()

### QuantState
A metadata container class that encapsulates all parameters necessary to dequantize a tensor, including shape, dtype, block size, quantization type (`qtype`), absolute maximum scaling factors (`absmax`), and nested quantization state (`nested`).
- **Implementation**: Managed and serialized/deserialized in `bitsandbytes/functional.py` and instantiated during blockwise quantization `tests/test_functional.py:131-134`.
- **Sources**: `bitsandbytes/functional.py:130-135` [bitsandbytes/functional.py](), `tests/test_functional.py:131-134` [tests/test_functional.py]()

### Blockwise and Double Quantization
**Blockwise quantization** divides a large weight tensor into smaller blocks (e.g., block size 256 or 64) and computes an independent `absmax` scaling factor per block to minimize quantization error. **Double quantization** (nested quantization) further quantizes these `absmax` scaling factors themselves into 8-bit integers with a secondary blockwise quantization scale to save additional memory.
- **Implementation**: Blockwise quantization and dequantization functions are implemented in `csrc/ops.cu:43-100`.
- **Sources**: `csrc/ops.cu:43-100` [csrc/ops.cu](), `tests/test_functional.py:113-145` [tests/test_functional.py]()

### quant_storage
A parameter attribute used in modules (such as `Params4bit`) that specifies the underlying PyTorch storage dtype (e.g., `torch.uint8`) used to store compressed 4-bit weights inside the PyTorch parameter buffer.
- **Sources**: `bitsandbytes/nn/modules.py` [bitsandbytes/nn/modules.py]()

---

## Algorithmic Methodologies and Architectures

### QLoRA (Quantized Low-Rank Adaptation)
An efficient fine-tuning method that freezes a pre-trained language model in 4-bit (NF4) precision and attaches small, trainable low-rank adaptation matrices (`LoraModel`). It leverages `Linear4bit`, `Params4bit`, and double quantization to drastically reduce VRAM requirements.
- **Implementation**: High-level integration and preparation workflows are documented in `docs/source/integrations.mdx:43-79`.
- **Sources**: `docs/source/integrations.mdx:43-79` [docs/source/integrations.mdx]()

### LLM.int8()
An 8-bit matrix multiplication procedure designed for large language model inference and training without degradation. It uses mixed-precision decomposition: most matrix multiplications are performed in vector-wise 8-bit integers, while emergent high-magnitude features (**outliers**) are isolated and computed in 16-bit floating point precision.
- **Implementation**: Implemented via `Linear8bitLt` modules in `bitsandbytes/nn/modules.py` and tested in `tests/test_modules.py:65-77`.
- **Sources**: `bitsandbytes/nn/modules.py` [bitsandbytes/nn/modules.py](), `tests/test_modules.py:65-77` [tests/test_modules.py]()

### Outlier Threshold
The magnitude cutoff (e.g., $3.0$ or $6.0$ standard deviations) above which hidden-state feature activations are classified as outliers during `LLM.int8()` mixed-precision matrix multiplication. Features exceeding this threshold are extracted and processed in 16-bit precision.
- **Implementation**: Configured via the `threshold` parameter in `Linear8bitLt` (`tests/test_modules.py:25-45`).
- **Sources**: `tests/test_modules.py:25-45` [tests/test_modules.py]()

---

## Optimization and Memory Management

### Paged Optimizers
Optimizers (such as `PagedAdamW`, `PagedLion`, `PagedAdEMAMix`) that utilize CUDA Unified Memory (or managed memory) to automatically page out optimizer states to CPU RAM during peak memory pressure (e.g., during large activation memory allocations) and page them back to GPU VRAM when needed.
- **Implementation**: Managed globally via `GlobalPageManager` in `bitsandbytes/functional.py:25-48` and paged buffer allocation functions like `get_paged` (`bitsandbytes/functional.py:91-99`).
- **Sources**: `bitsandbytes/functional.py:25-99` [bitsandbytes/functional.py](), `tests/test_optim.py:38-49` [tests/test_optim.py]()

### GlobalOptimManager
A singleton manager that tracks parameter configurations and allows granular per-parameter optimizer overrides (e.g., forcing specific layers to use 32-bit states while others use 8-bit states, or registering module overrides).
- **Implementation**: Defined as `GlobalOptimManager` in `bitsandbytes/optim/optimizer.py:26-116`.
- **Sources**: `bitsandbytes/optim/optimizer.py:26-116` [bitsandbytes/optim/optimizer.py]()

---

## Hardware Backends and Low-Level Kernels

### igemmlt / gemv_4bit
Specialized low-level CUDA assembly/matrix multiplication routines optimized for integer matrix multiplication (`igemm`) and 4-bit general matrix-vector/matrix-matrix operations (`gemv_4bit`).
- **Sources**: `csrc/ops.cu` [bitsandbytes/ops.cu]()

### Compute Capability
The version number of an NVIDIA GPU's architecture (e.g., `sm_75` for Turing, `sm_80` for Ampere, `sm_89` for Ada Lovelace, `sm_90` for Hopper) that dictates which CUDA instruction sets, tile sizes, and hardware features can be dispatched by `bitsandbytes`.

### Multi-Backend Abstractions (HIP/ROCm, XPU, HPU, MPS)
Compute platform abstractions that enable `bitsandbytes` to run beyond CUDA. **HIP/ROCm** targets AMD GPUs, **XPU** targets Intel architectures, **HPU** targets Habana Gaudi accelerators, **MPS** targets Apple Silicon, and **CPU** provides fallback vector implementations.
- **Sources**: `csrc/ops.cu:13-37` [csrc/ops.cu](), `tests/test_functional.py:116-126` [tests/test_functional.py]()

---

## Conceptual Mapping Diagrams

### Quantization Concepts to Code Entities
The following diagram maps high-level quantization terms and configurations to their respective code structures and functions in `bitsandbytes`:

```mermaid
graph TD
    A["NF4 Quantization"] -->|calls| B["dQuantizeNF4 / csrc/kernels.cu"]
    C["Blockwise Quantization"] -->|invokes| D["quantizeBlockwise / csrc/ops.cu"]
    E["QuantState Metadata"] -->|encapsulates| F["QuantState / bitsandbytes/functional.py"]
    G["Double Quantization"] -->|stores| H["absmax / csrc/ops.cu"]
    
    B -.->|lookup table| I["nf4_dequantization_lut"]
    D -.->|grid configuration| J["kQuantizeBlockwise"]
```
*Sources: `bitsandbytes/functional.py:169-191` [bitsandbytes/functional.py](), `csrc/kernels.cu:26-43` [csrc/kernels.cu](), `csrc/ops.cu:43-81` [csrc/ops.cu]()*

### Optimization and Paged Memory to Code Entities
The following diagram connects memory-efficient training concepts to their corresponding Python and C++ classes:

```mermaid
graph TD
    A["Paged Optimizers"] -->|uses| B["GlobalPageManager / bitsandbytes/functional.py"]
    B -->|allocates via| C["cget_managed_ptr / lib"]
    D["Per-Parameter Overrides"] -->|managed by| E["GlobalOptimManager / bitsandbytes/optim/optimizer.py"]
    F["8-bit Optimizer State"] -->|inherits from| G["Optimizer8bit / bitsandbytes/optim/optimizer.py"]
    
    C -->|manages| H["Managed Paged Tensors"]
    E -->|updates config| I["pid2config"]
```
*Sources: `bitsandbytes/functional.py:25-99` [bitsandbytes/functional.py](), `bitsandbytes/optim/optimizer.py:26-187` [bitsandbytes/optim/optimizer.py]()*