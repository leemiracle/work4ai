<!-- source: DeepWiki mcp.deepwiki.com · repo The-Vibe-Company/quivr · page 5 Persistence Layer · fetched 2026-11-19 -->

# Persistence Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agents/migrations.md](docs/agents/migrations.md)
- [internal/adapters/postgres/catalog_access_test.go](internal/adapters/postgres/catalog_access_test.go)
- [internal/adapters/postgres/catalog_order_test.go](internal/adapters/postgres/catalog_order_test.go)
- [internal/adapters/postgres/compact_coverage.go](internal/adapters/postgres/compact_coverage.go)
- [internal/adapters/postgres/compact_relations.go](internal/adapters/postgres/compact_relations.go)
- [internal/adapters/postgres/compact_relations_test.go](internal/adapters/postgres/compact_relations_test.go)
- [internal/adapters/postgres/content.go](internal/adapters/postgres/content.go)
- [internal/adapters/postgres/dispatch_test.go](internal/adapters/postgres/dispatch_test.go)
- [internal/adapters/postgres/embeddings.go](internal/adapters/postgres/embeddings.go)
- [internal/adapters/postgres/ingestion_evaluation.go](internal/adapters/postgres/ingestion_evaluation.go)
- [internal/adapters/postgres/ingestion_pipeline.go](internal/adapters/postgres/ingestion_pipeline.go)
- [internal/adapters/postgres/ingestion_promotion.go](internal/adapters/postgres/ingestion_promotion.go)
- [internal/adapters/postgres/ingestion_promotion_test.go](internal/adapters/postgres/ingestion_promotion_test.go)
- [internal/adapters/postgres/preview.go](internal/adapters/postgres/preview.go)
- [internal/adapters/postgres/preview_test.go](internal/adapters/postgres/preview_test.go)
- [internal/adapters/postgres/queue_churn_test.go](internal/adapters/postgres/queue_churn_test.go)
- [internal/adapters/postgres/queue_observations.go](internal/adapters/postgres/queue_observations.go)
- [internal/adapters/postgres/records.go](internal/adapters/postgres/records.go)
- [internal/adapters/postgres/searchable.go](internal/adapters/postgres/searchable.go)
- [internal/adapters/postgres/serving_projection.go](internal/adapters/postgres/serving_projection.go)
- [internal/content/searchable.go](internal/content/searchable.go)
- [internal/content/searchable_test.go](internal/content/searchable_test.go)
- [migrations/20261008T0750Z_hot_small_tables.sql](migrations/20261008T0750Z_hot_small_tables.sql)
- [migrations/20261009T0815Z_control_table_statistics.sql](migrations/20261009T0815Z_control_table_statistics.sql)
- [scripts/migration_policy.py](scripts/migration_policy.py)
- [scripts/test_migration_policy.py](scripts/test_migration_policy.py)

</details>



The persistence layer of Quivr is driven by the PostgreSQL adapter package (`internal/adapters/postgres/`), housing nearly two hundred files that manage transactional state, content storage, projection generations, journaling, work queues, and schema migrations. 

The architecture coordinates multiple dedicated stores (`ProjectionStore`, `EmbeddingStore`, `MaterializationStore`, `ServingProjectionStore`, and `IngestionEvaluationStore`) under strict locking disciplines and advisory transaction latches to maintain high concurrency without sacrificing data consistency.

