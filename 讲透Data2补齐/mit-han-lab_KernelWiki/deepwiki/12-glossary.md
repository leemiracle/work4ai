<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/KernelWiki · page 12 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [artifacts/kernels/gated-dual-gemm/full/PROVENANCE.yaml](artifacts/kernels/gated-dual-gemm/full/PROVENANCE.yaml)
- [artifacts/kernels/gated-dual-gemm/full/blackwell-cutlass-schedules-and-tma.cu](artifacts/kernels/gated-dual-gemm/full/blackwell-cutlass-schedules-and-tma.cu)
- [artifacts/kernels/nvfp4-gemm/full/PROVENANCE.yaml](artifacts/kernels/nvfp4-gemm/full/PROVENANCE.yaml)
- [artifacts/kernels/nvfp4-gemm/full/blackwell-cutlass-schedules-and-tma.cu](artifacts/kernels/nvfp4-gemm/full/blackwell-cutlass-schedules-and-tma.cu)
- [candidates/README.md](candidates/README.md)
- [candidates/flashinfer.yaml](candidates/flashinfer.yaml)
- [data/core-prs-allowlist.yaml](data/core-prs-allowlist.yaml)
- [data/core-prs.yaml](data/core-prs.yaml)
- [data/cute-dsl-universe.yaml](data/cute-dsl-universe.yaml)
- [data/inclusion-policy.yaml](data/inclusion-policy.yaml)
- [data/schemas.yaml](data/schemas.yaml)
- [data/tool-versions.yaml](data/tool-versions.yaml)
- [data/triton-3.6-evidence.md](data/triton-3.6-evidence.md)
- [data/version-claims.yaml](data/version-claims.yaml)
- [index.md](index.md)
- [queries/by-hardware-feature.md](queries/by-hardware-feature.md)
- [queries/by-kernel-type.md](queries/by-kernel-type.md)
- [queries/by-language.md](queries/by-language.md)
- [queries/by-problem.md](queries/by-problem.md)
- [queries/by-repo.md](queries/by-repo.md)
- [queries/by-technique.md](queries/by-technique.md)
- [references/examples.md](references/examples.md)
- [references/primer.md](references/primer.md)
- [references/schema.md](references/schema.md)
- [scripts/_wiki_root.py](scripts/_wiki_root.py)
- [scripts/check_dod_fixtures.py](scripts/check_dod_fixtures.py)
- [scripts/check_version_freshness.py](scripts/check_version_freshness.py)
- [scripts/generate-indices.py](scripts/generate-indices.py)
- [scripts/generate-pr-pages.py](scripts/generate-pr-pages.py)
- [scripts/validate.py](scripts/validate.py)
- [sources/prs/sglang/PR-21428.md](sources/prs/sglang/PR-21428.md)
- [sources/prs/vllm/PR-23696.md](sources/prs/vllm/PR-23696.md)
- [tests/check_freshness_offline.sh](tests/check_freshness_offline.sh)
- [wiki/hardware/clc.md](wiki/hardware/clc.md)
- [wiki/hardware/tcgen05-mma.md](wiki/hardware/tcgen05-mma.md)
- [wiki/hardware/tmem.md](wiki/hardware/tmem.md)
- [wiki/kernels/fused-moe.md](wiki/kernels/fused-moe.md)
- [wiki/kernels/nvfp4-gemm.md](wiki/kernels/nvfp4-gemm.md)
- [wiki/languages/cuda-cpp.md](wiki/languages/cuda-cpp.md)
- [wiki/languages/cute-dsl.md](wiki/languages/cute-dsl.md)
- [wiki/languages/ptx-sm100.md](wiki/languages/ptx-sm100.md)
- [wiki/languages/triton-blackwell.md](wiki/languages/triton-blackwell.md)
- [wiki/migration/register-to-tmem.md](wiki/migration/register-to-tmem.md)
- [wiki/migration/wgmma-to-tcgen05.md](wiki/migration/wgmma-to-tcgen05.md)
- [wiki/techniques/persistent-kernels.md](wiki/techniques/persistent-kernels.md)
- [wiki/techniques/tile-scheduling.md](wiki/techniques/tile-scheduling.md)

