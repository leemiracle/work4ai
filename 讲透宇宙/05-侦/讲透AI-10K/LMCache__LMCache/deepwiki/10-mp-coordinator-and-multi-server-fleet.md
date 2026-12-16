<!-- source: DeepWiki mcp.deepwiki.com · repo LMCache/LMCache · page 10 MP Coordinator and Multi-Server Fleet · fetched 2026-11-19 -->

# MP Coordinator and Multi-Server Fleet

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/v1/mp_coordinator/README.md](docs/design/v1/mp_coordinator/README.md)
- [docs/source/mp/coordinator.rst](docs/source/mp/coordinator.rst)
- [lmcache/v1/mp_coordinator/controllers/eviction_controller.py](lmcache/v1/mp_coordinator/controllers/eviction_controller.py)
- [lmcache/v1/mp_coordinator/controllers/eviction_http_api.py](lmcache/v1/mp_coordinator/controllers/eviction_http_api.py)
- [lmcache/v1/mp_coordinator/controllers/prefetch_manager.py](lmcache/v1/mp_coordinator/controllers/prefetch_manager.py)
- [lmcache/v1/mp_coordinator/schemas.py](lmcache/v1/mp_coordinator/schemas.py)
- [lmcache/v1/mp_coordinator/utils/http.py](lmcache/v1/mp_coordinator/utils/http.py)
- [tests/v1/mp_coordinator/test_api.py](tests/v1/mp_coordinator/test_api.py)
- [tests/v1/mp_coordinator/test_prefetch_manager.py](tests/v1/mp_coordinator/test_prefetch_manager.py)

</details>



## Purpose and Scope

The **MP Coordinator** is a standalone FastAPI service (`lmcache coordinator`) that acts as the centralized control plane for a fleet of LMCache multi-process (MP) servers deployed across multiple nodes [docs/source/mp/coordinator.rst:4-7](), [docs/design/v1/mp_coordinator/README.md:3-8](). While each MP server manages its local KV cache independently, the coordinator provides a fleet-wide instance registry, heartbeat tracking, a global key directory tracking chunk placements, cache event aggregation, and fleet-level L2 eviction and quota management [docs/design/v1/mp_coordinator/README.md:3-8]().

