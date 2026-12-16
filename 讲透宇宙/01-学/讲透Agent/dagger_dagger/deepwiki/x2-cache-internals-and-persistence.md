<!-- source: DeepWiki mcp.deepwiki.com · repo dagger/dagger · extra page Cache Internals and Persistence · fetched 2026-11-13 -->

# Cache Internals and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/container_capture_test.go](core/container_capture_test.go)
- [core/value_transfer_test.go](core/value_transfer_test.go)
- [dagql/cache.go](dagql/cache.go)
- [dagql/cache_cloud_holding_test.go](dagql/cache_cloud_holding_test.go)
- [dagql/cache_current_entry.go](dagql/cache_current_entry.go)
- [dagql/cache_current_entry_test.go](dagql/cache_current_entry_test.go)
- [dagql/cache_debug.go](dagql/cache_debug.go)
- [dagql/cache_debug_test.go](dagql/cache_debug_test.go)
- [dagql/cache_digest_posting.go](dagql/cache_digest_posting.go)
- [dagql/cache_digest_posting_removal_bench_test.go](dagql/cache_digest_posting_removal_bench_test.go)
- [dagql/cache_digest_posting_removal_test.go](dagql/cache_digest_posting_removal_test.go)
- [dagql/cache_digest_posting_test.go](dagql/cache_digest_posting_test.go)
- [dagql/cache_egraph.go](dagql/cache_egraph.go)
- [dagql/cache_egraph_indexes_test.go](dagql/cache_egraph_indexes_test.go)
- [dagql/cache_identity_test.go](dagql/cache_identity_test.go)
- [dagql/cache_offer_owner.go](dagql/cache_offer_owner.go)
- [dagql/cache_offer_owner_test.go](dagql/cache_offer_owner_test.go)
- [dagql/cache_offer_restart_test.go](dagql/cache_offer_restart_test.go)
- [dagql/cache_part_admission_test.go](dagql/cache_part_admission_test.go)
- [dagql/cache_part_source_test.go](dagql/cache_part_source_test.go)
- [dagql/cache_payload_estimate_test.go](dagql/cache_payload_estimate_test.go)
- [dagql/cache_persistence_capture.go](dagql/cache_persistence_capture.go)
- [dagql/cache_persistence_capture_test.go](dagql/cache_persistence_capture_test.go)
- [dagql/cache_persistence_codec.go](dagql/cache_persistence_codec.go)
- [dagql/cache_persistence_import.go](dagql/cache_persistence_import.go)
- [dagql/cache_persistence_import_test.go](dagql/cache_persistence_import_test.go)
- [dagql/cache_persistence_resolver.go](dagql/cache_persistence_resolver.go)
- [dagql/cache_persistence_self.go](dagql/cache_persistence_self.go)
- [dagql/cache_persistence_worker.go](dagql/cache_persistence_worker.go)
- [dagql/cache_persistence_worker_test.go](dagql/cache_persistence_worker_test.go)
- [dagql/cache_prune.go](dagql/cache_prune.go)
- [dagql/cache_publication_boundary_test.go](dagql/cache_publication_boundary_test.go)
- [dagql/cache_remote_collection_benchmark_test.go](dagql/cache_remote_collection_benchmark_test.go)
- [dagql/cache_remote_entries.go](dagql/cache_remote_entries.go)
- [dagql/cache_remote_entries_test.go](dagql/cache_remote_entries_test.go)
- [dagql/cache_result_list_bench_test.go](dagql/cache_result_list_bench_test.go)
- [dagql/cache_schema_loader.go](dagql/cache_schema_loader.go)
- [dagql/cache_session_ownership_test.go](dagql/cache_session_ownership_test.go)
- [dagql/cache_shared_call_takeover_test.go](dagql/cache_shared_call_takeover_test.go)
- [dagql/cache_snapshot_scope_test.go](dagql/cache_snapshot_scope_test.go)
- [dagql/cache_stored_bundle.go](dagql/cache_stored_bundle.go)
- [dagql/cache_stored_bundle_bench_test.go](dagql/cache_stored_bundle_bench_test.go)
- [dagql/cache_stored_bundle_test.go](dagql/cache_stored_bundle_test.go)
- [dagql/cache_stored_holdings_test.go](dagql/cache_stored_holdings_test.go)
- [dagql/cache_stored_parts.go](dagql/cache_stored_parts.go)
- [dagql/cache_stored_persistence_test.go](dagql/cache_stored_persistence_test.go)
- [dagql/cache_stored_prune.go](dagql/cache_stored_prune.go)
- [dagql/cache_stored_prune_test.go](dagql/cache_stored_prune_test.go)
- [dagql/cache_stored_queries.go](dagql/cache_stored_queries.go)
- [dagql/cache_test.go](dagql/cache_test.go)
- [dagql/cache_usage.go](dagql/cache_usage.go)
- [dagql/cache_usage_chain_test.go](dagql/cache_usage_chain_test.go)
- [dagql/cache_usage_progress_test.go](dagql/cache_usage_progress_test.go)
- [dagql/cache_usage_test.go](dagql/cache_usage_test.go)
- [dagql/cache_value_merge.go](dagql/cache_value_merge.go)
- [dagql/cache_value_merge_benchmark_test.go](dagql/cache_value_merge_benchmark_test.go)
- [dagql/cache_value_merge_split_test.go](dagql/cache_value_merge_split_test.go)
- [dagql/cache_value_merge_test.go](dagql/cache_value_merge_test.go)
- [engine/server/graceful_stop_test.go](engine/server/graceful_stop_test.go)
- [engine/server/shared_work_session_removal_test.go](engine/server/shared_work_session_removal_test.go)
- [engine/server/snapshot_garbage.go](engine/server/snapshot_garbage.go)
- [engine/server/snapshot_garbage_test.go](engine/server/snapshot_garbage_test.go)
- [hack/designs/remote-cache/per-part-persistence.html](hack/designs/remote-cache/per-part-persistence.html)
- [hack/designs/remote-cache/result-foundations.html](hack/designs/remote-cache/result-foundations.html)
- [internal-docs/cache_persistence.md](internal-docs/cache_persistence.md)
- [internal-docs/cache_pruning.md](internal-docs/cache_pruning.md)
- [internal-docs/dagqltypes.md](internal-docs/dagqltypes.md)
- [internal-docs/lazy_evaluation.md](internal-docs/lazy_evaluation.md)

