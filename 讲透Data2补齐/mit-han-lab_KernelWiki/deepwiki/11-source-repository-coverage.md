<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/KernelWiki · page 11 Source Repository Coverage · fetched 2026-11-22 -->

# Source Repository Coverage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [candidates/README.md](candidates/README.md)
- [candidates/flashinfer.yaml](candidates/flashinfer.yaml)
- [data/core-prs-allowlist.yaml](data/core-prs-allowlist.yaml)
- [data/schemas.yaml](data/schemas.yaml)
- [scripts/generate-pr-pages.py](scripts/generate-pr-pages.py)
- [sources/prs/cutlass/PR-2466.md](sources/prs/cutlass/PR-2466.md)
- [sources/prs/cutlass/PR-2472.md](sources/prs/cutlass/PR-2472.md)
- [sources/prs/flashinfer/PR-1548.md](sources/prs/flashinfer/PR-1548.md)
- [sources/prs/flashinfer/PR-1668.md](sources/prs/flashinfer/PR-1668.md)
- [sources/prs/flashinfer/PR-2387.md](sources/prs/flashinfer/PR-2387.md)
- [sources/prs/sglang/PR-3056.md](sources/prs/sglang/PR-3056.md)
- [sources/prs/sglang/PR-5390.md](sources/prs/sglang/PR-5390.md)
- [sources/prs/sglang/PR-5432.md](sources/prs/sglang/PR-5432.md)
- [sources/prs/vllm/PR-16032.md](sources/prs/vllm/PR-16032.md)

</details>



This page provides a high-level overview of the six upstream repositories tracked by KernelWiki. The repository coverage focuses on Pull Requests (PRs) that introduce or optimize kernels for NVIDIA Blackwell (SM100) and Hopper (SM90) architectures. These sources are ingested into `sources/prs/` and serve as the evidence basis for the synthesized knowledge in the wiki.

## Tracked Repositories Overview

KernelWiki tracks a total of 2,179 PR references across six major open-source projects. The ingestion pipeline uses `scripts/generate-pr-pages.py` to fetch metadata and synthesize documentation from these upstream sources.

### Repository Statistics

| Repository | PR Count | Key Focus Areas |
|:---|:---|:---|
| **NVIDIA/cutlass** | 32 | SM100 MMA atoms, TMEM management, CuTe DSL, Blackwell examples. |
| **vllm-project/vllm** | 833 | Production Blackwell attention backends, SM100 platform detection. |
| **sgl-project/sglang** | 645 | DeepSeek-V3 MLA optimizations, FP8/FP4 integration, grouped GEMM. |
| **flashinfer-ai/flashinfer** | 583 | Compressed attention (MLA/NSA), FP4 MoE, SplitK scheduling. |
| **pytorch/pytorch** | 85 | Inductor Blackwell heuristics, `triton_compat.py`, SM100 codegen. |
| **deepseek-ai/DeepGEMM** | 1 | Just-in-time (JIT) FP8 GEMM with fine-grained scaling. |

### Source Ingestion Architecture

The following diagram illustrates how raw data from these repositories is transformed into structured knowledge within the KernelWiki filesystem.

**Upstream Data Flow to Code Entity Space**
```mermaid
graph TD
    subgraph "Upstream Repositories"
        CUTL["NVIDIA/cutlass"]
        VLLM["vllm-project/vllm"]
        SGL["sgl-project/sglang"]
        FI["flashinfer-ai/flashinfer"]
    end

    subgraph "Ingestion Layer (scripts/)"
        GP["generate-pr-pages.py"]
        CL["candidate-ledgers (candidates/*.yaml)"]
    end

    subgraph "Source Space (sources/prs/)"
        SPR["source-pr Markdown Files"]
        AB["Artifact Bundles (artifacts/prs/)"]
    end

    CUTL & VLLM & SGL & FI --> CL
    CL --> GP
    GP --> SPR
    GP --> AB
```
Sources: [scripts/generate-pr-pages.py:1-10](), [data/schemas.yaml:5-38](), [candidates/README.md:1-5]()

---

## Detailed Coverage Groups

### CUTLASS & NVIDIA PRs
Coverage focuses on the foundational implementation of Blackwell features in C++ and the CuTe DSL. This includes the `tcgen05` MMA instructions, Tensor Memory (TMEM) allocation, and the Cluster Launch Control (CLC) system. Key PRs include the implementation of `CollectiveMma_1SM` and Blackwell-specific attention examples like Example 77.

For details, see [CUTLASS & NVIDIA PRs](#11.1).

### vLLM, SGLang & FlashInfer PRs
These repositories represent the production application of Blackwell kernels. Coverage includes the integration of `tcgen05_mla` backends, FP8/FP4 quantization for Mixture-of-Experts (MoE), and the transition from Triton-based backends to specialized CUTLASS-based kernels for SM100. Notable PRs include `vllm/PR-16032` for Blackwell MLA support and `sglang/PR-5390` for the CUTLASS MLA backend.

For details, see [vLLM, SGLang & FlashInfer PRs](#11.2).

### PyTorch & DeepGEMM PRs
Coverage includes the integration of Blackwell support into the PyTorch Inductor compiler and DeepSeek's specialized GEMM implementations. Key focus areas include `triton_heuristics` for SM100 and the DeepGEMM implementation of fine-grained FP8 scaling which achieves near-peak TFLOPS on Blackwell/Hopper.

For details, see [PyTorch & DeepGEMM PRs](#11.3).

---

## Data Ingestion & Policy

The inclusion of PRs is governed by the `inclusion-policy` defined in `data/schemas.yaml`. PRs are classified into "lanes" (e.g., CuTe DSL lane, Triton lane) to ensure high-relevance content for kernel developers.

**PR Classification & Tagging Logic**
```mermaid
graph LR
    subgraph "Input Signals"
        T["PR Title"]
        F["Changed Files"]
    end

    subgraph "Logic (scripts/generate-pr-pages.py)"
        IKR["is_kernel_related()"]
        AT["auto_tag()"]
    end

    subgraph "Tags (data/tags.yaml)"
        HW["Hardware Features"]
        TECH["Techniques"]
        KT["Kernel Types"]
    end

    T & F --> IKR
    IKR -- "True" --> AT
    AT --> HW
    AT --> TECH
    AT --> KT
```
Sources: [scripts/generate-pr-pages.py:102-142](), [scripts/generate-pr-pages.py:145-191](), [data/schemas.yaml:283-297]()

### Key Code Entities in Ingestion
- `is_kernel_related(title, files)`: Heuristic that filters PRs based on file extensions (e.g., `.cu`, `.cuh`, `.ptx`) and semantic keywords (e.g., `tcgen05`, `tmem`). [scripts/generate-pr-pages.py:102-142]()
- `auto_tag(title, files)`: Maps keywords in PR metadata to the controlled vocabulary in `data/tags.yaml`. [scripts/generate-pr-pages.py:145-191]()
- `KW_TO_TAGS`: Dictionary mapping strings like `"tcgen05"` or `"nvfp4"` to canonical hardware feature tags. [scripts/generate-pr-pages.py:37-42]()

### Artifact Management
PRs identified as "core" have their source code and diffs extracted into `artifacts/prs/<repo>/PR-<N>/`. This process is governed by `PROVENANCE.yaml` to ensure byte-level verification against upstream sources.

Sources: [data/schemas.yaml:250-282](), [sources/prs/cutlass/PR-2466.md:50]()

---

