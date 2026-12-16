<!-- source: DeepWiki mcp.deepwiki.com · repo dagger/dagger · extra page Parts, Snapshot Sharing and Remote Cache · fetched 2026-11-13 -->

# Parts, Snapshot Sharing and Remote Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/engine/debug.go](cmd/engine/debug.go)
- [cmd/engine/remotecache.go](cmd/engine/remotecache.go)
- [cmd/engine/remotecache_test.go](cmd/engine/remotecache_test.go)
- [core/foreign_module_context_test.go](core/foreign_module_context_test.go)
- [core/http_lazy_test.go](core/http_lazy_test.go)
- [core/integration/remote_cache_harness_test.go](core/integration/remote_cache_harness_test.go)
- [core/integration/remote_cache_mixed_exec_test.go](core/integration/remote_cache_mixed_exec_test.go)
- [core/integration/remote_cache_rebuild_test.go](core/integration/remote_cache_rebuild_test.go)
- [core/integration/remote_cache_sharing_test.go](core/integration/remote_cache_sharing_test.go)
- [core/integration/remote_cache_transfer_test.go](core/integration/remote_cache_transfer_test.go)
- [core/lazy_completion_test.go](core/lazy_completion_test.go)
- [core/part_acquisition_test.go](core/part_acquisition_test.go)
- [core/part_delegation_mount_test.go](core/part_delegation_mount_test.go)
- [core/part_delegation_test.go](core/part_delegation_test.go)
- [core/part_filesystem_race_test.go](core/part_filesystem_race_test.go)
- [core/part_inline_test.go](core/part_inline_test.go)
- [core/part_offer_admission_test.go](core/part_offer_admission_test.go)
- [core/part_probe_test.go](core/part_probe_test.go)
- [core/part_publication_race_test.go](core/part_publication_race_test.go)
- [core/part_whole_restart_test.go](core/part_whole_restart_test.go)
- [core/persisted_decode_defaults.go](core/persisted_decode_defaults.go)
- [core/persisted_decode_defaults_test.go](core/persisted_decode_defaults_test.go)
- [core/schema/container_lazy_test.go](core/schema/container_lazy_test.go)
- [core/schema/container_rebuild_test.go](core/schema/container_rebuild_test.go)
- [core/schema/demanded_read_test.go](core/schema/demanded_read_test.go)
- [core/schema/directory_scratch_test.go](core/schema/directory_scratch_test.go)
- [core/schema/extra_digest_transfer_test.go](core/schema/extra_digest_transfer_test.go)
- [core/schema/foreign_module_context_test.go](core/schema/foreign_module_context_test.go)
- [core/schema/http_lazy_test.go](core/schema/http_lazy_test.go)
- [core/schema/lazy_stored_results_test.go](core/schema/lazy_stored_results_test.go)
- [core/schema/query_lazy_test.go](core/schema/query_lazy_test.go)
- [core/schema/remote_cache_fixture.go](core/schema/remote_cache_fixture.go)
- [core/schema/remote_cache_fixture_content.go](core/schema/remote_cache_fixture_content.go)
- [core/schema/remote_cache_fixture_test.go](core/schema/remote_cache_fixture_test.go)
- [core/schema_module_candidates_test.go](core/schema_module_candidates_test.go)
- [core/value_transfer.go](core/value_transfer.go)
- [core/value_transfer_chain_test.go](core/value_transfer_chain_test.go)
- [core/value_transfer_import_test.go](core/value_transfer_import_test.go)
- [dagql/cache_cloud_holding.go](dagql/cache_cloud_holding.go)
- [dagql/cache_complete_parts_retention_test.go](dagql/cache_complete_parts_retention_test.go)
- [dagql/cache_inputs.go](dagql/cache_inputs.go)
- [dagql/cache_inputs_test.go](dagql/cache_inputs_test.go)
- [dagql/cache_offer.go](dagql/cache_offer.go)
- [dagql/cache_offer_matrix_test.go](dagql/cache_offer_matrix_test.go)
- [dagql/cache_offer_test.go](dagql/cache_offer_test.go)
- [dagql/cache_part_boundary_test.go](dagql/cache_part_boundary_test.go)
- [dagql/cache_part_chain_lifetime_test.go](dagql/cache_part_chain_lifetime_test.go)
- [dagql/cache_part_content.go](dagql/cache_part_content.go)
- [dagql/cache_part_content_test.go](dagql/cache_part_content_test.go)
- [dagql/cache_part_decode_test.go](dagql/cache_part_decode_test.go)
- [dagql/cache_part_delegation.go](dagql/cache_part_delegation.go)
- [dagql/cache_part_delegation_test.go](dagql/cache_part_delegation_test.go)
- [dagql/cache_part_demand.go](dagql/cache_part_demand.go)
- [dagql/cache_part_fixture.go](dagql/cache_part_fixture.go)
- [dagql/cache_part_gate.go](dagql/cache_part_gate.go)
- [dagql/cache_part_host.go](dagql/cache_part_host.go)
- [dagql/cache_part_host_bench_test.go](dagql/cache_part_host_bench_test.go)
- [dagql/cache_part_install.go](dagql/cache_part_install.go)
- [dagql/cache_part_lazy.go](dagql/cache_part_lazy.go)
- [dagql/cache_part_progress_test.go](dagql/cache_part_progress_test.go)
- [dagql/cache_part_provider_test.go](dagql/cache_part_provider_test.go)
- [dagql/cache_part_refusal.go](dagql/cache_part_refusal.go)
- [dagql/cache_part_renewal.go](dagql/cache_part_renewal.go)
- [dagql/cache_part_renewal_test.go](dagql/cache_part_renewal_test.go)
- [dagql/cache_part_reselect_watch.go](dagql/cache_part_reselect_watch.go)
- [dagql/cache_part_reselect_watch_test.go](dagql/cache_part_reselect_watch_test.go)
- [dagql/cache_part_routes.go](dagql/cache_part_routes.go)
- [dagql/cache_part_source.go](dagql/cache_part_source.go)
- [dagql/cache_snapshot_sharing.go](dagql/cache_snapshot_sharing.go)
- [dagql/cache_snapshot_sharing_family_test.go](dagql/cache_snapshot_sharing_family_test.go)
- [dagql/cache_snapshot_sharing_test.go](dagql/cache_snapshot_sharing_test.go)
- [dagql/cache_transfer_fixture.go](dagql/cache_transfer_fixture.go)
- [dagql/cache_transfer_fixture_test.go](dagql/cache_transfer_fixture_test.go)
- [dagql/cache_transfer_types.go](dagql/cache_transfer_types.go)
- [dagql/cache_value_capture.go](dagql/cache_value_capture.go)
- [dagql/cache_value_codec.go](dagql/cache_value_codec.go)
- [dagql/cache_value_import.go](dagql/cache_value_import.go)
- [dagql/cache_value_merge_prepare_test.go](dagql/cache_value_merge_prepare_test.go)
- [dagql/cache_value_persistence_test.go](dagql/cache_value_persistence_test.go)
- [dagql/cache_value_transfer_test.go](dagql/cache_value_transfer_test.go)
- [engine/remotecache/protocol/protocol.go](engine/remotecache/protocol/protocol.go)
- [engine/remotecache/protocol/protocol_test.go](engine/remotecache/protocol/protocol_test.go)
- [engine/remotecache/remotecache.go](engine/remotecache/remotecache.go)
- [engine/remotecache/session.go](engine/remotecache/session.go)
- [engine/remotecache/session_test.go](engine/remotecache/session_test.go)
- [engine/remotecache/upload_timeout_test.go](engine/remotecache/upload_timeout_test.go)
- [engine/server/foreign_module_context_test.go](engine/server/foreign_module_context_test.go)
- [engine/server/remote_cache.go](engine/server/remote_cache.go)
- [engine/server/remote_cache_protocol.go](engine/server/remote_cache_protocol.go)
- [engine/server/remote_cache_protocol_test.go](engine/server/remote_cache_protocol_test.go)
- [engine/server/remote_cache_test.go](engine/server/remote_cache_test.go)
- [engine/server/snapshot_sharing.go](engine/server/snapshot_sharing.go)
- [engine/server/snapshot_sharing_ancestry_test.go](engine/server/snapshot_sharing_ancestry_test.go)
- [engine/server/snapshot_sharing_decode_test.go](engine/server/snapshot_sharing_decode_test.go)
- [engine/server/snapshot_sharing_test.go](engine/server/snapshot_sharing_test.go)
- [internal/testutil/cachetest/session.go](internal/testutil/cachetest/session.go)

