<!-- source: DeepWiki mcp.deepwiki.com · repo semantica-agi/semantica · extra page Grounded Context & Truth Maintenance · fetched 2026-11-19 -->

# Grounded Context & Truth Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [semantica/context/grounded_context_types.py](semantica/context/grounded_context_types.py)
- [semantica/context/truth_maintenance_filter.py](semantica/context/truth_maintenance_filter.py)
- [semantica/context/truth_snapshot_provider.py](semantica/context/truth_snapshot_provider.py)
- [tests/context/grounded_helpers.py](tests/context/grounded_helpers.py)
- [tests/context/test_context_artifact_index.py](tests/context/test_context_artifact_index.py)
- [tests/context/test_context_artifact_index_differential.py](tests/context/test_context_artifact_index_differential.py)
- [tests/context/test_grounded_context_assembler.py](tests/context/test_grounded_context_assembler.py)
- [tests/context/test_grounded_context_temporal.py](tests/context/test_grounded_context_temporal.py)
- [tests/context/test_truth_snapshot_provider.py](tests/context/test_truth_snapshot_provider.py)

</details>



## Purpose and Scope

This page documents the grounded context assembly and truth-maintenance machinery in `semantica.context`. This subsystem guarantees that text chunks, summaries, and citations retrieved during vector search or graph expansion are strictly verified against authoritative truth maintenance sessions or bi-temporal adapters before being compiled into agent context. 

The primary components covered are immutable value types (`grounded_context_types.py`), snapshot providers (`truth_snapshot_provider.py`), context filters (`truth_maintenance_filter.py`), artifact registries (`context_artifact_index.py`), and the orchestrating assembler (`grounded_context.py`), along with their temporal and differential test suites.

---

## Architecture & Component Topology

The truth maintenance and grounded context stack sits between raw vector stores / retrieval engines and the downstream LLM reasoning stack. It ensures semantic consistency by binding every retrieved artifact to explicit foundational facts and support identifiers.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language & Retrieval Space"]
        Q["User Query"] --> VS["Vector Store / Semantic Search"]
        VS --> RC["Retrieved Context Candidates"]
    end

    subgraph CodeEntitySpace ["Semantica Code Entity Space"]
        TMS["TruthMaintenanceSession / TemporalAdapter"] --> TSP["TruthSnapshotProvider"]
        TSP --> CRV["ContextReadView (SnapshotStamp)"]
        
        RC --> TMCF["TruthMaintenanceContextFilter"]
        CRV --> TMCF
        
        TMCF --> CAI["ContextArtifactIndex"]
        CAI --> GCA["GroundedContextAssembler"]
        
        GCA --> GB["ContextBlock / ContextCitation"]
    end

    RC --> TMCF
    TMCF --> GCA

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [semantica/context/grounded_context_types.py:1-187](), [semantica/context/truth_maintenance_filter.py:31-165](), [semantica/context/truth_snapshot_provider.py:27-167]()*

---

## Immutable Value Types (`grounded_context_types.py`)

The grounded context stack relies on frozen, self-validating value types to prevent mutable metadata smuggling across context boundaries.

### Key Classes

- **`SnapshotStamp`**: Identifies one consistent read of a truth maintenance source. Tracks `namespace`, `source_kind` (`"session"` or `"temporal"`), `version`, `graph_revision`, `valid_at`, `known_at`, and `provider_id` [semantica/context/grounded_context_types.py:141-168]().
- **`ContextReadView`**: Groups a `SnapshotStamp`, a freshness `read_kind` (`"live"` or `"historical"`), a set of `facts`, and a tuple of `active_supports` [semantica/context/grounded_context_types.py:170-187]().
- **`GroundedArtifact`**: Represents a registered piece of content (summary or citation) tied to explicit `dependencies` (`required_facts`, `required_support_ids`) and a validity policy (`"snapshot"` or `"dependencies"`).
- **`ArtifactInvalidationReport`**: Summarizes changes during registry reconciliation, exposing `invalidated_ids`, `reactivated_ids`, and structured `exclusions`.

Validation helpers (`_word`, `_choice`, `_moment`, `_fact_set`) enforce strict non-empty constraints, timezone-awareness in UTC, and uniqueness of member entries [semantica/context/grounded_context_types.py:55-138]().

*Sources: [semantica/context/grounded_context_types.py:1-390]*

---

## Truth Snapshot Provisioning (`truth_snapshot_provider.py`)

