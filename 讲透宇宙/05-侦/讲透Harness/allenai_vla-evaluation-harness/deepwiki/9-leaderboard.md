<!-- source: DeepWiki mcp.deepwiki.com · repo allenai/vla-evaluation-harness · page 9 Leaderboard · fetched 2026-11-13 -->

# Leaderboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [leaderboard/CLAUDE.md](leaderboard/CLAUDE.md)
- [leaderboard/benchmarks/robomme.md](leaderboard/benchmarks/robomme.md)
- [leaderboard/data/citations.json](leaderboard/data/citations.json)
- [leaderboard/data/coverage.json](leaderboard/data/coverage.json)
- [leaderboard/data/extractions.json](leaderboard/data/extractions.json)
- [leaderboard/data/leaderboard.json](leaderboard/data/leaderboard.json)
- [leaderboard/data/scan_results.json](leaderboard/data/scan_results.json)
- [leaderboard/tests/test_scan_extracted_ids.py](leaderboard/tests/test_scan_extracted_ids.py)

</details>



The VLA Model Leaderboard provides a unified view of evaluation results for Vision-Language-Action (VLA) models across multiple robot simulation benchmarks. It serves as a central repository for tracking the state-of-the-art in the field, consolidating data from dozens of research papers into a searchable interface. Note that the leaderboard is a standalone static site located under `leaderboard/` and is entirely distinct from the runtime outputs produced by `vla-eval` [leaderboard/CLAUDE.md:1-10]().

### System Overview

The leaderboard architecture consists of three primary layers: data storage (`leaderboard/data/`), an automation and extraction pipeline (`leaderboard/scripts/`), and a static vanilla-JavaScript frontend (`leaderboard/site/`).

```mermaid
graph TD
    subgraph "Data Entity Space"
        LB["leaderboard/data/leaderboard.json"]
        CIT["leaderboard/data/citations.json"]
        COV["leaderboard/data/coverage.json"]
        EXT["leaderboard/data/extractions.json"]
    end

    subgraph "Pipeline & Validation Code Entity Space"
        SCAN["leaderboard/scripts/scan.py"]
        VAL["leaderboard/scripts/validate.py"]
        UPD["leaderboard/scripts/update_citations.py"]
    end

    subgraph "Frontend Code Entity Space"
        APP["leaderboard/site/app.js"]
        CSS["leaderboard/site/style.css"]
        HTML["leaderboard/site/index.html"]
    end

    SCAN --> EXT
    UPD --> CIT
    VAL --> LB
    LB --> APP
    CIT --> APP
    COV --> APP
    APP --> HTML
```
Sources: [leaderboard/data/coverage.json:1-128](), [leaderboard/CLAUDE.md:1-10](), [leaderboard/tests/test_scan_extracted_ids.py:1-80]()

### Leaderboard Frontend

The frontend is a lightweight, dependency-free web application located in `leaderboard/site/`. It provides pivot map construction, overview heatmap visualization, and detail modes that allow users to inspect task-level breakdowns. The application parses structured JSON payloads to support complex filtering, sorting, and provenance tooltips.

For details, see [Leaderboard Frontend](#9.1).

```mermaid
graph TD
    subgraph "Frontend Rendering Pipeline"
        JSON_IN["leaderboard/data/leaderboard.json"] --> PARSE["app.js / parseData()"]
        PARSE --> PIVOT["Pivot Map Construction"]
        PIVOT --> HEAT["Overview Heatmap Mode"]
        PIVOT --> DETAIL["Detail Mode & Task Breakdown"]
        HEAT --> DOM["leaderboard/site/index.html"]
        DETAIL --> DOM
    end
```
Sources: [leaderboard/data/leaderboard.json:1-3](), [leaderboard/CLAUDE.md:1-10]()

### Data Schema and Contributing

Leaderboard entries rely on strict JSON schemas defined in `leaderboard/data/leaderboard.json` alongside per-benchmark markdown specifications stored under `leaderboard/benchmarks/` (such as `leaderboard/benchmarks/robomme.md`). Data integrity is enforced via validation scripts (`validate.py`), and community contributions follow a standardized submission and review process.

For details, see [Data Schema and Contributing](#9.2).

Sources: [leaderboard/data/leaderboard.json:1-3](), [leaderboard/benchmarks/robomme.md:1-64]()

### Extraction and Data Pipeline

The automated extraction pipeline discovers literature via `leaderboard/scripts/scan.py`, processes papers using LLM extraction routines (`extract.py` and `refine.py`), aggregates coverage metrics into `leaderboard/data/coverage.json`, and tracks citation counts through `update_citations.py`. Storage utilizes both packed JSON structures and transient cache directories (tested in `leaderboard/tests/test_scan_extracted_ids.py`).

For details, see [Extraction and Data Pipeline](#9.3).

Sources: [leaderboard/data/coverage.json:1-128](), [leaderboard/tests/test_scan_extracted_ids.py:1-80]()

---

