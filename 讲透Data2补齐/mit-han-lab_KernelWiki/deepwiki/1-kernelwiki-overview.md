<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/KernelWiki · page 1 KernelWiki Overview · fetched 2026-11-22 -->

# KernelWiki Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [index.md](index.md)
- [queries/by-hardware-feature.md](queries/by-hardware-feature.md)
- [queries/by-kernel-type.md](queries/by-kernel-type.md)
- [queries/by-language.md](queries/by-language.md)
- [queries/by-problem.md](queries/by-problem.md)
- [queries/by-repo.md](queries/by-repo.md)
- [queries/by-technique.md](queries/by-technique.md)
- [references/examples.md](references/examples.md)
- [references/schema.md](references/schema.md)
- [scripts/_wiki_root.py](scripts/_wiki_root.py)
- [scripts/generate-indices.py](scripts/generate-indices.py)
- [scripts/validate.py](scripts/validate.py)
- [sources/prs/vllm/PR-23696.md](sources/prs/vllm/PR-23696.md)

</details>



KernelWiki is a structured technical knowledge base dedicated to the optimization of GPU kernels for the **NVIDIA Blackwell (SM100)** and **Hopper (SM90)** architectures. It serves as a centralized repository for hardware specifications, optimization techniques, and case studies derived from over 2,100 pull requests across major open-source projects like CUTLASS, vLLM, and FlashInfer [README.md:37-45]().

The project is specifically designed for technical audiences—including kernel engineers and LLM agents—to bridge the gap between high-level optimization concepts and concrete implementation details found in upstream source code [index.md:1-5]().

### Core Purpose and Scope
The primary focus of KernelWiki is **Blackwell-first** [README.md:121-125](). While Hopper (SM90) content is included, it is secondary and must explicitly document its relevance to Blackwell [scripts/validate.py:114-117](). The wiki specifically targets:
*   **Hardware Features**: SM100-specific instructions like `tcgen05`, Tensor Memory (TMEM), and Cluster Launch Control (CLC) [index.md:28-36]().
*   **Case Studies**: Deep dives into state-of-the-art kernels such as FlashAttention-4 and DeepGEMM [index.md:51-61]().
*   **Programming Models**: Guidance for CuTe DSL, Triton, and PTX on Blackwell [index.md:71-76]().

