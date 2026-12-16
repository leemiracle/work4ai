<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/CubeSandbox · extra page cube-lifecycle-manager — Auto-Pause & Auto-Resume · fetched 2026-11-13 -->

# cube-lifecycle-manager — Auto-Pause & Auto-Resume

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CubeMaster/pkg/lifecycle/init.go](CubeMaster/pkg/lifecycle/init.go)
- [CubeMaster/pkg/lifecycle/schema.go](CubeMaster/pkg/lifecycle/schema.go)
- [CubeMaster/pkg/lifecycle/store.go](CubeMaster/pkg/lifecycle/store.go)
- [CubeMaster/pkg/lifecycle/store_test.go](CubeMaster/pkg/lifecycle/store_test.go)
- [CubeMaster/pkg/service/sandbox/runtime_ref_hook.go](CubeMaster/pkg/service/sandbox/runtime_ref_hook.go)
- [CubeMaster/pkg/service/sandbox/runtime_ref_hook_test.go](CubeMaster/pkg/service/sandbox/runtime_ref_hook_test.go)
- [cube-lifecycle-manager/Dockerfile](cube-lifecycle-manager/Dockerfile)
- [cube-lifecycle-manager/cmd/cube-lifecycle-manager/main.go](cube-lifecycle-manager/cmd/cube-lifecycle-manager/main.go)
- [cube-lifecycle-manager/internal/config/config.go](cube-lifecycle-manager/internal/config/config.go)
- [cube-lifecycle-manager/internal/cubemasterclient/client.go](cube-lifecycle-manager/internal/cubemasterclient/client.go)
- [cube-lifecycle-manager/internal/httpapi/server.go](cube-lifecycle-manager/internal/httpapi/server.go)
- [cube-lifecycle-manager/internal/lifecycle/parity_test.go](cube-lifecycle-manager/internal/lifecycle/parity_test.go)
- [cube-lifecycle-manager/internal/lifecycle/schema.go](cube-lifecycle-manager/internal/lifecycle/schema.go)
- [cube-lifecycle-manager/internal/proxypush/client.go](cube-lifecycle-manager/internal/proxypush/client.go)
- [cube-lifecycle-manager/internal/redisstream/stream.go](cube-lifecycle-manager/internal/redisstream/stream.go)
- [cube-lifecycle-manager/internal/redisstream/stream_test.go](cube-lifecycle-manager/internal/redisstream/stream_test.go)
- [cube-lifecycle-manager/internal/redisstream/transactions_redis_test.go](cube-lifecycle-manager/internal/redisstream/transactions_redis_test.go)
- [cube-lifecycle-manager/internal/registry/registry.go](cube-lifecycle-manager/internal/registry/registry.go)
- [cube-lifecycle-manager/internal/resumer/resumer.go](cube-lifecycle-manager/internal/resumer/resumer.go)
- [cube-lifecycle-manager/internal/resumer/resumer_test.go](cube-lifecycle-manager/internal/resumer/resumer_test.go)
- [cube-lifecycle-manager/internal/statesync/handler.go](cube-lifecycle-manager/internal/statesync/handler.go)
- [cube-lifecycle-manager/internal/statesync/handler_test.go](cube-lifecycle-manager/internal/statesync/handler_test.go)
- [cube-lifecycle-manager/internal/statesync/iface.go](cube-lifecycle-manager/internal/statesync/iface.go)
- [cube-lifecycle-manager/internal/sweeper/iface.go](cube-lifecycle-manager/internal/sweeper/iface.go)
- [cube-lifecycle-manager/internal/sweeper/sweeper.go](cube-lifecycle-manager/internal/sweeper/sweeper.go)
- [cube-lifecycle-manager/internal/sweeper/sweeper_test.go](cube-lifecycle-manager/internal/sweeper/sweeper_test.go)
- [docs/guide/lifecycle.md](docs/guide/lifecycle.md)
- [docs/zh/guide/lifecycle.md](docs/zh/guide/lifecycle.md)

</details>



The **cube-lifecycle-manager** service orchestrates the automatic lifecycle management of sandboxes within the CubeSandbox platform, primarily handling **auto-pause** and **auto-resume** features. It acts as the control plane component lying between key subsystems: CubeMaster (the scheduler and orchestrator), CubeProxy (the reverse proxy for sandbox traffic), and Redis (which serves as a distributed event bus and state store).  

