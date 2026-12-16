<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/KernelWiki · page 2 Query & Navigation Tools · fetched 2026-11-22 -->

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