</details>



## Purpose and scope

This page describes Dagger’s cache-part model, early snapshot sharing, part demand and installation, remote-cache content access, and value transfer between engines. It focuses on the `dagql.Cache` mechanisms and the engine-facing remote-cache adapter. [dagql/cache_part_source.go:18-40]() [dagql/cache_snapshot_sharing.go:18-29]() [engine/server/remote_cache_protocol_test.go:39-72]()

Sources: `dagql/cache_part_source.go`, `dagql/cache_snapshot_sharing.go`, `engine/server/remote_cache_protocol_test.go`

## 1. Model: values, parts, and snapshots

A transferred cache value is represented by a persisted record; parts describe independently addressable portions of that value’s output. `PartDescriptor` carries a part family, a persisted address, an optional snapshot value, absence state, a snapshot ID, and dependency IDs. A `PersistedPartAddress` is used to identify the requested part and output path; the demand path builds task keys from that address. [dagql/cache_part_source.go:26-40]() [dagql/cache_part_demand.go:116-127]()

Part acquisition distinguishes three readiness levels: `PartRunnable`, `PartDownloadable`, and `PartReady`. This lets the cache distinguish work that may be produced by running an operation, bytes that can be fetched, and a part that is already available. [dagql/cache_part_source.go:18-24]()

