<!-- source: DeepWiki mcp.deepwiki.com · repo deeplethe/sandstorm · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-zh.md](README-zh.md)
- [README.md](README.md)
- [crates/sandstorm-core/src/proto.rs](crates/sandstorm-core/src/proto.rs)
- [docs/API.md](docs/API.md)
- [docs/HUB.md](docs/HUB.md)
- [docs/density-v0.6.md](docs/density-v0.6.md)
- [docs/logo-dark.svg](docs/logo-dark.svg)
- [docs/logo-mark.svg](docs/logo-mark.svg)
- [docs/logo.svg](docs/logo.svg)
- [registry.json](registry.json)

</details>



## Purpose and Scope

This page provides full technical definitions of Sandstorm-specific architectural terms, control plane mechanisms, storage primitives, and low-level virtualization primitives. Each term includes references to its codebase implementation and data flow characteristics.

---

## Core Architectural Entities

### sandstormd
The unified single binary that implements the Sandstorm control plane master, node agent, and web console interface [README.md:52](). It accepts CLI verbs such as `serve` to launch daemon instances [README.md:121]().

### master
The central control plane component responsible for recording desired cluster state in an SQLite store, making placement decisions, driving node reconciliation loops, and exposing the HTTP `/v1` API [README.md:49]().

### node
A worker daemon running on a host machine that executes sandboxes using `runsc` [README.md:25](), manages host networking and namespaces, enforces local memory admission control via Pressure Stall Information (PSI), and reports observed state to the master via long-polling [`crates/sandstorm-core/src/proto.rs:84-135`]().

### pool
A logical grouping of nodes sharing compatible hardware features or workload targets [docs/API.md:94](). Nodes are assigned to a pool upon registration or configuration.

### derived pool
An automatically managed sub-pool created when a node's hardware fingerprint [crates/sandstorm-core/src/proto.rs:19]() differs from its requested pool base, forming a distinct compatibility domain `<pool>#<fp8>` [docs/API.md:101]().

### pairing code
A secure mutual authentication token consisting of a certificate SHA-256 fingerprint concatenated with a secret (`<certificate SHA-256>.<secret>`), written locally by the node to `/var/lib/sandstorm/pki/node/pairing-code` [docs/API.md:92,104](). The master pins the node certificate using the first component and presents the second component to establish authenticated communication without requiring inbound ports on the node [proto.rs:1-6]().

### store lock
Concurrency control mechanism protecting the master's SQLite state transitions. Measured in metrics via `sandstorm_store_lock_wait_seconds` and `sandstorm_store_lock_held_seconds` [docs/API.md:50]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    CLI["sandstormd binary"] --> MasterModule["master/ module (api.rs, drive.rs)"]
    CLI --> NodeModule["node/ module (runtime.rs, gateway.rs)"]
    MasterModule --> SQLiteStore["SQLite State Store"]
    NodeModule --> RunscRuntime["runsc gVisor Runtime"]
```
*Figure 1: Control plane topology mapping sandstormd entry points to core modules.*

Sources: [README.md:52](), [crates/sandstorm-core/src/proto.rs:1-135](), [docs/API.md:50-104]()

---

## Sandbox Lifecycle & Tiers

### tiers
The four operational states governing sandbox resource consumption and latency [README.md:40-48]():
- **hot**: Actively running and consuming physical RAM and CPU [docs/density-v0.6.md:40]().
- **frozen**: Paused in-place via `cgroup.freeze` with idle memory pages compressed into `zswap` [docs/density-v0.6.md:41]().
- **snapshot**: Checkpointed to node-local disk with its network namespace released [README.md:46]().
- **detached**: Only persistent volume data remains on disk; state must cold-boot [README.md:47]().

### PSI (Pressure Stall Information)
Kernel-level resource pressure metrics (`pressure_some_avg10`) tracked by node agents to drive admission control and prevent host lockup under memory contention [crates/sandstorm-core/src/proto.rs:92](), [docs/density-v0.6.md:88]().

### zswap
A Linux kernel compressed RAM cache layer used by the frozen tier to squeeze idle sandbox memory pages before writing full snapshots to disk [README.md:45](), [docs/density-v0.6.md:41]().

### gateway
The node-local proxy server responsible for intercepting inbound connections destined for sandboxes, triggering wake operations on demand, and forwarding traffic [README.md:50](), [crates/sandstorm-core/src/proto.rs:104]().

### wake-on-traffic
The asynchronous restoration mechanism where an incoming packet hitting the node's gateway triggers an immediate state transition from frozen/snapshot back to hot, bypassing the master control plane for minimal latency [crates/sandstorm-core/src/proto.rs:104-112]().

### warm template
An optional, pre-booted application memory template used during sandbox creation to bypass heavy initialization phases (such as interpreter startup and dependency imports), reducing cold-start latency [README.md:96]().

```mermaid
graph TD
    subcode["Lifecycle & Traffic Space"]
    IncomingReq["HTTP Request to Gateway"] --> GatewayAction["gateway.rs intercept"]
    GatewayAction --> WakeTrigger["proto.rs traffic notification"]
    WakeTrigger --> TierTransition["runtime.rs restore hot tier"]
```
*Figure 2: Wake-on-traffic execution path from gateway intercept to runtime restoration.*

Sources: [README.md:40-50](), [docs/density-v0.6.md:40-88](), [crates/sandstorm-core/src/proto.rs:104-112]()

---

## Storage, Snapshots & Hub

### snapshot chain
An ordered lineage of dependent snapshots (`root → head`) tracking incremental modifications across parent-child generations [docs/HUB.md:91-136]().

### compaction
The process of collapsing or pruning intermediate snapshot chain links to reclaim disk space while maintaining child restoration integrity [docs/API.md:177]().

### hub pack
A zstd-compressed tarball archive (`.sandstorm-snapshot.tar.zst`) containing snapshot metadata (`snapshot.json`), memory state (`memory.bin`), VM state, and manifest files for distribution via the Sandstorm Hub registry [docs/HUB.md:52-67]().

### rootfs sidecar
A content-addressed `.rootfs.zst` archive placed alongside a hub pack that encapsulates external root filesystems (e.g., `/var/cache/sandstorm/<image>.ext4`), enabling isolated download caching and secure path validation [docs/HUB.md:70-89]().

Sources: [docs/HUB.md:50-136](), [docs/API.md:177-194]()

---

## Forking, Memory & Virtualization

### diff/live fork
Copy-on-write branching semantics enabling child sandboxes to be spawned instantaneously from an existing hot or snapshotted parent state without duplicating static memory [docs/HUB.md:43-48]().

### UFFD_WP (Userfaultfd Write-Protect)
A Linux kernel feature utilized by the `sandstorm-uffd` crate (`wp_snapshot.rs`, `raw.rs`, `probe.rs`) to track dirty memory pages and implement live-fork copy-on-write mechanics.

### memfd
An anonymous memory file descriptor (`memfd_create`) used by virtualization backends (`vmm/memfd.rs`) to allocate shared guest memory regions that support zero-copy snapshotting and fork-on-write operations.

### netns (Network Namespace)
Linux network namespace isolation providing each sandbox with its own dedicated network stack, virtual ethernet interface (`veth`), and IP address assignment [docs/density-v0.6.md:3,144]().

### runsc
The OCI-compliant gVisor container runtime wrapper invoked by node agents (`node/runtime.rs`) to provide application-kernel sandboxing without requiring nested virtualization or KVM [README.md:25](), [docs/density-v0.6.md:11]().

Sources: [docs/HUB.md:43-48](), [docs/density-v0.6.md:3-144]()