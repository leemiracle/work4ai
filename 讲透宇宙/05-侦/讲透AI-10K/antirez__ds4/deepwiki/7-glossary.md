<!-- source: DeepWiki mcp.deepwiki.com · repo antirez/ds4 · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QA_BEFORE_RELEASES.md](QA_BEFORE_RELEASES.md)
- [README.md](README.md)
- [ds4.c](ds4.c)
- [ds4_gpu.h](ds4_gpu.h)
- [ds4_metal.m](ds4_metal.m)
- [tests/dspark_acceptance_fixture.sh](tests/dspark_acceptance_fixture.sh)

</details>





## Purpose and Scope
This page defines the core terminology, abbreviations, model-architecture concepts, quantization formats, hardware platforms, and subsystem mechanisms used throughout the `ds4` codebase. It serves as a technical reference linking high-level model and system concepts directly to their C/Objective-C/CUDA code entities and configuration files.

---

## 1. Core Model Families & Architecture Concepts

### DeepSeek V4 Flash / PRO and V4.1
- **DeepSeek V4 Flash & PRO**: Mixture-of-Experts (MoE) transformer models featuring Compressed Sparse Attention (CSA), multi-head latent attention (MLA), and manifold-constrained hyper-connections (`mHC`) [MODEL_CARD.md:9-29](). Flash is the smaller efficient model (284B total, 13B active) [MODEL_CARD.md:14-16](); Pro is the large frontier scale (1.6T total, 49B active) [MODEL_CARD.md:14-17]().
- **DeepSeek V4.1 Flash**: An evolutionary variant integrating Engram disk-only weight storage and DSpark speculative execution support [README.md:5-12]().
- **Code Pointers**: `ds4.c` [ds4.c:1-30](), `MODEL_CARD.md` [MODEL_CARD.md:1-50]().
Sources: [ds4.c:1-30](), [README.md:5-12]()

### GLM 5.2 / 5.3 and GLM 5.3 Flash
- **GLM 5.2 & 5.3**: Transformer families supported by `ds4` featuring KDA recurrent attention, mHC connections, and pool-4 DSA indexers [README.md:5-15]().
- **Code Pointers**: `ds4.c` [README.md:10-15](), `MODEL_CARD.md` [MODEL_CARD.md:1-20]().
Sources: [README.md:5-15]()

### Qwen3.8 Flash Next
- **Qwen3.8 Flash Next**: A model family supported in Metal and CUDA backends featuring native n-gram acceleration and specialized `qwen4` GPU kernels [README.md:5-15]().
- **Code Pointers**: `ds4.c` [README.md:10-15](), `docs/QWEN38_FLASH_NEXT.md` [README.md:12-12]().
Sources: [README.md:5-15]()

### MLA (Multi-Head Latent Attention)
- **Definition**: A low-rank key-value compression mechanism used in DeepSeek architectures that compresses KV activations into latent vectors to drastically reduce KV memory footprint during long-context inference.
- **Code Pointers**: `ds4.c` [ds4.c:1-50](), `ds4_gpu.h` [ds4_gpu.h:13-30]().
Sources: [ds4.c:1-50](), [ds4_gpu.h:13-30]()

### KDA (Kernelized Dense Attention / Recurrent Attention)
- **Definition**: Recurrent attention variant used in GLM 5.2/5.3 that blends linear recurrence with local attention windows to maintain long-context performance with constant state size.
- **Code Pointers**: `ds4.c` [ds4.c:1-40](), `README.md` [README.md:10-15]().
Sources: [ds4.c:1-40](), [README.md:10-15]()

### DSA Indexer (Dynamic Sparse Attention Indexer)
- **Definition**: A specialized attention indexer sub-network (e.g., pool-4 indexer in GLM and DeepSeek V4) that scores and selects top-k compressed historical KV rows for attention evaluation.
- **Code Pointers**: `ds4.c` [MODEL_CARD.md:30-50](), `ds4_gpu.h` [ds4_gpu.h:30-50]().
Sources: [ds4_gpu.h:30-50]()

### Hyper-Connection / mHC (Manifold-Constrained Hyper-Connections)
- **Definition**: Architectural connection blocks (Sinkhorn-based or manifold-constrained) that improve signal propagation stability across deep layers and routed MoE experts.
- **Code Pointers**: `ds4_metal.m` [ds4_metal.m:1-50](), `ds4_gpu.h` [ds4_gpu.h:100-145]().
Sources: [ds4_metal.m:1-50](), [ds4_gpu.h:100-145]()