This page provides a detailed technical overview of the cube-lifecycle-manager (CLM) service implementation, focusing on its role in managing sandbox lifecycle events—especially auto-pause and auto-resume flows through Redis-stream events, periodic sweeper and resumer loops, leader election, service discovery/registry, proxy state push synchronization, and lifecycle configuration. It also covers the shared lifecycle schema with CubeMaster that ensures state consistency across distributed components.

---

## Purpose and Scope

- **Auto-Pause**: Detect idle sandboxes exceeding their configured timeout and trigger a pause lifecycle action to minimize resource usage by snapshotting the sandbox VM state while saving CPU/memory.
- **Auto-Resume**: On an incoming request to a paused sandbox, transparently drive a resume lifecycle action to restore and wake the sandbox VM before forwarding the request.
- **Redis-stream Event Bus**: Maintain a low-latency stream of lifecycle events via Redis for distributed coordination and state synchronization.
- **Resumer and Sweeper Loops**: Concurrent background workers perform pause and resume operations reliably and serially across sandbox replicas.
- **Leader Election and Discovery/Registry**: Elect a cluster leader to perform destructive or singleton maintenance work; track and maintain accurate sandbox metadata in an in-memory registry.
- **Proxy Push and State Sync**: Push lifecycle state changes to CubeProxy instances, ensuring routing aligns with current sandbox states to prevent stale connections.
- **Shared Lifecycle Schema**: Use a byte-compatible lifecycle metadata and state schema with CubeMaster to maintain protocol conformity without heavy dependencies.

---

## 1. Lifecycle Schema and Redis Event Bus

### Shared Lifecycle Schema

The lifecycle schema is implemented in Go structs under `internal/lifecycle/schema.go`. This schema mirrors CubeMaster's lifecycle metadata byte-for-byte to maintain compatibility without importing CubeMaster’s heavy dependencies like MySQL or gRPC [cube-lifecycle-manager/internal/lifecycle/schema.go:20-121]().  

Key constants and types:

| Constant/Type          | Description                                                                                         |
|-----------------------|----------------------------------------------------------------------------------------------------|
| `MetaKey`             | Redis Hash key storing a snapshot of all sandbox lifecycle metadata (`cube:v1:shared:sandbox:lifecycle:meta`) |
| `EventStreamKey`      | Redis stream key for lifecycle create/update/delete events (`cube:v1:shared:sandbox:lifecycle:events`) |
| `StateKey(sandboxID)` | Per-sandbox Redis key for lifecycle state coordination with typical values: `running`, `paused`, etc.  |
| `SandboxLifecycleMeta`| Metadata for each sandbox: ID, template, host info, auto-pause/resume flags, timeout, creation time |
| `StatePaused` / `StateRunning` | Terminal lifecycle states                                 |
| `StateNotify`          | Best-effort Pub/Sub hint type for notifying state changes                                            |

This schema defines the foundation for event-driven state transitions and metadata synchronization between CubeMaster and CLM.

---

### Redis-Stream Event Consumption

The `redisstream` package (`internal/redisstream/stream.go`) encapsulates all interaction with Redis for lifecycle purposes. It handles:

- Retrieving/bootstrapping the entire sandbox metadata hash.
- Reading from the append-only lifecycle events stream.
- Setting and obtaining atomic states per sandbox using Redis SETNX with TTL locking semantics.
- Publishing best-effort Pub/Sub notifications (state change hints) to reduce latency across CLM replicas.

The stream consumer thread uses stream cursors to ensure exactly-once processing of sandbox lifecycle events, recovering gracefully on trimming or disconnections [internal/redisstream/stream.go:20-191]().

---

## 2. The Registry: In-Memory Metadata Mirror

CLM maintains an in-memory registry (`internal/registry/registry.go`) mapping sandbox IDs to `SandboxLifecycleMeta` entries plus runtime activity metadata such as last active timestamps.

- The registry is updated by bootstrapping from Redis meta hash and by consuming live event stream updates.
- It is the single source of truth for the local CLM instance's view of sandbox lifecycle meta.
- Acts as the input source for both the sweeper and resumer logic [cmd/cube-lifecycle-manager/main.go:70-176]().

---

## 3. Auto-Pause with the Sweeper Loop

The **Sweeper** (`internal/sweeper/sweeper.go`) implements the **auto-pause** logic by scanning the registry at configured intervals:

