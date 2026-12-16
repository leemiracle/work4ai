<!-- source: DeepWiki mcp.deepwiki.com · repo JustVugg/colibri · page 3 Inference Engine (colibri.c) · fetched 2026-11-19 -->

# Inference Engine (colibri.c)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [c/Makefile](c/Makefile)
- [c/coli](c/coli)
- [c/colibri.c](c/colibri.c)

</details>



The core of **colibrì** is a high-performance C inference engine designed to run the GLM-5.2 (744B MoE) model on consumer hardware. The engine achieves this by implementing a **streaming Mixture-of-Experts (MoE)** architecture, where only the dense "resident" weights stay in RAM, while the massive library of routed experts is streamed from disk on demand.

The engine is contained primarily within `c/colibri.c`, a single-file implementation that handles model loading, memory management, the forward pass logic, and the speculative decoding loop.

### System Overview

The engine manages three distinct memory spaces to balance the 744B parameter count against limited RAM:

1.  **Resident Memory**: Stores embeddings, Multi-Head Latent Attention (MLA) projections, shared experts, and the LM head. At `int4` quantization, this occupies ~9.9 GB [c/colibri.c:10-13]().
2.  **Expert Cache (LRU)**: A per-layer cache in RAM that stores recently used experts to avoid redundant disk I/O [c/colibri.c:139-141]().
3.  **Disk Storage**: The full set of 19,456 routed experts (~370 GB in `int4`) stored in `.safetensors` shards, managed via `st_load` [c/colibri.c:55](), [README.md:58-61]().

### Core Components

The following diagram illustrates the relationship between the main C structures and the inference flow.

**Engine Architecture and Data Flow**
```mermaid
graph TD
    subgraph "Resident RAM"
        M["Model struct"]
        M --> C["Cfg c"]
        M --> L["Layer* L (Dense Projections)"]
        M --> EC["ESlot** ecache (LRU Cache)"]
        M --> PIN["ESlot** pin (Hot-Store)"]
    end

    subgraph "Forward Pass (main loop)"
        F["transformer_forward"]
        F --> MLA["MLA Attention"]
        F --> ROUTE["Router (Sigmoid)"]
        F --> MOE["moe() Dispatcher"]
    end

    subgraph "Disk (NVMe)"
        ST["shards S (st_load)"]
    end

    MOE -- "Cache Miss" --> LOAD["expert_load (pread + O_DIRECT)"]
    LOAD -- "Stream" --> ST
    LOAD -- "Populate" --> EC
    MLA -- "KV-Cache" --> KVC["Compressed KV (kv_lora / qk_rope)"]
```
Sources: [c/colibri.c:112-120](), [c/colibri.c:137-143](), [README.md:93-102]()

---

### Subsystems and Child Pages

#### 3.1 Model Architecture and Forward Pass
The engine implements the `glm_moe_dsa` architecture [c/colibri.c:1-5](). Key features include a DeepSeek-V3-style sigmoid router with `noaux_tc` (no auxiliary loss, top-centered) and a `routed_scaling_factor` to maintain activation variance [c/colibri.c:4-5](). The first few layers are treated as fully dense (no MoE) via `first_dense` configuration to stabilize early representations [c/colibri.c:113-115]().
*   **For details, see [Model Architecture and Forward Pass](#3.1)**
*   *Key Entities*: `transformer_forward`, `Cfg`, `Layer` [c/colibri.c:112-120]().

#### 3.2 Multi-Head Latent Attention (MLA)
To handle GLM-5.2's massive head count efficiently, colibrì uses MLA to compress the KV-cache [c/colibri.c:3](). By storing only the latent vector and RoPE-sensitive parts, the memory footprint is reduced from 32,768 to 576 floats per token [README.md:107-109](). The engine supports interleaved partial RoPE and weight absorption optimization for the decode phase [c/colibri.c:3-4]().
*   **For details, see [Multi-Head Latent Attention (MLA)](#3.2)**
*   *Key Entities*: `kv_lora`, `qk_rope`, `qk_nope` [c/colibri.c:114-115]().

#### 3.3 Streaming MoE and Expert Cache
This is the "heart" of the engine's memory efficiency. It uses a per-layer LRU cache (`ecache`) and a "Hot-Store" mechanism that pins frequently used experts into RAM based on past usage (`.coli_usage`) [c/colibri.c:65](). Experts are loaded using `O_DIRECT` and `pread` to bypass OS overhead, with a `PILOT` thread used for asynchronous prefetching [c/colibri.c:27-28]().
*   **For details, see [Streaming MoE and Expert Cache](#3.3)**
*   *Key Entities*: `ESlot`, `expert_load`, `cap_for_ram`, `PILOT` [c/colibri.c:27-28](), [c/colibri.c:137-143]().

#### 3.4 Speculative Decoding (MTP and N-gram)
To overcome disk latency, the engine uses Multi-Token Prediction (MTP). It utilizes GLM-5.2's native MTP head (layer 78) to draft multiple tokens, which are then verified in a single parallel forward pass [README.md:110-111](). This is supplemented by n-gram draft prompt-lookup fallbacks.
*   **For details, see [Speculative Decoding (MTP, N-gram, and Corpus Draft)](#3.4)**
*   *Key Entities*: `mtpL`, `spec_decode`, `step_all` [c/colibri.c:64]().

#### 3.5 Quantization Kernels
The engine performs "dequant-on-use." Weights are stored in various formats including `INT4`, `INT8`, or `E8/IQ3` lattice and expanded during dot products [c/colibri.c:122-130](). It features specialized SIMD kernels (AVX2, AVX-512, NEON) and GPU backends (CUDA/Metal/Vulkan) for integer matrix multiplication [c/Makefile:72-82]().
*   **For details, see [Quantization Kernels](#3.5)**
*   *Key Entities*: `QT` (Quantized Tensor), `matmul_qt`, `idot` kernels [c/colibri.c:122-134]().

#### 3.6 Sampling, Grammar, and Output Filtering
The engine includes robust sampling logic and GBNF grammar constraints [c/colibri.c:61-63](). It supports temperature, top-p, and top-k sampling, along with JSON-schema-to-GBNF compilation for structured output via `schema_gbnf.h`.
*   **For details, see [Sampling, Grammar, and Output Filtering](#3.6)**
*   *Key Entities*: `grammar.h`, `schema_gbnf.h`, `tok.h` [c/colibri.c:59-63]().

---

### Logic to Code Mapping

The following diagram maps high-level inference concepts to the specific C functions and structures that implement them in `colibri.c`.

**Conceptual Mapping to Code Entities**
```mermaid
graph LR
    subgraph "Logic Space"
        IO["Expert Streaming"]
        COMP["KV Compression"]
        SIMD["Fast Math"]
        SPEC["Speculation"]
    end

    subgraph "Code Entity Space"
        IO_C["expert_load() / st_read_raw()"]
        COMP_C["MLA / kv_lora / qk_rope"]
        SIMD_C["matmul_qt() / idot()"]
        SPEC_C["spec_decode / mtpL"]
    end

    IO --> IO_C
    COMP --> COMP_C
    SIMD --> SIMD_C
    SPEC --> SPEC_C
```
Sources: [c/colibri.c:122-134](), [c/colibri.c:114-115](), [c/colibri.c:137-143](), [c/st.h:55]()

---