The `TruthSnapshotProvider` class wraps a `TruthMaintenanceSession` or a `TemporalTruthMaintenanceAdapter` to produce immutable `ContextReadView` instances without re-deriving facts unnecessarily [semantica/context/truth_snapshot_provider.py:27-54]().

```mermaid
graph TD
    subgraph CodeEntitySpace ["Snapshot Provisioning Flow"]
        SRC["TruthMaintenanceSession / TemporalAdapter"] -->|Wraps| TSP["TruthSnapshotProvider"]
        TSP -->|"capture(valid_at, known_at)"| CC{Source Kind?}
        CC -->|Session| CS["_capture_session()"]
        CC -->|Temporal & None| TL["_source.snapshot() (Live)"]
        CC -->|Temporal & Coordinates| TH["_source.query_at() (Historical)"]
        CS --> CRV["ContextReadView"]
        TL --> CRV
        TH --> CRV
        
        CRV --> AC["assert_current(view)"]
        AC -->|Version / Revision Mismatch| PE["ProcessingError (Stale)"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [semantica/context/truth_snapshot_provider.py:27-151]()*

### Key Methods

- `capture(*, valid_at, known_at)`: Captures a read view. Session sources accept no coordinates; temporal sources require either both coordinates (historical recomputation) or neither (live view) [semantica/context/truth_snapshot_provider.py:71-98]().
- `assert_current(view)`: Validates that a previously captured view is not stale by checking current session versions or graph revisions against active state [semantica/context/truth_snapshot_provider.py:99-151]().

*Sources: [semantica/context/truth_snapshot_provider.py:1-182]*

---

## Truth Maintenance Filtering (`truth_maintenance_filter.py`)

`TruthMaintenanceContextFilter` binds retrieval candidates to an active session snapshot, filtering out unsupported assertions prior to ranking [semantica/context/truth_maintenance_filter.py:31-63]().

### Core Operations

- **`filter_contexts(candidates, *, snapshot)`**: Iterates through retrieved context candidates, ensuring that root metadata and graph attachments (entities and relationships) declare valid namespaces matching the session and contain facts/supports fully present in `snapshot.facts` and active support IDs [semantica/context/truth_maintenance_filter.py:75-112](). Passing candidates are returned as deep copies annotated with validation metadata [semantica/context/truth_maintenance_filter.py:106-111]().
- **`assert_current(snapshot)`**: Closes race windows by raising `ProcessingError` if the underlying session version has advanced past the snapshot version during retrieval [semantica/context/truth_maintenance_filter.py:114-128]().

*Sources: [semantica/context/truth_maintenance_filter.py:1-166]*

---

## Context Artifact Index & Invalidation (`context_artifact_index.py`)

The `ContextArtifactIndex` manages the registration of immutable grounded artifacts (summaries and citations) and reconciles their validity against updated truth snapshots.

- **Registration**: Enforces strict constraints — citations must use the dependencies policy and reference support IDs without citing other artifacts; summaries may only cite known citations. Duplicate registration is idempotent, but content or policy modifications on existing IDs raise `ValidationError` [tests/context/test_context_artifact_index.py:91-108]().
- **Reconciliation (`reconcile(view)`)**: Evaluates registered artifacts against new truth snapshots. If required facts or supports are retracted, artifacts are invalidated (and dependent summaries marked as having an `invalid_citation`), generating an `ArtifactInvalidationReport` [tests/context/test_context_artifact_index.py:31-60](). Artifacts can also reactivate if their supporting facts return [tests/context/test_context_artifact_index.py:75-89]().

*Sources: [tests/context/test_context_artifact_index.py:1-356]*

---

## Temporal & Differential Testing Patterns

The reliability of the grounded context stack is verified through specialized test suites:

1. **Differential Testing (`test_context_artifact_index_differential.py`)**: Runs randomized timelines of support mutations against an incremental index reconciler and compares output reports against an independent full-recompute oracle that evaluates all immutable records from scratch [tests/context/test_context_artifact_index_differential.py:1-48]().
2. **Temporal End-to-End Tests (`test_grounded_context_temporal.py`)**: Simulates late schema corrections and corrections in bi-temporal graphs (`TemporalTruthMaintenanceAdapter`), confirming that current assembly empties out when evidence is superseded, while historical coordinate queries successfully reproduce past valid answers [tests/context/test_grounded_context_temporal.py:1-212]().

*Sources: [tests/context/test_context_artifact_index_differential.py:1-292](), [tests/context/test_grounded_context_temporal.py:1-436]()*

---

