<!-- source: DeepWiki mcp.deepwiki.com · repo songshikang0111/awesome-REA-cases · page 5 Contributing and Maintenance · fetched 2026-11-16 -->

# Contributing and Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INDEX.en.md](INDEX.en.md)
- [INDEX.md](INDEX.md)
- [README.md](README.md)

</details>



The purpose of this page is to provide a high-level overview of how cases are added, verified, and maintained within the `awesome-REA-cases` repository. It outlines the contribution lifecycle centered around `data/cases.json` and the maintenance procedures governed by documentation and automated workflows.

For comprehensive, step-by-step instructions and deep technical specifications, refer to the child pages:
- [Adding a Case](#5.1)
- [Maintenance Procedures and Editorial Selection](#5.2)

---

## 5.1 Adding a Case

Contributions to the repository begin by adding or modifying structured records in `data/cases.json` [INDEX.md:21-21](). Contributors provide bilingual metadata, source verification URLs, category assignments, and status flags. Once records are updated, the build pipeline (`scripts/build.py`) validates schema constraints, checks for duplicate source URLs, and automatically compiles individual Markdown files across categories and language variants.

For details on required fields, ID regex rules, HTTPS source constraints, and pull request verification checks, see [Adding a Case](#5.1).

Title: Adding and Validating Case Workflow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["AuthorContribution"] --> B["BilingualMetadata"]
    end
    subgraph "CodeEntitySpace"
    B --> C["data/cases.json"]
    C --> D["scripts/build.py:validate()"]
    D --> E["scripts/build.py:render()"]
    end
```

Sources: [INDEX.md:21-21](), [INDEX.en.md:23-23]()

---

## 5.2 Maintenance Procedures and Editorial Selection

Repository upkeep involves monitoring public reverse-engineering cases six times daily [INDEX.md:7-7](), curating editorial picks on the primary `README.md` [README.md:23-23](), and ensuring alignment with research collection scopes. Maintenance guidelines are documented in `MAINTENANCE.md` [INDEX.md:21-21](), detailing the procedures for automated deduplication, metric generation (`scripts/growth.py`), and structure conventions.

For details on the 6x-daily tracking cadence, editorial selection criteria, and maintenance workflows, see [Maintenance Procedures and Editorial Selection](#5.2).

Title: Maintenance and Tracking Pipeline
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    F["DailyTrackingUpdates"] --> G["EditorialPicksSelection"]
    end
    subgraph "CodeEntitySpace"
    G --> H["MAINTENANCE.md"]
    H --> I["scripts/growth.py"]
    I --> J["assets/case-growth.en.svg"]
    end
```

Sources: [INDEX.md:7-7](), [INDEX.md:21-21](), [README.md:21-23]()

---

