<!-- source: DeepWiki mcp.deepwiki.com · repo Picrew/awesome-agent-harness · page 6 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [data/projects.yaml](data/projects.yaml)
- [docs/curation_policy.md](docs/curation_policy.md)
- [docs/taxonomy_iterations.md](docs/taxonomy_iterations.md)
- [reports/verification/2026-04-08.md](reports/verification/2026-04-08.md)
- [scripts/render_readme.py](scripts/render_readme.py)
- [scripts/verify_catalog.py](scripts/verify_catalog.py)

</details>



This glossary defines the technical terms, domain-specific jargon, and codebase entities used within the **Awesome Agent Harness** repository. It serves as a reference for onboarding engineers to understand both the "Agent Harness" domain and the automated pipeline that maintains the catalog.

## Domain Concepts

### Agent Harness Engineering
The practice of building the reliability and execution layer around an LLM "brain" [README.md:1-18](). Unlike a generic framework, a harness focuses on decoupling session logs, execution loops, and sandboxes to ensure long-horizon reliability [README.md:15-24]().
*   **Code Pointer:** Defined as the core scope in `docs/curation_policy.md` [docs/curation_policy.md:10-12]().

### Execution Substrate / Sandboxing
Isolated compute environments where an agent's generated code or tool calls are executed to prevent host system compromise.
*   **Implementation Examples:** MicroVMs (Arrakis), Cloud Sandboxes (E2B), and Kubernetes-native runtimes [README.md:33-33]().
*   **Category ID:** `execution-substrates-sandboxing` [data/projects.yaml:16-19]().

### Context & Working-State Engineering
The subsystem responsible for managing agent memory, session history, prompt construction, and persistent state across long-running tasks.
*   **Key Patterns:** Repo-mapping, planning-with-files, and session resumability [README.md:20-32]().
*   **Category ID:** `context-working-state-engineering` [data/projects.yaml:12-15]().

### Harness Primitives
The fundamental building blocks of an agent harness as defined by the repository's taxonomy: Architecture, Context, Execution, Protocols, Evaluation, Observability, and Governance [docs/taxonomy_iterations.md:25-28]().

---

## Codebase Entities & Data Schema

### Catalog Entry
A single project or resource record within the system. Every entry must adhere to a strict YAML schema to pass verification [scripts/render_readme.py:25-35]().

| Field | Description | Code Reference |
| :--- | :--- | :--- |
| `name` | The display name of the project. | [data/projects.yaml:45]() |
| `repo_url` | The primary URL (GitHub or Reference). | [data/projects.yaml:46]() |
| `category` | Must match one of the 9 defined category IDs. | [data/projects.yaml:47]() |
| `stars_snapshot` | Integer count of GitHub stars at last sync. | [data/projects.yaml:54]() |
| `why_included` | Technical justification for the entry's presence. | [data/projects.yaml:57]() |

### Category Anchor
A slugified string used for internal Markdown linking in the generated READMEs.
*   **Source:** Defined in the `categories` block of the YAML data [data/projects.yaml:9-41]().

### Featured Readings
A curated subset of non-GitHub entries (mostly engineering blogs from Anthropic, OpenAI, etc.) displayed at the top of the README [scripts/render_readme.py:89-98]().
*   **Source List:** `FEATURED_READING_NAMES` in the renderer [scripts/render_readme.py:37-50]().

---

## Technical Pipeline Diagrams

### Data Flow: Natural Language to Code Entity
The following diagram illustrates how a project description (Natural Language Space) is transformed into a structured YAML entry and finally rendered as a Markdown row (Code Entity Space).

**Entity Transformation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Project Description & Why Included"]
    end

    subgraph "Code Entity Space (data/projects.yaml)"
        B["Entry Object"]
        B1["name: str"]
        B2["category: str"]
        B3["summary_en: str"]
    end

    subgraph "Automation Logic (scripts/)"
        C["render_readme.py"]
        D["escape_md()"]
        E["star_badge()"]
    end

    subgraph "Output Space (README.md)"
        F["Markdown Table Row"]
    end

    A -->|Manual Curation| B
    B --> C
    C --> D
    C --> E
    D --> F
    E --> F
```
**Sources:** [data/projects.yaml:44-57](), [scripts/render_readme.py:61-64](), [scripts/render_readme.py:106-115](), [scripts/render_readme.py:180-190]()

### System Architecture: Verification & Sync
This diagram shows how the system maintains data integrity by bridging live GitHub metadata with the local catalog.

**Integrity Maintenance Loop**
```mermaid
graph LR
    subgraph "External State"
        GH["GitHub API / CLI"]
    end

    subgraph "Local Logic (scripts/)"
        V["verify_catalog.py"]
        S["sync_github_metadata.py"]
    end

    subgraph "Persistence (data/)"
        P["projects.yaml"]
    end

    subgraph "Reports (reports/)"
        R["Verification Report"]
    end

    GH -->|Fetch stars/dates| S
    S -->|Update updated_at| P
    P -->|Schema Check| V
    V -->|URL Reachability| GH
    V -->|Generate| R
```
**Sources:** [scripts/verify_catalog.py:105-128](), [scripts/verify_catalog.py:175-189](), [reports/verification/2026-04-08.md:1-8]()

---

## Abbreviations & Jargon

*   **ACP (Agent Client Protocol):** A standardized communication protocol for agents [README.md:34]().
*   **GitHub Ratio:** The percentage of entries in a category that are GitHub repositories. The system enforces a >90% ratio for project categories [scripts/verify_catalog.py:154-158]().
*   **MCP (Model Context Protocol):** A protocol for connecting AI models to data sources and tools [README.md:50]().
*   **Stale Entry:** A GitHub project that has not been updated in over 12 months. These are flagged as errors during verification [scripts/verify_catalog.py:130-147]().
*   **ZH Mirror:** The Chinese version of the catalog (`README_zh.md`), which must be perfectly synchronized with the English version [scripts/verify_catalog.py:163-170]().

**Sources:** [README.md:1-55](), [data/projects.yaml:1-190](), [scripts/render_readme.py:1-190](), [scripts/verify_catalog.py:1-190](), [docs/curation_policy.md:1-55](), [docs/taxonomy_iterations.md:1-84]()