</details>



This glossary provides technical definitions and code pointers for terms used throughout KernelWiki. It covers hardware jargon specific to NVIDIA's Blackwell (SM100) and Hopper (SM90) architectures, domain-specific abbreviations, and internal codebase concepts used in the wiki's three-layer architecture.

## 1. Hardware Architecture Terms (SM100/SM90)

### tcgen05 (Tensor Core Generation 05)
The Blackwell-specific Tensor Core instruction set. Unlike Hopper's `wgmma`, which required 128 threads (a warpgroup) to coordinate, `tcgen05` uses a single-thread issuance model where one thread can trigger a large asynchronous matrix multiply-accumulate operation [wiki/hardware/tcgen05-mma.md:18-25]().
*   **Key Instruction**: `tcgen05.mma`
*   **Scope**: Supports `cta_group::1` (1 SM) and `cta_group::2` (2 SM cooperative) modes [wiki/hardware/tcgen05-mma.md:45-50]().

### TMEM (Tensor Memory)
A 256KB dedicated memory space per SM in Blackwell used primarily for storing MMA accumulators [wiki/hardware/tmem.md:21-23]().
*   **Architecture**: Organized as 128 rows (mapped to warp lanes) and 512 columns (32-bit elements) [wiki/hardware/tmem.md:26-32]().
*   **Lifecycle**: Requires explicit allocation via `tcgen05.alloc` and deallocation via `tcgen05.dealloc` [wiki/hardware/tmem.md:67-70]().
*   **Impact**: Significantly reduces register pressure by offloading accumulator storage from the register file [wiki/migration/register-to-tmem.md:12-15]().

### CLC (Cluster Launch Control)
A hardware mechanism on Blackwell for managing persistent CTAs and eliminating "tail effects" (underutilization during the final wave of a kernel) [wiki/hardware/clc.md:15-20]().
*   **PTX Interface**: `clusterlaunchcontrol.try_cancel` [wiki/hardware/clc.md:40-45]().
*   **Function**: Allows a kernel to dynamically check if more work is available and exit early or stay persistent based on hardware-level scheduling [wiki/techniques/persistent-kernels.md:30-35]().

### TMA (Tensor Memory Accelerator)
A hardware unit for asynchronous data movement between Global Memory (GMEM) and Shared Memory (SMEM). On Blackwell, it supports 128-byte swizzling via `CU_TENSOR_MAP_SWIZZLE_128B` to satisfy `tcgen05` alignment requirements [wiki/migration/wgmma-to-tcgen05.md:55-60]().

---
**Sources**: [wiki/hardware/tmem.md:1-227](), [wiki/hardware/tcgen05-mma.md:1-100](), [wiki/hardware/clc.md:1-50](), [wiki/migration/wgmma-to-tcgen05.md:1-70]().

## 2. Software & DSL Terms

### CuTe DSL (Python)
A Python-native domain-specific language for writing Blackwell kernels. It provides high-level abstractions for `tcgen05` and `TMEM` that lower to PTX [wiki/languages/cute-dsl.md:10-15]().
*   **Key Entities**: `SM100_MMA` (MMA atom), `make_tmem_ptr` (TMEM addressing), `alloc_tmem` [wiki/languages/cute-dsl.md:40-55]().

### Gluon
The NVIDIA-internal or Triton-integrated frontend for managing multi-CTA and 2-SM cooperative clusters on Blackwell [wiki/languages/triton-blackwell.md:46-47](). It exposes `gl.warp_specialize` and `num_ctas` for cluster-level scheduling [data/triton-3.6-evidence.md:28-32]().

### Warp Specialization
An optimization technique where different warps within a CTA are assigned distinct roles, such as **Producers** (fetching data via TMA) and **Consumers** (performing MMA via `tcgen05`) [wiki/techniques/warp-specialization.md:12-20]().

---
**Sources**: [wiki/languages/cute-dsl.md:1-80](), [wiki/languages/triton-blackwell.md:1-65](), [data/triton-3.6-evidence.md:1-40]().

## 3. KernelWiki System Concepts

