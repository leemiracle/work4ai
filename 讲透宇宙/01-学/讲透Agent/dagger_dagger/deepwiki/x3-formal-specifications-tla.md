<!-- source: DeepWiki mcp.deepwiki.com · repo dagger/dagger · extra page Formal Specifications (TLA+) · fetched 2026-11-13 -->

# Formal Specifications (TLA+)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dagger/modules/tla-check/dagger.gen.go](.dagger/modules/tla-check/dagger.gen.go)
- [.dagger/modules/tla-check/internal/dagger/tla-check.gen.go](.dagger/modules/tla-check/internal/dagger/tla-check.gen.go)
- [.dagger/modules/tla-check/main.go](.dagger/modules/tla-check/main.go)
- [dagql/tla/CacheLifecycle.tla](dagql/tla/CacheLifecycle.tla)
- [dagql/tla/CacheLifecycle_attach_release_reader.cfg](dagql/tla/CacheLifecycle_attach_release_reader.cfg)
- [dagql/tla/CacheLifecycle_decode_cancel.cfg](dagql/tla/CacheLifecycle_decode_cancel.cfg)
- [dagql/tla/CacheLifecycle_decode_cancel_liveness.cfg](dagql/tla/CacheLifecycle_decode_cancel_liveness.cfg)
- [dagql/tla/CacheLifecycle_resources.cfg](dagql/tla/CacheLifecycle_resources.cfg)
- [dagql/tla/CacheLifecycle_resources_latedep.cfg](dagql/tla/CacheLifecycle_resources_latedep.cfg)
- [dagql/tla/CacheLifecycle_resources_latedep_cascade.cfg](dagql/tla/CacheLifecycle_resources_latedep_cascade.cfg)
- [dagql/tla/CacheLifecycle_resources_latedep_recheck.cfg](dagql/tla/CacheLifecycle_resources_latedep_recheck.cfg)
- [dagql/tla/CacheLifecycle_resources_restart.cfg](dagql/tla/CacheLifecycle_resources_restart.cfg)
- [dagql/tla/CacheLifecycle_shared_claims.cfg](dagql/tla/CacheLifecycle_shared_claims.cfg)
- [dagql/tla/CacheLifecycle_shared_claims_prune.cfg](dagql/tla/CacheLifecycle_shared_claims_prune.cfg)
- [dagql/tla/CacheLifecycle_shared_claims_prune_stale_edge.cfg](dagql/tla/CacheLifecycle_shared_claims_prune_stale_edge.cfg)
- [dagql/tla/CacheLifecycle_shared_claims_stale_edge.cfg](dagql/tla/CacheLifecycle_shared_claims_stale_edge.cfg)
- [dagql/tla/README.md](dagql/tla/README.md)
- [dagql/tla/SnapshotChain.tla](dagql/tla/SnapshotChain.tla)
- [dagql/tla/SnapshotChain_export.cfg](dagql/tla/SnapshotChain_export.cfg)
- [dagql/tla/SnapshotChain_import.cfg](dagql/tla/SnapshotChain_import.cfg)

</details>



## Purpose and scope

The TLA+ specifications model concurrency and persistence behavior around Dagger’s cache and snapshot-transfer paths. The central dagql model is `CacheLifecycle.tla`; its scenarios are selected by TLC configuration files and cover cache lookup, in-flight call deduplication, publication, ownership and release, lazy evaluation, persistence, and related races. [dagql/tla/CacheLifecycle.tla:3-26]()

The `tla-check` development module runs TLC configurations and checks their outcomes against an expected-outcome map. Its documentation says the module is dev-environment scoped and deliberately does **not** run in CI; it also requires a full cache-lifecycle run before pushing changes under `dagql/tla`. [dagql/tla/README.md:46-64]()

**Sources:** [dagql/tla/CacheLifecycle.tla:3-26](), [dagql/tla/README.md:46-64]()

## Model inventory

