<!-- source: DeepWiki mcp.deepwiki.com · repo JustVugg/colibri · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [c/Makefile](c/Makefile)
- [c/backend_cuda.cu](c/backend_cuda.cu)
- [c/backend_cuda.h](c/backend_cuda.h)
- [c/backend_gpu_compat.h](c/backend_gpu_compat.h)
- [c/backend_vulkan.c](c/backend_vulkan.c)
- [c/backend_vulkan.h](c/backend_vulkan.h)
- [c/coli](c/coli)
- [c/colibri.c](c/colibri.c)
- [c/doctor.py](c/doctor.py)
- [c/inkling.c](c/inkling.c)
- [c/kv_prefix.h](c/kv_prefix.h)
- [c/openai_server.py](c/openai_server.py)
- [c/resource_plan.py](c/resource_plan.py)
- [c/shaders/attention_absorb.comp](c/shaders/attention_absorb.comp)
- [c/shaders/qmatmul.comp](c/shaders/qmatmul.comp)
- [c/shaders/qmatmul.spv](c/shaders/qmatmul.spv)
- [c/shaders/qmatmul_gate_up.comp](c/shaders/qmatmul_gate_up.comp)
- [c/shaders/rmsnorm.comp](c/shaders/rmsnorm.comp)
- [c/tests/test_anthropic_messages.py](c/tests/test_anthropic_messages.py)
- [c/tests/test_backend_cuda.cu](c/tests/test_backend_cuda.cu)
- [c/tests/test_cli_output.py](c/tests/test_cli_output.py)
- [c/tests/test_doctor.py](c/tests/test_doctor.py)
- [c/tests/test_env_defaults.py](c/tests/test_env_defaults.py)
- [c/tests/test_grouped_g4_cuda.cu](c/tests/test_grouped_g4_cuda.cu)
- [c/tests/test_kv_prefix.c](c/tests/test_kv_prefix.c)
- [c/tests/test_openai_server.py](c/tests/test_openai_server.py)
- [c/tests/test_ragged_attention.cu](c/tests/test_ragged_attention.cu)
- [c/tests/test_resource_plan.py](c/tests/test_resource_plan.py)
- [c/tests/test_vk_mxfp4.c](c/tests/test_vk_mxfp4.c)
- [c/tools/convert_inkling_dense_int4.py](c/tools/convert_inkling_dense_int4.py)
- [docs/ENVIRONMENT.md](docs/ENVIRONMENT.md)
- [docs/MAINTAINING-DOCS.md](docs/MAINTAINING-DOCS.md)
- [docs/api.md](docs/api.md)
- [docs/benchmarks.md](docs/benchmarks.md)
- [docs/cuda.md](docs/cuda.md)
- [docs/grammar-draft.md](docs/grammar-draft.md)
- [docs/inkling.md](docs/inkling.md)
- [docs/metal.md](docs/metal.md)
- [docs/serve_protocol.md](docs/serve_protocol.md)
- [docs/vulkan.md](docs/vulkan.md)

</details>



This page provides definitions for the specialized terminology, architectural concepts, and domain-specific abbreviations used throughout the **colibrì** codebase.

### Core Architecture Concepts

#### GLM-5.2 (`glm_moe_dsa`)
The primary model architecture supported by the engine. It is a Mixture-of-Experts (MoE) transformer featuring Multi-Head Latent Attention (MLA) and a specialized routing mechanism.
*   **Implementation**: The forward pass logic is encapsulated in `c/colibri.c` [c/colibri.c:1-18]().
*   **Key File**: `c/colibri.c` [c/colibri.c:112-120]().

#### Mixture-of-Experts (MoE)
A sparse neural network architecture where only a subset of parameters (experts) is activated for each token. In GLM-5.2, there are 256 experts per layer, with 8 routed experts selected per token [README.md:16-18]().
*   **Streaming MoE**: The technique of keeping experts on disk and loading them into RAM only when needed by the router [README.md:87-90]().

#### Multi-Head Latent Attention (MLA)
An attention mechanism that uses low-rank compression (LoRA) for Keys and Values to drastically reduce the KV-cache size.
*   **Compressed KV-Cache**: Instead of storing full K/V heads, colibrì stores a latent vector and reconstructs necessary components on-the-fly, achieving a 57x reduction in state size [README.md:100-103]().
*   **Weight Absorption**: An optimization for the decode phase where the `kv_b` projection is absorbed into the query, avoiding per-token reconstruction of the full KV manifold [c/backend_cuda.h:114-117]().

#### MTP (Multi-Token Prediction)
A specialized "drafting" head (layer 78 in GLM-5.2) that predicts multiple future tokens in a single forward pass to accelerate inference via speculative decoding [README.md:110-112]().
*   **Data Structure**: Managed via `mtpL` in the `Model` struct [c/colibri.c:166-166]().

---

### Memory and I/O Terms

#### Resident Weights
Tensors that remain in RAM throughout the entire execution. This includes embeddings, attention projections, shared experts, and the language model head.
*   **Quantization**: Usually stored in `int4` or `int8` to fit within consumer RAM limits [c/colibri.c:10-13]().

#### Expert Cache (`ecache`)
A per-layer Least Recently Used (LRU) cache that manages expert weights in RAM.
*   **Logic**: If a required expert is not in the cache, it is loaded from disk via `expert_load` [c/colibri.c:139-140]().

