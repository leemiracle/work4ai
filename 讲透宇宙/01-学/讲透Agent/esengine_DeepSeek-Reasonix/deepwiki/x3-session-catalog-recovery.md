<!-- source: DeepWiki mcp.deepwiki.com · repo esengine/DeepSeek-Reasonix · extra page Session Catalog & Recovery · fetched 2026-11-13 -->

# Session Catalog & Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/src/i18n/en_storage.ts](desktop/frontend-next/src/i18n/en_storage.ts)
- [desktop/frontend-next/src/port/mock_storage.ts](desktop/frontend-next/src/port/mock_storage.ts)
- [desktop/frontend-next/src/port/storage.ts](desktop/frontend-next/src/port/storage.ts)
- [desktop/frontend-next/src/ui/LegacySkips.tsx](desktop/frontend-next/src/ui/LegacySkips.tsx)
- [desktop/frontend-next/src/ui/Storage.test.tsx](desktop/frontend-next/src/ui/Storage.test.tsx)
- [desktop/frontend-next/src/ui/Storage.tsx](desktop/frontend-next/src/ui/Storage.tsx)
- [internal/frontend/serve/hub_archived_open_test.go](internal/frontend/serve/hub_archived_open_test.go)
- [internal/frontend/serve/hub_sync_test.go](internal/frontend/serve/hub_sync_test.go)
- [internal/frontend/serve/hub_tree.go](internal/frontend/serve/hub_tree.go)
- [internal/frontend/serve/hub_tree_archive_test.go](internal/frontend/serve/hub_tree_archive_test.go)
- [internal/frontend/serve/hub_tree_blank_root_test.go](internal/frontend/serve/hub_tree_blank_root_test.go)
- [internal/frontend/serve/hub_tree_empty_test.go](internal/frontend/serve/hub_tree_empty_test.go)
- [internal/frontend/serve/hub_tree_import_test.go](internal/frontend/serve/hub_tree_import_test.go)
- [internal/frontend/serve/hub_tree_openlookup_test.go](internal/frontend/serve/hub_tree_openlookup_test.go)
- [internal/frontend/serve/hub_tree_page.go](internal/frontend/serve/hub_tree_page.go)
- [internal/frontend/serve/hub_tree_remove_lineage_test.go](internal/frontend/serve/hub_tree_remove_lineage_test.go)
- [internal/frontend/serve/hub_tree_remove_v4_test.go](internal/frontend/serve/hub_tree_remove_v4_test.go)
- [internal/frontend/serve/session_versions_test.go](internal/frontend/serve/session_versions_test.go)
- [internal/frontend/serve/sessions_recovery.go](internal/frontend/serve/sessions_recovery.go)
- [internal/frontend/serve/storage.go](internal/frontend/serve/storage.go)
- [internal/frontend/serve/storage_test.go](internal/frontend/serve/storage_test.go)
- [internal/session/control/rewind.go](internal/session/control/rewind.go)
- [internal/session/control/rewind_versions.go](internal/session/control/rewind_versions.go)
- [internal/session/control/rewind_versions_test.go](internal/session/control/rewind_versions_test.go)
- [internal/state/migration/desktop_registry.go](internal/state/migration/desktop_registry.go)
- [internal/state/migration/migration.go](internal/state/migration/migration.go)
- [internal/state/migration/migration_test.go](internal/state/migration/migration_test.go)
- [internal/state/migration/migration_v5_marker_test.go](internal/state/migration/migration_v5_marker_test.go)
- [internal/state/migration/migration_v5_origin_test.go](internal/state/migration/migration_v5_origin_test.go)
- [internal/state/sessionstore/branch.go](internal/state/sessionstore/branch.go)
- [internal/state/sessionstore/legacy_listings.go](internal/state/sessionstore/legacy_listings.go)
- [internal/state/sessionstore/migrate_skip.go](internal/state/sessionstore/migrate_skip.go)
- [internal/state/sessionstore/recovery_archive.go](internal/state/sessionstore/recovery_archive.go)
- [internal/state/sessionstore/recovery_archive_test.go](internal/state/sessionstore/recovery_archive_test.go)
- [internal/state/sessionstore/save.go](internal/state/sessionstore/save.go)
- [internal/state/sessionstore/session_listing_helpers.go](internal/state/sessionstore/session_listing_helpers.go)
- [internal/state/sessionstore/session_sidecar_read_failure_test.go](internal/state/sessionstore/session_sidecar_read_failure_test.go)
- [internal/state/sessionstore/session_v4_import.go](internal/state/sessionstore/session_v4_import.go)
- [internal/state/sessionstore/session_v4_import_idshape_test.go](internal/state/sessionstore/session_v4_import_idshape_test.go)
- [internal/state/sessionstore/session_v4_import_test.go](internal/state/sessionstore/session_v4_import_test.go)
- [internal/state/sessionstore/session_v4_removal.go](internal/state/sessionstore/session_v4_removal.go)
- [internal/state/sessionstore/session_v4_removal_test.go](internal/state/sessionstore/session_v4_removal_test.go)
- [internal/state/sessionv4/catalog.go](internal/state/sessionv4/catalog.go)
- [internal/state/sessionv4/content.go](internal/state/sessionv4/content.go)
- [internal/state/sessionv4/doc.go](internal/state/sessionv4/doc.go)
- [internal/state/sessionv4/frames.go](internal/state/sessionv4/frames.go)
- [internal/state/sessionv4/message.go](internal/state/sessionv4/message.go)
- [internal/state/sessionv4/session.go](internal/state/sessionv4/session.go)
- [internal/state/sessionv4/session_test.go](internal/state/sessionv4/session_test.go)
- [internal/state/sessionv4/v4fixture/fixture.go](internal/state/sessionv4/v4fixture/fixture.go)
- [internal/state/storage/survey.go](internal/state/storage/survey.go)
- [internal/state/storage/survey_test.go](internal/state/storage/survey_test.go)