| Model or harness | Role documented by the supplied files |
|---|---|
| `CacheLifecycle.tla` | Models the dagql cache result lifecycle and concurrency kernel, including lookup, deduplication, publication, ownership, release, lazy evaluation, persistence, nested calls, and session-resource validation. [dagql/tla/CacheLifecycle.tla:3-26]() |
| `CacheLifecycle_*.cfg` | Selects an individual scenario and its bounds, enabled mechanisms, and checked invariants or temporal properties. The README says configurations choose scenarios, not alternative implementations. [dagql/tla/README.md:9-15]() |
| `SnapshotChain.tla` | Models immutable snapshot transfer below DagQL, including import/export, snapshot and content pins, lookup, attachment, validation, and garbage-collection interactions. [dagql/tla/SnapshotChain.tla:1-35]() |
| `.dagger/modules/tla-check` | Provides Dagger functions for running cache-lifecycle checks, selected configurations, and individual TLC runs. The generated dispatcher also includes a `ClientLifecycle` function entry. [dagql/tla/README.md:46-64](), [.dagger/modules/tla-check/main.go:200-218]() |

The supplied file contents do not include the specification or configuration files under `engine/server/tla`, so their state variables, invariants, and scenario coverage cannot be described here. The generated module exposes a `ClientLifecycle` dispatch case, but the available lines do not establish which model that function runs. [.dagger/modules/tla-check/main.go:200-218]()

**Sources:** [dagql/tla/CacheLifecycle.tla:3-26](), [dagql/tla/README.md:9-15](), [dagql/tla/SnapshotChain.tla:1-35](), [.dagger/modules/tla-check/main.go:200-218]()

## Cache lifecycle model

`CacheLifecycle.tla` models one `GetOrInitCall` from lookup to return, while allowing other modeled actions to interleave. Its documented behavior includes cache hits and misses; `Cache.ongoingCalls` singleflight deduplication; both result-publication branches; ownership counting and release; a dependency-attachment barrier; session release and persisted-edge pruning; lazy evaluation; persistence import, decode, flush, and restart; and calls made from inside a call executor. [dagql/tla/CacheLifecycle.tla:3-26]()

The model treats an atomic action as one Go critical section or one lock-free atomic transition. Its header describes `egraphMu` as a read-write lock: write-locked operations exclude other sections, while selected read sections may overlap. The header gives a commutation argument for those read sections and describes a `SharedSections = "split"` mode that explores their interleavings. [dagql/tla/CacheLifecycle.tla:32-67]()

### Abstraction and validation boundaries

The specification uses a static partition of call identities, `ClassOf`, rather than modeling runtime e-graph class merging. It also permits lookup to miss when a candidate exists, intentionally over-approximating candidate selection and exercising a duplicate-execution window. The header explicitly identifies interchangeability of equivalent results as a model axiom rather than a checked property. [dagql/tla/CacheLifecycle.tla:69-80]()

Session-resource requirements are modeled: results carry a resource handle and a stored required-resource set, and sessions carry bound handles. The model checks lookup filtering against those bindings and revalidates a selected hit using the requirement generation captured at selection. [dagql/tla/CacheLifecycle.tla:81-94]()

**Sources:** [dagql/tla/CacheLifecycle.tla:3-26](), [dagql/tla/CacheLifecycle.tla:32-67](), [dagql/tla/CacheLifecycle.tla:69-94]()

### Natural-language behavior mapped to model entities

**Diagram: Cache lifecycle concepts and specification entities**