</details>



## Purpose and scope

This page describes the `dagql` cache as an in-memory result graph with optional persistence, focusing on its e-graph indexes, persisted value envelopes, value merging, pruning, usage and ownership tracking, and session-aware result lookup. Persistence is a best-effort checkpoint mechanism, not a runtime database or a crash-durability guarantee. [internal-docs/cache_persistence.md:19-41]()

Sources: [dagql/cache.go:46-80](), [dagql/cache_egraph.go:17-46](), [internal-docs/cache_persistence.md:19-41]()

## Cache model: results, recipes, and equivalence

The cache separates symbolic operation structure from materialized result values. An `egraphTerm` represents an operation shape and its input/output equivalence state: `selfDigest` identifies the operation shape, `inputEqIDs` records canonical input equivalence classes, and `termDigest` hashes the operation digest together with those canonical inputs. The term is symbolic; materialized payload ownership and output-digest indexing live on `sharedResult` and cache-level association maps. [dagql/cache_egraph.go:20-46]()

An equivalence class groups digests considered equivalent by the cache. `ensureTermInputEqIDsLocked` ensures an equivalence class for each input digest and canonicalizes its ID before constructing the term’s input list. `calcEgraphTermDigest` then derives the congruence key from the operation digest and canonical inputs. [dagql/cache_egraph.go:95-102](), [dagql/cache_egraph.go:120-125]()

The indexes initialized by `initEgraphLocked` connect digests, equivalence classes, terms, and results. These include digest-to-class mappings, input- and output-class-to-term mappings, result-to-term and term-to-result associations, output-class-to-result mappings, result digest postings, and the result-ID lookup map. [dagql/cache_egraph.go:161-220]()

**Diagram: From operation identity to cache indexes**

```mermaid
flowchart LR
    Natural["Same operation over equivalent inputs"]
    Self["selfDigest"]
    Inputs["inputDigests"]
    Classes["ensureTermInputEqIDsLocked"]
    Canonical["inputEqIDs"]
    TermKey["calcEgraphTermDigest"]
    Term["egraphTerm"]
    Index["egraphTermsByTermDigest"]
    Result["sharedResult"]
    Assoc["termResults and resultTerms"]
    Natural --> Self
    Natural --> Inputs
    Self --> TermKey
    Inputs --> Classes
    Classes --> Canonical
    Canonical --> TermKey
    TermKey --> Term
    Term --> Index
    Term --> Assoc
    Result --> Assoc
```