- It calculates sandbox idle time as the duration since the last active event or creation time (whichever is more recent).
- Compares idle time against sandbox configured `timeout` (or uses CLM’s default).
- Skips sandboxes already in terminal states or recently paused to avoid thrashing.
- For sandboxes exceeding idle timeout and with `auto_pause=true`, acquires a Redis lock on the sandbox lifecycle state and invokes CubeMaster's Pause RPC to snapshot the sandbox VM.
- After successful pause, updates Redis state to `paused` and pushes a corresponding state update to CubeProxy fleet so they don't route requests to paused sandboxes.
- Sandboxes with `on_timeout=kill` bypass auto-pause and are destroyed immediately.

The sweeper is leader-gated by distributed leader election to ensure a single replica performs destructive maintenance work, while other CLMs remain standby for state sync [internal/sweeper/sweeper.go:5-192]().

---

### Sweeper Decision Flow Mermaid Diagram

```mermaid
flowchart TD
    A["Registry Snapshots Sandboxes"]
    B["Calculate idle = now - max(LastActiveMs, CreatedAt)"]
    C{"Idle >= Timeout?"}
    D{"AutoPause enabled?"}
    E["Acquire Redis Lock for Pause"]
    F["Call CubeMaster.Pause(sandboxID)"]
    G["Set Redis State to 'paused'"]
    H["Push paused state to CubeProxy fleet"]
    I["Skip / Do Nothing"]
    J["Kill Sandbox (for on_timeout='kill')"]

    A --> B --> C
    C -->|No| I
    C -->|Yes| D
    D -->|Yes| E --> F --> G --> H
    D -->|No| J
```

Sources: `internal/sweeper/sweeper.go:5-192`, `internal/registry/registry.go`(implied), `internal/lifecycle/schema.go:20-122`

---

## 4. Auto-Resume with the Resumer Loop

The **Resumer** (`internal/resumer/resumer.go`) provides the **auto-resume** logic, triggered by incoming requests routed through CubeProxy to paused sandboxes:

- CubeProxy detects a paused sandbox, and makes a POST call to CLM’s internal HTTP `/internal/resume` endpoint with the sandbox ID.
- The Resumer serializes concurrent resume requests for the same sandbox using an in-flight call map, coalescing them so only one RPC is made to CubeMaster to resume a given sandbox.
- It atomically acquires a Redis lock with state `resuming` to ensure only a single CLM replica drives the operation.
- Verifies the sandbox has `auto_resume=true` before proceeding to call CubeMaster Resume RPC to restore the sandbox VM state.
- After successful resume, updates Redis state to `running`.
- Pushes a "running" state update to CubeProxy so the proxy switches routing from paused to active immediately.
- Updates registry LastActive timestamp to avoid immediate re-pause.
- Supports distributed wakeup via a Redis Pub/Sub event bus or falls back to polling Redis keys for state changes.

Retries and idempotency are supported to handle concurrent or redundant resume calls safely [internal/resumer/resumer.go:5-179]().

---

### Resumer Operation Mermaid Diagram

```mermaid
flowchart TD
    A["CubeProxy requests resume for sandboxID"]
    B["Resumer checks if resume call in-flight"]
    C{"Is resume already in-flight?"}
    D["Wait for in-flight call completion"]
    E["Acquire 'resuming' lock with Redis CAS"]
    F{"AutoResume enabled?"}
    G["Call CubeMaster.Resume(sandboxID)"]
    H["Update Redis state to 'running'"]
    I["Push running state to CubeProxy"]
    J["Clear 'resuming' lock"]
    K["Return error / exit if disabled"]

    A --> B --> C
    C -->|Yes| D --> K
    C -->|No| E --> F
    F -->|Yes| G --> H --> I --> J
    F -->|No| K
```

Sources: `internal/resumer/resumer.go:5-179`, `cmd/cube-lifecycle-manager/main.go:177-185`

---

## 5. The cube-lifecycle-manager Main Setup and Integration

The **main service** of the cube-lifecycle-manager (`cmd/cube-lifecycle-manager/main.go`) initializes and orchestrates all components:

- Loads runtime configuration from environment variables with sensible defaults (`internal/config/config.go`).
- Connects to Redis, creating a redisstream.Client for lifecycle event interaction.
- Initializes CubeMaster and CubeProxy clients for pause/resume RPCs and proxy push updates.
- Builds an in-memory registry, bootstrapping it by reading metadata hash and consuming from lifecycle event stream.
- Initializes the leader election client to gate singleton destructive actions like pause, kill, and proxy pruning.
- Creates an eventbus for low-latency Pub/Sub state notifications in Redis; falls back to polling if disabled.
- Creates and starts the periodic Sweeper and the Resumer service.
- Starts HTTP API listeners for internal `/internal/resume` endpoint and admin endpoints.
- Handles graceful shutdown on signals.