#### Hot-Store / Auto-Pin
A mechanism that identifies frequently used experts based on `.coli_usage` statistics and "pins" them in RAM at startup to prevent disk I/O.
*   **Implementation**: Managed via the `pin` and `npin` arrays in the `Model` struct [c/colibri.c:141-141]().

#### O_DIRECT / F_NOCACHE
I/O flags used to bypass the Operating System's page cache. This is critical for maintaining predictable performance and preventing the "RSS bug" where the OS cache consumes all available system RAM [docs/ENVIRONMENT.md:78-81]().
*   **Twin FDs**: The system maintains "gemelli" (twin) file descriptors—one standard and one `O_DIRECT`—to optimize different read types [c/colibri.c:55-55]().

---

### Data Structures and Code Entities

| Term | Code Entity | Description |
| :--- | :--- | :--- |
| **QT** | `QT` [c/colibri.c:122-126]() | **Quantized Tensor**: Supports F32, INT8, INT4, INT2, and E8/IQ3 lattice formats [c/colibri.c:127-134](). |
| **ESlot** | `ESlot` [c/colibri.c:139-140]() | **Expert Slot**: A container for an expert's weights (`g`, `u`, `d` projections) and its memory buffer (`slab`). |
| **Shards** | `shards` [c/resource_plan.py:43-45]() | An index of all `.safetensors` files in the model directory, providing O(1) tensor lookup via a hash map. |
| **Model** | `Model` [c/colibri.c:141-180]() | The global state containing the configuration, resident weights, KV-cache, and expert cache. |

#### Data Flow: From Natural Language to Code Execution

The following diagram maps user interaction via the CLI to the internal C engine entities.

**Diagram: CLI to Engine Mapping**
```mermaid
graph TD
    User["User Prompt"] -- "coli chat" --> CLI["c/coli (Python CLI)"]
    CLI -- "Subprocess Piped I/O" --> Engine["c/colibri (C Engine)"]
    
    subgraph "Engine Internal Space"
        Engine --> Tok["tok_encode() (tok.h)"]
        Tok --> Fwd["forward() (colibri.c)"]
        Fwd --> Router["router sigmoid (Layer.router)"]
        Router -- "Expert Indices" --> ECache["ecache (LRU Management)"]
        ECache -- "Miss" --> Disk["pread (st.h)"]
        ECache -- "Hit" --> Matmul["matmul_i4 (quant.h)"]
    end
    
    Matmul --> Out["tok_decode()"]
    Out --> CLI
    CLI -- "MDStream" --> User
```
Sources: [c/coli:6-15](), [c/colibri.c:139-140](), [c/colibri.c:55-55](), [c/colibri.c:10-11]()

---

### Quantization and Kernels

#### Dequant-on-use
A strategy where weights are stored in low-precision (INT4/INT8/E8) and converted to floating point (F32) only at the moment of multiplication within the CPU registers [c/colibri.c:10-11]().

#### IDOT
Integer Dot-Product kernels. These use SIMD instructions like `VPDPBUSD` (AVX-VNNI) or `SMMLA` (NEON i8mm) to accelerate matrix multiplication by processing multiple 8-bit integers simultaneously [c/Makefile:77-79]().

#### E8 / IQ3
A lattice quantization format that packs 256 weights into 98 bytes (~3.06 bits/weight). It uses grid indices, parity-packed signs, and fp16 super-scales [c/colibri.c:132-133]().
*   **Implementation**: `fmt=6` in the `QT` structure [c/colibri.c:132-133]().

---

### Alternative Engines

*   **Inkling**: A 975B hybrid MoE engine using sliding-window attention and depthwise short convolutions [c/inkling.c:1-17]().
*   **Kimi K3**: A 2.8T MoE engine featuring KDA (Kimi Delta Attention) recurrence and native MXFP4 quantization [c/kimi_k3.c:1-23]().
*   **OLMoE**: A 7B parameter MoE used as a Stage-A validation target [README.md:21-22]().
*   **DeepSeek V4**: A 284B parameter MoE engine [README.md:21-22]().

**Diagram: Weight Management Pipeline**
```mermaid
graph LR
    HF["HuggingFace (FP8)"] -- "coli convert" --> ST["STADIO B (.safetensors)"]
    
    subgraph "Conversion Logic"
        ST --> Classify["classify() (Tensor Type)"]
        Classify -- "Resident" --> Q4["quant_int4()"]
        Classify -- "Expert" --> QX["quant_e8() / quant_intx()"]
    end
    
    ST -- "st_init()" --> Shards["shards (st.h)"]
    Shards -- "st_find()" --> QT["QT (colibri.c)"]
```
Sources: [c/colibri.c:122-126](), [c/resource_plan.py:37-45](), [c/inkling.c:1-17](), [c/kimi_k3.c:1-23]()

---
**Sources:**
*   [c/colibri.c:1-180]()
*   [c/coli:1-158]()
*   [README.md:1-115]()
*   [c/inkling.c:1-141]()
*   [c/backend_cuda.h:1-135]()
*   [c/resource_plan.py:1-163]()
*   [docs/ENVIRONMENT.md:1-85]()
*   [c/Makefile:1-145]()