*For more details on content boundaries and quality standards, see [Scope, Quality Gates & Knowledge Cutoff](#1.3).*

---

### Three-Layer Architecture

KernelWiki utilizes a three-layer hierarchy to organize information from raw data to synthesized knowledge [README.md:76-83]().

**Information Flow Architecture**
```mermaid
graph TD
    subgraph "Layer 1: Sources (sources/)"
        A["PR References (2,179)"]
        B["Blog Summaries (20)"]
        C["Doc Summaries (11)"]
        D["Contest Pages (7)"]
    end

    subgraph "Layer 2: Wiki (wiki/)"
        E["Hardware (hw-*)"]
        F["Techniques (technique-*)"]
        G["Kernels (kernel-*)"]
        H["Patterns (pattern-*)"]
        I["Languages (lang-*)"]
    end

    subgraph "Layer 3: Queries (queries/)"
        J["by-problem.md"]
        K["by-technique.md"]
        L["by-hardware-feature.md"]
        M["by-repo.md"]
    end

    A & B & C & D -->|Cited by id| E & F & G & H & I
    E & F & G & H & I -->|Frontmatter Aggregation| J & K & L & M
```
*Sources: [README.md:76-83](), [CLAUDE.md:26-46]()*

1.  **Layer 1: Sources (`sources/`)**: Contains immutable summaries of raw data. Every source has a unique ID (e.g., `pr-cutlass-2139`) and points to verbatim artifacts [CLAUDE.md:28-34]().
2.  **Layer 2: Wiki (`wiki/`)**: Synthesized knowledge pages that cross-reference sources. These pages are organized by hardware, technique, kernel, and language [CLAUDE.md:35-42]().
3.  **Layer 3: Queries (`queries/`)**: Auto-generated Markdown indices that provide multiple entry points into the knowledge base based on symptoms, hardware features, or repositories [CLAUDE.md:44-46]().

*For details on the technical implementation and schema enforcement, see [Repository Architecture & Three-Layer Design](#1.2).*

---

### Installation as a Claude Code Skill

KernelWiki is packaged as a **Claude Code skill**, allowing LLM agents to query the knowledge base directly using specialized CLI tools [README.md:1-5]().

**Installation Steps:**
1.  Clone the repository into the Claude skills directory:
    `git clone git@github.com:mit-han-lab/KernelWiki.git ~/.claude/skills/KernelWiki` [README.md:17]()
2.  Install dependencies:
    `pip install -r ~/.claude/skills/KernelWiki/requirements.txt` [README.md:18]()
3.  (Optional) Set the root environment variable if relocating:
    `export BLACKWELL_WIKI_ROOT=/path/to/KernelWiki` [README.md:34]()

**CLI Toolset Overview:**
| Tool | Purpose | Example Command |
| :--- | :--- | :--- |
| `query.py` | Unified keyword and tag search [README.md:53]() | `python3 scripts/query.py --tag nvfp4` |
| `get_page.py` | Fetch page by ID with source expansion [README.md:54]() | `python3 scripts/get_page.py hw-tmem --follow-sources` |
| `grep_wiki.py` | Regex search across wiki and sources [README.md:55]() | `python3 scripts/grep_wiki.py "tcgen05\\.mma"` |

*For a full installation guide and smoke tests, see [Getting Started & Installation](#1.1).*

---

### Navigating the Wiki

Users can navigate the wiki through curated indices or direct search [index.md:17-27]().

**Navigation Mapping: Natural Language to Code Entities**
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserQuery["'My kernel is slow on B200'"]
        Symptom["Low SM Utilization"]
        FeatureName["Blackwell Tensor Core"]
    end

    subgraph "Code Entity Space"
        PatternPage["wiki/patterns/low-sm-utilization.md"]
        TechniqueID["technique-persistent-kernels"]
        HardwareID["hw-tcgen05-mma"]
        QueryScript["scripts/query.py"]
    end

    UserQuery --> QueryScript
    QueryScript --> PatternPage
    Symptom -->|Search in queries/by-problem.md| PatternPage
    PatternPage -->|candidate_techniques| TechniqueID
    FeatureName -->|Search in queries/by-hardware-feature.md| HardwareID
```
*Sources: [queries/by-problem.md:5-7](), [queries/by-hardware-feature.md:5-7](), [references/examples.md:28-42]()*

**Major Sections:**
*   **[Getting Started & Installation](#1.1)**: Setup and environment configuration.
*   **[Repository Architecture & Three-Layer Design](#1.2)**: Understanding IDs, frontmatter, and the synthesis pipeline.
*   **[Scope, Quality Gates & Knowledge Cutoff](#1.3)**: Data freshness and validation rules.
*   **[Query & Navigation Tools](#2)**: Using the CLI and indices.
*   **[Blackwell Hardware Features (SM100)](#3)**: Deep dives into SM100.
*   **[Optimization Techniques](#4)**: Reusable patterns for kernel performance.
*   **[Kernel Case Studies](#5)**: Analysis of production-grade kernels.
*   **[Languages & DSLs](#6)**: Programming for Blackwell.
*   **[Migration Guides (Hopper → Blackwell)](#7)**: Porting from Hopper to Blackwell.
*   **[Performance Patterns & Diagnostics](#8)**: Diagnostic guide for common issues.
*   **[Source Corpus & Data Ingestion](#9)**: How data is ingested and validated.

*Sources: [index.md:19-27](), [README.md:47-56](), [CLAUDE.md:15-25]()*

---

