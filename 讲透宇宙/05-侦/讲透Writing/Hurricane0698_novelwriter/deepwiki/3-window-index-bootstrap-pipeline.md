<!-- source: DeepWiki mcp.deepwiki.com · repo Hurricane0698/novelwriter · page 3 Window Index & Bootstrap Pipeline · fetched 2026-11-12 -->

# Window Index & Bootstrap Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- alembic/versions/029_add_window_index_freshness_contract.py
- app/core/bootstrap.py
- app/core/cache.py
- app/core/derived_assets/__init__.py
- app/core/derived_assets/jobs.py
- app/core/indexing/__init__.py
- app/core/indexing/builder.py
- app/core/indexing/lifecycle.py
- app/core/indexing/rebuild.py
- tests/bootstrap/test_runtime.py
- tests/indexing/test_freshness_contract.py
- tests/test_upload_novel.py

</details>



The NovelWriter background processing system is a two-phase pipeline designed to maintain a consistent search index and extract structured world-building data from raw chapter text. This system ensures that the AI generation engine has access to high-quality, relevant context for every writing session.

## Overview of the Two-Phase System

The pipeline operates in two distinct stages:

1.  **Bootstrap Phase**: An automated entity and relationship extraction process. It uses a combination of deterministic NLP (tokenization, co-occurrence analysis) and LLM-based refinement to identify characters, locations, and their connections from the novel's chapters.
2.  **Window Index Phase**: The generation of a specialized search artifact (`NovelIndex`). This artifact maps entities to specific "windows" of text, allowing the system to retrieve precise evidence during the [AI Generation Engine](#2.4) and [Novel Copilot](#4) workflows.

### Pipeline Flow Diagram

The following diagram illustrates the transition from raw text to structured code entities and search artifacts.

**Title: Natural Language to Code Entity Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Chapter.content"] -- "tokenize_text()" --> B["Tokens"]
        B -- "extract_candidates()" --> C["Candidate Entities"]
    end

    subgraph "Code Entity Space (Bootstrap)"
        C -- "refine_candidates_with_llm()" --> D["RefinedEntity / RefinedRelationship"]
        D -- "persist_bootstrap_output()" --> E[("WorldEntity / WorldRelationship (Status: Draft)")]
    end

    subgraph "Code Entity Space (Indexing)"
        B -- "build_window_index()" --> F["NovelIndex (msgpack bytes)"]
        F -- "mark_window_index_build_succeeded()" --> G["Novel.window_index"]
    end

    E -. "Context Retrieval" .-> H["AI Generation Engine"]
    G -. "Evidence Search" .-> H
```
**Sources:** [app/core/indexing/builder.py:115-123](), [app/core/bootstrap.py:228-235](), [app/core/indexing/rebuild.py:74-102](), [app/models.py:33-33]()

---

## 3.1 Bootstrap Job — Entity Extraction Pipeline

The **Bootstrap Job** is a state-machine-driven process defined in `app/core/bootstrap.py`. It automates the discovery of world-building elements, transforming a novel from a collection of chapters into a structured World Model.

### Key Lifecycle States
A `BootstrapJob` transitions through several phases defined in `BOOTSTRAP_STATUS_SEQUENCE`:
*   `pending` $\rightarrow$ `tokenizing`: The system prepares text using `JiebaTokenizer` (for CJK) or `WhitespaceTokenizer`.
*   `extracting` $\rightarrow$ `windowing`: Identification of candidate entities and their co-occurrence patterns.
*   `refining`: The LLM filters candidates and labels relationships via `refine_candidates_with_llm`.
*   `completed`: Results are persisted to the database as `WorldEntity` and `WorldRelationship` records with `origin='bootstrap'`.

For a detailed walkthrough of the state machine and LLM refinement logic, see **[Bootstrap Job — Entity Extraction Pipeline](#3.1)**.

**Sources:** [app/core/bootstrap.py:51-58](), [app/core/bootstrap.py:163-197](), [app/core/indexing/builder.py:58-89]()

---

## 3.2 Window Index — Lifecycle & Derived Asset Jobs

The **Window Index** is a derived search artifact stored in `Novel.window_index`. Its freshness is governed by a strict "Freshness Contract" to ensure that search results always reflect the latest chapter edits.

### The Freshness Contract
The system tracks index validity using three primary columns in the `Novel` model:
*   `window_index_revision`: The target version (increments on chapter updates).
*   `window_index_built_revision`: The version currently stored in the payload.
*   `window_index_status`: One of `missing`, `stale`, `fresh`, or `failed`.

### Derived Asset Job Framework
Index rebuilds are managed by the `DerivedAssetJob` framework. This provides:
*   **Concurrency Control**: A global lock `_window_index_build_lock` prevents multiple threads from crashing the tokenizer stack.
*   **Lease Management**: Jobs are claimed by workers with an expiration to prevent stalled processing.
*   **Superseded Handling**: If a new revision is requested while a job is running, the old job is marked as superseded upon completion.

For details on revision tracking and the job execution framework, see **[Window Index — Lifecycle & Derived Asset Jobs](#3.2)**.

**Sources:** [app/core/indexing/lifecycle.py:25-36](), [app/core/indexing/rebuild.py:25-25](), [app/core/derived_assets/jobs.py:23-32](), [alembic/versions/029_add_window_index_freshness_contract.py:36-62]()

---

## Technical Relationship Summary

| Concept | Implementation Entity | Purpose |
| :--- | :--- | :--- |
| **Extraction State** | `BootstrapJob` | Tracks the multi-step LLM extraction process. |
| **Search Artifact** | `NovelIndex` | A msgpack-encoded map of entity-to-text windows. |
| **Background Task** | `DerivedAssetJob` | Generic framework for rebuilding heavy assets like indices. |
| **Tokenization** | `Tokenizer` Protocol | Language-specific text splitting (Jieba, Whitespace). |
| **Invalidation** | `mark_window_index_inputs_changed` | Forces the index into a `stale` state when chapters change. |

**Sources:** [app/core/indexing/window_index.py:20-20](), [app/core/indexing/lifecycle.py:64-77](), [app/core/derived_assets/jobs.py:17-17](), [app/core/indexing/builder.py:54-55]()

---

