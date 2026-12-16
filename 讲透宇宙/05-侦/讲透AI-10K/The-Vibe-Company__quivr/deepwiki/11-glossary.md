<!-- source: DeepWiki mcp.deepwiki.com · repo The-Vibe-Company/quivr · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contracts/plugins/v0/README.md](contracts/plugins/v0/README.md)
- [contracts/plugins/v0/fixtures/index.json](contracts/plugins/v0/fixtures/index.json)
- [docs-site/concepts.mdx](docs-site/concepts.mdx)
- [docs-site/glossary.mdx](docs-site/glossary.mdx)
- [docs-site/guides/add-content.mdx](docs-site/guides/add-content.mdx)
- [docs-site/guides/follow-changes.mdx](docs-site/guides/follow-changes.mdx)
- [docs-site/how-quivr-works.mdx](docs-site/how-quivr-works.mdx)
- [docs-site/reference/plugin-protocol.mdx](docs-site/reference/plugin-protocol.mdx)
- [docs-site/run-quivr/overview.mdx](docs-site/run-quivr/overview.mdx)
- [docs-site/run-quivr/receive-pushes.mdx](docs-site/run-quivr/receive-pushes.mdx)
- [internal/adapters/postgres/activation_order_test.go](internal/adapters/postgres/activation_order_test.go)
- [internal/adapters/postgres/content.go](internal/adapters/postgres/content.go)
- [internal/adapters/postgres/embeddings.go](internal/adapters/postgres/embeddings.go)
- [internal/adapters/postgres/ingestion_evaluation.go](internal/adapters/postgres/ingestion_evaluation.go)
- [internal/adapters/postgres/ingestion_pipeline.go](internal/adapters/postgres/ingestion_pipeline.go)
- [internal/adapters/postgres/ingestion_promotion.go](internal/adapters/postgres/ingestion_promotion.go)
- [internal/adapters/postgres/ingestion_promotion_test.go](internal/adapters/postgres/ingestion_promotion_test.go)
- [internal/adapters/postgres/operation_control_test.go](internal/adapters/postgres/operation_control_test.go)
- [internal/adapters/postgres/operations.go](internal/adapters/postgres/operations.go)
- [internal/adapters/postgres/queue_observations.go](internal/adapters/postgres/queue_observations.go)
- [internal/adapters/postgres/rebuild.go](internal/adapters/postgres/rebuild.go)
- [internal/adapters/postgres/rebuild_test.go](internal/adapters/postgres/rebuild_test.go)
- [internal/adapters/postgres/rebuild_validation.go](internal/adapters/postgres/rebuild_validation.go)
- [internal/adapters/postgres/routing_settings.go](internal/adapters/postgres/routing_settings.go)
- [internal/adapters/postgres/searchable.go](internal/adapters/postgres/searchable.go)
- [internal/adapters/postgres/serving_projection.go](internal/adapters/postgres/serving_projection.go)
- [internal/content/searchable.go](internal/content/searchable.go)
- [internal/content/searchable_test.go](internal/content/searchable_test.go)
- [internal/plugins/features.go](internal/plugins/features.go)
- [internal/plugins/features_test.go](internal/plugins/features_test.go)
- [internal/retrieval/rebuild.go](internal/retrieval/rebuild.go)
- [internal/retrieval/rebuild_test.go](internal/retrieval/rebuild_test.go)
- [migrations/20261012T1505Z_rebuild_validation.sql](migrations/20261012T1505Z_rebuild_validation.sql)
- [sdks/go/README.md](sdks/go/README.md)
- [sdks/go/quivrplugin/api.gen.go](sdks/go/quivrplugin/api.gen.go)
- [sdks/python/README.md](sdks/python/README.md)
- [sdks/python/src/quivr_plugin/api_versions.py](sdks/python/src/quivr_plugin/api_versions.py)
- [sdks/python/src/quivr_plugin/models.py](sdks/python/src/quivr_plugin/models.py)

</details>



## Purpose and Scope