### MoE (Mixture-of-Experts) & SwiGLU
- **MoE**: Sparse expert routing mechanism where each token dynamically activates a subset of expert FFN networks (e.g., routed experts + shared experts) [MODEL_CARD.md:11-18]().
- **SwiGLU**: Swish-gated linear unit activation function used in FFN layers, frequently fused into single GPU kernels (`dense.metal`, `glu.metal`) [README.md:1-30]().
- **Code Pointers**: `ds4.c` [ds4.c:1-60](), `ds4_gpu.h` [ds4_gpu.h:60-100]().
Sources: [ds4.c:1-60](), [ds4_gpu.h:60-100]()

### RoPE / YaRN and RMSNorm / BPE
- **RoPE / YaRN**: Rotary Position Embeddings with Yet another RoPE extensioN (YaRN) scaling for long-context interpolation [ds4_gpu.h:1-40]().
- **RMSNorm**: Root Mean Square Layer Normalization applied prior to attention and FFN blocks [ds4_gpu.h:1-50]().
- **BPE**: Byte-Pair Encoding tokenizer customized for chat template rendering and special control tokens [gguf-tools/imatrix/dataset/build_ds4_imatrix_dataset.py:30-50]().
- **Sources**: `ds4.c` [ds4.c:1-50](), `ds4_gpu.h` [ds4_gpu.h:1-50](), `MODEL_CARD.md` [MODEL_CARD.md:1-50]()
Sources: [ds4.c:1-50](), [ds4_gpu.h:1-50]()

---

## 2. Subsystems and Advanced Features

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DSML** | DeepSeek Markup Language syntax used for structured tool calls, parameter passing, and agent interactions. | [gguf-tools/imatrix/dataset/build_ds4_imatrix_dataset.py:40-70]() |
| **MTP** | Multi-Token Prediction speculative decoding mechanism using draft heads to propose future tokens. | [ds4.h:120-140]() |
| **DSpark** | Specialized DeepSeek speculative execution runtime utilizing confidence thresholds and auxiliary support models. | [tests/dspark_acceptance_fixture.sh:1-25](), [ds4.c:50-70]() |
| **Engram** | Disk-only weight and n-gram storage subsystem utilized by DeepSeek V4.1 and Qwen3.8 Flash Next for memory-efficient retrieval. | [ds4_engram.h:1-30](), [ds4.c:45-55]() |
| **SSD Streaming** | On-demand streaming of model weights and MoE experts from fast NVMe SSDs into a resident GPU/RAM expert cache. | [README.md:20-25](), [ds4.c:1-50]() |
| **TP / EP** | Tensor Parallelism (splitting matrix multiplies across nodes/devices) and Expert Parallelism (partitioning MoE expert sets). | [ds4_tp.h:1-40](), [ds4_distributed.c:1-50]() |
| **Pipeline Parallelism** | Distributing sequential model layers across multiple networked nodes using the DS4D wire protocol. | [README.md:38-42](), [ds4_distributed.c:1-100]() |
| **KV Tiers** | Memory tiering for key-value caches comprising raw uncompressed sliding window bytes, time-axis compressed bytes, and scratch workspace. | [ds4.h:170-190]() |
| **RDMA** | Remote Direct Memory Access over Thunderbolt or high-speed fabric used for ultra-low latency TP synchronization. | [QA_BEFORE_RELEASES.md:17-35](), [ds4_tp.c:50-120]() |
| **Context Compaction** | Runtime session history summarization to maintain execution within token buffer limits. | [QA_BEFORE_RELEASES.md:1-20](), [README.md:1-30]() |
| **Live Continuation** | Server-side capability to resume or continue generation streams across stateless API calls. | [README.md:1-30](), [ds4_server.c:1-50]() |

### Sources
`ds4.h` [ds4.h:1-100](), `ds4_distributed.c` [ds4_distributed.c:1-50](), `ds4_tp.c` [ds4_tp.c:1-50](), `tests/dspark_acceptance_fixture.sh` [tests/dspark_acceptance_fixture.sh:1-25](), `ds4.c` [ds4.c:45-55](), `README.md` [README.md:20-25](), [README.md:38-42](), `QA_BEFORE_RELEASES.md` [QA_BEFORE_RELEASES.md:17-35]()

---

## 3. Quantization Formats and Offline Tooling

