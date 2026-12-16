# Page: KernelWiki Overview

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

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [references/examples.md](references/examples.md)
- [references/schema.md](references/schema.md)
- [requirements.txt](requirements.txt)
- [scripts/_wiki_root.py](scripts/_wiki_root.py)

</details>



This page provides a technical guide for setting up **KernelWiki**, a specialized knowledge base for NVIDIA Blackwell (SM100) and Hopper (SM90) kernel optimization. It covers installation as a Claude Code skill, environment configuration, repository structure, and path resolution logic.

## Purpose and Scope

KernelWiki is designed to serve as a high-fidelity retrieval source for LLM agents and performance engineers. It synthesizes information from over 2,100 Pull Requests, official documentation, and community benchmarks into a structured three-layer architecture [README.md:78-83](). The system enforces strict quality gates, such as requiring compilable code snippets for all technique and kernel pages [README.md:115-116]().

## Installation as a Claude Code Skill

KernelWiki is packaged to be used as a standalone skill. The repository root contains a `SKILL.md` file, which allows it to auto-register when cloned into the Claude Code skills directory [README.md:12-21]().

### Step-by-Step Setup

1.  **Clone the Repository**:
    Clone the repository directly into your local Claude Code skills folder.
    ```bash
    git clone git@github.com:mit-han-lab/KernelWiki.git ~/.claude/skills/KernelWiki
    ```
    [README.md:17]()

2.  **Install Dependencies**:
    The project requires `PyYAML` for parsing frontmatter and configuration files [requirements.txt:1]().
    ```bash
    pip install -r ~/.claude/skills/KernelWiki/requirements.txt
    ```
    [README.md:18]()

3.  **Verify Installation (Smoke Tests)**:
    Run the following commands from the skill root to ensure the query engine and page retriever are functional:
    ```bash
    cd ~/.claude/skills/KernelWiki
    # Test keyword/tag search
    python3 scripts/query.py --tag nvfp4 --type kernel --compact
    # Test specific page retrieval
    python3 scripts/get_page.py kernel-flash-attention-4 --frontmatter-only
    ```
    [README.md:25-29]()

Sources: [README.md:12-29](), [requirements.txt:1](), [SKILL.md:1-6]()

---

## Environment Configuration

KernelWiki scripts are designed to work "out of the box" without environment variables by using relative path resolution. However, an optional override is provided for advanced integration.

### The `BLACKWELL_WIKI_ROOT` Variable
If you are running scripts from a location outside the repository (e.g., a separate automation pipeline), you must define the wiki root:
```bash
export BLACKWELL_WIKI_ROOT=/path/to/KernelWiki
```
[README.md:34]()

### Path Resolution Logic (`_wiki_root.py`)
The resolution logic is implemented in `scripts/_wiki_root.py`. It follows a prioritized search order:
1.  **Environment Variable**: Checks `BLACKWELL_WIKI_ROOT` [scripts/_wiki_root.py:33-41]().
2.  **Grandparent Directory**: Since scripts live in `<root>/scripts/`, it checks the grandparent of the current script file [scripts/_wiki_root.py:44-46]().
3.  **Ancestry Walk**: Recursively walks up from the script location and the Current Working Directory (CWD) [scripts/_wiki_root.py:49-56]().

A directory is validated as a valid root if it contains `data/tags.yaml` and a `wiki/` directory [scripts/_wiki_root.py:22-23]().

### Data Flow: Script to Root Resolution
The following diagram illustrates how a script like `query.py` identifies the data files it needs to access.

**Wiki Root Discovery Process**
```mermaid
graph TD
    subgraph "Execution_Environment"
        A["Script Execution (e.g., query.py)"] --> B{"Check ENV: BLACKWELL_WIKI_ROOT"}
    end

    subgraph "Resolution_Logic [_wiki_root.py]"
        B -- "Set" --> C["Validate Path: _looks_like_wiki_root()"]
        B -- "Not Set" --> D["Check __file__.parent.parent"]
        D -- "Invalid" --> E["Walk up from CWD & Script Path"]
        C -- "False" --> F["sys.exit(2) - Error"]
    end

    subgraph "Validation_Criteria"
        C -- "True" --> G["Return WIKI_ROOT Path"]
        E -- "Found" --> G
        G --> H["Access data/tags.yaml"]
        G --> I["Access wiki/"]
    end
```
Sources: [scripts/_wiki_root.py:1-68](), [README.md:21]()

---

## Repository Layout

The repository is organized into three functional layers to separate raw data from synthesized knowledge.

| Directory | Layer | Description |
| :--- | :--- | :--- |
| `sources/` | **Layer 1** | Raw, immutable data: PR summaries, blog snapshots, and doc summaries [README.md:80](). |
| `wiki/` | **Layer 2** | Synthesized knowledge pages (Hardware, Techniques, Kernels) [README.md:81](). |
| `queries/` | **Layer 3** | Auto-generated indices. Do not edit manually [README.md:82](). |
| `artifacts/` | **Assets** | Verbatim code, PR diffs, and derived assets with `PROVENANCE.yaml` [README.md:92](). |
| `data/` | **Metadata** | Schemas, controlled vocabulary (tags), and aliases [README.md:85-90](). |

### Code Entity Space Mapping
The following diagram maps high-level system components to their corresponding file entities within the repository.

**System Component to Code Entity Map**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        direction TB
        NL1["'How to use tcgen05?'"]
        NL2["'Find vLLM PRs for FP8'"]
        NL3["'Fix Low SM Utilization'"]
    end

    subgraph "Code_Entity_Space"
        direction TB
        CE1["wiki/hardware/tcgen05-mma.md"]
        CE2["sources/prs/vllm/"]
        CE3["wiki/patterns/low-sm-utilization.md"]
        CE4["data/aliases.yaml"]
        CE5["scripts/query.py"]
    end

    NL1 -.-> CE1
    NL2 -.-> CE5
    CE5 -- "resolves 'B200' to 'sm100'" --> CE4
    CE5 -- "searches" --> CE2
    NL3 -.-> CE3
```
Sources: [README.md:78-93](), [CLAUDE.md:26-46](), [references/schema.md:5-21]()

---

## Maintenance and Validation

To maintain the integrity of the knowledge base, KernelWiki includes a suite of validation tools.

### Key Maintenance Scripts
*   **`scripts/validate.py`**: Enforces the schema defined in `data/schemas.yaml`. It checks for required fields (e.g., `performance_claims` for kernels) and ensures all tags exist in `data/tags.yaml` [README.md:98](), [CLAUDE.md:107]().
*   **`scripts/generate-indices.py`**: Parses the frontmatter of all pages to regenerate the markdown files in `queries/` [README.md:99](), [CLAUDE.md:110]().
*   **`scripts/refresh_candidate_ledger.py`**: Advances the knowledge cutoff by checking for new upstream PRs [README.md:107]().

### Running Validation
Engineers contributing to the wiki should run the following before committing:
```bash
# Validate schemas and link integrity
python3 scripts/validate.py

# Regenerate indices after adding new pages
python3 scripts/generate-indices.py
```
[README.md:103-106]()

Sources: [README.md:94-107](), [CLAUDE.md:105-111](), [references/schema.md:82-91]()

---

# Page: Repository Architecture & Three-Layer Design

# Repository Architecture & Three-Layer Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [candidates/README.md](candidates/README.md)
- [candidates/flashinfer.yaml](candidates/flashinfer.yaml)
- [data/core-prs-allowlist.yaml](data/core-prs-allowlist.yaml)
- [data/schemas.yaml](data/schemas.yaml)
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
- [scripts/generate-pr-pages.py](scripts/generate-pr-pages.py)
- [scripts/validate.py](scripts/validate.py)
- [sources/prs/vllm/PR-23696.md](sources/prs/vllm/PR-23696.md)

</details>



KernelWiki is organized into a rigid three-layer hierarchy designed to bridge the gap between raw upstream development data and high-level architectural knowledge. This structure is inspired by the "LLM Wiki" pattern, ensuring that every synthesized claim in the wiki is backed by verifiable source material [README.md:76-83]().

## The Three-Layer Hierarchy

The repository architecture separates data by its level of synthesis and stability.

### Layer 1: Sources (`sources/`)
The foundation of the wiki consists of raw, immutable data snapshots. These pages serve as the ground truth for all technical claims.
*   **PR References (`sources/prs/`)**: Individual files for relevant pull requests from tracked repositories like CUTLASS, vLLM, and FlashInfer [README.md:39-39]().
*   **Blogs & Docs (`sources/blogs/`, `sources/docs/`)**: Summaries of official NVIDIA documentation and community deep-dives [CLAUDE.md:32-33]().
*   **Contests (`sources/contests/`)**: Analysis of competition problems and winning solutions from events like the GPU Mode NVFP4 Hackathon [CLAUDE.md:31-31]().

### Layer 2: Wiki (`wiki/`)
The synthesis layer contains curated knowledge pages. Every page in this layer must follow a strict schema defined in `data/schemas.yaml` and include a `sources` field linking back to Layer 1 [data/schemas.yaml:106-244]().
*   **Hardware (`wiki/hardware/`)**: SM100-specific features (e.g., `tcgen05`, `TMEM`).
*   **Techniques (`wiki/techniques/`)**: Optimization strategies (e.g., `warp-specialization`).
*   **Kernels (`wiki/kernels/`)**: Case studies of specific implementations (e.g., `FlashAttention-4`).
*   **Patterns (`wiki/patterns/`)**: Diagnostic guides mapping symptoms to candidate techniques [CLAUDE.md:39-39]().

### Layer 3: Queries (`queries/`)
The navigation layer consists of auto-generated Markdown indices. These files provide cross-references by problem, technique, hardware feature, repository, kernel type, and language [README.md:43-43]().

### Data Flow and Integrity
The following diagram illustrates the relationship between these layers and the validation mechanism.

**System Data Flow & Integrity**
```mermaid
graph TD
    subgraph "Layer 1: Raw Space"
        PR["sources/prs/*.md"]
        BLOG["sources/blogs/*.md"]
        DOC["sources/docs/*.md"]
    end

    subgraph "Layer 2: Synthesis Space"
        WIKI["wiki/**/*.md"]
    end

    subgraph "Layer 3: Index Space"
        INDICES["queries/*.md"]
    end

    subgraph "Tooling & Enforcement"
        VAL["scripts/validate.py"]
        GEN["scripts/generate-indices.py"]
        SCH["data/schemas.yaml"]
    end

    PR -->|Linked by ID| WIKI
    BLOG -->|Linked by ID| WIKI
    DOC -->|Linked by ID| WIKI
    
    WIKI -->|Frontmatter Scraped| GEN
    GEN -->|Writes| INDICES
    
    VAL -->|Enforces| SCH
    VAL -->|Checks Integrity| PR
    VAL -->|Checks Integrity| WIKI
```
Sources: [README.md:76-83](), [scripts/validate.py:1-15](), [scripts/generate-indices.py:10-13](), [data/schemas.yaml:1-5]()

---

## Linking and Identity System

Integrity across the layers is maintained through a unified `id` field in the YAML frontmatter of every page.

### ID Contracts
The `validate.py` script enforces specific ID prefixes based on the page type defined in `data/schemas.yaml`:
*   **Hardware**: `hw-` (e.g., `hw-tmem`) [data/schemas.yaml:125-125]()
*   **Techniques**: `technique-` (e.g., `technique-warp-specialization`) [data/schemas.yaml:152-152]()
*   **Kernels**: `kernel-` (e.g., `kernel-deepgemm`) [data/schemas.yaml:201-201]()
*   **Patterns**: `pattern-` (e.g., `pattern-low-sm-utilization`) [data/schemas.yaml:171-171]()

### Cross-Reference Enforcement
The `sources` field in a Wiki page is a list of Layer 1 IDs. The `validate.py` script parses these IDs and ensures they exist within the `sources/` directory [scripts/validate.py:171-203]().

**Entity Association: Code to Knowledge**
```mermaid
graph LR
    subgraph "Code Entity Space"
        PTX["tcgen05.mma.sync.aligned.m16n8k32.f16.f16"]
        CPP["cutlass::arch::Sm100"]
    end

    subgraph "Knowledge Entity Space"
        HW_PAGE["wiki/hardware/tcgen05-mma.md"]
        ID["id: hw-tcgen05-mma"]
        FM["frontmatter: architectures: [sm100]"]
    end

    PTX -.->|Described in| HW_PAGE
    CPP -.->|Implements| HW_PAGE
    HW_PAGE === ID
    HW_PAGE === FM
```
Sources: [scripts/validate.py:73-101](), [data/schemas.yaml:106-116](), [references/examples.md:147-158]()

---

## The Validator (`validate.py`)

The `scripts/validate.py` script is the primary gatekeeper for repository integrity. It performs multi-pass validation on every Markdown file in the system.

### Key Functions
*   **`extract_frontmatter(filepath)`**: Uses regex to isolate the YAML block for parsing [scripts/validate.py:50-61]().
*   **`detect_page_type(filepath, fm)`**: Determines the schema to apply based on the file's location in the directory tree [scripts/validate.py:73-101]().
*   **`has_compilable_code(body, code_langs)`**: Enforces the "reproducibility" gate. For `wiki-technique`, `wiki-kernel`, and `wiki-language` pages, it scans for fenced code blocks containing at least 3 substantive lines of real code (e.g., containing `__global__`, `tcgen05`, or `tl.dot`) [scripts/validate.py:150-168]().

### Constraints Enforced
1.  **AC-9 Blackwell Relevance**: Any page including Hopper (`sm90`) must explicitly define the `blackwell_relevance` field [data/schemas.yaml:120-120]().
2.  **Asset Bundling**: Source files with extensions like `.cu` or `.ptx` are prohibited from being loose in the repository; they must reside within `artifacts/` bundles [scripts/validate.py:34-42]().
3.  **Reproducibility Ladder**: Validates that the `reproducibility` field matches the content (e.g., `snippet` requires actual code blocks) [scripts/validate.py:104-107]().

Sources: [scripts/validate.py:1-168](), [data/schemas.yaml:1-244]()

---

## Index Generation (`generate-indices.py`)

The third layer (`queries/`) is entirely derivative. The `scripts/generate-indices.py` script automates the creation of navigation tables.

### Indexing Logic
The script collects all pages via `collect_all_pages()` [scripts/generate-indices.py:42-65]() and groups them into specific indices:
*   **By Problem**: Maps `symptoms` from `wiki-pattern` pages to `candidate_techniques` [scripts/generate-indices.py:68-98]().
*   **By Hardware Feature**: Aggregates all pages tagged with specific hardware features (e.g., `tma`, `clc`) [scripts/generate-indices.py:125-170]().
*   **By Repository**: Groups PR source pages by their upstream origin (e.g., `vllm-project/vllm`) and sorts them by date [scripts/generate-indices.py:173-200]().

### Redundancy and Aliasing
The generator utilizes `data/aliases.yaml` to ensure that queries for "UMMA" correctly resolve to `tcgen05` indices [README.md:87-88](). It also indexes pages under multiple categories if they contain multiple tags (e.g., a page tagged with both `fp8` and `gemm` appears in both indices) [scripts/generate-indices.py:138-149]().

Sources: [scripts/generate-indices.py:1-200](), [README.md:84-93]()

---

# Page: Scope, Quality Gates & Knowledge Cutoff

# Scope, Quality Gates & Knowledge Cutoff

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [candidates/README.md](candidates/README.md)
- [candidates/flashinfer.yaml](candidates/flashinfer.yaml)
- [data/core-prs-allowlist.yaml](data/core-prs-allowlist.yaml)
- [data/core-prs.yaml](data/core-prs.yaml)
- [data/cute-dsl-universe.yaml](data/cute-dsl-universe.yaml)
- [data/inclusion-policy.yaml](data/inclusion-policy.yaml)
- [data/schemas.yaml](data/schemas.yaml)
- [references/examples.md](references/examples.md)
- [references/primer.md](references/primer.md)
- [references/schema.md](references/schema.md)
- [scripts/_wiki_root.py](scripts/_wiki_root.py)
- [scripts/check_dod_fixtures.py](scripts/check_dod_fixtures.py)
- [scripts/check_version_freshness.py](scripts/check_version_freshness.py)
- [scripts/generate-pr-pages.py](scripts/generate-pr-pages.py)
- [sources/prs/sglang/PR-21428.md](sources/prs/sglang/PR-21428.md)
- [tests/check_freshness_offline.sh](tests/check_freshness_offline.sh)

</details>



This page documents the engineering standards and boundary rules for the KernelWiki knowledge base. It details the **Blackwell-first** scope rule, the multi-stage quality gates enforced during validation, and the mechanism for maintaining a deterministic knowledge cutoff.

## Scope Rules

KernelWiki adheres to a strict "Blackwell-first" and "Kernel-only" scope policy to ensure high signal-to-noise for GPU performance engineers.

*   **Blackwell-first**: NVIDIA SM100 (Blackwell) content is the primary focus. Hopper (SM90) content is only included if it carries an explicit `blackwell_relevance` field explaining its value to the SM100 transition [README.md:121-121](), [CLAUDE.md:114-114]().
*   **Kernel-only**: The scope is restricted to single-node GPU kernel optimization. Distributed system topics (e.g., DeepEP, DualPipe, EPLB) are explicitly out of scope [README.md:122-122](), [SKILL.md:30-30]().
*   **First-class DSLs**: The knowledge base prioritizes CuTe DSL, CUDA C++, PTX, and Triton [README.md:124-124]().

### Inclusion Policy Lanes
The repository uses a two-lane inclusion policy to manage the corpus size while capturing critical technical details [data/inclusion-policy.yaml:4-7]().

| Lane | Scope | Criteria |
|---|---|---|
| **CuTe DSL** | Broad | Captures nearly all PRs tagged `cute-dsl` that touch kernel or example directories [data/inclusion-policy.yaml:9-15](). |
| **Triton** | Narrow | Restricted to memory-bound kernels, SM100 integration (tcgen05/TMEM lowering), and backend fallbacks [data/inclusion-policy.yaml:74-76](). |

Sources: [README.md:119-125](), [CLAUDE.md:112-118](), [SKILL.md:26-31](), [data/inclusion-policy.yaml:1-136]()

---

## Quality Gates & Validation

Quality is enforced by `scripts/validate.py`, which runs multi-layer checks on every file in the repository [README.md:98-98]().

### 1. Frontmatter Schema Enforcement
Every page must have YAML frontmatter matching the schemas defined in `data/schemas.yaml` [CLAUDE.md:49-49](). The validator checks for required fields, ID prefixes (e.g., `hw-` for hardware, `kernel-` for kernels), and controlled vocabulary for tags [data/schemas.yaml:106-203](), [CLAUDE.md:66-66]().

### 2. Confidence & Evidence Basis
Wiki pages carry a `confidence` level that dictates the required evidence basis [CLAUDE.md:75-80]().
*   **Verified**: Requires both official documentation and upstream code evidence, recorded in the `evidence_basis` field [README.md:114-114]().
*   **Source-reported**: Requires at least one authoritative source (paper, blog, or major repo).
*   **Inferred/Experimental**: Used for synthesized or undocumented PTX-level tricks.

### 3. Reproducibility Ladder
All technique, kernel, and language pages must meet a minimum reproducibility level of `snippet` [data/schemas.yaml:153-223](), [CLAUDE.md:90-90]().

| Level | Requirement |
|---|---|
| `concept` | Text description only |
| `pseudocode` | Language-agnostic algorithm |
| `snippet` | **Minimum Gate**: Compilable code fragment |
| `runnable` | Self-contained buildable example |
| `benchmarked` | Runnable + performance data with environment metadata |

### Data Flow: Validation Pipeline
The following diagram illustrates how `validate.py` enforces quality gates across the three-layer architecture.

**Quality Gate Enforcement Flow**
```mermaid
graph TD
    subgraph "Layer 1: Sources"
        PR["sources/prs/*.md"]
        DOC["sources/docs/*.md"]
    end

    subgraph "Layer 2: Wiki"
        HW["wiki/hardware/*.md"]
        TECH["wiki/techniques/*.md"]
        KERN["wiki/kernels/*.md"]
    end

    VAL["scripts/validate.py"]
    SCHEMA["data/schemas.yaml"]
    TAGS["data/tags.yaml"]

    PR --> VAL
    DOC --> VAL
    HW --> VAL
    TECH --> VAL
    KERN --> VAL
    
    SCHEMA -.->|"Field Requirements"| VAL
    TAGS -.->|"Controlled Vocab"| VAL

    VAL -->|"AC-9: Blackwell Relevance"| RELEVANCE["Check SM90 Pages"]
    VAL -->|"AC-11: Evidence Basis"| EVIDENCE["Verify 'verified' Status"]
    VAL -->|"Reproducibility Ladder"| REPRO["Check Snippets"]
```

Sources: [README.md:108-118](), [data/schemas.yaml:1-244](), [CLAUDE.md:75-91](), [scripts/validate.py:1-111]()

---

## Knowledge Cutoff Mechanism

KernelWiki uses a deterministic cutoff mechanism to ensure the knowledge base remains a stable "snapshot" of the Blackwell ecosystem.

### The Refresh Cutoff
The global knowledge cutoff date is stored in `data/refresh-cutoff.yaml` [README.md:10-10](), [README.md:90-90](). All upstream PRs, blog snapshots, and version-claim entries are anchored to the state on or before this date (currently **2026-04-27**) [README.md:10-10](), [SKILL.md:10-10]().

### Tool Versioning
Because Blackwell software is rapidly evolving, KernelWiki pins specific tool versions in `data/tool-versions.yaml` [README.md:89-89](). 
*   **Triton**: Pinned to **3.6.0** [README.md:10-10]().
*   **CUTLASS**: Pinned to **4.5.0** [README.md:10-10]().

### Freshness Audits
The script `scripts/check_version_freshness.py` performs offline audits to detect stale content [scripts/check_version_freshness.py:2-8]().
*   **Version Staleness**: Alerts if a tool release is older than 180 days [scripts/check_version_freshness.py:34-34]().
*   **Ledger Staleness**: Alerts if a candidate ledger's `searched_at` date is older than 30 days or disagrees with the global cutoff [scripts/check_version_freshness.py:35-35](), [scripts/check_version_freshness.py:134-135]().

### Cutoff Logic Diagram
This diagram shows how the cutoff date propagates from the refresh script to the individual source pages.

**Knowledge Cutoff Propagation**
```mermaid
sequenceDiagram
    participant R as refresh_candidate_ledger.py
    participant C as data/refresh-cutoff.yaml
    participant L as candidates/*.yaml
    participant G as generate-pr-pages.py
    participant S as sources/prs/*.md

    Note over R, S: Advancing the Cutoff
    R->>C: Update cutoff_date (e.g. 2026-04-27)
    R->>L: Update searched_at per repo
    L->>G: Provide PR numbers & metadata
    G->>S: Write captured_at in frontmatter
    Note over S: PR Pages anchored to Cutoff
```

Sources: [README.md:10-10](), [README.md:85-92](), [SKILL.md:107-107](), [scripts/check_version_freshness.py:1-153](), [data/refresh-cutoff.yaml:1-5]()

---

## Candidate Ledgers & Core PR Selection

To manage the ingestion of thousands of PRs, KernelWiki uses a "Candidate Ledger" system located in `candidates/` [README.md:91-91]().

### Ledger Structure
Each repository has a YAML ledger (e.g., `candidates/flashinfer.yaml`) containing:
*   `searched_at`: The date of the last GitHub API sweep [candidates/flashinfer.yaml:2-2]().
*   `prs`: A list of PRs with a `decision` (`include`, `exclude`, or `defer`) and a `reason` [candidates/flashinfer.yaml:21-26]().

### Core PR Set
The script `scripts/compute_core_prs.py` generates `data/core-prs.yaml`, which is a deterministic, checksum-verified list of PRs included in the knowledge base [data/schemas.yaml:298-303](). 

PRs enter the core set via five sources [data/core-prs.yaml:5-10]():
1.  **wiki-graph-closure**: PRs cited by synthesis pages.
2.  **contest-reference**: PRs related to tracked competitions.
3.  **cute-dsl-tutorial**: PRs forming the CuTe DSL learning path.
4.  **triton-in-policy**: Triton PRs meeting the narrow SM100 scope.
5.  **allowlist**: Manual overrides from `data/core-prs-allowlist.yaml`.

Sources: [README.md:44-44](), [data/core-prs.yaml:1-12](), [candidates/flashinfer.yaml:1-26](), [scripts/generate-pr-pages.py:102-142]()

---

# Page: Query & Navigation Tools

# Query & Navigation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [references/examples.md](references/examples.md)
- [references/schema.md](references/schema.md)
- [scripts/_wiki_root.py](scripts/_wiki_root.py)
- [scripts/get_page.py](scripts/get_page.py)
- [scripts/grep_wiki.py](scripts/grep_wiki.py)
- [scripts/query.py](scripts/query.py)

</details>



KernelWiki provides a suite of CLI tools and pre-built indices designed to navigate a corpus of 2,265 pages spanning raw PR data, synthesized wiki articles, and code artifacts [README.md:37-46](). These tools bridge the gap between high-level natural language queries and the specific code entities (like `tcgen05.mma` or `TMEM`) that define Blackwell optimization.

### Tooling Architecture

The query system is built on a three-layer architecture [README.md:78-83](). Tools resolve the repository root automatically via `scripts/_wiki_root.py` [scripts/_wiki_root.py:31-67](), allowing them to be run from any location within the skill directory without environment variable configuration [README.md:21-21]().

**Search & Retrieval Flow**

```mermaid
graph TD
    User["User Query"] --> Q["query.py"]
    User --> G["grep_wiki.py"]
    User --> GP["get_page.py"]
    
    subgraph "Query Engine"
        Q -- "Alias Expansion" --> AL["data/aliases.yaml"]
        Q -- "Metadata Filter" --> FM["YAML Frontmatter"]
        G -- "Regex Match" --> Body["Markdown/Code Body"]
    end
    
    subgraph "Knowledge Base Space"
        FM --> L2["wiki/ (Synthesized)"]
        FM --> L1["sources/ (Raw PRs/Docs)"]
        Body --> L2
        Body --> L1
        Body --> L0["artifacts/ (Code Bundles)"]
    end
    
    GP -- "ID Lookup" --> L2
    GP -- "Path Lookup" --> L1
    GP -- "--include-code" --> L0
```
Sources: [README.md:78-83](), [scripts/query.py:114-142](), [scripts/get_page.py:23-51](), [scripts/grep_wiki.py:22-35]()

### CLI Query Tools

The primary interface for the knowledge base consists of three Python scripts located in `scripts/` [README.md:51-55]().

*   **`query.py`**: The entry point for discovery. It supports keyword search with weighted scoring (Title > Tags > Body) and alias expansion (e.g., searching "UMMA" automatically includes "tcgen05") [scripts/query.py:114-142]().
*   **`get_page.py`**: Used for deep-diving into a specific topic. It can retrieve pages by `id` (e.g., `kernel-flash-attention-4`) or file path [scripts/get_page.py:23-30](). It features a `--follow-sources` flag to pull excerpts from cited PRs and a `--include-code` flag to append raw source code from `artifacts/` [scripts/get_page.py:134-135]().
*   **`grep_wiki.py`**: A regex-based search tool that scans both documentation and source code files (including `.cu`, `.ptx`, and `.py`) stored in the `artifacts/` directory [scripts/grep_wiki.py:47-63]().

For detailed usage and command-line flags, see **[CLI Query Tools (query.py, get_page.py, grep_wiki.py)](#2.1)**.

### Pre-built Query Indices

For users preferring structured navigation over search, the system maintains six auto-generated Markdown indices in the `queries/` directory [CLAUDE.md:17-23](). These are rebuilt by `scripts/generate-indices.py` to ensure they reflect the latest frontmatter metadata [CLAUDE.md:45-45]().

| Index | Navigation Pivot |
| :--- | :--- |
| `by-problem.md` | Maps performance symptoms (e.g., `tail-effect`) to pattern pages [SKILL.md:71-71](). |
| `by-technique.md` | Lists 15 optimization techniques with reproducibility levels [SKILL.md:72-72](). |
| `by-hardware-feature.md` | Groups content by Blackwell/Hopper hardware units (e.g., `tmem`, `tma`) [SKILL.md:73-73](). |
| `by-repo.md` | Organizes 2,179 PRs by their upstream repository [SKILL.md:76-76](). |
| `by-kernel-type.md` | Categorizes kernels (GEMM, Attention, MoE, etc.) [SKILL.md:74-74](). |
| `by-language.md` | Filters by DSL (CuTe, Triton, PTX, CUDA C++) [SKILL.md:75-75](). |

For details on how these indices are structured, see **[Pre-built Query Indices (queries/)](#2.2)**.

### Reference & Schema Documentation

The `references/` directory contains static documentation that defines the "rules of engagement" for the knowledge base [README.md:67-73](). These files help users understand the controlled vocabulary used in queries and the quality gates applied to the data.

*   **`primer.md`**: A high-level topic map for onboarding [SKILL.md:82-82]().
*   **`schema.md`**: Defines the reproducibility ladder (e.g., `snippet` vs `runnable`) and confidence levels [references/schema.md:82-100]().
*   **`examples.md`**: Provides 10 worked query patterns for common optimization tasks [references/examples.md:6-9]().

For a breakdown of these reference materials, see **[Reference Docs (primer.md, schema.md, examples.md)](#2.3)**.

### Bridging Natural Language to Code

The tools are designed to translate architectural concepts into concrete code entities found in the `artifacts/` and `wiki/` layers.

**Entity Mapping Diagram**

```mermaid
graph LR
    subgraph "Natural Language Space (User)"
        NL1["'B200 Performance'"]
        NL2["'Low Occupancy'"]
        NL3["'UMMA Instruction'"]
    end

    subgraph "Logic Layer (scripts/query.py)"
        Alias["Alias Expansion"]
        Filter["Frontmatter Filter"]
    end

    subgraph "Code Entity Space (System)"
        CE1["arch: sm100"]
        CE2["symptom: register-pressure"]
        CE3["hw_feature: tcgen05"]
        CE4["ptx: tcgen05.mma.2sm"]
    end

    NL1 --> Alias --> CE1
    NL2 --> Filter --> CE2
    NL3 --> Alias --> CE3
    CE3 --> CE4
```
Sources: [scripts/query.py:57-64](), [references/schema.md:112-125](), [SKILL.md:18-22]()

### Sources:
- [README.md:37-46]()
- [README.md:78-83]()
- [README.md:51-55]()
- [scripts/_wiki_root.py:31-67]()
- [scripts/query.py:114-142]()
- [scripts/get_page.py:23-30]()
- [scripts/get_page.py:134-135]()
- [scripts/grep_wiki.py:47-63]()
- [CLAUDE.md:17-23]()
- [CLAUDE.md:45-45]()
- [SKILL.md:71-76]()
- [SKILL.md:82-82]()
- [references/schema.md:82-100]()
- [references/examples.md:6-9]()

---

# Page: CLI Query Tools (query.py, get_page.py, grep_wiki.py)

# CLI Query Tools (query.py, get_page.py, grep_wiki.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/aliases.yaml](data/aliases.yaml)
- [scripts/get_page.py](scripts/get_page.py)
- [scripts/grep_wiki.py](scripts/grep_wiki.py)
- [scripts/query.py](scripts/query.py)

</details>



The KernelWiki CLI toolset provides a unified interface for navigating, searching, and retrieving knowledge from the Blackwell GPU optimization database. These tools bridge the gap between natural language queries and the underlying code entities (PRs, artifacts, and wiki pages) by leveraging a structured metadata system and an alias expansion engine.

### 1. Unified Search: `query.py`

`query.py` is the primary entry point for discovery. it implements a weighted scoring algorithm that searches across titles, tags, and body content while expanding user keywords using a canonical alias system.

#### Alias Expansion System
The script uses `load_alias_expansions()` to ingest `data/aliases.yaml` [scripts/query.py:30-54](). This allows the system to map colloquial terms (e.g., "UMMA") to canonical hardware features (e.g., "tcgen05") [data/aliases.yaml:6-10](). When a user provides a keyword, `expand_keyword()` generates search variants to ensure high recall [scripts/query.py:57-64]().

#### Scoring Logic
Matches are ranked based on location:
*   **Title Match:** +10 points [scripts/query.py:133-134]().
*   **Tag/Metadata Match:** +5 points [scripts/query.py:135-136]().
*   **Body Match:** +1 point per hit (capped at 3) [scripts/query.py:137-138]().

#### Search Architecture: Natural Language to Code Entity
The following diagram illustrates how `query.py` transforms a user query into a ranked list of code-backed entities.

**Query Resolution Data Flow**
```mermaid
graph TD
    User["User Query (CLI)"] --> Q["query.py"]
    Q --> AE["expand_keyword()"]
    AE --> AL["data/aliases.yaml"]
    AL --> AE
    Q --> LP["load_all_pages()"]
    LP --> W["wiki/*.md"]
    LP --> S["sources/*.md"]
    Q --> FM["load_frontmatter()"]
    FM --> SC["score_keyword_match()"]
    SC --> R["Ranked Results"]
    
    subgraph "Code Entity Space"
        W
        S
    end
```
Sources: [scripts/query.py:30-142](), [data/aliases.yaml:1-122]()

### 2. Page Retrieval: `get_page.py`

`get_page.py` is used to retrieve specific content once an ID or path is known. It supports advanced features for deep-diving into the evidence basis of a wiki page.

#### Key Functions and Features
*   **Resolution:** `find_page()` attempts to match the input against direct file paths or the `id` field in page frontmatter [scripts/get_page.py:23-51]().
*   **Source Following:** The `--follow-sources` flag parses the `sources` list in the frontmatter and prints 500-character excerpts from the cited source pages [scripts/get_page.py:160-176]().
*   **Code Inclusion:** The `--include-code` flag resolves the associated artifact bundle and prints the contents of relevant source files [scripts/get_page.py:177-185]().

#### Artifact Bundle Resolution
The script uses `_resolve_artifact_dir()` to locate source code associated with a page [scripts/get_page.py:65-127](). It follows a strict hierarchy:
1.  **Explicit:** Use `artifact_dir` from frontmatter if present [scripts/get_page.py:80-82]().
2.  **Conventional Fallback:** Infer path based on the page location (e.g., `sources/prs/cutlass/PR-123.md` maps to `artifacts/prs/cutlass/PR-123/`) [scripts/get_page.py:92-99]().
3.  **Validation:** For blogs, it consults `MANIFEST.yaml` to verify `code_present: true` before surfacing the bundle [scripts/get_page.py:114-121]().

**Entity Retrieval & Source Linking**
```mermaid
graph LR
    GP["get_page.py"] --> FP["find_page()"]
    FP --> WikiPage["Wiki Page (Layer 2)"]
    WikiPage -- "fm['sources']" --> SrcPage["Source Page (Layer 1)"]
    WikiPage -- "fm['artifact_dir']" --> Artifact["Artifact Bundle (Layer 0)"]
    
    subgraph "Knowledge Retrieval"
        WikiPage
        SrcPage
        Artifact
    end
```
Sources: [scripts/get_page.py:23-127](), [scripts/get_page.py:160-185]()

### 3. Regex Search: `grep_wiki.py`

`grep_wiki.py` provides low-level regex search capabilities across the entire repository, including the raw source code stored in `artifacts/`.

#### Scope and Extensions
The tool defines specific search scopes via `iter_files()` [scripts/grep_wiki.py:22-77]():
*   **wiki/sources:** Searches markdown files by default.
*   **artifacts:** When searching artifacts, the tool defaults to a broad set of source extensions: `.cu`, `.cuh`, `.ptx`, `.py`, `.patch`, `.cpp`, etc. [scripts/grep_wiki.py:47-63]().
*   **Custom Extensions:** Users can provide `--ext` to include specific file types (e.g., `cu,ptx`), which automatically expands the search scope to include the `artifacts/` directory [scripts/grep_wiki.py:124-126]().

#### Implementation Details
*   **Multi-Pattern Match:** Supports multiple patterns. By default, it requires all patterns to match a line (AND logic), but can be switched to OR logic with `--any` [scripts/grep_wiki.py:87-91]().
*   **Contextual Output:** Uses `grep_file()` to extract matching lines along with N lines of surrounding context [scripts/grep_wiki.py:78-99]().

Sources: [scripts/grep_wiki.py:22-112]()

### 4. Summary Table of CLI Tools

| Tool | Primary Purpose | Key Logic / Function |
| :--- | :--- | :--- |
| `query.py` | Discovery & Search | `score_keyword_match` with `data/aliases.yaml` expansion. |
| `get_page.py` | Retrieval & Inspection | `_resolve_artifact_dir` for Phase 3 code inclusion. |
| `grep_wiki.py` | Pattern Matching | `iter_files` with artifact-specific extension defaults. |

Sources: [scripts/query.py:114-142](), [scripts/get_page.py:65-127](), [scripts/grep_wiki.py:22-77]()

---

# Page: Pre-built Query Indices (queries/)

# Pre-built Query Indices (queries/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.md](index.md)
- [queries/by-hardware-feature.md](queries/by-hardware-feature.md)
- [queries/by-kernel-type.md](queries/by-kernel-type.md)
- [queries/by-language.md](queries/by-language.md)
- [queries/by-problem.md](queries/by-problem.md)
- [queries/by-repo.md](queries/by-repo.md)
- [queries/by-technique.md](queries/by-technique.md)
- [scripts/generate-indices.py](scripts/generate-indices.py)
- [scripts/get_page.py](scripts/get_page.py)
- [scripts/grep_wiki.py](scripts/grep_wiki.py)
- [scripts/query.py](scripts/query.py)
- [scripts/validate.py](scripts/validate.py)
- [sources/prs/vllm/PR-23696.md](sources/prs/vllm/PR-23696.md)

</details>



The `queries/` directory contains six auto-generated Markdown indices that provide structured navigation across the entire KernelWiki knowledge base. These indices act as "Layer 3" in the repository architecture, synthesizing data from both the raw source corpus (`sources/`) and the hand-curated wiki pages (`wiki/`).

The indices are rebuilt automatically by `scripts/generate-indices.py` [scripts/generate-indices.py:1-2]() by parsing the YAML frontmatter of every Markdown file in the repository. They allow users and LLM agents to pivot their search by hardware feature, optimization technique, problem symptom, repository of origin, kernel type, or programming language.

### Data Flow: Frontmatter to Index

The index generation process follows a strict pipeline to ensure that all cross-references remain valid and up-to-date with the underlying content.

#### Natural Language to Code Entity Space Mapping

The following diagram illustrates how the `generate-indices.py` script bridges high-level optimization concepts (Natural Language Space) to specific code entities and files (Code Entity Space).

**Index Generation Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Symptom["Symptom (e.g., 'tail-effect')"]
        Technique["Technique (e.g., 'warp-specialization')"]
        Feature["Hardware Feature (e.g., 'tcgen05')"]
    end

    subgraph "Script: generate-indices.py"
        collect["collect_all_pages()"]
        extract["extract_frontmatter()"]
        
        subgraph "Generators"
            gen_prob["generate_by_problem()"]
            gen_tech["generate_by_technique()"]
            gen_hw["generate_by_hardware_feature()"]
        end
    end

    subgraph "Code Entity Space"
        MD_Wiki["wiki/*.md (Hand-written)"]
        MD_Source["sources/**/*.md (Auto-ingested)"]
        Tags["data/tags.yaml (Controlled Vocabulary)"]
    end

    MD_Wiki --> collect
    MD_Source --> collect
    collect --> extract
    extract --> gen_prob
    extract --> gen_tech
    extract --> gen_hw
    Tags --> gen_hw

    gen_prob --> Index_Prob["queries/by-problem.md"]
    gen_tech --> Index_Tech["queries/by-technique.md"]
    gen_hw --> Index_HW["queries/by-hardware-feature.md"]
```
Sources: [scripts/generate-indices.py:42-170](), [scripts/validate.py:73-101]()

---

### Available Indices

| Index File | Purpose | Key Metadata Used |
|---|---|---|
| `by-problem.md` | Maps performance symptoms to diagnostic patterns. | `symptoms`, `candidate_techniques` |
| `by-technique.md` | Lists optimization techniques with confidence levels. | `type: technique`, `confidence`, `reproducibility` |
| `by-hardware-feature.md` | Groups all pages related to specific SM100/SM90 features. | `hardware_features`, `tags` |
| `by-repo.md` | Organizes source PRs by their upstream repository. | `repo`, `pr`, `date` |
| `by-kernel-type.md` | Groups pages by the functional type of kernel. | `kernel_types` |
| `by-language.md` | Cross-references pages by programming language/DSL. | `languages` |

#### Index Implementation Details

The `generate-indices.py` script uses the following key functions to build the indices:

1.  **`collect_all_pages()`**: Recursively scans `sources/` and `wiki/` for `.md` files and extracts their frontmatter [scripts/generate-indices.py:42-65]().
2.  **`generate_by_problem()`**: Specifically targets pages where `type: pattern`. It maps `symptoms` to `title` and resolves `candidate_techniques` (which are IDs) into clickable links to the corresponding technique pages [scripts/generate-indices.py:68-98]().
3.  **`generate_by_hardware_feature()`**: Uses a controlled vocabulary from `data/tags.yaml`. It performs redundant indexing by checking both the `hardware_features` field and the general `tags` field to ensure maximum discoverability [scripts/generate-indices.py:125-170]().
4.  **`generate_by_repo()`**: Groups entries by the `repo` field. It generates HTML anchors (e.g., `<a id="nvidiacutlass"></a>`) to support deep-linking from the main `index.md` [scripts/generate-indices.py:173-200]().

---

### Navigation Patterns

The pre-built indices are designed to be used in conjunction with the CLI tools `query.py` and `get_page.py`. While the CLI tools provide dynamic search, the indices provide a static, browsable map of the knowledge graph.

**Query & Navigation Workflow**
```mermaid
sequenceDiagram
    participant User as "User/LLM Agent"
    participant Index as "queries/by-hardware-feature.md"
    participant GetPage as "scripts/get_page.py"
    participant Wiki as "wiki/hardware/tmem.md"
    participant Source as "sources/prs/cutlass/PR-2995.md"

    User->>Index: Locate 'tmem' feature
    Index-->>User: Returns links to Wiki & PRs
    User->>GetPage: get_page.py wiki/hardware/tmem.md
    GetPage->>Wiki: Read content
    Wiki-->>User: Returns TMEM hardware details
    User->>GetPage: get_page.py pr-cutlass-2995 --include-code
    GetPage->>Source: Read frontmatter & artifact_dir
    Source-->>User: Returns PR description + extracted CUDA code
```
Sources: [scripts/get_page.py:129-185](), [index.md:17-26](), [queries/by-hardware-feature.md:1-11]()

### Maintenance and Validation

The indices are "derived artifacts." To ensure they are accurate, the following constraints are enforced by `scripts/validate.py`:

*   **Tag Integrity**: All tags used in frontmatter must exist in `data/tags.yaml`. The index generator loads these valid tags to categorize hardware features [scripts/generate-indices.py:33-39]().
*   **Frontmatter Presence**: Every Markdown file in the indexed directories must have valid YAML frontmatter. If a file is missing frontmatter, `generate-indices.py` will exit with an error [scripts/generate-indices.py:59-64]().
*   **Link Resolution**: `generate_by_problem` attempts to resolve technique IDs. If an ID in `candidate_techniques` does not match a known page `id`, it remains as plain text rather than a link [scripts/generate-indices.py:88-95]().

Sources: [scripts/generate-indices.py:1-200](), [scripts/validate.py:171-203](), [queries/by-problem.md:1-14](), [queries/by-language.md:1-7]()

---

# Page: Reference Docs (primer.md, schema.md, examples.md)

# Reference Docs (primer.md, schema.md, examples.md)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [data/core-prs.yaml](data/core-prs.yaml)
- [data/cute-dsl-universe.yaml](data/cute-dsl-universe.yaml)
- [data/inclusion-policy.yaml](data/inclusion-policy.yaml)
- [references/examples.md](references/examples.md)
- [references/primer.md](references/primer.md)
- [references/schema.md](references/schema.md)
- [scripts/_wiki_root.py](scripts/_wiki_root.py)
- [scripts/check_dod_fixtures.py](scripts/check_dod_fixtures.py)
- [scripts/check_version_freshness.py](scripts/check_version_freshness.py)
- [sources/prs/sglang/PR-21428.md](sources/prs/sglang/PR-21428.md)
- [tests/check_freshness_offline.sh](tests/check_freshness_offline.sh)

</details>



This section covers the three core reference documents located in the `references/` directory. These files serve as the primary navigation and implementation authority for both human contributors and LLM agents interacting with KernelWiki. They bridge the gap between high-level natural language queries and the structured data stored in the `wiki/` and `sources/` layers.

### Overview of Reference Documents

| Document | Purpose | Key Content |
|---|---|---|
| `primer.md` | **Topic Map** | Canonical IDs for hardware, techniques, kernels, and symptoms. |
| `schema.md` | **Data Contract** | Frontmatter specifications, confidence rules, and reproducibility ladder. |
| `examples.md` | **Query Patterns** | 10 worked examples of user questions mapped to CLI command sequences. |

Sources: [`README.md:67-72`](), [`SKILL.md:78-85`]()

---

## 2.3.1 Topic Map (primer.md)

The `primer.md` file acts as a centralized lookup table. It is designed to be the first point of entry when a user's request is broad (e.g., "How do I optimize for Blackwell?"). It maps domain concepts to specific `id` fields used by `scripts/get_page.py` and `scripts/query.py`.

### System Mapping: Concepts to Code Entities

The following diagram illustrates how `primer.md` facilitates the transition from a natural language "Symptom" or "Feature" to a specific code entity within the `wiki/` directory.

**Concept-to-Entity Resolution Flow**
```mermaid
graph TD
    User["User Query: 'Low SM Utilization'"] --> Primer["references/primer.md"]
    subgraph "Navigation Layer"
        Primer --> SymptomID["ID: pattern-low-sm-utilization"]
        Primer --> HardwareID["ID: hw-clc"]
    end
    subgraph "Code Entity Space (wiki/)"
        SymptomID --> PatternPage["wiki/patterns/low-sm-utilization.md"]
        HardwareID --> HardwarePage["wiki/hardware/clc.md"]
    end
    PatternPage --> Technique["technique-persistent-kernels"]
    Technique --> TechPage["wiki/techniques/persistent-kernels.md"]
```

### Key Mapping Tables in Primer
*   **Hardware Features**: Maps features like `tcgen05` and `TMEM` to `hw-*` IDs [`references/primer.md:14-26`]().
*   **Optimization Techniques**: Lists 15 techniques (e.g., Warp Specialization, Epilogue Fusion) with their `technique-*` IDs [`references/primer.md:29-48`]().
*   **Kernel Case Studies**: Maps high-performance kernels (FlashAttention-4, DeepGEMM) to `kernel-*` IDs [`references/primer.md:51-67`]().
*   **Diagnosis Patterns**: Maps performance symptoms (e.g., "Tail Effect") to `pattern-*` IDs [`references/primer.md:70-81`]().

Sources: [`references/primer.md:6-114`]()

---

## 2.3.2 Frontmatter Schema (schema.md)

The `schema.md` (and its extended version in `CLAUDE.md`) defines the metadata contract enforced by `scripts/validate.py`. This ensures that every page in the wiki is machine-readable and follows strict quality gates.

### Quality Gate Definitions

The schema defines several "Ladders" that categorize the reliability and utility of the content:

1.  **Confidence Rules**:
    *   `verified`: Requires both official-doc and upstream-code evidence [`references/schema.md:77-77`]() (enforced by the `evidence_basis` field [`README.md:114-114`]()).
    *   `source-reported`: At least one authoritative source.
    *   `inferred`: Synthesized from multiple sources.
    *   `experimental`: Undocumented or version-sensitive PTX tricks [`CLAUDE.md:75-81`]().

2.  **Reproducibility Ladder**:
    *   `concept` → `pseudocode` → `snippet` → `runnable` → `benchmarked`.
    *   **Mandatory Minimum**: All `technique`, `kernel`, and `language` pages must reach at least the `snippet` level [`CLAUDE.md:83-91`]().

### Controlled Vocabulary & Aliases
The schema references `data/tags.yaml` for valid tags and `data/aliases.yaml` for synonym expansion. For example, a query for `UMMA` is automatically expanded to `tcgen05` by the query engine using these definitions [`CLAUDE.md:65-74`]().

Sources: [`references/schema.md:1-118`](), [`CLAUDE.md:47-91`](), [`README.md:108-118`]()

---

## 2.3.3 Worked Query Patterns (examples.md)

`examples.md` provides a library of 10 worked patterns. These patterns demonstrate the "Synthesis Pattern" required for high-quality technical answers.

### The Synthesis Pattern
A standard response from KernelWiki must follow this data flow:
1.  **Topic Framing**: Cite the wiki page (e.g., `wiki/hardware/tcgen05-mma.md`).
2.  **Mechanism**: Explain the hardware/technique interaction.
3.  **Code Snippet**: Provide the validated snippet from the page.
4.  **Performance Evidence**: Report the 6-field `performance_claims` (gpu, dtype, shape, metric, value, source_id).
5.  **References**: Link back to the original `sources/prs/` or `sources/blogs/`.

Sources: [`references/examples.md:161-182`]()

### Example Mapping: Problem to Solution
This diagram shows the implementation of "Example 2" from the reference doc.

**Diagnostic Query Flow (Example 2)**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Q["'My kernel has low SM utilization'"]
    end
    subgraph "CLI Tooling (scripts/)"
        CMD1["query.py --symptom low-sm-utilization"]
        CMD2["get_page.py pattern-low-sm-utilization"]
    end
    subgraph "Data Entity Space"
        Pattern["wiki/patterns/low-sm-utilization.md"]
        HW["wiki/hardware/clc.md"]
        Source["sources/blogs/tcgen05-tutorial.md"]
    end
    Q --> CMD1
    CMD1 --> Pattern
    Pattern -- "suggests" --> HW
    HW -- "validated by" --> Source
```

Sources: [`references/examples.md:28-41`]()

---

## 2.3.4 Maintenance & Validation

The integrity of these reference docs is maintained by the validation suite.

*   **`scripts/validate.py`**: Checks that all `id` references in `primer.md` actually exist in the `wiki/` or `sources/` directories [`README.md:98-98`]().
*   **`scripts/check_version_freshness.py`**: Ensures that `version_sensitive` pointers in the reference docs (such as the Triton 3.6 anchor in `primer.md` and `examples.md`) are not stale [`scripts/check_version_freshness.py:86-112`]().
*   **`scripts/check_dod_fixtures.py`**: Verifies that the "Definition of Done" (DoD) for specific technical questions is met by the existing assets [`scripts/check_dod_fixtures.py:74-113`]().

Sources: [`README.md:102-106`](), [`scripts/check_version_freshness.py:1-36`](), [`scripts/check_dod_fixtures.py:1-14`]()

---

# Page: Blackwell Hardware Features (SM100)

# Blackwell Hardware Features (SM100)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wiki/hardware/clc.md](wiki/hardware/clc.md)
- [wiki/hardware/tcgen05-mma.md](wiki/hardware/tcgen05-mma.md)
- [wiki/hardware/tmem.md](wiki/hardware/tmem.md)
- [wiki/kernels/fused-moe.md](wiki/kernels/fused-moe.md)
- [wiki/kernels/nvfp4-gemm.md](wiki/kernels/nvfp4-gemm.md)
- [wiki/languages/cuda-cpp.md](wiki/languages/cuda-cpp.md)
- [wiki/languages/ptx-sm100.md](wiki/languages/ptx-sm100.md)
- [wiki/migration/register-to-tmem.md](wiki/migration/register-to-tmem.md)
- [wiki/migration/wgmma-to-tcgen05.md](wiki/migration/wgmma-to-tcgen05.md)
- [wiki/techniques/persistent-kernels.md](wiki/techniques/persistent-kernels.md)
- [wiki/techniques/tile-scheduling.md](wiki/techniques/tile-scheduling.md)

</details>



## Overview

The NVIDIA Blackwell architecture (SM100) represents a significant architectural shift from the previous Hopper (SM90) generation. While Hopper introduced the Tensor Memory Accelerator (TMA) and the `wgmma` instruction, Blackwell refines these asynchronous concepts by introducing **Tensor Memory (TMEM)** and the **Tensor Core Generation 05 (tcgen05)** instruction set.

The most critical change is the decoupling of matrix-multiply-accumulate (MMA) operations from the register file. In Blackwell, accumulators are stored in a dedicated 256KB TMEM per SM, drastically reducing register pressure and enabling higher occupancy and more complex fused kernels. Additionally, **Cluster Launch Control (CLC)** provides hardware-assisted dynamic scheduling for persistent kernels, eliminating the "tail effect" in large-scale GEMM and attention workloads.

## Core Hardware Features

### [tcgen05 MMA Instruction](#3.1)
The `tcgen05.mma` instruction (also referred to as **UMMA** in CUTLASS) is the primary compute engine for Blackwell. Unlike Hopper's `wgmma`, which required coordinated issuance by a 128-thread warpgroup, `tcgen05` is issued by a **single thread** [wiki/hardware/tcgen05-mma.md:73-75](). It supports a wide array of data types, including native **NVFP4** (E2M1) with block scaling [wiki/hardware/tcgen05-mma.md:43](). It can operate in a 1-SM mode (M=128) or a cooperative 2-SM mode (M=256) [wiki/hardware/tcgen05-mma.md:51-69]().

For details, see [tcgen05 MMA Instruction](#3.1).

### [Tensor Memory (TMEM)](#3.2)
TMEM is a new 256KB addressable memory space per SM, organized as 128 rows by 512 columns of 32-bit elements [wiki/hardware/tmem.md:22-32](). It serves as the primary storage for MMA accumulators. TMEM is **explicitly managed** via `tcgen05.alloc` and `tcgen05.dealloc` PTX instructions [wiki/hardware/tmem.md:67-68](). By offloading accumulators to TMEM, Blackwell kernels can operate with as few as 20-30 registers per thread, compared to the 128+ required on Hopper [wiki/migration/register-to-tmem.md:86-96]().

For details, see [Tensor Memory (TMEM)](#3.2).

### [Cluster Launch Control (CLC)](#3.3)
CLC is a hardware mechanism for **dynamic tile scheduling** in persistent kernels [wiki/hardware/clc.md:15-17](). It replaces software-based loops with a hardware queue where CTAs request work via `clusterlaunchcontrol.try_cancel` [wiki/hardware/clc.md:59-60](). This enables perfect load balancing across SMs and allows for dynamic cancellation of work, which is essential for speculative decoding and early termination patterns [wiki/hardware/clc.md:153-157]().

For details, see [Cluster Launch Control (CLC)](#3.3).

### [TMA, mbarrier, PDL/GDC & Other SM100 Features](#3.4)
Blackwell enhances the Tensor Memory Accelerator (TMA) to support **128-byte swizzling**, which is mandatory for `tcgen05` SMEM descriptors [wiki/migration/wgmma-to-tcgen05:33](). Synchronization is handled via `mbarrier` primitives that support asynchronous arrival and phase-based waiting [wiki/languages/cuda-cpp.md:68-90](). Other features include native support for **MXFP4** and **NVFP4** formats with block scaling [wiki/hardware/tcgen05-mma.md:45-47]().

For details, see [TMA, mbarrier, PDL/GDC & Other SM100 Features](#3.4).

## Architectural Comparison: Hopper vs. Blackwell

The following diagram illustrates the transition from the Hopper-style register-centric MMA to the Blackwell TMEM-centric model.

**MMA Execution Flow: SM90 vs. SM100**

```mermaid
graph TD
    subgraph SM90_Hopper ["SM90 (Hopper)"]
        H_SMEM["Shared Memory (SMEM)"] -- "ldmatrix" --> H_REGS["Register File (Accumulators)"]
        H_REGS -- "wgmma (Warpgroup)" --> H_REGS
    end

    subgraph SM100_Blackwell ["SM100 (Blackwell)"]
        B_SMEM["Shared Memory (SMEM)"] -- "tcgen05.mma (Single Thread)" --> B_TMEM["Tensor Memory (TMEM)"]
        B_TMEM -- "tcgen05.ld/st" --> B_REGS["Register File (Minimal)"]
        B_CLC["CLC Hardware Scheduler"] -- "try_cancel" --> B_TILE["Persistent Loop"]
    end

    H_SMEM -.-> B_SMEM
    H_REGS -.-> B_TMEM
```
Sources: [wiki/migration/wgmma-to-tcgen05.md:19-26](), [wiki/migration/register-to-tmem.md:17-22](), [wiki/hardware/clc.md:15-24]()

## Code Entity Mapping

The following table and diagram bridge the hardware concepts to the specific PTX instructions and CUTLASS abstractions used to interact with them.

| Hardware Feature | PTX Instruction | CUTLASS / CuTe Entity |
| :--- | :--- | :--- |
| **MMA Engine** | `tcgen05.mma` | `cutlass::arch::Sm100`, `SM100_MMA` |
| **TMEM Management** | `tcgen05.alloc` / `dealloc` | `alloc_tmem()`, `dealloc_tmem()` |
| **Data Transfer** | `tcgen05.ld` / `st` / `cp` | `make_tmem_ptr()`, `copy(TMEM, ...)` |
| **Scheduling** | `clusterlaunchcontrol.try_cancel` | `PersistentTileSchedulerSm100` |
| **Synchronization** | `tcgen05.fence` | `tcgen05.fence::before_thread_sync` |

**Hardware-to-Code Mapping**

```mermaid
graph LR
    subgraph Hardware_Units ["Hardware Units"]
        TC["Tensor Core Gen 5"]
        TM["Tensor Memory (256KB)"]
        CLC["Cluster Launch Control"]
    end

    subgraph PTX_Instructions ["PTX Instructions"]
        PTX_MMA["tcgen05.mma.cta_group::1"]
        PTX_ALLOC["tcgen05.alloc.cta_group::1"]
        PTX_CLC["clusterlaunchcontrol.try_cancel"]
    end

    subgraph CUTLASS_Entities ["CUTLASS 4.5 Abstractions"]
        C_SCHED["PersistentTileSchedulerSm100"]
        C_MMA["KernelPtrArrayTmaWarpSpecialized1SmNvf4Sm100"]
        C_TMEM["tmem_alloc_cta"]
    end

    TC --> PTX_MMA --> C_MMA
    TM --> PTX_ALLOC --> C_TMEM
    CLC --> PTX_CLC --> C_SCHED
```
Sources: [wiki/languages/ptx-sm100.md:17-43](), [wiki/hardware/clc.md:160-180](), [wiki/kernels/nvfp4-gemm.md:73-98](), [wiki/languages/cuda-cpp.md:19-33]()

## Summary of Key Specifications

| Specification | Hopper (SM90) | Blackwell (SM100) |
| :--- | :--- | :--- |
| **MMA Issuance** | Warpgroup (128 threads) | Single Thread |
| **Accumulator** | Register-based | TMEM-based (256KB) |
| **Max SMEM Swizzle** | 64-byte | 128-byte (Required) |
| **Scheduling** | Software-defined / Static | Hardware-assisted (CLC) |
| **Native Formats** | FP16, BF16, FP8, TF32 | Adds NVFP4, MXFP4, Block Scaling |
| **MMA Shape (1-SM)** | 64x256x16 (BF16) | 128x256x16 (BF16) |

Sources: [wiki/hardware/tcgen05-mma.md:26-34](), [wiki/hardware/tcgen05-mma.md:51-58](), [wiki/hardware/tmem.md:22-32](), [wiki/migration/wgmma-to-tcgen05.md:33]()

---

# Page: tcgen05 MMA Instruction

# tcgen05 MMA Instruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/tags.yaml](data/tags.yaml)
- [sources/blogs/colfax-cutlass-blackwell.md](sources/blogs/colfax-cutlass-blackwell.md)
- [sources/blogs/deepgemm.md](sources/blogs/deepgemm.md)
- [sources/blogs/flash-attention-4.md](sources/blogs/flash-attention-4.md)
- [sources/blogs/flashmla.md](sources/blogs/flashmla.md)
- [sources/blogs/gated-delta-net.md](sources/blogs/gated-delta-net.md)
- [sources/blogs/tcgen05-tutorial.md](sources/blogs/tcgen05-tutorial.md)
- [sources/blogs/yue-nvfp4-hackathon.md](sources/blogs/yue-nvfp4-hackathon.md)
- [sources/docs/nvidia-cutlass-blackwell.md](sources/docs/nvidia-cutlass-blackwell.md)
- [wiki/hardware/clc.md](wiki/hardware/clc.md)
- [wiki/hardware/tcgen05-mma.md](wiki/hardware/tcgen05-mma.md)
- [wiki/hardware/tmem.md](wiki/hardware/tmem.md)
- [wiki/kernels/fused-moe.md](wiki/kernels/fused-moe.md)
- [wiki/kernels/nvfp4-gemm.md](wiki/kernels/nvfp4-gemm.md)
- [wiki/languages/cuda-cpp.md](wiki/languages/cuda-cpp.md)
- [wiki/languages/ptx-sm100.md](wiki/languages/ptx-sm100.md)
- [wiki/migration/register-to-tmem.md](wiki/migration/register-to-tmem.md)
- [wiki/migration/wgmma-to-tcgen05.md](wiki/migration/wgmma-to-tcgen05.md)
- [wiki/techniques/persistent-kernels.md](wiki/techniques/persistent-kernels.md)
- [wiki/techniques/tile-scheduling.md](wiki/techniques/tile-scheduling.md)

</details>



## Overview

The `tcgen05.mma` instruction is the fundamental Matrix-Multiply-Accumulate (MMA) primitive for the Blackwell architecture (SM100/SM100a), succeeding Hopper's `wgmma.mma_async`. Standing for **Tensor Core Generation 05**, it introduces a unified issuance model where a single thread coordinates the execution of large matrix operations, with results stored in a dedicated **Tensor Memory (TMEM)** space [wiki/hardware/tcgen05-mma.md:18-22]().

In the CUTLASS framework, this hardware feature is abstracted as **UMMA** (Unified Matrix Multiply-Accumulate) [wiki/hardware/tcgen05-mma.md:22-23]().

### Key Architectural Shifts

| Property | Hopper (SM90) | Blackwell (SM100) |
|---|---|---|
| **Issuing Scope** | Warpgroup (128 threads) | Single thread (typically Warp 0, Lane 0) |
| **Accumulator** | Registers (High Pressure) | Tensor Memory (TMEM, 256KB/SM) |
| **Operand A Source** | Registers or SMEM | Shared Memory (SMEM) only |
| **Data Movement** | `ldmatrix` to registers | Direct from SMEM via descriptor |
| **Synchronization** | Warpgroup-scoped barriers | Async `tcgen05.fence` |

Sources: [wiki/hardware/tcgen05-mma.md:26-34](), [wiki/migration/wgmma-to-tcgen05.md:19-25]()

## Single-Thread Issuance Model

Unlike Hopper's `wgmma`, which required all 128 threads in a warpgroup to issue the instruction simultaneously, `tcgen05.mma` is issued by a **single thread** [wiki/hardware/tcgen05-mma.md:71-73](). This simplification eliminates warpgroup synchronization overhead during the issuance phase.

The instruction is fully asynchronous; once issued, the hardware pipeline executes the MMA in the background while the issuing thread continues execution [wiki/hardware/tcgen05-mma.md:75-77]().

### MMA Issuance Pattern
```cuda
if (threadIdx.x == 0) {
    asm volatile(
        "tcgen05.mma.cta_group::1.kind::f16 "
        "[%0], %1, %2, %3, 1;" // 1 = enable accumulation
        :
        : "r"(tmem_addr), "l"(desc_a), "l"(desc_b), "r"(0)
    );
}
```
Sources: [wiki/hardware/tcgen05-mma.md:81-95](), [wiki/languages/cuda-cpp.md:35-46]()

## Supported Data Types and Shapes

Blackwell supports a wider array of precisions, specifically targeting narrow-bit floating point formats with native block scaling [wiki/hardware/tcgen05-mma.md:37-47]().

| Precision | A/B Type | Accumulator | MMA Shape (1-SM) | Scaling Mode |
|---|---|---|---|---|
| **FP16/BF16** | 16-bit | FP32 | 128 x 256 x 16 | None |
| **TF32** | 19-bit | FP32 | 128 x 256 x 8 | None |
| **FP8/FP6/FP4** | 8/6/4-bit | FP32 | 128 x 256 x 32 | Block (UE8M0) |
| **INT8** | 8-bit | INT32 | 128 x 256 x 32 | None |
| **NVFP4** | 4-bit | FP32 | 128 x 256 x 64 | Block-scaled |

Sources: [wiki/hardware/tcgen05-mma.md:39-47](), [wiki/kernels/nvfp4-gemm.md:53-69]()

### 1-SM vs 2-SM Cooperative Modes

`tcgen05.mma` supports two cooperative scopes defined by the `cta_group` qualifier:

1.  **cta_group::1 (1-SM)**: A single CTA owns the MMA. The shape is typically `m128n256kX` [wiki/hardware/tcgen05-mma.md:51-58]().
2.  **cta_group::2 (2-SM)**: Two CTAs in a cluster cooperate to perform a larger MMA. The M-dimension doubles to 256 (e.g., `m256n256k16` for BF16) as each SM contributes its local TMEM partition to the shared operation [wiki/hardware/tcgen05-mma.md:60-69]().

### 2-SM Cooperative PTX
```ptx
// Cooperative MMA across two paired CTAs
tcgen05.mma.cta_group::2.kind::f16 [tmem_addr], desc_a, desc_b, idesc, 0;
```
Sources: [wiki/hardware/tcgen05-mma.md:109-115](), [sources/blogs/flash-attention-4.md:83-92]()

## Matrix Descriptors and Memory Layout

`tcgen05.mma` does not use register fragments for operands. Instead, it reads directly from Shared Memory (SMEM) using **64-bit matrix descriptors** [wiki/hardware/tcgen05-mma.md:30-32]().

### 128-Byte Swizzling Requirement
A critical requirement for `tcgen05` is that Shared Memory must be organized with **128-byte swizzling** [wiki/migration/wgmma-to-tcgen05.md:33](). Using Hopper's 64-byte swizzle pattern will result in incorrect data access. Furthermore, TMA (Tensor Memory Accelerator) loads into SMEM must align to 128-byte boundaries to be compatible with `tcgen05` descriptors [wiki/kernels/nvfp4-gemm.md:176-183]().

### Matrix Descriptor Mapping
**Entity Mapping: Code to Hardware**
```mermaid
graph TD
    subgraph "Code Space (C++/PTX)"
        DESC["Matrix Descriptor (uint64_t)"]
        TMEM_PTR["tmem_addr (uint32_t)"]
        MMA_INST["tcgen05.mma.cta_group::1"]
    end

    subgraph "Hardware Space (SM100)"
        SMEM_BUF["128B Swizzled SMEM"]
        TMEM_BANK["TMEM (256KB Accumulator Bank)"]
        TENSOR_CORE["Tensor Core Gen 05"]
    end

    DESC -- "Points to" --> SMEM_BUF
    TMEM_PTR -- "Indices" --> TMEM_BANK
    MMA_INST -- "Reads Operands" --> SMEM_BUF
    MMA_INST -- "Accumulates to" --> TMEM_BANK
    TENSOR_CORE -- "Executes" --> MMA_INST
```
Sources: [wiki/hardware/tcgen05-mma.md:28-33](), [wiki/hardware/tmem.md:22-32](), [wiki/migration/wgmma-to-tcgen05.md:130-147]()

## Synchronization with tcgen05.fence

Correctness with `tcgen05` requires explicit software synchronization. The hardware does not guarantee that an MMA is complete before subsequent instructions (like TMEM loads) execute [wiki/hardware/tcgen05-mma.md:162-164]().

The `tcgen05.fence` instruction is used to create these ordering guarantees:
*   **tcgen05.fence::before_thread_sync**: Used before a `__syncthreads()` to ensure all MMA operations issued by any thread in the CTA are visible to all threads after the sync [wiki/hardware/tcgen05-mma.md:181-182]().
*   **tcgen05.fence::after_thread_sync**: Used after a sync to ensure subsequent `tcgen05` operations (like `tcgen05.ld`) see the results of prior MMAs [wiki/hardware/tcgen05-mma.md:184-185]().

### Correct Synchronization Pattern
```cuda
// 1. Issue MMA
if (threadIdx.x == 0) tcgen05_mma_issue(tmem_acc, desc_a, desc_b);

// 2. Mandatory Fence
asm volatile("tcgen05.fence::before_thread_sync;");
__syncthreads();

// 3. Safe to read from TMEM
float4 results = tmem_load_f32x4(tmem_acc);
```
Sources: [wiki/hardware/tcgen05-mma.md:166-176](), [wiki/hardware/tmem.md:132-135]()

## Comparison with Hopper wgmma

The transition from `wgmma` to `tcgen05` primarily addresses the **register pressure bottleneck** [wiki/migration/register-to-tmem.md:17-21]().

| Feature | Hopper `wgmma` | Blackwell `tcgen05` |
|---|---|---|
| **Accumulator Pressure** | 128+ registers/thread | 0 registers (stored in TMEM) |
| **Occupancy Limit** | Often limited by registers | Limited by TMEM capacity (512 cols) |
| **Operand Loading** | Requires `ldmatrix` overhead | Zero-overhead SMEM descriptor |
| **Async Model** | Warpgroup commit/wait | Fence-based single-thread issuance |

### Impact on Register Budget
On Hopper, a typical GEMM might use ~174 registers per thread, limiting occupancy to 1-2 CTAs per SM [wiki/migration/register-to-tmem.md:30-46](). On Blackwell, the same kernel uses ~29 registers per thread because the accumulator is offloaded to TMEM, allowing the SM to potentially host more CTAs or use the freed registers for complex epilogue fusion [wiki/migration/register-to-tmem.md:77-96]().

**Data Flow: Hopper vs Blackwell**
```mermaid
graph LR
    subgraph "Hopper (SM90)"
        H_SMEM["SMEM"] --> H_LDM["ldmatrix"]
        H_LDM --> H_REGS["Registers (Accumulator)"]
        H_REGS --> H_WGMMA["wgmma.mma_async"]
        H_WGMMA --> H_REGS
    end

    subgraph "Blackwell (SM100)"
        B_SMEM["SMEM (128B Swizzle)"] -- "Descriptor" --> B_TC05["tcgen05.mma"]
        B_TC05 --> B_TMEM["TMEM (Dedicated Accumulator)"]
        B_TMEM --> B_TC05
    end
```
Sources: [wiki/migration/wgmma-to-tcgen05.md:19-25](), [wiki/migration/register-to-tmem.md:100-145]()

---

# Page: Tensor Memory (TMEM)

# Tensor Memory (TMEM)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wiki/hardware/tcgen05-mma.md](wiki/hardware/tcgen05-mma.md)
- [wiki/hardware/tmem.md](wiki/hardware/tmem.md)
- [wiki/kernels/deepgemm.md](wiki/kernels/deepgemm.md)
- [wiki/kernels/flashmla.md](wiki/kernels/flashmla.md)
- [wiki/kernels/gated-delta-net.md](wiki/kernels/gated-delta-net.md)
- [wiki/kernels/grouped-gemm.md](wiki/kernels/grouped-gemm.md)
- [wiki/kernels/nsa.md](wiki/kernels/nsa.md)
- [wiki/languages/cuda-cpp.md](wiki/languages/cuda-cpp.md)
- [wiki/languages/ptx-sm100.md](wiki/languages/ptx-sm100.md)
- [wiki/migration/register-to-tmem.md](wiki/migration/register-to-tmem.md)
- [wiki/migration/wgmma-to-tcgen05.md](wiki/migration/wgmma-to-tcgen05.md)
- [wiki/techniques/double-buffering.md](wiki/techniques/double-buffering.md)
- [wiki/techniques/epilogue-fusion.md](wiki/techniques/epilogue-fusion.md)
- [wiki/techniques/fine-grained-quantization.md](wiki/techniques/fine-grained-quantization.md)
- [wiki/techniques/swizzling.md](wiki/techniques/swizzling.md)

</details>



## Overview

Tensor Memory (TMEM) is a dedicated, addressable memory space introduced in the Blackwell architecture (SM100/SM100a) [hw-tmem:18-22](). Each Streaming Multiprocessor (SM) contains **256KB of TMEM**, which serves as the primary storage for `tcgen05.mma` accumulators [hw-tmem:22-22]().

TMEM fundamentally changes the GPU programming model by offloading accumulator storage from the register file. On the previous Hopper architecture (SM90), a single `wgmma` operation could consume upwards of 128 registers per thread for the accumulator alone, leading to severe register pressure and limited occupancy [migration-register-to-tmem:19-21](). By moving these accumulators to TMEM, Blackwell frees registers for complex epilogue logic and data movement, significantly improving kernel efficiency [migration-register-to-tmem:95-96]().

## Architecture Layout

TMEM is logically organized as a 2D matrix of 32-bit (4-byte) elements [hw-tmem:26-32]().

| Dimension | Size | Description |
|---|---|---|
| **Rows** | 128 | Mapped to warp lanes (4 warps $\times$ 32 lanes) |
| **Columns** | 512 | 32-bit elements per row |
| **Total Capacity** | 256 KB | 128 rows $\times$ 512 columns $\times$ 4 bytes |

### Row-to-Lane Mapping
TMEM rows are hard-wired to specific warp lanes within a CTA [hw-tmem:34-45](). Each thread "owns" the TMEM row corresponding to its warp ID and lane ID. When a thread `T` in warp `W` performs a TMEM operation, it accesses row `W * 32 + (T % 32)` [hw-tmem:45-45]().

### Column Addressing
Columns are addressed via a column offset in the TMEM descriptor [hw-tmem:47-49](). A standard 128x256 FP32 MMA accumulator tile occupies all 128 rows and 256 columns (half of the total TMEM capacity) [hw-tmem:49-53]().

### Data Flow and Code Entities
The following diagram illustrates how TMEM interacts with other hardware units and the specific PTX/CUDA entities used to manage these transitions.

**TMEM Data Flow Diagram**
```mermaid
graph TD
    subgraph "Global Memory (GMEM)"
        GMEM_DATA["Matrix Data"]
    end

    subgraph "Shared Memory (SMEM)"
        SMEM_DATA["Swizzled Matrix (128B)"]
        SMEM_DESC["Matrix Descriptor (uint64_t)"]
    end

    subgraph "Tensor Memory (TMEM)"
        TMEM_ACC["Accumulator Columns (0-511)"]
    end

    subgraph "Register File (RF)"
        REGS["General Purpose Registers"]
    end

    GMEM_DATA -- "cp.async.bulk.tensor" --> SMEM_DATA
    SMEM_DATA -- "tcgen05.mma (via SMEM_DESC)" --> TMEM_ACC
    SMEM_DATA -- "tcgen05.cp" --> TMEM_ACC
    TMEM_ACC -- "tcgen05.ld" --> REGS
    REGS -- "tcgen05.st" --> TMEM_ACC
    REGS -- "STG" --> GMEM_DATA

    style TMEM_ACC stroke-width:4px
```
Sources: [hw-tmem:149-199](), [hw-tcgen05-mma:101-107](), [lang-ptx:19-43](), [technique-swizzling:17-23]()

## Lifecycle Management

TMEM is **explicitly managed**; the programmer must allocate and deallocate space using `tcgen05` instructions [hw-tmem:65-67]().

### Allocation and Deallocation
Allocation is **CTA-scoped**. While only one thread (typically thread 0) issues the `tcgen05.alloc` instruction, the resulting TMEM base address must be broadcast to all warps in the CTA, usually via shared memory [hw-tmem:92-97]().

*   **Allocation**: `tcgen05.alloc.cta_group::1.sync.aligned.shared::cta.b32 [%0], %1;` [hw-tmem:82-82]().
*   **Deallocation**: `tcgen05.dealloc.cta_group::1.sync.aligned.b32 %0, %1;` [hw-tmem:105-105]().

**Warning**: Failure to deallocate TMEM before a CTA exits will leak memory, preventing subsequent CTAs from allocating and potentially hanging persistent kernels [hw-tmem:114-114]().

### Persistent Kernel Integration
In a persistent GEMM kernel, TMEM is allocated once at the start and persists across multiple output tiles, eliminating re-allocation overhead [hw-tmem:118-144]().

Sources: [hw-tmem:71-114](), [lang-cuda-cpp:20-33](), [lang-cuda-cpp:57-62]()

## Data Movement Operations

### Register Transfers
Individual threads can move data between their assigned TMEM row and local registers using `ld` (load) and `st` (store) variants [hw-tmem:149-199]().
*   **tcgen05.ld**: Loads 32-bit elements from TMEM columns into registers. Supports vectorized loads (e.g., `.x4` for 4 consecutive FP32 values) [hw-tmem:181-192]().
*   **tcgen05.st**: Stores register values into TMEM columns. Often used for zero-initializing accumulators [hw-tmem:156-171]().

### Bulk SMEM to TMEM Copy
The `tcgen05.cp` instruction allows for high-bandwidth bulk transfers of shaped matrix tiles from SMEM directly into TMEM [hw-tmem:214-223](). This is useful for initializing TMEM with weights or previous partial results.
*   **Instruction**: `tcgen05.cp.cta_group::1.128x256b [taddr], sdesc;` [hw-tmem:222-222]().

### Synchronization (tcgen05.fence)
TMEM operations are asynchronous. Explicit fences are mandatory to ensure that MMA results are visible before they are read by the epilogue [hw-tcgen05-mma:162-164]().
*   **tcgen05.fence::before_thread_sync**: Inserted before a `__syncthreads()` and subsequent TMEM loads [hw-tcgen05-mma:182-182]().
*   **tcgen05.fence::after_thread_sync**: Inserted after a `__syncthreads()` before issuing new `tcgen05` commands [hw-tcgen05-mma:185-185]().

Sources: [hw-tmem:149-223](), [lang-ptx:19-43](), [hw-tcgen05-mma:162-186]()

## Optimization Patterns

### TMEM Double-Buffering
Because each SM has 512 TMEM columns and a standard 128x256 MMA tile only requires 256 columns, developers can implement **ping-pong buffering** [technique-double-buffering:19-21]().
1.  **Buffer A (Cols 0-255)**: MMA warp accumulates current tile results.
2.  **Buffer B (Cols 256-511)**: Epilogue warps read and process the *previous* tile's results.

This pattern enables perfect overlap between the compute-heavy MMA and the memory-heavy epilogue [technique-double-buffering:24-32]().

### Impact on Occupancy and Register Pressure
The shift from register-based accumulators to TMEM drastically reduces the register footprint per thread [migration-register-to-tmem:77-86]().

| Metric | Hopper (SM90) | Blackwell (SM100) |
|---|---|---|
| **Accumulator Storage** | Registers (128+ per thread) | TMEM (0 registers) |
| **Typical Reg/Thread** | ~174-300 | ~29 |
| **Binding Constraint** | Register File Size | TMEM Capacity (256KB) |
| **Max CTAs per SM** | 1-2 (Register limited) | 2 (TMEM limited) |

**Blackwell Resource Mapping**
```mermaid
classDiagram
    class SM100_Resources {
        +RegisterFile 256KB
        +SharedMemory 224KB
        +TensorMemory 256KB
    }
    class CTA_Management {
        +tcgen05_alloc_cta()
        +tcgen05_dealloc_cta()
    }
    class DataOperations {
        +tcgen05_mma()
        +tcgen05_ld_st()
        +tcgen05_fence()
    }
    SM100_Resources --|> CTA_Management : "Managed via"
    CTA_Management --|> DataOperations : "Enables"
    DataOperations --|> SM100_Resources : "Operates on"
```
Sources: [technique-double-buffering:19-40](), [migration-register-to-tmem:27-57](), [migration-register-to-tmem:77-96](), [technique-epilogue-fusion:30-33]()

---

# Page: Cluster Launch Control (CLC)

# Cluster Launch Control (CLC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sources/docs/cutlass-clc-documentation.md](sources/docs/cutlass-clc-documentation.md)
- [wiki/hardware/clc.md](wiki/hardware/clc.md)
- [wiki/kernels/fused-moe.md](wiki/kernels/fused-moe.md)
- [wiki/kernels/nvfp4-gemm.md](wiki/kernels/nvfp4-gemm.md)
- [wiki/techniques/persistent-kernels.md](wiki/techniques/persistent-kernels.md)
- [wiki/techniques/tile-scheduling.md](wiki/techniques/tile-scheduling.md)

</details>



Cluster Launch Control (CLC) is a Blackwell-specific (SM100) hardware mechanism for **dynamic tile scheduling** in persistent kernels. It replaces the software-based static scheduling used in Hopper (SM90) and earlier architectures with a hardware-assisted queue that enables superior load balancing, tail-effect mitigation, and dynamic work cancellation [wiki/hardware/clc.md:15-24]().

## Overview and Purpose

In traditional GPU kernels, the CUDA runtime pre-assigns tile coordinates to CTAs at launch time. On Blackwell, CLC allows persistent CTAs to dynamically request work from a hardware queue while the kernel is running. This shift from "push" (runtime-assigned) to "pull" (CTA-requested) scheduling addresses several performance bottlenecks:

*   **Tail-Effect Elimination**: In the final "wave" of a GEMM where remaining tiles are fewer than the number of SMs, CLC ensures that idle SMs immediately pick up the remaining work, rather than waiting for specific pre-assigned CTAs to finish [wiki/hardware/clc.md:42-53]().
*   **Load Balancing**: CLC naturally handles variable-cost tiles (e.g., triangular attention masks or MoE expert imbalance) by assigning more work to faster-completing SMs [wiki/techniques/persistent-kernels.md:106-114]().
*   **Dynamic Cancellation**: Using the `try_cancel` interface, kernels can cancel pending work that is no longer needed, such as in speculative decoding or early-exit attention [wiki/hardware/clc.md:153-157]().

### Comparison: Hopper vs. Blackwell Scheduling

| Aspect | Hopper (Static Stride) | Blackwell (CLC) |
| :--- | :--- | :--- |
| **Scheduling** | Software loop with fixed stride | Hardware CLC unit assigns tiles |
| **Load Balancing** | Fixed; uneven if tile costs vary | Dynamic; CLC rebalances automatically |
| **Tail Effect** | Last wave may have partial occupancy | CLC minimizes by giving fast CTAs more tiles |
| **Launch Overhead** | Grid launch for each new problem | CLC can chain multiple problems |
| **L2 Locality** | Depends on software stride pattern | Hardware-assisted Swizzled Raster |

Sources: [wiki/techniques/persistent-kernels.md:106-114](), [wiki/hardware/clc.md:25-53]().

---

## Hardware Interface and PTX

CLC interaction occurs at the PTX level via a cancel/query sequence. A running CTA or cluster issues a `try_cancel` to take over work from a not-yet-launched tile [wiki/hardware/clc.md:57-60]().

### The `try_cancel` Pattern

The hardware provides a `clusterlaunchcontrol.try_cancel` PTX instruction. In a persistent loop, a CTA attempts to "cancel" a pending tile to acquire its coordinates:

```text
TILE_LOOP:
    // Request cancellation of a not-yet-launched cluster.
    clusterlaunchcontrol.try_cancel(response_smem, mbarrier)
    wait(mbarrier)

    // Query the 16-byte response.
    has_work, tile_m, tile_n = clusterlaunchcontrol.query_cancel(response_smem)
    if (!has_work) return

    // ... compute tile ...
    goto TILE_LOOP
```
Sources: [wiki/techniques/persistent-kernels.md:71-83](), [wiki/hardware/clc.md:82-89]().

### Diagram: CLC Hardware Interaction Flow
This diagram maps the natural language "Request-Process-Exit" flow to specific PTX and Shared Memory entities used in the CLC protocol.

```mermaid
graph TD
    subgraph "CTA_Execution_Loop"
        [Start_Loop] --> [PTX_try_cancel]
        [PTX_try_cancel] --> [Wait_on_mbarrier]
        [Wait_on_mbarrier] --> [Query_Response_Smem]
        [Query_Response_Smem] -- "has_work == true" --> [Compute_Tile]
        [Compute_Tile] --> [Start_Loop]
        [Query_Response_Smem] -- "has_work == false" --> [CTA_Terminate]
    end

    subgraph "Hardware_CLC_Unit"
        [PTX_try_cancel] -. "Signal" .-> [Tile_Queue]
        [Tile_Queue] -. "Write_16B_Response" .-> [Shared_Memory_Buffer]
    end

    [Shared_Memory_Buffer] -- "Read_Coordinates" --> [Query_Response_Smem]
```
Sources: [wiki/techniques/persistent-kernels.md:71-83](), [sources/docs/cutlass-clc-documentation.md:71-77]().

---

## CUTLASS Abstractions

CUTLASS 4.5.0 provides high-level C++ classes to manage the CLC pipeline, primarily through the `PersistentTileSchedulerSm100` and `PipelineCLCFetchAsync` classes [sources/docs/cutlass-clc-documentation.md:93-104]().

### PersistentTileSchedulerSm100
This scheduler wraps the CLC hardware and manages the grid completion logic. It treats grid coordinates as `ClcID` identifiers, ensuring every tile is processed either via direct worker launch or a scheduler query [sources/docs/cutlass-clc-documentation.md:32-37]().

Key functions include:
*   `init()`: Programs the CLC with total tile count and the scheduling policy (e.g., `SwizzledRaster`) [wiki/techniques/persistent-kernels.md:125-137]().
*   `get_next_tile()`: Performs the `threadIdx.x == 0` query and broadcasts coordinates to the CTA [wiki/techniques/persistent-kernels.md:148-165]().
*   `try_cancel()`: Attempts to terminate the CTA when the CLC signals the queue is empty [wiki/techniques/persistent-kernels.md:168-178]().

### Pipeline Architecture
CLC operations are pipelined (typically with a depth of 3) to hide the latency of hardware queries [sources/docs/cutlass-clc-documentation.md:42-53]().

*   **Producer (Scheduler Warp)**: Warp 1 of the 0th CTA in a cluster issues queries via `advance_to_next_work()` [sources/docs/cutlass-clc-documentation.md:56-60]().
*   **Consumers (Computation Warps)**: MMA, TMA, and Epilogue warps consume the `ClcID` assignments via `get_current_work()` [sources/docs/cutlass-clc-documentation.md:62-67]().

### Diagram: CUTLASS CLC Class Relationships
This diagram bridges the software abstraction layer to the hardware execution roles.

```mermaid
classDiagram
    class PersistentTileSchedulerSm100 {
        +init(problem_tiles, clc_smem)
        +get_next_tile(clc_smem, shared_state)
        +try_cancel(clc_smem, shared_state)
    }
    class PipelineCLCFetchAsync {
        +advance_to_next_work()
        +get_current_work()
        -depth: int = 3
    }
    class SharedClcState {
        +tile_m: int
        +tile_n: int
        +valid: bool
    }
    
    PersistentTileSchedulerSm100 *-- PipelineCLCFetchAsync : "Manages async pipeline"
    PersistentTileSchedulerSm100 ..> SharedClcState : "Populates"
    PipelineCLCFetchAsync ..> "PTX: clusterlaunchcontrol" : "Issues"
```
Sources: [wiki/techniques/persistent-kernels.md:121-178](), [sources/docs/cutlass-clc-documentation.md:93-104]().

---

## Scheduling Policies

CLC supports multiple scheduling policies that determine the order of tile assignment, significantly impacting L2 cache locality [wiki/techniques/tile-scheduling.md:17-18]().

### Swizzled Raster
The `SwizzledRaster` policy groups nearby M and N tiles into blocks. This maximizes reuse of A rows and B columns in the 126 MB L2 cache of the B200 [wiki/techniques/tile-scheduling.md:43-45]().

*   **Logic**: Instead of a linear row-major traversal, it iterates in a column-major fashion within small groups (e.g., 4x4 or 8x8 blocks) [wiki/techniques/tile-scheduling.md:48-64]().
*   **Impact**: Analysis shows `SwizzledRaster` can reduce L2 misses by ~2x compared to linear raster for large GEMM problems [wiki/techniques/tile-scheduling.md:176-177]().

### Other Policies
*   **Linear Raster**: Simple row-major order; prone to L2 eviction for large B-matrices [wiki/techniques/tile-scheduling.md:21-41]().
*   **Stream-K**: Splits the K-dimension across CTAs for the last wave to ensure near 100% SM utilization even for small "tails" [wiki/techniques/tile-scheduling.md:132-134]().
*   **Grouped GEMM**: Specialized for MoE workloads where each group has different M dimensions but shared N/K [wiki/techniques/tile-scheduling.md:136-138]().

---

## Performance Impact

The use of CLC and persistent scheduling is a primary driver for Blackwell's efficiency in compute-bound kernels like GEMM and MoE.

| Implementation | Performance (TFLOPS) | % of Peak/cuBLAS |
| :--- | :--- | :--- |
| Static Grid (No Persistence) | 940 | 62% |
| **CLC Persistent Scheduling** | **1476** | **98%** |

Sources: [wiki/techniques/persistent-kernels.md:183-188]().

### Summary of Benefits
1.  **Reduced Launch Overhead**: A single kernel launch covers all tiles; no inter-kernel gaps [wiki/techniques/persistent-kernels.md:192]().
2.  **L2 Locality**: Hardware-enforced swizzling keeps data in the L2 cache longer [wiki/techniques/persistent-kernels.md:193]().
3.  **MoE/Grouped GEMM Efficiency**: CLC can chain multiple problem instances, which is critical for the "Gate-Up" dual GEMM patterns found in DeepSeek-V3 style MoE [wiki/kernels/fused-moe.md:113-116](), [wiki/techniques/persistent-kernels.md:198]().

Sources:
- [wiki/hardware/clc.md]()
- [wiki/techniques/persistent-kernels.md]()
- [wiki/techniques/tile-scheduling.md]()
- [sources/docs/cutlass-clc-documentation.md]()
- [wiki/kernels/nvfp4-gemm.md]()
- [wiki/kernels/fused-moe.md]()

---

# Page: TMA, mbarrier, PDL/GDC & Other SM100 Features

# TMA, mbarrier, PDL/GDC & Other SM100 Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sources/docs/nvidia-ptx-isa-sm100.md](sources/docs/nvidia-ptx-isa-sm100.md)
- [wiki/hardware/2sm-cooperative.md](wiki/hardware/2sm-cooperative.md)
- [wiki/hardware/nvfp4.md](wiki/hardware/nvfp4.md)
- [wiki/hardware/pdl-gdc.md](wiki/hardware/pdl-gdc.md)
- [wiki/hardware/tcgen05-mma.md](wiki/hardware/tcgen05-mma.md)
- [wiki/hardware/tma.md](wiki/hardware/tma.md)
- [wiki/hardware/tmem.md](wiki/hardware/tmem.md)
- [wiki/languages/cuda-cpp.md](wiki/languages/cuda-cpp.md)
- [wiki/languages/ptx-sm100.md](wiki/languages/ptx-sm100.md)
- [wiki/migration/register-to-tmem.md](wiki/migration/register-to-tmem.md)
- [wiki/migration/wgmma-to-tcgen05.md](wiki/migration/wgmma-to-tcgen05.md)

</details>



This page covers the auxiliary hardware features of the Blackwell (SM100) architecture that support the core `tcgen05.mma` instruction. These features include the Tensor Memory Accelerator (TMA) for asynchronous data movement, `mbarrier` for phase-tracked synchronization, Programmatic Dependent Launch (PDL) for overlapping kernels, and specialized cooperative and numerical modes.

## Tensor Memory Accelerator (TMA)

The Tensor Memory Accelerator (TMA) is a hardware unit that offloads multi-dimensional data movement between global memory and shared memory from the CUDA cores [wiki/hardware/tma.md:18-20](). While introduced in Hopper (SM90), Blackwell (SM100) introduces a mandatory requirement for **128-byte swizzling** for all inputs consumed by `tcgen05.mma` [wiki/hardware/tma.md:90-92]().

### 128-Byte Swizzling Requirement
If TMA loads data into shared memory without `CU_TENSOR_MAP_SWIZZLE_128B`, the `tcgen05.mma` instruction will produce incorrect results (silent data corruption) [wiki/hardware/tma.md:92-102]().

### TMA Data Flow
The following diagram illustrates the relationship between the host-side descriptor and the device-side asynchronous copy.

**TMA Execution Flow**
```mermaid
graph TD
    subgraph "Host Space"
        H1["cuTensorMapEncodeTiled"] --> H2["CUtensorMap (Descriptor)"]
    end

    subgraph "Device Space (SM100)"
        D1["mbarrier.arrive.expect_tx"] --> D2["cp.async.bulk.tensor.2d"]
        H2 -.-> D2
        D2 --> D3["TMA Hardware Engine"]
        D3 --> D4["Shared Memory (128B Swizzled)"]
        D4 --> D5["mbarrier (Signal Completion)"]
        D5 --> D6["tcgen05.mma (Consumer)"]
    end
```
Sources: [wiki/hardware/tma.md:41-87](), [wiki/hardware/tma.md:106-138](), [wiki/languages/ptx-sm100.md:76-86]()

## mbarrier Synchronization

`mbarrier` is the primary primitive for coordinating asynchronous TMA loads with compute warps. It uses a phase-tracking mechanism where a producer (TMA) arrives at the barrier and a consumer (MMA) waits for the phase to flip [wiki/hardware/tma.md:165-171]().

### Phase Tracking Implementation
In CUDA C++, `mbarrier` is managed via inline PTX. The consumer must loop on `mbarrier.try_wait.parity` until the expected phase is reached [wiki/languages/cuda-cpp:78-89]().

| PTX Instruction | Role | Description |
|---|---|---|
| `mbarrier.arrive.expect_tx` | Producer | Sets the number of bytes the TMA is expected to deliver [wiki/languages/cuda-cpp:68-76](). |
| `mbarrier.try_wait.parity` | Consumer | Checks if the TMA has completed the transfer for the current phase [wiki/languages/cuda-cpp:78-89](). |

Sources: [wiki/languages/cuda-cpp:65-90](), [wiki/languages/ptx-sm100.md:204-218]()

## 2-SM Cooperative MMA (cta_group::2)

Blackwell allows two SMs within a single Texture Processing Cluster (TPC) to cooperate on a single large MMA operation. This mode is triggered by the `cta_group::2` variant of the `tcgen05.mma` instruction [wiki/hardware/2sm-cooperative.md:13-16]().

*   **Tile Size**: Doubled in the M-dimension (e.g., m256 x n256 x k16 for BF16) [wiki/hardware/2sm-cooperative.md:15-16]().
*   **Resource Sharing**: Each SM contributes 128 rows from its own TMEM partition and its own Shared Memory A buffer [wiki/hardware/2sm-cooperative.md:19-27]().
*   **Performance**: Achieves approximately 86% of cuBLAS performance, a ~7.5% improvement over 1-SM mode [wiki/hardware/2sm-cooperative.md:45-47]().

Sources: [wiki/hardware/2sm-cooperative.md:1-53](), [wiki/hardware/tcgen05-mma.md:60-70]()

## Programmatic Dependent Launch (PDL/GDC)

Programmatic Dependent Launch (PDL), also known as Grid Dependency Control (GDC), enables the overlapping of dependent kernels. On SM100, this feature is **enabled by default** [wiki/hardware/pdl-gdc.md:11-16]().

*   **Mechanism**: A primary kernel signals it is entering its "tail" phase; the hardware then allows the secondary (dependent) kernel to begin execution on available SMs before the primary has fully exited [wiki/hardware/pdl-gdc.md:16-18]().
*   **Use Case**: Highly effective for MoE (Mixture of Experts) pipelines where dispatch, compute, and combine kernels are launched sequentially [wiki/hardware/pdl-gdc.md:35-39]().

Sources: [wiki/hardware/pdl-gdc.md:1-39]()

## NVFP4 & Block-Scaled Narrow Precision

SM100 introduces native support for 4-bit floating point (NVFP4/E2M1). To maintain accuracy at this precision, Blackwell utilizes **Block Scaling** [wiki/hardware/nvfp4.md:13-17]().

### Precision and Scaling Mapping

| Feature | NVFP4 (E2M1) | MXFP4 |
|---|---|---|
| **Scale Format** | E4M3 (Fractional) | UE8M0 (Power-of-2) |
| **Block Size** | 16 elements | 32 elements |
| **Throughput** | 4x vs Hopper FP8 | 4x vs Hopper FP8 |

Sources: [wiki/hardware/nvfp4.md:13-55](), [wiki/hardware/tcgen05-mma.md:40-47]()

### Sub-byte PTX Support
PTX 8.7+ provides specialized instructions for handling these narrow formats, including `cvt.rn.f16x2.e2m1x2` for unpacking and `mov.b32` for fast byte-level extraction [wiki/languages/ptx-sm100.md:45-53]().

**Sub-byte Data Extraction**
```mermaid
graph LR
    subgraph "Memory (GMEM/SMEM)"
        P["Packed 32-bit Word"]
    end

    subgraph "PTX Register Space"
        M["mov.b32 {b0, b1, b2, b3}"]
        C1["cvt.rn.f16x2.e2m1x2"]
        C2["cvt.rn.f16x2.e2m1x2"]
    end

    P --> M
    M -->|"Byte 0-1"| C1
    M -->|"Byte 2-3"| C2
    C1 --> R1["Reg: 2xFP16"]
    C2 --> R2["Reg: 2xFP16"]
```
Sources: [wiki/languages/ptx-sm100.md:47-53](), [sources/docs/nvidia-ptx-isa-sm100.md:141-158]()

---

# Page: Optimization Techniques

# Optimization Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wiki/hardware/clc.md](wiki/hardware/clc.md)
- [wiki/kernels/deepgemm.md](wiki/kernels/deepgemm.md)
- [wiki/kernels/flashmla.md](wiki/kernels/flashmla.md)
- [wiki/kernels/fused-moe.md](wiki/kernels/fused-moe.md)
- [wiki/kernels/gated-delta-net.md](wiki/kernels/gated-delta-net.md)
- [wiki/kernels/grouped-gemm.md](wiki/kernels/grouped-gemm.md)
- [wiki/kernels/nsa.md](wiki/kernels/nsa.md)
- [wiki/kernels/nvfp4-gemm.md](wiki/kernels/nvfp4-gemm.md)
- [wiki/techniques/double-buffering.md](wiki/techniques/double-buffering.md)
- [wiki/techniques/epilogue-fusion.md](wiki/techniques/epilogue-fusion.md)
- [wiki/techniques/fine-grained-quantization.md](wiki/techniques/fine-grained-quantization.md)
- [wiki/techniques/persistent-kernels.md](wiki/techniques/persistent-kernels.md)
- [wiki/techniques/pipeline-stages.md](wiki/techniques/pipeline-stages.md)
- [wiki/techniques/swizzling.md](wiki/techniques/swizzling.md)
- [wiki/techniques/tile-scheduling.md](wiki/techniques/tile-scheduling.md)
- [wiki/techniques/vectorized-loads.md](wiki/techniques/vectorized-loads.md)
- [wiki/techniques/warp-specialization.md](wiki/techniques/warp-specialization.md)

</details>



This page provides an overview of the 15 optimization techniques documented in KernelWiki, specifically tailored for the NVIDIA Blackwell (SM100) and Hopper (SM90) architectures. These techniques are categorized into compute-side optimizations (focusing on Tensor Core throughput and warp coordination) and memory-side optimizations (focusing on HBM bandwidth saturation and cache locality).

On Blackwell, the transition to a single-thread issuance model for Tensor Core operations (`tcgen05`) and the introduction of Tensor Memory (TMEM) fundamentally change how kernels are structured compared to Hopper's warpgroup-based model.

## Compute-Side Optimizations

Compute-side techniques focus on maximizing the utilization of the SM's execution units, particularly the Tensor Cores.

### Warp Specialization & Pipeline Stages
Warp specialization assigns distinct functional roles to warps within a CTA (e.g., TMA Producer, MMA Consumer, Epilogue). On Blackwell, the canonical GEMM kernel uses a 16-warp model where only one warp issues `tcgen05.mma` instructions, significantly reducing register pressure compared to Hopper [wiki/techniques/warp-specialization.md:32-44](). Software pipelining complements this by using circular SMEM buffers and `mbarrier` synchronization to overlap data movement with computation [wiki/techniques/pipeline-stages.md:15-17]().

For details, see [Warp Specialization & Pipeline Stages](#4.1).

### Persistent Kernels & Tile Scheduling
Persistent kernels launch a fixed number of CTAs (usually matching the SM count) that loop to process multiple tiles, reducing launch overhead and tail effects [wiki/techniques/persistent-kernels.md:26-28](). Blackwell introduces **Cluster Launch Control (CLC)**, a hardware unit that dynamically assigns tiles to persistent CTAs and supports policies like Swizzled Raster to maximize L2 cache hit rates [wiki/hardware/clc.md:15-24]().

For details, see [Persistent Kernels & Tile Scheduling](#4.2).

### Epilogue Fusion & Double-Buffering
Epilogue fusion merges post-MMA operations (scaling, bias, activation, quantization) into the main kernel to avoid global memory roundtrips [wiki/techniques/epilogue-fusion.md:30-32](). This is enhanced by **TMEM Double-Buffering**, where the MMA warp accumulates into one half of TMEM while epilogue warps drain the other half, enabling perfect overlap of computation and writeback [wiki/techniques/double-buffering.md:19-22]().

For details, see [Epilogue Fusion, Swizzling & Quantization Techniques](#4.3).

### Compute Optimization Mapping
The following diagram bridges the high-level compute strategies to the specific code entities and instructions used to implement them.

**Diagram: Compute Optimization Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        WS["Warp Specialization"]
        SP["Software Pipelining"]
        PK["Persistent Kernel"]
    end

    subgraph "Code Entity Space (SM100)"
        TMA_P["Warp 0: TMA Producer"]
        MMA_C["Warp 1: MMA Consumer"]
        EPI_W["Warps 2-15: Epilogue"]
        
        MBAR["mbarrier_wait_parity"]
        TC_MMA["tcgen05_mma"]
        TC_FENCE["tcgen05_fence_after_thread_sync"]
        
        CLC_Q["clusterlaunchcontrol.query_cancel"]
        CLC_C["clusterlaunchcontrol.try_cancel"]
    end

    WS --> TMA_P
    WS --> MMA_C
    WS --> EPI_W
    
    SP --> MBAR
    SP --> TC_FENCE
    
    PK --> CLC_Q
    PK --> CLC_C
    
    MMA_C --> TC_MMA
```
Sources: [wiki/techniques/warp-specialization.md:38-44](), [wiki/techniques/pipeline-stages.md:149-167](), [wiki/techniques/persistent-kernels.md:72-82]()

---

## Memory-Side Optimizations

Memory-side techniques focus on saturating the 8 TB/s HBM bandwidth of Blackwell and managing the hierarchy of on-chip memory (TMEM, SMEM, L1/L2).

### Vectorized Loads & Cache Policies
For memory-bound kernels like GEMV, wide vectorized loads (128-bit or 256-bit) are used to saturate the memory bus [wiki/techniques/vectorized-loads.md:19-21](). These are paired with PTX cache qualifiers (e.g., `L1::no_allocate` for streaming data and `L1::evict_last` for reused vectors) to prevent L1 cache pollution [wiki/techniques/vectorized-loads.md:100-102]().

### Register Budgeting
Reducing the per-thread register count using `-maxrregcount` or `__launch_bounds__` increases SM occupancy. Higher occupancy allows the hardware to hide global memory latency more effectively by having more resident warps available to schedule [wiki/techniques/vectorized-loads.md:157-159]().

### Linear Attention & Chunk Parallelism
Kernels like Gated Delta Net utilize chunk-based parallelism to convert sequential recurrences into parallelizable matrix operations [wiki/kernels/gated-delta-net.md:101-103](). This involves tiling the sequence dimension and propagating recurrent states across chunks using persistent SMEM or global memory [wiki/kernels/gated-delta-net.md:110-122]().

For details, see [Memory-Side Techniques (Vectorized Loads, Cache Policy, Register Budgeting)](#4.4).

### Memory Optimization Mapping
This diagram maps memory-side optimization concepts to the specific PTX and CUDA entities used in the codebase.

**Diagram: Memory Optimization Code Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        VBW["Maximize Bandwidth"]
        CP["Cache Management"]
        OCC["Increase Occupancy"]
    end

    subgraph "Code Entity Space"
        V4_U64["ld.global.v4.u64"]
        L1_NA["L1::no_allocate"]
        L1_EL["L1::evict_last"]
        MAXR["-maxrregcount=32"]
        LB["__launch_bounds__(512)"]
    end

    VBW --> V4_U64
    CP --> L1_NA
    CP --> L1_EL
    OCC --> MAXR
    OCC --> LB
```
Sources: [wiki/techniques/vectorized-loads.md:45-48](), [wiki/techniques/vectorized-loads.md:110-125](), [wiki/techniques/vectorized-loads.md:165-181]()

---

## Summary of Optimization Impact

The following table summarizes the performance gains reported across various KernelWiki case studies for these techniques.

| Technique | Kernel | Baseline | Optimized | Improvement |
| :--- | :--- | :--- | :--- | :--- |
| **CLC Persistence** | GEMM (SM100) | 940 TFLOPS | 1476 TFLOPS | 1.57x [wiki/techniques/persistent-kernels.md:186-188]() |
| **Vectorized Loads** | NVFP4 GEMV | 2000 us | 22.4 us | 89x [wiki/techniques/vectorized-loads.md:17-18]() |
| **Cache Policy** | NVFP4 GEMV | 39 us | 27 us | 1.44x [wiki/techniques/vectorized-loads.md:130-131]() |
| **Pipelining** | GEMM (SM100) | 695 TFLOPS | 940 TFLOPS | 1.35x [wiki/techniques/pipeline-stages.md:24-25]() |
| **Warp Spec.** | FlashMLA | 660 TFLOPS (SM90) | 1460 TFLOPS (SM100) | 2.2x [wiki/kernels/flashmla.md:48-49]() |

---

## Child Pages

- [Warp Specialization & Pipeline Stages](#4.1)
- [Persistent Kernels & Tile Scheduling](#4.2)
- [Epilogue Fusion, Swizzling & Quantization Techniques](#4.3)
- [Memory-Side Techniques (Vectorized Loads, Cache Policy, Register Budgeting)](#4.4)

Sources: [wiki/techniques/warp-specialization.md:1-28](), [wiki/techniques/persistent-kernels.md:1-24](), [wiki/techniques/pipeline-stages.md:1-13](), [wiki/techniques/double-buffering.md:1-13](), [wiki/techniques/tile-scheduling.md:1-13](), [wiki/techniques/vectorized-loads.md:1-13](), [wiki/techniques/epilogue-fusion.md:1-28](), [wiki/kernels/gated-delta-net.md:1-40](), [wiki/kernels/flashmla.md:1-51]()

---

# Page: Warp Specialization & Pipeline Stages

# Warp Specialization & Pipeline Stages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wiki/hardware/tcgen05-mma.md](wiki/hardware/tcgen05-mma.md)
- [wiki/hardware/tmem.md](wiki/hardware/tmem.md)
- [wiki/languages/cuda-cpp.md](wiki/languages/cuda-cpp.md)
- [wiki/languages/ptx-sm100.md](wiki/languages/ptx-sm100.md)
- [wiki/migration/register-to-tmem.md](wiki/migration/register-to-tmem.md)
- [wiki/migration/wgmma-to-tcgen05.md](wiki/migration/wgmma-to-tcgen05.md)
- [wiki/techniques/pipeline-stages.md](wiki/techniques/pipeline-stages.md)
- [wiki/techniques/vectorized-loads.md](wiki/techniques/vectorized-loads.md)
- [wiki/techniques/warp-specialization.md](wiki/techniques/warp-specialization.md)

</details>



Warp specialization and software pipelining are the core optimization techniques for achieving high throughput on NVIDIA Blackwell (SM100) GPUs. These techniques decouple data movement from computation, allowing the hardware to overlap global memory latency with Tensor Core execution. On Blackwell, this is implemented using a 16-warp CTA model where roles are explicitly assigned to different warps to manage the asynchronous `tcgen05.mma` and TMA (Tensor Memory Accelerator) pipelines.

## Warp Specialization on Blackwell

Warp specialization assigns distinct functional roles to warps within a CTA. Unlike Hopper (SM90), where a 4-warp warpgroup collectively issues `wgmma`, Blackwell's `tcgen05.mma` is a single-thread issuance instruction [wiki/hardware/tcgen05-mma.md:71-75](). This architectural shift allows a single warp to manage the entire MMA pipeline, freeing other warps for data loading and complex epilogue processing [wiki/techniques/warp-specialization.md:32-34]().

### The 16-Warp CTA Model
The canonical Blackwell GEMM kernel utilizes 16 warps (512 threads) per CTA [wiki/techniques/warp-specialization.md:36-42]():

| Warp ID | Role | Responsibility |
|---------|------|----------------|
| **Warp 0** | **TMA Producer** | Issues `cp.async.bulk.tensor` loads; manages `mbarrier` expected TX bytes [wiki/techniques/warp-specialization.md:102-104](). |
| **Warp 1** | **MMA Consumer** | Issues `tcgen05.mma` (UMMA) instructions from a single thread (usually lane 0) [wiki/techniques/warp-specialization.md:129-131](). |
| **Warps 2-15** | **Epilogue** | 14 warps dedicated to reading results from TMEM, applying activations/scaling, and writing to GMEM [wiki/techniques/warp-specialization.md:158-160](). |

### Role Assignment and Dispatch
The kernel entry point dispatches roles based on the `warp_id` derived from `threadIdx.x` [wiki/languages/cuda-cpp.md:95-109]():

```cuda
int warp_id = threadIdx.x / 32;
if (warp_id == 0) {
    tma_producer_loop(...); 
} else if (warp_id == 1) {
    mma_consumer_loop(...);
} else {
    epilogue_loop(...);
}
```

**Sources:** [wiki/techniques/warp-specialization.md:30-55](), [wiki/languages/cuda-cpp.md:95-110]()

## Software Pipelining with Circular Buffers

Software pipelining hides global memory latency by maintaining multiple in-flight tiles in Shared Memory (SMEM). A circular buffer allows the TMA producer to fetch data for future iterations while the MMA consumer processes the current iteration [wiki/techniques/pipeline-stages.md:15-18]().

### Pipeline Progression Impact
Pipelining is critical for Blackwell performance. As demonstrated in the `tcgen05-tutorial`, moving from a synchronous model to a pipelined, warp-specialized model nearly doubles performance [wiki/techniques/pipeline-stages.md:21-27]():

*   **No Pipelining:** 695 TFLOPS (46% peak)
*   **3-Stage Pipeline:** 940 TFLOPS (62% peak)
*   **Warp Specialization + Pipelining:** 1476 TFLOPS (98% peak)

### Stage Selection
Blackwell provides 228 KB of SMEM per SM. For standard BF16 GEMM tiles (e.g., 128x256), a **3-stage pipeline** is typically optimal, consuming ~144 KB of SMEM [wiki/techniques/pipeline-stages.md:130-143]().

### Implementation Diagram: Producer-Consumer Flow
The following diagram illustrates the interaction between the TMA hardware, the Producer Warp, and the MMA Consumer Warp using `mbarrier` for synchronization.

**Blackwell Pipeline Synchronization Flow**
```mermaid
sequenceDiagram
    participant G as Global Memory
    participant P as Producer (Warp 0)
    participant T as TMA Hardware
    participant S as Shared Memory (SMEM)
    participant C as Consumer (Warp 1)
    participant M as TMEM (Accumulator)

    Note over P, C: Stage N Initialization
    P->>P: mbarrier_arrive_expect_tx(mbar_data_ready[N], bytes)
    P->>T: cp.async.bulk.tensor(smem_addr[N])
    Note right of P: Producer moves to Stage N+1
    
    T->>G: Fetch Data
    G-->>T: Data Payload
    T->>S: Write to SMEM
    T->>P: Signal mbarrier_data_ready[N] (Hardware-auto)
    
    C->>C: mbarrier_wait(mbar_data_ready[N])
    C->>C: tcgen05.fence::after_thread_sync
    C->>M: tcgen05.mma (reads SMEM Stage N)
    C->>P: mbarrier_arrive(mbar_buffer_free[N])
    Note left of C: Consumer moves to Stage N+1
```
**Sources:** [wiki/techniques/pipeline-stages.md:35-55](), [wiki/techniques/warp-specialization.md:102-151](), [wiki/hardware/tcgen05-mma.md:162-176]()

## Synchronization Primitives

Blackwell relies on `mbarrier` objects and `tcgen05.fence` instructions to coordinate the asynchronous pipeline.

### mbarrier Phase Tracking
Because barriers are reused in a circular buffer, they use **phase tracking** (parity). The `mbarrier.try_wait.parity` instruction checks if the barrier has been signaled for the current phase (0 or 1). On every cycle through the circular buffer, the expected parity is flipped [wiki/techniques/warp-specialization.md:76-83](), [wiki/techniques/pipeline-stages.md:149-162]().

### Critical Fences
The hardware does not implicitly synchronize MMA operations with other memory spaces. Two specific fences are mandatory [wiki/hardware/tcgen05-mma.md:162-186]():
1.  **`tcgen05.fence::after_thread_sync`**: Inserted by the Consumer after waiting for the TMA `mbarrier` but before issuing `tcgen05.mma` to ensure SMEM data visibility [wiki/hardware/tcgen05-mma.md:185]().
2.  **`tcgen05.fence::before_thread_sync`**: Inserted before the epilogue warps read results from TMEM to ensure all asynchronous MMA operations have committed to TMEM [wiki/hardware/tcgen05-mma.md:171-175]().

**Sources:** [wiki/hardware/tcgen05-mma.md:162-186](), [wiki/languages/cuda-cpp.md:65-90]()

## Code Entity Mapping

The following diagram bridges the high-level pipeline concepts to the specific PTX instructions and CUDA C++ patterns used in the Blackwell implementation.

**Blackwell Kernel Entity Mapping**
```mermaid
graph TD
    subgraph "Warp Roles"
        W0["Warp 0: Producer"]
        W1["Warp 1: Consumer"]
        W2["Warps 2-15: Epilogue"]
    end

    subgraph "PTX Instructions"
        TMA["cp.async.bulk.tensor"]
        MMA["tcgen05.mma"]
        ALLOC["tcgen05.alloc"]
        FENCE["tcgen05.fence"]
        LD_TMEM["tcgen05.ld"]
    end

    subgraph "Sync Entities"
        MB_READY["mbar_data_ready"]
        MB_FREE["mbar_buffer_free"]
        MB_ACC["mbar_acc_complete"]
    end

    W0 --> TMA
    W0 --> MB_READY
    
    W1 --> MMA
    W1 --> FENCE
    W1 --> MB_FREE
    W1 --> MB_ACC
    
    W2 --> MB_ACC
    W2 --> LD_TMEM

    TMA -.->|"signals"| MB_READY
    MB_READY -.->|"unblocks"| W1
    MB_FREE -.->|"unblocks"| W0
    MB_ACC -.->|"unblocks"| W2
```

### Key Implementation Details

| Concept | Code Entity / Instruction | File Reference |
|---------|---------------------------|----------------|
| **TMEM Allocation** | `tcgen05.alloc.cta_group::1` | [wiki/hardware/tmem.md:71-85]() |
| **MMA Issuance** | `tcgen05.mma.cta_group::1.kind::f16` | [wiki/hardware/tcgen05-mma.md:135-141]() |
| **TMA Issuance** | `cp.async.bulk.tensor.2d` | [wiki/languages/ptx-sm100:80-81]() |
| **Wait for TMA** | `mbarrier.try_wait.parity` | [wiki/languages/cuda-cpp.md:78-88]() |
| **Visibility Fence** | `tcgen05.fence::after_thread_sync` | [wiki/techniques/warp-specialization.md:139]() |
| **TMEM Deallocation**| `tcgen05.dealloc.cta_group::1` | [wiki/hardware/tmem.md:101-108]() |

**Sources:** [wiki/hardware/tmem.md:71-112](), [wiki/hardware/tcgen05-mma.md:135-141](), [wiki/techniques/warp-specialization.md:129-156](), [wiki/languages/ptx-sm100:17-43]()

---

# Page: Persistent Kernels & Tile Scheduling

# Persistent Kernels & Tile Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wiki/hardware/clc.md](wiki/hardware/clc.md)
- [wiki/kernels/deepgemm.md](wiki/kernels/deepgemm.md)
- [wiki/kernels/flashmla.md](wiki/kernels/flashmla.md)
- [wiki/kernels/fused-moe.md](wiki/kernels/fused-moe.md)
- [wiki/kernels/gated-delta-net.md](wiki/kernels/gated-delta-net.md)
- [wiki/kernels/grouped-gemm.md](wiki/kernels/grouped-gemm.md)
- [wiki/kernels/nsa.md](wiki/kernels/nsa.md)
- [wiki/kernels/nvfp4-gemm.md](wiki/kernels/nvfp4-gemm.md)
- [wiki/techniques/double-buffering.md](wiki/techniques/double-buffering.md)
- [wiki/techniques/epilogue-fusion.md](wiki/techniques/epilogue-fusion.md)
- [wiki/techniques/fine-grained-quantization.md](wiki/techniques/fine-grained-quantization.md)
- [wiki/techniques/persistent-kernels.md](wiki/techniques/persistent-kernels.md)
- [wiki/techniques/swizzling.md](wiki/techniques/swizzling.md)
- [wiki/techniques/tile-scheduling.md](wiki/techniques/tile-scheduling.md)

</details>



Persistent kernels and hardware-assisted tile scheduling represent a paradigm shift in how work is distributed across SMs on Blackwell (SM100). Unlike traditional kernels where the CUDA runtime assigns tiles to CTAs at launch, persistent kernels launch a fixed number of CTAs that remain active, dynamically requesting new work until the problem is complete.

## 1. Persistent Kernel Pattern

In a persistent kernel, the grid size is typically set to the number of SMs on the GPU. Each CTA runs a `while(true)` loop, processing multiple output tiles. This pattern reduces launch overhead and eliminates the "tail effect" where the final wave of a large grid has low occupancy.

### 1.1 CLC-Based Work Dispatch (Blackwell)

On Blackwell, the **Cluster Launch Control (CLC)** hardware unit provides a native mechanism for persistent work dispatch. CTAs use the `clusterlaunchcontrol.try_cancel` PTX instruction to query the hardware queue for the next available tile coordinate.

**CLC Persistent Loop Implementation**
```cuda
// Persistent kernel with CLC tile scheduling (Blackwell SM100)
__global__ void persistent_gemm_clc(const __grid_constant__ GemmParams params) {
    // CLC-managed persistent loop: each CTA processes multiple tiles
    while (true) {
        TileCoord tile;
        // Query CLC for next tile assignment
        bool has_work = clc_try_get_tile(&tile);

        if (!has_work) {
            // clc_try_cancel atomically checks if all tiles are done
            if (clc_try_cancel()) {
                return;  // CTA terminates
            }
            continue;  // Race condition: another CTA may have generated work
        }

        // Standard GEMM tile computation
        compute_gemm_tile(params, tile.m, tile.n);
    }
}
```

**CLC vs. Hopper Static Stride**
On Hopper (SM90), persistence is managed in software using a static stride (e.g., `tile_idx += gridDim.x`). CLC replaces this with hardware-level dynamic balancing.

| Aspect | Hopper Static Stride | Blackwell CLC |
|--------|---------------------|---------------|
| **Scheduling** | Software loop with fixed stride | Hardware CLC unit assigns tiles |
| **Load Balancing** | Fixed; uneven if tile costs vary | Dynamic; CLC rebalances automatically |
| **Tail Effect** | Last wave may have partial occupancy | CLC minimizes by giving fast CTAs more work |
| **L2 Locality** | Depends on stride pattern | CLC can apply swizzled raster |

Sources: `[wiki/techniques/persistent-kernels.md:26-64]()`, `[wiki/techniques/persistent-kernels.md:85-114]()`, `[wiki/hardware/clc.md:15-53]()`

---

## 2. Tile Scheduling Strategies

The order in which tiles are processed significantly impacts L2 cache hit rates and memory bandwidth utilization.

### 2.1 Swizzled Raster

Swizzled Raster groups nearby M and N tiles into blocks (e.g., 4x4 or 8x8). This ensures that multiple CTAs share the same rows of Matrix A and columns of Matrix B in the L2 cache simultaneously.

**Swizzle Logic for L2 Locality**
```cuda
// Swizzled raster: group tiles into blocks that share A and B data
__device__ void swizzled_raster(int tile_idx, int tiles_m, int tiles_n,
                                 int swizzle_size, int& tile_m, int& tile_n) {
    int group_cols = min(swizzle_size, tiles_n);
    int tiles_per_group = tiles_m * group_cols;
    int group_idx = tile_idx / tiles_per_group;
    int within_group = tile_idx % tiles_per_group;

    tile_m = within_group / group_cols;
    tile_n = group_idx * group_cols + within_group % group_cols;
}
```
On Blackwell, CLC supports `ClcPolicy::SwizzledRaster` natively, improving performance by up to 2.7x compared to naive unswizzled layouts.

### 2.2 Stream-K Scheduling

For kernels where the "tail" (remaining tiles) is a significant portion of the work, Stream-K splits the K-dimension of the final tiles across multiple SMs. This ensures near 100% utilization even when the number of tiles is not a multiple of the SM count.

Sources: `[wiki/techniques/tile-scheduling.md:15-75]()`, `[wiki/techniques/tile-scheduling.md:121-151]()`, `[wiki/techniques/swizzling.md:25-31]()`

---

## 3. Accumulator Double-Buffering (TMEM)

Blackwell introduces **Tensor Memory (TMEM)** as the primary location for MMA accumulators. With 512 columns available per SM, kernels can double-buffer the accumulator (using 256 columns for the "active" MMA and 256 for the "draining" epilogue).

### 3.1 MMA and Epilogue Overlap

By ping-ponging between two TMEM regions, the epilogue warps (Warps 2-15) can perform scaling, activation, and global memory writes for Tile $N$ while the MMA warp (Warp 1) accumulates Tile $N+1$.

**TMEM Pipeline Diagram**

```mermaid
graph TD
    subgraph "TMEM Columns [0-255] (Buffer A)"
        A_Active["Active Accumulation (Tile N+1)"]
        A_Drain["Drain to Global (Tile N)"]
    end
    subgraph "TMEM Columns [256-511] (Buffer B)"
        B_Active["Active Accumulation (Tile N)"]
        B_Drain["Drain to Global (Tile N+1)"]
    end

    W1["Warp 1 (MMA)"] -- "Writes to" --> B_Active
    W2_15["Warps 2-15 (Epilogue)"] -- "Reads from" --> A_Drain
    
    style A_Active stroke-dasharray: 5 5
    style B_Drain stroke-dasharray: 5 5
```

**Implementation in Code**
Persistent kernels use `mbarrier` to synchronize these stages. The MMA warp waits on `mbar_acc_drained[buf]` before starting a new tile, and the epilogue warps wait on `mbar_acc_ready[buf]` before reading.

Sources: `[wiki/techniques/double-buffering.md:19-39]()`, `[wiki/techniques/double-buffering.md:60-118]()`, `[wiki/techniques/epilogue-fusion.md:78-154]()`

---

## 4. Entity Mapping: Scheduler Abstractions

The following diagram maps the high-level scheduling concepts to specific entities in the **CUTLASS 4.5** and **PTX** codebases.

**Scheduling Architecture Mapping**

```mermaid
graph LR
    subgraph "Hardware (PTX)"
        PTX_TRY["clusterlaunchcontrol.try_cancel"]
        PTX_QUERY["clusterlaunchcontrol.query_cancel"]
    end

    subgraph "CUTLASS Abstractions"
        SCHED["PersistentTileSchedulerSm100"]
        STREAMK["StreamKSchedulerSm100"]
        GROUPED["GroupedTileSchedulerSm100"]
    end

    subgraph "Logic & Policies"
        RASTER["SwizzledRaster"]
        K_SPLIT["K-dimension splitting"]
        MOE["Expert-based offsets"]
    end

    SCHED -- "wraps" --> PTX_TRY
    SCHED -- "implements" --> RASTER
    STREAMK -- "implements" --> K_SPLIT
    GROUPED -- "uses" --> MOE
```

Sources: `[wiki/hardware/clc.md:57-61]()`, `[wiki/techniques/persistent-kernels.md:115-179]()`, `[wiki/techniques/tile-scheduling.md:121-151]()`, `[wiki/kernels/deepgemm.md:142-162]()`

---

## 5. Performance Diagnostics

| Symptom | Cause | Solution |
|---------|-------|----------|
| **Low SM Utilization** | Tail effect or small grid | Switch to `PersistentTileSchedulerSm100` with CLC. |
| **High L2 Traffic** | Naive linear raster | Apply `SwizzledRaster` to group tiles. |
| **MMA Stalls** | Epilogue blocking MMA | Implement TMEM double-buffering for overlap. |
| **Bank Conflicts** | Missing 128B swizzle | Use `CU_TENSOR_MAP_SWIZZLE_128B` in TMA descriptors. |

Sources: `[wiki/techniques/persistent-kernels.md:183-194]()`, `[wiki/techniques/tile-scheduling.md:153-177]()`, `[wiki/techniques/swizzling.md:17-31]()`

---

# Page: Epilogue Fusion, Swizzling & Quantization Techniques

# Epilogue Fusion, Swizzling & Quantization Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artifacts/kernels/deepgemm/full/PROVENANCE.yaml](artifacts/kernels/deepgemm/full/PROVENANCE.yaml)
- [artifacts/kernels/deepgemm/full/sm100_fp8_gemm_1d1d.cuh](artifacts/kernels/deepgemm/full/sm100_fp8_gemm_1d1d.cuh)
- [artifacts/kernels/deepgemm/full/sm90_fp8_gemm_1d1d.cuh](artifacts/kernels/deepgemm/full/sm90_fp8_gemm_1d1d.cuh)
- [artifacts/kernels/epilogue-fusion/full/nvfp4_scaled_mm_kernels.cu](artifacts/kernels/epilogue-fusion/full/nvfp4_scaled_mm_kernels.cu)
- [artifacts/kernels/epilogue-fusion/variants/01-double-buffered-tmem-epilogue-skeleton.cu](artifacts/kernels/epilogue-fusion/variants/01-double-buffered-tmem-epilogue-skeleton.cu)
- [artifacts/kernels/epilogue-fusion/variants/PROVENANCE.yaml](artifacts/kernels/epilogue-fusion/variants/PROVENANCE.yaml)
- [artifacts/kernels/flashmla/full/77_blackwell_mla_fwd.cu](artifacts/kernels/flashmla/full/77_blackwell_mla_fwd.cu)
- [wiki/kernels/deepgemm.md](wiki/kernels/deepgemm.md)
- [wiki/kernels/flashmla.md](wiki/kernels/flashmla.md)
- [wiki/kernels/gated-delta-net.md](wiki/kernels/gated-delta-net.md)
- [wiki/kernels/grouped-gemm.md](wiki/kernels/grouped-gemm.md)
- [wiki/kernels/nsa.md](wiki/kernels/nsa.md)
- [wiki/techniques/double-buffering.md](wiki/techniques/double-buffering.md)
- [wiki/techniques/epilogue-fusion.md](wiki/techniques/epilogue-fusion.md)
- [wiki/techniques/fine-grained-quantization.md](wiki/techniques/fine-grained-quantization.md)
- [wiki/techniques/pipeline-stages.md](wiki/techniques/pipeline-stages.md)
- [wiki/techniques/swizzling.md](wiki/techniques/swizzling.md)
- [wiki/techniques/vectorized-loads.md](wiki/techniques/vectorized-loads.md)
- [wiki/techniques/warp-specialization.md](wiki/techniques/warp-specialization.md)

</details>



This section covers critical optimization techniques for the Blackwell (SM100) architecture that bridge the gap between raw Tensor Core throughput and end-to-end kernel performance. It details the fusion of post-MMA operations into specialized epilogue warps, the mandatory 128-byte shared memory swizzling required by the `tcgen05` instruction, and the implementation of fine-grained quantization schemes (FP8/FP4) using both software-managed promotion and native hardware block scaling.

## 1. Epilogue Fusion (EVT Pattern)

Epilogue fusion on Blackwell leverages the decoupled nature of Tensor Memory (TMEM). Unlike Hopper, where accumulators reside in registers, Blackwell stores MMA results in TMEM, allowing a dedicated group of warps (typically warps 2-15) to perform post-processing while the MMA warp (warp 1) begins the next tile [wiki/techniques/warp-specialization.md:36-42]().

### TMEM-to-Register Data Flow
Epilogue warps partition the TMEM output tile and stream data into registers to apply element-wise operations [wiki/techniques/epilogue-fusion.md:34-36](). This enables the fusion of:
*   **Scaling & Bias**: Applying learned multipliers and additive bias [wiki/techniques/epilogue-fusion.md:62-66]().
*   **Activations**: ReLU, GeLU, or SiLU applied directly in registers [wiki/techniques/epilogue-fusion.md:67-68]().
*   **Quantization**: Converting FP32 accumulators back to FP8 or INT8 for the next layer [wiki/techniques/epilogue-fusion.md:3-9]().

### Overlap via TMEM Double-Buffering
To prevent the epilogue from stalling the MMA pipeline, TMEM is split into two halves (e.g., 256 columns each). The MMA warp "ping-pongs" between these buffers, allowing the epilogue warps to drain Buffer A while the MMA warp fills Buffer B [wiki/techniques/double-buffering.md:19-32]().

| Feature | Implementation Entity | Role |
| :--- | :--- | :--- |
| **Accumulator** | `TMEM` | Central 256KB storage for MMA results [wiki/techniques/epilogue-fusion.md:32-34]() |
| **MMA Warp** | `warp 1` | Issues `tcgen05.mma` to TMEM [wiki/techniques/warp-specialization.md:41-41]() |
| **Epilogue Warps** | `warps 2-15` | Read TMEM, apply fusion, store to GMEM [wiki/techniques/warp-specialization.md:42-42]() |
| **Sync Primitive** | `mbarrier` | Handshake between MMA done and Epilogue drain [wiki/techniques/epilogue-fusion.md:102-103]() |

**Sources**: [wiki/techniques/epilogue-fusion.md:30-155](), [wiki/techniques/warp-specialization.md:30-55](), [wiki/techniques/double-buffering.md:15-118]()

---

## 2. 128-Byte Shared Memory Swizzling

Shared memory swizzling is a hardware-mandated layout transformation on Blackwell. The `tcgen05.mma` instruction requires its SMEM operands to be swizzled in a 128-byte XOR pattern; using unswizzled data results in incorrect computation and severe bank conflicts [wiki/techniques/swizzling.md:15-23]().

### Performance Impact
In the `tcgen05-tutorial` benchmark, applying 128-byte swizzling improved throughput from 255 TFLOPS (17% of peak) to 695 TFLOPS (46% of peak), a 2.7x gain by eliminating 32-way bank conflicts [wiki/techniques/swizzling.md:25-31]().

### Implementation Logic
The swizzle function XORs bits [4:6] of the byte offset with the row index, ensuring that threads in a warp accessing the same column across different rows land in different physical banks [wiki/techniques/swizzling.md:33-54]().

```mermaid
graph TD
    subgraph "Logical Matrix (Row-Major)"
        L_R0["Row 0: Bank 0..31"]
        L_R1["Row 1: Bank 0..31"]
        L_R2["Row 2: Bank 0..31"]
    end

    subgraph "Physical SMEM (128B Swizzled)"
        P_R0["Row 0: Bank 0..31"]
        P_R1["Row 1: Bank 1..31,0 (Rotated)"]
        P_R2["Row 2: Bank 2..31,0,1 (Rotated)"]
    end

    L_R0 -->|"byte_offset ^ ((0 & 0x7) << 4)"| P_R0
    L_R1 -->|"byte_offset ^ ((1 & 0x7) << 4)"| P_R1
    L_R2 -->|"byte_offset ^ ((2 & 0x7) << 4)"| P_R2

    style L_R0 stroke-dasharray: 5 5
    style L_R1 stroke-dasharray: 5 5
    style L_R2 stroke-dasharray: 5 5
```

**Sources**: [wiki/techniques/swizzling.md:15-72](), [wiki/techniques/swizzling.md:111-139]()

---

## 3. Fine-Grained Quantization (FP8/FP4)

Fine-grained quantization prevents outlier values from degrading the precision of low-bitwidth tensors by applying scaling factors at a sub-tensor granularity [wiki/techniques/fine-grained-quantization.md:15-18]().

### Scaling Granularities
*   **Tile-wise (1x128)**: Used for activations. Each row of 128 elements receives a unique FP32 scale factor [wiki/techniques/fine-grained-quantization.md:38-45]().
*   **Block-wise (128x128)**: Used for weights. Each 128x128 block has a unique scale [wiki/techniques/fine-grained-quantization.md:28-37]().

### CUDA-Core Promotion (Nc=128)
On Hopper (SM90), Tensor Core accumulators have limited precision (~FP22). The `DeepGEMM` pattern maintains accuracy by promoting partial sums to a true FP32 accumulator on CUDA cores every `Nc=128` K-elements (4 `wgmma` instructions) [wiki/kernels/deepgemm.md:70-97](), [wiki/techniques/fine-grained-quantization.md:92-147]().

### Native Blackwell Block Scaling
Blackwell's `tcgen05.mma` natively supports block scaling using the **UE8M0** format (unsigned 8-bit exponent). The hardware reads scales from SMEM and applies them during the MMA operation, eliminating the need for software promotion [wiki/kernels/deepgemm.md:100-119](), [wiki/techniques/fine-grained-quantization.md:148-172]().

**Sources**: [wiki/techniques/fine-grained-quantization.md:15-172](), [wiki/kernels/deepgemm.md:43-120]()

---

## 4. Software-Emulated Softmax (FlashAttention)

For FlashAttention on Blackwell, the softmax operation is emulated using software routines that operate on TMEM data.

### Data Flow for FlashMLA/FlashAttention
1.  **Q @ K^T**: MMA warp computes scores into TMEM [wiki/kernels/flashmla.md:180-182]().
2.  **Software Exp**: Specialized warps read TMEM, compute `exp(x - max)`, and write back to TMEM or SMEM [wiki/kernels/flashmla.md:183-183]().
3.  **P @ V**: A second MMA pass consumes the softmax results to produce the final attention output [wiki/kernels/flashmla.md:184-184]().

In `FlashMLA` dense prefill on B200, this technique achieves **1460 TFLOPS** by keeping the large $S$ matrix (scores) in TMEM rather than spilling to registers or GMEM [wiki/kernels/flashmla.md:174-189]().

**Sources**: [wiki/kernels/flashmla.md:53-202](), [wiki/kernels/nsa.md:24-180]()

---

## 5. Architectural Mapping: Techniques to Code

The following diagram maps high-level optimization concepts to the specific CUTLASS and PTX entities used to implement them on Blackwell.

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        EF["Epilogue Fusion"]
        SW["128B Swizzling"]
        FGQ["Fine-Grained Quantization"]
    end

    subgraph "Code Entity Space (CUTLASS / PTX)"
        EVT["cutlass::epilogue::fusion::Sm100EVT"]
        TMA_SW["CU_TENSOR_MAP_SWIZZLE_128B"]
        UE8M0["tcgen05.mma.kind::f8f6f4 (UE8M0)"]
        TMEM_LD["tcgen05.ld.shared.b32"]
    end

    EF --> EVT
    EF --> TMEM_LD
    SW --> TMA_SW
    FGQ --> UE8M0
    
    EVT -.->|"Manages"| TMEM_LD
    TMA_SW -.->|"Required by"| UE8M0
```

**Sources**: [wiki/techniques/epilogue-fusion.md:157-189](), [wiki/techniques/swizzling.md:73-100](), [wiki/techniques/fine-grained-quantization.md:174-180]()

---

# Page: Memory-Side Techniques (Vectorized Loads, Cache Policy, Register Budgeting)

# Memory-Side Techniques (Vectorized Loads, Cache Policy, Register Budgeting)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sources/prs/sglang/PR-5626.md](sources/prs/sglang/PR-5626.md)
- [wiki/patterns/compute-bound.md](wiki/patterns/compute-bound.md)
- [wiki/patterns/low-sm-utilization.md](wiki/patterns/low-sm-utilization.md)
- [wiki/patterns/memory-bound.md](wiki/patterns/memory-bound.md)
- [wiki/patterns/register-pressure.md](wiki/patterns/register-pressure.md)
- [wiki/patterns/tail-effect.md](wiki/patterns/tail-effect.md)
- [wiki/techniques/pipeline-stages.md](wiki/techniques/pipeline-stages.md)
- [wiki/techniques/vectorized-loads.md](wiki/techniques/vectorized-loads.md)
- [wiki/techniques/warp-specialization.md](wiki/techniques/warp-specialization.md)

</details>



## Purpose and Scope
This page covers optimization techniques for memory-bound kernels on Blackwell (SM100) and Hopper (SM90) architectures. For kernels with low arithmetic intensity (e.g., GEMV, small-batch decode, or linear attention), performance is dictated by global memory throughput and effective cache utilization rather than peak TFLOPS. Key techniques include saturating the 8 TB/s HBM bandwidth of the B200 via 256-bit vectorized loads, applying fine-grained L1 cache policies via PTX qualifiers, and tuning occupancy through register budgeting.

## Wide Vectorized Loads
Standard 32-bit loads often fail to saturate the memory bus, leading to instruction overhead bottlenecks. Blackwell's high bandwidth makes wide vectorized loads (128-bit and 256-bit) essential for reaching the "speed-of-light" performance in memory-bound scenarios [wiki/techniques/vectorized-loads.md:17-21]().

### 256-bit Loads (ld.global.v4.u64)
A 256-bit load fetches 32 bytes per thread in a single instruction. This is particularly impactful for narrow-precision formats like NVFP4, where a single 256-bit load retrieves 64 FP4 elements [wiki/techniques/vectorized-loads.md:50-51]().

```cuda
// 256-bit load: 32 bytes per thread per instruction
// Requires v4.u64 (4 x 64-bit)
uint64_t v256[4];
asm volatile("ld.global.v4.u64 {%0,%1,%2,%3}, [%4];"
    : "=l"(v256[0]), "=l"(v256[1]), "=l"(v256[2]), "=l"(v256[3])
    : "l"(ptr));
```
[wiki/techniques/vectorized-loads.md:42-48]()

To avoid bitwise shift-and-mask overhead after loading, PTX byte manipulation (`mov.b32`) can be used to extract individual bytes from the 64-bit registers for decoding [wiki/techniques/vectorized-loads.md:69-78]().

**Sources:** [wiki/techniques/vectorized-loads.md:17-98](), [wiki/patterns/memory-bound.md:1-51]()

## L1 Cache Policy Differentiation
Different data streams within a kernel often exhibit distinct reuse patterns. Blackwell supports PTX qualifiers that allow developers to differentiate cache behavior per load instruction, preventing "streaming" data from evicting "hot" reused data from the L1 cache [wiki/techniques/vectorized-loads.md:100-103]().

### Cache Qualifiers
| PTX Qualifier | Behavior | Use Case |
| :--- | :--- | :--- |
| `L1::no_allocate` | Bypasses L1; data is still cached in L2. | Streaming data (e.g., Matrix A in GEMV) read once. |
| `L1::evict_last` | Prioritizes keeping data in L1. | Reused data (e.g., Vector B in GEMV) accessed by all rows. |
| `L1::evict_first` | Marks data for immediate eviction after use. | Intermediate data that will not be reused soon. |
| `nc` | Non-coherent read-only; uses the texture path. | Read-only weights to avoid coherence traffic. |

[wiki/techniques/vectorized-loads.md:105-155]()

### Performance Impact
In the GPU Mode NVFP4 Hackathon, applying `L1::no_allocate` to the streaming matrix and `L1::evict_last` to the reused vector improved GEMV latency from 39us to 27us (1.44x speedup) [wiki/techniques/vectorized-loads.md:127-132]().

**Sources:** [wiki/techniques/vectorized-loads.md:100-156](), [wiki/patterns/memory-bound.md:22-28]()

## Register Budgeting and Occupancy
For memory-bound kernels, occupancy (the number of concurrent warps resident on an SM) is more critical than the number of registers available to a single thread. Higher occupancy allows the hardware to better hide global memory latency [wiki/techniques/vectorized-loads.md:157-160]().

### Budgeting Techniques
1.  **Compiler Flag (`-maxrregcount`)**: Limits the maximum number of registers per thread for the entire translation unit. Setting `-maxrregcount=32` allows for 100% occupancy (64 warps) on SM100 [wiki/techniques/vectorized-loads.md:165-181]().
2.  **Launch Bounds (`__launch_bounds__`)**: Controls register usage on a per-kernel basis, allowing compute-bound and memory-bound kernels to coexist in the same file with different occupancy targets [wiki/techniques/vectorized-loads.md:186-190]().
3.  **TMEM Offloading**: On Blackwell, moving accumulators from registers to Tensor Memory (TMEM) can free up to 128 registers per thread, significantly raising the occupancy ceiling [wiki/patterns/register-pressure.md:32-42]().

### Data Flow: Memory to Compute
The following diagram illustrates the relationship between wide loads, cache policies, and the destination registers/TMEM.

**Memory Access and Cache Flow**
```mermaid
graph TD
    subgraph Global_Memory ["Global Memory (HBM)"]
        Matrix_A["Matrix A (Streaming)"]
        Vector_B["Vector B (Reused)"]
    end

    subgraph Cache_Hierarchy ["Cache Hierarchy"]
        L2["L2 Cache"]
        L1["L1 Cache"]
    end

    subgraph SM_Resources ["SM Resources (Blackwell)"]
        Regs["Registers (Budgeted via -maxrregcount)"]
        TMEM["TMEM (Accumulators)"]
    end

    Matrix_A -->|"ld.global.L1::no_allocate"| L2
    L2 --> Regs
    Vector_B -->|"ld.global.L1::evict_last"| L1
    L1 --> Regs
    Regs -->|"tcgen05.mma"| TMEM
```
**Sources:** [wiki/techniques/vectorized-loads.md:17-190](), [wiki/patterns/register-pressure.md:32-42](), [wiki/patterns/memory-bound.md:1-51]()

## Software Pipelining and Multi-Stage Buffering
Software pipelining overlaps the data loading phase (TMA) with the computation phase (MMA) by maintaining a circular buffer of SMEM tiles [wiki/techniques/pipeline-stages.md:15-17]().

### Circular Buffer Pattern
On Blackwell, a 3-stage pipeline is standard, using `mbarrier` to synchronize between the TMA producer and MMA consumer [wiki/techniques/pipeline-stages.md:31-38]().
1.  **Stage N**: Being consumed by MMA.
2.  **Stage N+1**: Ready for MMA (loading complete).
3.  **Stage N+2**: Being filled by TMA producer.

[wiki/techniques/pipeline-stages.md:35-38]()

### Critical Synchronization
Blackwell introduces a mandatory `tcgen05_fence_after_thread_sync()` between the TMA completion signal and the MMA instruction to ensure data visibility in SMEM [wiki/techniques/warp-specialization.md:138-139](), [wiki/techniques/pipeline-stages.md:12]().

**Warp Specialization and Pipelining Flow**
```mermaid
sequenceDiagram
    participant P as TMA Producer (Warp 0)
    participant C as MMA Consumer (Warp 1)
    participant E as Epilogue (Warps 2-15)

    Note over P, E: Stage N
    P->>P: mbarrier_arrive_expect_tx
    P->>P: tma_copy_async (Global -> SMEM)
    Note right of P: TMA Hardware signals mbar_data_ready
    C->>C: mbarrier_wait (mbar_data_ready)
    C->>C: tcgen05_fence_after_thread_sync()
    C->>C: tcgen05_mma (SMEM -> TMEM)
    C->>P: mbarrier_arrive (mbar_buffer_free)
    C->>E: mbarrier_arrive (mbar_acc_complete)
    E->>E: mbarrier_wait (mbar_acc_complete)
    E->>E: Write TMEM -> Global
```
**Sources:** [wiki/techniques/warp-specialization.md:32-171](), [wiki/techniques/pipeline-stages.md:15-124]()

## Summary of Techniques for Memory-Bound Kernels

| Technique | Code Entity / PTX | Primary Benefit |
| :--- | :--- | :--- |
| **Vectorized Load** | `ld.global.v4.u64` | Amortizes instruction overhead; saturates HBM. |
| **Cache Bypass** | `L1::no_allocate` | Prevents L1 pollution from non-reused data. |
| **Cache Pinning** | `L1::evict_last` | Keeps reused vectors/weights in L1. |
| **Reg Budgeting** | `-maxrregcount=32` | Maximizes occupancy to hide memory latency. |
| **TMA Multicast** | `cp.async.bulk.tensor` | Reduces redundant loads across a CTA cluster. |
| **TMEM Offload** | `tcgen05.alloc` | Frees register budget for higher occupancy. |

**Sources:** [wiki/techniques/vectorized-loads.md:17-190](), [wiki/patterns/memory-bound.md:22-30](), [wiki/patterns/register-pressure.md:23-42]()

---

# Page: Kernel Case Studies

# Kernel Case Studies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [candidates/cutlass.yaml](candidates/cutlass.yaml)
- [candidates/pytorch.yaml](candidates/pytorch.yaml)
- [candidates/sglang.yaml](candidates/sglang.yaml)
- [candidates/vllm.yaml](candidates/vllm.yaml)
- [wiki/hardware/clc.md](wiki/hardware/clc.md)
- [wiki/kernels/deepgemm.md](wiki/kernels/deepgemm.md)
- [wiki/kernels/flash-attention-4.md](wiki/kernels/flash-attention-4.md)
- [wiki/kernels/flashmla.md](wiki/kernels/flashmla.md)
- [wiki/kernels/fused-moe.md](wiki/kernels/fused-moe.md)
- [wiki/kernels/gated-delta-net.md](wiki/kernels/gated-delta-net.md)
- [wiki/kernels/grouped-gemm.md](wiki/kernels/grouped-gemm.md)
- [wiki/kernels/nsa.md](wiki/kernels/nsa.md)
- [wiki/kernels/nvfp4-gemm.md](wiki/kernels/nvfp4-gemm.md)
- [wiki/techniques/double-buffering.md](wiki/techniques/double-buffering.md)
- [wiki/techniques/epilogue-fusion.md](wiki/techniques/epilogue-fusion.md)
- [wiki/techniques/fine-grained-quantization.md](wiki/techniques/fine-grained-quantization.md)
- [wiki/techniques/persistent-kernels.md](wiki/techniques/persistent-kernels.md)
- [wiki/techniques/swizzling.md](wiki/techniques/swizzling.md)
- [wiki/techniques/tile-scheduling.md](wiki/techniques/tile-scheduling.md)

</details>



This section provides a high-level overview of the specialized GPU kernels optimized for the Blackwell (SM100) and Hopper (SM90) architectures. These case studies represent the state-of-the-art in deep learning acceleration, covering large language model (LLM) components like attention, matrix multiplication (GEMM), and Mixture-of-Experts (MoE).

The kernels are categorized into three families based on their mathematical structure and hardware utilization patterns.

### Kernel Family Overview

The following diagram maps the kernel families to their primary code entities and hardware targets.

**Kernel Family to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Attention Family"
        FA4["FlashAttention-4"]
        FMLA["FlashMLA"]
        NSA["Native Sparse Attention"]
    end

    subgraph "GEMM/GEMV Family"
        DG["DeepGEMM (FP8)"]
        NVFP4_GEMM["NVFP4 GEMM"]
        NVFP4_GEMV["NVFP4 GEMV"]
    end

    subgraph "MoE & Linear Family"
        FMOE["Fused MoE"]
        GDN["Gated Delta Net"]
        GG["Grouped GEMM"]
    end

    FA4 --> |"tcgen05.mma"| SM100["Blackwell SM100"]
    FMLA --> |"TMA + TMEM"| SM100
    DG --> |"WGMMA"| SM90["Hopper SM90"]
    NVFP4_GEMM --> |"tcgen05 + TMEM"| SM100
    GDN --> |"Triton 3.6"| SM100
```
Sources: [wiki/kernels/flash-attention-4.md:1-20](), [wiki/kernels/deepgemm.md:1-40](), [wiki/kernels/nvfp4-gemm.md:1-30](), [wiki/kernels/gated-delta-net.md:1-40]()

---

### 5.1 Attention Kernels
This family covers the evolution of the FlashAttention algorithm and specialized attention variants used in DeepSeek models. These kernels are typically compute-bound on Blackwell due to the high throughput of `tcgen05.mma`.

*   **FlashAttention-4**: The latest iteration optimized for Blackwell, achieving over 1600 TFLOPS on B200 by utilizing ping-pong TMEM scheduling and software-emulated `exp` functions [wiki/kernels/flash-attention-4.md:1-15]().
*   **FlashMLA**: Specialized for Multi-head Latent Attention (MLA). It handles the extreme KV cache compression (up to 7x) used in DeepSeek-V3 [wiki/kernels/flashmla.md:53-60]().
*   **Native Sparse Attention (NSA)**: A block-sparse attention mechanism that achieves significant speedups by combining fine-grained KV retrieval with compressed attention [wiki/kernels/nsa.md:1-10]().

For implementation details, see [Attention Kernels (FlashAttention-4, FlashMLA, NSA, Sparse MLA)](#5.1).

---

### 5.2 GEMM & GEMV Kernels
Matrix-Vector and Matrix-Matrix multiplication kernels form the backbone of all neural networks. These studies focus on low-precision formats (FP8, NVFP4) and fine-grained scaling.

*   **DeepGEMM**: DeepSeek's FP8 library that introduced "CUDA Core Promotion" (`Nc=128`) on Hopper to maintain precision during accumulation [wiki/kernels/deepgemm.md:70-80]().
*   **NVFP4 GEMM**: A Blackwell-native kernel using the 4-bit floating point format (E2M1). It leverages `tcgen05.mma.cta_group::1.kind::f8f6f4` for hardware-accelerated block scaling [wiki/kernels/nvfp4-gemm.md:45-52]().
*   **NVFP4 GEMV**: A memory-bound variant optimized for small batch sizes, focusing on PTX cache policies and 128-byte TMA alignment [wiki/kernels/nvfp4-gemm.md:176-180]().

For implementation details, see [GEMM & GEMV Kernels (DeepGEMM, NVFP4 GEMM, NVFP4 GEMV, FP8 Block-Scale GEMM)](#5.2).

---

### 5.3 MoE & Linear Attention Kernels
These kernels address the specific requirements of Mixture-of-Experts (dynamic routing) and Linear Attention (recurrent states).

*   **Fused MoE**: Fuses the router, gate-up GEMMs, and SiLU activation into a single kernel to eliminate global memory roundtrips for activations [wiki/kernels/fused-moe.md:53-58]().
*   **Grouped GEMM**: Handles variable-sized expert computations efficiently using persistent tile scheduling and the `PersistentTileSchedulerSm100` abstraction [wiki/kernels/grouped-gemm.md:1-20]().
*   **Gated Delta Net**: An $O(n)$ linear attention kernel that replaces the KV cache with a recurrent memory matrix, implemented via chunk-based parallelism in Triton 3.6 [wiki/kernels/gated-delta-net.md:42-48]().

For implementation details, see [MoE & Linear Attention Kernels (Fused MoE, Grouped GEMM, Gated Dual GEMM, Gated Delta Net)](#5.3).

---

### Hardware Interaction Patterns

The kernels across these families share common architectural patterns on Blackwell, specifically regarding how they manage the relationship between SMEM, TMEM, and the Tensor Cores.

**Data Flow in SM100 Case Studies**
```mermaid
graph LR
    subgraph "Memory Hierarchy"
        GM["Global Memory"]
        SMEM["Shared Memory (SMEM)"]
        TMEM["Tensor Memory (TMEM)"]
    end

    subgraph "Compute Engines"
        TMA["TMA (Producer)"]
        TC["tcgen05 MMA (Consumer)"]
        EPI["Epilogue (Warps 2-15)"]
    end

    GM --> |"cp.async.bulk"| SMEM
    TMA --> |"mbarrier"| TC
    SMEM --> |"tcgen05.mma"| TMEM
    TMEM --> |"Double Buffering"| TC
    TMEM --> |"tmem_load_f32"| EPI
    EPI --> |"STG"| GM
```
Sources: [wiki/techniques/double-buffering.md:19-25](), [wiki/techniques/epilogue-fusion.md:30-35](), [wiki/hardware/clc.md:105-120]()

### Summary Table

| Kernel | Primary Goal | Key SM100 Feature | Language/DSL |
| :--- | :--- | :--- | :--- |
| **FlashAttention-4** | Maximize Attention TFLOPS | TMEM Ping-Pong | CuTe DSL |
| **DeepGEMM** | High-Precision FP8 | UE8M0 Block Scale | CUDA C++ / PTX |
| **NVFP4 GEMM** | Native 4-bit Compute | tcgen05 MMA | CUTLASS 4.5 |
| **Fused MoE** | Reduce Memory Traffic | Dual TMEM Regions | Triton / CuTe |
| **Gated Delta Net** | $O(n)$ Complexity | Chunk Parallelism | Triton 3.6 |

Sources: [wiki/kernels/flash-attention-4.md:1-20](), [wiki/kernels/deepgemm.md:100-110](), [wiki/kernels/nvfp4-gemm.md:71-80](), [wiki/kernels/fused-moe.md:132-135](), [wiki/kernels/gated-delta-net.md:101-105]()

---

# Page: Attention Kernels (FlashAttention-4, FlashMLA, NSA, Sparse MLA)

# Attention Kernels (FlashAttention-4, FlashMLA, NSA, Sparse MLA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artifacts/blogs/flash-attention-4/MANIFEST.yaml](artifacts/blogs/flash-attention-4/MANIFEST.yaml)
- [artifacts/blogs/flash-attention-4/code/02-2-cta-cooperative-backward.cu](artifacts/blogs/flash-attention-4/code/02-2-cta-cooperative-backward.cu)
- [artifacts/blogs/flash-attention-4/code/PROVENANCE.yaml](artifacts/blogs/flash-attention-4/code/PROVENANCE.yaml)
- [artifacts/blogs/flashmla/code/PROVENANCE.yaml](artifacts/blogs/flashmla/code/PROVENANCE.yaml)
- [artifacts/kernels/epilogue-fusion/full/tmem-load-into-registers-for-epilogue.cu](artifacts/kernels/epilogue-fusion/full/tmem-load-into-registers-for-epilogue.cu)
- [artifacts/kernels/flashmla/variants/01-mla-decode-inner-loop.cu](artifacts/kernels/flashmla/variants/01-mla-decode-inner-loop.cu)
- [artifacts/kernels/flashmla/variants/PROVENANCE.yaml](artifacts/kernels/flashmla/variants/PROVENANCE.yaml)
- [artifacts/kernels/fused-moe/full/moe-grouped-gemm-launch.cpp](artifacts/kernels/fused-moe/full/moe-grouped-gemm-launch.cpp)
- [artifacts/kernels/gated-delta-net/variants/01-chunk-parallel-prefill-reference-pytorch.py](artifacts/kernels/gated-delta-net/variants/01-chunk-parallel-prefill-reference-pytorch.py)
- [artifacts/kernels/gated-delta-net/variants/02-triton-decode-step-kernel-streaming.py](artifacts/kernels/gated-delta-net/variants/02-triton-decode-step-kernel-streaming.py)
- [artifacts/kernels/gated-delta-net/variants/PROVENANCE.yaml](artifacts/kernels/gated-delta-net/variants/PROVENANCE.yaml)
- [candidates/deepgemm.yaml](candidates/deepgemm.yaml)
- [data/refresh-cutoff.yaml](data/refresh-cutoff.yaml)
- [data/tags.yaml](data/tags.yaml)
- [sources/blogs/colfax-cutlass-blackwell.md](sources/blogs/colfax-cutlass-blackwell.md)
- [sources/blogs/deepgemm.md](sources/blogs/deepgemm.md)
- [sources/blogs/flash-attention-4.md](sources/blogs/flash-attention-4.md)
- [sources/blogs/flashmla.md](sources/blogs/flashmla.md)
- [sources/blogs/gated-delta-net.md](sources/blogs/gated-delta-net.md)
- [sources/blogs/tcgen05-tutorial.md](sources/blogs/tcgen05-tutorial.md)
- [sources/blogs/yue-nvfp4-hackathon.md](sources/blogs/yue-nvfp4-hackathon.md)
- [sources/docs/nvidia-cutlass-blackwell.md](sources/docs/nvidia-cutlass-blackwell.md)
- [wiki/kernels/deepgemm.md](wiki/kernels/deepgemm.md)
- [wiki/kernels/flashmla.md](wiki/kernels/flashmla.md)
- [wiki/kernels/gated-delta-net.md](wiki/kernels/gated-delta-net.md)
- [wiki/kernels/grouped-gemm.md](wiki/kernels/grouped-gemm.md)
- [wiki/kernels/nsa.md](wiki/kernels/nsa.md)
- [wiki/techniques/double-buffering.md](wiki/techniques/double-buffering.md)
- [wiki/techniques/epilogue-fusion.md](wiki/techniques/epilogue-fusion.md)
- [wiki/techniques/fine-grained-quantization.md](wiki/techniques/fine-grained-quantization.md)
- [wiki/techniques/swizzling.md](wiki/techniques/swizzling.md)

</details>



This page provides a deep dive into the implementation and optimization of state-of-the-art attention kernels for the NVIDIA Blackwell (SM100) and Hopper (SM90) architectures. It covers the architectural shifts in FlashAttention-4, the extreme KV cache compression of FlashMLA, and the O(n) scaling of linear attention mechanisms like Gated Delta Net.

## 1. FlashAttention-4 (SM100)

FlashAttention-4 (FA-4) is designed to address the asymmetric scaling of the Blackwell architecture, where Tensor Core throughput has doubled (to 1605 TFLOPS on B200) while the Special Function Unit (SFU) count and Shared Memory (SMEM) bandwidth remain largely unchanged from Hopper [sources/blogs/flash-attention-4.md:27-38]().

### Implementation: Ping-Pong Scheduling
To hide the latency of the SFU-bound softmax and rescaling operations, FA-4 uses a "ping-pong" scheduling pattern. While one query tile is processed by the Tensor Cores via `tcgen05.mma`, the other tile undergoes software-emulated exponential and normalization on the CUDA cores/SFU [sources/blogs/flash-attention-4.md:65-81]().

### Software-Emulated Exponential (`sw_exp2`)
A critical optimization in FA-4 is the use of a software-emulated `exp2(x)` function. By using a Cody-Waite range reduction and a Sollya-optimized Horner-scheme polynomial, the kernel can compute exponentials on the CUDA cores, staying off the hardware SFU and allowing overlap with the `tcgen05.mma` pipeline [sources/blogs/flash-attention-4.md:42-63]().

### 2-CTA Cooperative Backward
For the backward pass, FA-4 introduces 2-CTA cooperation. Paired CTAs within a cluster share a single TMEM accumulator half, which reduces SMEM traffic for dK/dV accumulation by 50% [sources/blogs/flash-attention-4.md:83-92]().

### Mapping: FlashAttention-4 Code Entities
The following diagram maps high-level FA-4 techniques to their specific implementation patterns and hardware instructions.

**FlashAttention-4 Architecture Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Asymmetric Scaling Management"]
        B["Software-Emulated Softmax"]
        C["Cooperative Accumulation"]
    end

    subgraph "Code Entity Space"
        A --> D["ping-pong-scheduling"]
        B --> E["sw_exp2 (Cody-Waite + Horner)"]
        C --> F["2-CTA Backward (cta_group::2)"]
        
        D --> G["tcgen05.mma (Issue)"]
        E --> H["fmaf (CUDA Core)"]
        F --> I["tcgen05.mma.cta_group::2"]
    end
```
Sources: [sources/blogs/flash-attention-4.md:42-92](), [wiki/techniques/double-buffering.md:154-175]()

---

## 2. FlashMLA (Multi-head Latent Attention)

FlashMLA implements DeepSeek's Multi-head Latent Attention (MLA), which compresses the KV cache by a factor of ~4.6x-7.2x by projecting keys and values into a latent space [wiki/kernels/flashmla.md:55-58]().

### KV Cache Layout
Each token in the MLA KV cache occupies 656 bytes, consisting of:
*   512 bytes: FP8 compressed KV data (Latent representation).
*   16 bytes: FP32 scaling factors (Per-head).
*   128 bytes: BF16 RoPE embeddings [wiki/kernels/flashmla.md:63-71]().

### SM100 Dense Prefill Kernel
The Blackwell prefill kernel utilizes `tcgen05.mma` and TMEM for accumulation, achieving 1460 TFLOPS on B200 [wiki/kernels/flashmla.md:172-175](). The kernel follows a warp-specialized pipeline:
1.  **TMA Producer**: Loads Q, K, V tiles into SMEM.
2.  **MMA Consumer**: Computes $S = Q \times K^T$ into TMEM.
3.  **Softmax Warpgroup**: Applies online softmax directly on TMEM data.
4.  **MMA Consumer**: Computes $O = \text{softmax}(S) \times V$ into TMEM [wiki/kernels/flashmla.md:180-189]().

### Sparse MLA (DeepSeek V3.2)
Sparse MLA uses a retrieval kernel to select the `top-k` KV positions per query before running the dense MLA logic. The retrieval uses FP8 dot products with per-token scales [sources/blogs/flashmla.md:69-94]().

**FlashMLA Data Flow**
```mermaid
graph LR
    subgraph "Global Memory (Paged KV)"
        KV["Latent KV (FP8)"]
        SC["Scales (FP32)"]
        RP["RoPE (BF16)"]
    end

    subgraph "SM Shared Memory"
        SKV["smem_kv (128B Swizzled)"]
    end

    subgraph "Tensor Memory (TMEM)"
        ACC1["Q @ K^T Accumulator"]
        ACC2["O Accumulator"]
    end

    KV -- "TMA Load" --> SKV
    SKV -- "tcgen05.mma" --> ACC1
    ACC1 -- "Softmax Warp" --> ACC1
    ACC1 -- "tcgen05.mma" --> ACC2
```
Sources: [wiki/kernels/flashmla.md:78-138](), [sources/blogs/flashmla.md:38-67]()

---

## 3. Native Sparse Attention (NSA)

Native Sparse Attention (NSA) is used in DeepSeek-V3.2 for efficient sparse KV retrieval. It combines block-sparse attention with compressed attention to reduce memory bandwidth requirements for long-context sequences [wiki/kernels/flashmla.md:59-60]().

### Sparse Retrieval Mechanism
The kernel selects relevant tokens via a `topk_idx` tensor. Only these selected tokens are loaded from the KV cache (656 bytes per entry), dequantized, and accumulated [wiki/kernels/flashmla.md:145-170]().

---

## 4. Gated Delta Net (Linear Attention)

Gated Delta Net replaces standard $O(n^2)$ attention with an $O(n)$ linear mechanism using a delta rule for error-correcting memory updates [wiki/kernels/gated-delta-net.md:44-49]().

### Delta Rule Implementation
Unlike additive linear attention, the delta rule computes an error term $\delta = v - S \times k$ and updates the recurrent state $S$ adaptively [wiki/kernels/gated-delta-net.md:66-75]().

### Chunk-Based Parallelism
During prefill, the sequence is divided into chunks. Intra-chunk dependencies are resolved via matrix operations in parallel, while inter-chunk states are propagated sequentially [wiki/kernels/gated-delta-net.md:101-105]().

### Streaming Decode
In decoding, the recurrent state $S$ (size $D_{QK} \times D_V$) acts as a fixed-size replacement for the KV cache, providing $O(1)$ per-token cost [wiki/kernels/gated-delta-net.md:164-168]().

**Linear Attention Kernel Logic**
| Feature | Gated Delta Net | Standard Attention |
| :--- | :--- | :--- |
| **Complexity** | $O(n)$ (Prefill), $O(1)$ (Decode) | $O(n^2)$ (Prefill), $O(n)$ (Decode) |
| **State** | Fixed-size Matrix $S$ | Growing KV Cache |
| **Update Rule** | $S_t = \beta S + \alpha(\delta \otimes k)$ | Append to Cache |
| **Hardware** | `tcgen05` (TFLA) | `tcgen05` (FlashAttention) |

Sources: [wiki/kernels/gated-delta-net.md:66-99](), [wiki/kernels/gated-delta-net.md:169-208]()

---

## 5. Shared Optimization Techniques

### TMEM Double-Buffering
To overlap MMA accumulation with epilogue/softmax readout, kernels split the 512-column TMEM space into two halves (e.g., 256 columns each). The MMA warp writes to `Buffer A` while the epilogue warps drain `Buffer B` [wiki/techniques/double-buffering.md:19-38]().

### 128-Byte Swizzling
For all Blackwell `tcgen05` kernels, 128-byte swizzling of SMEM operands is mandatory. This XOR-based remapping scattering accesses across 32 banks to eliminate bank conflicts [wiki/techniques/swizzling.md:15-32]().

```cuda
// 128-byte swizzle: XOR bits [4:6] of byte offset with low 3 bits of row
int swizzled_offset = byte_offset ^ ((row & 0x7) << 4);
```
Sources: [wiki/techniques/swizzling.md:37-55](), [wiki/techniques/double-buffering.md:41-90]()

### Performance Summary

| Kernel | Architecture | Metric | Value |
| :--- | :--- | :--- | :--- |
| **FlashAttention-4** | SM100 (B200) | Peak TFLOPS (BF16) | 1605 |
| **FlashMLA Dense Prefill** | SM100 (B200) | Peak TFLOPS (BF16) | 1460 |
| **FlashMLA Sparse Prefill** | SM100 (B200) | Peak TFLOPS (FP8) | 1450 |
| **Gated Delta Net** | SM90 (H100) | Speedup vs Qwen3 | 10x |

Sources: [sources/blogs/flash-attention-4.md:37-38](), [wiki/kernels/flashmla.md:33-47](), [wiki/kernels/gated-delta-net.md:29-36]()

---

# Page: GEMM & GEMV Kernels (DeepGEMM, NVFP4 GEMM, NVFP4 GEMV, FP8 Block-Scale GEMM)

# GEMM & GEMV Kernels (DeepGEMM, NVFP4 GEMM, NVFP4 GEMV, FP8 Block-Scale GEMM)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artifacts/kernels/deepgemm/full/PROVENANCE.yaml](artifacts/kernels/deepgemm/full/PROVENANCE.yaml)
- [artifacts/kernels/deepgemm/full/sm100_fp8_gemm_1d1d.cuh](artifacts/kernels/deepgemm/full/sm100_fp8_gemm_1d1d.cuh)
- [artifacts/kernels/deepgemm/full/sm90_fp8_gemm_1d1d.cuh](artifacts/kernels/deepgemm/full/sm90_fp8_gemm_1d1d.cuh)
- [artifacts/kernels/epilogue-fusion/full/nvfp4_scaled_mm_kernels.cu](artifacts/kernels/epilogue-fusion/full/nvfp4_scaled_mm_kernels.cu)
- [artifacts/kernels/epilogue-fusion/variants/01-double-buffered-tmem-epilogue-skeleton.cu](artifacts/kernels/epilogue-fusion/variants/01-double-buffered-tmem-epilogue-skeleton.cu)
- [artifacts/kernels/epilogue-fusion/variants/PROVENANCE.yaml](artifacts/kernels/epilogue-fusion/variants/PROVENANCE.yaml)
- [artifacts/kernels/flashmla/full/77_blackwell_mla_fwd.cu](artifacts/kernels/flashmla/full/77_blackwell_mla_fwd.cu)
- [artifacts/kernels/nvfp4-gemv/variants/04-step-4-ptx-assembly-27us.ptx](artifacts/kernels/nvfp4-gemv/variants/04-step-4-ptx-assembly-27us.ptx)
- [artifacts/kernels/nvfp4-gemv/variants/05-step-5-ilp-optimization-22-9us.cpp](artifacts/kernels/nvfp4-gemv/variants/05-step-5-ilp-optimization-22-9us.cpp)
- [artifacts/kernels/nvfp4-gemv/variants/PROVENANCE.yaml](artifacts/kernels/nvfp4-gemv/variants/PROVENANCE.yaml)
- [artifacts/prs/flashinfer/PR-1039/PROVENANCE.yaml](artifacts/prs/flashinfer/PR-1039/PROVENANCE.yaml)
- [artifacts/prs/flashinfer/PR-1039/key-files/flashinfer/triton/format_conversion.py](artifacts/prs/flashinfer/PR-1039/key-files/flashinfer/triton/format_conversion.py)
- [sources/blogs/simon-nvfp4-gemv.md](sources/blogs/simon-nvfp4-gemv.md)
- [sources/blogs/tflops-gap-fp4-moe.md](sources/blogs/tflops-gap-fp4-moe.md)
- [wiki/hardware/clc.md](wiki/hardware/clc.md)
- [wiki/kernels/deepgemm.md](wiki/kernels/deepgemm.md)
- [wiki/kernels/flashmla.md](wiki/kernels/flashmla.md)
- [wiki/kernels/fused-moe.md](wiki/kernels/fused-moe.md)
- [wiki/kernels/gated-delta-net.md](wiki/kernels/gated-delta-net.md)
- [wiki/kernels/gated-dual-gemm.md](wiki/kernels/gated-dual-gemm.md)
- [wiki/kernels/grouped-gemm.md](wiki/kernels/grouped-gemm.md)
- [wiki/kernels/nsa.md](wiki/kernels/nsa.md)
- [wiki/kernels/nvfp4-gemm.md](wiki/kernels/nvfp4-gemm.md)
- [wiki/techniques/double-buffering.md](wiki/techniques/double-buffering.md)
- [wiki/techniques/epilogue-fusion.md](wiki/techniques/epilogue-fusion.md)
- [wiki/techniques/fine-grained-quantization.md](wiki/techniques/fine-grained-quantization.md)
- [wiki/techniques/persistent-kernels.md](wiki/techniques/persistent-kernels.md)
- [wiki/techniques/swizzling.md](wiki/techniques/swizzling.md)
- [wiki/techniques/tile-scheduling.md](wiki/techniques/tile-scheduling.md)

</details>



This page provides technical case studies for high-performance GEMM (General Matrix Multiply) and GEMV (General Matrix-Vector Multiply) kernels optimized for NVIDIA Blackwell (SM100) and Hopper (SM90) architectures. It covers the implementation of narrow-precision formats (NVFP4, FP8), fine-grained block scaling, and hardware-assisted scheduling via Cluster Launch Control (CLC).

## 1. DeepGEMM FP8 (Fine-Grained Scaling)

DeepGEMM is a high-performance library for FP8 GEMM, achieving ~1550 TFLOPS on H800 (Hopper) by utilizing fine-grained scaling and CUDA-core promotion for scaling logic. On Blackwell, these techniques are further accelerated by native `tcgen05` support for block-scaled operands.

### Implementation Detail
DeepGEMM utilizes a 1x128 or 128x128 scaling granularity. While the Tensor Cores perform the bulk of the MMA, the scaling factors are applied in a way that minimizes precision loss. For Blackwell, this maps to the `kind::f8f6f4` MMA instructions which natively support block scales.

*   **CUDA-Core Promotion**: For complex scaling logic that exceeds Tensor Core capabilities, DeepGEMM promotes scaling calculations to CUDA cores (shfl/arithmetic) before or after the MMA.
*   **1x128 Scaling**: Each row of 128 elements shares a single scale factor, providing a balance between memory overhead and quantization accuracy.

**Sources**: [wiki/kernels/fused-moe.md:36-36](), [wiki/kernels/fused-moe.md:46-47]()

---

## 2. NVFP4 GEMM (tcgen05 + Block Scaling)

NVFP4 GEMM is a compute-bound kernel utilizing the 4-bit floating-point (E2M1) format. It relies on the Blackwell `tcgen05` MMA engine and Tensor Memory (TMEM).

### Data Flow and Architecture
The kernel follows a warp-specialized structure where TMA (Tensor Memory Accelerator) warps handle data movement and MMA warps handle computation.

| Component | Role | Code Entity |
| :--- | :--- | :--- |
| **TMA Producer** | Async bulk loads of FP4 data and FP8 scales to SMEM | `cp.async.bulk.tensor` |
| **MMA Consumer** | Issues `tcgen05.mma` instructions using TMEM accumulators | `tcgen05.mma.cta_group::1.kind::f8f6f4` |
| **Epilogue** | Reads TMEM, applies global scales, and stores to Global Memory | `tmem_load_f32` |

### NVFP4 Scale Factor Conversion
Blackwell `tcgen05` hardware expects `UE8M0` (unsigned 8-bit exponent) scales. However, NVFP4 typically uses `E4M3` block scales. A conversion step is required:

```cpp
// Convert FP8 E4M3 block scales to UE8M0 for tcgen05.mma hardware
__device__ uint32_t pack_scales_ue8m0(fp8_e4m3_t s0, fp8_e4m3_t s1, fp8_e4m3_t s2, fp8_e4m3_t s3) {
    uint8_t u0 = fp8_e4m3_to_ue8m0(s0); // Round to nearest power-of-two
    // ... packing logic ...
    return (u3 << 24) | (u2 << 16) | (u1 << 8) | u0;
}
```

**Sources**: [wiki/kernels/nvfp4-gemm.md:45-69](), [wiki/kernels/nvfp4-gemm.md:157-166](), [wiki/kernels/nvfp4-gemm.md:195-207]()

---

## 3. NVFP4 Batched GEMV (Memory-Bound Optimization)

The NVFP4 GEMV kernel targets the memory-bound regime typical of LLM decoding. Optimization efforts for this kernel (notably during the GPU Mode Hackathon) reduced latency from 2000µs to 22.4µs.

### Optimization Path
1.  **Coalesced Access**: Initial versions suffered from uncoalesced memory reads due to the 4-bit packing.
2.  **Hardware Intrinsics**: Moving from high-level C++ to PTX intrinsics for FP4 dequantization.
3.  **Instruction Level Parallelism (ILP)**: Interleaving the dequantization of one batch with the accumulation of the previous batch.

### PTX Cache Policy
For GEMV, the vector (x) is often reused across multiple matrix (W) rows. Using PTX cache policies like `.evict_first` for the matrix data helps preserve the vector in the L1/L2 cache.

**Sources**: [wiki/kernels/nvfp4-gemm.md:51-51](), [artifacts/kernels/nvfp4-gemv/variants/05-step-5-ilp-optimization-22-9us.cpp:9-18]()

---

## 4. Persistent Scheduling with CLC

Blackwell introduces **Cluster Launch Control (CLC)** to replace software-based persistent loops. This is critical for GEMM performance to eliminate the "tail effect" where SMs sit idle during the final wave of tiles.

### CLC vs. Static Stride
In Hopper, persistent kernels used a static stride (`tile_idx += gridDim.x`). In Blackwell, CTAs query the CLC hardware for the next available tile.

### System to Code Mapping: CLC Scheduling
The following diagram illustrates how the hardware CLC mechanism is exposed through PTX and CUTLASS abstractions.

```mermaid
graph TD
    subgraph "Hardware Space (SM100)"
        HW_CLC["CLC Hardware Unit"]
    end

    subgraph "PTX / Low-Level Space"
        PTX_TRY["clusterlaunchcontrol.try_cancel"]
        PTX_QUERY["clusterlaunchcontrol.query_cancel"]
    end

    subgraph "CUTLASS / Entity Space"
        SCHED["PersistentTileSchedulerSm100"]
        GET_WORK["get_next_work()"]
        INIT_CLC["clc_init()"]
    end

    HW_CLC <--> PTX_TRY
    PTX_TRY --> SCHED
    PTX_QUERY --> SCHED
    SCHED --> GET_WORK
    INIT_CLC --> HW_CLC
```

**Sources**: [wiki/hardware/clc.md:15-24](), [wiki/techniques/persistent-kernels.md:28-53](), [wiki/techniques/persistent-kernels.md:115-122](), [wiki/techniques/tile-scheduling.md:126-138]()

---

## 5. Gated Dual GEMM (Gate-Up Fusion)

The Gated Dual GEMM fuses the `gate = x @ W_gate` and `up = x @ W_up` operations, followed by a SiLU activation. This is the core of the MLP layer in LLaMA-style architectures.

### Dual TMEM Accumulators
Blackwell's 512-column TMEM allows for two 256-column accumulators to exist simultaneously. This enables the fusion of two GEMMs into a single kernel without spilling to registers or SMEM.

```mermaid
graph LR
    subgraph "TMEM (512 Columns)"
        ACC_GATE["Gate Accumulator (Cols 0-255)"]
        ACC_UP["Up Accumulator (Cols 256-511)"]
    end

    X_TILE["Input X Tile (SMEM)"]
    W_GATE["W_gate Tile (SMEM)"]
    W_UP["W_up Tile (SMEM)"]

    X_TILE & W_GATE --> MMA1["tcgen05.mma (Gate)"]
    X_TILE & W_UP --> MMA2["tcgen05.mma (Up)"]

    MMA1 --> ACC_GATE
    MMA2 --> ACC_UP

    ACC_GATE --> SILU["SiLU(gate) * up"]
    ACC_UP --> SILU
    SILU --> OUT["Output (Global Mem)"]
```

### Key Optimizations
*   **Shared X-Tile**: The input `X` tile is loaded once via TMA and reused for both MMAs, reducing SMEM bandwidth requirements.
*   **Epilogue Fusion**: The SiLU activation and element-wise multiplication are performed as the TMEM data is drained to global memory.

**Sources**: [wiki/kernels/fused-moe.md:113-134](), [wiki/kernels/gated-dual-gemm.md:47-67](), [wiki/kernels/gated-dual-gemm.md:106-112]()

---

## 6. Performance Summary

| Kernel | Precision | Architecture | Performance / Metric |
| :--- | :--- | :--- | :--- |
| **DeepGEMM** | FP8 | SM90/SM100 | ~1550 TFLOPS (H800) |
| **NVFP4 GEMM** | NVFP4 | SM100 | Near cuBLAS (~10.8µs latency) |
| **NVFP4 GEMV** | NVFP4 | SM100 | 22.4µs (Optimized) |
| **Fused MoE** | FP8 | SM100 | 1262 TFLOPS (B200) |

**Sources**: [wiki/kernels/nvfp4-gemm.md:34-41](), [wiki/kernels/fused-moe.md:38-45](), [wiki/kernels/gated-dual-gemm.md:34-41]()

---

# Page: MoE & Linear Attention Kernels (Fused MoE, Grouped GEMM, Gated Dual GEMM, Gated Delta Net)

# MoE & Linear Attention Kernels (Fused MoE, Grouped GEMM, Gated Dual GEMM, Gated Delta Net)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artifacts/kernels/epilogue-fusion/full/PROVENANCE.yaml](artifacts/kernels/epilogue-fusion/full/PROVENANCE.yaml)
- [artifacts/kernels/fused-moe/full/PROVENANCE.yaml](artifacts/kernels/fused-moe/full/PROVENANCE.yaml)
- [artifacts/kernels/nvfp4-gemv/variants/04-step-4-ptx-assembly-27us.ptx](artifacts/kernels/nvfp4-gemv/variants/04-step-4-ptx-assembly-27us.ptx)
- [artifacts/kernels/nvfp4-gemv/variants/05-step-5-ilp-optimization-22-9us.cpp](artifacts/kernels/nvfp4-gemv/variants/05-step-5-ilp-optimization-22-9us.cpp)
- [artifacts/kernels/nvfp4-gemv/variants/PROVENANCE.yaml](artifacts/kernels/nvfp4-gemv/variants/PROVENANCE.yaml)
- [artifacts/kernels/ping-pong-scheduling/full/PROVENANCE.yaml](artifacts/kernels/ping-pong-scheduling/full/PROVENANCE.yaml)
- [wiki/hardware/clc.md](wiki/hardware/clc.md)
- [wiki/kernels/deepgemm.md](wiki/kernels/deepgemm.md)
- [wiki/kernels/flashmla.md](wiki/kernels/flashmla.md)
- [wiki/kernels/fused-moe.md](wiki/kernels/fused-moe.md)
- [wiki/kernels/gated-delta-net.md](wiki/kernels/gated-delta-net.md)
- [wiki/kernels/gated-dual-gemm.md](wiki/kernels/gated-dual-gemm.md)
- [wiki/kernels/grouped-gemm.md](wiki/kernels/grouped-gemm.md)
- [wiki/kernels/nsa.md](wiki/kernels/nsa.md)
- [wiki/kernels/nvfp4-gemm.md](wiki/kernels/nvfp4-gemm.md)
- [wiki/techniques/double-buffering.md](wiki/techniques/double-buffering.md)
- [wiki/techniques/epilogue-fusion.md](wiki/techniques/epilogue-fusion.md)
- [wiki/techniques/fine-grained-quantization.md](wiki/techniques/fine-grained-quantization.md)
- [wiki/techniques/persistent-kernels.md](wiki/techniques/persistent-kernels.md)
- [wiki/techniques/swizzling.md](wiki/techniques/swizzling.md)
- [wiki/techniques/tile-scheduling.md](wiki/techniques/tile-scheduling.md)

</details>



## Purpose and Scope
This page provides a deep dive into Mixture-of-Experts (MoE) and Linear Attention kernel implementations for the Blackwell (SM100) and Hopper (SM90) architectures. It focuses on kernel fusion strategies that eliminate global memory roundtrips, the use of Tensor Memory (TMEM) for dual-accumulator management, and hardware-assisted scheduling via Cluster Launch Control (CLC).

## Fused MoE
Fused MoE kernels optimize the Mixture-of-Experts forward pass by combining routing, token dispatch, and projection into a minimal number of kernel launches. On Blackwell, this is typically implemented as a fused Gate-Up dual GEMM followed by a Down projection GEMM [wiki/kernels/fused-moe.md:53-57]().

### Kernel Fusion Strategy
In unfused implementations (e.g., standard vLLM), the MoE forward pass can take up to 7 separate kernel launches. Fusion reduces this to 1-3 launches, saving up to 21.9% in activation memory traffic [wiki/kernels/fused-moe.md:53-57]().

| Implementation | Launch Count | Key Operations |
| :--- | :--- | :--- |
| **Unfused** | 7 | Router, Top-k, Dispatch, Gate GEMM, Up GEMM, SiLU, Down GEMM |
| **Partially Fused** | 5 | Router+Top-k, Dispatch, (Gate-Up+SiLU), Down, Combine |
| **Fully Fused** | 1-2 | (Router+Dispatch+Gate-Up+SiLU), (Down+Combine) |

### FP8 Block-Scale Routing
Blackwell enables native FP8 block-scale MoE via the `tcgen05` instruction [wiki/kernels/fused-moe.md:46-47](). Every 16 elements share a scale factor, allowing for fine-grained quantization that maintains accuracy in large models like DeepSeek-V3 [wiki/kernels/fused-moe.md:57-58]().

**Sources:** [wiki/kernels/fused-moe.md:46-111]()

---

## Grouped GEMM
Grouped GEMM (also known as Multi-GEMM) handles the variable number of tokens assigned to each expert in an MoE layer. Instead of padding all experts to the maximum token count, Grouped GEMM processes multiple GEMMs of different $M$ dimensions in a single kernel launch [wiki/kernels/fused-moe.md:16-24]().

### Persistent Scheduling with CLC
On Blackwell, the `PersistentTileSchedulerSm100` (wrapping the Cluster Launch Control hardware) is used to distribute tiles from different experts across the SMs [wiki/techniques/tile-scheduling.md:136-138]().

**MoE Scheduling Logic:**
1. **Dynamic Load Balancing:** Fast-finishing CTAs query the CLC for the next available tile, regardless of which expert it belongs to [wiki/hardware/clc.md:42-53]().
2. **Tail Effect Mitigation:** CLC eliminates the "tail" where SMs sit idle at the end of a kernel wave [wiki/hardware/clc.md:21-22]().
3. **Grouped Tile Scheduler:** CUTLASS provides `GroupedTileSchedulerSm100` specifically for MoE workloads where each group has a different $M$ but shared $N$ and $K$ [wiki/techniques/tile-scheduling.md:136-138]().

**Sources:** [wiki/techniques/tile-scheduling.md:136-151](), [wiki/hardware/clc.md:17-53](), [wiki/techniques/persistent-kernels.md:115-118]()

---

## Gated Dual GEMM
Gated Dual GEMM fuses the "Gate" and "Up" projections of an MLP (e.g., LLaMA SwiGLU) into a single kernel. This is particularly efficient on Blackwell because TMEM can hold two independent accumulators side-by-side [wiki/kernels/gated-dual-gemm.md:42-43]().

### Dual TMEM Regions
Blackwell's TMEM consists of 512 columns. A standard GEMM tile (e.g., $128 \times 256$) uses only 256 columns, allowing two such accumulators to reside in TMEM simultaneously [wiki/kernels/gated-dual-gemm.md:109-109]().

### Implementation Logic
The kernel issues two `tcgen05.mma` instructions per $K$-tile, reading the same $X$ (input) tile from SMEM but different weight tiles ($W_{gate}$ and $W_{up}$) [wiki/kernels/gated-dual-gemm.md:89-93]().

### Data Flow: Gated Dual GEMM (SM100)
The following diagram illustrates how the `gated_dual_gemm_nvfp4` kernel utilizes `tmem_alloc` and `tcgen05_mma` to achieve fusion.

```mermaid
graph TD
    subgraph "SMEM (Input Tiles)"
        X_tile["X_smem[stage]"]
        WG_tile["wg_smem[stage]"]
        WU_tile["wu_smem[stage]"]
    end

    subgraph "TMEM (Accumulators)"
        T_GATE["tmem_gate (256 cols)"]
        T_UP["tmem_up (256 cols)"]
    end

    X_tile --> MMA_G["tcgen05.mma (Gate)"]
    WG_tile --> MMA_G
    MMA_G --> T_GATE

    X_tile --> MMA_U["tcgen05.mma (Up)"]
    WU_tile --> MMA_U
    MMA_U --> T_UP

    subgraph "Epilogue (Warp 2-15)"
        T_GATE --> LOAD_G["tmem_load"]
        T_UP --> LOAD_U["tmem_load"]
        LOAD_G --> SILU["SiLU(g)"]
        SILU --> MULT["Multiply (s * u)"]
        LOAD_U --> MULT
        MULT --> STORE["Store to Global Memory"]
    end
```
**Sources:** [wiki/kernels/gated-dual-gemm.md:71-103](), [wiki/techniques/epilogue-fusion.md:32-33]()

---

## Gated Delta Net (Linear Attention)
Gated Delta Networks (GatedDeltaNet) implement linear attention with $O(n)$ complexity. Unlike standard attention, the KV cache is replaced by a fixed-size recurrent state matrix $S$ [wiki/kernels/gated-delta-net.md:46-48]().

### Delta Rule Mechanism
The delta rule performs error-correcting updates to the memory matrix: $S_t = \beta S_{t-1} + \alpha(v_t - S_{t-1}k_t)k_t^T$ [wiki/kernels/gated-delta-net.md:72-75]().

### Parallelism Strategies
1. **Chunk-Parallel Prefill:** Sequences are divided into chunks. Intra-chunk dependencies are resolved via matrix operations in Triton, while inter-chunk states are propagated sequentially [wiki/kernels/gated-delta-net.md:101-104]().
2. **Streaming Decode:** Each new token requires a single $O(1)$ update to the recurrent state [wiki/kernels/gated-delta-net.md:164-167]().

### Code Entity Mapping: Gated Delta Net
This diagram bridges the mathematical delta rule to the `gated_delta_net_chunk_fwd` Triton implementation.

```mermaid
graph LR
    subgraph "Triton Kernel: gated_delta_net_chunk_fwd"
        S_MAT["S (tl.load State_ptr)"]
        QKV["q, k, v (tl.load)"]
        
        subgraph "Delta Rule Logic"
            V_RET["v_retrieved = tl.sum(S * k)"]
            ERR["delta = v - v_retrieved"]
            UPD["S = beta * S + delta * k"]
        end
        
        subgraph "Output Generation"
            OUT_VAL["o = tl.sum(S * q)"]
            STORE_O["tl.store O_ptr"]
        end
    end

    QKV --> V_RET
    S_MAT --> V_RET
    QKV --> ERR
    V_RET --> ERR
    ERR --> UPD
    S_MAT --> UPD
    UPD --> S_MAT
    S_MAT --> OUT_VAL
    OUT_VAL --> STORE_O
```
**Sources:** [wiki/kernels/gated-delta-net.md:109-162](), [wiki/kernels/gated-delta-net.md:169-208]()

---

## Key Implementation Techniques

### TMEM Double-Buffering
To overlap MMA computation with the epilogue (which is critical for fused kernels), TMEM is split into "active" and "drain" buffers [wiki/techniques/double-buffering.md:24-32]().

| Buffer | Role | Warp Assignment |
| :--- | :--- | :--- |
| **Buffer A** | Active (MMA writing) | Warp 1 (MMA Consumer) |
| **Buffer B** | Drain (Epilogue reading) | Warps 2-15 (Epilogue) |

This ping-pong pattern allows the `epilogue_warp_fn` to process the results of Tile $N$ while the MMA warp computes Tile $N+1$ [wiki/techniques/epilogue-fusion.md:89-94]().

### NVFP4 Alignment Requirements
For kernels using the 4-bit floating point format (NVFP4), specific alignment is required for the Tensor Memory Accelerator (TMA). Because NVFP4 stores 2 elements per byte, a 128-byte alignment requires the $K$ dimension to be a multiple of 256 elements [wiki/kernels/nvfp4-gemm.md:176-183]().

**Sources:** [wiki/techniques/double-buffering.md:24-32](), [wiki/techniques/epilogue-fusion.md:32-33](), [wiki/kernels/nvfp4-gemm.md:176-183]()

---

# Page: Languages & DSLs

# Languages & DSLs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artifacts/kernels/gated-dual-gemm/full/PROVENANCE.yaml](artifacts/kernels/gated-dual-gemm/full/PROVENANCE.yaml)
- [artifacts/kernels/gated-dual-gemm/full/blackwell-cutlass-schedules-and-tma.cu](artifacts/kernels/gated-dual-gemm/full/blackwell-cutlass-schedules-and-tma.cu)
- [artifacts/kernels/nvfp4-gemm/full/PROVENANCE.yaml](artifacts/kernels/nvfp4-gemm/full/PROVENANCE.yaml)
- [artifacts/kernels/nvfp4-gemm/full/blackwell-cutlass-schedules-and-tma.cu](artifacts/kernels/nvfp4-gemm/full/blackwell-cutlass-schedules-and-tma.cu)
- [data/tool-versions.yaml](data/tool-versions.yaml)
- [data/triton-3.6-evidence.md](data/triton-3.6-evidence.md)
- [data/version-claims.yaml](data/version-claims.yaml)
- [wiki/hardware/tcgen05-mma.md](wiki/hardware/tcgen05-mma.md)
- [wiki/hardware/tmem.md](wiki/hardware/tmem.md)
- [wiki/languages/cuda-cpp.md](wiki/languages/cuda-cpp.md)
- [wiki/languages/cute-dsl.md](wiki/languages/cute-dsl.md)
- [wiki/languages/ptx-sm100.md](wiki/languages/ptx-sm100.md)
- [wiki/languages/triton-blackwell.md](wiki/languages/triton-blackwell.md)
- [wiki/migration/register-to-tmem.md](wiki/migration/register-to-tmem.md)
- [wiki/migration/wgmma-to-tcgen05.md](wiki/migration/wgmma-to-tcgen05.md)

</details>



This section provides an overview of the primary programming interfaces used for developing and optimizing kernels on the NVIDIA Blackwell (SM100) architecture. Blackwell introduces significant architectural shifts—most notably the transition from register-based accumulation to **Tensor Memory (TMEM)** and the introduction of **Tensor Core Generation 05 (tcgen05)** instructions.

The development ecosystem for Blackwell is tiered by abstraction level, ranging from high-level Python-native DSLs to low-level inline PTX assembly.

### Language Landscape Overview

The following diagram maps the relationship between high-level user code and the hardware-specific entities they control on Blackwell.

**Bridge: Natural Language to Code Entity Space**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Python-Native Tiling"]
        B["Kernel Pipelining"]
        C["Hardware Acceleration"]
        D["Memory Management"]
    end

    subgraph "Code Entity Space"
        A --> E["@cute_kernel"]
        A --> F["make_tma_copy"]
        B --> G["mbarrier.arrive.expect_tx"]
        C --> H["tcgen05.mma.cta_group::1"]
        D --> I["tcgen05.alloc.cta_group::1"]
        D --> J["make_tmem_ptr"]
    end

    subgraph "Implementation Layer"
        E -.-> K["CuTe DSL"]
        F -.-> K
        G -.-> L["CUDA C++ / PTX"]
        H -.-> L
        I -.-> L
        J -.-> K
    end
```
Sources: [wiki/languages/cute-dsl.md:13-87](), [wiki/languages/cuda-cpp.md:18-90](), [wiki/languages/ptx-sm100.md:17-43]()

---

## 6.1 CuTe DSL
CuTe (CUDA Templates) DSL is the primary abstraction layer in **CUTLASS 4.5.0** for Blackwell. It allows developers to write kernels in a Python-native environment while maintaining C++-level performance.

*   **Key Features**: Includes `SM100_MMA` atoms for BF16/FP16 and `SM100_TMA_LOAD_2D` for bulk data movement.
*   **TMEM Management**: Uses `make_tmem_ptr` and `alloc_tmem` to manage the 256KB per-SM Tensor Memory.
*   **Performance**: Achieved 1605 TFLOPS in FlashAttention-4 with 20-30× faster compilation times compared to traditional C++ templates.

For details, see [CuTe DSL](#6.1).

Sources: [wiki/languages/cute-dsl.md:13-29](), [wiki/languages/cute-dsl.md:89-96]()

---

## 6.2 CUDA C++ & PTX (SM100)
For maximum control, developers use CUDA C++ with inline PTX. This is required for manual management of the new Blackwell instruction set.

*   **tcgen05 Instructions**: Direct access to `tcgen05.mma`, `tcgen05.alloc`, and `tcgen05.cp` for SMEM-to-TMEM copies.
*   **Synchronization**: Mandatory use of `tcgen05.fence` and `mbarrier` primitives to coordinate between asynchronous TMA loads and MMA compute.
*   **Cluster Control**: Direct use of `clusterlaunchcontrol.try_cancel` for persistent kernel scheduling.

For details, see [CUDA C++ & PTX (SM100)](#6.2).

Sources: [wiki/languages/cuda-cpp.md:18-63](), [wiki/languages/ptx-sm100.md:17-43](), [wiki/languages/ptx-sm100.md:68-74]()

---

## 6.3 Triton on Blackwell (3.6+)
Triton 3.6+ introduces native support for Blackwell, moving away from the Hopper-era `wgmma` lowering.

*   **Native Lowering**: `tl.dot` now lowers to `tcgen05` + TMEM when `warp_specialize=True` is used.
*   **New Dialects**: Introduction of `ttng.tc_gen5_mma` and `tl.dot_scaled` for hardware-accelerated NVFP4/MXFP formats.
*   **Routing**: While Triton is ideal for rapid prototyping and memory-bound kernels (e.g., GatedDeltaNet), CuTe/CUTLASS remains the preferred path for peak-performance compute-bound matmuls.

For details, see [Triton on Blackwell (3.6+)](#6.3).

Sources: [wiki/languages/triton-blackwell.md:21-35](), [data/triton-3.6-evidence.md:8-32]()

---

### Language Selection Matrix

The following table summarizes the trade-offs between the primary Blackwell development paths.

| Feature | CuTe DSL (Python) | CUDA C++ / PTX | Triton 3.6+ |
| :--- | :--- | :--- | :--- |
| **Primary Use Case** | Production Matmul/Attention | Low-level optimization | Prototyping/Memory-bound |
| **MMA Interface** | `SM100_MMA` Atoms | `tcgen05.mma` (Inline) | `tl.dot` / `tl.dot_scaled` |
| **Accumulator** | TMEM (via Layouts) | TMEM (via Address) | TMEM (Implicit/Token) |
| **Complexity** | Medium | High | Low |
| **Compilation** | Very Fast | Slow | Fast |

**Lowering Path and Hardware Association**
```mermaid
graph LR
    subgraph "High-Level Frontend"
        Triton["Triton 3.6+"]
        CuTe["CuTe DSL"]
    end

    subgraph "Instruction / IR Layer"
        Triton -- "tl.dot_scaled" --> MMA_Scaled["ttng.tc_gen5_mma_scaled"]
        CuTe -- "make_tma_copy" --> TMA_Desc["cp.async.bulk.tensor"]
        C_CPP["CUDA C++"] -- "asm volatile" --> PTX_MMA["tcgen05.mma.cta_group::1"]
    end

    subgraph "SM100 Hardware"
        MMA_Scaled --> TMEM["Tensor Memory (256KB)"]
        PTX_MMA --> TMEM
        TMA_Desc --> SMEM["Shared Memory"]
    end
```
Sources: [wiki/languages/triton-blackwell.md:36-52](), [wiki/languages/cute-dsl.md:31-58](), [wiki/hardware/tmem.md:20-32]()

---

### Key Code Entities Summary

| Symbol | Definition Path | Role |
| :--- | :--- | :--- |
| `tcgen05.mma` | [wiki/hardware/tcgen05-mma.md:18-22]() | Blackwell's core Tensor Core Generation 05 instruction. |
| `tcgen05.alloc` | [wiki/hardware/tmem.md:69-90]() | PTX instruction to allocate columns in TMEM. |
| `SM100_MMA_F16BF16_SS` | [wiki/languages/cute-dsl.md:19-29]() | CuTe-DSL atom for single-SM half-precision MMA. |
| `tl.dot_scaled` | [wiki/languages/triton-blackwell.md:29-30]() | Triton frontend op for Blackwell block-scaled formats (NVFP4). |
| `tcgen05.fence` | [wiki/hardware/tcgen05-mma.md:162-186]() | Mandatory synchronization between MMA and TMEM access. |

Sources: [wiki/hardware/tcgen05-mma.md:18-22](), [wiki/hardware/tmem.md:69-90](), [wiki/languages/cute-dsl.md:19-29](), [wiki/languages/triton-blackwell.md:29-30](), [wiki/hardware/tcgen05-mma.md:162-186]()

---

# Page: CuTe DSL

# CuTe DSL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artifacts/kernels/gated-dual-gemm/full/PROVENANCE.yaml](artifacts/kernels/gated-dual-gemm/full/PROVENANCE.yaml)
- [artifacts/kernels/gated-dual-gemm/full/blackwell-cutlass-schedules-and-tma.cu](artifacts/kernels/gated-dual-gemm/full/blackwell-cutlass-schedules-and-tma.cu)
- [artifacts/kernels/nvfp4-gemm/full/PROVENANCE.yaml](artifacts/kernels/nvfp4-gemm/full/PROVENANCE.yaml)
- [artifacts/kernels/nvfp4-gemm/full/blackwell-cutlass-schedules-and-tma.cu](artifacts/kernels/nvfp4-gemm/full/blackwell-cutlass-schedules-and-tma.cu)
- [sources/docs/cutile-python-dsl.md](sources/docs/cutile-python-dsl.md)
- [sources/docs/cutlass-changelog-sm100.md](sources/docs/cutlass-changelog-sm100.md)
- [wiki/languages/cute-dsl.md](wiki/languages/cute-dsl.md)

</details>



CuTe (CUDA Templates) DSL is the primary abstraction layer in CUTLASS 4.5.0 for developing Blackwell (SM100) kernels. Introduced as a Python-native domain-specific language, it allows developers to write high-performance kernels using Python syntax that maps directly to Blackwell hardware features like `tcgen05` MMA instructions, Tensor Memory (TMEM), and the Tensor Memory Accelerator (TMA) [wiki/languages/cute-dsl.md:13-15]().

A defining advantage of the CuTe DSL is its compilation speed; kernels like FlashAttention-4 implemented in the DSL achieve 20-30× faster compilation than equivalent C++ templates while maintaining identical hardware performance (e.g., 1605 TFLOPS on Blackwell) [wiki/languages/cute-dsl.md:15-15](), [wiki/languages/cute-dsl.md:91-93]().

## Core Abstractions and SM100 MMA Atoms

The DSL provides "atoms" that represent the underlying `tcgen05` hardware instructions. These atoms handle the complexity of the single-thread issuance model required by Blackwell [wiki/languages/cute-dsl.md:17-29]().

| Atom | Configuration | Description |
| :--- | :--- | :--- |
| `SM100_MMA_F16BF16_SS` | 1-SM (128x256x16) | Standard MMA with inputs from Shared Memory (SS) |
| `SM100_MMA_F16BF16_SS_2SM` | 2-SM (256x256x16) | Cooperative MMA across two SMs in a cluster |

Accumulators for these atoms are automatically managed in **TMEM**, Blackwell's dedicated 256KB tensor memory [wiki/languages/cute-dsl.md:25-25]().

### Data Flow: Global to TMEM
The following diagram illustrates how CuTe DSL entities coordinate the movement of data from Global Memory (HBM) through Shared Memory (SMEM) into the Tensor Cores and TMEM.

**CuTe DSL Data Movement Pipeline**
```mermaid
graph TD
    subgraph "Global Memory (HBM)"
        [GlobalTensor] --> [TMADescriptor]
    end

    subgraph "Shared Memory (SMEM)"
        [TMADescriptor] -- "SM100_TMA_LOAD_2D" --> [SmemLayout]
    end

    subgraph "Compute (SM100)"
        [SmemLayout] -- "SM100_MMA_Atom" --> [TMEM_Locale]
        [TMEM_Locale] -- "copy() / tcgen05.ld" --> [RegTensor]
    end

    subgraph "Output"
        [RegTensor] -- "store_global" --> [C_Matrix]
    end

    [make_tma_copy] -.-> [TMADescriptor]
    [make_tmem_ptr] -.-> [TMEM_Locale]
```
Sources: [wiki/languages/cute-dsl.md:31-58](), [wiki/languages/cute-dsl.md:63-87]()

## TMEM Management

In CuTe DSL, TMEM is treated as a first-class "locale" similar to shared memory or registers. Developers use `make_tmem_ptr` to define tensors residing in this space [wiki/languages/cute-dsl.md:31-38]().

*   **Allocation**: Managed via `alloc_tmem(cols)` and `dealloc_tmem(ptr)`. This explicitly reserves space in the 128-row x 512-column TMEM grid [wiki/languages/cute-dsl.md:74-86]().
*   **Access**: The `copy(tmem_tensor, reg_tensor)` function lowers to `tcgen05.ld` PTX instructions to move data from TMEM to registers for the epilogue [wiki/languages/cute-dsl.md:40-42]().

## Warp-Specialized Pipeline

The DSL encourages a **Warp-Specialized** architecture where different warps within a CTA (Concurrent Thread Array) take on distinct roles. This is typically implemented using the `@cute_kernel` decorator [wiki/languages/cute-dsl.md:60-63]().

### Warp Roles in SM100
1.  **TMA Producer (Warp 0)**: Issues `SM100_TMA_LOAD_2D` commands to bring data from global memory to SMEM and signals completion via `mbarrier` [wiki/languages/cute-dsl.md:65-70]().
2.  **MMA Consumer (Warp 1)**: Waits on the `mbarrier`, performs a `fence_after_thread_sync`, and executes the `mma` atom using SMEM inputs and TMEM accumulators [wiki/languages/cute-dsl.md:72-78]().
3.  **Epilogue (Warps 2+)**: Loads final results from TMEM into registers and stores them to global memory [wiki/languages/cute-dsl.md:81-86]().

**Entity Mapping: Python DSL to Hardware**
```mermaid
graph LR
    subgraph "CuTe DSL Python"
        A["@cute_kernel"]
        B["SM100_TMA_LOAD_2D"]
        C["SM100_MMA_F16BF16_SS"]
        D["alloc_tmem()"]
    end

    subgraph "SM100 Hardware / PTX"
        E["CTA Execution"]
        F["cp.async.bulk.tensor"]
        G["tcgen05.mma"]
        H["tcgen05.alloc"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```
Sources: [wiki/languages/cute-dsl.md:63-87](), [sources/docs/cutlass-changelog-sm100.md:115-121]()

## NvFP4 and Specialized Schedules

For narrow-precision formats like NvFP4, the DSL utilizes specialized CUTLASS schedules. A prominent example is the `KernelPtrArrayTmaWarpSpecialized1SmNvf4Sm100` schedule used in SGLang for MoE (Mixture of Experts) kernels [artifacts/kernels/nvfp4-gemm/full/blackwell-cutlass-schedules-and-tma.cu:9-14]().

Key features of this schedule include:
*   **Dedicated FP4 Roles**: Specific warp roles for loading FP4 data and dequantizing to FP16/BF16 [artifacts/kernels/nvfp4-gemm/full/blackwell-cutlass-schedules-and-tma.cu:13-14]().
*   **1 SM Grouping**: Processes multiple experts per SM, which is optimal for the variable expert sizes found in MoE workloads [artifacts/kernels/nvfp4-gemm/full/blackwell-cutlass-schedules-and-tma.cu:17-18]().
*   **TMA Alignment**: Enforces strict 128-byte alignment for blockscale offsets [artifacts/kernels/nvfp4-gemm/full/blackwell-cutlass-schedules-and-tma.cu:23-24]().

## Implementation Reference

The authoritative learning path for CuTe DSL is the `tutorial_gemm` series provided in CUTLASS PR-3106. These examples demonstrate the progression from basic GEMM to advanced Blackwell features [wiki/languages/cute-dsl.md:99-113]().

| File Path | Feature Demonstrated |
| :--- | :--- |
| `.../tutorial_gemm/fp16_gemm_1.py` | 2-SM Cooperative MMA + TMA Multicast [wiki/languages/cute-dsl.md:104-104]() |
| `.../tutorial_gemm/fp16_gemm_2.py` | Warp Specialization (Producer/Consumer/Epilogue) [wiki/languages/cute-dsl.md:105-105]() |
| `.../tutorial_gemm/fp16_gemm_4.py` | Dynamic Clusters and Preferred Shapes [wiki/languages/cute-dsl.md:107-107]() |
| `.../tutorial_gemm/fp16_gemm_6.py` | Programmatic Dependent Launch (PDL) [wiki/languages/cute-dsl.md:109-109]() |
| `.../arch/clc.py` | Cluster Launch Control (CLC) Python bindings [wiki/languages/cute-dsl.md:111-111]() |

Sources:
- [wiki/languages/cute-dsl.md:1-119]()
- [artifacts/kernels/nvfp4-gemm/full/blackwell-cutlass-schedules-and-tma.cu:1-25]()
- [sources/docs/cutlass-changelog-sm100.md:92-95]()

---

# Page: CUDA C++ & PTX (SM100)

# CUDA C++ & PTX (SM100)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artifacts/blogs/colfax-cutlass-blackwell/MANIFEST.yaml](artifacts/blogs/colfax-cutlass-blackwell/MANIFEST.yaml)
- [artifacts/blogs/colfax-cutlass-blackwell/code/01-tmem-allocation-tcgen05-mma-single-thread-launch.cu](artifacts/blogs/colfax-cutlass-blackwell/code/01-tmem-allocation-tcgen05-mma-single-thread-launch.cu)
- [artifacts/blogs/colfax-cutlass-blackwell/code/02-tmem-load-into-registers-for-epilogue.cu](artifacts/blogs/colfax-cutlass-blackwell/code/02-tmem-load-into-registers-for-epilogue.cu)
- [artifacts/blogs/colfax-cutlass-blackwell/code/03-cutlass-mma-atom-wrapping.cpp](artifacts/blogs/colfax-cutlass-blackwell/code/03-cutlass-mma-atom-wrapping.cpp)
- [artifacts/blogs/colfax-cutlass-blackwell/code/PROVENANCE.yaml](artifacts/blogs/colfax-cutlass-blackwell/code/PROVENANCE.yaml)
- [artifacts/blogs/deepgemm/MANIFEST.yaml](artifacts/blogs/deepgemm/MANIFEST.yaml)
- [artifacts/blogs/deepgemm/code/01-nc-128-cuda-core-promotion-hopper-sm90.cpp](artifacts/blogs/deepgemm/code/01-nc-128-cuda-core-promotion-hopper-sm90.cpp)
- [artifacts/blogs/deepgemm/code/02-sm100-path-tcgen05-mma-with-ue8m0-block-scaling.cpp](artifacts/blogs/deepgemm/code/02-sm100-path-tcgen05-mma-with-ue8m0-block-scaling.cpp)
- [artifacts/blogs/deepgemm/code/03-moe-grouped-gemm-launch.cpp](artifacts/blogs/deepgemm/code/03-moe-grouped-gemm-launch.cpp)
- [artifacts/blogs/deepgemm/code/PROVENANCE.yaml](artifacts/blogs/deepgemm/code/PROVENANCE.yaml)
- [sources/docs/nvidia-ptx-isa-sm100.md](sources/docs/nvidia-ptx-isa-sm100.md)
- [wiki/hardware/tcgen05-mma.md](wiki/hardware/tcgen05-mma.md)
- [wiki/hardware/tmem.md](wiki/hardware/tmem.md)
- [wiki/languages/cuda-cpp.md](wiki/languages/cuda-cpp.md)
- [wiki/languages/ptx-sm100.md](wiki/languages/ptx-sm100.md)
- [wiki/migration/register-to-tmem.md](wiki/migration/register-to-tmem.md)
- [wiki/migration/wgmma-to-tcgen05.md](wiki/migration/wgmma-to-tcgen05.md)

</details>



This page provides a technical guide to developing high-performance kernels for the Blackwell (SM100) architecture using CUDA C++ and inline PTX. It covers the fundamental shift from Hopper's warpgroup-coordinated execution to Blackwell's single-thread issuance model, the management of Tensor Memory (TMEM), and the use of the `tcgen05` (Tensor Core Generation 05) instruction set.

## Architectural Overview: SM90 vs. SM100

The transition from Hopper (SM90) to Blackwell (SM100) introduces several breaking changes in the execution model and memory hierarchy.

| Feature | Hopper (SM90) | Blackwell (SM100) |
| :--- | :--- | :--- |
| **MMA Instruction** | `wgmma.mma_async` | `tcgen05.mma` |
| **Issuing Entity** | Warpgroup (128 threads) | Single Thread |
| **Accumulator Storage** | Registers (RF) | Tensor Memory (TMEM) |
| **A/B Operand Source** | SMEM or Registers | Shared Memory (SMEM) only |
| **Synchronization** | `wgmma.wait_group` | `tcgen05.fence` + `mbarrier` |

### Data Flow: SMEM to TMEM
The diagram below illustrates the simplified data flow in SM100 where Tensor Cores consume data directly from SMEM descriptors and accumulate results into TMEM.

**Blackwell MMA Data Flow**
```mermaid
graph LR
    subgraph SMEM ["Shared Memory (128B Swizzle)"]
        A_desc["Operand A Desc"]
        B_desc["Operand B Desc"]
    end

    subgraph TC ["Tensor Core (tcgen05)"]
        MMA["tcgen05.mma"]
    end

    subgraph TMEM ["Tensor Memory (256KB)"]
        Acc["Accumulator Rows"]
    end

    subgraph RF ["Register File"]
        Regs["Epilogue Registers"]
    end

    A_desc --> MMA
    B_desc --> MMA
    MMA --> Acc
    Acc -- "tcgen05.ld" --> Regs
```
Sources: [wiki/hardware/tcgen05-mma.md:24-34](), [wiki/hardware/tmem.md:20-32](), [sources/docs/nvidia-ptx-isa-sm100.md:46-60]()

## Tensor Memory (TMEM) Management

TMEM is a 256KB dedicated memory space per SM, organized as 128 rows by 512 columns of 32-bit elements [wiki/hardware/tmem.md:26-32](). Unlike registers, TMEM must be explicitly allocated and deallocated.

### Allocation and Lifecycle
TMEM allocation is CTA-scoped. Typically, thread 0 issues the `tcgen05.alloc` instruction, and the resulting base address is broadcast via shared memory [wiki/hardware/tmem.md:75-90]().

```cuda
// Allocate TMEM columns
__device__ uint32_t tmem_alloc_cta(uint32_t* smem_tmem_addr, uint32_t num_cols) {
    if (threadIdx.x == 0) {
        uint32_t smem_addr = static_cast<uint32_t>(__cvta_generic_to_shared(smem_tmem_addr));
        asm volatile(
            "tcgen05.alloc.cta_group::1.sync.aligned.shared::cta.b32 [%0], %1;"
            :: "r"(smem_addr), "r"(num_cols)
        );
    }
    __syncthreads();
    return *smem_tmem_addr;
}
```
Sources: [wiki/languages/cuda-cpp.md:19-33](), [wiki/hardware/tmem.md:101-112]()

**Warning**: TMEM must be deallocated using `tcgen05.dealloc` before kernel exit to prevent memory leaks that can hang subsequent persistent kernels [wiki/hardware/tmem.md:114-115]().

## tcgen05 MMA Instructions

The `tcgen05.mma` instruction is issued by a **single thread** (usually lane 0 of warp 0 or 1) rather than a whole warpgroup [wiki/hardware/tcgen05-mma.md:73-78]().

### Precision and Shapes
Blackwell supports various precisions, including the new NVFP4 and block-scaled formats [sources/docs/nvidia-ptx-isa-sm100.md:37-45]().

| Precision | 1-SM Shape (M x N x K) | 2-SM Shape (Cooperative) |
| :--- | :--- | :--- |
| FP16/BF16 | 128 x 256 x 16 | 256 x 256 x 16 |
| TF32 | 128 x 256 x 8 | 256 x 256 x 8 |
| FP8/FP6/FP4 | 128 x 256 x 32 | 256 x 256 x 32 |
| NVFP4 | 128 x 256 x 64 | 256 x 256 x 64 |

Sources: [wiki/hardware/tcgen05-mma.md:51-70](), [sources/docs/nvidia-ptx-isa-sm100.md:35-45]()

### Inline Assembly Pattern
A standard MMA accumulation loop in CUDA C++:

```cuda
__device__ void tcgen05_mma_accumulate(uint32_t tmem_addr, uint64_t desc_a, uint64_t desc_b) {
    if (threadIdx.x == 0) {
        asm volatile(
            "tcgen05.mma.cta_group::1.kind::f16 [%0], %1, %2, %3, 1;" // 1 = accumulate
            :: "r"(tmem_addr), "l"(desc_a), "l"(desc_b), "r"(0)
        );
    }
}
```
Sources: [wiki/hardware/tcgen05-mma.md:144-160](), [wiki/languages/cuda-cpp.md:37-46]()

## Synchronization and Fences

Blackwell uses a fence-based synchronization model. Fences are mandatory to ensure MMA results are visible to the SM before they are read into registers for the epilogue [wiki/hardware/tcgen05-mma.md:162-165]().

*   `tcgen05.fence::before_thread_sync`: Used before a `__syncthreads()` to ensure all TMEM writes from preceding MMAs are complete [wiki/hardware/tcgen05-mma.md:172-175]().
*   `tcgen05.fence::after_thread_sync`: Used after a `__syncthreads()` before starting new TMEM-dependent operations [wiki/hardware/tcgen05-mma.md:185-186]().

Sources: [wiki/hardware/tcgen05-mma.md:166-186](), [wiki/languages/ptx-sm100.md:38-40]()

## Memory-Side Operations

### TMA (Tensor Memory Accelerator)
Blackwell enhances TMA with support for 128-byte swizzling, which is mandatory for `tcgen05` SMEM descriptors [wiki/migration/wgmma-to-tcgen05:130-132]().

```ptx
// TMA load: global -> shared memory with mbarrier
cp.async.bulk.tensor.2d.shared::cluster.global.tile.mbarrier::complete_tx::bytes
    [smem_ptr], [tensorMap, {x, y}], [mbarrier];
```
Sources: [wiki/languages/ptx-sm100.md:78-81](), [sources/docs/nvidia-ptx-isa-sm100.md:113-118]()

### Cache Control
For memory-bound kernels, PTX provides explicit cache qualifiers to manage L1 residency [wiki/languages/ptx-sm100.md:55-66]().

*   `.L1::no_allocate`: For streaming data that should not pollute L1.
*   `.L1::evict_last`: For data with high temporal reuse.

Sources: [wiki/languages/ptx-sm100.md:58-62](), [sources/docs/nvidia-ptx-isa-sm100.md:175-189]()

## Warp Specialization & Roles

Efficient Blackwell kernels typically adopt a warp-specialized model where different warps handle TMA production, MMA consumption, and the epilogue [wiki/languages/cuda-cpp.md:92-110]().

**Warp Role Assignment**
```mermaid
graph TD
    subgraph CTA ["CTA (e.g., 256 threads)"]
        W0["Warp 0: TMA Producer"]
        W1["Warp 1: MMA Consumer"]
        W2_7["Warps 2-7: Epilogue/Math"]
    end

    W0 -- "cp.async.bulk" --> SMEM["Shared Memory"]
    SMEM -- "mbarrier" --> W1
    W1 -- "tcgen05.mma" --> TMEM["Tensor Memory"]
    TMEM -- "tcgen05.ld" --> W2_7
    W2_7 -- "st.global" --> GMEM["Global Memory"]
```
Sources: [wiki/languages/cuda-cpp.md:95-109](), [wiki/hardware/tcgen05-mma.md:191-205]()

## Migration from Hopper (SM90)

The primary migration path involves replacing `wgmma` with `tcgen05` and moving accumulators from registers to TMEM. This significantly reduces register pressure, often allowing occupancy to increase from 1-2 CTAs to 4-8 CTAs per SM [wiki/migration/register-to-tmem.md:74-96]().

### Key Migration Steps:
1.  **Remove `ldmatrix`**: `tcgen05` reads directly from SMEM via descriptors [wiki/migration/wgmma-to-tcgen05:189-206]().
2.  **Update Swizzle**: Shift from 64-byte to 128-byte SMEM swizzling [wiki/migration/wgmma-to-tcgen05:33]().
3.  **Implement TMEM Lifecycle**: Add explicit `alloc` and `dealloc` calls [wiki/migration/wgmma-to-tcgen05:113-124]().
4.  **Batch Epilogue**: Since TMEM is read via `tcgen05.ld` into registers, the epilogue can process data in small batches (e.g., 4x FP32) to maintain a low register footprint [wiki/migration/register-to-tmem.md:188-196]().

Sources: [wiki/migration/wgmma-to-tcgen05.md:27-39](), [wiki/migration/register-to-tmem.md:144-160](), [artifacts/blogs/colfax-cutlass-blackwell/code/02-tmem-load-into-registers-for-epilogue.cu:6-13]()

---

# Page: Triton on Blackwell (3.6+)

# Triton on Blackwell (3.6+)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artifacts/prs/sglang/PR-21780/PROVENANCE.yaml](artifacts/prs/sglang/PR-21780/PROVENANCE.yaml)
- [artifacts/prs/sglang/PR-21780/key-files/python/sglang/check_env.py](artifacts/prs/sglang/PR-21780/key-files/python/sglang/check_env.py)
- [artifacts/prs/sglang/PR-21780/key-files/python/sglang/cli/killall.py](artifacts/prs/sglang/PR-21780/key-files/python/sglang/cli/killall.py)
- [artifacts/prs/sglang/PR-21780/key-files/python/sglang/srt/server_args.py](artifacts/prs/sglang/PR-21780/key-files/python/sglang/srt/server_args.py)
- [artifacts/prs/sglang/PR-21780/key-files/python/sglang/srt/utils/common.py](artifacts/prs/sglang/PR-21780/key-files/python/sglang/srt/utils/common.py)
- [artifacts/prs/vllm/PR-34597/PROVENANCE.yaml](artifacts/prs/vllm/PR-34597/PROVENANCE.yaml)
- [artifacts/prs/vllm/PR-34597/diff.patch](artifacts/prs/vllm/PR-34597/diff.patch)
- [artifacts/prs/vllm/PR-34597/key-files/vllm/v1/attention/backends/mla/triton_mla.py](artifacts/prs/vllm/PR-34597/key-files/vllm/v1/attention/backends/mla/triton_mla.py)
- [artifacts/prs/vllm/PR-34597/key-files/vllm/v1/attention/ops/triton_decode_attention.py](artifacts/prs/vllm/PR-34597/key-files/vllm/v1/attention/ops/triton_decode_attention.py)
- [data/tool-versions.yaml](data/tool-versions.yaml)
- [data/triton-3.6-evidence.md](data/triton-3.6-evidence.md)
- [data/triton-universe.yaml](data/triton-universe.yaml)
- [data/version-claims.yaml](data/version-claims.yaml)
- [sources/prs/sglang/PR-20305.md](sources/prs/sglang/PR-20305.md)
- [sources/prs/vllm/PR-34597.md](sources/prs/vllm/PR-34597.md)
- [wiki/languages/triton-blackwell.md](wiki/languages/triton-blackwell.md)

</details>



This page documents the support for NVIDIA Blackwell (SM100) architecture in Triton 3.6 and later. It covers the transition from Hopper-style lowering to native Blackwell instructions, including the use of `tcgen05` Tensor Core instructions, Tensor Memory (TMEM), and the Gluon frontend for advanced cluster-level features.

## Overview

Starting with Triton 3.6 (released `2026-01-21`), the compiler introduced native Blackwell lowering paths [data/tool-versions.yaml:21-22](). This represents a significant shift from the Triton 3.5 era, where the compiler generated Hopper-style `wgmma` instructions even when running on Blackwell hardware [wiki/languages/triton-blackwell.md:23-23]().

### When to Use Triton on Blackwell
*   **Memory-bound kernels**: Where bandwidth, not compute, is the primary bottleneck [wiki/languages/triton-blackwell.md:27-27]().
*   **Rapid Prototyping**: Triton's compilation speed and Python-centric workflow allow for faster iteration than C++-based CuTe/CUTLASS [wiki/languages/triton-blackwell.md:26-26]().
*   **Linear/Sparse Attention**: Kernels like GatedDeltaNet and NSA benefit from Triton's flexible grid scheduling [wiki/languages/triton-blackwell.md:28-28]().
*   **Block-scaled Matmuls**: Native support for NVFP4/MXFP families via `tl.dot_scaled` [wiki/languages/triton-blackwell.md:29-29]().

### Performance Comparison
While Triton 3.6+ provides native SM100 support, hand-tuned CUTLASS kernels still maintain a performance lead for compute-bound production workloads. For example, a CUTLASS `tcgen05_mla` backend was measured to be approximately 27% faster than the Triton MLA decode baseline on Blackwell [wiki/languages/triton-blackwell.md:33-33]().

Sources: [wiki/languages/triton-blackwell.md:21-35](), [data/tool-versions.yaml:19-33]()

---

## Architecture and Lowering Paths

The Triton 3.6 backend implements a specialized dialect (`ttng`) and lowering infrastructure to target the unique features of the SM100 architecture.

### Lowering Flow: Language to Hardware
The following diagram illustrates how different Triton frontend surfaces map to Blackwell hardware features.

**Triton-to-SM100 Mapping**
```mermaid
graph TD
    subgraph Frontend ["Triton Frontend Surfaces"]
        A["tl.dot(..., warp_specialize=True)"]
        B["tl.dot_scaled (NVFP4/MXFP)"]
        C["Gluon (gl.warp_specialize)"]
        D["tl.dot (Standard)"]
    end

    subgraph Dialect ["ttng Dialect Ops"]
        E["ttng.tc_gen5_mma"]
        F["ttng.tc_gen5_mma_scaled"]
        G["ttng.tmem_alloc / tmem_copy"]
    end

    subgraph Hardware ["SM100 Hardware Features"]
        H["tcgen05 MMA"]
        I["TMEM (Tensor Memory)"]
        J["TMA (Tensor Memory Accelerator)"]
        K["2-CTA Clusters (Gluon)"]
    end

    A --> E
    A --> J
    B --> F
    C --> K
    E --> H
    F --> H
    E --> I
    F --> I
    G --> I
    D -.->|"needs-verification"| H
```
Sources: [data/triton-3.6-evidence.md:7-32](), [wiki/languages/triton-blackwell.md:40-47]()

### Key Lowering Surfaces

| Surface | Blackwell Mechanism | Evidence / PRs |
| :--- | :--- | :--- |
| **Warp-Specialize** | TMA + `tcgen05` + TMEM | `#8262`, `#7826`, `#8009` [data/triton-3.6-evidence.md:15-15]() |
| **Block-Scaled** | `tcgen05.mma.scaled` | `#8393`, `#8564`, `#8658` [data/triton-3.6-evidence.md:25-25]() |
| **Gluon (Multi-CTA)** | 2-CTA Clusters | `#8644`, `#8653`, `#8645` [data/triton-3.6-evidence.md:30-30]() |

Sources: [data/triton-3.6-evidence.md:13-32](), [wiki/languages/triton-blackwell.md:40-47]()

---

## Implementation Details

### tcgen05 and TMEM Semantics
Unlike previous generations where accumulators were stored in the General Purpose Register (GPR) file, Blackwell uses **Tensor Memory (TMEM)** for MMA accumulation. Triton 3.6 models this using TMEM-token semantics within the `ttng` dialect [data/triton-3.6-evidence.md:24-24]().

*   **TMEM Management**: The compiler handles `ttng.tmem_alloc` and `ttng.tmem_copy` to move data between Shared Memory (SMEM) and TMEM [data/triton-3.6-evidence.md:24-25]().
*   **Instruction Issuance**: Lowering targets the `tcgen05` instruction set, which utilizes a single-thread issuance model for MMA operations [data/triton-3.6-evidence.md:4-4]().

### Warp Specialization
Triton implements Blackwell warp specialization via `tl.range(..., warp_specialize=True)`. This path is explicitly tied to Blackwell-native lowering and is the primary mechanism for utilizing the Tensor Memory Accelerator (TMA) for asynchronous data movement [data/triton-3.6-evidence.md:14-14]().

### Gluon Frontend
Gluon provides the most explicit control over Blackwell features. It supports:
*   `gl.warp_specialize` for role-based execution [data/triton-3.6-evidence.md:28-29]().
*   `num_ctas` for configuring CTA clusters, including initial support for 2-CTA groups [data/triton-3.6-evidence.md:29-30]().

Sources: [data/triton-3.6-evidence.md:4-32](), [wiki/languages/triton-blackwell.md:42-46]()

---

## Production Evidence and Adoption

Tracked downstream repositories have begun integrating Triton 3.6+ to enable Blackwell-specific optimizations.

### Case Study: vLLM MLA Decode
In `pr-vllm-34597`, vLLM added FP8 KV cache support for its Triton-based MLA (Multi-Head Latent Attention) decode kernel specifically for SM100 [sources/prs/vllm/PR-34597.md:11-16]().

**vLLM Triton MLA Implementation**
```mermaid
graph LR
    subgraph vLLM_Ops ["vLLM Triton Ops"]
        A["triton_decode_attention.py"]
    end
    
    subgraph Kernel_Logic ["@triton.jit Logic"]
        B["tl.dot(q, k)"]
        C["tl.dot(qpe, kpe)"]
        D["acc += tl.dot(p, v)"]
    end

    subgraph Platform ["Target Platform"]
        E["sm100 (Blackwell)"]
    end

    A --> B
    A --> C
    A --> D
    B & C & D --> E
```
Sources: [wiki/languages/triton-blackwell.md:49-49](), [sources/prs/vllm/PR-34597.md:30-33]()

The kernel modifies `@triton.jit`-decorated functions in `vllm/v1/attention/ops/triton_decode_attention.py` [artifacts/prs/vllm/PR-34597/key-files/vllm/v1/attention/ops/triton_decode_attention.py:53-60]() and threads `k_scale` and `v_scale` through the launch path to support FP8 dequantization [sources/prs/vllm/PR-34597.md:41-43]().

### Ecosystem Routing
Despite native support, production routing often favors specialized libraries for compute-bound kernels:
*   **SGLang**: Changed the default Blackwell datacenter multimodal attention from `triton_attn` to `fa4` (FlashAttention-4) [data/triton-3.6-evidence.md:37-37]().
*   **SGLang**: Set TRT-LLM kernels as the default for Blackwell in certain configurations [data/triton-3.6-evidence.md:37-37]().

Sources: [data/triton-3.6-evidence.md:36-39](), [wiki/languages/triton-blackwell.md:32-34]()

---

# Page: Migration Guides (Hopper → Blackwell)

# Migration Guides (Hopper → Blackwell)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wiki/hardware/tcgen05-mma.md](wiki/hardware/tcgen05-mma.md)
- [wiki/hardware/tmem.md](wiki/hardware/tmem.md)
- [wiki/languages/cuda-cpp.md](wiki/languages/cuda-cpp.md)
- [wiki/languages/ptx-sm100.md](wiki/languages/ptx-sm100.md)
- [wiki/migration/register-to-tmem.md](wiki/migration/register-to-tmem.md)
- [wiki/migration/wgmma-to-tcgen05.md](wiki/migration/wgmma-to-tcgen05.md)

</details>



This section provides high-level overviews of the primary architectural shifts required when porting high-performance kernels from the NVIDIA Hopper (SM90) architecture to the Blackwell (SM100) architecture. The migration is characterized by a move from warpgroup-coordinated register operations to single-thread-issued operations using dedicated Tensor Memory (TMEM).

### Architectural Shift Overview

The transition from Hopper to Blackwell represents a fundamental change in the GPU's execution model for matrix operations. While Hopper introduced `wgmma` to coordinate 128 threads for a single MMA instruction, Blackwell's `tcgen05` (Tensor Core Generation 05) returns to a single-thread issuance model, offloading the coordination and storage to hardware and TMEM [wiki/hardware/tcgen05-mma.md:21-34]().

Title: Architectural Evolution: Hopper vs. Blackwell
```mermaid
graph LR
    subgraph "Hopper (SM90)"
        H_Iss["Warpgroup Issuance (128 threads)"]
        H_Reg["Register Accumulators (High Pressure)"]
        H_Sync["wgmma.wait_group (Barrier-based)"]
        H_LD["ldmatrix (SMEM to Reg)"]
        
        H_Iss --> H_LD
        H_LD --> H_Reg
        H_Reg --> H_Sync
    end

    subgraph "Blackwell (SM100)"
        B_Iss["Single Thread Issuance"]
        B_TMEM["Tensor Memory (TMEM) Accumulators"]
        B_Fence["tcgen05.fence (Async Fence)"]
        B_Direct["Direct SMEM Access (No ldmatrix)"]
        
        B_Iss --> B_Direct
        B_Direct --> B_TMEM
        B_TMEM --> B_Fence
    end

    H_Iss -. "Migration" .-> B_Iss
    H_Reg -. "Migration" .-> B_TMEM
```
Sources: [wiki/hardware/tcgen05-mma.md:21-34](), [wiki/migration/wgmma-to-tcgen05.md:18-26]()

---

### [7.1] wgmma → tcgen05 Migration

The migration from `wgmma.mma_async` to `tcgen05.mma` is the most significant change for compute-bound kernels [wiki/migration/wgmma-to-tcgen05.md:18-20](). Key changes include:

*   **Issuing Model**: Moving from a 128-thread warpgroup requirement to a single thread (typically `lane 0` of `warp 0`) issuing the instruction [wiki/hardware/tcgen05-mma.md:71-78]().
*   **Direct SMEM Access**: Blackwell eliminates the need for `ldmatrix` instructions; the `tcgen05.mma` instruction reads operands directly from Shared Memory (SMEM) using 64-bit descriptors [wiki/migration/wgmma-to-tcgen05.md:205-210]().
*   **128-Byte Swizzling**: Unlike Hopper's 64-byte swizzling, Blackwell's `tcgen05` requires mandatory 128-byte SMEM swizzling (`CU_TENSOR_MAP_SWIZZLE_128B`) to match the hardware's access patterns [wiki/migration/wgmma-to-tcgen05.md:33-33]().
*   **Synchronization**: Replacing `wgmma.wait_group` with `tcgen05.fence::before_thread_sync` to ensure MMA results are visible in TMEM before the epilogue begins [wiki/hardware/tcgen05-mma.md:166-176]().

For a detailed step-by-step guide and side-by-side code comparisons, see **[wgmma → tcgen05 Migration](#7.1)** (link to child page).

Sources: [wiki/hardware/tcgen05-mma.md:71-78](), [wiki/hardware/tcgen05-mma.md:166-176](), [wiki/migration/wgmma-to-tcgen05.md:18-40]()

---

### [7.2] Register Accumulators → TMEM Migration

On Hopper, the large register footprint required for MMA accumulators (e.g., 128 registers per thread for a 64x256 tile) often limited occupancy to 1 or 2 CTAs per SM [wiki/migration/register-to-tmem.md:27-46](). Blackwell solves this by introducing **Tensor Memory (TMEM)**.

*   **TMEM Capacity**: Each SM provides 256KB of TMEM, organized as 128 rows (mapped to warp lanes) and 512 columns (32-bit elements) [wiki/hardware/tmem.md:22-32]().
*   **Explicit Management**: TMEM must be explicitly allocated using `tcgen05.alloc` and deallocated using `tcgen05.dealloc` [wiki/hardware/tmem.md:67-68](). Failure to deallocate results in memory leaks and kernel hangs [wiki/hardware/tmem.md:114-114]().
*   **Register Relief**: By offloading accumulators to TMEM, the register budget per thread drops from ~174 to ~29, significantly improving occupancy and providing headroom for complex epilogues (bias, activations, quantization) [wiki/migration/register-to-tmem.md:77-96]().

For details on the TMEM lifecycle, column addressing, and occupancy improvements, see **[Register Accumulators → TMEM Migration](#7.2)** (link to child page).

Title: TMEM Data Flow and Code Entities
```mermaid
graph TD
    subgraph "Global Memory"
        GMEM["GMEM (Data)"]
    end

    subgraph "Shared Memory (SMEM)"
        TMA_Desc["CUtensorMap (128B Swizzle)"]
        SMEM_Buf["SMEM Buffers"]
    end

    subgraph "Tensor Memory (TMEM)"
        TMEM_Alloc["tcgen05.alloc"]
        TMEM_Acc["TMEM Accumulator (256KB)"]
        TMEM_Dealloc["tcgen05.dealloc"]
    end

    subgraph "Registers"
        Reg_Epilogue["Epilogue Regs (Low Pressure)"]
    end

    GMEM -- "cp.async.bulk.tensor" --> SMEM_Buf
    SMEM_Buf -- "tcgen05.mma (desc_a, desc_b)" --> TMEM_Acc
    TMEM_Acc -- "tcgen05.ld" --> Reg_Epilogue
    Reg_Epilogue -- "STG" --> GMEM
    
    TMEM_Alloc -. "Lifecycle" .-> TMEM_Acc
    TMEM_Acc -. "Lifecycle" .-> TMEM_Dealloc
```
Sources: [wiki/hardware/tmem.md:22-32](), [wiki/hardware/tmem.md:67-114](), [wiki/migration/register-to-tmem.md:144-161](), [wiki/languages/ptx-sm100.md:20-43]()

---

### Key Instruction Mapping Reference

| Feature | Hopper (SM90) | Blackwell (SM100) |
| :--- | :--- | :--- |
| **MMA Instruction** | `wgmma.mma_async` | `tcgen05.mma` |
| **Accumulator Location** | Registers | TMEM |
| **Issuance Scope** | Warpgroup (128 threads) | Single Thread |
| **Operand Source** | SMEM / Registers | SMEM Only |
| **SMEM Swizzle** | 64-byte | 128-byte (Mandatory) |
| **Sync Primitive** | `wgmma.wait_group` | `tcgen05.fence` |
| **TMEM Management** | N/A | `tcgen05.alloc` / `dealloc` |

Sources: [wiki/hardware/tcgen05-mma.md:26-34](), [wiki/migration/wgmma-to-tcgen05.md:18-25]()

---

# Page: wgmma → tcgen05 Migration

# wgmma → tcgen05 Migration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/tags.yaml](data/tags.yaml)
- [sources/blogs/colfax-cutlass-blackwell.md](sources/blogs/colfax-cutlass-blackwell.md)
- [sources/blogs/deepgemm.md](sources/blogs/deepgemm.md)
- [sources/blogs/flash-attention-4.md](sources/blogs/flash-attention-4.md)
- [sources/blogs/flashmla.md](sources/blogs/flashmla.md)
- [sources/blogs/gated-delta-net.md](sources/blogs/gated-delta-net.md)
- [sources/blogs/tcgen05-tutorial.md](sources/blogs/tcgen05-tutorial.md)
- [sources/blogs/yue-nvfp4-hackathon.md](sources/blogs/yue-nvfp4-hackathon.md)
- [sources/docs/nvidia-cutlass-blackwell.md](sources/docs/nvidia-cutlass-blackwell.md)
- [wiki/hardware/tcgen05-mma.md](wiki/hardware/tcgen05-mma.md)
- [wiki/hardware/tmem.md](wiki/hardware/tmem.md)
- [wiki/languages/cuda-cpp.md](wiki/languages/cuda-cpp.md)
- [wiki/languages/ptx-sm100.md](wiki/languages/ptx-sm100.md)
- [wiki/migration/register-to-tmem.md](wiki/migration/register-to-tmem.md)
- [wiki/migration/wgmma-to-tcgen05.md](wiki/migration/wgmma-to-tcgen05.md)

</details>



The migration from Hopper's `wgmma` to Blackwell's `tcgen05` (also known as UMMA) represents the most significant architectural shift for compute-bound kernels on the SM100 platform. This guide details the transition from warpgroup-coordinated, register-accumulating MMA to single-thread issued, Tensor Memory (TMEM) accumulating MMA.

## Overview of Architectural Changes

The shift from `wgmma` to `tcgen05` simplifies the programming model while moving the bottleneck from register pressure to TMEM capacity.

| Feature | Hopper `wgmma` (SM90) | Blackwell `tcgen05` (SM100) |
| :--- | :--- | :--- |
| **Issuing Scope** | Warpgroup (4 warps, 128 threads) | Single thread (typically Warp 0, Lane 0) |
| **Accumulator** | Registers (High pressure) | Tensor Memory (TMEM, 256KB/SM) |
| **Operand A Source** | Registers or Shared Memory | Shared Memory Only |
| **Operand B Source** | Shared Memory | Shared Memory Only |
| **Data Loading** | `ldmatrix` to registers required | Direct from SMEM via descriptor |
| **Synchronization** | `wgmma.wait_group` | `tcgen05.fence` + `__syncthreads()` |

Sources: [wiki/hardware/tcgen05-mma.md:24-34](), [wiki/migration/wgmma-to-tcgen05.md:17-26]()

## Migration Checklist

To port a kernel from Hopper to Blackwell, follow these primary steps:
1.  **TMEM Lifecycle**: Implement `tcgen05.alloc` at CTA start and `tcgen05.dealloc` before exit [wiki/migration/wgmma-to-tcgen05.md:37-39]().
2.  **Remove `ldmatrix`**: `tcgen05` reads directly from SMEM; loading A into registers is no longer necessary [wiki/migration/wgmma-to-tcgen05.md:32-32]().
3.  **Update Swizzling**: Transition from 64-byte to mandatory 128-byte SMEM swizzling to avoid bank conflicts [wiki/migration/wgmma-to-tcgen05.md:33-33]().
4.  **Change Issuance**: Wrap the MMA call in a single-thread conditional (e.g., `if (threadIdx.x == 0)`) [wiki/hardware/tcgen05-mma.md:80-95]().
5.  **Fence Synchronization**: Replace `wgmma.commit/wait` with `tcgen05.fence::before_thread_sync` [wiki/hardware/tcgen05-mma.md:162-186]().

## Data Flow: Hopper vs. Blackwell

The following diagram illustrates the transition from the register-heavy Hopper pipeline to the TMEM-centric Blackwell pipeline.

### MMA Execution Pipeline Comparison
```mermaid
graph TD
    subgraph Hopper_SM90 ["Hopper (SM90)"]
        H_SMEM["Shared Memory"] --> H_LDM["ldmatrix (128 threads)"]
        H_LDM --> H_REGS["Registers (Accumulators)"]
        H_SMEM --> H_WGMMA["wgmma.mma_async"]
        H_REGS --> H_WGMMA
        H_WGMMA --> H_REGS
    end

    subgraph Blackwell_SM100 ["Blackwell (SM100)"]
        B_SMEM["Shared Memory (128B Swizzle)"] -- "Direct Access" --> B_TCGEN["tcgen05.mma (1 thread)"]
        B_TMEM["Tensor Memory (TMEM)"] <--> B_TCGEN
        B_TMEM -- "tcgen05.ld" --> B_EPI_REGS["Registers (Epilogue only)"]
    end

    H_REGS -- "High Pressure" --> H_LIMIT["Low Occupancy"]
    B_TMEM -- "Zero Reg Pressure" --> B_GAIN["High Occupancy"]
```
Sources: [wiki/migration/register-to-tmem.md:17-22](), [wiki/hardware/tcgen05-mma.md:24-34](), [wiki/migration/wgmma-to-tcgen05.md:172-206]()

## Implementation Details

### 1. TMEM Allocation and Addressing
Unlike registers, TMEM must be explicitly allocated. A single thread in the CTA performs the allocation, and the resulting base address is shared via SMEM [wiki/hardware/tmem.md:69-90]().

```cuda
// Blackwell TMEM Allocation
__shared__ uint32_t s_tmem_addr;
if (threadIdx.x == 0) {
    uint32_t smem_ptr = static_cast<uint32_t>(__cvta_generic_to_shared(&s_tmem_addr));
    asm volatile("tcgen05.alloc.cta_group::1.sync.aligned.shared::cta.b32 [%0], %1;" 
                 : : "r"(smem_ptr), "r"(num_cols));
}
__syncthreads();
```
Sources: [wiki/hardware/tmem.md:71-90](), [wiki/languages/cuda-cpp.md:20-33]()

### 2. Mandatory 128-Byte Swizzling
Blackwell's `tcgen05` requires 128-byte SMEM swizzling for optimal throughput. Using 64-byte swizzling (standard on Hopper) results in significant performance degradation or silent data corruption if descriptors are misaligned [wiki/migration/wgmma-to-tcgen05.md:33-33]().

```mermaid
graph LR
    subgraph Swizzle_Logic ["SMEM Swizzling (128B)"]
        A["Thread ID"] --> B["Row/Col Calculation"]
        B --> C["XOR Swizzle (col ^ ((row & 0x7) << 4))"]
        C --> D["128B Aligned SMEM Address"]
    end
    D --> E["tcgen05.mma Descriptor"]
```
Sources: [sources/blogs/tcgen05-tutorial.md:68-82](), [wiki/migration/wgmma-to-tcgen05.md:130-132]()

### 3. Synchronization Model
The `wgmma` model used a "commit and wait" approach. `tcgen05` uses a more asynchronous fence-based model. You must issue a `tcgen05.fence` before any thread attempts to read MMA results from TMEM via `tcgen05.ld` [wiki/hardware/tcgen05-mma.md:162-186]().

| Instruction | Purpose |
| :--- | :--- |
| `tcgen05.fence::before_thread_sync` | Ensures MMA is complete before `__syncthreads()` and subsequent TMEM reads. |
| `tcgen05.fence::after_thread_sync` | Ensures TMEM is ready for new MMA operations after a synchronization point. |

Sources: [wiki/hardware/tcgen05-mma.md:178-186](), [wiki/languages/ptx-sm100.md:38-40]()

## Common Pitfalls

*   **TMEM Leakage**: Failure to call `tcgen05.dealloc` before kernel exit will leak TMEM, eventually causing subsequent kernel launches to hang [wiki/hardware/tmem.md:114-114]().
*   **Warp Coordination**: Developers often forget that only **one** thread should issue the `tcgen05.mma`. If all threads in a warpgroup issue it (as in `wgmma`), the operation will be performed 128 times, leading to incorrect accumulation [wiki/hardware/tcgen05-mma.md:71-78]().
*   **Alignment**: TMEM addresses and SMEM descriptors must be aligned to 128-byte boundaries for `tcgen05` operations [wiki/languages/ptx-sm100.md:21-42]().

## Code Entity Map: Migration Path

This diagram maps Hopper-specific code entities to their Blackwell equivalents.

```mermaid
classDiagram
    class Hopper_SM90 {
        +wgmma_mma_async()
        +ldmatrix()
        +wgmma_wait_group()
        +float_acc_registers[]
    }
    class Blackwell_SM100 {
        +tcgen05_mma()
        +tcgen05_alloc()
        +tcgen05_fence()
        +tmem_addr_uint32
    }
    Hopper_SM90 --|> Blackwell_SM100 : "Migration"
    note for Hopper_SM90 "Warp-group Scope"
    note for Blackwell_SM100 "Single-thread Scope"

    Hopper_SM90 : wgmma.mma_async --> tcgen05.mma
    Hopper_SM90 : ldmatrix --> (Removed)
    Hopper_SM90 : wgmma.wait_group --> tcgen05.fence
    Hopper_SM90 : Registers --> TMEM
```
Sources: [wiki/migration/wgmma-to-tcgen05.md:41-169](), [wiki/hardware/tcgen05-mma.md:24-34]()

---

# Page: Register Accumulators → TMEM Migration

# Register Accumulators → TMEM Migration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wiki/hardware/tcgen05-mma.md](wiki/hardware/tcgen05-mma.md)
- [wiki/hardware/tmem.md](wiki/hardware/tmem.md)
- [wiki/kernels/deepgemm.md](wiki/kernels/deepgemm.md)
- [wiki/kernels/flashmla.md](wiki/kernels/flashmla.md)
- [wiki/kernels/gated-delta-net.md](wiki/kernels/gated-delta-net.md)
- [wiki/kernels/grouped-gemm.md](wiki/kernels/grouped-gemm.md)
- [wiki/kernels/nsa.md](wiki/kernels/nsa.md)
- [wiki/languages/cuda-cpp.md](wiki/languages/cuda-cpp.md)
- [wiki/languages/ptx-sm100.md](wiki/languages/ptx-sm100.md)
- [wiki/migration/register-to-tmem.md](wiki/migration/register-to-tmem.md)
- [wiki/migration/wgmma-to-tcgen05.md](wiki/migration/wgmma-to-tcgen05.md)
- [wiki/techniques/double-buffering.md](wiki/techniques/double-buffering.md)
- [wiki/techniques/epilogue-fusion.md](wiki/techniques/epilogue-fusion.md)
- [wiki/techniques/fine-grained-quantization.md](wiki/techniques/fine-grained-quantization.md)
- [wiki/techniques/swizzling.md](wiki/techniques/swizzling.md)

</details>



This page provides a technical guide for migrating kernel accumulator logic from Hopper's register-based model (`wgmma`) to Blackwell's Tensor Memory (TMEM) model (`tcgen05`). It details the architectural shifts in register pressure, memory management, and synchronization required for SM100.

## Overview

On the Hopper architecture (SM90), the `wgmma` instruction stores MMA accumulators in **registers** [wiki/migration/register-to-tmem.md:19-19](). A single 64x256 BF16 MMA requires approximately 128 FP32 registers per thread, creating extreme register pressure that limits occupancy and tile sizes [wiki/migration/register-to-tmem.md:19-22]().

Blackwell (SM100) introduces **Tensor Memory (TMEM)**, a dedicated 256KB per-SM addressable memory space [wiki/hardware/tmem.md:22-22](). The `tcgen05.mma` instruction stores results directly in TMEM, effectively reducing the register footprint of an MMA operation from ~254 registers to ~20-30 registers [wiki/migration/register-to-tmem.md:86-88]().

### Key Architectural Differences

| Feature | Hopper (SM90) | Blackwell (SM100) |
| :--- | :--- | :--- |
| **Accumulator Location** | General Purpose Registers (GPR) | Tensor Memory (TMEM) |
| **Typical Reg Count** | 170-255 per thread | 20-40 per thread |
| **Issuance Model** | Warpgroup (128 threads) | Single Thread (e.g., Warp 0, Lane 0) |
| **Operand A Source** | Registers (via `ldmatrix`) | Shared Memory (Direct) |
| **Synchronization** | `wgmma.wait_group` | `tcgen05.fence` |

Sources: [wiki/hardware/tcgen05-mma.md:26-34](), [wiki/migration/register-to-tmem.md:19-22](), [wiki/migration/wgmma-to-tcgen05.md:19-25]()

## TMEM Lifecycle Management

Unlike registers, TMEM is an explicitly managed resource that must be allocated and deallocated within the kernel lifecycle.

### 1. Allocation (`tcgen05.alloc`)
TMEM is allocated at the CTA scope. Typically, only one thread (Thread 0) issues the allocation, and the resulting TMEM base address is broadcast via Shared Memory (SMEM) to all other warps in the CTA [wiki/hardware/tmem.md:75-86]().

```cuda
// Allocate 256 columns for a 128x256 FP32 accumulator
if (threadIdx.x == 0) {
    uint32_t smem_addr = static_cast<uint32_t>(__cvta_generic_to_shared(&s_tmem_addr));
    asm volatile("tcgen05.alloc.cta_group::1.sync.aligned.shared::cta.b32 [%0], %1;"
                 : : "r"(smem_addr), "r"(256));
}
__syncthreads();
uint32_t tmem_acc = s_tmem_addr;
```
Sources: [wiki/hardware/tmem.md:75-89](), [wiki/languages/cuda-cpp.md:21-33]()

### 2. Accumulation (`tcgen05.mma`)
Blackwell MMA instructions are issued by a **single thread** rather than a coordinated warpgroup [wiki/hardware/tcgen05-mma.md:73-75](). The instruction is fully asynchronous and returns immediately while the hardware pipeline performs the accumulation in TMEM [wiki/hardware/tcgen05-mma.md:76-77]().

### 3. Synchronization (`tcgen05.fence`)
Fences are mandatory. The hardware does not implicitly synchronize between MMA completion and TMEM reads [wiki/hardware/tcgen05-mma.md:164-165]().
*   `tcgen05.fence::before_thread_sync`: Inserted before reading results from TMEM [wiki/hardware/tcgen05-mma.md:182-182]().
*   `tcgen05.fence::after_thread_sync`: Inserted after CTA sync before issuing dependent TMEM operations [wiki/hardware/tcgen05-mma.md:185-185]().

### 4. Deallocation (`tcgen05.dealloc`)
TMEM **must** be deallocated before the CTA exits. Failure to do so leaks memory and can cause subsequent CTAs to hang, especially in persistent kernels [wiki/hardware/tmem.md:114-114]().

Sources: [wiki/hardware/tmem.md:102-114](), [wiki/hardware/tcgen05-mma.md:162-186](), [wiki/migration/wgmma-to-tcgen05.md:161-167]()

## Double-Buffering TMEM Columns

To overlap the epilogue (draining results to GMEM) with the next tile's MMA accumulation, developers should use TMEM double-buffering. TMEM provides 512 columns; a standard 128x256 accumulator uses 256 columns, allowing two such buffers to exist simultaneously [wiki/techniques/double-buffering.md:21-21]().

### Ping-Pong Implementation
1.  **Buffer A (Active):** MMA warp accumulates into columns 0-255 [wiki/techniques/double-buffering.md:27-30]().
2.  **Buffer B (Drain):** Epilogue warps read results from columns 256-511 and write to GMEM [wiki/techniques/double-buffering.md:27-30]().
3.  **Swap:** Once both stages finish, the roles of the buffers are swapped for the next tile [wiki/techniques/double-buffering.md:34-35]().

### Data Flow: Register to TMEM Migration
The following diagram maps the transition from Hopper's register-heavy flow to Blackwell's TMEM-centric flow.

**Title: Register Accumulator (Hopper) vs. TMEM (Blackwell) Data Flow**
```mermaid
graph TD
    subgraph Hopper ["Hopper (SM90)"]
        H_SMEM["Shared Memory"] -- "ldmatrix" --> H_RegA["Reg Operand A"]
        H_RegA -- "wgmma" --> H_RegAcc["Reg Accumulator (128+ regs)"]
        H_RegAcc -- "Epilogue" --> H_GMEM["Global Memory"]
    end

    subgraph Blackwell ["Blackwell (SM100)"]
        B_SMEM["Shared Memory (128B Swizzle)"] -- "tcgen05.mma (Direct)" --> B_TMEM["TMEM (256KB)"]
        B_TMEM -- "tcgen05.ld" --> B_RegBatch["Reg Batch (Small)"]
        B_RegBatch -- "Fused Epilogue" --> B_GMEM["Global Memory"]
    end

    H_RegAcc -.->|Migration: Offload| B_TMEM
```
Sources: [wiki/migration/register-to-tmem.md:100-142](), [wiki/migration/wgmma-to-tcgen05.md:171-210](), [wiki/techniques/swizzling.md:17-17]()

## Epilogue Restructuring

On Hopper, the epilogue is often limited by the lack of registers for temporary computations (e.g., complex activations or high-precision scaling) because the accumulator occupies most of the budget [wiki/migration/register-to-tmem.md:128-135]().

On Blackwell, the epilogue is restructured to use **dedicated epilogue warps** (typically warps 2-15) [wiki/techniques/epilogue-fusion.md:32-32](). These warps load small batches of the accumulator from TMEM into registers using `tcgen05.ld`, apply fused operations (ReLU, Bias, Scale), and store to GMEM [wiki/techniques/epilogue-fusion.md:59-72]().

### Batch Loading Pattern
```cuda
// Epilogue batch processing with register headroom
for (int c = 0; c < 256; c += 4) {
    float4 vals;
    // Load 4 FP32 values from TMEM to registers
    asm volatile("tcgen05.ld.sync.aligned.32x1b.x4.b32 {%0,%1,%2,%3}, [%4];"
                 : "=f"(vals.x), "=f"(vals.y), "=f"(vals.z), "=f"(vals.w)
                 : "r"(tmem_acc + c));

    // Perform fused ops (e.g., Bias + ReLU)
    vals.x = fmaxf(vals.x + bias[c], 0.0f);
    // ... store to GMEM
}
```
Sources: [wiki/migration/register-to-tmem.md:188-203](), [wiki/techniques/epilogue-fusion.md:39-75]()

## Impact on Occupancy and Performance

The migration to TMEM enables significantly higher occupancy by shifting the bottleneck from register count to TMEM capacity [wiki/migration/register-to-tmem.md:96-96]().

| Metric | Hopper (SM90) | Blackwell (SM100) |
| :--- | :--- | :--- |
| **Registers per thread** | ~174 [wiki/migration/register-to-tmem.md:40-40]() | ~29 [wiki/migration/register-to-tmem.md:86-86]() |
| **Max CTAs (Reg-limited)** | 2 [wiki/migration/register-to-tmem.md:43-43]() | 8 [wiki/migration/register-to-tmem.md:89-89]() |
| **Binding Constraint** | Registers | TMEM Columns (512) |
| **Typical Occupancy** | 1-2 CTAs/SM | 2 CTAs/SM (at 128x256) |

### Performance Progression (GEMM)
Evidence from the `tcgen05-tutorial` shows the compounding benefits of TMEM and 128-byte swizzling:
1.  **Naive (No swizzle):** 255 TFLOPS [wiki/techniques/swizzling.md:28-28]()
2.  **128B Swizzle Applied:** 695 TFLOPS (2.7x improvement) [wiki/techniques/swizzling.md:29-30]()
3.  **Full Optimization (TMEM/Warp Spec):** 98% of cuBLAS performance [wiki/languages/cuda-cpp.md:15-15]()

Sources: [wiki/migration/register-to-tmem.md:27-57](), [wiki/migration/register-to-tmem.md:76-96](), [wiki/techniques/swizzling.md:25-31]()

## Implementation Mapping

The following diagram maps the logical migration steps to the specific PTX instructions and CUDA abstractions used in the SM100 codebase.

**Title: Migration Logic to Code Entity Mapping**
```mermaid
graph LR
    subgraph LogicalStep ["Migration Step"]
        S1["Allocate Storage"]
        S2["Initialize"]
        S3["Compute"]
        S4["Synchronize"]
        S5["Dequant/Drain"]
        S6["Release"]
    end

    subgraph CodeEntity ["SM100 Code Entity"]
        E1["tcgen05.alloc"]
        E2["tmem_zero / tcgen05.st"]
        E3["tcgen05.mma"]
        E4["tcgen05.fence"]
        E5["tcgen05.ld"]
        E6["tcgen05.dealloc"]
    end

    S1 --> E1
    S2 --> E2
    S3 --> E3
    S4 --> E4
    S5 --> E5
    S6 --> E6
```
Sources: [wiki/hardware/tmem.md:71-112](), [wiki/languages/ptx-sm100.md:19-43](), [wiki/migration/wgmma-to-tcgen05.md:102-168]()

---

# Page: Performance Patterns & Diagnostics

# Performance Patterns & Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sources/prs/sglang/PR-5626.md](sources/prs/sglang/PR-5626.md)
- [wiki/patterns/compute-bound.md](wiki/patterns/compute-bound.md)
- [wiki/patterns/low-sm-utilization.md](wiki/patterns/low-sm-utilization.md)
- [wiki/patterns/memory-bound.md](wiki/patterns/memory-bound.md)
- [wiki/patterns/register-pressure.md](wiki/patterns/register-pressure.md)
- [wiki/patterns/tail-effect.md](wiki/patterns/tail-effect.md)

</details>



This section provides a high-level framework for identifying and resolving performance bottlenecks on NVIDIA Blackwell (SM100) and Hopper (SM90) GPUs. Optimization on these architectures requires a transition from general CUDA heuristics to hardware-specific diagnostic patterns, particularly concerning the new Tensor Memory (TMEM) and Cluster Launch Control (CLC) features.

Performance issues are categorized into seven primary diagnostic patterns, grouped by whether they originate from compute-side inefficiencies or memory-side constraints.

## Diagnostic Workflow

The recommended diagnostic workflow emphasizes profiling before optimization to avoid "optimizing the wrong bottleneck." As noted in the NVFP4 GEMV development process, profiling with Nsight Compute is the critical first step [wiki/patterns/memory-bound.md:35-38]().

```mermaid
graph TD
    subgraph "Phase 1: Profiling"
        A["Run Nsight Compute"] --> B{"Is DRAM Throughput > 80%?"}
    end

    subgraph "Phase 2: Pattern Identification"
        B -- "Yes" --> C["Memory-Side Patterns"]
        B -- "No" --> D{"Is Tensor Core Util < 70%?"}
        D -- "Yes" --> E["Compute-Side Patterns"]
        D -- "No" --> F["Check for Tail Effects / Load Imbalance"]
    end

    subgraph "Phase 3: Mitigation"
        C --> G["Vectorized Loads / Cache Policy / TMEM Offload"]
        E --> H["Warp Specialization / Pipeline Stages / 2-SM MMA"]
        F --> I["CLC / Persistent Kernels / Tile Swizzling"]
    end
```
**Sources:** [wiki/patterns/memory-bound.md:32-45](), [wiki/patterns/compute-bound.md:12-32]()

---

## 8.1 Compute-Side Patterns

Compute-side patterns address scenarios where the GPU's arithmetic units (Tensor Cores or CUDA Cores) are under-utilized or stalled.

### Low SM Utilization & Tail Effect
Low SM utilization occurs when SMs remain idle during kernel execution, often due to a "Tail Effect" where the final wave of work does not fill all available SMs [wiki/patterns/low-sm-utilization.md:12-21](). On Blackwell B200 (142 SMs), a problem with 150 tiles would traditionally take two waves, leaving 134 SMs idle in the second wave [wiki/patterns/tail-effect.md:32-39]().
*   **Key Mitigations:** Cluster Launch Control (CLC) for hardware-managed dynamic scheduling and Persistent Kernels to eliminate wave boundaries [wiki/patterns/tail-effect.md:23-29]().
*   **For details, see [Compute-Side Patterns (Low SM Utilization, Tail Effect, Compute-Bound, Pipeline Stalls)](#8.1).**

### Compute-Bound & Pipeline Stalls
A kernel is compute-bound when it cannot reach peak FLOPS despite sufficient work. This is often caused by pipeline bubbles (MMA waiting for TMA data) or non-matmul overhead like Softmax [wiki/patterns/compute-bound.md:12-22]().
*   **Key Mitigations:** Warp Specialization (dedicating warps to TMA/MMA roles), 2-SM Cooperative MMA to double tile size, and software-emulated transcendentals (e.g., Cody-Waite `exp`) to bypass SFU bottlenecks [wiki/patterns/compute-bound.md:24-41]().
*   **For details, see [Compute-Side Patterns (Low SM Utilization, Tail Effect, Compute-Bound, Pipeline Stalls)](#8.1).**

**Sources:** [wiki/patterns/low-sm-utilization.md:1-43](), [wiki/patterns/tail-effect.md:1-45](), [wiki/patterns/compute-bound.md:1-48]()

---

## 8.2 Memory-Side Patterns

Memory-side patterns address bottlenecks related to data movement, register constraints, and workload distribution in Mixture-of-Experts (MoE) models.

### Memory Bandwidth Bound
Common in GEMV or small-batch decode, these kernels are limited by DRAM or L2 throughput. Arithmetic intensity is below the "roofline knee" [wiki/patterns/memory-bound.md:12-21]().
*   **Key Mitigations:** 128/256-bit vectorized loads, L1 cache policy tuning (e.g., `evict_first` for streaming data), and TMA multicast to share data across SM clusters [wiki/patterns/memory-bound.md:23-31]().
*   **For details, see [Memory-Side Patterns (Memory-Bound, Register Pressure, MoE Load Imbalance)](#8.2).**

### Register Pressure & Low Occupancy
High register usage per thread limits the number of active warps (occupancy), leading to stalls. On Hopper, large MMA accumulators often consume over 128 registers per thread [wiki/patterns/register-pressure.md:12-21]().
*   **Key Mitigations:** Offloading accumulators to Blackwell's Tensor Memory (TMEM), which provides 256KB of dedicated storage per SM and can reduce register pressure from ~254 down to ~20 registers [wiki/patterns/register-pressure.md:23-42]().
*   **For details, see [Memory-Side Patterns (Memory-Bound, Register Pressure, MoE Load Imbalance)](#8.2).**

### MoE Load Imbalance
Specific to Mixture-of-Experts, this occurs when certain "expert" kernels receive significantly more tokens than others, leading to long-tail execution times [sources/prs/sglang/PR-5626.md:12-23]().
*   **Key Mitigations:** Grouped GEMM for variable-sized experts and dynamic token dispatching [sources/prs/sglang/PR-5626.md:31-36]().
*   **For details, see [Memory-Side Patterns (Memory-Bound, Register Pressure, MoE Load Imbalance)](#8.2).**

**Sources:** [wiki/patterns/memory-bound.md:1-51](), [wiki/patterns/register-pressure.md:1-48](), [sources/prs/sglang/PR-5626.md:1-63]()

---

## Pattern Summary Table

| Pattern | Primary Symptom | Key Hardware Feature | Key Technique |
| :--- | :--- | :--- | :--- |
| **Tail Effect** | Idle SMs at end of kernel | [CLC](../hardware/clc.md) | [Persistent Kernels](../techniques/persistent-kernels.md) |
| **Compute-Bound** | Low Tensor Core % | [2-SM Cooperative](../hardware/2sm-cooperative.md) | [Warp Specialization](../techniques/warp-specialization.md) |
| **Memory-Bound** | High DRAM Throughput | [TMA](../hardware/tma.md) | [Vectorized Loads](../techniques/vectorized-loads.md) |
| **Register Pressure** | Register Spilling | [TMEM](../hardware/tmem.md) | [Register-to-TMEM Migration](../migration/register-to-tmem.md) |

**Sources:** [wiki/patterns/tail-effect.md:24-28](), [wiki/patterns/compute-bound.md:25-31](), [wiki/patterns/memory-bound.md:24-30](), [wiki/patterns/register-pressure.md:24-28]()

---

# Page: Compute-Side Patterns (Low SM Utilization, Tail Effect, Compute-Bound, Pipeline Stalls)

# Compute-Side Patterns (Low SM Utilization, Tail Effect, Compute-Bound, Pipeline Stalls)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sources/prs/sglang/PR-5626.md](sources/prs/sglang/PR-5626.md)
- [wiki/hardware/clc.md](wiki/hardware/clc.md)
- [wiki/kernels/fused-moe.md](wiki/kernels/fused-moe.md)
- [wiki/kernels/nvfp4-gemm.md](wiki/kernels/nvfp4-gemm.md)
- [wiki/patterns/compute-bound.md](wiki/patterns/compute-bound.md)
- [wiki/patterns/low-sm-utilization.md](wiki/patterns/low-sm-utilization.md)
- [wiki/patterns/register-pressure.md](wiki/patterns/register-pressure.md)
- [wiki/patterns/tail-effect.md](wiki/patterns/tail-effect.md)
- [wiki/techniques/persistent-kernels.md](wiki/techniques/persistent-kernels.md)
- [wiki/techniques/tile-scheduling.md](wiki/techniques/tile-scheduling.md)

</details>



This page provides diagnostic patterns and architectural solutions for compute-side performance bottlenecks on NVIDIA Blackwell (SM100) and Hopper (SM90) GPUs. It focuses on maximizing Tensor Core utilization through hardware-assisted scheduling (CLC), register pressure relief (TMEM), and advanced software pipelining.

## 1. Low SM Utilization & Tail Effect

Low SM utilization occurs when Streaming Multiprocessors (SMs) remain idle during kernel execution. A primary driver is the **Tail Effect** (or wave quantization), where the final wave of tiles in a grid does not occupy all available SMs [wiki/patterns/low-sm-utilization.md:12-21]().

### Diagnostic Mapping: Symptoms to Code Entities

The following diagram maps natural language performance symptoms to the specific Blackwell hardware features and CUTLASS abstractions designed to mitigate them.

**Symptom to Solution Mapping**
```mermaid
graph TD
    subgraph "Symptoms (Natural Language)"
        S1["'Last wave is slow'"]
        S2["'SMs idle at end of kernel'"]
        S3["'Load imbalance across tiles'"]
        S4["'Launch overhead overhead'"]
    end

    subgraph "Hardware Entities (Code Space)"
        CLC["clusterlaunchcontrol (PTX)"]
        HW_Q["CLC Hardware Queue"]
    end

    subgraph "Software Abstractions (CUTLASS/CuTe)"
        PS["PersistentTileSchedulerSm100"]
        TC["try_cancel()"]
        SR["SwizzledRaster"]
    end

    S1 --> CLC
    S2 --> PS
    S3 --> CLC
    S4 --> PS
    
    CLC --> TC
    PS --> SR
    PS --> HW_Q
```
Sources: [wiki/hardware/clc.md:15-24](), [wiki/techniques/persistent-kernels.md:115-122]()

### Implementation: Cluster Launch Control (CLC)
On Blackwell, the **Cluster Launch Control (CLC)** hardware unit replaces software-based static scheduling [wiki/hardware/clc.md:15-17](). In a persistent kernel, CTAs are launched once (matching the SM count) and dynamically request tiles via the `try_cancel` PTX instruction [wiki/techniques/persistent-kernels.md:28-30]().

| Feature | Hopper (SM90) | Blackwell (SM100) |
| :--- | :--- | :--- |
| **Scheduling** | Software loop with fixed stride | Hardware CLC unit [wiki/techniques/persistent-kernels.md:108]() |
| **Load Balancing** | Static; uneven if tile costs vary | Dynamic; fast SMs "steal" tiles [wiki/techniques/persistent-kernels.md:109]() |
| **Tail Effect** | Significant (partial last wave) | Minimized via dynamic assignment [wiki/techniques/persistent-kernels.md:110]() |
| **PTX Op** | N/A (Manual `blockIdx` math) | `clusterlaunchcontrol.try_cancel` [wiki/hardware/clc.md:85]() |

**Code Example: CLC Persistent Loop**
The `PersistentTileSchedulerSm100` wraps the PTX `clusterlaunchcontrol` calls to manage tile distribution [wiki/techniques/persistent-kernels.md:120-122]().
```cuda
// Simplified CLC query logic
if (threadIdx.x == 0) {
    asm volatile(
        "clusterlaunchcontrol.try_cancel {%0, %1}, p;\n"
        : "=r"(tile_m), "=r"(tile_n), "=p"(has_work)
    );
}
```
Sources: [wiki/hardware/clc.md:82-89](), [wiki/techniques/persistent-kernels.md:34-53]()

## 2. Compute-Bound Stalls (Tensor Core Underutilization)

A kernel is compute-bound when it fails to reach peak FLOPS despite sufficient data supply. On Blackwell, this is often caused by SFU (Special Function Unit) bottlenecks (e.g., `exp` in softmax) or pipeline bubbles [wiki/patterns/compute-bound.md:12-21]().

### Architectural Pattern: Warp Specialization
To eliminate stalls, Blackwell kernels use **Warp Specialization**, partitioning the 16 warps of an SM into dedicated roles:
1.  **TMA Producers**: Issue asynchronous bulk loads into SMEM [wiki/kernels/nvfp4-gemm.md:129-143]().
2.  **MMA Consumers**: Execute `tcgen05.mma` instructions, reading from SMEM and accumulating in TMEM [wiki/kernels/nvfp4-gemm.md:146-166]().
3.  **Epilogue Warps**: Handle activations (SiLU/Softmax) and store results [wiki/kernels/nvfp4-gemm.md:169-172]().

**Data Flow: Warp Specialized Pipeline**
```mermaid
graph LR
    subgraph "SM100 Multiprocessor"
        TMA["TMA Producer Warp"]
        MMA["MMA Consumer Warp"]
        EPI["Epilogue Warp"]
        SMEM[("Shared Memory")]
        TMEM[("TMEM Accumulators")]
    end

    GM[("Global Memory")] -->|cp.async.bulk| SMEM
    TMA -->|mbarrier.signal| BAR["mbarrier"]
    BAR -->|mbarrier.wait| MMA
    SMEM -->|tcgen05.mma| TMEM
    MMA -->|tcgen05.fence| EPI
    TMEM -->|tcgen05.st| GM
```
Sources: [wiki/kernels/nvfp4-gemm.md:104-174](), [wiki/hardware/clc.md:104-125]()

### Optimization: Epilogue Fusion
In kernels like **Fused MoE**, multiple GEMM outputs (Gate and Up projections) are kept in TMEM. The epilogue warp reads both, applies an activation (e.g., SiLU), and performs an element-wise product before writing to global memory, saving significant bandwidth [wiki/kernels/fused-moe.md:115-134]().

**Implementation Pointer**: `tmem_alloc_cta(256)` is used to reserve separate regions for gate and up accumulators [wiki/kernels/fused-moe.md:133-134]().

Sources: [wiki/patterns/compute-bound.md:25-31](), [wiki/kernels/fused-moe.md:53-58]()

## 3. Pipeline Stalls & Register Pressure

Pipeline stalls occur when the MMA consumer waits on the TMA producer (or vice-versa). Register pressure limits occupancy, especially on Hopper where accumulators reside in the register file [wiki/patterns/register-pressure.md:12-21]().

### Register-to-TMEM Migration
Blackwell's **Tensor Memory (TMEM)** provides 256KB of dedicated storage for MMA accumulators, removing them from the register file [wiki/patterns/register-pressure.md:30-43]().

| Aspect | Hopper (SM90) | Blackwell (SM100) |
| :--- | :--- | :--- |
| **Accumulator Location** | Register File (RF) | TMEM [wiki/patterns/register-pressure.md:36]() |
| **Register Usage** | ~128 registers/thread for 64x256 tile | ~0 registers for accumulators [wiki/patterns/register-pressure.md:37]() |
| **Pipelining** | Limited by RF size | Multi-stage possible via TMEM buffering [wiki/patterns/register-pressure.md:41]() |

Sources: [wiki/patterns/register-pressure.md:30-43](), [wiki/hardware/clc.md:69-70]()

### mbarrier Phase Management
Deep software pipelines (3-5 stages) are used to hide TMA latency. Each stage is synchronized using `mbarrier` objects [wiki/kernels/nvfp4-gemm.md:107-117]().
*   **Producer**: Increments the mbarrier when a TMA load is issued [wiki/kernels/nvfp4-gemm.md:135-143]().
*   **Consumer**: Performs `mbarrier.wait` to ensure the data is present in SMEM before issuing `tcgen05.mma` [wiki/kernels/nvfp4-gemm.md:152-153]().

Sources: [wiki/kernels/nvfp4-gemm.md:107-166](), [wiki/patterns/compute-bound.md:25-31]()

## 4. Tile Scheduling & L2 Locality

The order of tile processing significantly impacts L2 cache hit rates. **Swizzled Raster** scheduling groups tiles to maximize the reuse of A-matrix rows and B-matrix columns [wiki/techniques/tile-scheduling.md:43-45]().

**Access Pattern: Swizzled vs Linear**
```mermaid
grid-stepper
  title "L2 Locality: Swizzled Raster (swizzle_size=2)"
  "Tile 0: Load A[0], B[0]"
  "Tile 1: Reuse A[0], Load B[1]"
  "Tile 2: Load A[1], Reuse B[0]"
  "Tile 3: Reuse A[1], Reuse B[1]"
```
Sources: [wiki/techniques/tile-scheduling.md:66-75](), [wiki/techniques/tile-scheduling.md:153-177]()

On Blackwell, this is configured during CLC initialization:
```cpp
// CUTLASS SM100 CLC Configuration
clc_init(clc_smem_buffer, tiles_m, tiles_n, ClcPolicy::SwizzledRaster);
```
Sources: [wiki/techniques/persistent-kernels.md:131-134](), [wiki/techniques/tile-scheduling.md:106-118]()

---

# Page: Memory-Side Patterns (Memory-Bound, Register Pressure, MoE Load Imbalance)

# 8.2 Memory-Side Patterns (Memory-Bound, Register Pressure, MoE Load Imbalance)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sources/prs/sglang/PR-5626.md](sources/prs/sglang/PR-5626.md)
- [wiki/patterns/compute-bound.md](wiki/patterns/compute-bound.md)
- [wiki/patterns/low-sm-utilization.md](wiki/patterns/low-sm-utilization.md)
- [wiki/patterns/memory-bound.md](wiki/patterns/memory-bound.md)
- [wiki/patterns/register-pressure.md](wiki/patterns/register-pressure.md)
- [wiki/patterns/tail-effect.md](wiki/patterns/tail-effect.md)
- [wiki/techniques/pipeline-stages.md](wiki/techniques/pipeline-stages.md)
- [wiki/techniques/vectorized-loads.md](wiki/techniques/vectorized-loads.md)
- [wiki/techniques/warp-specialization.md](wiki/techniques/warp-specialization.md)

</details>



This page provides diagnostic patterns for performance bottlenecks originating from the memory subsystem. It covers the transition from Hopper (SM90) to Blackwell (SM100), focusing on how to identify and mitigate memory bandwidth saturation, register-induced occupancy loss, and workload distribution issues in Mixture-of-Experts (MoE) kernels.

## Overview of Memory-Side Bottlenecks

Memory-side issues typically manifest as low Tensor Core utilization despite high DRAM or L2 throughput. On Blackwell, the 8 TB/s HBM3e bandwidth shifts the "roofline" knee point, making techniques like vectorized loads and explicit cache management essential for memory-bound kernels like GEMV or MoE routing [wiki/patterns/memory-bound.md:49-50]().

### Problem-to-Solution Mapping

| Symptom | Diagnostic Pattern | Blackwell Primary Solution |
| :--- | :--- | :--- |
| High DRAM throughput, low FLOPS | [Memory Bandwidth Bound](#memory-bandwidth-bound) | 256-bit Vectorized Loads + L1 Cache Policy |
| Low occupancy, local memory spilling | [Register Pressure](#register-pressure--low-occupancy) | TMEM Offload + Warp Specialization |
| Idle SMs, variable tile latency | [MoE Load Imbalance](#moe-expert-load-imbalance) | CLC Dynamic Scheduling + Grouped GEMM |

---

## Memory Bandwidth Bound

A kernel is memory-bound when its arithmetic intensity is below the hardware's balance point. This is common in GEMV, small-batch decoding, and MoE routing [wiki/patterns/memory-bound.md:18-20]().

### Diagnostic Flow: Memory Saturation
The following diagram illustrates the data flow for memory-bound optimizations, specifically referencing the `NVFP4 GEMV` pattern where 256-bit loads are used to saturate the bus.

**Diagram: Memory-Bound Optimization Path**
```mermaid
graph TD
    subgraph "Global Memory (HBM3e)"
        "GMEM_Data"["Matrix A (Streaming)"]
        "GMEM_Vec"["Vector B (Reused)"]
    end

    subgraph "SM100 Memory Controller"
        "LD_256"["ld.global.v4.u64 (256-bit)"]
        "LD_128"["ld.global.v4.u32 (128-bit)"]
    end

    subgraph "L1 Cache / SMEM"
        "L1_Policy"{"PTX Cache Policy"}
        "L1_NoAlloc"["L1::no_allocate (Bypass)"]
        "L1_EvictLast"["L1::evict_last (Keep)"]
    end

    "GMEM_Data" --> "LD_256"
    "GMEM_Vec" --> "LD_128"
    "LD_256" --> "L1_NoAlloc"
    "LD_128" --> "L1_EvictLast"
    "L1_NoAlloc" --> "Compute"["Register Unpack (mov.b32)"]
    "L1_EvictLast" --> "Compute"
```
Sources: [wiki/techniques/vectorized-loads.md:19-48](), [wiki/techniques/vectorized-loads.md:100-125]()

### Implementation Details
1.  **Vectorized Loads**: Utilizing `ld.global.v4.u64` allows a single thread to fetch 32 bytes (256 bits). For `NVFP4` (0.5 bytes per element), this fetches 64 values per instruction [wiki/techniques/vectorized-loads.md:42-50]().
2.  **Cache Policy Differentiation**:
    *   **Streaming Data**: Use `L1::no_allocate` for data read once (e.g., Matrix A in GEMV) to prevent L1 pollution [wiki/techniques/vectorized-loads.md:110-116]().
    *   **Reused Data**: Use `L1::evict_last` for data used across multiple iterations (e.g., Vector B) [wiki/techniques/vectorized-loads.md:118-124]().
3.  **Register Budgeting**: Reducing `-maxrregcount` to 32 or 45 can increase occupancy from ~69% to 100% on SM100, providing more warps to hide memory latency [wiki/techniques/vectorized-loads.md:165-172]().

---

## Register Pressure / Low Occupancy

On Hopper (SM90), large MMA tiles require significant register space for accumulators, often leading to "register pressure" that limits the number of active warps (occupancy) [wiki/patterns/register-pressure.md:18-21]().

### The TMEM Solution
Blackwell introduces **Tensor Memory (TMEM)**, a 256KB per-SM dedicated storage for MMA accumulators. This moves the storage requirement from the register file to TMEM, effectively freeing ~128 registers per thread in large GEMM kernels [wiki/patterns/register-pressure.md:32-42]().

**Diagram: Register-to-TMEM Offloading**
```mermaid
graph LR
    subgraph "Hopper (SM90) Model"
        "REG_ACC"["Register File (256 KB)"]
        "MMA_H"["wgmma.mma_async"]
        "MMA_H" -- "Accumulate" --> "REG_ACC"
        "REG_ACC" -- "Pressure" --> "LowOccupancy"["Occupancy < 50%"]
    end

    subgraph "Blackwell (SM100) Model"
        "REG_F"["Register File"]
        "TMEM_ACC"["TMEM (256 KB)"]
        "MMA_B"["tcgen05.mma"]
        "MMA_B" -- "Direct Write" --> "TMEM_ACC"
        "TMEM_ACC" -- "Free Regs" --> "HighOccupancy"["Occupancy > 90%"]
    end
```
Sources: [wiki/patterns/register-pressure.md:30-43](), [wiki/techniques/warp-specialization.md:32-34]()

### Warp Specialization
Blackwell kernels use a 16-warp structure to further reduce per-thread register pressure:
*   **Warp 0 (Producer)**: Handles TMA loads and mbarrier signaling [wiki/techniques/warp-specialization.md:40]().
*   **Warp 1 (Consumer)**: Issues `tcgen05.mma` instructions [wiki/techniques/warp-specialization.md:41]().
*   **Warps 2-15 (Epilogue)**: Perform TMEM-to-Global memory writebacks [wiki/techniques/warp-specialization.md:42]().

By isolating the MMA issuance to a single thread in Warp 1, the register overhead for managing the matmul loop is minimized for the remaining 15 warps [wiki/techniques/warp-specialization.md:44]().

---

## MoE Expert Load Imbalance

Mixture-of-Experts (MoE) kernels, such as those used in DeepSeek-V3, suffer from load imbalance where certain "experts" receive more tokens than others, leading to idle SMs and "tail effects" [wiki/patterns/low-sm-utilization.md:18-20]().

### Diagnostic Symptoms
*   **Tail Effect**: Performance drops when `total_tiles % num_SMs != 0`, causing the last wave of tiles to underutilize the GPU [wiki/patterns/tail-effect.md:12-14]().
*   **Load Imbalance**: Nsight Compute shows high variance in SM active time across the grid [wiki/patterns/low-sm-utilization.md:13-14]().

### Mitigation Strategies
1.  **Cluster Launch Control (CLC)**: Hardware-level dynamic scheduling on SM100. SMs "pull" work from a global pool rather than having tiles statically assigned. This eliminates idle time caused by variable expert workloads [wiki/patterns/low-sm-utilization.md:27](), [wiki/patterns/tail-effect.md:26]().
2.  **Grouped GEMM**: Instead of launching separate kernels for each expert, a single persistent kernel processes all expert GEMMs. This is implemented in libraries like `DeepEP` and `DeepGEMM` to handle contiguous and non-contiguous token layouts [sources/prs/sglang/PR-5626.md:42-43](), [sources/prs/sglang/PR-5626.md:59-61]().
3.  **Persistent Kernels**: Using a grid size equal to the SM count and a `while` loop to process tiles ensures that as soon as an SM finishes a "light" expert, it immediately starts work on the next available tile [wiki/patterns/tail-effect.md:27]().

### Pipelining for MoE
MoE kernels often use 3-5 stage circular buffers to overlap the communication of tokens (TMA) with the expert computation (MMA) [wiki/techniques/pipeline-stages.md:130-135]().

```cuda
// 3-stage pipeline impact on SM100
// No pipelining: 695 TFLOPS
// 3-stage pipeline: 940 TFLOPS
// + Warp specialization: 1476 TFLOPS
```
Sources: [wiki/techniques/pipeline-stages.md:23-27]()

---
**Sources:**
- `wiki/patterns/memory-bound.md:1-51`
- `wiki/patterns/register-pressure.md:1-48`
- `wiki/patterns/low-sm-utilization.md:1-43`
- `wiki/patterns/tail-effect.md:1-45`
- `wiki/techniques/vectorized-loads.md:15-190`
- `wiki/techniques/warp-specialization.md:30-172`
- `wiki/techniques/pipeline-stages.md:15-173`
- `sources/prs/sglang/PR-5626.md:30-63`

---

# Page: Source Corpus & Data Ingestion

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

# Page: PR Ingestion Pipeline (generate-pr-pages.py, candidate ledgers)

# PR Ingestion Pipeline (generate-pr-pages.py, candidate ledgers)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [candidates/README.md](candidates/README.md)
- [candidates/cutlass.yaml](candidates/cutlass.yaml)
- [candidates/flashinfer.yaml](candidates/flashinfer.yaml)
- [candidates/pytorch.yaml](candidates/pytorch.yaml)
- [candidates/sglang.yaml](candidates/sglang.yaml)
- [candidates/vllm.yaml](candidates/vllm.yaml)
- [data/core-prs-allowlist.yaml](data/core-prs-allowlist.yaml)
- [data/pr-page-skipped.yaml](data/pr-page-skipped.yaml)
- [data/schemas.yaml](data/schemas.yaml)
- [scripts/generate-pr-pages.py](scripts/generate-pr-pages.py)
- [sources/docs/triton-3.6-blackwell.md](sources/docs/triton-3.6-blackwell.md)
- [tests/fixtures/ledger-shape-bad.yaml](tests/fixtures/ledger-shape-bad.yaml)
- [tests/fixtures/ledger-shape-ok.yaml](tests/fixtures/ledger-shape-ok.yaml)
- [wiki/kernels/flash-attention-4.md](wiki/kernels/flash-attention-4.md)

</details>



The PR ingestion pipeline is the primary mechanism for populating KernelWiki with raw source data from upstream repositories. It transforms high-volume GitHub Pull Request (PR) data into structured Markdown source pages by filtering for kernel-related content, applying heuristic auto-tagging, and maintaining a ledger of inclusion decisions.

## Pipeline Architecture

The pipeline operates as a multi-stage workflow starting from raw repository activity and ending with validated source pages in `sources/prs/`.

### Data Flow Overview

The flow of data is governed by the candidate ledgers and the generation script.

Title: PR Ingestion Data Flow
```mermaid
graph TD
    subgraph "GitHub Space"
        GH_API["GitHub API (via gh CLI)"]
    end

    subgraph "Candidate Ledger Space (candidates/)"
        CL["candidate-ledger (e.g., cutlass.yaml)"]
        CL_INC["Decision: include"]
        CL_EXC["Decision: exclude"]
        CL_DEF["Decision: defer"]
    end

    subgraph "Processing (scripts/)"
        GEN_PR["generate-pr-pages.py"]
        HEURISTIC["is_kernel_related()"]
        TAGGER["auto_tag()"]
    end

    subgraph "Wiki Source Space (sources/prs/)"
        MD_PAGE["PR Markdown Page"]
    end

    subgraph "Audit Space (data/)"
        SKIP_AUDIT["pr-page-skipped.yaml"]
    end

    GH_API --> GEN_PR
    CL --> GEN_PR
    GEN_PR --> HEURISTIC
    HEURISTIC -- "True" --> TAGGER
    HEURISTIC -- "False" --> SKIP_AUDIT
    TAGGER --> MD_PAGE
    CL_INC --> GEN_PR
```
Sources: [scripts/generate-pr-pages.py:1-10](), [candidates/README.md:1-5]()

## Candidate Ledgers (`candidates/`)

Candidate ledgers are YAML files (e.g., `candidates/cutlass.yaml`) that record the status of every PR evaluated for inclusion. They serve as the "ground truth" for the ingestion script.

### Ledger Schema
A ledger must contain the following top-level fields:
*   `repo`: The upstream repository (e.g., `vllm-project/vllm`).
*   `searched_at`: ISO date of the last search.
*   `keywords_used`: List of terms used to find candidates (e.g., `sm100`, `tcgen05`).
*   `total_candidates`: Count of PRs in the `prs` list.
*   `included`/`excluded`/`deferred`: Summary counts matching the `decision` field in the PR list.
*   `prs`: A list of PR objects containing `number`, `title`, `date`, `decision`, and `reason`.

Sources: [tests/fixtures/ledger-shape-ok.yaml:1-34](), [candidates/flashinfer.yaml:1-21]()

### Inclusion Decisions
*   **include**: The PR contains kernel implementation, optimization, or architectural integration details relevant to Blackwell/Hopper.
*   **exclude**: The PR is strictly related to CI, documentation, or non-kernel Python infrastructure.
*   **defer**: The PR requires further manual investigation or lacks a strong signal.

Sources: [candidates/flashinfer.yaml:25-38](), [candidates/vllm.yaml:19-23]()

## Generation Logic (`generate-pr-pages.py`)

The `generate-pr-pages.py` script is the core engine of the pipeline. It iterates through the ledgers and synthesizes Markdown pages for PRs marked as `include`.

### Key Functions and Heuristics

#### GitHub API Integration
The script uses the `gh` CLI for authenticated API calls to avoid rate limiting and simplify credential management.
*   `gh_api(endpoint)`: Wraps `subprocess.run` to call the GitHub API [scripts/generate-pr-pages.py:75-86]().
*   `fetch_pr(repo, number)`: Retrieves primary PR metadata [scripts/generate-pr-pages.py:89-91]().
*   `fetch_pr_files(repo, number)`: Retrieves the list of changed filenames [scripts/generate-pr-pages.py:94-99]().

#### Kernel-Related Heuristic (`is_kernel_related`)
This function filters out noise using title patterns and file extensions.
*   **Exclusions**: Rejects PRs matching `EXCLUDE_TITLE_PATTERNS` such as `[ci]`, `bump`, `typo`, or `lint` [scripts/generate-pr-pages.py:65-69, 107-109]().
*   **File Signals**: Checks for extensions like `.cu`, `.cuh`, or `.ptx`, and directory names like `cutlass/`, `triton/`, or `kernel/` [scripts/generate-pr-pages.py:112-126]().
*   **Semantic Signals**: Looks for keywords in the title like `sm100`, `tcgen05`, `nvfp4`, or `mla` [scripts/generate-pr-pages.py:129-134]().

#### Auto-Tagging (`auto_tag`)
The script maps keywords found in titles and file lists to the controlled vocabulary defined in `data/tags.yaml`.
*   **Mappings**: Uses dictionaries `KW_TO_TAGS`, `KW_TO_KT` (kernel types), `KW_TO_TECH` (techniques), and `KW_TO_LANG` (languages) [scripts/generate-pr-pages.py:37-63]().
*   **Validation**: Intersects detected tags with `ALL_TAGS` to ensure schema compliance [scripts/generate-pr-pages.py:175-179]().

### Page Synthesis
The `generate_page` function produces a Markdown file with a frontmatter block that satisfies the `source-pr` schema [scripts/generate-pr-pages.py:194-220]().

Title: generate-pr-pages.py Class/Function Map
```mermaid
classDiagram
    class IngestionPipeline {
        +REPO_ROOT Path
        +TAGS_DATA dict
        +gh_api(endpoint)
        +fetch_pr(repo, number)
        +is_kernel_related(title, files)
        +auto_tag(title, files)
        +generate_page(repo, pr_data, files, reason)
    }
    IngestionPipeline ..> GH_CLI : subprocess
    IngestionPipeline ..> YAML_Ledger : reads
    IngestionPipeline ..> Markdown_Source : writes
```
Sources: [scripts/generate-pr-pages.py:22-28, 75-191, 194-203]()

## Schemas and Validation

### Source-PR Schema
Every generated PR page must adhere to the `source-pr` schema defined in `data/schemas.yaml`.

| Field | Description |
| :--- | :--- |
| `id` | Unique identifier (e.g., `pr-vllm-1234`) |
| `repo` | Source repository |
| `pr` | PR number |
| `source_category` | Must be `upstream-code` |
| `merge_sha` | Required if `status` is `merged` |
| `architectures` | List of target architectures (e.g., `[sm100]`) |

Sources: [data/schemas.yaml:5-37]()

### Skip Audit (`data/pr-page-skipped.yaml`)
PRs that are marked `include` in a ledger but fail the `is_kernel_related` check are recorded in the skip audit file. This ensures transparency in the filtering process and allows for manual overrides if a kernel-related PR was misclassified as noise.

*   **Stages**: Recorded as either `pre-fetch` (API error) or `is-kernel-related` (heuristic filter) [data/pr-page-skipped.yaml:5-6]().
*   **Fields**: Includes `pr_id`, `repo`, `pr_number`, `stage`, and `reason` [data/pr-page-skipped.yaml:8-13]().

Sources: [data/pr-page-skipped.yaml:1-13]()

---

# Page: Core PR Selection & Inclusion Policy

# Core PR Selection & Inclusion Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/core-prs.yaml](data/core-prs.yaml)
- [data/cute-dsl-universe.yaml](data/cute-dsl-universe.yaml)
- [data/inclusion-policy.yaml](data/inclusion-policy.yaml)
- [references/primer.md](references/primer.md)
- [scripts/check_dod_fixtures.py](scripts/check_dod_fixtures.py)
- [scripts/check_version_freshness.py](scripts/check_version_freshness.py)
- [scripts/collect_contest_code.py](scripts/collect_contest_code.py)
- [scripts/compute_core_prs.py](scripts/compute_core_prs.py)
- [scripts/extract_blog_code.py](scripts/extract_blog_code.py)
- [scripts/fetch_pr_diff.py](scripts/fetch_pr_diff.py)
- [scripts/verify_core_prs.py](scripts/verify_core_prs.py)
- [sources/prs/sglang/PR-21428.md](sources/prs/sglang/PR-21428.md)
- [tests/check_freshness_offline.sh](tests/check_freshness_offline.sh)

</details>



The Core PR Selection & Inclusion Policy defines the deterministic mechanism for identifying "Core PRs"—the high-value subset of the source corpus that is ingested into the `artifacts/` directory for code-level analysis. This policy ensures that the KernelWiki remains focused on Blackwell (SM100) and Hopper (SM90) optimizations while managing the size and relevance of the repository.

## Overview of Core PR Selection

The selection process is governed by `compute_core_prs.py`, which aggregates PR IDs from multiple "lanes" and sources of truth. The final set is recorded in `data/core-prs.yaml` with a SHA-256 checksum to ensure reproducibility [scripts/compute_core_prs.py:2-19]().

### Data Flow and System Components

The following diagram illustrates how various data sources and policy files converge to produce the final Core PR manifest.

**Core PR Data Flow**
```mermaid
graph TD
    subgraph "Natural Language & Policy Space"
        IP["data/inclusion-policy.yaml"]
        AL["data/core-prs-allowlist.yaml"]
    end

    subgraph "Source Code Entity Space"
        CP["scripts/compute_core_prs.py"]
        VCP["scripts/verify_core_prs.py"]
        FPD["scripts/fetch_pr_diff.py"]
    end

    subgraph "Knowledge Graph & Corpus"
        WIKI["wiki/**.md (frontmatter 'sources')"]
        CONT["sources/contests/**/*.md"]
        PRS["sources/prs/ (raw PR metadata)"]
    end

    subgraph "Output Manifests"
        CPY["data/core-prs.yaml"]
        CDU["data/cute-dsl-universe.yaml"]
        TU["data/triton-universe.yaml"]
    end

    WIKI -->|Graph Closure| CP
    CONT -->|referenced_prs| CP
    PRS -->|Raw Inputs| CP
    IP -->|Policy Rules| CP
    AL -->|Human Overrides| CP

    CP --> CPY
    CP --> CDU
    CP --> TU

    CPY -->|Input| VCP
    CPY -->|Input| FPD
```
Sources: [scripts/compute_core_prs.py:2-20](), [scripts/verify_core_prs.py:32-42](), [scripts/fetch_pr_diff.py:42-46]()

## The Two-Lane Inclusion Policy

The policy uses two distinct lanes—**CuTe DSL** and **Triton**—because of the differing levels of Blackwell integration for these languages [data/inclusion-policy.yaml:4-7]().

### 1. CuTe DSL Lane
CuTe DSL is treated as a first-class Blackwell lane. Inclusion is aggressive to capture tutorial materials and implementation examples.
*   **Strong Signals:** PRs touching paths matching `STRONG_CUTE_GLOBS` (e.g., `cute/**`, `**/cutlass.cute.**`, `**/*cutedsl*.py`) are captured regardless of tags [scripts/compute_core_prs.py:150-159]().
*   **Kernel Authorship:** PRs tagged with `cute-dsl` that touch generic kernel/example directories (e.g., `examples/**/*.cu`) are captured [scripts/compute_core_prs.py:161-166]().
*   **Exclusion:** PRs that only touch documentation or whose files are entirely filtered out by `SKIP_GLOBS` (tests/benchmarks) are skipped [data/inclusion-policy.yaml:44-55]().

### 2. Triton Lane
Triton is a scoped lane, focusing on areas where Triton remains competitive or necessary on Blackwell [data/inclusion-policy.yaml:63-76]().
*   **Memory-Bound Scope:** Captures Triton PRs addressing `memory-bound` or `low-sm-utilization` symptoms [data/inclusion-policy.yaml:83-86]().
*   **SM100 Integration:** Captures PRs wiring new SM100 backend dispatch or touching `triton_kernels/` [data/inclusion-policy.yaml:87-103]().
*   **Backend Fallback:** Captures PRs implementing paths for when cuBLAS/CUTLASS are unavailable [data/inclusion-policy.yaml:104-118]().

Sources: [scripts/compute_core_prs.py:150-200](), [data/inclusion-policy.yaml:9-136]()

## Implementation Details

### compute_core_prs.py
The script `compute_core_prs.py` performs the following steps to derive the manifest:
1.  **Graph Closure:** It scans all `wiki/**.md` files for PR IDs in the `sources:` frontmatter field [scripts/compute_core_prs.py:67-77]().
2.  **Contest References:** It collects PR IDs explicitly listed in `referenced_prs:` in contest pages [scripts/compute_core_prs.py:80-106]().
3.  **Policy Application:** It applies the lane-specific logic defined in `data/inclusion-policy.yaml` against the metadata in `sources/prs/` [scripts/compute_core_prs.py:168-200]().
4.  **Allowlist/Exclusion:** It merges additions and subtractions from `data/core-prs-allowlist.yaml` [scripts/compute_core_prs.py:11]().
5.  **Deterministic Sort:** The final list is sorted and hashed for CI verification [scripts/compute_core_prs.py:18-24]().

### fetch_pr_diff.py and SKIP_GLOBS
To prevent "noise" PRs from polluting the artifact corpus, `compute_core_prs.py` utilizes the same `_FETCH_SKIP_GLOBS` as the fetcher. If a PR's `changed_paths` consist entirely of tests, benchmarks, or documentation, it is skipped even if it matches a lane's criteria [scripts/compute_core_prs.py:116-147]().

**Key File Inclusion Logic**
| File Category | Glob Pattern | Result |
| :--- | :--- | :--- |
| **Skip** | `tests/**`, `benchmark/**`, `docs/**`, `.github/**` | Dropped [scripts/fetch_pr_diff.py:71-93]() |
| **Strict Kernel** | `.cu`, `.cuh`, `.ptx` | Captured [scripts/fetch_pr_diff.py:51-53]() |
| **Python Kernel** | `.py` (if path contains `triton`, `cute`, `ops`, etc.) | Captured [scripts/fetch_pr_diff.py:54-64]() |
| **Relaxed Fallback** | Any `.py` (if strict pass results in 0 files) | Captured [scripts/fetch_pr_diff.py:168-187]() |

Sources: [scripts/compute_core_prs.py:116-147](), [scripts/fetch_pr_diff.py:48-93](), [scripts/fetch_pr_diff.py:153-187]()

## CI Drift Detection

To ensure the committed `data/core-prs.yaml` remains in sync with the current corpus and policy, `verify_core_prs.py` is run in CI.

### verify_core_prs.py
*   **In-Memory Regeneration:** The script calls `compute_core_prs.compute_manifests()` to regenerate the data entirely in memory, making it compatible with read-only CI sandboxes [scripts/verify_core_prs.py:87-95]().
*   **Byte-Level Comparison:** It compares the in-memory bytes against the committed files (`core-prs.yaml`, `cute-dsl-universe.yaml`, `triton-universe.yaml`) [scripts/verify_core_prs.py:124-131]().
*   **Strict Mode:** When run with `--strict`, it uses the `gh` CLI to verify that the `merge_sha` recorded in the PR pages actually exists upstream and matches the prefix [scripts/verify_core_prs.py:6-8]().

**Verification Flow**
```mermaid
sequenceDiagram
    participant CI as CI Runner
    participant V as verify_core_prs.py
    participant C as compute_core_prs.py
    participant FS as File System (data/*.yaml)

    CI->>V: Run (default mode)
    V->>C: compute_manifests()
    C-->>V: Return dict[filename, bytes]
    V->>FS: Read committed bytes
    V->>V: Compare fresh vs committed
    alt Drift Detected
        V-->>CI: Exit 1 (FAIL)
    else No Drift
        V->>V: Check checksum_sha256 internal consistency
        V-->>CI: Exit 0 (PASS)
    end
```
Sources: [scripts/verify_core_prs.py:22-142](), [scripts/verify_core_prs.py:154-160]()

---

# Page: Blog & Contest Code Extraction

# Blog & Contest Code Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artifacts/contests/gpu-mode-nvfp4/problem-1-gemv/submissions/rank-1-simon-veitner/PROVENANCE.yaml](artifacts/contests/gpu-mode-nvfp4/problem-1-gemv/submissions/rank-1-simon-veitner/PROVENANCE.yaml)
- [artifacts/contests/gpu-mode-nvfp4/problem-1-gemv/submissions/rank-2-yue/04-step-4-ptx-assembly-27us.ptx](artifacts/contests/gpu-mode-nvfp4/problem-1-gemv/submissions/rank-2-yue/04-step-4-ptx-assembly-27us.ptx)
- [artifacts/contests/gpu-mode-nvfp4/problem-1-gemv/submissions/rank-2-yue/PROVENANCE.yaml](artifacts/contests/gpu-mode-nvfp4/problem-1-gemv/submissions/rank-2-yue/PROVENANCE.yaml)
- [artifacts/prs/vllm/PR-37054/PROVENANCE.yaml](artifacts/prs/vllm/PR-37054/PROVENANCE.yaml)
- [data/contest-sources.yaml](data/contest-sources.yaml)
- [research-contests.md](research-contests.md)
- [research-deepseek-qwen.md](research-deepseek-qwen.md)
- [scripts/collect_contest_code.py](scripts/collect_contest_code.py)
- [scripts/compute_core_prs.py](scripts/compute_core_prs.py)
- [scripts/extract_blog_code.py](scripts/extract_blog_code.py)
- [scripts/fetch_pr_diff.py](scripts/fetch_pr_diff.py)
- [scripts/verify_core_prs.py](scripts/verify_core_prs.py)
- [sources/contests/flashinfer-mlsys26/track-a-fused-moe.md](sources/contests/flashinfer-mlsys26/track-a-fused-moe.md)
- [sources/contests/flashinfer-mlsys26/track-b-sparse-attention.md](sources/contests/flashinfer-mlsys26/track-b-sparse-attention.md)
- [sources/contests/flashinfer-mlsys26/track-c-gated-delta-net.md](sources/contests/flashinfer-mlsys26/track-c-gated-delta-net.md)
- [sources/contests/gpu-mode-nvfp4/problem-1-gemv.md](sources/contests/gpu-mode-nvfp4/problem-1-gemv.md)
- [sources/contests/gpu-mode-nvfp4/problem-2-gemm.md](sources/contests/gpu-mode-nvfp4/problem-2-gemm.md)
- [sources/contests/gpu-mode-nvfp4/problem-3-gated-dual-gemm.md](sources/contests/gpu-mode-nvfp4/problem-3-gated-dual-gemm.md)
- [sources/contests/gpu-mode-nvfp4/problem-4-grouped-gemm.md](sources/contests/gpu-mode-nvfp4/problem-4-grouped-gemm.md)
- [wiki/techniques/ping-pong-scheduling.md](wiki/techniques/ping-pong-scheduling.md)

</details>



This page documents the automated pipeline for extracting and organizing source code from the KernelWiki source corpus, specifically focusing on developer blogs and optimization contests. It covers the heuristics used to identify code in unstructured Markdown, the manifest-driven collection of contest submissions, and the specific datasets derived from the GPU Mode NVFP4 Hackathon and FlashInfer MLSys 2026 contest.

## 1. Blog Code Extraction (extract_blog_code.py)

The script `extract_blog_code.py` is responsible for parsing Markdown files in `sources/blogs/` and extracting fenced code blocks into standalone files under `artifacts/blogs/<slug>/code/`. This process ensures that code snippets shared in technical write-ups are available for indexing and retrieval via `query.py --has-code` [scripts/extract_blog_code.py:2-4]().

### 1.1 Heading-Stack Filename Generation
To maintain context, extracted files are named using a slugified version of their nearest Markdown heading ancestors [scripts/extract_blog_code.py:138-141](). The `heading_stack` tracks the hierarchy (e.g., `## Optimization > ### Vectorization` becomes `01-optimization-vectorization.cu`) [scripts/extract_blog_code.py:161-174]().

### 1.2 Code-Likeness Heuristics
Because blogs often use unlabeled fences for prose or logs, the extractor applies heuristics to filter out non-code content [scripts/extract_blog_code.py:56-69]():
*   **Bullet Ratio**: If >50% of non-blank lines start with bullets or numbers, the block is rejected as prose [scripts/extract_blog_code.py:122-125]().
*   **Comment Signal**: Requires at least one non-blank line that is not a comment (`//`, `#`, `/*`, etc.) [scripts/extract_blog_code.py:126-128]().
*   **Structure Signal**: The block must contain C-family terminators (`;`, `{`, `}`) or language keywords (e.g., `__global__`, `template`, `def`, `asm volatile`) to distinguish real source from formulas or config logs [scripts/extract_blog_code.py:88-94]().

### 1.3 The `extract-skip` Directive
Curators can suppress extraction of specific blocks (e.g., pseudo-code or sketches) by placing an HTML comment `<!-- extract-skip -->` immediately before the fence [scripts/extract_blog_code.py:143-150]().

### Data Flow: Blog Extraction
The following diagram illustrates how `extract_blog_code.py` transforms unstructured blog content into structured artifacts.

**Blog Extraction Process**
```mermaid
graph TD
    subgraph "Natural Language Space (sources/blogs/)"
        A["Blog MD File"] -- "regex_parse" --> B["Heading Stack"]
        A -- "regex_parse" --> C["Fenced Blocks"]
    end

    subgraph "Logic (extract_blog_code.py)"
        C -- "is_extractable_block()" --> D{"Heuristics"}
        D -- "Bullet Ratio < 0.5" --> E["Code Candidate"]
        D -- "Structure Signal" --> E
        E -- "EXT_MAP lookup" --> F["Suffix Assignment"]
    end

    subgraph "Code Entity Space (artifacts/blogs/)"
        F -- "write_file" --> G["Standalone Code File"]
        G -- "sha256" --> H["MANIFEST.yaml"]
        H -- "asset_mode: extracted" --> I["PROVENANCE.yaml"]
    end
```
**Sources:** [scripts/extract_blog_code.py:37-45](), [scripts/extract_blog_code.py:97-131](), [scripts/extract_blog_code.py:157-190]()

---

## 2. Contest Code Collection (collect_contest_code.py)

Contest submissions are managed via `collect_contest_code.py`, which populates `artifacts/contests/` based on a central manifest: `data/contest-sources.yaml` [scripts/collect_contest_code.py:2-9]().

### 2.1 Submission Sources
The collector supports four types of submission "kinds" defined in the `submission_truth` enum [scripts/collect_contest_code.py:11-19]():
1.  **`github-file`**: Fetches specific files from an author's repository using the `gh api` [scripts/collect_contest_code.py:15]().
2.  **`inline-from-blog`**: Copies code previously extracted by `extract_blog_code.py` from the corresponding blog artifact directory [scripts/collect_contest_code.py:16-17]().
3.  **`discord-only`**: Marks the code as `unavailable` with a reason citing the private nature of the shared code [scripts/collect_contest_code.py:149-155]().
4.  **`unavailable-public`**: Used for AI-baselines or reward-hacked submissions that were never released [scripts/collect_contest_code.py:149-155]().

### 2.2 Atomic Updates and Canonical Files
*   **Atomic Swap**: To prevent partial writes, the script writes to a `.new` staging directory before performing an atomic rename to the final submission path [scripts/collect_contest_code.py:164-171]().
*   **Canonical Resolution**: If a submission contains multiple files (e.g., a progression of attempts), the manifest uses `canonical_file` to point the wiki's `code_path` to the final, winning kernel [scripts/collect_contest_code.py:77-98]().

### Data Flow: Contest Collection
This diagram maps the relationship between contest manifests and the resulting artifact bundles.

**Contest Collection Data Flow**
```mermaid
graph TD
    subgraph "Metadata (data/)"
        M["contest-sources.yaml"] -- "kind: inline-from-blog" --> P1["Entry"]
        M -- "kind: github-file" --> P2["Entry"]
    end

    subgraph "Execution (collect_contest_code.py)"
        P1 -- "shutil.copy" --> B["artifacts/blogs/"]
        P2 -- "run_gh api" --> G["GitHub API"]
        B -- "populate" --> S["Staging (.new)"]
        G -- "populate" --> S
    end

    subgraph "Artifact Space (artifacts/contests/)"
        S -- "atomic swap" --> F["submissions/rank-N-author/"]
        F -- "contains" --> C["Winning Kernel (code_path)"]
        F -- "contains" --> PR["PROVENANCE.yaml"]
    end
```
**Sources:** [scripts/collect_contest_code.py:101-137](), [scripts/collect_contest_code.py:157-175](), [data/contest-sources.yaml:10-44]()

---

## 3. GPU Mode NVFP4 Hackathon

The GPU Mode Hackathon focused on optimizing kernels for the **NVFP4 (E2M1)** format on Blackwell B200 GPUs [sources/contests/gpu-mode-nvfp4/problem-1-gemv.md:60-64]().

### 3.1 Problem 1: Batched GEMV
This was a memory-bound challenge where the top performers achieved ~22.4µs geomean latencies [sources/contests/gpu-mode-nvfp4/problem-1-gemv.md:100-103]().
*   **Rank 1 (Simon Veitner)**: Used full PTX assembly with `ld.global.L1::no_allocate` for Matrix A and `L1::evict_last` for Vector B to manage cache pollution [sources/contests/gpu-mode-nvfp4/problem-1-gemv.md:129-137]().
*   **Rank 2 (Yue Zhang)**: Implemented shared memory reduction and ILP optimizations, documented in a 5-step progression from a 100µs CuTe baseline to a 22.9µs final kernel [sources/contests/gpu-mode-nvfp4/problem-1-gemv.md:196-205]().

### 3.2 Extracted Submissions
| Problem | Rank | Author | Technique | Code Status |
| :--- | :--- | :--- | :--- | :--- |
| GEMV | 1 | Simon Veitner | PTX + Cache Policy | `inline-from-blog` |
| GEMV | 2 | Yue Zhang | Shared Memory + ILP | `inline-from-blog` |
| GEMV | 3 | Amandeep | Per-K Specialization | `unavailable` (Discord) |

**Sources:** [sources/contests/gpu-mode-nvfp4/problem-1-gemv.md:34-56](), [data/contest-sources.yaml:12-48](), [artifacts/contests/gpu-mode-nvfp4/problem-1-gemv/submissions/rank-1-simon-veitner/PROVENANCE.yaml:10-31]()

---

## 4. FlashInfer MLSys 2026 Contest

The FlashInfer contest targeted large-scale AI kernel generation for Blackwell, featuring three primary tracks [research-contests.md:120-125]().

### 4.1 Track Highlights
*   **Track A: Fused MoE**: Focuses on fusing routing, dispatch, and dual-GEMM (gate-up + down) with FP8 block-scaling [research-contests.md:154-158]().
*   **Track B: Sparse Attention**: Evaluates Native Sparse Attention (NSA) and FlashMLA implementations [research-contests.md:186-189]().
*   **Track C: Gated Delta Net**: Covers linear attention architectures like Gated Delta Net using Triton 3.6+ [research-contests.md:204-207]().

### 4.2 AI Baseline Management
A unique aspect of this contest is the inclusion of AI-generated baselines (e.g., Gemini 2.5 Pro, GPT-5). These are tracked in `data/contest-sources.yaml` with `kind: unavailable-public` until the organizers release the generated source code [data/contest-sources.yaml:94-105]().

**Sources:** [research-contests.md:126-131](), [data/contest-sources.yaml:92-132]()

---

# Page: Artifact Bundles & Provenance

# Artifact Bundles & Provenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artifacts/blogs/amandeep-nvfp4-attempts/MANIFEST.yaml](artifacts/blogs/amandeep-nvfp4-attempts/MANIFEST.yaml)
- [artifacts/blogs/modular-blackwell-matmul/MANIFEST.yaml](artifacts/blogs/modular-blackwell-matmul/MANIFEST.yaml)
- [artifacts/blogs/nvfp4-format-details/MANIFEST.yaml](artifacts/blogs/nvfp4-format-details/MANIFEST.yaml)
- [artifacts/blogs/simon-nvfp4-gemv/MANIFEST.yaml](artifacts/blogs/simon-nvfp4-gemv/MANIFEST.yaml)
- [artifacts/blogs/simon-nvfp4-gemv/code/PROVENANCE.yaml](artifacts/blogs/simon-nvfp4-gemv/code/PROVENANCE.yaml)
- [artifacts/blogs/tflops-gap-fp4-moe/MANIFEST.yaml](artifacts/blogs/tflops-gap-fp4-moe/MANIFEST.yaml)
- [artifacts/blogs/tflops-gap-fp4-moe/code/PROVENANCE.yaml](artifacts/blogs/tflops-gap-fp4-moe/code/PROVENANCE.yaml)
- [artifacts/blogs/vllm-deepseek-v3-sparse-attention/MANIFEST.yaml](artifacts/blogs/vllm-deepseek-v3-sparse-attention/MANIFEST.yaml)
- [data/phase3-verify-verbatim-audit.md](data/phase3-verify-verbatim-audit.md)
- [scripts/collect_contest_code.py](scripts/collect_contest_code.py)
- [scripts/compute_core_prs.py](scripts/compute_core_prs.py)
- [scripts/extract_blog_code.py](scripts/extract_blog_code.py)
- [scripts/fetch_pr_diff.py](scripts/fetch_pr_diff.py)
- [scripts/verify_core_prs.py](scripts/verify_core_prs.py)
- [scripts/verify_verbatim.py](scripts/verify_verbatim.py)

</details>



The `artifacts/` directory serves as the local repository for all non-markdown assets, including source code, patches, and extracted snippets. This system ensures that the knowledge base remains functional and verifiable even if upstream sources are modified or deleted. Every bundle is governed by a `PROVENANCE.yaml` file that establishes a chain of custody from the original URL to the local byte-stream.

## Artifact Directory Structure

Artifacts are organized by their source type and grouped into logical "bundles." A bundle typically corresponds to a single PR, a blog post, or a contest submission.

| Path | Description | Asset Mode |
|:---|:---|:---|
| `artifacts/prs/<repo>/PR-<N>/` | Full PR bundles including `diff.patch` and selected `key-files/`. | `verbatim`, `upstream-patch` |
| `artifacts/blogs/<slug>/code/` | Standalone source files extracted from blog post markdown. | `extracted` |
| `artifacts/contests/<contest>/<problem>/submissions/` | Participant code collected from GitHub or personal blogs. | `verbatim` |

Sources: `[scripts/fetch_pr_diff.py:42-46]()`, `[scripts/extract_blog_code.py:33-35]()`, `[scripts/collect_contest_code.py:38-41]()`

## Provenance & Manifests

Each bundle contains a `PROVENANCE.yaml` file that acts as the primary metadata record. This file is used by validation tools like `verify_verbatim.py` to ensure the integrity of the local files against upstream sources.

### Key Provenance Fields
*   **`origin_url`**: The canonical upstream URL (e.g., GitHub PR or blog link).
*   **`upstream_sha`**: The specific git commit SHA or "none" for non-git sources.
*   **`retrieved_at`**: ISO-8601 date of the last successful fetch.
*   **`asset_mode`**: Categorization of the asset (e.g., `verbatim`, `extracted`, `derived`).
*   **`files`**: A manifest list containing `local_path`, `mode`, and `sha256`.

### Blog Manifests (`MANIFEST.yaml`)
Blog extractions use an additional `MANIFEST.yaml` at the bundle root to track the relationship between extracted files and the original markdown headings. This allows the system to determine if a blog "contains code" for query purposes.

Sources: `[scripts/fetch_pr_diff.py:11-14]()`, `[scripts/extract_blog_code.py:20-23]()`, `[artifacts/blogs/simon-nvfp4-gemv/code/PROVENANCE.yaml:1-31]()`

## Implementation Logic: PR & Blog Extraction

The following diagram illustrates the transition from the "Natural Language Space" (URLs and blog prose) to the "Code Entity Space" (local artifact bundles) via the primary ingestion scripts.

### Artifact Ingestion Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        URL["origin_url (GitHub/Blog)"]
        PROSE["Blog Markdown / PR Description"]
    end

    subgraph "Code Entity Space (scripts/)"
        FPD["fetch_pr_diff.py"]
        EBC["extract_blog_code.py"]
        CCC["collect_contest_code.py"]
    end

    subgraph "Artifact Bundles (artifacts/)"
        PB["PR Bundle (diff.patch + key-files/)"]
        BB["Blog Bundle (extracted code/)"]
        PROV["PROVENANCE.yaml (SHA-256 Manifest)"]
    end

    URL --> FPD
    URL --> CCC
    PROSE --> EBC
    
    FPD --> PB
    EBC --> BB
    CCC --> PB
    
    PB --> PROV
    BB --> PROV
```
Sources: `[scripts/fetch_pr_diff.py:1-17]()`, `[scripts/extract_blog_code.py:1-4]()`, `[scripts/collect_contest_code.py:1-9]()`

## Size Constraints & Safety

To prevent the repository from becoming unwieldy, strict size caps are enforced during ingestion.

*   **`FILE_SIZE_CAP` (1 MiB)**: Individual files exceeding this limit are replaced with a stub. The manifest entry is marked with `size_cap_truncated: true`.
*   **`BUNDLE_SIZE_CAP` (5 MiB)**: If the total bundle (including the `diff.patch`) exceeds this limit, the patch is omitted to save space.

### Atomic-Swap Pattern
To prevent partial writes from corrupting the artifact tree, `collect_contest_code.py` and `fetch_pr_diff.py` use an atomic-swap pattern. New bundles are written to a `.new` staging directory; once the fetch is successful and validated, the old directory is replaced.

Sources: `[scripts/fetch_pr_diff.py:48-49]()`, `[scripts/collect_contest_code.py:157-171]()`

## Two-Pass PR File Selection

When fetching PR `key-files`, the system uses a two-pass selection logic to ensure relevant code is captured while excluding noise (tests, docs, CI).

1.  **Strict Pass (`path_allowed`)**: Selects files matching `KERNEL_EXTS_C` (.cu, .cpp, etc.) or `KERNEL_EXTS_PY_STRICT` (Python files containing keywords like "triton", "cute", or "attention").
2.  **Relaxed Fallback (`path_allowed_relaxed`)**: If the strict pass returns zero files for a PR already curated into `sources/prs/`, the system falls back to a relaxed check that accepts any non-skipped `.py` file. This ensures control-plane integration code (e.g., `vllm/platforms/cuda.py`) is preserved.

### PR Ingestion & Selection Architecture
```mermaid
graph TD
    subgraph "compute_core_prs.py"
        GC["graph_closure_from_wiki()"]
        CP["apply_cute_dsl_policy()"]
        TP["apply_triton_policy()"]
        MANIFEST["data/core-prs.yaml"]
    end

    subgraph "fetch_pr_diff.py"
        STRICT["path_allowed() (Strict Pass)"]
        RELAX["path_allowed_relaxed() (Fallback)"]
        GH["gh api contents/"]
    end

    GC --> MANIFEST
    CP --> MANIFEST
    TP --> MANIFEST
    
    MANIFEST --> STRICT
    STRICT -- "0 files" --> RELAX
    STRICT -- "match" --> GH
    RELAX -- "match" --> GH
    
    GH --> BUNDLE["artifacts/prs/.../key-files/"]
```
Sources: `[scripts/compute_core_prs.py:67-78]()`, `[scripts/fetch_pr_diff.py:153-188]()`

## Verification & Integrity

The `verify_verbatim.py` script performs byte-level verification. It resolves the upstream PR number and fetches the content at the pinned `upstream_sha` to compare against the local SHA-256 hash.

*   **Verbatim Mode**: Fetches the raw file via GitHub Contents API.
*   **Upstream-Patch Mode**: Validates that the `merge_commit_sha` on GitHub still matches the local `upstream_sha` before fetching the diff.

Sources: `[scripts/verify_verbatim.py:122-130]()`, `[scripts/verify_verbatim.py:133-164]()`, `[data/phase3-verify-verbatim-audit.md:1-5]()`

---

# Page: Validation & Maintenance Tooling

# Validation & Maintenance Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artifacts/blogs/amandeep-nvfp4-attempts/MANIFEST.yaml](artifacts/blogs/amandeep-nvfp4-attempts/MANIFEST.yaml)
- [artifacts/blogs/modular-blackwell-matmul/MANIFEST.yaml](artifacts/blogs/modular-blackwell-matmul/MANIFEST.yaml)
- [data/core-prs.yaml](data/core-prs.yaml)
- [data/cute-dsl-universe.yaml](data/cute-dsl-universe.yaml)
- [data/inclusion-policy.yaml](data/inclusion-policy.yaml)
- [data/phase3-verify-verbatim-audit.md](data/phase3-verify-verbatim-audit.md)
- [index.md](index.md)
- [queries/by-hardware-feature.md](queries/by-hardware-feature.md)
- [queries/by-kernel-type.md](queries/by-kernel-type.md)
- [queries/by-language.md](queries/by-language.md)
- [queries/by-problem.md](queries/by-problem.md)
- [queries/by-repo.md](queries/by-repo.md)
- [queries/by-technique.md](queries/by-technique.md)
- [references/primer.md](references/primer.md)
- [scripts/check_dod_fixtures.py](scripts/check_dod_fixtures.py)
- [scripts/check_version_freshness.py](scripts/check_version_freshness.py)
- [scripts/generate-indices.py](scripts/generate-indices.py)
- [scripts/validate.py](scripts/validate.py)
- [scripts/verify_verbatim.py](scripts/verify_verbatim.py)
- [sources/prs/sglang/PR-21428.md](sources/prs/sglang/PR-21428.md)
- [sources/prs/vllm/PR-23696.md](sources/prs/vllm/PR-23696.md)
- [tests/check_freshness_offline.sh](tests/check_freshness_offline.sh)

</details>



The KernelWiki codebase includes a comprehensive suite of maintenance scripts designed to enforce the "Three-Layer" integrity model. These tools ensure that synthesized knowledge in `wiki/` remains grounded in the evidence corpus of `sources/`, while keeping the `queries/` indices and `artifacts/` bundles synchronized with upstream GitHub data.

## Maintenance Architecture

The maintenance system is divided into four functional domains: structural validation, verbatim verification, freshness auditing, and index generation.

### Tooling Workflow Overview

The following diagram illustrates how the maintenance tools interact with the repository layers and external sources to maintain the knowledge base.

**Knowledge Base Maintenance Flow**
```mermaid
graph TD
    subgraph "Local Workspace"
        [sources/] --> |"validate.py"| [wiki/]
        [wiki/] --> |"generate-indices.py"| [queries/]
        [artifacts/] --> |"check_dod_fixtures.py"| [wiki/]
    end

    subgraph "Upstream Space"
        GitHub["GitHub API / gh CLI"]
    end

    [artifacts/] <--> |"verify_verbatim.py"| GitHub
    [data/version-claims.yaml] <--> |"check_version_freshness.py"| GitHub
    [candidates/] --> |"refresh_candidate_ledger.py"| GitHub

    style GitHub stroke-dasharray: 5 5
```
Sources: [scripts/validate.py:11-16](), [scripts/generate-indices.py:10-13](), [scripts/verify_verbatim.py:29-31]()

---

## 10.1 Schema Validation (`validate.py`)

`scripts/validate.py` is the primary quality gate for the repository. It performs multi-layer checks on Markdown files, enforcing the strict frontmatter schema required for query processing and reproducibility.

*   **Frontmatter Parsing**: Uses a regex-based parser [scripts/validate.py:50-60]() to isolate YAML blocks before validation.
*   **Reproducibility Enforcement**: The `has_compilable_code()` function [scripts/validate.py:150-168]() ensures that any page claiming a reproducibility level of `runnable` or higher actually contains substantive code blocks (minimum 3 non-comment lines) using recognized languages from `data/tags.yaml`.
*   **Asset Quarantine**: Enforces the `ASSET_SOURCE_EXTS` contract [scripts/validate.py:34-42](), ensuring that raw source files (e.g., `.cu`, `.ptx`, `.py`) are stored within `artifacts/` bundles rather than directly in the wiki.
*   **Blackwell Relevance**: Implements AC-9 constraints, requiring that any Hopper-related content justifies its inclusion via the `blackwell_relevance` field.

For details, see [Schema Validation (validate.py)](#10.1).

---

## 10.2 Verbatim Verification (`verify_verbatim.py`)

To prevent "knowledge drift," `scripts/verify_verbatim.py` performs byte-level SHA-256 comparisons between local assets in `artifacts/` and their original upstream sources.

*   **Verification Modes**: Supports `verbatim` (direct file match) and `upstream-patch` (PR diff match) [scripts/verify_verbatim.py:4-6]().
*   **Environment Safety**: Uses a specialized `EnvError` classification [scripts/verify_verbatim.py:33-40]() with an allow-list of substrings (e.g., "connection refused", "rate limit") [scripts/verify_verbatim.py:48-94]() to distinguish between network failures (exit code 2) and actual content mismatches (exit code 1).
*   **PR Resolution**: Implements a heuristic resolution logic to map local bundles back to GitHub PR numbers using directory names, provenance URLs, or filename patterns [scripts/verify_verbatim.py:173-195]().

For details, see [Verbatim Verification (verify_verbatim.py)](#10.2).

---

## 10.3 Freshness & DoD Checks

These tools ensure the knowledge base does not become stale and that every synthesized page meets the "Definition of Done" (DoD).

*   **Freshness Auditing**: `scripts/check_version_freshness.py` monitors `data/version-claims.yaml` and `data/tool-versions.yaml`. It enforces a 180-day staleness limit for general versions and a 30-day limit for candidate ledgers.
*   **Definition of Done**: `scripts/check_dod_fixtures.py` validates that wiki pages have the required assets, minimum line counts, and correct provenance modes before they are considered complete.
*   **Offline Support**: Network isolation for CI environments is enforced via `tests/check_freshness_offline.sh`.

For details, see [Freshness & DoD Checks (check_version_freshness.py, check_dod_fixtures.py)](#10.3).

---

## 10.4 Index Generation & Ledger Management

The final stage of the maintenance pipeline involves updating the navigation structures and the ingestion queue.

*   **Automated Indexing**: `scripts/generate-indices.py` crawls the entire repository to build the Markdown tables in `queries/` [scripts/generate-indices.py:42-65](). It generates specialized views:
    *   `by-problem.md`: Maps symptoms to patterns [scripts/generate-indices.py:68-98]().
    *   `by-language.md`: Groups kernels by DSL (CuTe, Triton, PTX) [queries/by-language.md:1-7]().
    *   `by-hardware-feature.md`: Aggregates pages by SM100 feature tags [scripts/generate-indices.py:125-170]().
*   **Ledger Refresh**: `scripts/refresh_candidate_ledger.py` advances the knowledge cutoff by querying GitHub for new PRs matching the `data/inclusion-policy.yaml` criteria.
*   **Pre-commit Hooks**: `install_precommit_hook.sh` ensures `validate.py` and `generate-indices.py` run automatically before every commit to maintain consistency.

For details, see [Index Generation & Candidate Ledger Refresh](#10.4).

**Code Entity to Navigation Mapping**
```mermaid
classDiagram
    class Frontmatter {
        id: string
        type: enum
        tags: list
        hardware_features: list
    }
    class GenerateIndices {
        collect_all_pages()
        generate_by_problem()
        generate_by_repo()
    }
    class QueryFiles {
        queries/by-problem.md
        queries/by-language.md
        queries/by-repo.md
    }
    Frontmatter --> GenerateIndices : "Input Data"
    GenerateIndices --> QueryFiles : "Output Markdown"
```
Sources: [scripts/generate-indices.py:42](), [scripts/generate-indices.py:68](), [scripts/generate-indices.py:173](), [queries/by-language.md:5-7]()

---

# Page: Schema Validation (validate.py)

# Schema Validation (validate.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [candidates/README.md](candidates/README.md)
- [candidates/flashinfer.yaml](candidates/flashinfer.yaml)
- [data/core-prs-allowlist.yaml](data/core-prs-allowlist.yaml)
- [data/schemas.yaml](data/schemas.yaml)
- [index.md](index.md)
- [queries/by-hardware-feature.md](queries/by-hardware-feature.md)
- [queries/by-kernel-type.md](queries/by-kernel-type.md)
- [queries/by-language.md](queries/by-language.md)
- [queries/by-problem.md](queries/by-problem.md)
- [queries/by-repo.md](queries/by-repo.md)
- [queries/by-technique.md](queries/by-technique.md)
- [scripts/generate-indices.py](scripts/generate-indices.py)
- [scripts/generate-pr-pages.py](scripts/generate-pr-pages.py)
- [scripts/validate.py](scripts/validate.py)
- [sources/prs/vllm/PR-23696.md](sources/prs/vllm/PR-23696.md)

</details>



The `validate.py` script is the primary quality gate for the KernelWiki knowledge base. It enforces structural integrity across the three-layer architecture by validating YAML frontmatter against strict schemas, checking reproducibility requirements for code snippets, and managing the asset quarantine system for source files.

### Implementation Overview

The validator operates as a multi-layer check system that processes every Markdown file in `sources/` and `wiki/`, as well as artifact bundles and candidate ledgers [scripts/validate.py:1-3](). It is integrated into the pre-commit hook and CI pipeline to prevent schema drift.

#### Core Validation Logic
The `validate_file()` function serves as the entry point for per-file checks. It performs the following sequence:
1.  **Frontmatter Extraction**: Uses a regex-based parser (`extract_frontmatter`) to isolate the YAML block [scripts/validate.py:50-61]().
2.  **Type Detection**: Categorizes the page based on its directory path (e.g., `sources/prs/` becomes `source-pr`) [scripts/validate.py:73-101]().
3.  **Schema Mapping**: Matches the detected type to a definition in `data/schemas.yaml` [scripts/validate.py:192-195]().
4.  **Constraint Enforcement**: Validates required fields, controlled vocabulary (tags), and specific cross-field logic (e.g., `merge_sha` is required if `status` is `merged`) [data/schemas.yaml:34-37]().

Sources: [scripts/validate.py:1-101](), [scripts/validate.py:171-203](), [data/schemas.yaml:1-37]()

---

### Key Components & Data Flow

The following diagram illustrates how `validate.py` bridges natural language documentation with the underlying code entities and schema constraints.

**Validation Data Flow: From File to Schema**
```mermaid
graph TD
    subgraph "Filesystem Space"
        MD["Markdown File (.md)"]
        ASSET["Asset Bundle (artifacts/)"]
        LEDGER["Candidate Ledger (.yaml)"]
    end

    subgraph "Code Entity Space (validate.py)"
        EF["extract_frontmatter()"]
        DP["detect_page_type()"]
        VF["validate_file()"]
        HC["has_compilable_code()"]
        VL["validate_ledger()"]
    end

    subgraph "Schema Space (data/)"
        SC["schemas.yaml"]
        TG["tags.yaml"]
        VC["version-claims.yaml"]
    end

    MD --> EF
    EF --> DP
    DP --> VF
    VF -- "Checks Schema" --> SC
    VF -- "Checks Tags" --> TG
    MD -- "Body Content" --> HC
    LEDGER --> VL
    VF -- "AC-11 Registry Check" --> VC
```
Sources: [scripts/validate.py:50-61](), [scripts/validate.py:73-101](), [scripts/validate.py:150-168](), [scripts/validate.py:171-203](), [data/schemas.yaml:1-10]()

---

### Specialized Validation Functions

#### detect_page_type()
This function maps file paths to schema keys. It distinguishes between the four source categories (PRs, Docs, Blogs, Contests) and the six wiki categories (Hardware, Techniques, Patterns, Kernels, Languages, Migration) [scripts/validate.py:73-101]().

#### has_compilable_code() & Reproducibility
For `wiki-kernel` and `wiki-technique` pages, the system enforces a minimum reproducibility ladder.
*   **Ladder Levels**: `concept`, `pseudocode`, `snippet`, `runnable`, `benchmarked` [scripts/validate.py:18]().
*   **Code Indicators**: The validator uses a regex `_CODE_INDICATORS` to detect real Blackwell/Hopper code (e.g., `tcgen05`, `mbarrier`, `tl.dot`, `make_tmem_ptr`) versus ASCII diagrams [scripts/validate.py:129-147]().
*   **Substantive Check**: A snippet must contain at least 3 non-blank, non-comment lines of code to pass the `reproducibility: snippet` requirement [scripts/validate.py:160-168]().

#### validate_ledger()
Validates the `candidates/` directory files. It ensures that every PR entry has a valid decision (`include`, `exclude`, `defer`) and that the metadata matches the GitHub API structure used by `generate-pr-pages.py` [scripts/validate.py:1-16](), [scripts/generate-pr-pages.py:102-142]().

Sources: [scripts/validate.py:18-30](), [scripts/validate.py:73-101](), [scripts/validate.py:129-168](), [scripts/generate-pr-pages.py:102-142]()

---

### Critical Constraints (AC-9, AC-11)

The validator enforces specific architectural contracts defined in the project's "Acceptance Criteria" (AC).

| Constraint | Code Implementation | Description |
| :--- | :--- | :--- |
| **AC-9: Blackwell Relevance** | `validate_file()` check on `blackwell_relevance` | Every Hopper-related page must explicitly define its relevance to Blackwell (e.g., "superseded by tcgen05") [data/schemas.yaml:120](). |
| **AC-11: Single-Field Contract** | `validate_version_claims_registry()` | Ensures that the DEC-1 hybrid registry (`data/version-claims.yaml`) maintains a strict 1:1 mapping between tools and version claims [scripts/validate.py:1-10](). |
| **Asset Quarantine** | `ASSET_SOURCE_EXTS` | Files with extensions like `.cu`, `.ptx`, or `.py` are forbidden from being stored directly in `sources/` and must be quarantined in `artifacts/` bundles [scripts/validate.py:34-42](). |
| **Size Caps** | `FILE_SIZE_CAP_BYTES` | Enforces a 1 MiB limit per file and 5 MiB limit per artifact bundle to prevent repository bloat [scripts/validate.py:21-22](). |

**Asset Quarantine System Logic**
```mermaid
graph LR
    subgraph "Validation Pass"
        F["File Extension"]
        Q["ASSET_SOURCE_EXTS List"]
        D["Directory Check"]
    end

    F -- ".cu, .ptx, .py" --> Q
    Q -- "Is Match?" --> D
    D -- "In wiki/ or sources/?" --> ERR["ERROR: Must move to artifacts/"]
    D -- "In artifacts/?" --> PASS["PASS: Validated via PROVENANCE.yaml"]
```
Sources: [scripts/validate.py:21-42](), [data/schemas.yaml:120-144]()

---

### Schema Definitions (data/schemas.yaml)

The validator uses `data/schemas.yaml` to define the shape of every page type.

| Page Type | Required Fields (Selection) | Key Constraints |
| :--- | :--- | :--- |
| `source-pr` | `id`, `repo`, `pr`, `architectures`, `status` | `merge_sha` required if `status == merged` [data/schemas.yaml:5-37](). |
| `wiki-kernel` | `id`, `reproducibility`, `kernel_types`, `performance_claims` | `reproducibility_minimum: snippet` [data/schemas.yaml:173-203](). |
| `wiki-hardware` | `id`, `type`, `confidence`, `sources`, `aliases` | `id_prefix: hw-` [data/schemas.yaml:106-126](). |
| `artifact-bundle` | `origin_url`, `license`, `asset_mode`, `files` | `upstream_sha` required if `asset_mode == verbatim` [data/schemas.yaml:250-266](). |

Sources: [data/schemas.yaml:5-37](), [data/schemas.yaml:106-126](), [data/schemas.yaml:173-203](), [data/schemas.yaml:250-266]()

---

# Page: Verbatim Verification (verify_verbatim.py)

# Verbatim Verification (verify_verbatim.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artifacts/blogs/amandeep-nvfp4-attempts/MANIFEST.yaml](artifacts/blogs/amandeep-nvfp4-attempts/MANIFEST.yaml)
- [artifacts/blogs/modular-blackwell-matmul/MANIFEST.yaml](artifacts/blogs/modular-blackwell-matmul/MANIFEST.yaml)
- [data/phase3-verify-verbatim-audit.md](data/phase3-verify-verbatim-audit.md)
- [scripts/collect_contest_code.py](scripts/collect_contest_code.py)
- [scripts/compute_core_prs.py](scripts/compute_core_prs.py)
- [scripts/extract_blog_code.py](scripts/extract_blog_code.py)
- [scripts/fetch_pr_diff.py](scripts/fetch_pr_diff.py)
- [scripts/verify_core_prs.py](scripts/verify_core_prs.py)
- [scripts/verify_verbatim.py](scripts/verify_verbatim.py)

</details>



The `verify_verbatim.py` script is a high-integrity maintenance tool designed to ensure that the local knowledge base remains bit-accurate relative to its upstream sources. It performs byte-level SHA-256 comparisons of local assets against GitHub sources, distinguishing between environmental failures (e.g., network issues) and genuine content drift.

### Purpose and Scope
The verifier enforces the **Verbatim Guarantee**: any file marked with `mode: verbatim` or `mode: upstream-patch` in its `PROVENANCE.yaml` must be identical to the version hosted on GitHub at the pinned commit SHA [scripts/verify_verbatim.py:2-10](). This protects the repository against accidental local edits, corruption, or silent upstream changes that would invalidate the "reproducible" status of a kernel.

---

### Verification Logic & Data Flow

The script walks the `artifacts/` directory, parsing `PROVENANCE.yaml` files to identify assets requiring verification. It supports two primary verification modes based on the asset's provenance metadata.

#### 1. Verbatim Mode
Used for individual files (e.g., source code from a repository or a specific commit).
*   **Mechanism**: Uses `gh api` to fetch the base64-encoded content of a file at a specific `upstream_sha` [scripts/verify_verbatim.py:122-130]().
*   **Comparison**: Decodes the upstream content and compares its SHA-256 hash against the local file.

#### 2. Upstream-Patch Mode
Used for `diff.patch` files representing an entire Pull Request.
*   **Mechanism**: Uses `gh pr diff` to retrieve the PR patch [scripts/verify_verbatim.py:163-164]().
*   **Safety Check**: Before verification, the script calls the GitHub API to ensure the `merge_commit_sha` of the PR matches the `upstream_sha` stored in the local provenance [scripts/verify_verbatim.py:151-162](). This prevents verification against amended PRs where the patch has drifted.

#### System Flow: Verification Pipeline
The following diagram illustrates the relationship between the verification script, the local filesystem entities, and the GitHub API.

**Verification Data Flow**
```mermaid
graph TD
    subgraph "Local Workspace"
        V["scripts/verify_verbatim.py"]
        P["artifacts/**/PROVENANCE.yaml"]
        A["Local Assets (e.g., diff.patch, kernel.cu)"]
    end

    subgraph "GitHub (Upstream)"
        G_API["GitHub API (gh api)"]
        G_DIFF["GitHub PR Diff (gh pr diff)"]
    end

    V -- "1. Parse Metadata" --> P
    V -- "2. Read Local Bytes" --> A
    
    P -- "mode: verbatim" --> V
    P -- "mode: upstream-patch" --> V

    V -- "fetch_verbatim()" --> G_API
    V -- "fetch_upstream_patch()" --> G_DIFF
    
    G_API -- "JSON/Base64" --> V
    G_DIFF -- "Patch Bytes" --> V

    V -- "3. Compare SHA-256" --> V
```
Sources: [scripts/verify_verbatim.py:4-6](), [scripts/verify_verbatim.py:122-130](), [scripts/verify_verbatim.py:133-164]()

---

### Environmental vs. Content Failures

A critical feature of the verifier is its ability to distinguish between **Environment Errors** (exit code 2) and **Content Mismatches** (exit code 1). This is managed via the `EnvError` class and the `_ENV_ERROR_HINTS` heuristic [scripts/verify_verbatim.py:33-94]().

| Exit Code | Classification | Meaning | Examples |
| :--- | :--- | :--- | :--- |
| **0** | Success | All assets match upstream exactly. | Byte-identical hashes. |
| **1** | Content Failure | Upstream differs from local. | Local edit, PR rebase/amend. |
| **2** | Env Failure | Check could not be completed. | DNS failure, `gh` not logged in, rate limited. |

The script uses `_looks_like_env_error()` to scan `gh` stderr for substrings like "connection refused", "timeout", or "authentication required" [scripts/verify_verbatim.py:48-99]().

**Entity Mapping: Error Handling**
```mermaid
graph LR
    subgraph "Natural Language Space"
        E1["'I can't reach GitHub'"]
        E2["'The code changed upstream'"]
        E3["'The test passed'"]
    end

    subgraph "Code Entity Space"
        V_MAIN["verify_verbatim.py:main()"]
        HINTS["_ENV_ERROR_HINTS"]
        ENV_ERR["class EnvError"]
        RT_ERR["RuntimeError"]
    end

    E1 --> HINTS
    HINTS --> ENV_ERR
    ENV_ERR --> V_MAIN
    V_MAIN -- "exit 2" --> SHELL["Shell / CI"]

    E2 --> RT_ERR
    RT_ERR --> V_MAIN
    V_MAIN -- "exit 1" --> SHELL

    E3 --> V_MAIN
    V_MAIN -- "exit 0" --> SHELL
```
Sources: [scripts/verify_verbatim.py:8-11](), [scripts/verify_verbatim.py:48-94](), [scripts/verify_verbatim.py:113-120](), [data/phase3-verify-verbatim-audit.md:33-46]()

---

### PR Number Resolution Heuristic

When verifying `upstream-patch` assets, the script must resolve the numeric PR ID from various metadata sources if it is not explicitly provided. The function `_resolve_pr_number()` follows a specific resolution order:

1.  **Directory Name**: Checks if the bundle directory matches the `PR-<N>` pattern [scripts/verify_verbatim.py:182-184]().
2.  **Source ID**: Inspects the `source_pr_id` field in `PROVENANCE.yaml` (e.g., `pr-cutlass-123`) [scripts/verify_verbatim.py:185-188]().
3.  **Origin URL**: Parses the `origin_url` for standard GitHub PR URL patterns [scripts/verify_verbatim.py:189-192]().
4.  **Filename**: Searches for `PR_` or `PR-` markers within the local asset filename [scripts/verify_verbatim.py:193-194]().

Sources: [scripts/verify_verbatim.py:173-194]()

---

### Implementation Details

#### Key Functions
| Function | Role | Source |
| :--- | :--- | :--- |
| `run_gh(args)` | Wrapper for `subprocess.run` that intercepts stderr to raise `EnvError` on network/auth issues. | [scripts/verify_verbatim.py:102-120]() |
| `fetch_verbatim(...)` | Uses the GitHub Contents API to retrieve a file at a specific SHA. | [scripts/verify_verbatim.py:122-130]() |
| `fetch_upstream_patch(...)` | Validates the `merge_commit_sha` before fetching the diff to ensure consistency. | [scripts/verify_verbatim.py:133-164]() |
| `_looks_like_env_error(text)` | Matches `gh` output against `_ENV_ERROR_HINTS`. | [scripts/verify_verbatim.py:97-99]() |

#### Integration with Other Tools
*   **`fetch_pr_diff.py`**: This script initially populates the artifacts and `PROVENANCE.yaml` files that `verify_verbatim.py` checks [scripts/fetch_pr_diff.py:1-16]().
*   **`verify_core_prs.py`**: Reuses the `EnvError` and `_looks_like_env_error` machinery from `verify_verbatim.py` to maintain consistent exit-code behavior across all verification scripts [scripts/verify_core_prs.py:35-41]().

Sources: [scripts/verify_verbatim.py:102-164](), [scripts/fetch_pr_diff.py:1-16](), [scripts/verify_core_prs.py:35-41]()

---

# Page: Freshness & DoD Checks (check_version_freshness.py, check_dod_fixtures.py)

# Freshness & DoD Checks (check_version_freshness.py, check_dod_fixtures.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/core-prs.yaml](data/core-prs.yaml)
- [data/cute-dsl-universe.yaml](data/cute-dsl-universe.yaml)
- [data/inclusion-policy.yaml](data/inclusion-policy.yaml)
- [data/tool-versions.yaml](data/tool-versions.yaml)
- [data/triton-3.6-evidence.md](data/triton-3.6-evidence.md)
- [data/version-claims.yaml](data/version-claims.yaml)
- [references/primer.md](references/primer.md)
- [scripts/check_dod_fixtures.py](scripts/check_dod_fixtures.py)
- [scripts/check_version_freshness.py](scripts/check_version_freshness.py)
- [sources/prs/sglang/PR-21428.md](sources/prs/sglang/PR-21428.md)
- [tests/check_freshness_offline.sh](tests/check_freshness_offline.sh)
- [wiki/languages/triton-blackwell.md](wiki/languages/triton-blackwell.md)

</details>



This page covers the automated quality gates and freshness monitoring systems within KernelWiki. These tools ensure that version-sensitive claims remain accurate as tools like Triton and CUTLASS evolve, and that the "Definition of Done" (DoD) for evidence-backed pages is strictly enforced through asset validation.

## Version-Claims Registry

The knowledge base maintains a hybrid registry for version-sensitive information, primarily tracking Blackwell-related capabilities in the software stack.

### Registry Components
*   **`data/version-claims.yaml`**: The central side of the DEC-1 hybrid registry [data/version-claims.yaml:1-1](). It maps unique claim IDs (e.g., `vs-triton-3.6-blackwell-tcgen05`) to specific tool versions and the files they apply to [data/version-claims.yaml:21-31]().
*   **`data/tool-versions.yaml`**: A deterministic snapshot of tool releases (Triton, CUTLASS, CUDA) including release dates and evidence source IDs [data/tool-versions.yaml:1-25]().
*   **`version_sensitive` pointer**: Wiki pages cite these claims in their frontmatter using a `version_sensitive: <id>` field [wiki/languages/triton-blackwell.md:16-17]().

### Data Flow: Version Validation
The following diagram illustrates how `check_version_freshness.py` and the `validate.py` task verify claims against the registry.

**Diagram: Version Claim Verification Flow**
```mermaid
graph TD
    subgraph "Knowledge Base"
        WIKI["wiki/languages/triton-blackwell.md"]
        CLAIM["data/version-claims.yaml"]
        TV["data/tool-versions.yaml"]
    end

    subgraph "Validation Logic (check_version_freshness.py)"
        V_LOAD["load_yaml()"]
        V_TOOL["check_tool_versions()"]
        V_CLAIM["check_version_claims()"]
        V_LEDGER["check_ledger_freshness()"]
    end

    WIKI -- "cites id" --> CLAIM
    CLAIM -- "references tool version" --> TV
    
    TV -- "provides release date" --> V_TOOL
    CLAIM -- "provides last_verified_at" --> V_CLAIM
    
    V_TOOL -- "flags >180d age" --> WARN["Warning/Info"]
    V_CLAIM -- "flags >180d age" --> WARN
```
Sources: [scripts/check_version_freshness.py:38-113](), [data/version-claims.yaml:21-40](), [data/tool-versions.yaml:18-33]()

---

## Freshness Enforcement (`check_version_freshness.py`)

The `check_version_freshness.py` script performs offline analysis of the registry to identify stale data or inconsistent versioning [scripts/check_version_freshness.py:1-12]().

### Staleness Thresholds
The script enforces two primary staleness constants:
*   `DEFAULT_VERSION_STALENESS_DAYS = 180`: Applied to tool releases and claim verifications [scripts/check_version_freshness.py:34-34]().
*   `DEFAULT_LEDGER_STALENESS_DAYS = 30`: Applied to the `searched_at` field in candidate ledgers [scripts/check_version_freshness.py:35-35]().

### Network Isolation (AC-8)
To ensure reproducibility and speed, the freshness checker is strictly network-free [scripts/check_version_freshness.py:14-17](). This is enforced by a static-analysis shell script, `tests/check_freshness_offline.sh`, which greps for forbidden imports (`urllib`, `requests`) or shell-outs (`gh`, `git fetch`) [tests/check_freshness_offline.sh:10-15]().

### Key Functions
| Function | Purpose |
| :--- | :--- |
| `check_tool_versions()` | Yields warnings if a tool release in `tool-versions.yaml` is older than the threshold or marked `needs-verification` [scripts/check_version_freshness.py:66-84](). |
| `check_version_claims()` | Verifies that claim IDs in the registry have a valid `last_verified_at` and that the `last_verified_release` exists in the tool-versions file [scripts/check_version_freshness.py:86-111](). |
| `check_ledger_freshness()` | Ensures candidate ledgers in `candidates/` have been refreshed within 30 days or match the global `refresh-cutoff.yaml` [scripts/check_version_freshness.py:114-139](). |
| `check_supersession()` | Enforces AC-9 by checking that old `plan-phase*.md` files carry a "Superseded by" header in the first 3 lines [scripts/check_version_freshness.py:141-152](). |

Sources: [scripts/check_version_freshness.py:34-152](), [tests/check_freshness_offline.sh:1-17]()

---

## Definition of Done (DoD) Validation (`check_dod_fixtures.py`)

`check_dod_fixtures.py` validates that the evidence corpus meets the Phase 3 Definition-of-Done requirements (AC-7) [scripts/check_dod_fixtures.py:1-3](). It consumes `data/phase3-dod-fixtures.yaml` to verify that specific questions (e.g., "Does Triton 3.6 support TMEM?") are backed by concrete files.

### Validation Criteria
For every entry in the fixtures file, the script enforces:
1.  **`required_assets`**: At least one file must match each provided glob [scripts/check_dod_fixtures.py:108-112]().
2.  **`required_min_lines`**: At least one file per glob must meet a minimum line count (default 100) to ensure the evidence is substantial [scripts/check_dod_fixtures.py:121-136]().
3.  **`required_provenance_modes`**: Matches the `mode` field (e.g., `verbatim`, `extracted`) in the asset's `PROVENANCE.yaml` against allowed modes [scripts/check_dod_fixtures.py:141-153]().
4.  **`required_bundle_asset_mode`**: Ensures the enclosing bundle (the directory containing `PROVENANCE.yaml`) has the correct `asset_mode` [scripts/check_dod_fixtures.py:160-172]().
5.  **`required_content_patterns`**: Executes regex matches across the aggregate text of all matched files [scripts/check_dod_fixtures.py:177-186]().

### DoD Entity Mapping
The following diagram bridges the high-level DoD requirements to the code entities that resolve them.

**Diagram: DoD Logic to Code Entity Mapping**
```mermaid
classDiagram
    class DoD_Fixture {
        +String question
        +List required_assets
        +Int required_min_lines
        +List required_provenance_modes
    }

    class Check_Logic {
        +find_bundle_root_for(path)
        +load_modes_for_file(file_path)
        +load_bundle_mode_for_file(file_path)
        +check_entry(entry)
    }

    class File_System {
        +PROVENANCE.yaml
        +MANIFEST.yaml
    }

    DoD_Fixture -- Check_Logic : "Input to"
    Check_Logic -- File_System : "Reads metadata from"
    Check_Logic : "check_entry() iterates per-glob matches"
    Check_Logic : "load_modes_for_file() parses PROVENANCE.yaml"
```
Sources: [scripts/check_dod_fixtures.py:26-186](), [data/version-claims.yaml:1-19]()

### Implementation Details
*   **Bundle Resolution**: The script identifies an asset's provenance by walking up the directory tree until it finds a `PROVENANCE.yaml` file [scripts/check_dod_fixtures.py:26-33]().
*   **Mode Resolution**: It specifically looks for the `mode` field within the `files` list of the provenance manifest to distinguish between verbatim upstream code and locally derived content [scripts/check_dod_fixtures.py:36-54]().

Sources: [scripts/check_dod_fixtures.py:26-72]()

---

# Page: Index Generation & Candidate Ledger Refresh

# Index Generation & Candidate Ledger Refresh

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/refresh-search-results.yaml](data/refresh-search-results.yaml)
- [index.md](index.md)
- [queries/by-hardware-feature.md](queries/by-hardware-feature.md)
- [queries/by-kernel-type.md](queries/by-kernel-type.md)
- [queries/by-language.md](queries/by-language.md)
- [queries/by-problem.md](queries/by-problem.md)
- [queries/by-repo.md](queries/by-repo.md)
- [queries/by-technique.md](queries/by-technique.md)
- [scripts/generate-indices.py](scripts/generate-indices.py)
- [scripts/refresh_candidate_ledger.py](scripts/refresh_candidate_ledger.py)
- [scripts/validate.py](scripts/validate.py)
- [sources/prs/vllm/PR-23696.md](sources/prs/vllm/PR-23696.md)

</details>



This page covers the automated systems responsible for maintaining the KernelWiki's queryable index layer and the workflow for advancing the knowledge cutoff through candidate ledger refreshes.

## Index Generation (`generate-indices.py`)

The `scripts/generate-indices.py` script is responsible for synthesizing the Layer 3 `queries/` directory from the frontmatter metadata found in Layer 1 (sources) and Layer 2 (wiki) `[scripts/generate-indices.py:1-2]()`. This ensures that the knowledge base remains navigable as new pages are added or existing metadata is updated.

### Core Implementation
The script performs a global scan of the repository to build a unified view of the knowledge graph:
1.  **`collect_all_pages()`**: Iterates through `sources/` and `wiki/` to extract YAML frontmatter from all Markdown files `[scripts/generate-indices.py:42-49]()`. It injects internal metadata such as `_path` and `_dir` to facilitate relative link generation `[scripts/generate-indices.py:56-57]()`.
2.  **Redundant Indexing**: The generator utilizes a "tags" field to enable many-to-many relationships. For instance, `generate_by_hardware_feature` merges explicit `hardware_features` fields with hardware-related tags found in the `tags` field to ensure comprehensive coverage `[scripts/generate-indices.py:138-148]()`.
3.  **Cross-Reference Resolution**: When generating the "By Problem" index, the script resolves technique IDs listed in `candidate_techniques` into clickable Markdown links by matching them against the global `id_map` `[scripts/generate-indices.py:88-95]()`.

### Generated Indices
The script produces several specialized navigation pages:
*   **`by-problem.md`**: Maps symptoms (e.g., `low-sm-utilization`) to pattern pages and candidate techniques `[scripts/generate-indices.py:68-79]()`.
*   **`by-language.md`**: Groups guides and related source pages by programming language or DSL (e.g., `cuda-cpp`, `cute-dsl`, `triton`) `[scripts/generate-indices.py:214-219]()`.
*   **`by-repo.md`**: Organizes PR-based source pages by their upstream repository (e.g., `NVIDIA/cutlass`), sorted by date `[scripts/generate-indices.py:173-186]()`.
*   **`by-hardware-feature.md`**: Aggregates all pages referencing specific SM100/SM90 features like `tcgen05`, `tmem`, or `clc` `[scripts/generate-indices.py:125-131]()`.

### Natural Language to Code Entity Mapping: Indexing
The following diagram illustrates how the `generate-indices.py` script bridges natural language concepts (Problems, Features) to specific code entities (Files, IDs).

**Diagram: Index Generation Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Symptom["Symptom (e.g. 'tail-effect')"]
        Feature["Hardware Feature (e.g. 'tmem')"]
    end

    subgraph "Code Entity Space: scripts/generate-indices.py"
        collect_all_pages["collect_all_pages()"]
        extract_frontmatter["extract_frontmatter()"]
        id_map["id_map (dict)"]
        
        subgraph "Output: queries/"
            ByProblem["by-problem.md"]
            ByHardware["by-hardware-feature.md"]
            ByLanguage["by-language.md"]
        end
    end

    subgraph "Layer 1 & 2 Files"
        WikiPage["wiki/*.md (ID: technique-tmem)"]
        SourcePage["sources/prs/*.md (Tags: clc)"]
    end

    WikiPage --> extract_frontmatter
    SourcePage --> extract_frontmatter
    extract_frontmatter --> collect_all_pages
    collect_all_pages --> id_map
    
    id_map --> ByProblem
    id_map --> ByHardware
    id_map --> ByLanguage
    
    Symptom -.-> ByProblem
    Feature -.-> ByHardware
```
Sources: `[scripts/generate-indices.py:42-65]()`, `[scripts/generate-indices.py:68-98]()`, `[scripts/generate-indices.py:125-170]()`.

## Candidate Ledger Refresh

To keep the wiki current with upstream developments, the `scripts/refresh_candidate_ledger.py` utility advances the "knowledge cutoff" by querying GitHub for new relevant PRs.

### Workflow & Determinism
1.  **GitHub Search**: The script calls `gh search prs` for each repository defined in `REPO_SLUG_TO_FULL` `[scripts/refresh_candidate_ledger.py:45-52]()`. It uses the `keywords_used` defined in each ledger to find new candidates `[scripts/refresh_candidate_ledger.py:5-6]()`.
2.  **Deterministic Artifacts**: To ensure CI stability, the script emits byte-stable YAML files. `data/refresh-search-results.yaml` records the PR numbers seen during the search, sorted ascending `[scripts/refresh_candidate_ledger.py:158-172]()`.
3.  **Ledger Updates**: New PRs are injected into the respective `candidates/<repo>.yaml` files with a default `decision: defer` status and a `reason: needs-triage` `[scripts/refresh_candidate_ledger.py:118-130]()`.
4.  **Cutoff Synchronization**: The script updates `data/refresh-cutoff.yaml` and the `searched_at` field in each ledger to the new `--cutoff` date `[scripts/refresh_candidate_ledger.py:146-155]()`.

### Data Flow: Knowledge Cutoff Advancement
The diagram below shows how the refresh script interacts with the GitHub API and local state files to move the system's knowledge horizon.

**Diagram: Ledger Refresh Mechanism**
```mermaid
graph LR
    subgraph "External: GitHub API"
        GH_Search["gh search prs"]
    end

    subgraph "Code Entity Space: refresh_candidate_ledger.py"
        gh_search_prs["gh_search_prs()"]
        update_ledger["update_ledger()"]
        write_search_results["write_search_results()"]
    end

    subgraph "Local State: data/ & candidates/"
        Cutoff["data/refresh-cutoff.yaml"]
        SearchResults["data/refresh-search-results.yaml"]
        Ledger["candidates/cutlass.yaml"]
    end

    GH_Search --> gh_search_prs
    gh_search_prs --> update_ledger
    gh_search_prs --> write_search_results
    
    update_ledger --> Ledger
    write_search_results --> SearchResults
    write_search_results --> Cutoff
```
Sources: `[scripts/refresh_candidate_ledger.py:58-81]()`, `[scripts/refresh_candidate_ledger.py:103-143]()`, `[scripts/refresh_candidate_ledger.py:158-180]()`.

## Maintenance & Pre-commit Hooks

The integrity of the indices and ledgers is enforced via automated checks.

### Pre-commit Hook Installation
The `install_precommit_hook.sh` script (referenced in Section 10.4) configures the local environment to run `scripts/validate.py` before every commit. This prevents malformed frontmatter or inconsistent indices from entering the repository.

### Validation Integration
`scripts/validate.py` performs several checks relevant to indexing:
*   **Language Validation**: Ensures that code blocks use languages defined in `data/tags.yaml` `[scripts/validate.py:117-125]()`.
*   **Substantive Code Detection**: Uses `_CODE_INDICATORS` (regex for keywords like `tcgen05`, `__global__`, `tl.dot`) to verify that pages claiming to have code actually contain substantive implementation rather than just stubs `[scripts/validate.py:129-147]()`.
*   **ID Uniqueness**: Validates that every `id` in the frontmatter is unique and follows the required prefix (e.g., `technique-`, `hw-`) `[scripts/validate.py:204-206]()`.

| Script | Purpose | Key Files Modified/Read |
| :--- | :--- | :--- |
| `generate-indices.py` | Updates Layer 3 Markdown indices | `queries/*.md`, `data/tags.yaml` |
| `refresh_candidate_ledger.py` | Fetches new PR candidates | `candidates/*.yaml`, `data/refresh-cutoff.yaml` |
| `validate.py` | Enforces schema and integrity | `sources/`, `wiki/`, `artifacts/` |

Sources: `[scripts/validate.py:1-15]()`, `[scripts/validate.py:129-147]()`, `[scripts/generate-indices.py:1-13]()`, `[scripts/refresh_candidate_ledger.py:39-52]()`.

---

# Page: Source Repository Coverage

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

# Page: CUTLASS & NVIDIA PRs

# CUTLASS & NVIDIA PRs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artifacts/prs/cutlass/PR-2139/key-files/examples/67_hopper_fp8_warp_specialized_gemm_with_blockwise_scaling/67_hopper_fp8_warp_specialized_gemm_with_blockwise_scaling.cu](artifacts/prs/cutlass/PR-2139/key-files/examples/67_hopper_fp8_warp_specialized_gemm_with_blockwise_scaling/67_hopper_fp8_warp_specialized_gemm_with_blockwise_scaling.cu)
- [artifacts/prs/cutlass/PR-2139/key-files/examples/67_hopper_fp8_warp_specialized_gemm_with_blockwise_scaling/67_hopper_fp8_warp_specialized_gemm_with_groupwise_scaling.cu](artifacts/prs/cutlass/PR-2139/key-files/examples/67_hopper_fp8_warp_specialized_gemm_with_blockwise_scaling/67_hopper_fp8_warp_specialized_gemm_with_groupwise_scaling.cu)
- [artifacts/prs/cutlass/PR-2139/key-files/examples/67_hopper_fp8_warp_specialized_gemm_with_blockwise_scaling/hopper_fp8_commandline.hpp](artifacts/prs/cutlass/PR-2139/key-files/examples/67_hopper_fp8_warp_specialized_gemm_with_blockwise_scaling/hopper_fp8_commandline.hpp)
- [artifacts/prs/cutlass/PR-2139/key-files/examples/68_hopper_fp8_warp_specialized_grouped_gemm_with_blockwise_scaling/68_hopper_fp8_warp_specialized_grouped_gemm_with_blockwise_scaling.cu](artifacts/prs/cutlass/PR-2139/key-files/examples/68_hopper_fp8_warp_specialized_grouped_gemm_with_blockwise_scaling/68_hopper_fp8_warp_specialized_grouped_gemm_with_blockwise_scaling.cu)
- [artifacts/prs/cutlass/PR-2139/key-files/examples/68_hopper_fp8_warp_specialized_grouped_gemm_with_blockwise_scaling/hopper_fp8_commandline.hpp](artifacts/prs/cutlass/PR-2139/key-files/examples/68_hopper_fp8_warp_specialized_grouped_gemm_with_blockwise_scaling/hopper_fp8_commandline.hpp)
- [artifacts/prs/cutlass/PR-2139/key-files/examples/68_hopper_fp8_warp_specialized_grouped_gemm_with_blockwise_scaling/reference/host/gemm_with_groupwise_scaling.h](artifacts/prs/cutlass/PR-2139/key-files/examples/68_hopper_fp8_warp_specialized_grouped_gemm_with_blockwise_scaling/reference/host/gemm_with_groupwise_scaling.h)
- [artifacts/prs/cutlass/PR-2139/key-files/examples/81_blackwell_gemm_blockwise/81_blackwell_gemm_blockwise.cu](artifacts/prs/cutlass/PR-2139/key-files/examples/81_blackwell_gemm_blockwise/81_blackwell_gemm_blockwise.cu)
- [artifacts/prs/cutlass/PR-2139/key-files/examples/81_blackwell_gemm_blockwise/81_blackwell_gemm_groupwise.cu](artifacts/prs/cutlass/PR-2139/key-files/examples/81_blackwell_gemm_blockwise/81_blackwell_gemm_groupwise.cu)
- [artifacts/prs/cutlass/PR-2139/key-files/include/cutlass/detail/sm100_blockwise_scale_layout.hpp](artifacts/prs/cutlass/PR-2139/key-files/include/cutlass/detail/sm100_blockwise_scale_layout.hpp)
- [artifacts/prs/cutlass/PR-2139/key-files/include/cutlass/gemm/collective/builders/sm100_blockwise_umma_builder.inl](artifacts/prs/cutlass/PR-2139/key-files/include/cutlass/gemm/collective/builders/sm100_blockwise_umma_builder.inl)
- [sources/docs/cutlass-changelog-sm100.md](sources/docs/cutlass-changelog-sm100.md)
- [sources/prs/cutlass/PR-2033.md](sources/prs/cutlass/PR-2033.md)
- [sources/prs/cutlass/PR-2037.md](sources/prs/cutlass/PR-2037.md)
- [sources/prs/cutlass/PR-2130.md](sources/prs/cutlass/PR-2130.md)
- [sources/prs/cutlass/PR-2134.md](sources/prs/cutlass/PR-2134.md)
- [sources/prs/cutlass/PR-2167.md](sources/prs/cutlass/PR-2167.md)
- [sources/prs/cutlass/PR-2220.md](sources/prs/cutlass/PR-2220.md)
- [sources/prs/cutlass/PR-2267.md](sources/prs/cutlass/PR-2267.md)
- [sources/prs/cutlass/PR-2291.md](sources/prs/cutlass/PR-2291.md)
- [sources/prs/cutlass/PR-2292.md](sources/prs/cutlass/PR-2292.md)
- [sources/prs/cutlass/PR-2333.md](sources/prs/cutlass/PR-2333.md)
- [sources/prs/cutlass/PR-2466.md](sources/prs/cutlass/PR-2466.md)
- [sources/prs/cutlass/PR-2472.md](sources/prs/cutlass/PR-2472.md)
- [sources/prs/cutlass/PR-2921.md](sources/prs/cutlass/PR-2921.md)
- [sources/prs/flashinfer/PR-1025.md](sources/prs/flashinfer/PR-1025.md)
- [sources/prs/flashinfer/PR-1050.md](sources/prs/flashinfer/PR-1050.md)
- [sources/prs/flashinfer/PR-1089.md](sources/prs/flashinfer/PR-1089.md)
- [sources/prs/flashinfer/PR-1129.md](sources/prs/flashinfer/PR-1129.md)
- [sources/prs/flashinfer/PR-1136.md](sources/prs/flashinfer/PR-1136.md)
- [sources/prs/flashinfer/PR-1160.md](sources/prs/flashinfer/PR-1160.md)
- [sources/prs/flashinfer/PR-1213.md](sources/prs/flashinfer/PR-1213.md)
- [sources/prs/flashinfer/PR-1227.md](sources/prs/flashinfer/PR-1227.md)
- [sources/prs/flashinfer/PR-1234.md](sources/prs/flashinfer/PR-1234.md)
- [sources/prs/flashinfer/PR-1265.md](sources/prs/flashinfer/PR-1265.md)
- [sources/prs/flashinfer/PR-1548.md](sources/prs/flashinfer/PR-1548.md)
- [sources/prs/flashinfer/PR-1668.md](sources/prs/flashinfer/PR-1668.md)
- [sources/prs/flashinfer/PR-2387.md](sources/prs/flashinfer/PR-2387.md)
- [sources/prs/sglang/PR-3056.md](sources/prs/sglang/PR-3056.md)
- [sources/prs/sglang/PR-5390.md](sources/prs/sglang/PR-5390.md)
- [sources/prs/sglang/PR-5432.md](sources/prs/sglang/PR-5432.md)
- [sources/prs/vllm/PR-16032.md](sources/prs/vllm/PR-16032.md)

</details>



This page covers the integration and evolution of Blackwell (SM100) support within the NVIDIA/cutlass repository and related NVIDIA-led performance PRs in the ecosystem. It documents the transition from Hopper (SM90) to Blackwell-native primitives, including the 5th generation Tensor Core (tcgen05), Tensor Memory (TMEM), and Cluster Launch Control (CLC).

## Overview of Blackwell Support in CUTLASS

CUTLASS began introducing Blackwell support in version 3.8.0 (January 2025), establishing the foundational abstractions for SM100 hardware features [sources/docs/cutlass-changelog-sm100.md:113-127](). The evolution progressed through version 4.5.0, adding sophisticated support for Multi-head Latent Attention (MLA), block-scaled formats (NVFP4), and persistent kernel scheduling.

### Key Release Milestones
| Version | Date | Major Blackwell Features |
|---------|------|--------------------------|
| 3.8.0 | Jan 2025 | First SM100 support: `tcgen05`, TMEM, CLC, FP4/FP6 formats [sources/docs/cutlass-changelog-sm100.md:113-122]() |
| 3.9.0 | Apr 2025 | MLA, Distributed GEMM, NVFP4, Sparse block-scaled [sources/docs/cutlass-changelog-sm100.md:102-111]() |
| 4.0.0 | Jun 2025 | CuTe DSL Python layer, Persistent GEMM, FMHA [sources/docs/cutlass-changelog-sm100.md:92-100]() |
| 4.3.0 | Nov 2025 | MoE API, 84% SOL tutorial, L2 cache evict priority [sources/docs/cutlass-changelog-sm100.md:52-70]() |
| 4.5.0 | Mar 2026 | Green context SM partitioning, CUDA 13.2 optimizations [sources/docs/cutlass-changelog-sm100.md:17-21]() |

Sources: [sources/docs/cutlass-changelog-sm100.md:1-150]()

## Multi-Head Latent Attention (MLA) Implementation

MLA, used in DeepSeek-V2/V3 models, presents unique challenges due to asymmetric dimensions: $d_{qk}=192$ and $d_{vo}=128$ [sources/prs/cutlass/PR-2472.md:55-63](). CUTLASS Example 77 provides the reference implementation for both forward and backward passes on SM100.

### MLA Forward Pass
The forward pass uses a custom pipeline, `PipelineTmaAsyncMla`, to handle the mismatch between $tileK$ and $tileV$ dimensions [sources/prs/cutlass/PR-2472.md:67-71](). It leverages TMEM to store accumulators, which is critical for the large 192-dimension query/key projections [sources/prs/cutlass/PR-2472.md:71-72]().

### MLA Backward Pass
The backward pass (`sm100_fmha_bwd_mla_kernel_tma_warpspecialized.hpp`) manages the simultaneous computation of $dQ$, $dK$, and $dV$ [sources/prs/cutlass/PR-2466.md:58-60](). 
- **Tile Config**: Optimized at $Q\_TILE=64$ and $KV\_TILE=128$ [sources/prs/cutlass/PR-2466.md:65]().
- **TMEM Management**: Uses dedicated regions for $dK$ (128x192) and $dV$ (128x128), while storing the $P$ matrix in SMEM to preserve TMEM for gradient accumulators [sources/prs/cutlass/PR-2466.md:68-72]().

### MLA System Integration Diagram
This diagram shows how CUTLASS MLA primitives are exposed through higher-level frameworks like vLLM and SGLang.

```mermaid
graph TD
    subgraph "SGLang / vLLM (Python)"
        SGL["cutlass_mla_backend.py"] -- "calls" --> VLLM_OPS["ops.tcgen05_mla_decode"]
    end

    subgraph "CUTLASS / CUDA (C++)"
        VLLM_OPS -- "wraps" --> KERNEL["sm100_fmha_mla_tma_warpspecialized.hpp"]
        KERNEL -- "uses" --> TCGEN05["tcgen05 MMA Atoms"]
        KERNEL -- "uses" --> TMEM_ALLOC["TMEM Accumulators"]
        KERNEL -- "uses" --> TMA_MLA["PipelineTmaAsyncMla"]
    end

    subgraph "Hardware (SM100)"
        TCGEN05 -- "executes" --> SM_CORE["Blackwell Tensor Core"]
        TMEM_ALLOC -- "allocates" --> TMEM_HW["256KB Tensor Memory"]
    end
```
Sources: [sources/prs/cutlass/PR-2472.md:43-48](), [sources/prs/vllm/PR-16032.md:65-77](), [sources/prs/sglang/PR-5390.md:56-62]()

## Block-wise and Group-wise Scaling

Blackwell introduces native support for block-scaled data formats like NVFP4. CUTLASS implements this via the `Sm100BlockwiseScaleConfig` and specialized builders [artifacts/prs/cutlass/PR-2139/key-files/examples/81_blackwell_gemm_blockwise/81_blackwell_gemm_groupwise.cu:103-106]().

### Implementation Details
- **Alignment**: Scaling factors often require 16B alignment [artifacts/prs/cutlass/PR-2139/key-files/examples/81_blackwell_gemm_blockwise/81_blackwell_gemm_groupwise.cu:108-111]().
- **Collective Builder**: Uses `KernelTmaWarpSpecializedBlockwise1SmSm100` for mainloop construction [artifacts/prs/cutlass/PR-2139/key-files/examples/81_blackwell_gemm_blockwise/81_blackwell_gemm_groupwise.cu:132-133]().
- **Granularity**: Common configurations use `ScaleGranularityM=1`, `ScaleGranularityN=128`, and `ScaleGranularityK=128` [artifacts/prs/cutlass/PR-2139/key-files/examples/81_blackwell_gemm_blockwise/81_blackwell_gemm_groupwise.cu:103-105]().

Sources: [artifacts/prs/cutlass/PR-2139/key-files/examples/81_blackwell_gemm_blockwise/81_blackwell_gemm_groupwise.cu:73-142]()

## Blackwell-Optimized Inference Backends

NVIDIA and community contributors have integrated CUTLASS Blackwell kernels into inference engines to bypass bottlenecks in generic libraries like cuBLAS.

### TGV GEMM (Tensor-core General-purpose Vector)
TGV GEMM is a custom BF16 backend in FlashInfer optimized for small-batch LLM decode [sources/prs/flashinfer/PR-1668.md:49-52]().
- **PDL Support**: Leverages Programmatic Dependent Launch (`-DCUTLASS_ENABLE_GDC_FOR_SM100=1`) to reduce launch overhead [sources/prs/flashinfer/PR-1668.md:59-61]().
- **Performance**: Achieves ~60% speedup over cuBLAS for small problem sizes on B200 [sources/prs/flashinfer/PR-1668.md:77-79]().

### Mamba Selective State Update
For Mamba models, Blackwell requires a shift from "vertical" (warp-level reduction) to "horizontal" (sequential per-thread) processing [sources/prs/flashinfer/PR-2387.md:41-45]().
- **Horizontal Pattern**: Individual threads process multiple row elements sequentially, eliminating the warp-shuffle bottleneck [sources/prs/flashinfer/PR-2387.md:49-50]().
- **Shared Storage**: Uses `SharedStorageHorizontal` and bank-conflict-free indexing via `conflict_free_column()` [sources/prs/flashinfer/PR-2387.md:50-53]().

### Code Entity Mapping: Selective State Update
```mermaid
classDiagram
    class selective_state_update {
        <<Kernel>>
        +consumer_func_horizontal()
        +SharedStorageHorizontal storage
    }
    class SharedStorageHorizontal {
        +smem_buffer
        +mbarrier_phase
    }
    selective_state_update ..> SharedStorageHorizontal : uses
    selective_state_update ..> conflict_free_column : indexing
    selective_state_update ..> tcgen05 : hardware
```
Sources: [sources/prs/flashinfer/PR-2387.md:49-71]()

## Performance Summary: Blackwell vs. Baseline

The following table summarizes performance gains reported in NVIDIA-led PRs when moving to SM100-optimized CUTLASS kernels.

| Kernel Type | Hardware | Baseline | Blackwell-Optimized | Improvement |
|-------------|----------|----------|---------------------|-------------|
| MLA Decode | B200 | Triton (8,227 tok/s) | CUTLASS (10,447 tok/s) | +27% [sources/prs/sglang/PR-5390.md:74-80]() |
| Small GEMM | B200 | cuBLAS | TGV GEMM | +60% [sources/prs/flashinfer/PR-1668.md:77-79]() |
| MLA Bwd | B200 | - | ~1015 TFLOPS (FP8) | Near Peak [sources/prs/cutlass/PR-2466.md:91-93]() |
| Fused MoE | B200 | - | SplitK + SM100 Scheduling | Parallelism Fix [sources/prs/flashinfer/PR-1548.md:49-53]() |

Sources: [sources/prs/sglang/PR-5390.md:74-80](), [sources/prs/flashinfer/PR-1668.md:77-79](), [sources/prs/cutlass/PR-2466.md:91-93](), [sources/prs/flashinfer/PR-1548.md:49-53]()

---

# Page: vLLM, SGLang & FlashInfer PRs

# vLLM, SGLang & FlashInfer PRs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artifacts/prs/sglang/PR-21780/PROVENANCE.yaml](artifacts/prs/sglang/PR-21780/PROVENANCE.yaml)
- [artifacts/prs/sglang/PR-21780/key-files/python/sglang/check_env.py](artifacts/prs/sglang/PR-21780/key-files/python/sglang/check_env.py)
- [artifacts/prs/sglang/PR-21780/key-files/python/sglang/cli/killall.py](artifacts/prs/sglang/PR-21780/key-files/python/sglang/cli/killall.py)
- [artifacts/prs/sglang/PR-21780/key-files/python/sglang/srt/server_args.py](artifacts/prs/sglang/PR-21780/key-files/python/sglang/srt/server_args.py)
- [artifacts/prs/sglang/PR-21780/key-files/python/sglang/srt/utils/common.py](artifacts/prs/sglang/PR-21780/key-files/python/sglang/srt/utils/common.py)
- [artifacts/prs/vllm/PR-22738/PROVENANCE.yaml](artifacts/prs/vllm/PR-22738/PROVENANCE.yaml)
- [artifacts/prs/vllm/PR-22738/key-files/vllm/platforms/cuda.py](artifacts/prs/vllm/PR-22738/key-files/vllm/platforms/cuda.py)
- [artifacts/prs/vllm/PR-34597/PROVENANCE.yaml](artifacts/prs/vllm/PR-34597/PROVENANCE.yaml)
- [artifacts/prs/vllm/PR-34597/diff.patch](artifacts/prs/vllm/PR-34597/diff.patch)
- [artifacts/prs/vllm/PR-34597/key-files/vllm/v1/attention/backends/mla/triton_mla.py](artifacts/prs/vllm/PR-34597/key-files/vllm/v1/attention/backends/mla/triton_mla.py)
- [artifacts/prs/vllm/PR-34597/key-files/vllm/v1/attention/ops/triton_decode_attention.py](artifacts/prs/vllm/PR-34597/key-files/vllm/v1/attention/ops/triton_decode_attention.py)
- [artifacts/prs/vllm/PR-37303/PROVENANCE.yaml](artifacts/prs/vllm/PR-37303/PROVENANCE.yaml)
- [artifacts/prs/vllm/PR-37303/key-files/vllm/v1/attention/backend.py](artifacts/prs/vllm/PR-37303/key-files/vllm/v1/attention/backend.py)
- [artifacts/prs/vllm/PR-37303/key-files/vllm/v1/attention/backends/mamba_attn.py](artifacts/prs/vllm/PR-37303/key-files/vllm/v1/attention/backends/mamba_attn.py)
- [artifacts/prs/vllm/PR-37303/key-files/vllm/v1/attention/backends/utils.py](artifacts/prs/vllm/PR-37303/key-files/vllm/v1/attention/backends/utils.py)
- [artifacts/prs/vllm/PR-39752/PROVENANCE.yaml](artifacts/prs/vllm/PR-39752/PROVENANCE.yaml)
- [artifacts/prs/vllm/PR-39752/key-files/vllm/model_executor/layers/attention/mla_attention.py](artifacts/prs/vllm/PR-39752/key-files/vllm/model_executor/layers/attention/mla_attention.py)
- [data/triton-universe.yaml](data/triton-universe.yaml)
- [sources/prs/cutlass/PR-2139.md](sources/prs/cutlass/PR-2139.md)
- [sources/prs/cutlass/PR-2161.md](sources/prs/cutlass/PR-2161.md)
- [sources/prs/cutlass/PR-2946.md](sources/prs/cutlass/PR-2946.md)
- [sources/prs/flashinfer/PR-1681.md](sources/prs/flashinfer/PR-1681.md)
- [sources/prs/flashinfer/PR-1695.md](sources/prs/flashinfer/PR-1695.md)
- [sources/prs/flashinfer/PR-1850.md](sources/prs/flashinfer/PR-1850.md)
- [sources/prs/sglang/PR-20305.md](sources/prs/sglang/PR-20305.md)
- [sources/prs/sglang/PR-3529.md](sources/prs/sglang/PR-3529.md)
- [sources/prs/vllm/PR-13571.md](sources/prs/vllm/PR-13571.md)
- [sources/prs/vllm/PR-22738.md](sources/prs/vllm/PR-22738.md)
- [sources/prs/vllm/PR-34597.md](sources/prs/vllm/PR-34597.md)

</details>



This page documents the integration of Blackwell (SM100) hardware features and DeepSeek-V3 optimizations across the three primary inference engines: vLLM, SGLang, and FlashInfer. The coverage focuses on Multi-head Latent Attention (MLA) backends, FP8/FP4 quantization support, and platform-specific dispatch logic for tcgen05 hardware.

## Multi-head Latent Attention (MLA) Backends

MLA optimization is a central theme across these repositories, specifically for supporting DeepSeek-V3. On Blackwell hardware, the standard FlashAttention-2/3 backends are often bypassed in favor of specialized Triton or CUTLASS implementations that can handle the latent vector structure of MLA.

### Triton MLA with FP8 KV Cache (vLLM)
vLLM PR-34597 introduces FP8 KV cache support for the Triton MLA backend. This is critical for Blackwell (SM100) as it is currently the primary MLA backend for that architecture [sources/prs/vllm/PR-34597.md:39-41]().

The implementation utilizes a two-stage Triton kernel:
1.  **Stage 1 (`_fwd_kernel_stage1`)**: Computes partial attention scores. It includes logic to dequantize FP8 K/V buffers on-the-load using provided scale factors [artifacts/prs/vllm/PR-34597/key-files/vllm/v1/attention/ops/triton_decode_attention.py:137-158]().
2.  **Stage 2**: Merges partial results from different KV splits [artifacts/prs/vllm/PR-34597/key-files/vllm/v1/attention/ops/triton_decode_attention.py:7-8]().

**Data Flow: Triton MLA Decode**
The diagram below illustrates the data flow from the `TritonMLAImpl` to the JIT-compiled Triton kernels.

Title: vLLM Triton MLA FP8 Data Flow
```mermaid
graph TD
    subgraph "Python Space (vLLM Model Executor)"
        A["TritonMLAImpl::forward_mqa"] --> B["decode_attention_fwd"]
    end

    subgraph "Triton Kernel Space"
        B --> C["_fwd_kernel_stage1"]
        C --> D["_fwd_kernel_stage2"]
    end

    subgraph "Memory / Buffers"
        E[("FP8 KV Cache")] -- "Dequant on Load" --> C
        F[("k_scale / v_scale")] --> C
        G[("attn_logits (Partial)")] --> D
    end

    style A stroke-width:2px
    style C stroke-width:2px
```
Sources: [artifacts/prs/vllm/PR-34597/key-files/vllm/v1/attention/backends/mla/triton_mla.py:131-192](), [artifacts/prs/vllm/PR-34597/key-files/vllm/v1/attention/ops/triton_decode_attention.py:60-192]()

### CUTLASS MLA Selection on SM100
While Triton provides a functional path, `CUTLASS_MLA` is the high-performance target for Blackwell. vLLM PR-22738 fixes the platform dispatch logic to ensure `CUTLASS_MLA` is the default on SM100 [sources/prs/vllm/PR-22738.md:39-43]().

The logic in `vllm/platforms/cuda.py` forces specific block sizes depending on the backend:
*   **FlashMLA**: Block size 64 [artifacts/prs/vllm/PR-22738/key-files/vllm/platforms/cuda.py:169-173]().
*   **CUTLASS MLA**: Block size 128 [artifacts/prs/vllm/PR-22738/key-files/vllm/platforms/cuda.py:175-178]().

Sources: [artifacts/prs/vllm/PR-22738/key-files/vllm/platforms/cuda.py:142-178](), [sources/prs/vllm/PR-22738.md:47-50]()

## Blackwell Platform Detection

Reliable detection of SM100 (tcgen05) is required to trigger Blackwell-specific kernels (e.g., using TMEM or tcgen05 MMA).

### SM100 Capability Checks
In vLLM, `CudaPlatformBase` handles the mapping of hardware capabilities to supported features. For Blackwell, `is_device_capability(100)` is used to gate the selection of the `CUTLASS_MLA` backend [artifacts/prs/vllm/PR-22738/key-files/vllm/platforms/cuda.py:152-158]().

| Feature | Condition / Code | Purpose |
| :--- | :--- | :--- |
| **BF16 Support** | `self.has_device_capability(80)` | Enables BF16 for Ampere+ [artifacts/prs/vllm/PR-22738/key-files/vllm/platforms/cuda.py:64-66]() |
| **MLA Backend** | `cls.is_device_capability(100)` | Forces `CUTLASS_MLA` on Blackwell [artifacts/prs/vllm/PR-22738/key-files/vllm/platforms/cuda.py:152-158]() |
| **Block Size** | `cache_config.block_size = 128` | Required for SM100 MLA alignment [artifacts/prs/vllm/PR-22738/key-files/vllm/platforms/cuda.py:175-178]() |

Sources: [artifacts/prs/vllm/PR-22738/key-files/vllm/platforms/cuda.py:62-178]()

## FP8 & Block-wise Quantization

SGLang and FlashInfer have integrated fine-grained quantization kernels to support DeepSeek-V3's 128x128 block-scaling format.

### SGLang Blockwise FP8
SGLang PR-3529 integrates a CUTLASS-based blockwise FP8 GEMM kernel. Unlike per-tensor scaling, this kernel uses 128x128 blocks with individual scaling factors, significantly improving numerical accuracy for DeepSeek-V3 [sources/prs/sglang/PR-3529.md:45-49]().

Key characteristics:
*   **Block Size**: 128x128 [sources/prs/sglang/PR-3529.md:64]().
*   **Hardware Target**: SM90 (Hopper) and SM100 (Blackwell) [sources/prs/sglang/PR-3529.md:10-12]().
*   **Performance**: ~15% latency improvement on GSM8K compared to per-tensor quantization [sources/prs/sglang/PR-3529.md:69-74]().

### FlashInfer Benchmarking Shift
To support the precision requirements of FP4/FP8 kernels on Blackwell, SGLang PR-20305 migrated its benchmarking suite from `triton.testing.do_bench` to `flashinfer.testing.bench_gpu_time` [sources/prs/sglang/PR-20305.md:60-64](). This change affects core kernels including `fused_moe`, `deepgemm_fp8`, and `fp4_quant` [sources/prs/sglang/PR-20305.md:68-75]().

Sources: [sources/prs/sglang/PR-3529.md:43-75](), [sources/prs/sglang/PR-20305.md:52-82]()

## Summary of Key PRs

| Repository | PR ID | Focus | Key Files |
| :--- | :--- | :--- | :--- |
| **vLLM** | PR-34597 | FP8 MLA Decode | `triton_decode_attention.py`, `triton_mla.py` |
| **vLLM** | PR-22738 | SM100 Platform | `vllm/platforms/cuda.py` |
| **SGLang** | PR-3529 | Blockwise FP8 | `fp8_kernel.py`, `fp8_utils.py` |
| **SGLang** | PR-20305 | FlashInfer Bench | `benchmark_deepgemm_fp8_gemm_blackwell.py` |
| **SGLang** | PR-21428 | Linear Attention | `kda_linear_attention` (See Section 5.3) |

Title: Inference Engine Backend Selection
```mermaid
graph LR
    subgraph "Input Configuration"
        A["ModelConfig (DeepSeek-V3)"] --> B["VllmConfig"]
        C["DeviceCapability (SM100)"] --> D["CudaPlatformBase"]
    end

    subgraph "Backend Selector (vllm/attention/selector.py)"
        D -- "Capability == 100" --> E{"Backend Choice"}
        E -- "Default" --> F["CUTLASS_MLA"]
        E -- "Fallback/Triton" --> G["TRITON_MLA"]
    end

    subgraph "Implementation"
        F --> H["cutlass::arch::Sm100"]
        G --> I["_fwd_kernel_stage1 (Triton)"]
    end
```
Sources: [artifacts/prs/vllm/PR-22738/key-files/vllm/platforms/cuda.py:142-178](), [sources/prs/vllm/PR-34597.md:39-41]()

---

# Page: PyTorch & DeepGEMM PRs

# PyTorch & DeepGEMM PRs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artifacts/prs/pytorch/PR-157241/PROVENANCE.yaml](artifacts/prs/pytorch/PR-157241/PROVENANCE.yaml)
- [artifacts/prs/pytorch/PR-157241/diff.patch](artifacts/prs/pytorch/PR-157241/diff.patch)
- [artifacts/prs/pytorch/PR-157241/key-files/torch/_inductor/runtime/triton_heuristics.py](artifacts/prs/pytorch/PR-157241/key-files/torch/_inductor/runtime/triton_heuristics.py)
- [artifacts/prs/pytorch/PR-158646/PROVENANCE.yaml](artifacts/prs/pytorch/PR-158646/PROVENANCE.yaml)
- [artifacts/prs/pytorch/PR-158646/diff.patch](artifacts/prs/pytorch/PR-158646/diff.patch)
- [artifacts/prs/pytorch/PR-158646/key-files/torch/_inductor/runtime/triton_compat.py](artifacts/prs/pytorch/PR-158646/key-files/torch/_inductor/runtime/triton_compat.py)
- [artifacts/prs/pytorch/PR-167020/PROVENANCE.yaml](artifacts/prs/pytorch/PR-167020/PROVENANCE.yaml)
- [artifacts/prs/pytorch/PR-167020/diff.patch](artifacts/prs/pytorch/PR-167020/diff.patch)
- [artifacts/prs/pytorch/PR-171129/PROVENANCE.yaml](artifacts/prs/pytorch/PR-171129/PROVENANCE.yaml)
- [sources/prs/DeepGEMM/PR-304.md](sources/prs/DeepGEMM/PR-304.md)
- [sources/prs/pytorch/PR-150640.md](sources/prs/pytorch/PR-150640.md)
- [sources/prs/pytorch/PR-150705.md](sources/prs/pytorch/PR-150705.md)
- [sources/prs/pytorch/PR-157241.md](sources/prs/pytorch/PR-157241.md)
- [sources/prs/pytorch/PR-158301.md](sources/prs/pytorch/PR-158301.md)
- [sources/prs/pytorch/PR-158646.md](sources/prs/pytorch/PR-158646.md)
- [sources/prs/pytorch/PR-162455.md](sources/prs/pytorch/PR-162455.md)
- [sources/prs/pytorch/PR-162764.md](sources/prs/pytorch/PR-162764.md)
- [sources/prs/pytorch/PR-163388.md](sources/prs/pytorch/PR-163388.md)
- [sources/prs/pytorch/PR-163585.md](sources/prs/pytorch/PR-163585.md)
- [sources/prs/pytorch/PR-167020.md](sources/prs/pytorch/PR-167020.md)
- [sources/prs/pytorch/PR-170190.md](sources/prs/pytorch/PR-170190.md)
- [sources/prs/pytorch/PR-171129.md](sources/prs/pytorch/PR-171129.md)
- [sources/prs/pytorch/PR-175826.md](sources/prs/pytorch/PR-175826.md)
- [sources/prs/pytorch/PR-176495.md](sources/prs/pytorch/PR-176495.md)

</details>



This page documents the integration of NVIDIA Blackwell (SM100) support within the PyTorch Inductor compiler stack and the DeepGEMM FP8 GEMM implementation. The coverage focuses on how PyTorch manages Triton heuristics for Blackwell, handles compatibility layers for warp specialization, and adapts its CI and runtime for SM100.

## PyTorch Inductor Blackwell Integration

PyTorch Inductor has been updated to support the unique architectural requirements of Blackwell GPUs, specifically regarding Triton kernel generation and execution. Key areas include workspace management for TMA (Tensor Memory Accelerator) descriptors and version-specific feature gating.

### Triton Heuristics & Workspace Management
Blackwell introduces a new version of TMA that changes how descriptors are handled. In `torch/_inductor/runtime/triton_heuristics.py`, Inductor manages the allocation of scratch workspace for these descriptors.

*   **TMA Descriptor Workspace**: For older TMA versions, Inductor allocates 128 bytes per descriptor. If the TMA version is updated, this workspace requirement may be bypassed or set to `None` [artifacts/prs/pytorch/PR-157241/diff.patch:10-14]().
*   **Scratch Workspace Class**: A `TritonScratchWorkspace` class was introduced in `torch/_inductor/codegen/common.py` to encapsulate workspace size and data type generation logic [artifacts/prs/pytorch/PR-157241/diff.patch:72-79]().
*   **Global Scratch Codegen**: The `cpp_global_scratch` method in the codegen backend now accepts a `workspace` object to facilitate the generation of scratch memory definitions for Triton kernels [artifacts/prs/pytorch/PR-157241/diff.patch:89-91]().

### Triton Compatibility Layer (`triton_compat.py`)
To handle the transition to Triton 3.6+ and Blackwell's warp specialization features, PyTorch uses `torch/_inductor/runtime/triton_compat.py` to detect available hardware features at runtime.

*   **Warp Specialization Detection**: The `HAS_WARP_SPEC` flag is determined by checking for the existence of `tl.async_task` and specific parameters in `triton.Config`, such as `num_consumer_groups` and `num_buffers_warp_spec` [artifacts/prs/pytorch/PR-158646/key-files/torch/_inductor/runtime/triton_compat.py:79-90]().
*   **Config Parameter Checking**: The helper function `_triton_config_has` uses Python's `inspect.signature` to verify if the installed Triton version supports the necessary Blackwell tuning parameters [artifacts/prs/pytorch/PR-158646/key-files/torch/_inductor/runtime/triton_compat.py:79-84]().

### Inductor Blackwell Data Flow
The following diagram illustrates how Inductor processes Blackwell-specific requirements during the codegen and runtime phases.

**Inductor SM100 Feature Routing**
```mermaid
graph TD
    subgraph "Codegen Phase (torch/_inductor/codegen/)"
        A["Wrapper Generation"] --> B["TritonScratchWorkspace"]
        B --> C["cpp_global_scratch()"]
        C --> D["TMA Descriptor Allocation"]
    end

    subgraph "Runtime Phase (torch/_inductor/runtime/)"
        E["triton_compat.py"] --> F{"HAS_WARP_SPEC?"}
        F -- "Yes" --> G["Enable num_consumer_groups"]
        F -- "No" --> H["Standard Triton Config"]
        
        I["triton_heuristics.py"] --> J["TMA Version Check"]
        J -- "Old" --> K["Allocate 128B * N Workspace"]
        J -- "New" --> L["Skip Workspace Allocation"]
    end

    D -.-> I
```
Sources: [artifacts/prs/pytorch/PR-157241/diff.patch:72-91](), [artifacts/prs/pytorch/PR-158646/key-files/torch/_inductor/runtime/triton_compat.py:79-90](), [artifacts/prs/pytorch/PR-157241/key-files/torch/_inductor/runtime/triton_heuristics.py:1-20]().

## Hardware Adaptations & Vectorization

PyTorch's ATen library (C++ backend) contains several adaptations for Blackwell's register constraints and memory subsystem.

### Runtime Device Property Queries
On Blackwell (SM100), register pressure is managed differently than on Hopper. In `AveragePool2d.cu`, PyTorch replaces compile-time `__CUDA_ARCH__` checks with runtime queries to `at::cuda::getCurrentDeviceProperties()` to adjust thread counts [sources/prs/pytorch/PR-150640.md:34-52]().
*   **SM100 Constraint**: The `double_threads` constant is reduced from 1024 to 768 for Blackwell to prevent "too many resources requested" errors during kernel launch [sources/prs/pytorch/PR-150640.md:48-51]().

### 128-bit Vectorization (vec128)
Blackwell benefits significantly from wider memory access. PyTorch enables 128-bit (16-byte) vectorized loads (`vec8`) when compiled with CUDA 12.8+ [sources/prs/pytorch/PR-150705.md:34-40]().
*   **Gating**: The `vec8_alignment` is set to 16 bytes in `MemoryAccess.cuh` only if `CUDA_VERSION >= 12080` [sources/prs/pytorch/PR-150705.md:49-52]().
*   **Work Size**: The `thread_work_size()` in `thread_constants.h` is increased to 8 for Blackwell-compatible toolchains [sources/prs/pytorch/PR-150705.md:54-60]().

| Feature | Hopper (SM90) | Blackwell (SM100) | Implementation |
| :--- | :--- | :--- | :--- |
| **Max Threads (AvgPool2d)** | 1024 | 768 | `at::cuda::getCurrentDeviceProperties()` |
| **Vectorization Width** | 64-bit (vec4) | 128-bit (vec8) | `MemoryAccess.cuh` (CUDA 12.8+) |
| **Default Arch List** | 9.0 | 10.0+PTX | `torch/utils/cpp_extension.py` |

Sources: [sources/prs/pytorch/PR-150640.md:34-55](), [sources/prs/pytorch/PR-150705.md:34-60](), [sources/prs/pytorch/PR-162764.md:30-36]().

## Infrastructure & CI Evolution

The PyTorch CI environment has been migrated to support Blackwell benchmarking and development.

*   **CUDA 13.0 Migration**: CI jobs for Inductor were updated from CUDA 12.8 to CUDA 13.0 to provide full support for SM100 [sources/prs/pytorch/PR-175826.md:41-45]().
*   **B200 Benchmarking**: A specific workflow, `inductor-perf-test-b200.yml`, was added with `cuda-arch-list: '10.0'` to track performance regressions on Blackwell hardware [sources/prs/pytorch/PR-175826.md:54-58]().
*   **Architecture Mapping**: Corrected compute capability mappings were established: A10G (8.6), A100 (8.0), H100 (9.0), and B200 (10.0) [sources/prs/pytorch/PR-175826.md:50-52]().

**PyTorch SM100 Entity Mapping**
```mermaid
graph LR
    subgraph "Python / Inductor Space"
        P1["torch/_inductor/runtime/triton_compat.py"] -- "Checks" --> E1["HAS_WARP_SPEC"]
        P2["torch/_inductor/runtime/triton_heuristics.py"] -- "Manages" --> E2["TMA Workspace"]
        P3["torch/utils/cpp_extension.py"] -- "Detects" --> E3["10.0+PTX"]
    end

    subgraph "C++ / ATen Space"
        C1["aten/.../AveragePool2d.cu"] -- "Queries" --> H1["Major >= 10"]
        C2["aten/.../MemoryAccess.cuh"] -- "Enables" --> H2["vec8_alignment (16B)"]
    end

    subgraph "CI / Infra Space"
        I1[".github/workflows/inductor-perf-test-b200.yml"] -- "Targets" --> S1["sm100 / CUDA 13.0"]
    end

    E1 -.-> S1
    E3 -.-> S1
    H1 -.-> S1
```
Sources: [sources/prs/pytorch/PR-175826.md:41-62](), [sources/prs/pytorch/PR-162764.md:30-60](), [sources/prs/pytorch/PR-150640.md:28-34]().

## DeepGEMM Implementation

DeepGEMM (DeepSeek-ai) provides a high-performance FP8 GEMM implementation optimized for NVIDIA GPUs. While primarily focused on H800 (SM90), its design patterns for fine-grained scaling and CUDA-core promotion are foundational for Blackwell FP8/FP4 kernels.

*   **Fine-grained Scaling**: Implements tile-wise and block-wise scaling (e.g., 1x128 or 128x128) to maintain precision in FP8 [sources/prs/DeepGEMM/PR-304.md]().
*   **CUDA-core Promotion**: Handles the promotion of narrow-precision accumulation to higher precision on CUDA cores to prevent overflow, a technique essential for Blackwell's NVFP4/FP8 compute paths.

Sources: [sources/prs/DeepGEMM/PR-304.md]()

---

# Page: Glossary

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