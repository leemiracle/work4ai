<!-- source: DeepWiki mcp.deepwiki.com · repo JustVugg/colibri · page 8 Alternative Model Engines · fetched 2026-11-19 -->

# Alternative Model Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [c/coli](c/coli)
- [docs/ENVIRONMENT.md](docs/ENVIRONMENT.md)
- [docs/MAINTAINING-DOCS.md](docs/MAINTAINING-DOCS.md)
- [docs/cuda.md](docs/cuda.md)
- [docs/grammar-draft.md](docs/grammar-draft.md)
- [docs/metal.md](docs/metal.md)
- [docs/vulkan.md](docs/vulkan.md)

</details>



This page provides a high-level overview of the additional per-family inference engines available in the colibrì repository. While `colibri.c` is the primary engine for GLM-5.2, the project maintains specialized engines for other Mixture-of-Experts (MoE) architectures. These engines share core utilities like `st.h` (safetensors), `tok.h` (tokenizer), and `quant.h` (quantization) but implement unique forward passes, attention mechanisms, and routing logic specific to their model families [README.md:21-24]().

## Architecture Family Comparison

| Engine | Target Model | Active Params | Total Params | Key Innovation |
| :--- | :--- | :--- | :--- | :--- |
| `olmoe.c` | OLMoE-1B-7B | 1B | 7B | Stage-A validation target, merged expert format. |
| `inkling.c` | Inkling 975B | 41B | 975B | Hybrid SWA/Global attention, learned relative bias. |
| `kimi_k3.c` | Kimi K3 2.8T | 104B | 2.8T | KDA (Recurrent), AttnRes, Native MXFP4 streaming. |
| `deepseek_v4.c`| DeepSeek V4 | 21B | 284B | DSpark extension, dedicated CI tiny-model fixtures. |

**Sources:** [README.md:21-24](), [c/coli:149-155](), [docs/ENVIRONMENT.md:13-18]()

## Engine to Code Entity Mapping

The following diagram bridges the high-level engine names to their primary entry points and data structures within the codebase.

```mermaid
graph TD
    subgraph "Inference_Engines"
        OL["olmoe.c"]
        INK["inkling.c"]
        K3["kimi_k3.c"]
        DV4["deepseek_v4.c"]
    end

    subgraph "Core_Structures"
        M_OL["Model_OLMoE"]
        M_INK["Model_Inkling"]
        M_K3["Model_Kimi"]
        M_DV4["Model_DeepSeekV4"]
    end

    subgraph "Primary_Entry_Points"
        L_OL["olmoe_main"]
        L_INK["serve_loop"]
        L_K3["k3_main / K3CHAT1"]
        L_DV4["deepseek_v4_main"]
    end

    OL --> M_OL
    INK --> M_INK
    K3 --> M_K3
    DV4 --> M_DV4

    M_OL --> L_OL
    M_INK --> L_INK
    M_K3 --> L_K3
    M_DV4 --> L_DV4
```
**Sources:** [c/coli:149-155](), [docs/ENVIRONMENT.md:13-18](), [c/coli:70-87]()

---

## 8.1 OLMoE Engine (olmoe.c)

The `olmoe.c` engine served as the project's **Stage-A validation target**. It established the baseline for streaming MoE experts from disk on consumer hardware before the more complex GLM-5.2 implementation [docs/ENVIRONMENT.md:18]().

*   **Design:** Uses a float32 dense-resident architecture with a per-layer LRU expert cache utilizing int8 quantization.
*   **Merged Format:** Employs a `merged_weight` format for single-read expert loading to minimize I/O overhead.
*   **Validation:** Verified the core streaming MoE design and pilot prefetcher against `ref.json` reference outputs.

For details, see [OLMoE Engine (olmoe.c)](#8.1).

**Sources:** [docs/ENVIRONMENT.md:18](), [c/coli:153]()

---

## 8.2 Inkling Engine (inkling.c)

The `inkling.c` engine supports the **Inkling 975B** MoE. It manages a massive parameter count (41B active) using architectural features designed for long-context efficiency [c/coli:151]().

*   **Hybrid Attention:** Combines sliding-window attention (SWA) with global attention (KDA) and depthwise short convolutions (`sconv`).
*   **Routing:** Utilizes a sigmoid router with adaptive TOPP trimming and shared experts to optimize routing stability.
*   **Backends:** Features a CUDA BF16 resident backend (`backend_cuda_ink.cu`) and supports dense-int4g64 conversion for systems with limited RAM.

For details, see [Inkling Engine (inkling.c)](#8.2).

**Sources:** [c/coli:151](), [docs/ENVIRONMENT.md:17]()

---

## 8.3 Kimi K3 Engine (kimi_k3.c)

The `kimi_k3.c` engine handles the **2.8T Kimi K3** MoE, representing the upper bound of model scale currently supported by the colibrì framework [c/coli:152]().

*   **KDA & MLA:** Implements Kimi Delta Attention recurrence with delta-rule updates and Multi-Head Latent Attention (MLA) with NoPE.
*   **MXFP4 Native:** Supports native MXFP4 quantization (`matmul_mxfp4`) to stream weights with minimal precision loss.
*   **Interface:** Uses the `K3CHAT1` wire protocol and Rank-BPE tokenizer with a Han pre-tokenizer for optimized Chinese language processing.

For details, see [Kimi K3 Engine (kimi_k3.c)](#8.3).

**Sources:** [c/coli:152](), [docs/ENVIRONMENT.md:16]()

---

## 8.4 DeepSeek V4 Engine (deepseek_v4.c)

The `deepseek_v4.c` engine is the latest addition, targeting the **DeepSeek V4 Flash** (284B) model [c/coli:150]().

*   **DSpark Extension:** Integrates the DSpark extension (`deepseek_v4_dspark.inc`) for specialized computation patterns.
*   **CI Infrastructure:** Includes a dedicated `deepseek_v4_tiny/` fixture and a test suite covering prefix reuse and CLI integration to ensure stability.
*   **Build System:** Managed via a dedicated `Makefile.deepseek-v4` to handle specific dependencies and optimizations.

For details, see [DeepSeek V4 Engine (deepseek_v4.c)](#8.4).

**Sources:** [c/coli:150](), [README.md:21-22]()

---

## System Architecture: Engine & Quantization Mapping

This diagram shows how different engines interact with the shared quantization kernels and the storage layer.

```mermaid
graph LR
    subgraph "Engine_Layers"
        OL["olmoe.c"]
        INK["inkling.c"]
        K3["kimi_k3.c"]
        DV4["deepseek_v4.c"]
    end

    subgraph "Quantization_Kernels"
        I8["matmul_q_Int8"]
        I4["matmul_i4_GS64"]
        MX["matmul_mxfp4"]
        IQ3["matmul_iq3"]
    end

    subgraph "Storage_IO"
        ST["st.h_Safetensors"]
        OD["O_DIRECT_pread"]
    end

    OL --> I8
    INK --> I4
    K3 --> MX
    DV4 --> IQ3

    I8 & I4 & MX & IQ3 --> ST
    ST --> OD
```
**Sources:** [docs/ENVIRONMENT.md:13-18](), [docs/vulkan.md:47-49](), [docs/cuda.md:10-14]()

---