### The Three-Layer Architecture
KernelWiki organizes knowledge into a hierarchical structure to maintain a "chain of evidence" from raw code to synthesized optimizations [README.md:78-83]().

| Layer | Directory | Content Type |
| :--- | :--- | :--- |
| **Layer 1** | `sources/` | Raw data: PR summaries, blog snapshots, official docs [README.md:80-80](). |
| **Layer 2** | `wiki/` | Synthesized knowledge: Hardware features, techniques, case studies [README.md:81-81](). |
| **Layer 3** | `queries/` | Auto-generated indices: Cross-references by problem, language, or repo [README.md:82-82](). |

### Asset Bundles & Artifacts
The `artifacts/` directory contains verbatim or extracted code and diffs. Each bundle must include a `PROVENANCE.yaml` file to track its origin and integrity [data/schemas.yaml:250-255]().
*   **Asset Modes**: `verbatim` (exact upstream file), `extracted` (code blocks from blogs), `derived` (modified for clarity) [data/schemas.yaml:264-264]().

### Reproducibility Ladder
A metric used in wiki pages to define the "actionability" of included code [references/schema.md:40-45]().
1.  `concept`: Natural language description only.
2.  `pseudocode`: Logic-only representation.
3.  `snippet`: Compilable code fragment.
4.  `runnable`: Complete, standalone source file.
5.  `benchmarked`: Runnable code with verified performance data.

---
**Sources**: [README.md:1-135](), [data/schemas.yaml:1-311](), [scripts/validate.py:18-42]().

## 4. System Mapping: Natural Language to Code

### Code Entity Association (Maintenance)
The following diagram bridges the high-level maintenance concepts to the specific Python entities and files that implement them.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Frontmatter Validation"]
        B["Chain of Evidence"]
        C["Query Indexing"]
    end

    subgraph "Code Entity Space"
        A1["scripts/validate.py :: validate_file()"]
        A2["data/schemas.yaml"]
        B1["wiki/*.md :: evidence_basis"]
        B2["artifacts/**/PROVENANCE.yaml"]
        C1["scripts/generate-indices.py :: collect_all_pages()"]
        C2["queries/*.md"]
    end

    A --> A1
    A1 --> A2
    B --> B1
    B1 --> B2
    C --> C1
    C1 --> C2
```
**Sources**: [scripts/validate.py:171-195](), [scripts/generate-indices.py:42-65](), [data/schemas.yaml:106-126]().

### Code Entity Association (Query & Retrieval)
The following diagram maps the user-facing query process to the internal logic and data structures.

```mermaid
graph LR
    subgraph "User Interface"
        U["query.py --tag"]
        G["get_page.py --follow-sources"]
    end

    subgraph "Logic & Data"
        D1["data/aliases.yaml"]
        D2["scripts/query.py :: weighted_score()"]
        D3["scripts/validate.py :: extract_frontmatter()"]
        D4["sources/prs/**/*.md"]
    end

    U --> D1
    D1 --> D2
    G --> D3
    D3 --> D4
```
**Sources**: [scripts/validate.py:50-60](), [README.md:48-65]().

## 5. Controlled Vocabulary & Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **EVT** | Epilogue Visitor Tree | CUTLASS pattern for fusing operations into the kernel epilogue [sources/prs/cutlass/PR-2033.md](). |
| **MLA** | Multi-head Latent Attention | DeepSeek-specific attention architecture optimized for Blackwell [wiki/kernels/flash-mla.md](). |
| **NVFP4** | NVIDIA Floating Point 4 | 4-bit precision format introduced in Blackwell [wiki/hardware/nvfp4.md](). |
| **PDL** | Programmatic Dependent Launch | Hardware feature to overlap kernel execution and launch overhead [wiki/hardware/pdl-gdc.md](). |
| **SMEM** | Shared Memory | On-chip memory shared by threads in a CTA. |
| **CTA** | Cooperative Thread Array | A block of threads in CUDA. |

---
**Sources**: [data/tags.yaml:1-150](), [queries/by-language.md:1-20](), [wiki/hardware/tmem.md:214-220]().