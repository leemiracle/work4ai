<!-- source: DeepWiki mcp.deepwiki.com · repo dagger/dagger · page 3 Engine and Execution · fetched 2026-11-13 -->

# Engine and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/engine/cache_volumes_test.go](cmd/engine/cache_volumes_test.go)
- [cmd/engine/main.go](cmd/engine/main.go)
- [cmd/engine/stop_budget.go](cmd/engine/stop_budget.go)
- [cmd/engine/stop_budget_test.go](cmd/engine/stop_budget_test.go)
- [cmd/engine/stop_wcprof.go](cmd/engine/stop_wcprof.go)
- [core/integration/localcache_test.go](core/integration/localcache_test.go)
- [core/schema/engine.go](core/schema/engine.go)
- [docs/static/reference/engine.schema.json](docs/static/reference/engine.schema.json)
- [engine/cachevolumedir/store.go](engine/cachevolumedir/store.go)
- [engine/cachevolumedir/store_test.go](engine/cachevolumedir/store_test.go)
- [engine/config/config.go](engine/config/config.go)
- [engine/server/cache_volume_dir.go](engine/server/cache_volume_dir.go)
- [engine/server/cache_volume_dir_test.go](engine/server/cache_volume_dir_test.go)
- [engine/server/gc.go](engine/server/gc.go)
- [engine/server/server.go](engine/server/server.go)
- [engine/wcprof/dumpfile.go](engine/wcprof/dumpfile.go)
- [sdk/elixir/lib/dagger/gen/engine_cache.ex](sdk/elixir/lib/dagger/gen/engine_cache.ex)
- [sdk/php/generated/EngineCache.php](sdk/php/generated/EngineCache.php)

</details>



## Purpose and Scope

This page gives a high-level map of the Dagger Engine: how its server, BuildKit-backed worker, execution runtime, and storage fit together. It links to the child pages for implementation details. The engine server holds BuildKit and containerd state, snapshot and content-store components, executor configuration, and telemetry state. [engine/server/server.go:74-185]()

Sources: [engine/server/server.go:74-185]()

## Engine Overview

The engine is organized around a server that coordinates execution and state. BuildKit-related components include the worker cache, snapshotter, and content stores; the execution configuration includes `runc`, network providers, platform settings, and OCI process settings. [engine/server/server.go:125-171]()

The engine process is started by `cmd/engine`; its flags cover configuration, state directory, listening addresses, TLS, cache-volume storage, and graceful shutdown. For internal structure, sessions, configuration, and startup, see [Engine Architecture](#3.1). [cmd/engine/main.go:125-236]()

**Diagram: Engine Components Mapped to Code Entities**

```mermaid
graph TB
    Client["Dagger client"]
    Process["cmd/engine"]
    Server["server.Server"]
    BuildKit["internal/buildkit"]
    WorkerCache["workerCache"]
    Snapshotter["snapshotter"]
    ContentStore["contentStore"]
    Runtime["runc"]
    Network["networkProviders"]
    Telemetry["telemetryPubSub"]

    Client -->|"connects to"| Process
    Process -->|"starts"| Server
    Server -->|"coordinates"| BuildKit
    Server -->|"owns"| WorkerCache
    Server -->|"uses"| Snapshotter
    Server -->|"uses"| ContentStore
    Server -->|"configures"| Runtime
    Server -->|"configures"| Network
    Server -->|"publishes through"| Telemetry
```

Sources: [cmd/engine/main.go:25-55](), [engine/server/server.go:74-185]()

## BuildKit, Execution, and Storage

BuildKit and containerd provide the engine’s worker, content, and snapshot components. The server also keeps execution configuration such as `runc`, network providers, entitlements, and enabled platforms. The child page [Container Execution Pipeline](#3.3) follows execution from the Dagger API through BuildKit solving to process execution; [Snapshots and Storage](#3.4) covers the backing storage lifecycle. [engine/server/server.go:125-171]()

**Diagram: Execution and Storage Responsibilities**

```mermaid
flowchart LR
    Operation["Dagger operation"]
    Server["server.Server"]
    BuildKit["internal/buildkit"]
    Worker["workerCache"]
    Runtime["runc"]
    Snapshot["snapshotter"]
    Content["localContentStore"]
    CacheVolume["cacheVolumeDir"]

    Operation -->|"handled by"| Server
    Server -->|"coordinates solve"| BuildKit
    BuildKit -->|"uses"| Worker
    BuildKit -->|"executes with"| Runtime
    Worker -->|"stores filesystem state in"| Snapshot
    Server -->|"manages content in"| Content
    Server -->|"may use directory-backed volumes"| CacheVolume
```

Sources: [engine/server/server.go:125-171](), [engine/cachevolumedir/store.go:1-23]()

## Sessions, Cache, and Lifecycle

The `Server` contains state associated with sessions, including a lazily initialized gRPC control server for new session endpoints and Cloud forwarders that may outlive their sessions. Its state also includes the engine cache and snapshot-management components. For session lifecycle and client scopes, see [Engine Architecture](#3.1); for cache layers and persistence, see [Caching System](#3.2). [engine/server/server.go:74-106](), [engine/server/server.go:125-151]()

Cache management spans DAGQL metadata, BuildKit-backed disk cache, and optionally directory-backed cache volumes. The server’s pruning path can prune cache entries and metadata, collect snapshot garbage, and collect cache-volume directories. [engine/server/gc.go:98-177]()

Sources: [engine/server/server.go:74-106](), [engine/server/server.go:125-151](), [engine/server/gc.go:98-177]()

## Configuration and Operations

Engine configuration groups logging, telemetry, remote cache, garbage collection, security, registry settings, shutdown, and cache-volume settings. Cache volumes can be configured as directories separate from snapshots; when another engine owns the configured directory, the current engine falls back to snapshot-backed cache volumes. [engine/config/config.go:23-65](), [engine/server/cache_volume_dir.go:21-48]()

Garbage collection covers cache disk usage and DAGQL cache metadata; cache-volume directories have their own collection policy. See [Caching System](#3.2) for the overall caching model, and [Snapshots and Storage](#3.4) for snapshot and storage details. [engine/server/gc.go:40-70](), [engine/server/gc.go:98-177](), [engine/server/cache_volume_dir.go:93-147]()

Sources: [engine/config/config.go:23-65](), [engine/server/cache_volume_dir.go:21-48](), [engine/server/gc.go:40-70](), [engine/server/gc.go:98-177]()

## Child Pages

| Page | Focus |
|---|---|
| [Engine Architecture](#3.1) | Client-server model, sessions, configuration, garbage collection, and startup. |
| [Caching System](#3.2) | Session, function, local, and remote cache layers. |
| [Container Execution Pipeline](#3.3) | The path from container operations through solving and execution. |
| [Snapshots and Storage](#3.4) | Snapshot manager, leases, blobs, refs, and storage. |
| [Engine Drivers and Provisioning](#3.5) | Engine drivers, dialing, TLS, and local development workflows. |

Sources: [engine/server/server.go:74-171](), [engine/config/config.go:23-65](), [cmd/engine/main.go:125-236]()

---