A snapshot is not simply a byte stream attached to a value: the snapshot manager supplies references that can be pinned, opened by snapshot ID, and attached to leases. The snapshot-sharing tests use fake references whose `Mount` and `ExportChain` methods panic, asserting that the sharing path itself does not need to mount or export snapshot bytes. [dagql/cache_snapshot_sharing_test.go:22-46]()

### Natural-language concepts mapped to code entities

The diagram maps the cache concepts to the concrete identifiers used by the implementation: a part address is probed, a source lease describes an available part, and a prepared installation is committed to the receiver. [dagql/cache_part_source.go:26-40]() [dagql/cache_part_source.go:53-79]() [dagql/cache_part_install.go:49-83]()

**Diagram: Part acquisition entities**

```mermaid
flowchart LR
    Demand["demandPart(ctx,res,address)"] --> Probe["PartProbe"]
    Probe --> Descriptor["PartDescriptor"]
    Descriptor --> Address["PersistedPartAddress"]
    Probe --> Lease["PartSourceLease"]
    Lease --> Readiness["PartReadiness"]
    Lease --> Prepare["PreparedReadyPart"]
    Prepare --> Commit["Commit"]
    Commit --> Receipt["ReadyPartReceipt"]
```

Sources: `dagql/cache_part_source.go`, `dagql/cache_part_demand.go`, `dagql/cache_part_install.go`

## 2. Part admission, discovery, and source leases

### 2.1 Probing and describing candidate parts

`PersistedPartDescriber` provides a pure description interface: `DescribeParts` returns probes without loading references or opening storage. `PartProbe` includes the descriptor plus flags describing local completeness, restore-only state, lazy-operation availability, and whether the part is busy. Revision fields accompany the probe so later work can validate that the underlying row or offer has not changed. [dagql/cache_part_source.go:34-51]()

A source lookup can derive a structural identity for a row from its `ResultCall`: `partLookupFor` derives the recipe digest, self digest, input digests, and extra digests. These are captured as lookup data rather than treated as a snapshot read. [dagql/cache_part_source.go:164-195]()

