<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/KernelWiki · page 9 Source Corpus & Data Ingestion · fetched 2026-11-22 -->

# Source Corpus & Data Ingestion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [candidates/README.md](candidates/README.md)
- [candidates/flashinfer.yaml](candidates/flashinfer.yaml)
- [data/core-prs-allowlist.yaml](data/core-prs-allowlist.yaml)
- [data/core-prs.yaml](data/core-prs.yaml)
- [data/cute-dsl-universe.yaml](data/cute-dsl-universe.yaml)
- [data/inclusion-policy.yaml](data/inclusion-policy.yaml)
- [data/schemas.yaml](data/schemas.yaml)
- [references/primer.md](references/primer.md)
- [scripts/check_dod_fixtures.py](scripts/check_dod_fixtures.py)
- [scripts/check_version_freshness.py](scripts/check_version_freshness.py)
- [scripts/collect_contest_code.py](scripts/collect_contest_code.py)
- [scripts/compute_core_prs.py](scripts/compute_core_prs.py)
- [scripts/extract_blog_code.py](scripts/extract_blog_code.py)
- [scripts/fetch_pr_diff.py](scripts/fetch_pr_diff.py)
- [scripts/generate-pr-pages.py](scripts/generate-pr-pages.py)
- [scripts/verify_core_prs.py](scripts/verify_core_prs.py)
- [sources/prs/sglang/PR-21428.md](sources/prs/sglang/PR-21428.md)
- [tests/check_freshness_offline.sh](tests/check_freshness_offline.sh)

</details>



The KernelWiki knowledge base is built upon a curated corpus of 2,265 source pages, comprising 2,179 Pull Request (PR) references, 20 technical blogs, 11 official documents, and 7 contest reports [references/primer.md:104-114](). This page provides a high-level overview of the pipeline that transforms raw upstream data into structured, validated wiki assets.

The ingestion system bridges the gap between **Natural Language Space** (GitHub discussions, blog posts) and **Code Entity Space** (PTX instructions, CuTe DSL kernels) by extracting, filtering, and cross-referencing artifacts based on their relevance to NVIDIA Blackwell (SM100) and Hopper (SM90) architectures.

### Ingestion Flow Overview

The pipeline operates in three distinct stages: candidate discovery, structured ingestion, and core artifact extraction.

#### Data Ingestion & Artifact Flow
```mermaid
graph TD
    subgraph "Upstream Repositories"
        U1["NVIDIA/cutlass"]
        U2["vllm-project/vllm"]
        U3["flashinfer-ai/flashinfer"]
    end

    subgraph "Ingestion Pipeline"
        CL["Candidate Ledgers (candidates/*.yaml)"]
        GPR["generate-pr-pages.py"]
        EBC["extract_blog_code.py"]
        CCC["collect_contest_code.py"]
    end

    subgraph "Wiki Sources"
        S_PR["sources/prs/"]
        S_BLOG["sources/blogs/"]
        S_CON["sources/contests/"]
    end

    subgraph "Artifact Store"
        A_PRS["artifacts/prs/"]
        A_BLOG["artifacts/blogs/"]
        A_CON["artifacts/contests/"]
    end

    U1 & U2 & U3 --> CL
    CL --> GPR
    GPR --> S_PR
    S_PR --> A_PRS
    
    S_BLOG --> EBC
    EBC --> A_BLOG
    
    S_CON --> CCC
    CCC --> A_CON
```
Sources: [scripts/generate-pr-pages.py:1-10](), [scripts/extract_blog_code.py:1-5](), [scripts/collect_contest_code.py:1-9]()

---

### PR Ingestion & Selection

The PR ingestion process is driven by **Candidate Ledgers** located in `candidates/` (e.g., `candidates/flashinfer.yaml`). These ledgers record include/exclude/defer decisions for thousands of upstream PRs [candidates/flashinfer.yaml:17-25]().

The script `generate-pr-pages.py` consumes these ledgers to synthesize Markdown source pages in `sources/prs/`. It uses the `gh` CLI to fetch metadata and employs the `is_kernel_related` heuristic to filter noise [scripts/generate-pr-pages.py:75-142]().

