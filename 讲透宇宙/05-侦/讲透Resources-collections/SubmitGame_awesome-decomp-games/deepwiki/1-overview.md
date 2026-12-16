<!-- source: DeepWiki mcp.deepwiki.com · repo SubmitGame/awesome-decomp-games · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [index.html](index.html)
- [scripts/fetch_portsdr.py](scripts/fetch_portsdr.py)
- [scripts/fetch_sources.sh](scripts/fetch_sources.sh)
- [scripts/fetch_unbaked.py](scripts/fetch_unbaked.py)
- [scripts/refresh](scripts/refresh)

</details>



`awesome-decomp-games` is an auto-generated, rated index of game decompilations, static recompilations, source ports, engine remakes, disassemblies, and browser ports [README.md:1-12](). The project aggregates upstream registries, normalizes and enriches repository metadata via the GitHub GraphQL API and external trackers, computes playability/completeness/activity/popularity scores, and automatically publishes both a client-side single-page application (`index.html`) and a synchronized Markdown catalog (`README.md`).

As of recent updates, the registry tracks thousands of projects covering a wide array of gaming platforms, keeping daily sync via automated workflows [README.md:1-12]().

Sources: [README.md:1-12](), [index.html:1-10]()

---

## Repository Layout & Core Architecture

The codebase is organized around a core data transformation pipeline that executes daily or on-demand via a master shell entrypoint [scripts/refresh:1-28](). The physical layout of the repository separates raw ingestion caches, enriched intermediate states, published JSON datasets, presentation layers, and verification binaries.

For detailed instructions on local setup, environment prerequisites (`gh`, `python3`, `requests`, `Pillow`), and GitHub Pages deployment settings (`.nojekyll`, raw directory handling), see [Repository Layout & Getting Started](#1.1).

### Diagram: System Pipeline & Code Entities
The following diagram maps the high-level operational stages of the project to their underlying script execution entries in `scripts/`.

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Source Ingestion"] --> B["Collection & Enrichment"]
        B --> C["Scoring & Build"]
        C --> D["Media & Browser Check"]
        D --> E["Artifact Generation"]
    end

    subgraph CodeEntity["Code Entity Space"]
        SF["scripts/fetch_sources.sh\nscripts/fetch_quiver.py\nscripts/fetch_unbaked.py\nscripts/fetch_portsdr.py"] --> CL["scripts/collect.py\nscripts/enrich.py"]
        CL --> BL["scripts/build.py"]
        BL --> MC["scripts/media.py\nscripts/browser_media.py\nscripts/browser_check.py"]
        MC --> GN["scripts/gen_readme.py\nindex.html"]
    end

    A -.-> SF
    B -.-> CL
    C -.-> BL
    D -.-> MC
    E -.-> GN
```
Sources: [scripts/refresh:1-28](), [scripts/fetch_portsdr.py:1-37](), [scripts/fetch_unbaked.py:1-45](), [scripts/fetch_sources.sh:1-15]()

### Diagram: Repository File Layout
The directory structure establishes clear boundaries between raw inputs, generated outputs, and static assets.

```mermaid
graph TD
    Root["awesome-decomp-games/"] --> Data["data/\n- games.json\n- overrides.json\n- dropped.json\n- browser_status.json"]
    Root --> Scripts["scripts/\n- refresh\n- build.py\n- enrich.py\n- collect.py"]
    Root --> Screens["screenshots/\n- browser-*.jpg\n- owner-repo.jpg"]
    Root --> Assets["assets/\n- play-decomp-games.svg"]
    Root --> Html["index.html"]
    Root --> Readme["README.md"]
```
Sources: [README.md:1-8](), [index.html:1-10](), [scripts/refresh:1-28]()

---

## Sub-Topics and Child Pages

The architecture of `awesome-decomp-games` divides responsibilities across distinct operational modules. Because this is a parent overview page, detailed information for specific subsystems is delegated to child pages:

- **[Repository Layout & Getting Started](#1.1)**: Covers local pipeline execution prerequisites (`gh` CLI authentication, python dependencies `requests` and `Pillow`), the main orchestrator script `scripts/refresh`, `.gitignore` management for the `raw/` directory, and `.nojekyll` publishing configurations.
- **[Contributing & Curation Policy](#1.2)**: Details project submission workflows, inclusion criteria, star thresholds, automated drop rules, manual override configurations via `data/overrides.json`, and the strict Bring-Your-Own (BYO) asset and legal policies.

Sources: [scripts/refresh:1-28](), [index.html:14-14]()

---

