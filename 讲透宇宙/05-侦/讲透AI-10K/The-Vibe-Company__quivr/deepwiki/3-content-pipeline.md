<!-- source: DeepWiki mcp.deepwiki.com · repo The-Vibe-Company/quivr · page 3 Content Pipeline · fetched 2026-11-19 -->

# Content Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/quivr-v2-flow-animated.svg](docs/assets/quivr-v2-flow-animated.svg)
- [docs/assets/quivr-v2-plugins-animated.svg](docs/assets/quivr-v2-plugins-animated.svg)
- [internal/adapters/postgres/content_test.go](internal/adapters/postgres/content_test.go)
- [internal/adapters/postgres/embeddings_test.go](internal/adapters/postgres/embeddings_test.go)
- [internal/connectors/push_test.go](internal/connectors/push_test.go)
- [internal/content/content.go](internal/content/content.go)
- [internal/content/content_test.go](internal/content/content_test.go)
- [internal/content/embeddings.go](internal/content/embeddings.go)
- [internal/operations/operations.go](internal/operations/operations.go)
- [internal/operations/operations_test.go](internal/operations/operations_test.go)
- [internal/processing/enrichment.go](internal/processing/enrichment.go)
- [internal/processing/enrichment_test.go](internal/processing/enrichment_test.go)
- [internal/processing/fill_test.go](internal/processing/fill_test.go)
- [internal/processing/plugin.go](internal/processing/plugin.go)
- [internal/processing/processing.go](internal/processing/processing.go)
- [internal/retrieval/retrieval.go](internal/retrieval/retrieval.go)
- [internal/transport/httpapi/batch_test.go](internal/transport/httpapi/batch_test.go)
- [internal/transport/httpapi/catalog.go](internal/transport/httpapi/catalog.go)
- [internal/transport/httpapi/catalog_test.go](internal/transport/httpapi/catalog_test.go)
- [internal/transport/httpapi/content.go](internal/transport/httpapi/content.go)
- [internal/transport/httpapi/content_mapping.go](internal/transport/httpapi/content_mapping.go)
- [internal/transport/httpapi/matches.go](internal/transport/httpapi/matches.go)
- [internal/transport/httpapi/matches_test.go](internal/transport/httpapi/matches_test.go)
- [internal/transport/httpapi/operations.go](internal/transport/httpapi/operations.go)
- [internal/transport/httpapi/operations_test.go](internal/transport/httpapi/operations_test.go)
- [internal/transport/httpapi/search.go](internal/transport/httpapi/search.go)
- [internal/transport/httpapi/uploads_test.go](internal/transport/httpapi/uploads_test.go)
- [internal/transport/httpapi/webhooks_test.go](internal/transport/httpapi/webhooks_test.go)
- [scripts/operation_control.py](scripts/operation_control.py)
- [tests/acceptance/ingestion_test.go](tests/acceptance/ingestion_test.go)

</details>



## Purpose and Scope

The Content Pipeline subsystem within Quivr 2 provides the core Go architecture for continuous content ingestion, normalization, segmentation, embedding generation, projection routing, and serving [internal/content/content.go:1-2]() [internal/processing/processing.go:1-3]() [internal/retrieval/retrieval.go:1-2](). The engine decouples durable acceptance from derived enrichment, ensuring immutable version publication and idempotent state transitions across distributed workers.

This page serves as a high-level parent overview of the ingest→normalize→segment→embed→project→serve lifecycle and generation routing. For detailed technical specifications, consult the child pages:
- For record version commitments, blob S3 adapters, normalization, and idempotency, see [Ingestion and Normalization](#3.1).
- For internal processing enrichment, embedding stores, derivation identity, and TEI paths, see [Segmentation, Embeddings and Enrichment](#3.2).
- For connector services, acquisition loops, archive imports, and push sources, see [Connectors](#3.3).
- For keyword and described alerts, matching engines, and delivery stores, see [Alerts and Monitoring Engine](#3.4).

```mermaid
graph TD
    subgraph Natural_Language_Space
        A["Raw Document / Payload"]
    end
    subgraph Code_Entity_Space
        B["content.Service.Accept"] --> C["content.BlobSource"]
        C --> D["processing.Service.Enrich"]
        D --> E["processing.PluginDeriver.SegmentAndEmbed"]
        E --> F["retrieval.Projection.Publish"]
    end
    A --> B
```
Sources: [internal/content/content.go:42-132](), [internal/processing/processing.go:26-45](), [internal/retrieval/retrieval.go:157-163]()

## Pipeline Architecture and Flow

The content pipeline operates as a sequence of discrete transformation phases managed under strict engine ownership:
1. **Ingestion**: Raw commands or blobs are accepted via `content.Service.Accept`, validating idempotency keys and generating immutable receipts [internal/content/content.go:42-132]().
2. **Normalization**: Blob references are verified against object storage adapters and mapped to canonical text structures [internal/content/content.go:48-60]().
3. **Segmentation**: Text parts are sliced into discrete segments via pinned ingestion plugins [internal/processing/plugin.go:16-23]().
4. **Embeddings & Enrichment**: Vectors are derived per space using registered models (e.g., TEI or hosted embedders) and stored durably [internal/processing/enrichment.go:13-15](), [internal/content/embeddings.go:89-109]().
5. **Projection & Serving**: Segments and embeddings are published into vector store projections (`retrieval.Projection`) mapped by generations and routing policies [internal/retrieval/retrieval.go:157-163]().

```mermaid
graph TD
    subgraph Natural_Language_Space
        A["Corpus Generation & Routing Context"]
    end
    subgraph Code_Entity_Space
        B["content.Generation"] --> C["content.GenerationRouter"]
        C --> D["processing.Service.route"]
        D --> E["retrieval.Routing"]
    end
    A --> B
```
Sources: [internal/content/embeddings.go:15-47](), [internal/processing/processing.go:47-50](), [internal/retrieval/retrieval.go:153-156]()

## Summary of Child Pages

| Child Page | Topics Covered | Key Classes / Files |
| :--- | :--- | :--- |
| **[Ingestion and Normalization](#3.1)** | Record and version commits, blob S3 adapters, normalization rules, idempotency keys, and quarantine handling. | `content.Service`, `content.Command`, `content.Receipt` [internal/content/content.go]() |
| **[Segmentation, Embeddings and Enrichment](#3.2)** | Enrichment workers, embedding repositories, derivation identity, packed files, compaction, and TEI integrations. | `processing.Service`, `content.EmbeddingRepository`, `PluginDeriver` [internal/processing/processing.go](), [internal/content/embeddings.go]() |
| **[Connectors](#3.3)** | Connector service implementations, polling acquisition loops, archive imports with backpressure, and RSS/X/M365 plugins. | `connectors` package |
| **[Alerts and Monitoring Engine](#3.4)** | Keyword and rule matching engines, batch processing, match committers, and delivery evaluation stores. | Alerts engine components |

Sources: [internal/content/content.go:1-176](), [internal/processing/processing.go:1-46](), [internal/content/embeddings.go:1-124](), [internal/retrieval/retrieval.go:1-177]()

---