Importantly, discovery mechanisms for CubeProxy fleet endpoints support:

- **Static list mode** for single-host dev/testing.
- **Redis-backed service discovery** for dynamic clusters.
  
Replay of full registry metadata and paused/running states is pushed to newly joined CubeProxy instances to keep their routing tables consistent and up-to-date [cmd/cube-lifecycle-manager/main.go:30-190]().

---

## 6. Lifecycle State Synchronization with CubeProxy

CubeProxy holds a cache of sandbox states and routing info. The cube-lifecycle-manager pushes lifecycle state updates (`running`, `paused`, etc.) to the CubeProxy fleet synchronously or asynchronously using a **ProxyPush** client abstraction:

- After a pause or resume operation succeeds, a state update is pushed.
- When a sandbox is deleted or terminated, the state and metadata are removed from CubeProxy caches.
- This prevents routing requests to stale or paused sandboxes, avoiding proxy-level 504 errors.
- To ensure correctness, CubeMaster and CubeProxy must share a configured admin token for authorized API calls.

The cube-lifecycle-manager manages retries and error logging in this push path but treats pushes best-effort to prevent stall in lifecycle flows [internal/resumer/resumer.go:160-179], [internal/sweeper/sweeper.go:170-189]().

---

## 7. Leader Election for Singleton Maintenance

Many lifecycle management actions must be serialized cluster-wide to avoid conflicting actions (e.g., concurrent pause or kill commands). The cube-lifecycle-manager uses a Redis-based lease leader election protocol provided by the `leader` package (`internal/leader/leader.go`):

- Only the elected leader performs periodic sweeps for idle sandboxes.
- Only the leader performs pruning of CubeProxy's metadata for sandboxes terminated or no longer existing.
- Leader election operates using a single Redis key lease with renewals and retry intervals.
- Non-leader replicas run harmless background event sync and serve resume requests but do not perform destructive actions [cmd/cube-lifecycle-manager/main.go:90-105]().

---

## 8. Lifecycle Event and State Flow (Concept to Code Bridge)

```mermaid
flowchart LR
    subgraph User & API Layer
        User[User request → CubeProxy]
        APIResume[/internal/resume API/]
    end

    subgraph cube-lifecycle-manager
        Registry["registry.Registry (in-memory sandbox meta)"]
        Sweeper["sweeper.Sweeper (auto-pause loop)"]
        Resumer["resumer.Resumer (/internal/resume handler)"]
        RedisStream["redisstream.Client (event bus)"]
        Leader["leader.Lease (leader election)"]
        ProxyPush["proxypush.Client (push to CubeProxy)"]
        CubeMaster["cubemasterclient.Client (pause/resume RPC)"]
    end

    User -->|requests paused sandbox| APIResume
    APIResume --> Resumer
    Resumer --> Leader
    Leader -->|leader check| Sweeper

    Sweeper --> Registry
    Resumer --> Registry

    Sweeper --> RedisStream
    Resumer --> RedisStream

    Sweeper --> CubeMaster
    Resumer --> CubeMaster

    Sweeper --> ProxyPush
    Resumer --> ProxyPush
    ProxyPush --> CubeProxy["CubeProxy instances"]

    RedisStream --> Registry
    Leader --> RedisStream
```

This diagram illustrates how user requests received at CubeProxy may trigger an auto-resume via the internal API. The **resumer** and **sweeper** routines interact with the shared **registry**, **Redis-stream event bus**, **CubeMaster** RPCs, and push lifecycle states back to CubeProxy instances. The **leader** election component governs which CLM instance can run pausing or killing work.

Sources: `cmd/cube-lifecycle-manager/main.go:30-190`, `internal/resumer/resumer.go:5-179`, `internal/sweeper/sweeper.go:5-192`, `internal/lifecycle/schema.go:20-122`


---

## 9. Important Types and Key Functions (Identifiers)