| Format / Tool | Definition | Code Pointer |
| :--- | :--- | :--- |
| `IQ2_XXS` | Intelligent 2-bit asymmetric quantization format used for MoE gate and up projection weights. | [ds4_metal.m:40-55](), [gguf-tools/imatrix/README.md:1-20]() |
| `Q2_K` | 2-bit block quantization format used for MoE down-expert weights. | [ds4_metal.m:40-55](), [gguf-tools/imatrix/README.md:1-20]() |
| `Q4_K` | 4-bit block quantization format for standard MoE expert tensors. | [ds4_metal.m:40-55](), [gguf-tools/imatrix/README.md:140-160]() |
| `Q8_0` / `Q8_1` | 8-bit quantization formats for shared experts, projections, and activation staging. | [ds4_metal.m:40-55](), [ds4_cuda.cu:1-50]() |
| `MXFP4` | Mixed 4-bit floating point tensor format supported in specific hardware kernels. | [ds4_metal.m:40-55](), [ds4_gpu.h:1-50]() |
| `FP8` | 8-bit floating point precision used for base weights, attention intermediates, and KV cache compression. | [MODEL_CARD.md:74-87](), [ds4_gpu.h:150-170]() |
| `GGUF` | Unified model container format storing metadata, tensor directories, and quantized binary weights. | [ds4.c:1-25](), [gguf-tools/imatrix/README.md:1-20]() |
| `imatrix` | Activation importance matrix dataset and binary files used by quantizers to minimize error on frequently accessed columns. | [gguf-tools/imatrix/README.md:1-60]() |
| `MMQ` | Vendored llama.cpp mul_mat_q quantization dispatch tier for exact Q8_0 and quantized matrix multiplications. | [ds4_cuda.cu:1-50]() |
| `D2R` | Dequant-to-Register optimized weight loading and staging path in CUDA/Metal kernels. | [ds4_cuda.cu:1-50]() |
| **Repack Artifacts** | Derived GGUF binary files pre-repacked for target GPU memory alignments (Q8 aligned, IQ2, Q2_K). | [README.md:10-20](), [ds4.c:1-50]() |

### Sources
`ds4_metal.m` [ds4_metal.m:40-55](), `ds4.c` [ds4.c:1-50]()

---

## 4. Hardware Platforms

- **DGX Spark (GB10)**: NVIDIA multi-GPU high-performance server platform targeted by the `cuda-spark` build target (`make cuda-spark`) [README.md:21-25]().
- **Strix Halo (gfx1151)**: AMD APU platform featuring integrated high-bandwidth memory, supported by the ROCm backend (`make strix-halo`) [README.md:21-26]().
- **Sources**: `README.md` [README.md:21-26](), `QA_BEFORE_RELEASES.md` [QA_BEFORE_RELEASES.md:17-25]()

---

## 5. Natural Language to Code Entity Mapping

### System Concept to Engine & Session Entities
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Prompt["User Prompt & Chat Session"]
        Speculative["Speculative Decoding (DSpark/MTP)"]
        Quant["Quantization & Weights (IQ2_XXS/Q2_K/FP8)"]
    end

    subgraph "Code_Entity_Space"
        Engine["ds4_engine (ds4.h)"]
        Session["ds4_session (ds4.h)"]
        MetalRunner["ds4_metal.m / ds4_cuda.cu"]
        GGUFLoader["ds4_mmap_weights (ds4.c)"]
    end

    Prompt --> Session
    Session --> Engine
    Speculative --> Session
    Quant --> GGUFLoader
    GGUFLoader --> Engine
    Engine --> MetalRunner
    Session --> MetalRunner
```
**Sources:** [ds4.h:55-75](), [ds4.c:1-30](), [ds4_metal.m:30-50]()

### Distributed and Parallelism Interconnect
```mermaid
graph TD
    subgraph "Distributed_Architecture_Space"
        TP["Tensor Parallelism (TP)"]
        PP["Pipeline Parallelism (PP)"]
        RDMA["RDMA / Thunderbolt Transport"]
    end

    subgraph "Code_Entity_Space"
        TPModule["ds4_tp.c / ds4_tp.h"]
        DistModule["ds4_distributed.c / ds4_distributed.h"]
        WireProtocol["DS4D Wire Protocol Handlers"]
    end

    TP --> TPModule
    PP --> DistModule
    RDMA --> TPModule
    DistModule --> WireProtocol
```
**Sources:** [ds4_tp.h:1-40](), [ds4_distributed.c:1-50](), [ds4.c:45-55]()