```mermaid
flowchart LR
    NL_Lookup["Cache lookup"]
    NL_Dedup["In-flight call deduplication"]
    NL_Publication["Result publication"]
    NL_Ownership["Ownership and release"]
    NL_Resources["Session-resource validation"]
    NL_Persistence["Import, decode, flush, restart"]

    SPEC["CacheLifecycle.tla"]
    ACT_LOOKUP["LookupHit"]
    ACT_CLAIM["WaiterClaim"]
    ACT_RELEASE["ReleaseSessionMark / ReleaseSessionSnapshot"]
    ACT_BARRIER["ReadBarrierOk"]
    ENTITY["getOrInitCallInner"]
    CONFIG["CacheLifecycle_resources.cfg"]
    DECODE["CacheLifecycle_decode_cancel.cfg"]

    NL_Lookup --> SPEC
    NL_Dedup --> SPEC
    NL_Publication --> SPEC
    NL_Ownership --> SPEC
    NL_Resources --> SPEC
    NL_Persistence --> SPEC

    SPEC --> ACT_LOOKUP
    SPEC --> ACT_CLAIM
    SPEC --> ACT_RELEASE
    SPEC --> ACT_BARRIER
    SPEC --> ENTITY
    CONFIG --> NL_Resources
    DECODE --> NL_Persistence
```

The diagram associates the cache behaviors named in the model header with model actions and scenario files. The model header names `LookupHit`, `WaiterClaim`, release-marking actions, and `ReadBarrierOk`; it also cites `getOrInitCallInner` in its discussion of possible lookup misses. [dagql/tla/CacheLifecycle.tla:36-54](). The resource and decode configuration files identify their respective scenarios and checked behavior. [dagql/tla/CacheLifecycle_resources.cfg:1-8](), [dagql/tla/CacheLifecycle_decode_cancel.cfg:1-17]()

**Sources:** [dagql/tla/CacheLifecycle.tla:36-54](), [dagql/tla/CacheLifecycle_resources.cfg:1-8](), [dagql/tla/CacheLifecycle_decode_cancel.cfg:1-17]()

## Configuration scenarios and invariants

Each configuration supplies constants that bound the model and enable or disable features. For example, `CacheLifecycle_resources.cfg` uses two sessions, two calls, one resource handle, release enabled, and persistence and lazy evaluation disabled. It checks ownership and lifecycle invariants as well as `RequiredExact` and `ReturnedResourcesBound`. [dagql/tla/CacheLifecycle_resources.cfg:25-66]()

`CacheLifecycle_resources_restart.cfg` enables persistence and import initialization, then checks resource accounting across import and restart. Its comments describe dependency-first recomputation of required resources during import and decode installs that leave the stored resource fields unchanged. [dagql/tla/CacheLifecycle_resources_restart.cfg:1-24]()

`CacheLifecycle_decode_cancel.cfg` models cancellation during persisted decode, including cancellation of a decode leader or parked joiner. It checks `DecodeMutualExclusion`, `NoSpuriousErrors`, and `CancelOnlyOwn` alongside type, ownership, and return-state properties. Its companion liveness configuration uses `LiveSpec` and checks `EventuallyTerminal` under fair scheduling. [dagql/tla/CacheLifecycle_decode_cancel.cfg:1-18](), [dagql/tla/CacheLifecycle_decode_cancel_liveness.cfg:1-13]()

The late-dependency scenario covers explicit retention edges on already-published results and checks that resource requirements remain exact and that returned results satisfy the modeled resource constraints. [dagql/tla/CacheLifecycle_resources_latedep.cfg:1-19]()

**Sources:** [dagql/tla/CacheLifecycle_resources.cfg:25-66](), [dagql/tla/CacheLifecycle_resources_restart.cfg:1-24](), [dagql/tla/CacheLifecycle_decode_cancel.cfg:1-18](), [dagql/tla/CacheLifecycle_decode_cancel_liveness.cfg:1-13](), [dagql/tla/CacheLifecycle_resources_latedep.cfg:1-19]()

### Natural-language scenarios mapped to configuration entities

**Diagram: Resource-validation scenarios and their configuration files**