Sources: [dagql/cache_egraph.go:20-46](), [dagql/cache_egraph.go:95-102](), [dagql/cache_egraph.go:120-125](), [dagql/cache_egraph.go:161-220]()

**Diagram: Natural-language cache concepts mapped to code entities**

```mermaid
flowchart LR
    Concept["Operation shape"]
    Code["selfDigest"]
    Concept2["Equivalent input state"]
    Code2["eqClassID and inputEqIDs"]
    Concept3["Operation over canonical inputs"]
    Code3["termDigest"]
    Concept4["Cached materialized output"]
    Code4["sharedResult"]
    Concept5["Find terms by operation recipe"]
    Code5["egraphTermsByTermDigest"]
    Concept --> Code
    Concept2 --> Code2
    Concept3 --> Code3
    Concept4 --> Code4
    Concept5 --> Code5
```

Sources: [dagql/cache_egraph.go:20-46](), [dagql/cache_egraph.go:95-102](), [dagql/cache_egraph.go:190-215]()

### Input provenance and result associations

For each result-to-term association, `egraphResultTermAssoc` records whether each input slot was result-backed or digest-only when the association was created. `inputProvenanceForRefs` validates each structural input reference and emits the corresponding provenance kind. The implementation currently assumes congruent terms will not be observed with conflicting provenance for the same slot; if they are, the most recently observed provenance replaces the older one. [dagql/cache_egraph.go:48-76](), [dagql/cache_egraph.go:128-144]()

The e-graph also tracks term IDs, result IDs, output equivalence classes, and indexed digests separately. This lets the symbolic term relationship be represented independently from which concrete result currently supplies a value. [dagql/cache_egraph.go:20-46](), [dagql/cache_egraph.go:161-220]()

Sources: [dagql/cache_egraph.go:48-76](), [dagql/cache_egraph.go:128-144](), [dagql/cache_egraph.go:161-220]()

## Persisted values and codecs

### Result envelopes

A `PersistedResultEnvelope` is the structured payload stored for a result’s self value. Its `Kind` distinguishes null, object, scalar, list, and result-reference forms; other fields carry the GraphQL type name, object codec family, result identity, session resource handle, JSON payload, nested list items, and—where applicable—pending offers or stored parts. [dagql/cache_persistence_self.go:13-66]()

The envelope is versioned. The code documents version changes as compatibility boundaries: readers reject unsupported envelope versions, and the cache-level persistence schema also evolves as the interpretation of stored state changes. [dagql/cache_persistence_self.go:24-34](), [dagql/cache_persistence_import.go:146-159]()

The default self codec implements `PersistedSelfCodec`. On encode, it obtains the result’s call frame and, when possible, its persisted result ID, then constructs a `PersistEncodeContext` and encodes the result envelope. On decode, it creates a `PersistDecodeContext` from the server, result ID, and call frame before decoding the envelope. [dagql/cache_persistence_self.go:121-160]()

Object payloads can provide `EncodePersistedObject` and `DecodePersistedObject` implementations. A decoded object can also expose `DecodedDependencyResults`; the cache treats those captured results as dependencies that must be retained before publishing the decoded payload. [dagql/cache_persistence_self.go:90-118]()

Sources: [dagql/cache_persistence_self.go:13-66](), [dagql/cache_persistence_self.go:90-160](), [dagql/cache_persistence_import.go:146-159]()

### Value merge and replacement

`MergeValues` composes `PrepareValueMerge` and `CommitValueMerge`. Preparation clones and validates the incoming bundle, reserves record numbers, derives record identity, and decodes and validates payloads that may be installed. Commit selects targets against the cache as it stands, waits for open dependency attachments where needed, and performs commit-time checks before changing the cache. [dagql/cache_value_merge.go:52-60](), [dagql/cache_value_merge.go:87-118](), [dagql/cache_value_merge.go:121-158]()

Merge behavior is determined by the recipe’s current entry. A missing entry stores the record; an entry known only through holdings can acquire the record; an unexpired value is kept because the recipe identifies an interchangeable value; and expired values may be replaced in place or retired depending on cache role and whether the engine entry is in use. The merge reply describes the targets after commit. [dagql/cache_value_merge.go:30-50]()

The sending cache is validated against the receiving cache’s role: a blob-backed cache rejects merges from the Cloud, while an engine cache accepts merges only from the Cloud. A prepared merge is a one-terminal-action operation: it must be committed or released, and it holds a cache operation until that action. [dagql/cache_value_merge.go:63-85](), [dagql/cache_value_merge.go:96-118]()

**Diagram: Bundle merge from preparation through commit**