| Component         | Type/Function                           | Description                                                       | File & Lines                        |
|-------------------|---------------------------------------|-------------------------------------------------------------------|-----------------------------------|
| Lifecycle Schema  | `SandboxLifecycleMeta`                 | Metadata for sandbox lifecycle, concurrency-safe ID/key fields    | `internal/lifecycle/schema.go:81-95` |
|                   | `StateKey(sandboxID string) string`   | Constructs Redis key for sandbox state                            | `internal/lifecycle/schema.go:56-58` |
| Redis Client      | `Client` struct                       | Redis wrapper providing lifecycle event methods                   | `internal/redisstream/stream.go:34-197` |
|                   | `Bootstrap(ctx) (map[string]SandboxLifecycleMeta, error)` | Redis meta bootstrap of sandbox metadata               | `internal/redisstream/stream.go:74-92` |
|                   | `AcquireResume(ctx, sandboxID, ttl)` | Atomically acquire resume lock with Redis SETNX                   | `internal/redisstream/stream.go:61-74` (impl detail) |
| Registry          | `Registry` type                       | Stores and merges sandbox lifecycle meta and activity state         | `internal/registry/registry.go` (not fully shown) |
| Sweeper           | `Sweeper` struct                     | Periodic idle checker that triggers pause or kill decisions         | `internal/sweeper/sweeper.go:66-192` |
|                   | `Run(ctx context.Context) error`     | Starts sweeper loop                                                 | `internal/sweeper/sweeper.go:86-99` |
| Resumer           | `Resumer` struct                     | Handles serialized pause-resume requests; coalesces concurrent calls | `internal/resumer/resumer.go:50-109` |
|                   | `Resume(ctx, sandboxID string) error`| Triggers resume process and state updates                           | `internal/resumer/resumer.go:81-109` |
| Leader Election   | `leader.Status` interface & `leader.New()` | Provides singleton leader election with Redis leases            | `internal/leader/leader.go` (not shown) |
| Proxy Push        | `proxypush.Client`                   | Push lifecycle states to CubeProxy fleet                            | `internal/proxypush/client.go` (not shown) |
| Main              | `main()`                            | Starts service, wires components, initializes eventbus and loop threads | `cmd/cube-lifecycle-manager/main.go:37-190` |

---

## 10. Operational Notes

- **Configuration**: The CLM runtime is configured via environment variables mapped flatly to the `Config` struct (`internal/config/config.go`). Important fields include Redis connection, CubeMaster/CubeProxy URLs, timeouts, intervals, and leader election flags.
- **Timeouts and Lifecycle Flags**: Sandboxes specify idle timeout (`timeout` in seconds) and `on_timeout` ("pause" or "kill"). Auto-pause/resume is opt-in via flags `auto_pause` and `auto_resume` in lifecycle meta. CLM falls back on cluster-wide defaults when these are unspecified.
- **EventBus Enablement**: Enabling internal Redis Pub/Sub notifications reduces resume latency by waking waiters across CLM replicas without polling.
- **Leader Election**: Leader must be enabled in production clusters to prevent concurrent conflicts; single-replica test setups disable it.
- **Proxy State Consistency**: CubeProxy admin token must be synchronized with CubeMaster and CLM for successful state push calls.
- **Cross-Node Resume**: S3-backed snapshots allow sandbox resume on a different node by sharing state via CubeS3lvol (covered elsewhere).
- **Instrumentation**: Metrics for pause success/failure, resume counts, and event latencies support monitoring.

---

# Summary

The **cube-lifecycle-manager** service implements the automatic pausing and resuming of sandboxes to optimize resource usage while preserving user experience. It integrates closely with Redis for distributed coordination, CubeMaster for sandbox control, and CubeProxy for request routing. Key components like the Redis-stream event bus, registry, resumer, and sweeper work in concert under leader election to provide a robust lifecycle platform consistent with the CubeMaster schema. This design enables transparent, event-driven lifecycle management following standard sandbox lifecycle semantics and e2b compatibility.

---

### References

- Sandbox lifecycle states and semantics: [docs/guide/lifecycle.md:1-134]()
- Registry and sweeper logic: [internal/sweeper/sweeper.go:1-192](), [internal/sweeper/sweeper_test.go]()
- Resumer serialization and resume code path: [internal/resumer/resumer.go:1-179](), [internal/resumer/resumer_test.go]()
- Redis schema and event streaming: [internal/redisstream/stream.go:1-191](), [internal/redisstream/transactions_redis_test.go]()
- Main integration wiring: [cmd/cube-lifecycle-manager/main.go:1-190]()
- Lifecycle schema: [internal/lifecycle/schema.go:1-122]()

---

This completes the detailed technical documentation wiki for section 5.4.1 "cube-lifecycle-manager — Auto-Pause & Auto-Resume."

---

