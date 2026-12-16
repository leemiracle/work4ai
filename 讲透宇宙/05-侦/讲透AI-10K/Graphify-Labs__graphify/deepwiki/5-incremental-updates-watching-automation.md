<!-- source: DeepWiki mcp.deepwiki.com · repo Graphify-Labs/graphify · page 5 Incremental Updates, Watching & Automation · fetched 2026-11-19 -->

# Incremental Updates, Watching & Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphify/detect.py](graphify/detect.py)
- [graphify/watch.py](graphify/watch.py)
- [tests/test_detect.py](tests/test_detect.py)
- [tests/test_update_incremental.py](tests/test_update_incremental.py)
- [tests/test_watch.py](tests/test_watch.py)
- [tests/test_watch_pruned.py](tests/test_watch_pruned.py)

</details>



## Purpose and Scope

Graphify maintains an up-to-date knowledge graph of a codebase with minimal manual intervention and computational overhead. Instead of performing full re-scans on every change, graphify uses incremental updates, automated file watching, and integration with version control hooks to keep the graph synchronized efficiently [graphify/watch.py:1-18]().

This page provides a high-level overview of the automation mechanisms in graphify, introducing the main pillars of the system and how they work together. For implementation specifics, operational details, and low-level code mechanics, please refer to the child pages:
- [File Watcher & Incremental Rebuild](#5.1) — covers `graphify/watch.py` monitoring, debouncing, advisory locks, graph reconciliation, shrink-guard, and atomic writes.
- [Git Hooks & Content-Addressable Cache](#5.2) — covers `graphify/hooks.py` version control integration and `graphify/cache.py` two-tier content-addressable cache.

Sources: [graphify/watch.py:1-18](), [graphify/detect.py:1-48]()

---

## Automation Architecture

Graphify’s automation revolves around three key components:

1. **Filesystem Watching**:  
   Using the `watchdog` library, graphify continuously monitors project folders for changes across supported file types (including source files under `CODE_EXTENSIONS` and documentation under `DOC_EXTENSIONS`) [tests/test_watch.py:44-64](). Rapid file events are batched and debounced to prevent excessive rebuilds.

2. **Git Integration**:  
   Background automation integrates directly into Git via post-commit and post-checkout hooks managed through `graphify/hooks.py`. These hooks trigger graphify rebuilds after commits or when switching branches.

3. **Content-Addressable Cache**:  
   To avoid redundant re-extraction work, graphify uses a two-tier cache comprising an AST cache keyed by file content and extractor version, alongside a semantic cache keyed by prompt fingerprints [graphify/detect.py:39-46]().

### System Automation Flow: Natural Language to Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserEdits["Developer Edits Source Files"]
        GitOps["Git Commit / Checkout"]
    end

    subgraph "CodeEntitySpace"
        UserEdits --> WatchObserver["graphify.watch.watch()"]
        GitOps --> HooksInstall["graphify.hooks.install()"]
        WatchObserver --> RebuildCode["graphify.watch._rebuild_code()"]
        HooksInstall --> RebuildCode
        RebuildCode --> FileHash["graphify.cache.file_hash()"]
        FileHash --> StatIndex["graphify.cache._stat_index"]
    end
```

Sources: [graphify/watch.py:1-34](), [graphify/detect.py:39-46](), [tests/test_watch.py:44-64]()

### Incremental Reconciliation Flow: Git & Watcher State Management

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        FileChanges["File Modifications & Deletions"]
        BranchSwitching["Branch Switching (Checkout)"]
    end

    subgraph "CodeEntitySpace"
        FileChanges --> QueuePending["graphify.watch._queue_pending()"]
        BranchSwitching --> QueueFull["graphify.watch._queue_pending_full()"]
        QueuePending --> DrainPending["graphify.watch._drain_pending()"]
        QueueFull --> DrainFull["graphify.watch._drain_pending_full()"]
        DrainPending --> RebuildCode["graphify.watch._rebuild_code()"]
        DrainFull --> RebuildCode
        RebuildCode --> ManifestCheck["graphify.detect.detect_incremental()"]
    end
```

Sources: [graphify/watch.py:34-133](), [tests/test_update_incremental.py:98-145]()

---

## File Watcher & Incremental Rebuild

The file watcher component (`graphify/watch.py`) runs continuously during development to detect file changes in monitored directories using the `watchdog` library. It tracks relevant file extensions defined in `_WATCHED_EXTENSIONS`, including source code, documentation, and image types [tests/test_watch.py:44-64]().

Key features managed by the watcher subsystem include:
- **Debounce Coalescing**: Groups rapid filesystem events to prevent redundant rebuild triggers.
- **Advisory Locking**: Coordinates execution via `_rebuild_lock` so that only one rebuild runs at a time per repository [tests/test_watch.py:14-18]().
- **Pending Changes Queue**: Records changes into `.pending_changes` via `_queue_pending` and `_drain_pending` during active rebuilds [graphify/watch.py:34-85]().
- **Build Config Persistence**: Saves corpus-shaping options like exclusion patterns and gitignore settings using `_write_build_config` under `.graphify_build.json` [graphify/watch.py:142-174]().
- **Smart Rebuild Dispatch**: Differentiates between AST-level rebuild requirements via `_batch_triggers_rebuild` and semantic re-extraction flags via `_batch_needs_llm_flag` [tests/test_watch.py:75-110]().

For implementation and operational details, see the child page: [File Watcher & Incremental Rebuild](#5.1).

Sources: [graphify/watch.py:34-174](), [tests/test_watch.py:44-110]()

---

## Git Hooks & Content-Addressable Cache

Graphify ties graph updates directly into the Git lifecycle via shell hooks and leverages a robust content-addressable caching layer to maximize performance.

| Automation Mechanism | Core Module / Functions | Primary Responsibility |
|---|---|---|
| **Post-Commit Hook** | `graphify/hooks.py` | Triggers background rebuilds for files changed in the HEAD commit, ensuring the graph stays current with new code changes. |
| **Post-Checkout Hook** | `graphify/hooks.py` | Handles branch changes by incrementally reconciling the graph state with newly checked-out files. |
| **AST & Semantic Cache** | `graphify/cache.py` | Two-tier content-addressable cache with stat indexing and portable path scrubbing to avoid redundant extractions [graphify/detect.py:39-46](). |
| **Pending Queues** | `graphify/watch.py` | `_queue_pending`, `_queue_pending_full`, and `_queue_pending_incremental` handle concurrent updates when locks are contested [graphify/watch.py:34-133](). |

For complete coverage of hook installation, background process management, and cache internals, see the child page: [Git Hooks & Content-Addressable Cache](#5.2).

Sources: [graphify/watch.py:34-133](), [graphify/detect.py:39-46]()

---

## Summary

Graphify's incremental updates and automation combine **file watching**, **git hook triggers**, and **content-addressable caching**. Together, these enable accurate, efficient, and mostly invisible knowledge graph synchronization aligned to developer workflows and repository events.

For more details about each pillar, explore the related child pages:
- [File Watcher & Incremental Rebuild](#5.1)  
- [Git Hooks & Content-Addressable Cache](#5.2)

Sources:  
- [graphify/watch.py:1-174]()  
- [graphify/detect.py:25-55]()  
- [tests/test_watch.py:44-110]()

---