</details>



## Purpose & Scope
This page documents the technical implementation of Reasonix's session catalog, workspace trees, lineage management, session archiving, and recovery infrastructure as realized in `internal/frontend/serve` and `internal/state/sessionstore`. It covers the serve hub's session tree aggregation (`hub_tree.go`, `hub_tree_page.go`), recovery lineage tracking and conflict cleanup (`recovery_archive.go`), archival pipelines, legacy version import (`session_v4_import.go`), and metadata schema versioning (`branch.go`). The session catalog serves as the authoritative, hub-centric index bridging user frontends (such as the Bubbletea CLI TUI, Electron Studio, and HTTP serve clients) to physical session files and metadata sidecars on disk.

---

## 1. Hub Session Tree & Projections

The HTTP serve hub maintains a unified workspace view that maps active file-system roots to organized conversation lists. It supports pinned sessions, workspace grouping, progressive metadata loading, and the nesting of recovery copies and rewind versions.

### Core Data Structures

- `treeWorkspace` represents a project root or managed workspace, capturing roots, isolated worktree status, whether the workspace is explicitly remembered, and summary counts (`total`, `archived`, `remaining`) [internal/frontend/serve/hub_tree.go:62-91]().
- `treeSession` encapsulates conversation metadata for sidebar presentation:
  - `Path`: Canonical file path to the `.jsonl` session file.
  - `Name` & `Title`: Display names resolved via runtime caches or preview generation.
  - `Turns`: The authoritative turn count stored in the `.meta` sidecar.
  - `RuntimeID`: Non-empty if an active controller/pane currently drives this session [internal/frontend/serve/hub_tree_page.go:105-107]().
  - `Copies`: Folded recovery copies associated with this conversation line [internal/frontend/serve/hub_tree_page.go:77]().
  - `Versions`: Rewound conversation versions attached beneath the active row [internal/frontend/serve/hub_tree.go:108-116]().