The source selection machinery represents candidates with their row, route, source facts, persisted record and revision, and potentially an offer owner. A candidate marked `unready` has no validated record and therefore cannot be selected, including its offer. [dagql/cache_part_source.go:197-209]()

### 2.2 Source lease lifetime and validation

`PartSourceLease` records the selected descriptor, target address, offer, readiness, cache-hit route, row revision, structural lookup facts, session identity, and any delegation proof. Its `Release` method is idempotent and releases incoming ownership and offer-owner holds before collecting unowned results. [dagql/cache_part_source.go:53-79]() [dagql/cache_part_source.go:130-161]()

For sessionless sharing, the lease records donated facts for a single full address and the receiver’s original ownership generation. The comments describe the intent: commit should reject a change to the receiver’s own structure or to the donated address’s publication, ownership link, or offer slot, without rejecting unrelated sibling changes. [dagql/cache_part_source.go:71-90]()

The donor-fact check examines the address’s output state, offer owner, applied snapshot-owner link, and row expiry. The applied owner link is specifically checked against the same snapshot ID and canonical output path; a desired link or accessor preseed does not count as an applied link. [dagql/cache_part_source.go:93-124]()

Sources: `dagql/cache_part_source.go`

## 3. Snapshot sharing: early local reuse

### 3.1 Admission and worker model

Early snapshot sharing lets an imported result row acquire ownership of an equivalent completed snapshot already present in the receiving engine, before a caller demands that row. Admission starts off; the engine enables it after restored ownership is ready. The queue, cohorts, and cache-owned worker are owned by the cache, while e-graph, import, and publication paths provide triggers. [dagql/cache_snapshot_sharing.go:18-29]()

`EnableSnapshotSharing` is idempotent while the cache is live and returns `ErrSnapshotSharingClosed` if the cache has already closed. `SnapshotSharingEnabled` reports whether admission is on. [dagql/cache_snapshot_sharing.go:31-42] [dagql/cache_snapshot_sharing.go:71-99]()

Notifications are collected during an e-graph mutation interval. The owning interval flushes changed equivalence classes into queued work before releasing the e-graph lock; nested callers reuse the outer collector. This defers enumeration until the mutation’s publication or rollback outcome is known. [dagql/cache_snapshot_sharing.go:44-60] [dagql/cache_snapshot_sharing.go:101-138]()

A queued `snapshotShareItem` represents one canonical output class, with one incoming hold per distinct registered member and counted cache operations that keep the cache open while the work is outstanding. If classes are unioned while work is pending, the queue is recanonicalized and the items’ members and operations are coalesced. [dagql/cache_snapshot_sharing.go:62-69] [dagql/cache_snapshot_sharing.go:140-172]()

### Natural-language concepts mapped to code entities

This diagram ties the high-level “share an equivalent local snapshot early” operation to the admission flag, e-graph mutation notifications, queue items, class membership, and part installation types. [dagql/cache_snapshot_sharing.go:18-29]() [dagql/cache_snapshot_sharing.go:62-89]() [dagql/cache_snapshot_sharing.go:101-128]() [dagql/cache_part_install.go:49-83]()

**Diagram: Early snapshot-sharing flow**

```mermaid
flowchart TD
    Enable["Cache.EnableSnapshotSharing"] --> Admission["snapshotShareOn"]
    Mutation["e-graph mutation"] --> Notify["snapshotShareNotifications"]
    Notify --> Flush["flushShareNotificationsLocked"]
    Flush --> Queue["queueSnapshotShareLocked"]
    Queue --> Item["snapshotShareItem"]
    Item --> Probe["PartProbe"]
    Probe --> Source["PartSourceLease"]
    Source --> Prepare["PreparedReadyPart"]
    Prepare --> Install["Commit"]
    Install --> Owned["receiver owns local snapshot"]
```

