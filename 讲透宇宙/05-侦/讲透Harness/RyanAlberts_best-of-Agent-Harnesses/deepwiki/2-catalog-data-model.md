<!-- source: DeepWiki mcp.deepwiki.com · repo RyanAlberts/best-of-Agent-Harnesses · page 2 Catalog Data Model · fetched 2026-11-13 -->

# Catalog Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/social-preview.svg](assets/social-preview.svg)
- [config/header.md](config/header.md)
- [projects.yaml](projects.yaml)
- [scripts/generate.py](scripts/generate.py)

</details>



The catalog data model serves as the single source of truth for all projects, metadata taxonomies, and derived artifacts within `best-of-Agent-Harnesses`. It bridges human-curated descriptive text and structured YAML inputs to strongly typed Python dataclasses, which in turn drive all markdown indices, machine-readable JSON feeds, schema graphs, and agent-focused indexes. 

The core data definitions are centralized in `scripts/generate.py` [scripts/generate.py:1-35]() and populated through `projects.yaml` [projects.yaml:1-677]().

---

## Data Model Architecture and Code Entity Mapping

To understand how raw project entries and qualitative text descriptions translate into structured catalog entries, we map the natural language domain to the underlying Python symbols and configuration files.

### Diagram 1: Project Metadata Ingestion and Tagging Logic

```mermaid
graph TD
    A["Raw Project Entry"] -->|Parsed by| B["projects.yaml" style="projects.yaml:57-170"]
    B -->|Instantiates| C["Project Dataclass" style="scripts/generate.py:15-34"]
    D["Description & Axis Text" style="scripts/generate.py:70-75"] -->|Evaluated by| E["TAG_RULES Vocabulary" style="scripts/generate.py:38-61"]
    E -->|Matches via regex| F["auto_tag function" style="scripts/generate.py:70-92"]
    C --> F
    F -->|Produces canonical tags| G["Sorted Tag Chips" style="scripts/generate.py:95-101"]
```
Sources: [scripts/generate.py:15-101](), [projects.yaml:57-170]()

---

## Generation Flow and Derived Artifacts

The catalog does not rely on hand-edited output files for its primary lists. Instead, `scripts/generate.py` acts as the deterministic compiler that ingests the core data model and emits multiple downstream targets.

### Diagram 2: Catalog Generation and Output Artifact Pipeline

```mermaid
graph TD
    A["projects.yaml" style="projects.yaml:1-100"] -->|Read by| B["scripts/generate.py main()" style="scripts/generate.py:1-10"]
    C["attributes/ Deep-Dive Files" style="attributes/"] -->|Scanned by validation logic| B
    B -->|Emits| D["README.md" style="README.md"]
    B -->|Emits| E["harnesses.json" style="harnesses.json"]
    B -->|Emits| F["JSON-LD & Feed Artifacts" style="feed.json"]
```
Sources: [scripts/generate.py:1-10](), [projects.yaml:1-10]()

---

## Child Topics and Detailed Documentation

The catalog data model is partitioned into distinct sub-systems, each handled by a dedicated child section and set of files:

### 2.1 Project Records, Categories, and Tags
Defines the `Project` dataclass schema, the `CATEGORIES` taxonomy list, structural metadata (`META`/`AXES`), and the canonical tag vocabulary defined in `TAG_RULES`. Explains how `projects.yaml` and `TAGS.md` are deterministically generated. For details, see [Project Records, Categories, and Tags](#2.1).
Sources: [scripts/generate.py:15-61](), [projects.yaml:11-48]()

### 2.2 Deep-Dive Attributes (`attributes/`)
Covers the per-project research files stored in `attributes/` (spanning 88 individual files), the `RUBRIC.md` schema, rating vocabularies, the mandatory evidence rule, and the validation checks performed during the build phase. For details, see [Deep-Dive Attributes (attributes/)](#2.2).
Sources: [scripts/generate.py:1-10]()

### 2.3 Machine-Readable Outputs: harnesses.json, JSON-LD, llms.txt, feed.json
Details the schemas and consumers of generated data artifacts, including `schema.org` Dataset/ItemList structured modeling and flat agent-readable index formats. For details, see [Machine-Readable Outputs: harnesses.json, JSON-LD, llms.txt, feed.json](#2.3).
Sources: [scripts/generate.py:1-10]()

### 2.4 Curation Pipeline: Graveyard, Radar, and Integrity Flags
Explains how archived, integrity-flagged, and candidate projects are tracked via `curation-queue.json`, `ARCHIVED`/`INTEGRITY_FLAGGED` state maps, and contributor records. For details, see [Curation Pipeline: Graveyard, Radar, and Integrity Flags](#2.4).
Sources: [scripts/generate.py:1-10]()

---

