<!-- source: DeepWiki mcp.deepwiki.com · repo JustVugg/colibri · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [c/coli](c/coli)
- [docs/ENVIRONMENT.md](docs/ENVIRONMENT.md)
- [docs/MAINTAINING-DOCS.md](docs/MAINTAINING-DOCS.md)
- [docs/cuda.md](docs/cuda.md)
- [docs/grammar-draft.md](docs/grammar-draft.md)
- [docs/media/colibri-atlas.png](docs/media/colibri-atlas.png)
- [docs/media/colibri-brain.png](docs/media/colibri-brain.png)
- [docs/media/colibri-dashboard.png](docs/media/colibri-dashboard.png)
- [docs/media/colibri-metrics.png](docs/media/colibri-metrics.png)
- [docs/media/colibri-mobile.png](docs/media/colibri-mobile.png)
- [docs/metal.md](docs/metal.md)
- [docs/vulkan.md](docs/vulkan.md)

</details>



**colibrì** is a lightweight inference engine designed to run frontier **Mixture-of-Experts (MoE)** models—ranging from **744B (GLM-5.2)** to **2.8T (Kimi K3)** parameters—on consumer-grade and heterogeneous hardware [README.md:16-23](). It treats storage (NVMe), RAM, and VRAM as a single managed inference hierarchy, allowing massive models to run on machines with as little as 25 GB of RAM [README.md:18-19](), [c/coli:4]().

The project is written in pure C with zero engine dependencies, focusing on efficiency, portability, and faithful architectural implementation of state-of-the-art models [README.md:17-18]().

## Design Philosophy

The core premise of colibrì is that while a model like GLM-5.2 has 744 billion parameters, only a small fraction is activated per token. By treating memory as a multitier hierarchy, colibrì removes proprietary hardware dependencies [README.md:72-75]().

### Core Strategies
*   **AI Memory Multitiering**: VRAM, RAM, and NVMe are placement tiers for the same weights. Limited fast memory changes inference speed, not model semantics [README.md:18-19](), [README.md:32-37]().
*   **Resident vs. Streaming Weights**: The engine splits models into resident parts (embeddings, attention, shared experts) that stay in RAM/VRAM, and routed experts that reside on disk and are streamed on demand [README.md:93-94](), [docs/cuda.md:3-6]().
*   **Weight JIT & Expert Cache**: Measured routing heat drives a per-layer LRU cache, a learned pinned hot-store (`.coli_usage`), and one-layer-ahead prefetching [README.md:95-98](), [docs/vulkan.md:47]().
*   **Heterogeneous Execution**: CPU, CUDA, Metal, and Vulkan backends share one runtime and can be combined to overlap compute and I/O [README.md:103-105](), [docs/vulkan.md:3-7]().
*   **Lossless Speculation**: Native Multi-Token Prediction (MTP), n-gram fallbacks, and grammar-forced drafts (GBNF) generate multiple tokens per forward pass without sacrificing quality [README.md:110-112](), [docs/grammar-draft.md:10-19]().

### System Architecture to Code Mapping

The following diagram maps the logical components of the colibrì system to their respective implementations.

**System Entity Mapping**
```mermaid
graph TD
    subgraph ["User Interface & Orchestration"]
        [CLI_Entry] --> ["c/coli (Python Wrapper)"]
        ["c/coli (Python Wrapper)"] --> [Resource_Planner]
        [Resource_Planner] --> ["resource_plan.py"]
        ["c/coli (Python Wrapper)"] --> [API_Server]
        [API_Server] --> ["openai_server.py"]
    end

    subgraph ["Inference Engines (C)"]
        [GLM_Core] --> ["c/colibri.c"]
        [Kimi_Core] --> ["c/kimi_k3.c"]
        [Inkling_Core] --> ["c/inkling.c"]
        [OLMoE_Core] --> ["c/olmoe.c"]
        [Backends] --> ["backend_cuda.cu"]
        [Backends] --> ["backend_metal.mm"]
        [Backends] --> ["backend_vulkan.c"]
    end

    subgraph ["Shared C Headers"]
        [Engine_Core] --> ["st.h (Safetensors I/O)"]
        [Engine_Core] --> ["tok.h (BPE Tokenizer)"]
        [Engine_Core] --> ["quant.h (SIMD Kernels)"]
        [Engine_Core] --> ["sample.h (Sampling)"]
    end

    [CLI_Entry] -- "Subprocess" --> [GLM_Core]
    [API_Server] -- "Serve Protocol" --> [GLM_Core]
```
Sources: [README.md:21-23](), [c/coli:1-16](), [docs/ENVIRONMENT.md:9-18](), [docs/vulkan.md:3-7]()

## Repository Structure

The repository separates high-performance C inference engines from Python-based tooling for model preparation and user interaction.

| Category | Key Files | Responsibility |
| :--- | :--- | :--- |
| **Engines** | `c/colibri.c`, `c/kimi_k3.c`, `c/inkling.c` | Model-specific forward passes, MoE routing, and layer logic [docs/ENVIRONMENT.md:13-18](). |
| **Backends** | `backend_cuda.cu`, `backend_metal.mm`, `backend_vulkan.c` | GPU acceleration for resident weights and expert math [docs/cuda.md:1-6](), [docs/metal.md:3-7](), [docs/vulkan.md:3-7](). |
| **CLI** | `c/coli` | Primary entry point for `chat`, `serve`, `plan`, and `doctor` [c/coli:6-15](). |
| **Tooling** | `convert_fp8_to_int4.py`, `download_glm52.py` | Quantization pipeline and model acquisition [c/coli:14](). |
| **Planning** | `resource_plan.py`, `doctor.py` | Hardware discovery and memory budget allocation [c/coli:10-12](). |

For a comprehensive file-by-file breakdown, see [Repository Layout](#1.2).

## Data Flow: From Disk to Token

The diagram below illustrates how weights are handled during a single inference step.

**Inference Data Flow**
```mermaid
flowchart LR
    subgraph ["Storage Hierarchy"]
        [Experts_int4]
        [Dense_Weights_int4]
    end

    subgraph ["Placement Tiers"]
        [VRAM_Hot]
        [RAM_Warm]
        [Disk_Cold]
    end

    subgraph ["C Engine Subsystems"]
        [Router] --> [Batch_Union]
        [Batch_Union] --> [Expert_Loader]
        [Expert_Loader] --> [LRU_ecache]
        [LRU_ecache] --> [Dequant_Kernels]
        [Dequant_Kernels] --> [MatMul]
    end

    [Dense_Weights_int4] -- "Resident" --> [RAM_Warm]
    [Experts_int4] -- "Streaming" --> [Disk_Cold]
    [Disk_Cold] -- "O_DIRECT / pread" --> [Expert_Loader]
    [VRAM_Hot] -- "Resident Pipeline" --> [MatMul]
```
Sources: [README.md:93-102](), [docs/cuda.md:3-6](), [docs/vulkan.md:47-49](), [docs/grammar-draft.md:23-29]()

## Getting Started

To run colibrì, you need an engine binary and a compatible model (e.g., GLM-5.2 in `int4` format). The `coli` CLI automates hardware discovery and resource planning to ensure the model fits your specific system [c/coli:10-11](), [README.md:196-197]().

For step-by-step instructions, see [Getting Started](#1.1).

## Child Sections

*   **[Getting Started](#1.1)**: Prerequisites (RAM, NVMe, OS), building from source, downloading the model, and launching your first session.
*   **[Repository Layout](#1.2)**: A concise map of every file in the repository and their roles.

---