```mermaid
flowchart LR
    Bundle["ValueBundle"]
    Prepare["PrepareValueMerge"]
    Validate["Clone, validate, reserve IDs, prepare payloads"]
    Prepared["PreparedValueMerge"]
    Warm["warmMergeTargetParts"]
    Lock["egraphMu decision"]
    Wait["Wait for dependency attachment if open"]
    Commit["CommitValueMerge"]
    Reply["MergeReply"]
    Bundle --> Prepare
    Prepare --> Validate
    Validate --> Prepared
    Prepared --> Warm
    Warm --> Lock
    Lock --> Wait
    Wait --> Lock
    Lock --> Commit
    Commit --> Reply
```

Sources: [dagql/cache_value_merge.go:52-60](), [dagql/cache_value_merge.go:63-85](), [dagql/cache_value_merge.go:87-118](), [dagql/cache_value_merge.go:121-158]()

**Diagram: Natural-language value reuse mapped to merge code**

```mermaid
flowchart LR
    Situation["Incoming record has a recipe"]
    Identity["Derived record identity"]
    Target["Recipe current entry"]
    Keep["Keep unexpired interchangeable value"]
    Replace["Replace or retire expired value"]
    New["Create entry when no target exists"]
    API["MergeValues"]
    Prepare["PrepareValueMerge"]
    Commit["CommitValueMerge"]
    Situation --> API
    API --> Prepare
    Prepare --> Identity
    Identity --> Target
    Target --> Keep
    Target --> Replace
    Target --> New
    API --> Commit
```

Sources: [dagql/cache_value_merge.go:14-39](), [dagql/cache_value_merge.go:52-60](), [dagql/cache_value_merge.go:87-158]()

## Persistence lifecycle and import/export

### Startup import

`importPersistedState` returns immediately when no persistence database is configured. Otherwise it loads mirror rows for results, equivalence classes and digests, terms and inputs, result-output class associations, retention edges, dependencies, snapshot links, snapshot content, and imported-layer indexes. If the result, equivalence-class, and term sets are all empty, it reconciles empty owner leases instead of importing graph state. [dagql/cache_persistence_import.go:14-76]()

Import initializes the e-graph under `egraphMu`, validates nonzero equivalence-class IDs and digest references, reconstructs digest mappings, and restores result rows. Each result’s self payload must be present, decode as a `PersistedResultEnvelope`, have a nonempty kind, and match the supported envelope version; its call-frame JSON must also be present and parse successfully. [dagql/cache_persistence_import.go:79-134](), [dagql/cache_persistence_import.go:136-184]()

A blob-backed cache takes a different path from an engine cache: it restores stored parts from the envelope and does not decode each value. The import code explicitly describes this as retaining records as saved, while non-blob-backed imports decode persisted values as appropriate. [dagql/cache_persistence_import.go:191-198]()

### Checkpoint and shutdown persistence

`persistCurrentState` snapshots the retained graph, applies that snapshot to persistence, and updates the persisted-result count. The snapshot is copied under the e-graph read lock and includes the selected persisted-root closure, dependency rows, output equivalence classes, offers, payload state, and result metadata. [dagql/cache_persistence_worker.go:59-75](), [dagql/cache_persistence_worker.go:77-88](), [dagql/cache_persistence_worker.go:100-187]()

`Checkpoint` is available only for blob-backed caches with a persistence database. It serializes checkpoint attempts, saves the current state, and then requests a SQLite WAL checkpoint with truncation. A busy WAL checkpoint is reported as a warning; the save itself remains in place. [dagql/cache_persistence_worker.go:15-31](), [dagql/cache_persistence_worker.go:32-57]()

The general persistence model is a startup/shutdown checkpoint: the live cache is in memory, and runtime mutations are not continuously streamed to disk. A graceful startup attempts to import a valid snapshot; graceful shutdown attempts to persist retained state. This is best effort, and an unclean or suspect store is wiped rather than partially salvaged. [internal-docs/cache_persistence.md:19-41](), [internal-docs/cache_persistence.md:66-99](), [internal-docs/cache_persistence.md:157-172]()

**Diagram: Persistence checkpoint data flow**

```mermaid
flowchart LR
    Startup["NewCache startup"]
    DB["SQLite persistence database"]
    Import["importPersistedState"]
    Memory["In-memory dagql Cache"]
    Snapshot["snapshotPersistState"]
    Apply["applyPersistStateSnapshot"]
    Checkpoint["Checkpoint"]
    WAL["PRAGMA wal_checkpoint(TRUNCATE)"]
    Startup --> DB
    DB --> Import
    Import --> Memory
    Memory --> Snapshot
    Snapshot --> Apply
    Apply --> DB
    Checkpoint --> Snapshot
    Checkpoint --> WAL
    WAL --> DB
```