For details on the workflow and tagging logic, see **[PR Ingestion Pipeline (generate-pr-pages.py, candidate ledgers)](#9.1)**.

#### Core PR Inclusion Policy
Not all ingested PRs enter the "Core" set used for deep analysis. The script `compute_core_prs.py` generates `data/core-prs.yaml` by applying a two-lane inclusion policy defined in `data/inclusion-policy.yaml` [scripts/compute_core_prs.py:2-16]():
*   **CuTe DSL Lane:** Captures PRs matching `STRONG_CUTE_GLOBS` (e.g., `cute/**`, `**/*cutedsl*.py`) [scripts/compute_core_prs.py:150-159]().
*   **Triton Lane:** Scoped to memory-bound kernels, SM100 integration, or backend fallbacks [data/inclusion-policy.yaml:81-119]().

For details on the selection criteria and CI verification, see **[Core PR Selection & Inclusion Policy](#9.2)**.

---

### Blog & Contest Extraction

Beyond PRs, KernelWiki ingests unstructured code from community blogs and optimization contests.

*   **Blog Extraction:** `extract_blog_code.py` parses Markdown files in `sources/blogs/` to identify fenced code blocks. It uses heuristics like `_looks_like_code_fence` to distinguish real source code from prose or logs [scripts/extract_blog_code.py:97-131]().
*   **Contest Collection:** `collect_contest_code.py` fetches submission code for events like the GPU Mode NVFP4 Hackathon. It resolves sources via `data/contest-sources.yaml` and handles `github-file` or `inline-from-blog` types [scripts/collect_contest_code.py:11-23]().

For details on extraction heuristics and contest schemas, see **[Blog & Contest Code Extraction](#9.3)**.

---

### Artifact Management & Provenance

All extracted or fetched code resides in the `artifacts/` directory. Each bundle is accompanied by a `PROVENANCE.yaml` file that enforces strict metadata requirements:
*   **Origin Tracking:** Records `origin_url`, `upstream_sha`, and `retrieved_at` [data/schemas.yaml:250-256]().
*   **Integrity:** Stores SHA-256 hashes for every file in the bundle [data/schemas.yaml:272]().
*   **Size Constraints:** Enforces a 1 MiB per-file cap and a 5 MiB per-bundle cap to keep the repository lean [scripts/fetch_pr_diff.py:48-49]().

For details on directory structures and the atomic-swap replacement pattern, see **[Artifact Bundles & Provenance](#9.4)**.

#### Code Entity Mapping
The following diagram illustrates how the ingestion pipeline maps natural language descriptions to specific code entities within the artifact store.

```mermaid
graph LR
    subgraph "Natural Language (Frontmatter)"
        T["tags: [tcgen05, tmem]"]
        L["languages: [cute-dsl]"]
    end

    subgraph "Ingestion Logic (generate-pr-pages.py)"
        AT["auto_tag()"]
        IKR["is_kernel_related()"]
    end

    subgraph "Code Entities (artifacts/)"
        PTX["tcgen05.mma.cta_group::1"]
        CUTE["make_tmem_ptr()"]
        TMA["cp.async.bulk.tensor"]
    end

    T --> AT
    L --> AT
    AT --> IKR
    IKR -- "captured" --> PTX
    IKR -- "captured" --> CUTE
    IKR -- "captured" --> TMA
```
Sources: [scripts/generate-pr-pages.py:145-191](), [data/schemas.yaml:5-37](), [references/primer.md:16-25]()

---

### Summary of Source Corpus

| Source Type | Count | Primary Location | Primary Ingestor |
| :--- | :--- | :--- | :--- |
| **Pull Requests** | 2,179 | `sources/prs/` | `generate-pr-pages.py` |
| **Blogs** | 20 | `sources/blogs/` | `extract_blog_code.py` |
| **Docs** | 11 | `sources/docs/` | Manual curation |
| **Contests** | 7 | `sources/contests/` | `collect_contest_code.py` |

Sources: [references/primer.md:104-114](), [data/core-prs.yaml:11]()

---