This page provides comprehensive technical definitions for core Quivr 2 engine terms, architectural abstractions, data structures, and supporting infrastructure components. Each entry includes implementation context and direct code pointers to navigate the Go codebase (`https://github.com/The-Vibe-Company/quivr`) efficiently.

---

## Term Definitions and Code Pointers

### Corpus
- **Definition**: A logical collection or namespace containing records, versions, projections, and change feeds. Corresponds to user-facing isolation units for documents and alerts.
- **Code Pointer**: `internal/corpus/` [internal/adapters/postgres/searchable.go:122-126]()

### Record
- **Definition**: A distinct logical document entity within a Corpus. Records maintain pointers to their current and desired versions, tracking identity across updates.
- **Code Pointer**: `internal/content/` [internal/adapters/postgres/content.go:167-170]()

### Version
- **Definition**: An immutable snapshot of a Record's content, metadata, and ingestion output. Versions never change once committed; updates produce new version identifiers.
- **Code Pointer**: `internal/content/` [internal/adapters/postgres/embeddings.go:16-18]()

### Blob
- **Definition**: Raw binary payload content (e.g., PDFs, source files) stored via object storage adapters (S3 or SeaweedFS) and referenced by records/versions.
- **Code Pointer**: `deploy/railway/` [internal/adapters/postgres/content.go:1-15]()

### Generation
- **Definition**: A logical schema and vector space configuration grouping used to route corpus projections and govern search execution compatibility.
- **Code Pointer**: `internal/content/` [internal/adapters/postgres/searchable.go:16-42]()

### Segmentation
- **Definition**: The structural division of text content into ordered passages or chunks performed by ingestion plugins before vector embedding.
- **Code Pointer**: `internal/processing/` [internal/retrieval/rebuild.go:73-89]()

### Projection
- **Definition**: Derived search representations (inverted indices, lexical keywords, and vector embeddings) written to databases (PostgreSQL/Weaviate) for query execution.
- **Code Pointer**: `internal/retrieval/` [internal/adapters/postgres/rebuild.go:26-33]()

### Serving Projection
- **Definition**: A projection specifically materialized and queued for active serving routing under an accepted plugin plan and model selection.
- **Code Pointer**: `internal/adapters/postgres/serving_projection.go:75-139]()

### Enrichment
- **Definition**: The asynchronous background pipeline stage responsible for generating vector embeddings and resolving metadata for record versions.
- **Code Pointer**: `internal/adapters/postgres/embeddings.go:19-46]()

### Hydration
- **Definition**: The phase of search execution where lightweight search candidate identifiers are expanded into full record metadata, snippets, and content objects.
- **Code Pointer**: `internal/transport/httpapi/` [internal/adapters/postgres/searchable.go:1-20]()

### Quarantine
- **Definition**: A durable holding area and state for versions encountering terminal ingestion, segmentation, or embedding errors, preventing infinite retry loops.
- **Code Pointer**: `internal/quarantine/` [internal/adapters/postgres/rebuild_test.go:145-156]()

### Change Journal
- **Definition**: An ordered, immutable append-only event log recording mutations (creations, updates, withdrawals) across collections for real-time change feeds and SSE streams.
- **Code Pointer**: `internal/adapters/postgres/content.go:72-92]()

### Cursor
- **Definition**: An opaque, durable string token marking a reader's exact position in a collection's change feed, supporting resumption and resync detection.
- **Code Pointer**: `docs-site/guides/follow-changes.mdx:13-165]()

### Pipeline Plan
- **Definition**: A registered configuration topology defining active plugin registrations, roles, ingestion recipes, and processing rules.
- **Code Pointer**: `internal/plugins/` [internal/adapters/postgres/serving_projection.go:18-27]()

### Retrieval Profile
- **Definition**: Search execution configurations (e.g., default vs. deep) governing vector search budgets, reranking, and plugin dependencies.
- **Code Pointer**: `internal/retrieval/` [internal/retrieval/rebuild.go:17-23]()