Sources: [dagql/cache_persistence_import.go:14-76](), [dagql/cache_persistence_worker.go:32-74](), [dagql/cache_persistence_worker.go:77-88](), [internal-docs/cache_persistence.md:66-99]()

**Diagram: Natural-language retained cache mapped to persistence entities**

```mermaid
flowchart LR
    Meaning["Retained cache state"]
    Roots["Persisted root closure"]
    Rows["MirrorResult and related mirror rows"]
    Envelope["PersistedResultEnvelope"]
    Snapshot["persistStateSnapshot"]
    SQLite["SQLite via persistdb"]
    Meaning --> Roots
    Roots --> Snapshot
    Snapshot --> Rows
    Rows --> Envelope
    Snapshot --> SQLite
```

Sources: [dagql/cache_persistence_worker.go:77-88](), [dagql/cache_persistence_worker.go:100-187](), [dagql/cache_persistence_self.go:36-66](), [dagql/cache_persistence_import.go:22-70]()

Sources: [dagql/cache_persistence_import.go:14-76](), [dagql/cache_persistence_import.go:79-134](), [dagql/cache_persistence_import.go:136-198](), [dagql/cache_persistence_worker.go:15-74](), [dagql/cache_persistence_worker.go:77-187](), [internal-docs/cache_persistence.md:19-41](), [internal-docs/cache_persistence.md:66-99]()

## Pruning and usage accounting

### Disk and metadata pruning

The cache exposes `CachePrunePolicy` inputs for all-entry pruning, filters, retention duration, reserved/max-used/min-free/target space, and an optional starting free-space value. `CachePruneReport` reports entries, reclaimed bytes, dropped retention edges, and dropped values. [dagql/cache.go:67-99]()

`PruneMetadataEstimate` is a structural pruning pass: it compares the cache’s estimated DAGQL metadata size against a maximum, compacts equivalence classes for non-blob-backed caches, snapshots session result IDs and prune state, computes an active closure, plans candidate root removals, and removes planned persisted edges. The report records estimates, compaction counts, candidate and plan counts, simulated reclamation, and dropped edges. [dagql/cache_prune.go:108-121](), [dagql/cache_prune.go:146-207](), [dagql/cache_prune.go:209-222]()

The pruning implementation distinguishes disk and metadata snapshots and simulates the effects of removing roots on dependency counts, owner holds, usage identities, and collected results. Its candidate and simulation structures also carry result sizes, dependency IDs, offer owners, persisted-edge state, and expiration information. [dagql/cache_prune.go:17-69](), [dagql/cache_prune.go:73-79]()

Sources: [dagql/cache.go:67-99](), [dagql/cache.go:107-179](), [dagql/cache_prune.go:17-79](), [dagql/cache_prune.go:108-121](), [dagql/cache_prune.go:146-222]()

### Usage entries and chains

`CacheUsageEntry` represents a reported cache entry with an ID, description, record type information, DAGQL call, size, creation and most-recent-use timestamps, and an active-use flag. These fields support usage reporting and prune decisions. [dagql/cache.go:55-65]()

The prune snapshot groups usage identities and tracks their sizes, alive members, and owner IDs. Its simulation tracks how many members remain alive per identity and which results are collected as roots and ownership are removed. This allows pruning to account for shared usage identities rather than treating each result as an isolated disk allocation. [dagql/cache_prune.go:23-27](), [dagql/cache_prune.go:51-69]()

At the metadata level, `CacheMetadataEstimate` separates result, term, and class-slot counts from offer-owner and payload bytes; `CachePayloadSizer` lets a value report a cheap byte count without walking or serializing the payload. [dagql/cache.go:107-127](), [dagql/cache.go:130-146]()

Sources: [dagql/cache.go:55-65](), [dagql/cache.go:107-146](), [dagql/cache_prune.go:23-69]()

**Diagram: Pruning roots while accounting for dependencies and usage identities**