### Tree Generation Pipeline

The Hub's `tree()` endpoint [internal/frontend/serve/hub_tree.go:55-94]() coordinates workspace lookups and delegates paging and filtering to `workspacePage` and `projectPage` [internal/frontend/serve/hub_tree_page.go:27-31](). 

```mermaid
graph TD
    "GET /tree" --> [Hub.tree]
    [Hub.tree] --> [Hub.projectPage]
    [Hub.projectPage] --> [Hub.listTreeSessions]
    [Hub.listTreeSessions] --> [sessionstore.ListSessionOrder]
    [Hub.projectPage] --> [attachVersions]
    [attachVersions] --> [sessionstore.ListSessionVersions]
    [Hub.projectPage] --> [Hub.unlistedOpenSessions]
    [Hub.projectPage] --> [writeJSON]
```

Sources:
- `internal/frontend/serve/hub_tree.go:29-117` []()
- `internal/frontend/serve/hub_tree_page.go:27-133` []()

---

## 2. Lineage Removal & Conflict Recovery

When runtime crashes or concurrent modifications trigger race conditions, Reasonix forks recovery branches. The catalog and storage layers coordinate lineage cleanup during deletion requests to ensure safe pruning of redundant files while preventing data loss on diverged work.

### Recovery Lineage Rules

- **Covered Copies (`recoveryArchiveLineage`)**: A recovery branch whose message content is completely subsumed by a parent or active sibling branch. These are automatically pruned when the lead session is deleted [internal/state/sessionstore/recovery_archive.go:119-158]().
- **Diverged Branches**: Recovery forks containing turns absent from the lead session. These are preserved during lead deletion [internal/frontend/serve/hub_tree_remove_lineage_test.go:88-105]().
- **Open Panes / Leases**: If any covered recovery sibling is held open by an active runtime lease (`TryAcquireSessionLease`), the deletion request is refused with an HTTP `409 Conflict` and error code `session.in_use` [internal/frontend/serve/hub_tree_remove_lineage_test.go:149-177]().

### Bounded Recovery Depth

To prevent infinite conflict-fork loops from exhausting filesystem resources, `SaveRecoveryBranch` enforces a maximum nesting limit:

```go
const SessionRecoveryMaxDepth = 3
```
Forks exceeding this limit trigger `ErrSessionRecoveryDepthExceeded`, requiring the writer to commit onto an existing branch [internal/state/sessionstore/save.go:67-80]().

```mermaid
graph TD
    "POST /tree/sessions/remove" --> [Hub.removeSession]
    [Hub.removeSession] --> [recoveryArchiveLineage]
    [recoveryArchiveLineage] --> [TryAcquireSessionLease]
    [TryAcquireSessionLease] -- "Held / In-Use" --> [409 Conflict: session.in_use]
    [TryAcquireSessionLease] -- "Free / Covered" --> [os.Remove session & sidecars]
```

Sources:
- `internal/state/sessionstore/save.go:67-80` []()
- `internal/state/sessionstore/recovery_archive.go:119-158` []()
- `internal/frontend/serve/hub_tree_remove_lineage_test.go:88-177` []()

---

## 3. Archival & Transactional Recovery Sidecars

Archiving a conversation removes it from the everyday active session list without modifying or deleting underlying `.jsonl` transcripts or `.meta` files [internal/state/sessionstore/branch.go:34-37]().

### Archival Implementation

- `SetSessionLineageArchived` resolves the complete recovery lineage via `recoveryArchiveLineage` and applies the archival state atomically across all related sibling paths [internal/state/sessionstore/recovery_archive.go:20-29]().
- Sidecars are locked via `LockSessionMetaPath` prior to writing updates [internal/state/sessionstore/recovery_archive.go:54-65]().
- If a write fails midway through a lineage update, `rollbackArchivedMetaSnapshots` restores previous metadata states or cleans up newly minted sidecars [internal/state/sessionstore/recovery_archive.go:103-117]().