### Vector Space
- **Definition**: A defined vector dimension, metric (e.g., cosine), and index configuration associated with an embedding model or plugin owner.
- **Code Pointer**: `internal/adapters/postgres/searchable.go:83-89]()

### RQ-8 quantization
- **Definition**: Residual Quantization (8-bit) configuration applied to Weaviate vector indexes to reduce memory footprint while preserving vector search recall.
- **Code Pointer**: `deploy/infrastructure.json` [internal/adapters/weaviate/]()

### Rebuild / Route Cutover
- **Definition**: The process of re-indexing corpus versions against a new target generation and atomically switching routing pointers once coverage validation passes.
- **Code Pointer**: `internal/retrieval/rebuild.go:113-126]() [internal/adapters/postgres/rebuild.go:17-33]()

### Operation
- **Definition**: An asynchronous background task (such as a corpus rebuild or backfill) tracked durably in PostgreSQL with state machines (queued, running, completed, failed).
- **Code Pointer**: `internal/operations/` [internal/adapters/postgres/rebuild.go:36-38]()

### Facets
- **Definition**: Count aggregations returned over metadata attributes and keyword categories during search execution to support faceted filtering interfaces.
- **Code Pointer**: `internal/transport/httpapi/` [internal/adapters/postgres/searchable.go:1-15]()

### Connector
- **Definition**: A specialized plugin component responsible for external source acquisition, polling intervals, attachment handling, and push subscription ingestion.
- **Code Pointer**: `plugins/` [contracts/plugins/v0/README.md:19-22]()

### Sidecar
- **Definition**: A supporting container or supervision process deployed alongside the core engine (e.g., TEI embedding servers or storage proxies).
- **Code Pointer**: `deploy/railway/` [deploy/railway/core-entrypoint.py:1-50]()

### Plugin Manifest
- **Definition**: The `quivr-plugin.yaml` specification file declaring a plugin's identity, supported API versions, contribution capabilities, and settings schema.
- **Code Pointer**: `contracts/plugins/v0/` [contracts/plugins/v0/README.md:44-46]()

### Pin
- **Definition**: A locked configuration representation of a plugin registration, version, and enabled spaces used to anchor reproducible pipeline executions.
- **Code Pointer**: `internal/plugins/` [internal/adapters/postgres/serving_projection.go:98-104]()

### Devhost
- **Definition**: Local development harness component used to test, scaffold, and run external plugins against the Quivr engine.
- **Code Pointer**: `sdks/go/` [sdks/python/README.md:1-20]()

### Stack
- **Definition**: The local orchestration harness (`scripts/local.py`) used to spin up backing services, migrations, and engine binaries for testing and development.
- **Code Pointer**: `scripts/local.py` [internal/app/run.go:1-30]()

### TEI
- **Definition**: Text Embeddings Inference, an optimized serving backend utilized by hosted-embed plugins for fast embedding generation.
- **Code Pointer**: `deploy/railway/` [deploy/railway/Dockerfiles]()

### Idempotency Key
- **Definition**: A client-provided unique key included in mutation requests ensuring deterministic replay safety and preventing duplicate work injection.
- **Code Pointer**: `docs-site/guides/follow-changes.mdx:49-55]() [internal/adapters/postgres/rebuild_test.go:73-76]()

### Live vs Bulk Queues
- **Definition**: Work queue priority tiers (`live` for real-time ingestion/updates and `bulk` for large historical imports and backfills).
- **Code Pointer**: `internal/adapters/postgres/serving_projection.go:137-138]()

### Autoscaler Signal
- **Definition**: Metric indicators derived from queue backlogs, processing rates, and worker latency driving autoscaling decisions.
- **Code Pointer**: `deploy/infrastructure.json` [internal/adapters/postgres/queue_observations.go:63-70]()

### SBOM / Cosign / Grype
- **Definition**: Supply chain security toolchain components (Syft for Software Bill of Materials generation, Grype for vulnerability scanning, and Cosign for cryptographic container signing).
- **Code Pointer**: `internal/app/` [deploy/compose/]()

