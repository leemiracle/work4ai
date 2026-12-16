<!-- source: DeepWiki mcp.deepwiki.com · repo songshikang0111/awesome-REA-cases · page 2 Data Model and Build Pipeline · fetched 2026-11-16 -->

# Data Model and Data Build Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/case-growth.json](data/case-growth.json)
- [data/cases.json](data/cases.json)

</details>



This page provides an architectural overview of how case metadata is curated, structured, validated, and compiled into the bilingual Markdown corpus of the repository. At the core of the system is a single source of truth database (`data/cases.json`) and a Python build harness (`scripts/build.py`) that handles deterministic rendering, link validation, and artifact synchronization.

For details, see the child pages:
- [cases.json Record Schema and Validation](#2.1)
- [Markdown Rendering (scripts/build.py)](#2.2)
- [Growth Metrics and Charts](#2.3)
- [Tests and CI](#2.4)

---

## Architectural Overview: Natural Language to Code Entity Space

The following diagram illustrates how raw conceptual entries and external references are normalized into the structured JSON data model and subsequently transformed by build scripts into concrete code and documentation entities across the repository.

```mermaid
graph TD
    A["ExternalReferences"] -->|ManuallyCurated| B["CasesJsonDatabase[data/cases.json]"]
    B -->|ValidatedBy| C["ValidationEngine[scripts/build.py:validate]"]
    C -->|RenderedBy| D["MarkdownCompiler[scripts/build.py:render]"]
    D -->|ProducesFiles| E["BilingualCorpus[cases/*.md]"]
    D -->|ProducesFiles| F["EnglishCorpus[cases/en/*.md]"]
    D -->|ProducesFiles| G["CategoryIndexes[categories/*.md]"]
    H["GrowthTracker[scripts/growth.py]"] -->|ReadsMetrics| I["GrowthData[data/case-growth.json]"]
    I -->|RendersCharts| J["VectorAssets[assets/case-growth.svg]"]
```

**Sources:** [data/cases.json:1-47](), [data/case-growth.json:1-131]()

---

## 2.1 Canonical Data Source: cases.json

The repository treats `data/cases.json` as the strict, canonical source of truth for all recorded reverse-engineering cases, ideas, and projects. Every case record mandates a rigid set of fields encompassing its unique identifier, categorical assignment, verification status, descriptive summaries, and localized English translations.

For deep-dive specifications on field constraints, regex patterns for IDs, HTTPS enforcement for URLs, and duplicate detection routines, see [cases.json Record Schema and Validation](#2.1).

**Sources:** [data/cases.json:1-47]()

---

## 2.2 Build Pipeline and Markdown Rendering

The build pipeline, orchestrated primarily through `scripts/build.py`, transforms the structured JSON database into human-readable Markdown files. The script executes core rendering functions such as `entry()`, `detail()`, and `english_detail()` to generate synchronized bilingual pairs in `cases/` and `cases/en/`, alongside category-specific index files and root READMEs.

For details on the rendering engine, template structures, and dry-run check modes, see [Markdown Rendering (scripts/build.py)](#2.2).

**Sources:** [data/cases.json:1-47]()

---

## 2.3 Growth Metrics and Telemetry Generation

Repository evolution is tracked quantitatively via `scripts/growth.py`, which aggregates historical publication milestones from Git committer timestamps. The resulting metrics are serialized into `data/case-growth.json`, recording daily totals from a seed commit (`29c270bd87f0e170bd98785868309090ac1471b1`) forward, and rendered into SVG charts.

```mermaid
graph TD
    A["GitHistory[Commits]"] -->|AggregatedBy| B["GrowthScript[scripts/growth.py]"]
    B -->|SerializesTo| C["GrowthDatabase[data/case-growth.json]"]
    C -->|GeneratesVisuals| D["VectorCharts[assets/case-growth.svg]"]
```

For telemetry schemas and chart layouts, see [Growth Metrics and Charts](#2.3).

**Sources:** [data/case-growth.json:1-131]()

---

## 2.4 Testing and Continuous Integration

To preserve structural and editorial integrity, the repository relies on an automated validation pipeline configured in `.github/workflows/validate.yml`. This pipeline executes unit test suites (`tests/test_build.py`, `tests/test_editorial.py`, `tests/test_growth.py`), verifies build consistency via `scripts/build.py --check`, and enforces formatting standards via `git diff --check`.

For test suite internals and workflow definitions, see [Tests and CI](#2.4).

**Sources:** [data/cases.json:1-47](), [data/case-growth.json:1-131]()

---