For detailed technical dives into specific persistence subsystems, refer to the child pages:
- [Stores and Transaction Discipline](#5.1) — ProjectionStore, EmbeddingStore, MaterializationStore, ServingProjectionStore, IngestionEvaluationStore; advisory locks, journal fences, generations and routing.
- [Queues and Work Scheduling](#5.2) — queues.go, queue snapshots and freshness, claim/dispatch/timeout accounting, operation counts, parallel queue behaviour, autoscaler signals.
- [Migrations and Schema Maintenance](#5.3) — migrations/ directory conventions, migration policy script, quivr migrate, indexes.go, compaction/purge/prune jobs, upgrade constraints between alpha releases.

---

### Store Architecture and Transaction Control

The persistence layer separates responsibilities across explicit store structs. `ProjectionStore` manages logical generation layouts and route cutovers via `BootstrapGeneration` and `AlignDefaultGeneration` [internal/adapters/postgres/searchable.go:21-68] under the `projectionRoutingLock` advisory fence [internal/adapters/postgres/ingestion_promotion.go:17-23]. `MaterializationStore` records receipt work, batches, and journal sequences [internal/adapters/postgres/content.go:15-32]. `EmbeddingStore` oversees enrichment progress, state tracking, and reconciliation [internal/adapters/postgres/embeddings.go:19-86].

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        NS1["Projection Generations & Route Alignment"]
        NS2["Journal Writing & Event Append"]
        NS3["Embedding Enrichment & Vector Coverage"]
    end

    subgraph CodeSpace["Code Entity Space"]
        CS1["ProjectionStore.AlignDefaultGeneration internal/adapters/postgres/searchable.go:68"]
        CS2["MaterializationStore.Work internal/adapters/postgres/content.go:16"]
        CS3["EmbeddingStore.EnrichmentProgress internal/adapters/postgres/embeddings.go:19"]
        CS4["lockJournal internal/adapters/postgres/content.go:18"]
    end

    NS1 --> CS1
    NS2 --> CS4
    NS2 --> CS2
    NS3 --> CS3
```
*Figure 5.1: Mapping conceptual persistence operations to PostgreSQL adapter functions.*

Sources: `internal/adapters/postgres/searchable.go:21-68`, `internal/adapters/postgres/embeddings.go:19-86`, `internal/adapters/postgres/content.go:15-32`.

---

### Locking Disciplines and Journal Fences

Writers interact with organization journals using precise locking orders to prevent deadlocks and ensure transactional isolation. The function `lockJournal` acquires shared routing locks and journal mode latches [internal/adapters/postgres/content.go:18-23], while `readJournal` coordinates batching of fence checks and snapshot reads [internal/adapters/postgres/content.go:37-57]. Events are sequentially appended using `appendEventAt` [internal/adapters/postgres/content.go:98-120], integrating queue observations cleanly into transaction commit boundaries.

```mermaid
graph TD
    A[Client Transaction Request] --> B[lockJournal internal/adapters/postgres/content.go:18]
    B --> C[journalBatch internal/adapters/postgres/content.go:25]
    C --> D[readJournal internal/adapters/postgres/content.go:37]
    D --> E[appendEventAt internal/adapters/postgres/content.go:98]
    E --> F[Commit Transaction]
```
*Figure 5.2: Sequence of journal locking and event appending inside write transactions.*

Sources: `internal/adapters/postgres/content.go:18-120`.

---

### Subsystem Overviews and Child Links

#### 5.1 Stores and Transaction Discipline
For details, see [Stores and Transaction Discipline](#5.1). This subsystem covers `ProjectionStore`, `EmbeddingStore`, `MaterializationStore`, `ServingProjectionStore`, and `IngestionEvaluationStore`. It details how advisory locks (`projectionRoutingLock`), journal fences, and generation routing govern atomic state transitions and route cutovers.

Sources: `internal/adapters/postgres/searchable.go:21-120`, `internal/adapters/postgres/embeddings.go:19-145`, `internal/adapters/postgres/content.go:15-57`.

#### 5.2 Queues and Work Scheduling
For details, see [Queues and Work Scheduling](#5.2). This component handles queue snapshots, freshness, claim/dispatch/timeout accounting, operation counts, and parallel queue behaviors that feed into autoscaler signals.

Sources: `internal/adapters/postgres/queue_observations.go:1-114`, `internal/adapters/postgres/dispatch_test.go:22-71`.

#### 5.3 Migrations and Schema Maintenance
For details, see [Migrations and Schema Maintenance](#5.3). This area governs convention scripts in `migrations/`, migration policies, schema upgrades via `quivr migrate`, index maintenance (`indexes.go`), and background compaction/purge/prune tasks.

Sources: `migrations/20261009T0815Z_control_table_statistics.sql:1-1`, `migrations/20261008T0750Z_hot_small_tables.sql:1-1`.

---