### Release Please
- **Definition**: Automation workflow and configuration managing semantic versioning updates, changelog maintenance, and signed GitHub releases.
- **Code Pointer**: `README.md` [README.md:1-118]()

---

## Conceptual Architecture Mappings

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["UserQueryOrPrompt"]
        NL2["CorpusAndRecordStream"]
        NL3["DocumentContentBlob"]
    end

    subgraph "CodeEntitySpace"
        CE1["httpapi.SearchHandler / retrieval.Rebuilder"]
        CE2["content.Record / content.Version"]
        CE3["MaterializationStore / S3Adapter"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3

    style NL1 fill:#f9f,stroke:#333,stroke-width:2px
    style NL2 fill:#f9f,stroke:#333,stroke-width:2px
    style NL3 fill:#f9f,stroke:#333,stroke-width:2px
    style CE1 fill:#bbf,stroke:#333,stroke-width:2px
    style CE2 fill:#bbf,stroke:#333,stroke-width:2px
    style CE3 fill:#bbf,stroke:#333,stroke-width:2px
```
*Sources: `internal/transport/httpapi/` [internal/adapters/postgres/searchable.go:1-20](), `internal/content/` [internal/adapters/postgres/content.go:167-170]()*

```mermaid
graph TD
    subgraph "PipelineConcepts"
        PC1["IngestionRecord"]
        PC2["SegmentationPassages"]
        PC3["VectorEnrichment"]
        PC4["ServingProjectionCutover"]
    end

    subgraph "EngineGoCode"
        GC1["MaterializationStore.Work"]
        GC2["processing.Segment"]
        GC3["EmbeddingStore.EnrichmentProgress"]
        GC4["Rebuilder.ActivateRebuild"]
    end

    PC1 --> GC1
    PC2 --> GC2
    PC3 --> GC3
    PC4 --> GC4

    style PC1 fill:#f9f,stroke:#333,stroke-width:2px
    style PC2 fill:#f9f,stroke:#333,stroke-width:2px
    style PC3 fill:#f9f,stroke:#333,stroke-width:2px
    style PC4 fill:#f9f,stroke:#333,stroke-width:2px
    style GC1 fill:#bbf,stroke:#333,stroke-width:2px
    style GC2 fill:#bbf,stroke:#333,stroke-width:2px
    style GC3 fill:#bbf,stroke:#333,stroke-width:2px
    style GC4 fill:#bbf,stroke:#333,stroke-width:2px
```
*Sources: `internal/adapters/postgres/content.go` [internal/adapters/postgres/content.go:167-170](), `internal/retrieval/rebuild.go` [internal/retrieval/rebuild.go:113-126]()*

---

## Summary Table of Key Quivr 2 Entities

| Term / Entity | Role / Domain | Code Location |
| :--- | :--- | :--- |
| `Corpus` | Document collection namespace | `internal/corpus/` [internal/adapters/postgres/searchable.go:122-126]() |
| `Record` / `Version` | Logical document and immutable snapshot | `internal/content/` [internal/adapters/postgres/content.go:167-170]() |
| `Generation` | Schema and index space mapping | `internal/content/` [internal/adapters/postgres/searchable.go:16-42]() |
| `Rebuilder` | Corpus projection reconstruction | `internal/retrieval/` [internal/retrieval/rebuild.go:113-126]() |
| `Change Journal` | Ordered mutation event log | `internal/adapters/postgres/` [internal/adapters/postgres/content.go:72-92]() |
| `Plugin Manifest` | Plugin capabilities and contract spec | `contracts/plugins/v0/` [contracts/plugins/v0/README.md:44-46]() |

*Sources: `internal/adapters/postgres/searchable.go` [internal/adapters/postgres/searchable.go:16-126](), `internal/retrieval/rebuild.go` [internal/retrieval/rebuild.go:113-126]()*, `contracts/plugins/v0/README.md` [contracts/plugins/v0/README.md:44-46]()