```mermaid
flowchart TD
    RESOURCE["Session-resource safety"]
    BASE["CacheLifecycle_resources.cfg"]
    RESTART["CacheLifecycle_resources_restart.cfg"]
    LATE["CacheLifecycle_resources_latedep.cfg"]
    GROWTH["CacheLifecycle_resources_latedep_recheck.cfg"]
    CASCADE["CacheLifecycle_resources_latedep_cascade.cfg"]
    INV_EXACT["RequiredExact"]
    INV_BOUND["ReturnedResourcesBound"]
    INV_HIT["ReturnedHitSatisfied"]

    RESOURCE --> BASE
    RESOURCE --> RESTART
    RESOURCE --> LATE
    RESOURCE --> GROWTH
    RESOURCE --> CASCADE
    BASE --> INV_EXACT
    BASE --> INV_BOUND
    RESTART --> INV_EXACT
    RESTART --> INV_BOUND
    LATE --> INV_EXACT
    LATE --> INV_BOUND
    LATE --> INV_HIT
```

The base, restart, and late-dependency configuration comments describe the resource scenarios and name their checked properties. The additional recheck and cascade configuration filenames are listed as part of the supplied cluster; their contents were not included, so the diagram indicates their scenario association without asserting configuration details beyond their names. [dagql/tla/CacheLifecycle_resources.cfg:1-8](), [dagql/tla/CacheLifecycle_resources_restart.cfg:1-24](), [dagql/tla/CacheLifecycle_resources_latedep.cfg:1-19](), [dagql/tla/README.md:31-41]()

**Sources:** [dagql/tla/CacheLifecycle_resources.cfg:1-8](), [dagql/tla/CacheLifecycle_resources_restart.cfg:1-24](), [dagql/tla/CacheLifecycle_resources_latedep.cfg:1-19](), [dagql/tla/README.md:31-41]()

## Snapshot transfer model

`SnapshotChain.tla` specifies immutable snapshot transfer below DagQL; its header distinguishes that scope from result identity or policy. It models two importers walking a prefix and suffix, with snapshot IDs allocated in creation order. [dagql/tla/SnapshotChain.tla:1-5]()

The model separates lookup, resource attachment, and presence validation. Its comments state that resource attachment does not itself check target presence, that metadata writes serialize with garbage collection, and that attaching a resource before validation can keep a surviving target alive. It models temporary pins through return and owner adoption, including snapshot ancestry and recorded content. [dagql/tla/SnapshotChain.tla:6-14]()

The header maps model phases to Go entities: `ImportChain` and `ImportImage` own a private resource pin; `importLayer` holds `importLayerLocker` through lookup, apply, and commit; `AttachLease` is split around resource writes and final snapshot stats; and export actions correspond to `ExportChain`, `ensureExportBlob`, `recordSnapshotContent`, and `registerExportLayer`. [dagql/tla/SnapshotChain.tla:27-36]()

**Diagram: Snapshot transfer concepts mapped to model and Go entities**

```mermaid
flowchart LR
    NL_IMPORT["Import snapshot chain"]
    NL_LOOKUP["Reuse lookup"]
    NL_PIN["Pin snapshot ancestry and content"]
    NL_VALIDATE["Validate target presence"]
    NL_EXPORT["Export snapshot chain"]

    MODEL["SnapshotChain.tla"]
    IMPORT["ImportChain / ImportImage"]
    LAYER["importLayer"]
    LOCK["importLayerLocker"]
    ATTACH["AttachLease"]
    APPLY["Applier.Apply"]
    EXPORT["ExportChain"]
    BLOB["ensureExportBlob"]
    RECORD["recordSnapshotContent"]
    REGISTER["registerExportLayer"]

    NL_IMPORT --> MODEL
    NL_LOOKUP --> MODEL
    NL_PIN --> MODEL
    NL_VALIDATE --> MODEL
    NL_EXPORT --> MODEL

    MODEL --> IMPORT
    MODEL --> LAYER
    LAYER --> LOCK
    LAYER --> APPLY
    MODEL --> ATTACH
    NL_EXPORT --> EXPORT
    EXPORT --> BLOB
    EXPORT --> RECORD
    EXPORT --> REGISTER
```

