<!-- source: DeepWiki mcp.deepwiki.com · repo vectordotdev/vector · page 6 Sinks · fetched 2026-11-19 -->

# Sinks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/prometheus_kubernetes_sd.feature.md](changelog.d/prometheus_kubernetes_sd.feature.md)
- [lib/vector-config-macros/src/configurable.rs](lib/vector-config-macros/src/configurable.rs)
- [lib/vector-config/src/configurable.rs](lib/vector-config/src/configurable.rs)
- [lib/vector-config/src/external/indexmap.rs](lib/vector-config/src/external/indexmap.rs)
- [lib/vector-config/src/lib.rs](lib/vector-config/src/lib.rs)
- [lib/vector-config/src/metadata.rs](lib/vector-config/src/metadata.rs)
- [lib/vector-config/src/stdlib.rs](lib/vector-config/src/stdlib.rs)
- [lib/vector-config/tests/integration/smoke.rs](lib/vector-config/tests/integration/smoke.rs)
- [src/sinks/util/buffer/compression.rs](src/sinks/util/buffer/compression.rs)
- [src/sinks/util/service.rs](src/sinks/util/service.rs)
- [src/sinks/util/service/concurrency.rs](src/sinks/util/service/concurrency.rs)
- [src/sources/prometheus/kubernetes_service_discovery.rs](src/sources/prometheus/kubernetes_service_discovery.rs)
- [src/sources/prometheus/mod.rs](src/sources/prometheus/mod.rs)

</details>



## Purpose and scope

Sinks are Vector’s output components: they route processed data to external destinations. This page gives a high-level map of sink categories and shared output concerns; it links to child pages for implementation and destination-specific details. The sink utility code includes shared request-service abstractions and compression configuration. [src/sinks/util/service.rs:17-43](), [src/sinks/util/buffer/compression.rs:18-44]()

Sources: [src/sinks/util/service.rs:17-43](), [src/sinks/util/buffer/compression.rs:18-44]()

## Sink categories

The sinks covered by this section fall into three broad groups: observability platforms, storage backends, and streaming or messaging destinations. These groups distinguish the kinds of output systems Vector targets; individual sinks may have destination-specific configuration and behavior. [src/sinks/util/service.rs:17-43]()

| Group | Examples | Details |
|---|---|---|
| Observability platforms | Datadog, New Relic, Honeycomb, AppSignal, Prometheus, Loki, Splunk HEC, Humio | See [Observability Platform Sinks](#6.2). |
| Storage | S3, Elasticsearch, ClickHouse, WebHDFS, Azure Blob, GCP Cloud Storage, PostgreSQL | See [Storage Sinks](#6.3). |
| Streaming and messaging | Kafka, AMQP, NATS, MQTT, Pulsar, Redis, HTTP, file, console | See [Streaming and Messaging Sinks](#6.4). |

These categories are a guide to the destination-focused child pages, not a description of every sink’s implementation. Shared request handling, batching, healthchecks, and retry patterns are covered separately in [Sink Architecture](#6.1). [src/sinks/util/service.rs:17-43]()

Sources: [src/sinks/util/service.rs:17-43]()

## Output path: concepts and code entities

The following diagram connects the general idea of sending output with shared service types named in the code. `TowerBatchedSink` and `TowerPartitionSink` compose the `Svc` request service with batching abstractions. [src/sinks/util/service.rs:22-43]()

**Diagram: Output concepts and shared service types**

```mermaid
flowchart LR
    Events["Processed events"] --> Batch["Batch"]
    Events --> Partition["Partition"]
    Batch --> TowerBatchedSink["TowerBatchedSink"]
    Partition --> TowerPartitionSink["TowerPartitionSink"]
    TowerBatchedSink --> Svc["Svc"]
    TowerPartitionSink --> Svc
    Svc --> Destination["Output destination"]
```

Sources: [src/sinks/util/service.rs:22-43]()

## Shared output concerns

Sink configurations can share request middleware and data preparation options. The `TowerRequestConfig` type exposes settings for concurrency, timeouts, rate limits, retries, and adaptive concurrency; `Svc` composes request handling with timeout, retry, adaptive-concurrency, and rate-limit layers. [src/sinks/util/service.rs:40-43](), [src/sinks/util/service.rs:105-166]()

Compression is represented by `Compression`, with `None`, `Gzip`, `Zlib`, `Zstd`, and `Snappy` variants. The type also provides content-encoding and filename-extension mappings. [src/sinks/util/buffer/compression.rs:18-44](), [src/sinks/util/buffer/compression.rs:75-105]()

| Concern | Code entity | Role |
|---|---|---|
| Request middleware | `TowerRequestConfig`, `Svc` | Configure and compose outbound request behavior. [src/sinks/util/service.rs:40-43](), [src/sinks/util/service.rs:105-166]() |
| Concurrency | `Concurrency` | Select no, adaptive, or fixed request concurrency. [src/sinks/util/service/concurrency.rs:17-36]() |
| Compression | `Compression` | Represent compression algorithms and related metadata. [src/sinks/util/buffer/compression.rs:18-44](), [src/sinks/util/buffer/compression.rs:75-105]() |

For details on shared sink patterns, see [Sink Architecture](#6.1). [src/sinks/util/service.rs:40-43](), [src/sinks/util/buffer/compression.rs:18-44]()

Sources: [src/sinks/util/service.rs:40-43](), [src/sinks/util/service.rs:105-166](), [src/sinks/util/service/concurrency.rs:17-36](), [src/sinks/util/buffer/compression.rs:18-44](), [src/sinks/util/buffer/compression.rs:75-105]()

**Diagram: Request configuration mapped to service middleware**

```mermaid
flowchart LR
    RequestConfig["TowerRequestConfig"] --> Concurrency["Concurrency"]
    RequestConfig --> AdaptiveSettings["AdaptiveConcurrencySettings"]
    RequestConfig --> TowerRequestLayer["TowerRequestLayer"]
    TowerRequestLayer --> Timeout["Timeout"]
    TowerRequestLayer --> Retry["Retry"]
    TowerRequestLayer --> AdaptiveLimit["AdaptiveConcurrencyLimit"]
    TowerRequestLayer --> RateLimit["RateLimit"]
    Timeout --> Svc["Svc"]
    Retry --> Svc
    AdaptiveLimit --> Svc
    RateLimit --> Svc
```

Sources: [src/sinks/util/service.rs:5-14](), [src/sinks/util/service.rs:26-43](), [src/sinks/util/service.rs:57-87](), [src/sinks/util/service.rs:105-166]()

## Child pages

- For shared sink patterns—including configuration, healthchecks, batching, compression, encoding, request building, adaptive concurrency, and retries—see [Sink Architecture](#6.1). [src/sinks/util/service.rs:105-166](), [src/sinks/util/buffer/compression.rs:18-44]()
- For Datadog, New Relic, Honeycomb, Prometheus, and other observability destinations, see [Observability Platform Sinks](#6.2).
- For object storage, databases, and other storage destinations, see [Storage Sinks](#6.3).
- For brokers, streaming systems, and general-purpose output destinations, see [Streaming and Messaging Sinks](#6.4).

Sources: [src/sinks/util/service.rs:105-166](), [src/sinks/util/buffer/compression.rs:18-44]()

---

