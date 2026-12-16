<!-- source: DeepWiki mcp.deepwiki.com · repo MemPalace/mempalace · page 8 Entity Detection & Onboarding · fetched 2026-11-19 -->

# Entity Detection & Onboarding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mempalace/cli/__init__.py](mempalace/cli/__init__.py)
- [mempalace/cli/_common.py](mempalace/cli/_common.py)
- [mempalace/entity_detector.py](mempalace/entity_detector.py)
- [mempalace/entity_registry.py](mempalace/entity_registry.py)
- [mempalace/general_extractor.py](mempalace/general_extractor.py)
- [mempalace/project_config.py](mempalace/project_config.py)
- [mempalace/project_scanner.py](mempalace/project_scanner.py)
- [mempalace/room_detector_local.py](mempalace/room_detector_local.py)
- [mempalace/spellcheck.py](mempalace/spellcheck.py)
- [tests/test_entity_detector.py](tests/test_entity_detector.py)
- [tests/test_entity_registry.py](tests/test_entity_registry.py)
- [tests/test_general_extractor.py](tests/test_general_extractor.py)
- [tests/test_palace.py](tests/test_palace.py)
- [tests/test_palace_graph.py](tests/test_palace_graph.py)
- [tests/test_project_scanner.py](tests/test_project_scanner.py)
- [tests/test_room_detector_local.py](tests/test_room_detector_local.py)
- [tests/test_spellcheck.py](tests/test_spellcheck.py)

</details>



## Purpose and Scope

This section provides an overview of entity and project discovery systems used during `mempalace init` and active mining. The subsystem scans project structures, extracts entity candidates through a two-pass scoring process, maintains a persistent entity registry for disambiguation, and routes content to appropriate rooms.

For deep technical details, see the child pages:
- [Onboarding Flow](#8.1)
- [Room Detection & Routing](#8.2)

---

## 1. Onboarding & Project Discovery Overview

During palace initialization (`mempalace init`), MemPalace discovers projects and people using build manifests and git history via `mempalace/project_scanner.py` [mempalace/project_scanner.py:1-16](). When manifest or git signals are unavailable, it falls back to prose-based entity extraction via `mempalace/entity_detector.py` [mempalace/entity_detector.py:8-12](). 

For full details on interactive first-run workflows, use-case selection, and LLM refinement, see [Onboarding Flow](#8.1).

Sources: [mempalace/project_scanner.py:1-16](), [mempalace/entity_detector.py:8-12]()

---

## 2. Two-Pass Entity Detection Pipeline

The entity detector uses a language-aware, two-pass heuristic approach defined in `mempalace/entity_detector.py` [mempalace/entity_detector.py:8-11](). 

1. **Pass 1 (Candidate Extraction)**: Scans text files, extracting capitalized words and multi-word phrases appearing multiple times [mempalace/entity_detector.py:8-9](). It applies the COCA content-word filter (`_get_coca_filter`) to drop common English words like "Code" or "Phase" [mempalace/entity_detector.py:62-79](), while preserving atomic multi-word compounds via the known-systems lexicon (`_get_known_systems`) [mempalace/entity_detector.py:95-136]().
2. **Pass 2 (Scoring & Classification)**: Evaluates candidates against specific signal patterns to classify them as person, project, or uncertain [mempalace/entity_detector.py:8-11]().

### Natural Language to Code Entity: Detection Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Riley said hello...'"]
        B["'Building Claude Code...'"]
        C["'package.json name = my-pkg'"]
    end

    subgraph "Code Entity Space"
        D["mempalace.entity_detector.extract_candidates"]
        E["mempalace.project_scanner.scan"]
        F["mempalace.entity_detector._get_coca_filter"]
        G["mempalace.entity_detector._get_known_systems"]
        H["EntityRegistry"]
    end

    A --> D
    B --> D
    C --> E
    D -- "Filters via" --> F
    D -- "Preserves compound via" --> G
    D --> H
    E --> H
```
Sources: [mempalace/entity_detector.py:8-137](), [mempalace/project_scanner.py:1-16]()

---

## 3. Entity Registry & Disambiguation

The `EntityRegistry` class managed in `mempalace/entity_registry.py` provides persistent tracking of actors, distinguishing between personal names and common English homographs (e.g., "Ever", "Grace", "Will") [mempalace/entity_registry.py:3-16]().

| Registry Source | Priority / Description | File Reference |
|:---|:---|:---|
| **Onboarding** | Explicitly provided user inputs during `mempalace init`. | [mempalace/entity_registry.py:6-7]() |
| **Learned** | Inferred with high confidence from session history. | [mempalace/entity_registry.py:8]() |
| **Researched** | Legacy wiki cache entries (read-only). | [mempalace/entity_registry.py:9]() |

Disambiguation relies on `COMMON_ENGLISH_WORDS` checks combined with `PERSON_CONTEXT_PATTERNS` and `CONCEPT_CONTEXT_PATTERNS` [mempalace/entity_registry.py:35-128]().

### Natural Language to Code Entity: Disambiguation

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'I went with Grace'"]
        B["'The grace of God'"]
    end

    subgraph "Code Entity Space"
        C["mempalace.entity_registry.EntityRegistry"]
        D["mempalace.entity_registry.PERSON_CONTEXT_PATTERNS"]
        E["mempalace.entity_registry.CONCEPT_CONTEXT_PATTERNS"]
        F["EntityRegistry.lookup"]
    end

    A --> F
    B --> F
    F -- "Matches" --> D
    F -- "Matches" --> E
    D --> C
    E --> C
```
Sources: [mempalace/entity_registry.py:3-128]()

---

## 4. Room Detection & Routing

Rooms represent logical organizational boundaries within a palace. Files and conversation chunks are routed using path structures, filename patterns, and content keywords via `mempalace/room_detector_local.py` [mempalace/room_detector_local.py:3-10]().

For detailed multi-stage fallback chains, configuration syntax in `mempalace.yaml`, and multilingual support, see [Room Detection & Routing](#8.2).

Sources: [mempalace/room_detector_local.py:3-10]()

---

## Child Pages

- [Onboarding Flow](#8.1) — Detailed walkthrough of `mempalace init`, scanner logic, and LLM-assisted refinement.
- [Room Detection & Routing](#8.2) — In-depth breakdown of local room detection, keyword matching, and routing rules.

Sources: [mempalace/entity_detector.py:1-31](), [mempalace/room_detector_local.py:1-24]()

---