Sources: `dagql/cache_snapshot_sharing.go`, `dagql/cache_part_source.go`, `dagql/cache_part_install.go`

### 3.2 Why sharing uses ownership rather than copying

The sharing test fixture’s snapshot reference tracks pin, open, release, and lease-attachment calls, but makes mount and export operations invalid. This models sharing as reference and ownership bookkeeping rather than copying or reading snapshot bytes. [dagql/cache_snapshot_sharing_test.go:22-46] [dagql/cache_snapshot_sharing_test.go:48-90]()

An integration test exercises the corresponding cross-engine scenario: engine B captures the same host-directory content locally, then imports engine A’s value. The test verifies that the imported row takes its own snapshot link to B’s donor snapshot, and that installation occurs once without a downloaded chain, content-provider read, or evaluation of the imported value’s lazy operation. [core/integration/remote_cache_sharing_test.go:17-25] [core/integration/remote_cache_sharing_test.go:74-105] [core/integration/remote_cache_sharing_test.go:111-141]()

The test also restarts engine B and checks that the imported row retains its snapshot ownership, demonstrating persistence of the installed ownership relationship across restart in that scenario. [core/integration/remote_cache_sharing_test.go:143-149]()

Sources: `dagql/cache_snapshot_sharing_test.go`, `core/integration/remote_cache_sharing_test.go`

## 4. Part demand, delegation, and installation

### 4.1 Demand path

`usesPartAcquisition` determines whether a result uses managed part acquisition. It applies to values implementing `HasPartHost`; imported rows, restored delegation, existing offers, or an existing gate can cause the gate to become managed. [dagql/cache_part_demand.go:32-61]()

`evaluateAcquiredScope` takes an incoming ownership hold on the receiver and releases it when the operation completes. If the caller does not specify parts, it probes metadata, maps transferred outputs, demands metadata when present, and then demands each part declared for the requested output path. It runs the resulting part demands concurrently using an `errgroup`. [dagql/cache_part_demand.go:63-115]()

`demandPart` validates that the request is permitted in the current snapshot-sharing context, enters the part-demand scope, and runs an acquisition task keyed by the requested address. If an installation is already in progress, it joins that task. Otherwise, it probes the receiver; a locally complete, non-busy part follows the local-open path. [dagql/cache_part_demand.go:142-197]()

The demand loop includes refusal and retry handling. It checks cancellation, detects an already-installed part, probes persisted state, and treats a receiver whose persisted state is not ready as a refusal rather than proceeding as if it had a usable source. [dagql/cache_part_demand.go:154-189]()

### 4.2 Preparing and committing a ready part

`PreparedReadyPart` captures the receiver, source lease, permit, persisted record, dependencies, protections, accessors, and the prepared store or encoded representation. Its `seal` step records the receiver representation that `Commit` must find, any preceding installations, and—when the receiver is encoded—the envelope pointer that this preparation will publish. [dagql/cache_part_install.go:49-83] [dagql/cache_part_install.go:85-113]()

The receiver representation includes the receiver row, payload revision, persisted-envelope pointer, and typed-versus-encoded state. A preparation based on an earlier prepared prefix carries that expected representation and the prefix’s predecessor identities forward. [dagql/cache_part_install.go:115-145]()

`PreparedReadyPart.Release` is guarded by an atomic consumed flag. If the part was not published, it releases protections and accessors; in either case, it releases dependency holds, the source lease, and the permit. An unpublished receiver hold is also released. [dagql/cache_part_install.go:165-197]()

A `ReadyPartReceipt` retains the settled receiver and task identity and can release the receiver’s part-row ownership once. The receipt also stores the snapshot-sharing report captured when the part settled. [dagql/cache_part_install.go:147-163]()

### 4.3 Local snapshot reuse versus downloaded content

The local-reuse case is important for imported values: an integration test verifies that an exact imported host-directory row can acquire the donor’s locally available snapshot without requesting content or evaluating the lazy operation. It also checks the event sequence for one `installed-ready` event and one `settled` event, with no `installed-chain` or `provider-read` event. [core/integration/remote_cache_sharing_test.go:97-130]()