```mermaid
flowchart LR
    Policy["CachePrunePolicy"]
    Roots["Persisted roots"]
    Snapshot["pruneSnapshot"]
    Active["Active session result closure"]
    Candidates["pruneCandidate list"]
    Plan["prunePlanEntry list"]
    Remove["removePrunedEdge"]
    Report["CachePruneReport"]
    Usage["usageIdentities and aliveMembers"]
    Deps["result dependencies and incoming counts"]
    Policy --> Candidates
    Roots --> Snapshot
    Snapshot --> Active
    Snapshot --> Usage
    Snapshot --> Deps
    Active --> Candidates
    Candidates --> Plan
    Plan --> Remove
    Remove --> Report
    Usage --> Plan
    Deps --> Plan
```

Sources: [dagql/cache.go:67-99](), [dagql/cache_prune.go:17-69](), [dagql/cache_prune.go:172-222]()

## Session ownership and result lookup

A cache result can be looked up without a session for exact-ID access, or with a session under canonical-equivalence modes. Canonical-equivalent lookup requires a session ID. The session-aware mode additionally checks that the session has bound the resources required by the result before serving it. [dagql/cache_persistence_resolver.go:9-20](), [dagql/cache_persistence_resolver.go:64-75](), [dagql/cache_persistence_resolver.go:116-143]()

For session-scoped lookups, `sharedResultByResultID` resolves the result while holding the e-graph read lock, rejects missing or valueless entries, optionally selects a canonical equivalent, checks resource requirements when requested, and calls `acquireSessionResultLocked` to acquire session ownership. It returns bookkeeping that includes the selected result and the requirement generation checked during lookup. [dagql/cache_persistence_resolver.go:97-143]()

`loadResultByResultID` selects exact lookup without a session and session-aware canonical lookup when a session ID is present. The subsequent load path ensures a persisted hit is decoded before returning it; for session lookups, it also performs a requirement-generation recheck before serving. [dagql/cache_persistence_resolver.go:146-174]()

Persisted snapshot-link inspection is deliberately different: `PersistedSnapshotLinksByResultID` performs an exact lookup with an empty session ID. Its comment states that startup/import paths inspect persisted entries without adding session ownership; persisted edges or dependency closure retain those entries instead. [dagql/cache_persistence_resolver.go:22-32]()

**Diagram: Session-scoped result loading**

```mermaid
flowchart LR
    Request["loadResultByResultID"]
    Mode["sharedResultLookupMode"]
    Resolve["sharedResultByResultID"]
    Canonical["canonicalEquivalentSharedResultLocked"]
    Check["sessionSatisfiesResourceRequirementsLocked"]
    Acquire["acquireSessionResultLocked"]
    Decode["ensurePersistedHitValueLoaded"]
    Recheck["session requirement recheck"]
    Serve["Return loaded result"]
    Request --> Mode
    Mode --> Resolve
    Resolve --> Canonical
    Canonical --> Check
    Check --> Acquire
    Acquire --> Decode
    Decode --> Recheck
    Recheck --> Serve
```

Sources: [dagql/cache_persistence_resolver.go:9-20](), [dagql/cache_persistence_resolver.go:97-143](), [dagql/cache_persistence_resolver.go:146-174]()

Sources: [dagql/cache_persistence_resolver.go:9-32](), [dagql/cache_persistence_resolver.go:51-75](), [dagql/cache_persistence_resolver.go:97-174]()

## Operational notes

- A persistence database is optional; without one, the cache import path is a no-op and persistence is disabled. [internal-docs/cache_persistence.md:68-75](), [dagql/cache_persistence_import.go:14-18]()
- Runtime cache state is in memory, and normal operation does not continuously persist mutations to SQLite. [internal-docs/cache_persistence.md:19-41](), [internal-docs/cache_persistence.md:101-110]()
- Persistence import validates graph rows and payload envelopes; an unsupported envelope version or malformed row is an import error rather than a partial decode. [dagql/cache_persistence_import.go:146-167]()
- The cache’s merge protocol distinguishes the Cloud’s blob-backed storage behavior from an engine’s value behavior, including which sender is accepted by each cache role. [dagql/cache_value_merge.go:41-50](), [dagql/cache_value_merge.go:96-104]()
- Metadata pruning is a separate operation from physical disk-usage pruning; its implementation describes itself as using a coarse structural estimate and deliberately skipping physical usage measurement. [dagql/cache_prune.go:108-121]()

Sources: [internal-docs/cache_persistence.md:19-41](), [internal-docs/cache_persistence.md:68-75](), [internal-docs/cache_persistence.md:101-110](), [dagql/cache_persistence_import.go:146-167](), [dagql/cache_value_merge.go:41-50](), [dagql/cache_value_merge.go:96-104](), [dagql/cache_prune.go:108-121]()

---