The model header provides the Go-to-model mapping for these import, locking, attachment, apply, and export entities. [dagql/tla/SnapshotChain.tla:27-36]()

**Sources:** [dagql/tla/SnapshotChain.tla:27-36]()

## `tla-check` development module

The module pins TLC to release `v1.7.4`, records the expected SHA-256 for the jar, and selects `eclipse-temurin:21-jre` as its Java base image. The source comments say this is intended to keep local and CI invocations identical, while the model README clarifies that the module itself is dev-environment scoped and deliberately does not run in CI. [.dagger/modules/tla-check/main.go:19-25](), [dagql/tla/README.md:46-48]()

The module’s `expectedOutcome` map assigns each configuration an expected result: an empty string means the run must complete without an error; a named invariant or action property means that property is expected to fail; and `temporalOutcome` represents an expected temporal-property violation. The map includes green regression configurations and a deliberate `orphaned_lease` mutation expected to violate `SharedLeaseReleasedWhenRetired`. [.dagger/modules/tla-check/main.go:27-36](), [.dagger/modules/tla-check/main.go:63-68]()

The README documents three entry points: `tla-check:quick` for a fast subset, `tla-check some` for selected configurations, and `tla-check one` for one configuration with raw TLC output. It identifies `tla-check:cache-lifecycle` as the full suite and says it is required before pushing changes under `dagql/tla`. [dagql/tla/README.md:46-65]()

**Sources:** [.dagger/modules/tla-check/main.go:19-36](), [.dagger/modules/tla-check/main.go:63-68](), [dagql/tla/README.md:46-65]()

### Execution and outcome flow

**Diagram: From Dagger check invocation to configuration outcome**

```mermaid
flowchart LR
    DEV["dagger --env dev check tla-check:quick"]
    MODULE[".dagger/modules/tla-check"]
    FUNC["CacheLifecycle"]
    EXPECTED["expectedOutcome"]
    TLC["Pinned TLC 1.7.4"]
    RESULT["Pass or expected violation"]

    DEV --> MODULE
    MODULE --> FUNC
    FUNC --> EXPECTED
    FUNC --> TLC
    TLC --> RESULT
    EXPECTED --> RESULT
```

The README documents the dev-environment check command and says runs compare each configuration’s outcome against `expectedOutcome` in `main.go`. The module pins TLC 1.7.4; the generated dispatcher exposes `CacheLifecycle` as a function on `TlaCheck`. [dagql/tla/README.md:46-64](), [dagql/tla/README.md:79-84](), [.dagger/modules/tla-check/main.go:19-25](), [.dagger/modules/tla-check/main.go:200-212]()

**Sources:** [dagql/tla/README.md:46-64](), [dagql/tla/README.md:79-84](), [.dagger/modules/tla-check/main.go:19-25](), [.dagger/modules/tla-check/main.go:200-212]()

### Configuration maintenance

The README says every configuration must be represented in `expectedOutcome`, and inexpensive configurations should also be added to `quickConfigs`. It describes scenario-scoping constants as a way to bound explored external events while preserving the rule that configurations select scenarios rather than implementations. [dagql/tla/README.md:67-84]()

The README also reports that the full suite can be expensive: it says the run takes well over an hour with four TLC JVMs and lists several configurations with tens of millions of distinct states. Its instructions distinguish that full suite from the faster iteration subset. [dagql/tla/README.md:59-65]()

**Sources:** [dagql/tla/README.md:67-84](), [dagql/tla/README.md:59-65]()

## Client lifecycle model coverage

The generated `tla-check` dispatcher contains a `ClientLifecycle` case on `TlaCheck`, alongside `CacheLifecycle`. The supplied file contents do not show that case’s implementation, its TLA+ specification, or its configuration files, so this page does not infer its lifecycle properties or invariants. [.dagger/modules/tla-check/main.go:200-218]()

**Sources:** [.dagger/modules/tla-check/main.go:200-218]()

---