This distinguishes two outcomes at a high level: a ready local equivalent can be installed through snapshot ownership, while a part whose bytes are not locally available can use the content-provider path described below. The exact routing state machine is implemented in the demand and source files. [dagql/cache_part_demand.go:183-197]() [dagql/cache_part_content.go:116-127]()

Sources: `dagql/cache_part_demand.go`, `dagql/cache_part_install.go`, `core/integration/remote_cache_sharing_test.go`

## 5. Remote-cache protocol and content delivery

### 5.1 Cache merge across engines

The remote-cache adapter is attached to a cache through `AttachRemoteCacheBridge`, then constructed with the cache and bridge. The protocol test exports a `ValueBundle` from one cache and merges it into another through `RemoteCacheAdapter.Merge`. The merge response identifies the receiving cache generation and engine time, maps each transferred ordinal to a destination value number, includes dependency and completion/offer information, and reports retained roots and skipped values. [engine/server/remote_cache_protocol_test.go:30-72]()

The protocol test also establishes an important response rule: if a merge committed but a later release failed, the adapter still answers with the committed merge result so the sender learns what changed. If the merge did not commit, the error is returned. [engine/server/remote_cache_protocol_test.go:74-111]()

### 5.2 Offered snapshot chains and HTTP content source

`PartContentSource` is the cache’s content source for part chains. It has an optional HTTP transport, an attachable `RemoteCacheBridge`, and an optional override used by tests and the environment-gated transfer fixture. The default transport disables transparent compression so offered compressed bytes can be verified unchanged. [dagql/cache_part_content.go:43-68] [dagql/cache_part_content.go:95-114]()

`Available` performs a pure availability check. An empty layer chain is treated as scratch; otherwise all layer addresses must be usable, unless the offer has a renewal key and a bridge is attached. Usability requires an absolute HTTP(S) URL with a host and an absent or unexpired expiration time. [dagql/cache_part_content.go:116-127] [dagql/cache_part_content.go:169-189]()

`Provider` freezes the offer’s layers and copies its address map when constructing a provider. It creates no request during construction. A snapshot-share-preparation context receives a refusing provider before an override is consulted, preventing preparation from reaching a provider that could count or perform reads. [dagql/cache_part_content.go:129-157]()

When an address is absent or expired, it is classified as missing; a non-HTTP(S) address is unavailable and is not opened or renewed. The content code defines `401`, `403`, `404`, and `410` as renewal-retry statuses, and bounds idle time without byte progress at 30 seconds. [dagql/cache_part_content.go:27-41] [dagql/cache_part_content.go:159-179]()

### Natural-language concepts mapped to code entities

The diagram connects an engine-to-engine value merge with the subsequent part-content path: the receiving adapter merges the bundle; part offers and addresses describe available content; the `PartContentSource` provides a content reader when a local snapshot cannot satisfy demand. [engine/server/remote_cache_protocol_test.go:39-72]() [dagql/cache_part_content.go:54-68]() [dagql/cache_part_content.go:116-157]()

**Diagram: Remote value and part-content flow**

```mermaid
sequenceDiagram
    participant A as "source Cache"
    participant B as "RemoteCacheAdapter"
    participant C as "target Cache"
    participant D as "PartContentSource"
    participant E as "HTTP blob address"
    A->>A: "WithExportedValues"
    A->>B: "protocol.Merge{Bundle}"
    B->>C: "MergeValues"
    C-->>B: "MergeReply"
    B-->>A: "protocol.Merged"
    Note over C: "probe and demand PersistedPartAddress"
    C->>D: "Available(offer, now)"
    D-->>C: "usable address or renewal route"
    C->>D: "Provider(ctx, offer, demand)"
    D->>E: "HTTP content request"
    E-->>D: "layer bytes"
    D-->>C: "content.InfoReader"
```

Sources: `engine/server/remote_cache_protocol_test.go`, `dagql/cache_part_content.go`, `dagql/cache_part_demand.go`

