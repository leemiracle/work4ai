<!-- source: DeepWiki mcp.deepwiki.com · repo Picrew/awesome-agent-harness · page 4 Governance & Curation · fetched 2026-11-13 -->

# Governance & Curation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/curation_policy.md](docs/curation_policy.md)
- [docs/sources_and_verification.md](docs/sources_and_verification.md)
- [docs/taxonomy_iterations.md](docs/taxonomy_iterations.md)

</details>



This section outlines the standards, design philosophy, and discovery mechanisms that maintain the quality and relevance of the **Awesome Agent Harness** catalog. Governance is enforced through a combination of a strict data schema, a primitive-oriented taxonomy, and automated verification workflows.

## Curation Philosophy & Standards

The catalog focuses on **implementation-first resources**, specifically targeting the "harness"—the reliability and execution layer that surrounds an AI model [docs/curation_policy.md:3-12](). 

The project adheres to a high quality bar for inclusion:
*   **Activity:** GitHub projects must have been active within the last 12 months [CONTRIBUTING.md:28-28]().
*   **Scope:** Entries must solve specific problems in harness engineering, such as sandboxing, orchestration, or observability [CONTRIBUTING.md:29-29]().
*   **Documentation:** Projects must be reasonably documented and non-duplicative [CONTRIBUTING.md:30-31]().
*   **Data Integrity:** All changes must occur in `data/projects.yaml`, which serves as the single source of truth [docs/curation_policy.md:43-43]().

For details on the specific YAML fields and the bilingual mirroring requirements, see **[Curation Policy & Entry Schema](#4.1)**.

## Taxonomy Design

The repository uses a fixed, 9-category taxonomy designed around **harness primitives** rather than generic tool buckets [docs/taxonomy_iterations.md:21-31](). This structure ensures that the catalog covers the full lifecycle of agent execution, from state management to security guardrails.

### Taxonomy Evolution Logic
The current structure is the result of a 5-step iteration process that moved the catalog away from "AI News" toward "Engineering Primitives" [docs/taxonomy_iterations.md:3-5]().

**Taxonomy-to-Code Mapping**
The following diagram illustrates how the conceptual taxonomy categories map to the data validation logic within the `verify_catalog.py` script.

```mermaid
graph TD
    subgraph "Natural Language Space (Taxonomy)"
        T1["Harness Architecture"]
        T2["Context Engineering"]
        T3["Execution Substrates"]
        T4["Protocols & Contracts"]
        T5["Evaluation"]
        T6["Observability"]
        T7["Guardrails"]
        T8["Reference Impls"]
        T9["Essential Readings"]
    end

    subgraph "Code Entity Space (scripts/verify_catalog.py)"
        V_CAT["verify_categories()"]
        V_ORDER["check_category_order()"]
        V_RATIO["calculate_github_ratio()"]
        
        V_CAT -->|validates| T1
        V_CAT -->|validates| T2
        V_CAT -->|validates| T3
        V_CAT -->|validates| T4
        V_CAT -->|validates| T5
        V_CAT -->|validates| T6
        V_CAT -->|validates| T7
        V_CAT -->|validates| T8
        V_CAT -->|validates| T9

        V_RATIO -->|excludes| T9
    end
```
*Sources: [docs/curation_policy.md:29-40](), [docs/taxonomy_iterations.md:72-83]()*

For the history of how these categories were re-mapped from legacy data, see **[Taxonomy Design & Iteration History](#4.2)**.

## Discovery & Collection Strategy

Maintaining a comprehensive catalog requires a proactive discovery strategy. The project employs a two-channel approach:
1.  **Seed Curation:** Pulling from high-signal references like `walkinglabs/awesome-harness-engineering` and `e2b-dev/awesome-ai-agents` [docs/sources_and_verification.md:12-17]().
2.  **Structured Discovery:** Using targeted GitHub search queries for specific harness domains (e.g., "runtime", "sandbox", "mcp") [docs/sources_and_verification.md:8-9]().

### Discovery Pipeline
The following diagram maps the discovery sources to the automation scripts that process them into the final `projects.yaml` file.

```mermaid
graph LR
    subgraph "Sources"
        S1["GitHub Search Queries"]
        S2["Seed Repositories"]
        S3["Community PRs"]
    end

    subgraph "Processing (Code Entities)"
        SYNC["sync_github_metadata.py"]
        VERIFY["verify_catalog.py"]
        DATA["data/projects.yaml"]
    end

    S1 --> DATA
    S2 --> DATA
    S3 --> DATA
    DATA --> SYNC
    SYNC -->|updates stars/dates| DATA
    DATA --> VERIFY
    VERIFY -->|generates| REPORT["reports/verification/YYYY-MM-DD.md"]
```
*Sources: [docs/sources_and_verification.md:3-10](), [CONTRIBUTING.md:35-49]()*

For the specific search strings and query templates used to find new projects, see **[Sources, Discovery & GitHub Query Templates](#4.3)**.

---