Sources:
- `internal/state/sessionstore/branch.go:20-40` []()
- `internal/state/sessionstore/recovery_archive.go:15-117` []()

---

## 4. Legacy Session Import & Migration

Reasonix supports backward compatibility by detecting and importing legacy 1.x session formats (`sessions-v4`) on demand.

### Import Workflow

- `PrepareSessionPath` checks if a target path maps to a 1.x v4 session via `v4SessionFor` [internal/state/sessionstore/session_v4_import.go:71-87]().
- On first open, `importV4` copies transcript messages into the native format and writes a corresponding `.meta` sidecar containing `ImportSource` metadata (recording log size and content digests) [internal/state/sessionstore/session_v4_import.go:22-26, 129-146]().
- Subsequent opens check if the 1.x store progressed while the local copy remained untouched, refreshing it automatically if safe [internal/state/sessionstore/session_v4_import.go:105-127]().
- Explicit rescue operations (`RunLegacySessionImportInto`) scan arbitrary directories and route historical sessions back into their original workspaces or fallback destinations [internal/state/migration/migration.go:159-189]().

```mermaid
graph LR
    Legacy1x["1.x sessions-v4 Store"] --> v4SessionFor["v4SessionFor()"]
    v4SessionFor --> PrepareSessionPath["PrepareSessionPath()"]
    PrepareSessionPath --> importV4["importV4() / importV4As()"]
    importV4 --> NativeStore["Native .jsonl + .meta Sidecar"]
```

Sources:
- `internal/state/sessionstore/session_v4_import.go:22-146` []()
- `internal/state/migration/migration.go:151-189` []()

---

## 5. Metadata Schema Versioning & Survey Subsystem

To maintain fast listing times without parsing full `.jsonl` transcripts, session sidecars track content-derived metadata (`Turns`, `Preview`) certified by `SchemaVersion` [internal/state/sessionstore/branch.go:83-97]().

- **SchemaVersion 2**: Certified zero-turn count derived from a successful, error-aware decode, distinguishing it from legacy empty caches (`branchMetaCountsInitialVersion`) [internal/state/sessionstore/branch.go:106-113]().
- **Storage Survey (`internal/state/storage`)**: Computes exact file counts and byte volumes across state, cache, worktrees, and locks roots to power storage management panels in the Studio UI [internal/state/storage/survey_test.go:39-72]().

Sources:
- `internal/state/sessionstore/branch.go:80-113` []()
- `internal/state/storage/survey_test.go:39-105` []()

---

# Summary

The "Session Catalog & Recovery" subsystem provides robust session indexing, hierarchical sidebar trees, transactional archival across recovery lineages, safe conflict cleanup with lease protections, and seamless legacy session imports. By decoupling listing views from raw transcript parsing via `.meta` sidecars and `SchemaVersion` validation, the engine delivers high-performance navigation and reliable disaster recovery across all frontend surfaces.

---

# Code References Summary

| Concept / Feature | Key Files & Lines |
|-------------------|-------------------|
| Hub Tree Routing & Assembly | `internal/frontend/serve/hub_tree.go:29-117` |
| Workspace Paging & Lineage Folding | `internal/frontend/serve/hub_tree_page.go:27-133` |
| Recovery Lineage Archival & Traversal | `internal/state/sessionstore/recovery_archive.go:15-158` |
| Recovery Branch Depth & Save CAS | `internal/state/sessionstore/save.go:67-80` |
| Legacy v4 Session Import & Refresh | `internal/state/sessionstore/session_v4_import.go:22-146` |
| Branch Metadata Schema & Turns | `internal/state/sessionstore/branch.go:20-113` |
| Explicit Migration Rescue | `internal/state/migration/migration.go:151-189` |

---