### 5.3 Value bundle and imported result identity

The remote-cache protocol test shows the bundle-level exchange: source values are exported into a `dagql.ValueBundle`, then the target adapter merges that bundle and returns mappings and retention state. The result’s ordinal remains tied to the source bundle, while its destination value number belongs to the target cache. [engine/server/remote_cache_protocol_test.go:39-72]()

The integration fixture demonstrates that imported results are addressable as handles and can be targeted exactly. It records the imported type, handle, and result ID, then demands evaluation of the exact imported row rather than relying on an ordinary handle read that might select an earlier local equivalent. [core/integration/remote_cache_sharing_test.go:91-105]()

The fixture’s query is installed only when the environment-gated fixture root is configured. It exposes `_remoteCacheFixture` as a non-cached query field because its test operations read and mutate external fixture state. [core/schema/remote_cache_fixture.go:25-39] [core/schema/remote_cache_fixture.go:57-80]()

Sources: `engine/server/remote_cache_protocol_test.go`, `core/integration/remote_cache_sharing_test.go`, `core/schema/remote_cache_fixture.go`

## 6. Lifecycle and correctness properties

Part and sharing work is protected by explicit ownership accounting. A share item holds incoming ownership for distinct class members; a part source lease releases its source and offer-owner holds; demand holds the receiver while evaluating; and prepared parts release dependencies and temporary references when not published. [dagql/cache_snapshot_sharing.go:62-69]() [dagql/cache_part_source.go:140-161]() [dagql/cache_part_demand.go:63-75]() [dagql/cache_part_install.go:171-197]()

Snapshot sharing does not keep the e-graph lock while waiting for probing, preparation, or commit work. The sharing implementation documents the lock boundary and requires the ordinary part transaction to follow the `E -> G -> P` order. Queue notifications are flushed while the outer e-graph mutation still owns its lock, but the worker does not hold that lock while waiting. [dagql/cache_snapshot_sharing.go:26-29]()

The source code also validates publication against captured revisions and representations. A prepared part is sealed with the representation that commit must observe; this prevents a preparation from publishing against a receiver state that changed after it was prepared. [dagql/cache_part_install.go:68-82] [dagql/cache_part_install.go:85-113]()

Sources: `dagql/cache_snapshot_sharing.go`, `dagql/cache_part_source.go`, `dagql/cache_part_demand.go`, `dagql/cache_part_install.go`

## 7. Tests and observable behavior

The snapshot-sharing tests provide a storage-free manager that counts pins, opens, releases, and lease attachments. That lets tests exercise sharing ownership and lease behavior without mounting or exporting snapshots. [dagql/cache_snapshot_sharing_test.go:22-46] [dagql/cache_snapshot_sharing_test.go:48-90]()

Remote-cache protocol tests cover bundle merge results, cache identity, retained roots, skipped entries, and the distinction between committed and refused merges. [engine/server/remote_cache_protocol_test.go:39-111]()

Content-source tests use an in-process `RoundTripper` that records requests, range headers, open bodies, and closes, and can simulate HTTP errors, truncation, corruption, ignored ranges, stalled headers, and stalled bodies. This supports testing the provider’s integrity and cancellation behavior without relying on a remote service. [dagql/cache_part_content_test.go:27-58] [dagql/cache_part_content_test.go:92-135] [dagql/cache_part_content_test.go:150-212]()

The integration test for shared host-directory snapshots checks observable part events and persistence across engine restart. The test specifically distinguishes early sharing from exact-row demand: either route may install the part, while both are expected to avoid a download when the equivalent snapshot is already local. [core/integration/remote_cache_sharing_test.go:17-25] [core/integration/remote_cache_sharing_test.go:97-149]()

Sources: `dagql/cache_snapshot_sharing_test.go`, `engine/server/remote_cache_protocol_test.go`, `dagql/cache_part_content_test.go`, `core/integration/remote_cache_sharing_test.go`

---

