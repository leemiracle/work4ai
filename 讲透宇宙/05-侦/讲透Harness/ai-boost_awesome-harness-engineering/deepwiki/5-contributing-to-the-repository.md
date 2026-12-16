<!-- source: DeepWiki mcp.deepwiki.com · repo ai-boost/awesome-harness-engineering · page 5 Contributing to the Repository · fetched 2026-11-13 -->

# Contributing to the Repository

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page provides a high-level overview of how to contribute to the **Awesome Harness Engineering** repository. As a curated collection of patterns, templates, and resources, the project relies on community contributions to maintain its quality and relevance. 

Contributions are governed by specific criteria to ensure that the repository remains focused on the "harness" (the scaffolding around the model) rather than general AI research.

### Contribution Ecosystem Overview

The following diagram illustrates the relationship between the contribution guidelines, the repository artifacts, and the automated verification tooling.

**Contribution Workflow & Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Guidelines)"
        A["CONTRIBUTING.md"] -- "defines" --> B["Criteria & Format"]
        C["AGENTS.md / CLAUDE.md"] -- "defines" --> D["Agent Conventions"]
    end

    subgraph "Code Entity Space (Implementation)"
        E["README.md"] -- "contains" --> F["Resource Entries"]
        G["templates/"] -- "contains" --> H["Harness Artifacts"]
        I["verify_urls.py"] -- "validates" --> F
    end

    B -- "applies to" --> F
    D -- "enforces" --> F
    H -- "extends" --> G
    I -- "reports via" --> J["URLStatus Enum"]
```
Sources: [CONTRIBUTING.md:1-32](), [AGENTS.md:1-46](), [CLAUDE.md:1-46]()

---

### Contribution Guidelines & Governance

The repository maintains a strict taxonomy for what belongs in the curated list. A resource is considered a valid contribution if it addresses specific harness problems such as context delivery, tool design, planning artifacts, or sandboxing [CONTRIBUTING.md:5-9](). 

Key requirements for new entries include:
*   **Format**: Every entry must follow the `- [Title](URL) — 1–2 sentence note` structure [AGENTS.md:11-12]().
*   **Opinionated Notes**: Notes must explain *why* a resource matters, providing technical substance rather than just a summary [AGENTS.md:13-14]().
*   **Section Density**: To maintain readability, sections should ideally contain no more than ~10 entries [AGENTS.md:44-44]().
*   **Exclusions**: Product marketing, general AI papers without harness specificity, and basic model tutorials are explicitly excluded [CONTRIBUTING.md:11-17]().

For a deep dive into the submission process, PR workflow, and template governance, see [Contribution Guidelines & Governance](#5.1).

Sources: [CONTRIBUTING.md:5-17](), [AGENTS.md:9-34](), [CLAUDE.md:9-34]()

---

### URL Verification Tooling

To ensure the long-term health of the repository, we utilize an automated verification script, `verify_urls.py`. This tool is used as a pre-PR check to confirm that all links in the `README.md` are reachable and active [AGENTS.md:41-42]().

The tooling infrastructure is designed for efficiency and reliability:
*   **Concurrency**: Uses an `aiohttp` pipeline with semaphore control to handle multiple requests simultaneously.
*   **Resilience**: Implements an exponential backoff retry mechanism to handle transient network issues.
*   **Caching**: Maintains a `url_verification_cache.json` to speed up subsequent runs by only revalidating expired or split URLs.

**URL Verification Logic Flow**
```mermaid
graph LR
    subgraph "verify_urls.py"
        K["URLValidator"] -- "calls" --> L["async aiohttp session"]
        L -- "returns" --> M["URLStatus"]
        M -- "updates" --> N["url_verification_cache.json"]
    end
    
    O["README.md"] -- "parsed for" --> K
```

For detailed technical documentation on the script's CLI flags, revalidation logic, and how to run it locally, see [URL Verification Tooling](#5.2).

Sources: [AGENTS.md:39-46](), [CLAUDE.md:39-46](), [CONTRIBUTING.md:25-28]()

---