This page provides a high-level overview of the coordinator service. For deep technical details, refer to the child pages:
- **Registry, Discovery and HTTP APIs**: Registrar, discovery, cache/status APIs, authentication middleware, views, and schemas. See [Registry, Discovery and HTTP APIs](#10.1) [docs/source/mp/coordinator.rst:4-7]().
- **Cache Events, Ingest and Persistence**: Cache event model, Kafka/HTTP event sources, stream positions, background loops, replay, and persistence layers. See [Cache Events, Ingest and Persistence](#10.2) [docs/design/v1/mp_coordinator/README.md:68-74]().
- **Coordinator Controllers**: Global eviction controller, quota and blend index controllers, and cross-instance coordination policies. See [Coordinator Controllers](#10.3) [docs/design/v1/mp_coordinator/README.md:83-88]().

Sources: [docs/source/mp/coordinator.rst:4-7](), [docs/design/v1/mp_coordinator/README.md:3-8]()

---

## Fleet Architecture and Instance Registry

The coordinator maintains a fleet-wide instance registry of all active MP servers via the `InstanceRegistry` read model [docs/design/v1/mp_coordinator/README.md:78](). Each MP server registers itself on startup by sending a `POST /instances` request with its identity, HTTP endpoint parameters, and P2P transfer configurations [docs/design/v1/mp_coordinator/README.md:29](), [lmcache/v1/mp_coordinator/schemas.py:116-146](). Periodic heartbeats (`PUT /instances/{id}/heartbeat`) maintain liveness tracking [docs/design/v1/mp_coordinator/README.md:30]().

A background health eviction loop periodically inspects the registry and evicts instances whose heartbeats have expired past the configured `instance-timeout` [docs/source/mp/coordinator.rst:51-54](). For comprehensive details on registrar operations, discovery APIs, schemas, and HTTP authentication middleware, see [Registry, Discovery and HTTP APIs](#10.1).

### Diagram: Instance Registration and Fleet Registry

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language: Fleet Membership"]
        MPServer["MP Server Node"]
        FleetRegistry["MP Coordinator: Fleet Registry"]
        EvictLoop["Background Health Check & Eviction Loop"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        ReqSchema["RegisterRequest [lmcache/v1/mp_coordinator/schemas.py:116-146]()"]
        APIInstances["POST /instances [docs/design/v1/mp_coordinator/README.md:29]()"]
        InstanceReg["InstanceRegistry [docs/design/v1/mp_coordinator/README.md:78]()"]
        MPInstanceObj["MPInstance [docs/design/v1/mp_coordinator/README.md:79]()"]
    end

    MPServer -->|Send registration request| ReqSchema
    ReqSchema -->|POST /instances| APIInstances
    APIInstances -->|Calls register| InstanceReg
    InstanceReg -->|Stores| MPInstanceObj
    EvictLoop -->|Evicts stale instances| InstanceReg
    InstanceReg -.->|Provides registry for| APIInstances
```

Sources: [docs/design/v1/mp_coordinator/README.md:29-79](), [lmcache/v1/mp_coordinator/schemas.py:116-146]()

---

## Global Key Directory and Cache Events

The coordinator's **Key Directory** maintains a global view of KV cache chunk placements across the fleet [lmcache/v1/mp_coordinator/views/key_directory.py](). It ingests ordered cache event batches emitted by MP servers via HTTP push (`HttpCacheEventSource`) or durable Kafka pull streams (`KafkaCacheEventSource`) [docs/source/mp/coordinator.rst:129-150](), [docs/design/v1/mp_coordinator/README.md:68-72](). 

An `EventGate` manages sequencing, deduplication, and incarnation fencing before events reach the key directory [docs/design/v1/mp_coordinator/README.md:68](). When CacheBlend fragment lookup is enabled (`--enable-blend-lookup`), a `BlendIndex` indexes chunk contents to support fleet-wide fragment matching [docs/source/mp/coordinator.rst:81-86](). For complete details on the event model, ingestion pipelines, stream checkpointing, and persistence, see [Cache Events, Ingest and Persistence](#10.2).

### Diagram: Cache Event Ingestion and Fragment Lookup

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language: Event Ingestion & Fragment Lookup"]
        EventSource["Cache Event Stream (MP Servers)"]
        BlendLookupClient["Blend Lookup Client (MP Server)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        HttpEventSource["HttpCacheEventSource [docs/design/v1/mp_coordinator/README.md:72]()"]
        KafkaEventSource["KafkaCacheEventSource [docs/design/v1/mp_coordinator/README.md:73]()"]
        EventAPI["POST /events [docs/design/v1/mp_coordinator/README.md:96]()"]
        EventGateComp["EventGate [docs/design/v1/mp_coordinator/README.md:69]()"]
        KeyDir["KeyDirectory [docs/design/v1/mp_coordinator/README.md:80]()"]
        BlendIdx["BlendIndex [docs/design/v1/mp_coordinator/README.md:65]()"]
        APIBlendLookup["POST /directory/blend-lookup [docs/design/v1/mp_coordinator/README.md:40]()"]
    end

    EventSource -->|HTTP Push| HttpEventSource
    EventSource -->|Kafka Pull| KafkaEventSource
    HttpEventSource -->|Calls POST /events| EventAPI
    KafkaEventSource -->|Feeds batches| EventGateComp
    EventAPI -->|Admits batches| EventGateComp
    EventGateComp -->|Feeds events| KeyDir
    KeyDir -->|Updates fragment index| BlendIdx
    BlendIdx -->|Blend lookup| APIBlendLookup
    BlendLookupClient -->|Queries fragment reuse| APIBlendLookup
    APIBlendLookup -->|Queries key directory| KeyDir
```

Sources: [docs/design/v1/mp_coordinator/README.md:40-96](), [lmcache/v1/mp_coordinator/views/key_directory.py]()

---

## Coordinator Controllers and L2 Usage Tracking

The coordinator governs fleet-wide L2 cache usage through the `FleetEvictionController` [docs/design/v1/mp_coordinator/README.md:86](). It continuously monitors tenant quotas (`cache_salt`) and triggers eviction cycles when usage exceeds safety watermarks [docs/source/mp/coordinator.rst:61-70](), [lmcache/v1/mp_coordinator/controllers/eviction_controller.py:75-109](). 

Eviction cycles use the global key directory and pin state to select keys for deletion, issuing `DELETE` commands directly to respective MP servers [docs/design/v1/mp_coordinator/README.md:35-47](). For in-depth coverage of eviction loops, quota management policies, blend index coordination, and out-of-tree controller plugins, see [Coordinator Controllers](#10.3).

Sources: [docs/source/mp/coordinator.rst:61-70](), [docs/design/v1/mp_coordinator/README.md:35-88](), [lmcache/v1/mp_coordinator/controllers/eviction_controller.py:75-109]()

---

## P2P Sharing and Discovery

Peer-to-peer (P2P) cache sharing enables MP servers to transfer KV data fragments directly among themselves without central routing through the coordinator [docs/source/mp/coordinator.rst:4-7](). 

The coordinator acts as a peer discovery service, maintaining registry records of P2P endpoint URLs (`p2p_advertised_url`) and message queue ports (`mq_port`) [lmcache/v1/mp_coordinator/schemas.py:131-136](). MP servers query the coordinator's discovery endpoints to establish direct high-throughput connections. For details on discovery APIs, see [Registry, Discovery and HTTP APIs](#10.1).

Sources: [docs/source/mp/coordinator.rst:4-7](), [lmcache/v1/mp_coordinator/schemas.py:131-136]()

---

## Configuration Reference

The MP Coordinator is configured via CLI flags mapped to `MPCoordinatorConfig` [docs/source/mp/coordinator.rst:35-36]() and launched via `lmcache coordinator` [docs/source/mp/coordinator.rst:16-20]().

| Flag | Default | Description |
| :--- | :--- | :--- |
| `--host` | `0.0.0.0` | Bind address for the coordinator HTTP server [docs/source/mp/coordinator.rst:45-47](). |
| `--port` | `9300` | HTTP server listen port [docs/source/mp/coordinator.rst:48-50](). |
| `--instance-timeout` | `30` | Seconds without heartbeat before instance is dropped [docs/source/mp/coordinator.rst:51-54](). |
| `--health-check-interval` | `10` | Seconds between health sweeps [docs/source/mp/coordinator.rst:55-60](). |
| `--eviction-check-interval` | `5` | Seconds between L2 eviction sweeps [docs/source/mp/coordinator.rst:61-63](). |
| `--eviction-ratio` | `0.2` | Fraction of tracked keys evicted per cycle [docs/source/mp/coordinator.rst:64-66](). |
| `--trigger-watermark` | `1.0` | Quota usage fraction that triggers eviction [docs/source/mp/coordinator.rst:67-70](). |
| `--chunk-size` | `256` | Tokens per KV chunk [docs/source/mp/coordinator.rst:71-75](). |
| `--hash-algorithm` | `blake3` | Token hash algorithm for pin key resolution [docs/source/mp/coordinator.rst:76-80](). |
| `--enable-blend-lookup` | `off` | Enables CacheBlend fragment content indexing [docs/source/mp/coordinator.rst:81-86](). |
| `--blend-probe-stride` | `1` | Stride between CacheBlend match probes [docs/source/mp/coordinator.rst:87-90](). |
| `--checkpoint-path` | `(empty)` | Path for derived state checkpoints [docs/source/mp/coordinator.rst:91-94](). |
| `--checkpoint-interval` | `60` | Seconds between checkpoint writes [docs/source/mp/coordinator.rst:95-99](). |
| `--metadata-path` | `(empty)` | Path for operator-set metadata storage [docs/source/mp/coordinator.rst:100-103](). |
| `--extra-config` | `(empty)` | JSON object for custom controller packages [docs/source/mp/coordinator.rst:104-112](). |
| `--timeout-keep-alive` | `10` | Idle connection keep-alive timeout [docs/source/mp/coordinator.rst:113-119](). |
| `--disable-metrics` | `off` | Skip OpenTelemetry metrics initialization [docs/source/mp/coordinator.rst:120-123](). |
| `--otlp-endpoint` | `unset` | OTLP gRPC endpoint for metrics push [docs/source/mp/coordinator.rst:124-128](). |
| `--event-transport` | `http` | Event transport (`http` or `kafka`) [docs/source/mp/coordinator.rst:129-135](). |
| `--kafka-bootstrap-servers` | `(empty)` | Kafka bootstrap servers [docs/source/mp/coordinator.rst:136-139](). |
| `--kafka-topic` | `lmcache-cache-events` | Kafka topic for events [docs/source/mp/coordinator.rst:140-144](). |
| `--kafka-group-id` | `lmcache-coordinator` | Kafka consumer group ID [docs/source/mp/coordinator.rst:145-151](). |

Sources: [docs/source/mp/coordinator.rst:35-151]()

---

