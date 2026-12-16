# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [DESIGN.md](DESIGN.md)
- [README-zh.md](README-zh.md)
- [README.md](README.md)
- [docs/RUNBOOK.md](docs/RUNBOOK.md)
- [docs/logo-dark.svg](docs/logo-dark.svg)
- [docs/logo-mark.svg](docs/logo-mark.svg)
- [docs/logo.svg](docs/logo.svg)
- [scripts/dev/cross-machine.sh](scripts/dev/cross-machine.sh)
- [sdk/python/pyproject.toml](sdk/python/pyproject.toml)

</details>



Sandstorm is a fork-on-write sandbox and microVM fleet primitive designed for high-density, oversold execution environments such as AI agent runtimes and code interpreters [README.md:25] [sdk/python/pyproject.toml:8]. Most sandboxes sit idle; Sandstorm addresses this by pausing idle sandboxes, checkpointing them to disk, and restoring them instantly upon incoming traffic [README.md:25]. This allows a single host to maintain orders of magnitude more sandboxes than it could keep active in memory simultaneously [README.md:25, README.md:73].

---

## 1. High-Level Topology & Components

Sandstorm operates via a single unified binary, `sandstormd`, which acts as the master control plane, node agent, and web admin panel depending on invocation flags [README.md:52, CHANGELOG.md:11]. The architecture spans a centralized master coordinating state in SQLite and multiple node agents communicating over mutual TLS (mTLS) [README.md:49, CHANGELOG.md:121].

```mermaid
flowchart TD
    subgraph ControlPlane["Master Control Plane"]
        Master["sandstormd serve --master<br/>crates/sandstorm-core/src/master/"]
        DB["SQLite State Store<br/>state.db"]
        Master --- DB
    end

    subgraph NodeFleet["Node Fleet"]
        Node1["sandstormd serve --node<br/>crates/sandstorm-core/src/node/"]
        Node2["sandstormd serve --node<br/>crates/sandstorm-core/src/node/"]
    end

    subgraph Backends["Execution Backends"]
        gVisor["gVisor runsc<br/>sandbox runtime"]
        VMM["Firecracker sandstorm-vmm<br/>crates/sandstorm-vmm/"]
    end

    Master -. "mTLS /v1/nodes" .- Node1
    Master -. "mTLS /v1/nodes" .- Node2
    Node1 --> gVisor
    Node1 -. "optional" .- VMM

    classDef default fill:#ffffff,stroke:#333333,color:#333333;
    class ControlPlane,NodeFleet,Backends default;
```
*Sources: [README.md:49-52](), [CHANGELOG.md:11-18](), [Cargo.toml:3-7](), [scripts/dev/cross-machine.sh:43-74]()*

- **Master Control Plane**: Manages desired state, scheduling, node pairing, and the HTTP `/v1` API surface [README.md:49].
- **Node Agent**: Runs locally on managed hosts, provisioning network namespaces, managing local memory pressure, and executing container workloads [README.md:50-51].
- **Backends**: Sandstorm primarily utilizes [gVisor](https://gvisor.dev) (`runsc`) for container sandboxing with dedicated network namespaces [README.md:20, README.md:25], alongside an optional KVM/Firecracker backend (`sandstorm-vmm`) [Cargo.toml:5, DESIGN.md:44-57].

Sources: [README.md:20-52](), [CHANGELOG.md:11-18](), [Cargo.toml:3-7]()

---

## 2. Sandbox Tiering System

To achieve high density, Sandstorm implements a four-tier lifecycle model [README.md:40]. Sandboxes automatically drop tiers as they remain idle, and any incoming network request immediately triggers a restoration to the `hot` tier [README.md:25, README.md:40].

```mermaid
flowchart LR
    Hot["Hot<br/>(running, memory resident)"] -->|Idle timeout| Frozen["Frozen<br/>(cgroup.freeze, zswap)"]
    Frozen -->|Extended idle| Snapshot["Snapshot<br/>(disk checkpoint, netns released)"]
    Snapshot -->|Volume retention| Detached["Detached<br/>(cold start only)"]
    
    Snapshot -->|Wake-on-Traffic| Hot
    Frozen -->|Wake-on-Traffic| Hot
    Detached -->|Explicit load| Hot

    classDef default fill:#ffffff,stroke:#333333,color:#333333;
    class Hot,Frozen,Snapshot,Detached default;
```
*Sources: [README.md:40-48]*

- **Hot**: Fully executing container/microVM with active CPU and memory allocation [README.md:44].
- **Frozen**: Paused in place via `cgroup.freeze`, with idle memory pages compressed into `zswap` [README.md:45].
- **Snapshot**: Checkpointed to the node's local disk, releasing its network namespace while preserving volume state [README.md:46].
- **Detached**: Only the persistent data volume remains [README.md:47].

Sources: [README.md:40-48]()

---

## 3. SDKs and External Interfaces

Sandstorm exposes its functionality through a RESTful HTTP `/v1` API and official client SDKs [CHANGELOG.md:17, README-zh.md:143]:

- **Python SDK**: Published as `sandstorm-sdk` on PyPI (imported as `sandstorm`) [CHANGELOG.md:17, sdk/python/pyproject.toml:6].
- **TypeScript SDK**: Published as `@deeplethe/sandstorm` on npm [CHANGELOG.md:17].
- **MCP Server**: Model Context Protocol bindings (`sandstorm-mcp`) for AI agent integrations [CHANGELOG.md:17].

Sources: [CHANGELOG.md:17](), [sdk/python/pyproject.toml:1-13]()

---

## 4. Child Documentation Pages

For detailed guides, implementation specifics, and historical architecture, refer to the following child pages:

- **1.1 Getting Started & Quickstart**: Build `sandstormd`, run master and node locally, seed templates, verify sandboxes, and inspect demo assets [README.md:114-144].
- **1.2 Project History & Roadmap**: Evolution from `forkd` to Sandstorm, versioned design documents (`v0.3`–`v0.6`), roadmaps, and comparisons with alternative sandbox technologies [README.md:147, CHANGELOG.md:3-30].

Sources: [README.md:114-147](), [CHANGELOG.md:3-30]()

---

# Page: Getting Started & Quickstart

# Getting Started & Quickstart

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-zh.md](README-zh.md)
- [README.md](README.md)
- [docs/assets/demo-en-runner.sh](docs/assets/demo-en-runner.sh)
- [docs/assets/demo-en.cast](docs/assets/demo-en.cast)
- [docs/assets/demo-zh-runner.sh](docs/assets/demo-zh-runner.sh)
- [docs/assets/demo-zh.cast](docs/assets/demo-zh.cast)
- [docs/assets/quickstart-fork-100.cast](docs/assets/quickstart-fork-100.cast)
- [docs/assets/quickstart-fork-100.gif](docs/assets/quickstart-fork-100.gif)
- [docs/logo-dark.svg](docs/logo-dark.svg)
- [docs/logo-mark.svg](docs/logo-mark.svg)
- [docs/logo.svg](docs/logo.svg)

</details>



## Purpose and Scope
This page covers the end-to-end process of building, running, seeding, and verifying the `sandstorm` daemon (`sandstormd`) and its associated fleet operations. It bridges user-facing commands with core code entities, detailing how local development instances are brought up, how templates are registered, how sandboxes are verified, and how terminal demo assets (`.cast` files and runners) illustrate fork-on-write sandbox operations.

Sources: `README.md:114-144`()

---

## Prerequisites & Environment Setup
Before building or running `sandstormd`, ensure the target host meets the strict isolation and runtime dependencies:
- **Operating System:** Linux with `cgroup v2` enabled.
- **Runtime Dependencies:** `runsc` (gVisor) must be installed and available in your `PATH`.
- **Build Toolchain:** Stable Rust toolchain (`cargo` / `rustc`).

Sources: `README.md:116-117`()

---

## Building `sandstorm` Core
The core control plane and node agent are compiled from the `sandstorm-core` workspace package via Cargo:

```bash
git clone https://github.com/deeplethe/sandstorm.git && cd sandstorm
cargo build --release -p sandstorm-core
```

This compiles the unified `sandstormd` binary into `./target/release/sandstormd`.

Sources: `README.md:119-122`()

---

## Running Master & Node Locally
You can run both the master control plane and the node agent inside a single unified process using the `serve` subcommand:

```bash
sudo ./target/release/sandstormd serve --master --node
```

### Local Control Plane Interaction & Code Mapping
```mermaid
graph TD
  A["User Command: sandstormd serve"] --> B["Binary Entry: main()"]
  B --> C["Subcommand Handler: serve_command()"]
  C --> D["Master Plane: master::api::start_server()"]
  C --> E["Node Agent: node::runtime::init_runtime()"]
  D --> F["SQLite DB State Store"]
  E --> G["gVisor Runtime: runsc"]

  subgraph "Code Entity Space"
    B
    C
    D
    E
    F
    G
  end
```
*Figure 1: Control plane initialization mapping CLI invocation to internal subsystem entry points.*

- **Web Panel & API:** Accessible at `https://127.0.0.1:8080`.
- **Authentication Token:** Automatically generated and stored at `/var/lib/sandstorm/pki/api-token`.

Sources: `README.md:121-124`(), `README-zh.md:118-124`()

Sources: `README.md:121-124`()

---

## Seeding Templates & Verifying Sandboxes
Sandboxes are instantiated from registered templates (combining an OCI spec and a rootfs). You can register templates via the HTTP API or using helper scripts:

1. **Register a Template:** Issue a `POST /v1/templates` request containing the OCI specification and rootfs pointer.
2. **Seed Nodes:** Use the helper script to distribute and seed templates across node runtimes:
   ```bash
   scripts/fleet.sh seed
   ```
3. **Verify Execution:** Spin up an ephemeral test sandbox to validate runtime functionality.

Sources: `README.md:124-125`()

---

## Multi-Machine Fleet Operations
For multi-node deployments, `scripts/fleet.sh` orchestrates provisioning over SSH, while nodes behind NAT can actively dial the master using pairing codes.

### Fleet Provisioning & Pairing Pipeline
```mermaid
graph TD
  A["CLI Runner: scripts/fleet.sh up"] --> B["SSH Connect: m1 & nodes"]
  B --> C["Node Initialization: SANDSTORM_LISTEN=0.0.0.0:80"]
  C --> D["File Generation: /var/lib/sandstorm/pki/node/pairing-code"]
  D --> E["Manual/Scripted Pairing API Call"]
  E --> F["Master Endpoint: POST /v1/nodes"]

  subgraph "Code Entity Space"
    A
    B
    C
    D
    E
    F
  end
```
*Figure 2: Fleet bootstrap workflow linking deployment scripts to node pairing mechanics.*

To manually register a pre-installed node listening on `0.0.0.0:80` with its pairing code:

```bash
curl --cacert ca.pem -H "Authorization: Bearer $SANDSTORM_TOKEN" \
  https://master:8080/v1/nodes -d '{"address": "10.0.0.5", "pairing_code": "<pairing-code>"}'
```

> **Security Warning:** The pairing code stored at `/var/lib/sandstorm/pki/node/pairing-code` remains constant across reboots and grants administrative control over the node. Treat it with the same confidentiality as a root password.

Sources: `README.md:127-141`()

---

## Demo Assets, Casts & Agent Branching
The repository includes terminal recording casts (`.cast` files) and interactive shell runners that demonstrate fork-on-write microVM operations and snapshot restoration speeds (such as 153 ms pause-window benchmarks for LangGraph agents).

- **Terminal Casts:** Located in `docs/assets/` (e.g., `docs/assets/quickstart-fork-100.cast` and `docs/assets/demo-en.cast`).
- **Demo Runners:** Executable bash scripts such as `docs/assets/demo-en-runner.sh` stream terminal sessions char-by-char to illustrate agent branching workflows.

Sources: `docs/assets/quickstart-fork-100.cast:1-8`(), `docs/assets/demo-en-runner.sh:1-30`()

---

# Page: Project History & Roadmap

# Project History & Roadmap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [ROADMAP.md](ROADMAP.md)
- [docs/COMPARISON.md](docs/COMPARISON.md)
- [docs/INTEGRATION-BOXLITE.md](docs/INTEGRATION-BOXLITE.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [docs/assets/doctor-14pass.webp](docs/assets/doctor-14pass.webp)
- [docs/design/userfaultfd.md](docs/design/userfaultfd.md)
- [docs/posts/2026-05-19-v0.3-shipped.md](docs/posts/2026-05-19-v0.3-shipped.md)
- [recipes/playwright-browser/README.md](recipes/playwright-browser/README.md)
- [recipes/playwright-browser/build.sh](recipes/playwright-browser/build.sh)
- [rootfs-init/tests/README.md](rootfs-init/tests/README.md)
- [rootfs-init/tests/e2e-playwright.sh](rootfs-init/tests/e2e-playwright.sh)
- [rootfs-init/tests/fake-warmup.py](rootfs-init/tests/fake-warmup.py)
- [rootfs-init/tests/smoke-sdk.py](rootfs-init/tests/smoke-sdk.py)
- [rootfs-init/tests/smoke-test.sh](rootfs-init/tests/smoke-test.sh)
- [scripts/dev/cross-machine.sh](scripts/dev/cross-machine.sh)
- [sdk/python/pyproject.toml](sdk/python/pyproject.toml)

</details>



## Purpose and Scope
This page documents the evolutionary history of the Sandstorm codebase—tracing its transition from the early `forkd` prototype to the current `sandstorm` microVM fleet primitive (`Cargo.toml:15-15` [Cargo.toml:1-19]()). It covers versioned architectural designs (`v0.3` through `v0.6`), active engineering roadmaps, milestone planning (`M1`–`M3`), and comparative analyses with alternative sandbox frameworks such as Boxlite.

---

## 1. Evolution: From `forkd` to `sandstorm`

The project originated under the name `forkd` and transitioned to `sandstorm` without a backward-compatibility shim [CHANGELOG.md:7-19](). This migration renamed binaries (`forkd-serve` to `sandstormd`), crates (`sandstorm-core`, `sandstorm-vmm`, `sandstorm-cli`, `sandstorm-uffd`), environment variables (`SANDSTORM_*`), system paths (`/var/lib/sandstorm`, `/etc/sandstorm`), iptables chains (`SANDSTORM-COLD`), and interface naming prefixes (`sst`) [CHANGELOG.md:7-20]().

Key operational reliability fixes introduced during this evolution include:
* **Memory-Pressure Handling & Wakes:** Under high concurrency, nodes low on memory previously rejected incoming sandbox creation or wake requests. Sandstorm introduces a non-blocking wake queue where background evictions free up slots before refuse-on-pressure triggers, governed by `--wake-max-psi` and `--wake-budget-ms` [CHANGELOG.md:59-113]().
* **Crash Cleanup & Orphaned Interfaces:** Sandboxes killed by the OOM killer or unexpected crashes previously left stale network namespaces and `veth` pairs behind. The node agent now reclaims resources for sandboxes inactive for over a minute, preventing duplicate IP address allocations [CHANGELOG.md:45-56]().

```mermaid
graph TD
    subgraph "Legacy Space (forkd)"
      A["forkd-serve"] --> B["FORKD-COLD"]
      B --> C["/var/lib/forkd"]
    end
    subgraph "Sandstorm Code Entity Space"
      D["sandstormd::serve()"] --> E["sand_net::install_rules()"]
      E --> F["SANDSTORM-COLD"]
      F --> G["/var/lib/sandstorm"]
      H["sandstorm_core::node::runtime"] --> I["MemoryBackend::MemfdShared"]
    end
    A -.->|Rename & Refactor| D
    B -.->|iptables migration| F
    C -.->|Path update| G
```
*Sources: [CHANGELOG.md:7-30](), [Cargo.toml:1-12]*

---

## 2. Versioned Design Architecture & Evolution (`v0.3`–`v0.6`)

The architecture matured through distinct design phases targeting source-pause windows, memory efficiency, and multi-node coordination.

### Version 0.3: Differential Snapshots
To address the multi-second source pause incurred by writing complete memory images (`memory.bin`), `v0.3` introduced differential snapshots (`"diff": true`) [docs/ROADMAP.md:85-90](). By utilizing Firecracker's native dirty page tracking, the source-pause window dropped significantly:
* **Idle Source Ceiling:** From `29.3 s` down to `205 ms` (`143×` speedup) on 4 GiB SSD storage [docs/posts/2026-05-19-v0.3-shipped.md:41-48]().
* **Active Agent Workloads:** Typical agent working sets (30–300 MiB dirty memory) achieve a `6–15×` pause reduction [docs/ROADMAP.md:87-87]().

### Version 0.4: Userfaultfd & Write-Protection (`UFFDIO_WRITEPROTECT`)
While differential snapshots improved pause times, `v0.4` explored userfaultfd-mediated live-fork semantics to handle extremely large memory footprints without pausing execution [docs/design/userfaultfd.md:83-87](). The resulting architecture utilizes `MemoryBackend::MemfdShared` paired with `sandstorm_uffd::wp_snapshot::WpBranch` [docs/design/userfaultfd.md:7-13]().

```mermaid
graph TD
    subgraph "sandstorm_uffd::wp_snapshot"
      A["WpBranch::init()"] --> B["memfd_create()"]
      B --> C["uffd = Userfaultfd::new()"]
      C --> D["UFFDIO_WRITEPROTECT"]
    end
    subgraph "sandstorm_vmm"
      E["MemoryBackend::MemfdShared"] --> F["vm.snapshot_to()"]
      F --> G["Diff Snapshot Pipeline"]
    end
    D --> E
```
*Sources: [docs/ROADMAP.md:75-84](), [docs/design/userfaultfd.md:7-82]*

---

## 3. Roadmap & Milestones (`M1`–`M3`)

Project planning is structured into macro milestones designed to expand ecosystem adoption, technical depth, and production readiness.

| Milestone | Focus Area | Core Deliverables | Status |
| :--- | :--- | :--- | :--- |
| **M1** | Ecosystem & Distribution | Playwright browser recipes, Snapshot Hub (`registry.json`), `sandstorm pull` CLI verbs | **Shipped** [ROADMAP.md:11-84]() |
| **M2** | Technical Depth | Differential snapshot chains (`M2.1`), Time-travel agent branching (`M2.2`) | **In Progress** [ROADMAP.md:99-138]() |
| **M3** | Production Hardening | Default-deny egress, resource quotas (`cpu.max`, `io.max`), multi-node scheduling | **Planned** [ROADMAP.md:142-151]() |

```mermaid
graph LR
    subgraph "Milestone Track"
      M1["M1: Snapshot Hub & Playwright"] --> M2["M2: Diff Chains & Branching"]
      M2 --> M3["M3: Production Fleet & Quotas"]
    end
    subgraph "Code Entities"
      M1 --> E1["sandstorm_cli::hub"]
      M2 --> E2["sandstorm_vmm::chain"]
      M3 --> E3["sandstorm_core::node::net"]
    end
```
*Sources: [ROADMAP.md:11-151]()*

---

## 4. Sandbox Product Comparisons

Sandstorm occupies a distinct niche compared to alternative isolation runtimes like Boxlite, Modal, or standard container engines, prioritizing a fast fork-on-write microVM primitive over library-embedded container abstractions.

| Metric | Sandstorm | Boxlite | Modal |
| :--- | :--- | :--- | :--- |
| **Primary VMM** | Firecracker [docs/INTEGRATION-BOXLITE.md:16-16]() | libkrun [docs/INTEGRATION-BOXLITE.md:16-16]() | Custom Cloud Hypervisor |
| **Daemon Model** | Long-lived daemon (`sandstormd`) [CHANGELOG.md:11-14]() | Embeddable library (no daemon) [docs/INTEGRATION-BOXLITE.md:15-15]() | Managed Cloud Control Plane |
| **Fork Primitive** | Native `POST /v1/sandboxes/:id/branch` [docs/INTEGRATION-BOXLITE.md:18-18]() | Not in public main [docs/INTEGRATION-BOXLITE.md:20-20]() | Proprietary Cloud API |
| **Memory CoW** | mmap `MAP_PRIVATE` + Diff Snapshots [docs/INTEGRATION-BOXLITE.md:40-43]() | libkrun container-in-VM [docs/INTEGRATION-BOXLITE.md:41-42]() | Shared Kernel Page Cache |

```mermaid
graph TD
    subgraph "Runtime Comparison Space"
      A["Sandstorm Daemon"] --> B["sandstorm_core::master::drive"]
      B --> C["Firecracker MicroVM"]
      D["Boxlite Library"] --> E["libkrun-sys"]
      E --> F["Embedded KVM Box"]
    end
    style A stroke-dasharray: 5 5
    style D stroke-dasharray: 5 5
```
*Sources: [docs/INTEGRATION-BOXLITE.md:12-25](), [crates/sandstorm-core/src/master/drive.rs:1-50]*

---

# Page: Core Daemon Architecture (sandstorm-core)

# Core Daemon Architecture (sandstorm-core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/sandstorm-core/src/main.rs](crates/sandstorm-core/src/main.rs)
- [crates/sandstorm-core/src/node/gateway.rs](crates/sandstorm-core/src/node/gateway.rs)
- [crates/sandstorm-core/src/node/mod.rs](crates/sandstorm-core/src/node/mod.rs)
- [crates/sandstorm-core/src/node/wake.rs](crates/sandstorm-core/src/node/wake.rs)
- [crates/sandstorm-core/src/proto.rs](crates/sandstorm-core/src/proto.rs)
- [crates/sandstorm-core/src/state.rs](crates/sandstorm-core/src/state.rs)

</details>



The `sandstorm-core` library powers the `sandstormd` binary, which provides a unified daemon capable of operating as a master control plane, a node agent, or both simultaneously within a single process [crates/sandstorm-core/src/main.rs:1-35](). 

This page provides a high-level architectural overview of the daemon's core subsystems: the master control plane, the node agent, sandbox runtimes, security layers, and integration test infrastructure.

---

## Architecture Overview

```mermaid
graph TD
    subgraph "sandstormd Binary [crates/sandstorm-core/src/main.rs]"
        CLI["Cli (serve / node-token / nodes)"] --> Serve["ServeArgs [crates/sandstorm-core/src/main.rs:37-46]"]
        
        Serve --> Master["Master Control Plane [crates/sandstorm-core/src/master/]"]
        Serve --> Node["Node Agent [crates/sandstorm-core/src/node/]"]
        
        Master --> Store["Store [crates/sandstorm-core/src/state.rs:119-122]"]
        Node --> Runtime["Runtime [crates/sandstorm-core/src/node/runtime.rs]"]
        Node --> Gateway["Gateway [crates/sandstorm-core/src/node/gateway.rs:119-122]"]
        Node --> Wake["Wakeups [crates/sandstorm-core/src/node/wake.rs:106-134]"]
    end

    Master -- "mTLS / SyncRequest [crates/sandstorm-core/src/proto.rs:57-67]" --> Node
```
*Sources: crates/sandstorm-core/src/main.rs:1-173, crates/sandstorm-core/src/state.rs:119-122, crates/sandstorm-core/src/node/mod.rs:1-34, crates/sandstorm-core/src/proto.rs:57-67*

---

## 2.1. Master Control Plane

The master control plane governs fleet-wide desired state, exposing an HTTP REST and synchronization interface for nodes and external clients. It relies on a SQLite-backed store (`Store`) to persist desired states (such as active sandboxes, node registrations, and snapshot tags) rather than untrusted observed node states [crates/sandstorm-core/src/state.rs:1-13]().

Key responsibilities managed by the `master/` modules include:
- **API Surface (`api.rs`)**: HTTP routes for provisioning, listing, and controlling sandboxes.
- **Reconciliation (`drive.rs`)**: Continuously reconciles desired states against periodic node reports (`PollRequest`) [crates/sandstorm-core/src/proto.rs:84-135]().
- **Tiering Decisions (`demote.rs`)**: Evaluates idle thresholds to shift sandboxes across Hot, Frozen, Snapshot, and Detached tiers.
- **Metrics & Series (`metrics.rs`, `series.rs`)**: Exposes Prometheus-compatible endpoints (`sandstorm_node_feature`, etc.) [crates/sandstorm-core/src/proto.rs:124-126].

For comprehensive implementation details, see [Master Control Plane](#2.1).

*Sources: crates/sandstorm-core/src/state.rs:1-181, crates/sandstorm-core/src/proto.rs:84-135*

---

## 2.2. Node Agent & Runtime

The node agent runs locally on sandbox host nodes, interacting directly with the `runsc` (gVisor) sandbox runtime to execute, snapshot, restore, and teardown container bundles [crates/sandstorm-core/src/node/mod.rs:1-34](). Communication with the master can occur via either a pull-based polling model (`agent.rs`) or an inbound listen model (`serve_listen`) [crates/sandstorm-core/src/node/mod.rs:1-12]().

```mermaid
graph TD
    subgraph "Node Agent [crates/sandstorm-core/src/node/mod.rs]"
        Poll["PollRequest [crates/sandstorm-core/src/proto.rs:84-135]"] --> Agent["agent.rs"]
        Agent --> Runtime["runtime.rs (runsc)"]
        Agent --> Net["net.rs (veth / netns)"]
        Agent --> Reclaim["reclaim.rs (zswap / zram)"]
        
        Gateway["gateway.rs"] --> Wake["wake.rs (Wakeups)"]
        Wake --> Runtime
    end
```
*Sources: crates/sandstorm-core/src/node/mod.rs:1-34, crates/sandstorm-core/src/proto.rs:84-135, crates/sandstorm-core/src/node/wake.rs:106-134*

For full technical specifications, see [Node Agent & Runtime](#2.2).

### 2.2.1. Gateway & Wake-on-Traffic

The node-level gateway (`gateway.rs`) exposes proxy ports for sandboxes and validates access tokens (`x-sandstorm-sandbox-token`) [crates/sandstorm-core/src/node/gateway.rs:1-54](). In accordance with RFC §15.5, wake operations never pass through the master control plane [crates/sandstorm-core/src/node/wake.rs:1-14](). When a request hits a cold or frozen sandbox, the gateway catches connection refusals, triggers local restoration via `Wakeups`, and forwards the traffic once hot [crates/sandstorm-core/src/node/wake.rs:106-134](). Responses include the `x-sandstorm-woke-ms` header to signal cold start durations [crates/sandstorm-core/src/node/gateway.rs:52-54].

*Sources: crates/sandstorm-core/src/node/gateway.rs:1-69, crates/sandstorm-core/src/node/wake.rs:1-134*

### 2.2.2. Networking & Namespaces

Network isolation is handled via `net.rs`, which provisions per-sandbox network namespaces, virtual Ethernet (`veth`) pairs, and `iptables` rules [crates/sandstorm-core/src/node/net.rs](). Each sandbox receives a dedicated `/30` subnet block allocated from the node's configured base network range [crates/sandstorm-core/src/main.rs:139-142], ensuring complete L2/L3 isolation between peer sandboxes on the same host.

*Sources: crates/sandstorm-core/src/main.rs:139-142, crates/sandstorm-core/src/node/net.rs:*

### 2.2.3. Memory Tiers & Reclaim

To achieve high tenant density, the agent manages memory pressure using Pressure Stall Information (PSI) signals and free memory floors (`admit_min_free_mib`, `admit_max_psi`) [crates/sandstorm-core/src/node/mod.rs:120-138](). The `reclaim.rs` module leverages kernel features like `zswap` and `zram` to compress idle container memory footprints without entirely evicting them to disk storage [crates/sandstorm-core/src/main.rs:167-172].

*Sources: crates/sandstorm-core/src/main.rs:144-172, crates/sandstorm-core/src/node/mod.rs:120-138*

---

## 2.3. Security, Identity & mTLS

Security across the daemon architecture is enforced via mutual TLS (mTLS) authentication between masters and nodes, alongside bearer tokens for HTTP endpoints [crates/sandstorm-core/src/main.rs:115-135](). 

- **Identity (`identity.rs`)**: Manages cryptographic identifiers, random token generation [crates/sandstorm-core/src/identity.rs](), and pairing codes.
- **Transport Security (`tls.rs`)**: Configures secure certificate authorities, fingerprint pinning, and client certificate verification.
- **Audit Logging (`audit.rs`)**: Tracks administrative mutations, node revocations, and authentication failures.

For further details, see [Security, Identity & mTLS](#2.3).

*Sources: crates/sandstorm-core/src/main.rs:115-135, crates/sandstorm-core/src/identity.rs:*

---

## 2.4. Core Integration Tests

The integration test suite under `crates/sandstorm-core/tests/` verifies end-to-end master-agent interactions, synchronization flows, and error handling. Key test scenarios include:
- **`listen_mode.rs`**: Validates agent connection patterns where the master dials listening nodes.
- **`master_api.rs`**: Tests control plane HTTP endpoints, authentication, and state transitions.
- **Shell-based e2e scripts**: Automated multi-node setups (`two-nodes.sh`, `v05-e2e.sh`, `panel.sh`) simulating fleet operations.

For a complete breakdown of testing strategies, see [Core Integration Tests](#2.4).

*Sources: crates/sandstorm-core/tests/*

---

# Page: Master Control Plane

# Master Control Plane

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/fleet/apps.sh](bench/fleet/apps.sh)
- [bench/fleet/apps/srv.py](bench/fleet/apps/srv.py)
- [bench/fleet/apps/web.py](bench/fleet/apps/web.py)
- [bench/fleet/baselines.py](bench/fleet/baselines.py)
- [bench/fleet/suite-master.sh](bench/fleet/suite-master.sh)
- [bench/fleet/suite-node.sh](bench/fleet/suite-node.sh)
- [bench/fleet/summary.py](bench/fleet/summary.py)
- [bench/fleet/workloads.py](bench/fleet/workloads.py)
- [crates/sandstorm-core/src/master/api.rs](crates/sandstorm-core/src/master/api.rs)
- [crates/sandstorm-core/src/master/drive.rs](crates/sandstorm-core/src/master/drive.rs)
- [crates/sandstorm-core/src/master/metrics.rs](crates/sandstorm-core/src/master/metrics.rs)
- [crates/sandstorm-core/src/state.rs](crates/sandstorm-core/src/state.rs)

</details>



The Master Control Plane is the core orchestration hub of Sandstorm, implemented within the `master/` and root modules of `sandstorm-core`. It exposes an HTTP REST API for clients and node agents, coordinates node reconciliation, enforces admission control policies based on memory and pressure metrics, manages sandbox tier transitions, and exposes Prometheus telemetry alongside an embedded HTML console UI.

---

## SQLite State Store Architecture (`state.rs`)

The state store acts as the authoritative source of *desired* state for the Sandstorm fleet. Its architecture is governed by two core design principles established to prevent cascading failures during control plane restarts:

1. **The database holds what we WANT, not what we observed:** Actual sandbox and node run states are queried directly from node agents during periodic reports. The controller never relies on an internal cache to kill or mutate sandboxes [crates/sandstorm-core/src/state.rs:1-8]().
2. **A restart adopts, it never reconciles by killing:** When the master daemon restarts, it re-adopts existing nodes and sandboxes rather than tearing them down, leveraging systemd scopes on nodes for process isolation [crates/sandstorm-core/src/state.rs:9-13]().

The store uses SQLite configured with Write-Ahead Logging (`WAL`) mode and `NORMAL` synchronous settings to maximize concurrency between database writers and the HTTP event loop without paying the latency penalty of full fsyncs per tier modification [crates/sandstorm-core/src/state.rs:140-145]().

```sql
CREATE TABLE IF NOT EXISTS nodes (
    id             TEXT PRIMARY KEY,
    pool           TEXT NOT NULL DEFAULT 'default',
    fingerprint    TEXT NOT NULL,
    max_sandboxes  INTEGER NOT NULL DEFAULT 0,
    last_seen_at   INTEGER NOT NULL,
    connected      INTEGER NOT NULL DEFAULT 0,
    free_mib       INTEGER NOT NULL DEFAULT 0,
    psi_some_avg10 REAL NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS sandboxes (
    id             TEXT PRIMARY KEY,
    node_id        TEXT NOT NULL,
    pool           TEXT NOT NULL DEFAULT 'default',
    template       TEXT NOT NULL,
    tier           TEXT NOT NULL,
    token          TEXT NOT NULL,
    volume         TEXT,
    port           INTEGER,
    created_at     INTEGER NOT NULL,
    last_active_at INTEGER NOT NULL,
    last_error     TEXT,
    error_attempts INTEGER NOT NULL DEFAULT 0,
    net_index      INTEGER,
    ip             TEXT,
    from_tag       TEXT,
    memory_limit_mib INTEGER
);
```

Sources: [crates/sandstorm-core/src/state.rs:1-181]()

---

## HTTP Surface & Admission Control (`api.rs`)

The master API surface is served via Axum (`crates/sandstorm-core/src/master/api.rs:4-8]`). State is shared globally across request handlers using the `MasterState` structure, which wraps the SQLite `Store` behind a lock guard pattern (`StoreGuard`) that automatically records lock hold durations into latency metrics [crates/sandstorm-core/src/master/api.rs:26-108]().

### Admission Control

To prevent fleet degradation under high load, the master runs admission checks (`Admission`) before scheduling new sandboxes onto a node [crates/sandstorm-core/src/master/api.rs:55-127](). Admission is governed by free memory thresholds and Pressure Stall Information (PSI) averages [crates/sandstorm-core/src/master/api.rs:111-127]().

```rust
pub struct Admission {
    pub min_free_mib: u64,
    pub max_psi_avg10: f64,
}
```

The `Admission::refuse()` function evaluates node constraints in a specific precedence order: sandbox caps, available memory floor, and PSI memory pressure ceilings [crates/sandstorm-core/src/master/api.rs:136-164]().

```
+-------------------------------------------------------------------------+
|                  Admission::refuse(n: &Node, load: u32)                 |
+-------------------------------------------------------------------------+
                                     |
                                     v
                        [n.max_sandboxes > 0 && load >= cap?]
                                     |
                        +------------+------------+
                        | Yes                     | No
                        v                         v
               [Refuse: At Cap]       [n.free_mib < min_free_mib?]
                                                  |
                                    +-------------+-------------+
                                    | Yes                       | No
                                    v                           v
                           [Refuse: Low Memory]       [n.psi > max_psi_avg10?]
                                                                |
                                                  +-------------+-------------+
                                                  | Yes                       | No
                                                  v                           v
                                         [Refuse: High PSI]         [Admit Sandbox]
```

Sources: [crates/sandstorm-core/src/master/api.rs:1-165]()

---

## Reconciliation and Node Driving (`drive.rs`)

Nodes can either poll the master or be actively driven by the master (when the node listens). The `drive.rs` module implements the active master-to-node synchronization loop [crates/sandstorm-core/src/master/drive.rs:1-14]().

### Synchronization Lifecycle

The master establishes TLS connections with pinned leaf certificates (`pinned_leaf_client_config`) to execute synchronization batches [crates/sandstorm-core/src/master/drive.rs:38-44]().

```
+-----------------------------------------------------------------------+
|                    drive::drive(st: St, node: AgentNode)              |
+-----------------------------------------------------------------------+
                                   |
                                   v
             +--> [sync_once(&client, &url, &secret, &batch)]
             |                     |
             |       +-------------+-------------+
             |       | Error                     | Success
             |       v                           v
             |   [Backoff & Retry]      [Iterate resp.results]
             |       ^                           |
             |       |                           v
             |       |                  [record_failures()]
             |       |                           |
             |       |                           v
             |       +------------------- [next_batch(st, report)]
```

Key functions involved in node driving include:
* `hello()`: Authenticates against `https://{address}/v1/agent/hello` using bearer tokens [crates/sandstorm-core/src/master/drive.rs:47-68]().
* `next_batch()`: Computes the cryptographic and state diff between desired and reported sandbox states [crates/sandstorm-core/src/master/drive.rs:78-82]().
* `sync_once()`: Posts command batches and retrieves health telemetry from the node agent [crates/sandstorm-core/src/master/drive.rs:97-117]().

Sources: [crates/sandstorm-core/src/master/drive.rs:1-173]()

---

## Tiering Decisions (`demote.rs`)

The master continuously evaluates sandbox activity timestamps against configured idle policies to determine lifecycle tier transitions. Sandboxes progress through four states:
1. **Hot:** Actively running in memory with an allocated network namespace and live container runtime instance.
2. **Frozen:** Paused via runtime checkpoint mechanisms to free CPU while retaining memory footprints.
3. **Snapshot:** Checkpointed to disk storage and removed from active memory to reclaim resources.
4. **Detached:** Completely torn down while preserving persistent volume attachments.

Sources: [crates/sandstorm-core/src/master/metrics.rs:39-40](), [crates/sandstorm-core/src/state.rs:35-38]()

---

## Observability, Metrics, and Time Series (`metrics.rs`, `series.rs`)

To avoid overhead from external metrics frameworks, Sandstorm implements a hand-rolled Prometheus exposition renderer and time-series collector [crates/sandstorm-core/src/master/metrics.rs:1-6]().

### Hand-Rolled Histograms

Latencies and operation durations are recorded via lockless atomic bucket increments (`Histogram`, `HistSnap`), mapping requests across exponential bucket thresholds [crates/sandstorm-core/src/master/metrics.rs:46-129]().

```rust
const BUCKETS: [f64; 14] = [
    0.0005, 0.001, 0.0025, 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0,
];

pub struct Histogram {
    buckets: [AtomicU64; BUCKETS.len()],
    sum_nanos: AtomicU64,
    count: AtomicU64,
}
```

The `metrics.rs` module renders Prometheus-compatible text strings directly from atomic states, optimizing scrapers by avoiding database table scans (`COUNT(*)`) during scrapes [crates/sandstorm-core/src/master/metrics.rs:11-18]().

Sources: [crates/sandstorm-core/src/master/metrics.rs:1-193]()

---

# Page: Node Agent & Runtime

# Node Agent & Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/sandstorm-core/src/main.rs](crates/sandstorm-core/src/main.rs)
- [crates/sandstorm-core/src/node/gateway.rs](crates/sandstorm-core/src/node/gateway.rs)
- [crates/sandstorm-core/src/node/mod.rs](crates/sandstorm-core/src/node/mod.rs)
- [crates/sandstorm-core/src/node/runtime.rs](crates/sandstorm-core/src/node/runtime.rs)
- [crates/sandstorm-core/src/node/wake.rs](crates/sandstorm-core/src/node/wake.rs)

</details>



The node agent (`sandstorm-core/src/node/`) is the local daemon component of Sandstorm responsible for executing sandbox lifecycles, enforcing memory tiers, managing network namespaces, and exposing secure HTTP proxy gateways. It interfaces directly with the gVisor container runtime (`runsc`) [crates/sandstorm-core/src/main.rs:83-89](), local cgroups, and the master control plane via either a pull-based polling loop or an inbound mTLS listen socket [crates/sandstorm-core/src/node/mod.rs:1-12]().

As a parent page, this document provides a high-level overview of the node agent subsystems. Detailed deep-dives into specific node features are available in the child pages:
- [Gateway & Wake-on-Traffic](#2.2.1) — gateway.rs port proxying, wake.rs restore path, refusal under memory pressure, x-sandstorm-woke-ms headers.
- [Networking & Namespaces](#2.2.2) — node/net.rs veth/netns/iptables management, SANDSTORM-COLD chain, netns setup/teardown scripts, host TAP.
- [Memory Tiers & Reclaim](#2.2.3) — Hot/Frozen/Snapshot/Detached tiers, reclaim.rs, zswap/zram, PSI-driven admission control, density measurements.

---

## Architecture & Sub-Modules

The node agent is structured around discrete modules that manage runtime execution, host capabilities, guest channels, and networking primitives.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Master[""MasterControlPlane""] -->|mTLSPollOrListen| Agent[""NodeAgentCore""]
        Gateway[""HTTPGatewayProxy""] -->|WakeOnTraffic| Wake[""WakeupsController""]
    end

    subgraph "CodeEntitySpace"
        Agent -->|Drives| RT[""Runtime (runtime.rs)""]
        RT -->|Executes| Runsc[""runsc (gVisor)""]
        RT -->|Configures| Net[""NetConfig (net.rs)""]
        Agent -->|Checks| Host[""HostFingerprint (host.rs)""]
        Agent -->|Manages| Bundles[""TemplateSpec (bundle.rs)""]
        Gateway -->|Exposes| Exposed[""ExposedPorts (gateway.rs)""]
    end

    Sources: ["crates/sandstorm-core/src/node/mod.rs:1-34", "crates/sandstorm-core/src/node/runtime.rs:26-94", "crates/sandstorm-core/src/node/gateway.rs:58-74"]
```

Sources: `crates/sandstorm-core/src/node/mod.rs:1-34`, `crates/sandstorm-core/src/node/runtime.rs:26-94`, `crates/sandstorm-core/src/node/gateway.rs:58-74`

---

## Sandbox Runtime & Lifecycle (`runtime.rs`)

The `Runtime` engine implements state transitions for sandboxes using gVisor's `runsc` CLI tool [crates/sandstorm-core/src/node/runtime.rs:1-15](). It handles sandbox creation, checkpointing, restoration, and freezing via cgroups.

- **Creation & Execution**: `Runtime::create` sets up OCI bundles, configures network namespaces, and spawns the sandbox daemon [crates/sandstorm-core/src/node/runtime.rs:27-42](). Because `runsc create` and `runsc start` daemonize the container process, the sandbox runs independently of the node agent process lifecycle [crates/sandstorm-core/src/node/runtime.rs:10-15]().
- **Tier Executions**: Transitions between tiers (`Hot`, `Frozen`, `Snapshot`, `Detached`) map to specific host operations:
  - `Hot` $\rightarrow$ `Frozen`: Writes `1` to `cgroup.freeze` [crates/sandstorm-core/src/node/runtime.rs:4]().
  - `Hot` $\rightarrow$ `Snapshot`: Invokes `runsc checkpoint` and deletes the active container while preserving memory state images [crates/sandstorm-core/src/node/runtime.rs:6]().
  - `Hot` $\rightarrow$ `Detached`: Archives and compresses the writable layer into storage volumes [crates/sandstorm-core/src/node/runtime.rs:8]().

```mermaid
graph LR
    Hot[""Hot Tier""] -->|cgroup.freeze=1| Frozen[""Frozen Tier""]
    Frozen -->|runsc checkpoint| Snapshot[""Snapshot Tier""]
    Snapshot -->|tar + zstd| Detached[""Detached Tier""]
    Snapshot -->|runsc restore| Hot
    Frozen -->|cgroup.freeze=0| Hot
    Detached -->|untar + cold start| Hot

    Sources: ["crates/sandstorm-core/src/node/runtime.rs:3-10"]
```

Sources: `crates/sandstorm-core/src/node/runtime.rs:3-10`

---

## Host Fingerprinting & Admission Control (`host.rs`)

Before admitting new sandboxes or executing wake routines, the node evaluates system resource availability through host telemetry and Pressure Stall Information (PSI) [crates/sandstorm-core/src/main.rs:144-165]().

- **Hardware Discovery (`host.rs`)**: Probes swap configurations, zswap/zram capabilities, and disk write speeds to automatically determine optimal compression and memory reclaim strategies [crates/sandstorm-core/src/node/host.rs:1-29]().
- **Admission Guard (`holding_back_at`)**: Prevents node exhaustion by rejecting or holding back creation commands when free memory drops below `admit_min_free_mib` or 10-second memory PSI exceeds `admit_max_psi` [crates/sandstorm-core/src/node/mod.rs:121-174]().

Sources: `crates/sandstorm-core/src/node/host.rs:1-29`, `crates/sandstorm-core/src/node/mod.rs:121-174`

---

## Guest Agent Channel & Tag Management (`agent.rs`, `tags.rs`)

The agent maintains communication with the master control plane through two operational modes:
1. **Pull Mode (`serve`)**: Periodically polls the master for commands and reports sandbox observations [crates/sandstorm-core/src/node/mod.rs:6-8]().
2. **Listen Mode (`serve_listen`)**: Binds an mTLS listener waiting for master connections using a pre-shared pairing code [crates/sandstorm-core/src/node/mod.rs:9-12]().

The `tags.rs` module manages checkpoint sharing and fetches across nodes, ensuring that fork-on-write branches can efficiently pull base layer states [crates/sandstorm-core/src/node/tags.rs:1-32]().

Sources: `crates/sandstorm-core/src/node/mod.rs:1-22`, `crates/sandstorm-core/src/node/tags.rs:1-32`

---

## Sub-Topic Cross-References

For further technical details on node subsystems, consult the respective child pages:
- **Gateway & Port Proxying**: See [Gateway & Wake-on-Traffic](#2.2.1) for details on `gateway.rs` Axum proxy servers, `x-sandstorm-woke-ms` headers, and `wake.rs` synchronous restoration queues.
- **Network Management**: See [Networking & Namespaces](#2.2.2) for low-level `veth` pair creation, netns mounting, iptables rules, and the `SANDSTORM-COLD` redirection chain.
- **Memory Management & Reclaim**: See [Memory Tiers & Reclaim](#2.2.3) for background thread reclaim logic (`reclaim.rs`), PSI thresholds, and zswap tuning.

---

# Page: Gateway & Wake-on-Traffic

# Gateway & Wake-on-Traffic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/sandstorm-core/src/main.rs](crates/sandstorm-core/src/main.rs)
- [crates/sandstorm-core/src/node/gateway.rs](crates/sandstorm-core/src/node/gateway.rs)
- [crates/sandstorm-core/src/node/mod.rs](crates/sandstorm-core/src/node/mod.rs)
- [crates/sandstorm-core/src/node/wake.rs](crates/sandstorm-core/src/node/wake.rs)
- [scripts/dev/gateway.sh](scripts/dev/gateway.sh)
- [scripts/dev/reject.sh](scripts/dev/reject.sh)

</details>



This page covers the technical architecture of the sandstorm node gateway and the wake-on-traffic subsystem, implemented in `crates/sandstorm-core/src/node/gateway.rs` and `crates/sandstorm-core/src/node/wake.rs`. The gateway provides secure port exposure, token-based authentication at Layer 7, and seamless restoration of cold, frozen, or snapshotted sandboxes upon client request without routing wake traffic through the master control plane.

---

## 1. Gateway Architecture and Port Proxying (`gateway.rs`)

The node-local gateway bridges external HTTP requests to sandboxes running inside isolated network namespaces. According to core design principles, the gateway must satisfy three conflicting requirements: Layer 4 DNAT-like port exposure rules (§8), Layer 7 token validation (`网关校验`, §16.5), and direct node-level data-plane routing where wake requests never traverse the master (§15.5).

The gateway structure is managed by `Gateway` and configured via `Exposed` descriptors [crates/sandstorm-core/src/node/gateway.rs:59-74, 119-122](). Each exposed sandbox is allocated a unique host port (`gateway_port`) by the master, mapping to the sandbox internal IP (`sandbox_ip`) and listening port (`sandbox_port`).

```mermaid
graph TD
    Client["ClientRequest"] -->| "GET / with x-sandstorm-sandbox-token" | GatewayListener["Gateway::reconcile (gateway.rs)"]
    GatewayListener -->| "Check Token via Target" | TokenCheck{"Valid Token?"}
    TokenCheck -->| "No / Mismatch" | Return401["Return 401 Unauthorized"]
    TokenCheck -->| "Yes" | ForwardReq["Reqwest Client Forwarding"]
    ForwardReq -->| "Strip Token Header" | SandboxInternal["Sandbox Internal Process (ns)"]
    SandboxInternal -->| "Response" | GatewayListener
    GatewayListener -->| "Add x-sandstorm-woke-ms if woken" | Client
```
*Diagram 1: Gateway Request Flow and Token Validation linking natural concepts to `Gateway::reconcile` and `Target` structs.*

**Sources:** `crates/sandstorm-core/src/node/gateway.rs`

---

## 2. Token Verification and Header Stripping

Every incoming request must present the sandbox's access token via the `x-sandstorm-sandbox-token` header (aliased to `SANDBOX_TOKEN_HEADER`) [crates/sandstorm-core/src/node/gateway.rs:49](). 

- **Binding & Mutability:** `Binding` tracks port, IP, and container port pairs to determine when a socket needs recreation, whereas sandbox tokens can be updated dynamically via `Target::token` without rebuilding the listener socket [crates/sandstorm-core/src/node/gateway.rs:78-109]().
- **Credential Isolation:** The gateway strips the `x-sandstorm-sandbox-token` header prior to forwarding the HTTP payload to the inner sandbox container, preventing guest code from extracting or abusing its own administrative credential [scripts/dev/gateway.sh:80-87]().

---

## 3. Wake-on-Traffic Restoration Path (`wake.rs`)

When a sandbox is demoted to a cold tier (`frozen`, `snapshot`, or `detached`), its listener process is withdrawn or refuses connections. In v0.6, instead of returning an immediate error or forcing clients to manually invoke `/touch` via the master API, the gateway intercepts connection-refused states, triggers an on-demand wake via `Wakeups`, and transparently retries the upstream forward [crates/sandstorm-core/src/node/wake.rs:1-28]().

```mermaid
graph TD
    GatewayForward["Gateway Forward Attempt"] -->| "Connection Refused / Cold" | WakeTrigger["Wakeups::wake (wake.rs)"]
    WakeTrigger -->| "Acquire Semaphore Permit" | PressureCheck{"Node Memory Pressure Check"}
    PressureCheck -->| "Exceeds psi / Low Mem" | EvictVictims["Evict Long-Idle Victims to Disk"]
    PressureCheck -->| "Normal" | RestoreSandbox["Restore / Thaw runsc Sandbox"]
    EvictVictims --> RestoreSandbox
    RestoreSandbox --> ForwardRetry["Retry Upstream Request"]
    ForwardRetry --> SuccessResponse["Return Response + x-sandstorm-woke-ms"]
```
*Diagram 2: Wake-on-Traffic Restoration Path associating gateway failures with `Wakeups` and memory pressure eviction loops.*

**Sources:** `crates/sandstorm-core/src/node/wake.rs`, `crates/sandstorm-core/src/node/gateway.rs`

---

## 4. Key Timing Constants and Policies

The wake subsystem relies on bounded budgets and decay windows to manage resource allocation and prevent cascading wake latencies:

| Constant | Value | Role in Code |
| :--- | :--- | :--- |
| `JUST_STARTED` | `2s` | Spares a newly created or restored sandbox from being immediately put away, ensuring initial request delivery [crates/sandstorm-core/src/node/wake.rs:49]() |
| `WAKE_BUDGET` | `2s` | Maximum duration a wake can wait for a restore permit and memory pressure relief before refusing with a `503` [crates/sandstorm-core/src/node/wake.rs:62]() |
| `DEMAND_WINDOW` | `30s` | Time constant for decaying request counts to rank sandbox demand and pick optimal eviction victims [crates/sandstorm-core/src/node/wake.rs:69]() |
| `GRACE` | `15s` | Safety window after a request where a sandbox is exempt from node-level demotions [crates/sandstorm-core/src/node/wake.rs:77]() |

---

## 5. Refusal Under Memory Pressure and Eviction (`victims`)

When a node receives a wake request while operating near its memory floor or pressure ceiling (`admit_max_psi`), it does not immediately fail the caller [crates/sandstorm-core/src/node/wake.rs:24-28](). 

Instead, `Wakeups` manages a concurrency semaphore (`restores`) and an eviction workflow [crates/sandstorm-core/src/node/wake.rs:129-134]():
1. **Victim Selection:** The node identifies the longest-idle, lowest-demand hot sandboxes based on `used` timestamps and `demand` scores [crates/sandstorm-core/src/node/wake.rs:113-126]().
2. **Eviction to Disk:** Victims are pushed to disk or frozen tiers to liberate memory for the incoming wake target.
3. **Budget Enforcement:** If the wait exceeds `WAKE_BUDGET`, or if waiting queues surpass `wake_max_waiting`, the wake request is aborted, returning a fast `503` status with a retry hint rather than hanging the client connection [crates/sandstorm-core/src/main.rs:156-165]().

**Sources:** `crates/sandstorm-core/src/node/wake.rs`, `crates/sandstorm-core/src/main.rs`

---

## 6. Performance Headers: `x-sandstorm-woke-ms`

To assist clients and operators in measuring cold-start overhead and tier-transition performance without parsing daemon logs, successful requests that required a sandbox wake inject the `x-sandstorm-woke-ms` header (`WAKE_HEADER`) into the HTTP response [crates/sandstorm-core/src/node/gateway.rs:53](). This header reports the exact duration (in milliseconds) spent waiting for restoration and memory stabilization.

**Sources:** `crates/sandstorm-core/src/node/gateway.rs`

---

# Page: Networking & Namespaces

# Networking & Namespaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/sandstorm-core/src/node/net.rs](crates/sandstorm-core/src/node/net.rs)
- [rootfs-init/tests/test_agent_env.py](rootfs-init/tests/test_agent_env.py)
- [scripts/build-guest-kernel.sh](scripts/build-guest-kernel.sh)
- [scripts/build-rootfs.sh](scripts/build-rootfs.sh)
- [scripts/host-tap.sh](scripts/host-tap.sh)
- [scripts/install-guest-kernel.sh](scripts/install-guest-kernel.sh)
- [scripts/netns-setup.sh](scripts/netns-setup.sh)
- [scripts/netns-teardown.sh](scripts/netns-teardown.sh)
- [scripts/tests/build-rootfs-cleanup-static.sh](scripts/tests/build-rootfs-cleanup-static.sh)

</details>



## Purpose and Scope
This page details the networking architecture and implementation for Sandstorm sandboxes, covering per-sandbox network namespaces, isolated `/30` IP subnets, veth pair management in `crates/sandstorm-core/src/node/net.rs`, and shell-based provisioning and teardown automation via `scripts/netns-setup.sh`, `scripts/netns-teardown.sh`, and `scripts/host-tap.sh`.

---

## 1. Sandbox Network Isolation Architecture

Sandboxes previously shared the host's network namespace (`--network=host`), allowing guest code to connect directly to the master API, host SSH daemon, and sibling sandboxes [crates/sandstorm-core/src/node/net.rs:1-7](). Sandstorm now allocates a dedicated network namespace and a distinct address per sandbox, restricting reachability exclusively to the node agent [crates/sandstorm-core/src/node/net.rs:5-8]().

Instead of sharing a single bridge network (which would require complex layer-2 port isolation rules), Sandstorm provisions a dedicated `/30` subnet per sandbox [crates/sandstorm-core/src/node/net.rs:15-18](). With no shared layer-2 segment, sandboxes are completely isolated from one another [crates/sandstorm-core/src/node/net.rs:16-18](). Explicit firewall rules govern forwarding without relying on the global `ip_forward` sysctl state, which may be modified by external container engines like Docker [crates/sandstorm-core/src/node/net.rs:20-25]().

Sources:
- `crates/sandstorm-core/src/node/net.rs`

---

## 2. Rust Implementation (`node/net.rs`)

Network configuration, subnet carving, interface tagging, and namespace setup are implemented in Rust within `crates/sandstorm-core/src/node/net.rs`.

### Address Plan and Configuration

The `NetConfig` struct manages the global IP address allocation block for a node, defaulting to the `10.86.0.0/16` subnet which supports up to 16,384 sandboxes [crates/sandstorm-core/src/node/net.rs:31-47]().

```rust
pub struct NetConfig {
    pub base: Ipv4Addr,
    pub prefix: u8,
}
```
*Definition location: [crates/sandstorm-core/src/node/net.rs:31-38]()*

The master reserves a specific slot for the node's seed sandbox (from which warm template images are generated) using `NetConfig::reserved_index()` [crates/sandstorm-core/src/node/net.rs:85-90]().

### Interface Tagging and Naming (`if_tag`)

Both ends of a veth pair (`sst<tag>h` and `sst<tag>s`) must be created within the host's network namespace before one end is migrated into the sandbox namespace [crates/sandstorm-core/src/node/net.rs:51-55](). Because interface names must be globally unique across the host, `if_tag()` computes a SHA-256 hash of the sandbox ID and truncates it to 10 hex characters [crates/sandstorm-core/src/node/net.rs:61-64](). This ensures the resulting interface name stays well within the kernel's `IFNAMSIZ` 15-character limit (`sst` + 10 chars + `h`/`s` = 14 bytes) [crates/sandstorm-core/src/node/net.rs:60-64]().

```rust
fn if_tag(id: &str) -> String {
    use sha2::{Digest, Sha256};
    hex::encode(Sha256::digest(id.as_bytes()))[..10].to_string()
}
```
*Definition location: [crates/sandstorm-core/src/node/net.rs:61-64]()*

### Slot Allocation and Setup (`net::setup`)

`NetConfig::slot()` calculates the host IP (`.1`), sandbox IP (`.2`), namespace name (`sandstorm-{id}`), and veth interface names for a given numerical index [crates/sandstorm-core/src/node/net.rs:94-114]().

Idempotency is a core requirement: `net::setup()` checks for existing network namespaces and veth links, reusing them to make node re-adoption after a restart seamless [crates/sandstorm-core/src/node/net.rs:140-179]().

```mermaid
graph TD
    A["NetConfig::slot"] -->|computes offset| B["Slot struct"]
    B -->|extracts ids| C["if_tag"]
    C -->|generates host_if & sandbox_if| D["net::setup"]
    D -->|runs ip netns add| E["Network Namespace"]
    D -->|runs ip link add veth| F["Veth Pair"]
    F -->|moves peer| G["Sandbox Namespace"]
```
*Diagram 1: Code Entity Flow for Namespace and Veth Provisioning*

Sources:
- `crates/sandstorm-core/src/node/net.rs`

---

## 3. Automation and Management Scripts

In addition to the Rust daemon's built-in namespace management, standalone shell scripts handle cluster bootstrap, parent VM TAPs, and manual testing.

### Host TAP Provisioning (`scripts/host-tap.sh`)
`host-tap.sh` provisions the host-side tap interface (`sandstorm-tap0`) at `10.42.0.1/24`, enabling the parent VM to establish network connectivity during warm-up [scripts/host-tap.sh:1-12](). It configures IP forwarding and sets up `iptables` `MASQUERADE` and `FORWARD` rules against the default network uplink [scripts/host-tap.sh:31-45]().

### Per-Child Namespace Provisioning (`scripts/netns-setup.sh`)
`netns-setup.sh` provisions $N$ per-child network namespaces (`sandstorm-child-i`), a host bridge (`sandstorm-br0` at `10.43.0.1/16`), and associated `iptables` NAT rules [scripts/netns-setup.sh:1-75](). Inside each namespace, a default route points to the bridge, and SNAT rules rewrite traffic sources to match the child's allocated bridge-side IP [scripts/netns-setup.sh:113-121]().

```mermaid
graph LR
    subgraph Host ["Host Machine"]
        U["Uplink Interface"]
        B["sandstorm-br0 <br/> (10.43.0.1/16)"]
        T["sandstorm-tap0 <br/> (10.42.0.1/24)"]
        
        subgraph Netns ["Netns: sandstorm-child-i"]
            V["veth0 <br/> (10.43.0.i+1/16)"]
            P["sandbox process"]
        end
        
        B -->|vethN_h| V
        V --> P
    end
    B -->|MASQUERADE| U
```
*Diagram 2: Network Topology & Packet Flow across Host Bridge, Netns, and Veth Pairs*

### Safe Teardown (`scripts/netns-teardown.sh`)
`netns-teardown.sh` reverses the setup scripts. It operates in a dry-run mode by default and strictly matches resources against exact name patterns (`sandstorm-child-[0-9]+`, `sandstorm-br0`, `sandstorm-tap0`) to prevent accidental deletion of unrelated bridges like `docker0` [scripts/netns-teardown.sh:1-18](). Deleting a network namespace automatically destroys its paired veth interface in the kernel [scripts/netns-teardown.sh:20-22]().

Sources:
- `scripts/host-tap.sh`
- `scripts/netns-setup.sh`
- `scripts/netns-teardown.sh`

---

# Page: Memory Tiers & Reclaim

# Memory Tiers & Reclaim

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DESIGN-v0.6.md](DESIGN-v0.6.md)
- [crates/sandstorm-core/src/node/reclaim.rs](crates/sandstorm-core/src/node/reclaim.rs)
- [docs/SECURITY.md](docs/SECURITY.md)
- [docs/density-v0.6.md](docs/density-v0.6.md)

</details>



## Purpose and Scope

This page documents the memory management, tiering architecture, active hot page reclamation (`reclaim.rs`), compressed swap integration (`zswap`/`zram`), Pressure Stall Information (PSI)-driven admission control, and resource density metrics implemented in `sandstormd`. 

Sources: `docs/density-v0.6.md:1-150` [docs/density-v0.6.md:1-150](), `DESIGN-v0.6.md:65-97` [DESIGN-v0.6.md:65-97](), `crates/sandstorm-core/src/node/reclaim.rs:1-166` [crates/sandstorm-core/src/node/reclaim.rs:1-166]()

---

## 1. Memory Tiers Overview & State Machine

Sandstorm utilizes four memory tiers to achieve high density and overcommit ratios without OOM-killing active tasks:

1. **Hot**: Active sandboxes consuming real RAM with `cpu.weight` applied `[DESIGN-v0.6.md:73]`.
2. **Frozen**: Sandboxes frozen in memory via `cgroup.freeze=1`, consuming 0 CPU and maintaining instantaneous (8–11 ms) recovery times `[DESIGN-v0.6.md:74]`.
3. **Snapshot**: Sandboxes checkpointed to local disk via `runsc checkpoint`, releasing all host RAM while retaining local disk writable layers for ~84 ms restore latencies `[DESIGN-v0.6.md:75]`.
4. **Detached**: Sandboxes unmounted from the node entirely, leaving only persistent volume data stored externally `[DESIGN-v0.6.md:76]`.

```mermaid
graph TD
  HotTier["Hot Tier (RAM active)"] -->|idle_to_frozen| FrozenTier["Frozen Tier (cgroup.freeze=1)"]
  FrozenTier -->|frozen_to_snapshot| SnapshotTier["Snapshot Tier (runsc checkpoint)"]
  SnapshotTier -->|evict_to_volume| DetachedTier["Detached Tier (Storage only)"]
  DetachedTier -->|restore_from_volume| HotTier
  SnapshotTier -->|restore_from_disk| HotTier
  FrozenTier -->|thaw| HotTier
```
*Diagram 1: Sandbox Memory Lifecycle Tiers and Code-Level State Machine Transitions.*

Sources: `DESIGN-v0.6.md:65-97` [DESIGN-v0.6.md:65-97]()

---

## 2. Active Hot Squeezing (`reclaim.rs`)

While frozen sandboxes release resources explicitly, active hot sandboxes accumulate cold pages (startup imports, one-time caches). The `crates/sandstorm-core/src/node/reclaim.rs` module implements passive, gentle reclamation on hot sandboxes using PSI stall budgets `[crates/sandstorm-core/src/node/reclaim.rs:1-19]`.

The background thread executes every `EVERY` (6 seconds) (`crates/sandstorm-core/src/node/reclaim.rs:27-28`) and evaluates whether to invoke `memory.reclaim` based on the sandbox's memory pressure stalls `[crates/sandstorm-core/src/node/reclaim.rs:92-157]`.

```mermaid
graph TD
  StartLoop["reclaim::start loop ticker"] --> CheckPSI["Check host_pressure against admit_max_psi"]
  CheckPSI -->|PSI OK| CheckSwap["Check host_reading swap headroom"]
  CheckSwap -->|Swap OK| ObserveSandboxes["rt.observe active Hot sandboxes"]
  ObserveSandboxes --> ReadStall["stall_total_us from memory.pressure"]
  ReadStall --> DecideBytes["decide() calculation"]
  DecideBytes -->|ask > 0| WriteReclaim["Write ask to cgroup memory.reclaim"]
  CheckPSI -->|Pressure High| SkipPass["Reset step to STEP_MIN & skip pass"]
  CheckSwap -->|Swap Low| SkipPass
```
*Diagram 2: Hot Reclaim Data Flow and Control Path.*

The decision logic `decide()` compares accumulated memory stall times against `STALL_BUDGET_US` (6,000 microseconds, or 0.1% of the 6-second interval) `[crates/sandstorm-core/src/node/reclaim.rs:28-35, 59-90]`. If stalls remain under budget, the reclamation step size doubles (bounded by `STEP_MAX` at 2%) `[crates/sandstorm-core/src/node/reclaim.rs:32-35, 80-84]`. If stalls exceed the budget, the step resets to `STEP_MIN` (0.2%) `[crates/sandstorm-core/src/node/reclaim.rs:34, 70-79]`.

Sources: `crates/sandstorm-core/src/node/reclaim.rs:1-166` [crates/sandstorm-core/src/node/reclaim.rs:1-166]()

---

## 3. Compressed Swap (zswap/zram) & Reclaim Safety

Hot reclaim relies on compressed RAM backends (`zswap` or `zram`) to ensure pages decompressed on demand remain low-latency. Uncompressed disk swap is avoided during hot reclaim to prevent I/O latency spikes on active tasks `[crates/sandstorm-core/src/node/reclaim.rs:17-18, 146-148]`. 

Furthermore, `PSI_HEADROOM` halts hot reclaim passes if host memory pressure exceeds 50% of the admission ceiling (`--admit-max-psi`), ensuring background reclamation never triggers node-level admission rejections `[crates/sandstorm-core/src/node/reclaim.rs:36-45, 117-124]`.

Sources: `crates/sandstorm-core/src/node/reclaim.rs:17-45` [crates/sandstorm-core/src/node/reclaim.rs:17-45](), `crates/sandstorm-core/src/node/reclaim.rs:117-133` [crates/sandstorm-core/src/node/reclaim.rs:117-133]()

---

## 4. PSI-Driven Admission Control

Free memory checks alone are insufficient for safe overcommit because kernel memory management and swap absorption can hide true latency degradation (`docs/density-v0.6.md:86-90`) [docs/density-v0.6.md:86-90](). Sandstorm integrates Pressure Stall Information (PSI) metrics into master admission control (`--admit-min-free-mib`, `--admit-max-psi`) [docs/SECURITY.md:121-125]().

When node memory pressure (`some avg10`) or available memory crosses configured safety thresholds, the master rejects new sandbox creations (`declined`) before kernel swap exhaustion induces total unresponsiveness `[docs/density-v0.6.md:25-34]`.

Sources: `docs/density-v0.6.md:68-95` [docs/density-v0.6.md:68-95](), `docs/SECURITY.md:114-125` [docs/SECURITY.md:114-125]()

---

## 5. Density and Overcommit Measurements

Empirical benchmarks on test nodes (`bm`: 2 vCPU, 3654 MiB RAM, 2047 MiB swap) demonstrate stable density limits under gVisor (`runsc`) `[docs/density-v0.6.md:11-13]`:

| Metric / Configuration | Measured Value | Notes |
|------------------------|----------------|-------|
| Max Hot Sandboxes      | 100 sandboxes  | Admission stops at 426 MiB free (floor: 512 MiB) `[docs/density-v0.6.md:29-32]` |
| Per-Sandbox RAM Cost   | ~23–24 MiB     | Flat across the fill curve up to admission limit `[docs/density-v0.6.md:27-34]` |
| RAM Overcommit Ratio   | **14.0x**      | 100 × 512 MiB virtual allocation against 3654 MiB physical RAM `[docs/density-v0.6.md:57-58]` |
| Disk Overcommit Ratio  | **~700x**      | Bound by disk capacity (12.5 MiB per snapshot layer) `[docs/density-v0.6.md:60-62]` |
| Hot $\to$ Snapshot      | ~20 ms         | Checkpoint transition duration `[docs/density-v0.6.md:124]` |
| Snapshot $\to$ Hot     | ~84 ms         | Restore transition duration `[docs/density-v0.6.md:125]` |

Sources: `docs/density-v0.6.md:11-150` [docs/density-v0.6.md:11-150]()

---

# Page: Security, Identity & mTLS

# Security, Identity & mTLS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DESIGN-v0.6.md](DESIGN-v0.6.md)
- [bench/fleet/README.md](bench/fleet/README.md)
- [bench/fleet/loadtest.py](bench/fleet/loadtest.py)
- [docs/SECURITY.md](docs/SECURITY.md)
- [packaging/install.sh](packaging/install.sh)
- [scripts/dev/mtls.sh](scripts/dev/mtls.sh)
- [scripts/fleet.sh](scripts/fleet.sh)

</details>



This page details the security architecture, cryptographic identity management, mutual TLS (mTLS) transport encryption, authentication tokens, node revocation, and audit subsystems of the `sandstormd` control plane and node agents.

---

## 1. Cryptographic Identity & PKI Bootstrap

The Sandstorm control plane establishes a self-contained Public Key Infrastructure (PKI) upon initialization. The master daemon generates an internal Certificate Authority (CA), a server certificate for its control plane HTTP/gRPC interface, and signing keys for node authentication.

During master startup, a local CA is provisioned inside the state directory (`--pki-dir`). The CA's public certificate (`ca.pem`) is hashed using SHA-256 to produce a unique cryptographic fingerprint [packaging/install.sh:69-76](). This fingerprint forms the root of trust for all connecting node agents.

```mermaid
graph TD
    subgraph "Master Control Plane"
        A["MasterStart (serve --master)"] --> B["GeneratePKI (pki-dir)"]
        B --> C["CreateCA (ca.pem)"]
        C --> D["ComputeFingerprint (SHA-256)"]
        C --> E["IssueServerCert"]
    end
    subgraph "Node Installation"
        F["install.sh (Node Join)"] --> G["Fetch ca.pem unverified"]
        G --> H["VerifySHA256 (openssl dgst)"]
        H -->|Match PIN| I["Trust CA (--cacert)"]
        I --> J["Fetch Binary & Register mTLS"]
    end
    D -.->|"PIN included in Token"| F
    
    classDef default stroke:#000,fill:none;
```
*Diagram 1: Cryptographic PKI bootstrap and node installation verification flow.*

**Sources:** [packaging/install.sh:66-85](), [scripts/dev/mtls.sh:16-27]()

---

## 2. Node Joining, Pairing Codes & Registration Tokens

Nodes join the master control plane without requiring inbound network ports by utilizing an outbound-only connection model [packaging/install.sh:8-10](). Registration is mediated by single-use node tokens containing an embedded CA fingerprint and a secret [packaging/install.sh:17-18]().

### Token Format and Verification
A registration token adheres to the following structure:
$$\text{token} = \langle\text{SHA256\_CA\_Fingerprint}\rangle . \langle\text{Secret\_Entropy}\rangle$$

1. **Fingerprint Extraction**: The installation script or daemon splits the token on the `.` delimiter to extract the 64-character hex CA fingerprint [packaging/install.sh:59-61]().
2. **CA Pinning**: The node fetches `ca.pem` from the master, computes its SHA-256 checksum via OpenSSL, and aborts if the hash does not match the pinned fingerprint [packaging/install.sh:73-81]().
3. **mTLS Handshake**: Once the CA is trusted, the node authenticates using its provisioned client certificate, binding its network identity to its registered node ID (`node_id`) [scripts/dev/mtls.sh:66-75]().

### Node Revocation
Nodes can be dynamically revoked via the master API [docs/SECURITY.md:61](). When a revocation request (`POST /v1/node/revoke/:id`) is processed, the master invalidates the node's client certificate tracking state [scripts/dev/mtls.sh:87-89](). On the subsequent polling interval, the node's polling request is rejected, and the node agent terminates [scripts/dev/mtls.sh:90-92]().

```mermaid
sequenceDiagram
    participant N as NodeAgent (sandstormd --node)
    participant M as MasterAPI (server --master)
    participant DB as SQLiteStore

    N->>M: POST /v1/node-tokens (Bearer Token)
    M->>DB: Validate Token & Issue Client Cert
    M--Y->N: Return Client Certificate (client.pem)
    Note over N,M: mTLS Channel Established
    loop Polling Loop
        N->>M: POST /v1/node/poll (mTLS verified)
        alt Node Revoked
            M->>DB: Check Revocation Registry
            M-->>N: 401 Unauthorized / Refused
            N->>N: Terminate Agent Loop
        else Node Active
            M-->>N: 200 OK (Scheduling Instructions)
        end
    end
    
    classDef default stroke:#000,fill:none;
```
*Diagram 2: Node registration, mTLS polling, and revocation flow.*

**Sources:** [packaging/install.sh:57-85](), [docs/SECURITY.md:52-70](), [scripts/dev/mtls.sh:46-93]()

---

## 3. API Authentication & Bearer Tokens

The master control plane exposes an HTTP REST API secured by bearer tokens [bench/fleet/loadtest.py:98](). 

- **Token Generation**: On initial boot, the master generates an API token, persisting it to disk (`pki/api-token`) [scripts/dev/mtls.sh:29]().
- **Constant-Time Comparison**: To protect against timing attacks, token validation uses constant-time string comparison algorithms [DESIGN-v0.6.md:20]().
- **Privilege Scope**: The API bearer token grants unrestricted root control over all sandboxes, nodes, and snapshots across the fleet [docs/SECURITY.md:47-50](). Consequently, containerized deployments (such as Kubernetes manifests) mandate secure secret injection and restricted access to `/v1/*` endpoints [docs/SECURITY.md:103-113]().

**Sources:** [DESIGN-v0.6.md:37-38](), [docs/SECURITY.md:47-50](), [scripts/dev/mtls.sh:29]()

---

## 4. Audit Logging (`audit.rs`)

The daemon records security-relevant events (such as authentication failures, node revocations, sandbox creation/destruction, and privilege checks) into a structured audit log [docs/SECURITY.md:69]().

- **Format**: Entries are written as newline-delimited JSON objects containing timestamps, remote addresses, principal identifiers, and action outcomes [DESIGN-v0.6.md:38](), [docs/SECURITY.md:69]().
- **Rotation**: Audit logs support signal-driven rotation via `SIGHUP` to integrate with external log shippers like Vector or Fluentbit without daemon restarts [DESIGN-v0.6.md:20](), [docs/SECURITY.md:69]().

**Sources:** [DESIGN-v0.6.md:20](), [docs/SECURITY.md:69]()

---

## 5. Security Architecture & Threat Model (`SECURITY.md`)

Sandstorm's security model depends heavily on the selected execution backend, network namespace isolation, and systemd hardening primitives [docs/SECURITY.md:15-25]().

### Isolation Backends
| Security Dimension | gVisor (`runsc`) [Default] | Firecracker VMM [Optional] |
|-------------------|---------------------------|----------------------------|
| **Guest Kernel** | gVisor Sentry (user-space kernel emulation) [docs/SECURITY.md:21]| Dedicated Linux kernel per microVM [docs/SECURITY.md:21]|
| **Host Kernel** | Shared across all sandboxes [docs/SECURITY.md:22] | Reached exclusively through `/dev/kvm` [docs/SECURITY.md:22]|
| **Escape Vector** | Sentry vulnerability or seccomp hole [docs/SECURITY.md:23]| KVM or Firecracker hypervisor bug [docs/SECURITY.md:23]|
| **Hardware Requirement** | None (runs on standard container hosts) [docs/SECURITY.md:24]| Requires `/dev/kvm` and nested virtualization [docs/SECURITY.md:24]|

### Network and Process Hardening
- **Namespaces & Netfilter**: Every sandbox is isolated in its own network namespace with dedicated `veth` pairs [scripts/fleet.sh:28-32](). The node-level iptables configuration drops inter-sibling communication and unestablished inbound traffic via strict `INPUT` and `FORWARD` chains (`SANDSTORM-COLD`) [docs/SECURITY.md:64-67]().
- **Systemd Service Hardening**: Nodes run under strict systemd capability bounding sets (`CAP_NET_ADMIN`, `CAP_SYS_ADMIN`, `CAP_SETUID`, `CAP_SETGID`, `CAP_DAC_OVERRIDE`, `CAP_NET_BIND_SERVICE`) with `NoNewPrivileges=true` and `ProtectSystem=strict` [packaging/install.sh:132-155]().

**Sources:** [docs/SECURITY.md:15-69](), [packaging/install.sh:132-155](), [scripts/fleet.sh:28-32]()

---

# Page: Core Integration Tests

# Core Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/sandstorm-core/tests/listen_mode.rs](crates/sandstorm-core/tests/listen_mode.rs)
- [crates/sandstorm-core/tests/master_api.rs](crates/sandstorm-core/tests/master_api.rs)
- [scripts/dev/two-nodes.sh](scripts/dev/two-nodes.sh)
- [scripts/dev/v05-e2e.sh](scripts/dev/v05-e2e.sh)

</details>



## Purpose and Scope

This page details the integration test suites and end-to-end development verification scripts located in `crates/sandstorm-core/tests` and `scripts/dev/`. These suites validate the core control plane (`sandstormd`), master-node protocol mechanics, reverse-dialing listen modes, multi-node scheduling topologies, per-sandbox authorization layers, and diff-snapshot chains without requiring full hardware virtualization primitives for every unit of testing.

The primary test harnesses and scripts covered are:
- `crates/sandstorm-core/tests/master_api.rs`: End-to-end HTTP control plane verification (node registration, token lifecycle, sandbox placement, and poll commands).
- `crates/sandstorm-core/tests/listen_mode.rs`: Master-initiated node connection and command driving over mTLS.
- `scripts/dev/two-nodes.sh`: Multi-node placement, least-loaded scheduling splits, and layer-two token authorization.
- `scripts/dev/v05-e2e.sh`: Version 0.5 diff snapshot chain lifecycle, depth enforcement, cascading delete protection (HTTP 409), and pack/unpack v2 layout compliance.

---

## 1. Master API Control Plane Testing (`master_api.rs`)

The test suite in `crates/sandstorm-core/tests/master_api.rs` verifies the master control plane HTTP surface (`sandstorm_core::master::router`) entirely in-memory using an axum test server combined with a `TempDir`-backed `Store` and `MasterState` [crates/sandstorm-core/tests/master_api.rs:20-47]().

### Key Functions and Test Architecture
- `start()`: Initializes a temporary SQLite state store (`Store::open`), a PKI certificate authority (`Ca::open_or_create`), and a `MasterState` with admission control disabled (`min_free_mib: 0`) for test isolation [crates/sandstorm-core/tests/master_api.rs:20-35]().
- `register_with_cap()`: Obtains a node registration token via `POST /v1/node-tokens` and registers a node via `POST /v1/node/register` with configurable capacity and fingerprints [crates/sandstorm-core/tests/master_api.rs:53-82]().
- `node_registers_and_gets_an_mtls_identity()`: Asserts that node registration returns valid client certificates (`client_cert`, `client_key`) and the cluster CA certificate (`ca_cert`) [crates/sandstorm-core/tests/master_api.rs:101-115]().
- `a_registration_token_is_worth_one_node()`: Verifies single-use semantics for node registration tokens, expecting HTTP `401 Unauthorized` on reuse [crates/sandstorm-core/tests/master_api.rs:118-155]().
- `poll_tells_the_node_to_create_what_it_does_not_have()`: Places a template (`PUT /v1/templates`) and a sandbox (`POST /v1/sandboxes`), then validates that a subsequent node poll (`POST /v1/node/poll`) yields the correct `Command::Create` with deserialized memory specs and environment arguments [crates/sandstorm-core/tests/master_api.rs:158-210]().

```mermaid
title "Master API Test Control Flow"

graph TD
    subcode ["Code Entity Space"]
        Start["MasterApiHarness::start"] --> Store["Store::open (SQLite)"]
        Store --> State["MasterState::new"]
        State --> Router["sandstorm_core::master::router"]
        Router --> Reg["/v1/node/register"]
        Router --> Poll["/v1/node/poll"]
        Poll --> Cmd["Command::Create"]
    end

    subnlp ["Natural Language Space"]
        NL1["Initialize Temporary State & CA"] --> NL2["Generate Single-Use Node Token"]
        NL2 --> NL3["Register Node & Issue mTLS Credentials"]
        NL3 --> NL4["Schedule Sandbox & Verify Poll Command Payload"]
    end

    NL1 --- Start
    NL2 --- Reg
    NL4 --- Cmd

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class Start,Store,State,Router,Reg,Poll,Cmd default;
```
Sources: `crates/sandstorm-core/tests/master_api.rs:20-210`

---

## 2. Reverse Listen Mode Integration (`listen_mode.rs`)

`crates/sandstorm-core/tests/listen_mode.rs` tests the reverse operational mode where the master connects outward to a listening node agent rather than the node dialing inward [crates/sandstorm-core/tests/listen_mode.rs:1-8]().

### Implementation Details
- `Fake`: An in-memory mock node state holding observed sandboxes (`HashMap<String, ObservedSandbox>`), command batches, and sync counters [crates/sandstorm-core/tests/listen_mode.rs:30-35]().
- `fake_node()`: Sets up an `AgentIdentity` from a temporary directory, configures a Rustls TLS server (`sandstorm_core::tls::plain_server_config`), and exposes agent endpoints `/v1/agent/hello` and `/v1/agent/sync` [crates/sandstorm-core/tests/listen_mode.rs:118-144]().
- `master()`: Spins up a test master instance running `MasterState` [crates/sandstorm-core/tests/listen_mode.rs:146-168]().
- `a_master_takes_over_a_listening_node_and_drives_it()`: Registers the listening node by sending its loopback address and pairing code (`POST /v1/nodes`), verifying that the master subsequently drives state synchronization and command dispatch [crates/sandstorm-core/tests/listen_mode.rs:180-202]().

```mermaid
title "Listen Mode Architecture"

graph TD
    subcode ["Code Entity Space"]
        FN["fake_node"] --> AI["AgentIdentity::load_or_create"]
        AI --> TLS["sandstorm_core::tls::plain_server_config"]
        TLS --> Server["axum_server::from_tcp_rustls"]
        Server --> Sync["/v1/agent/sync (axum handler)"]
        Master["MasterState & router"] -->|Dial & Push Commands| Sync
    end

    subnlp ["Natural Language Space"]
        N1["Spin Up Mock TLS Node Agent"] --> N2["Pair Node via Master API"]
        N2 --> N3["Master Initiates TLS Connection"]
        N3 --> N4["Master Drives Sync & Observes Fake State"]
    end

    N1 --- FN
    N2 --- Master
    N4 --- Sync

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class FN,AI,TLS,Server,Sync,Master default;
```
Sources: `crates/sandstorm-core/tests/listen_mode.rs:30-202`

---

## 3. Multi-Node Placement and Layer-Two E2E (`two-nodes.sh`)

`scripts/dev/two-nodes.sh` is an end-to-end shell test script validating multi-node cluster placement, least-loaded scheduling splits, and per-sandbox access token authentication (Layer Two) [scripts/dev/two-nodes.sh:1-6]().

### Script Workflow
1. **Master Initialization**: Starts `sandstormd serve --master` on `127.0.0.1:9543` with an isolated state database and PKI directory [scripts/dev/two-nodes.sh:18-21]().
2. **Node Spawning**: Generates node tokens (`/v1/node-tokens`) and launches two distinct nodes (`n-a` and `n-b`) on the same machine with isolated work directories, runsc roots, and network bases (`10.90.0.0` and `10.91.0.0`) [scripts/dev/two-nodes.sh:28-39]().
3. **Placement Verification**: Creates 6 sandboxes under a registered `py` template and asserts that the least-loaded scheduler splits them evenly (3 on node `n-a`, 3 on node `n-b`) [scripts/dev/two-nodes.sh:55-87]().
4. **Token Security Validation**:
   - Asserts that executing commands with a global API token but without a sandbox-specific token returns HTTP `403 Forbidden` [scripts/dev/two-nodes.sh:96-99]().
   - Asserts that foreign sandbox tokens cannot access unrelated sandboxes [scripts/dev/two-nodes.sh:101-104]().
   - Asserts that valid per-sandbox 128-bit access tokens (`x-sandstorm-sandbox-token`) successfully authorize execution and health checks [scripts/dev/two-nodes.sh:111-117]().

Sources: `scripts/dev/two-nodes.sh:1-123`

---

## 4. Diff Snapshot Chains and v0.5 E2E (`v05-e2e.sh`)

`scripts/dev/v05-e2e.sh` verifies version 0.5 features centered around diff snapshot chains, depth enforcement, and snapshot pack/unpack layouts [scripts/dev/v05-e2e.sh:1-17]().

### Sub-Test Phases
- **Pre-Flight**: Checks daemon health (`/healthz`) and ensures the base snapshot tag (`SANDSTORM_BASE_TAG`) is registered [scripts/dev/v05-e2e.sh:98-111]().
- **Phase 2b (Chain Building)**: Builds depth-1 (`e2e-l1`) and depth-2 (`e2e-l2`) snapshot chains using `sandstorm snapshot-diff` with guest script injections [scripts/dev/v05-e2e.sh:135-144]().
- **Phase 4 (Snapshot Inspection & Safety)**:
  - Queries `sandstorm snapshot-info e2e-l2 --json` to verify `chain_depth` equals `2`, `parent_tag` is `e2e-l1`, and ancestors match expected lists [scripts/dev/v05-e2e.sh:148-155]().
  - Attempts to remove parent tag `e2e-l1` without `--force`, asserting that the daemon rejects it with HTTP `409 Conflict` to protect chain integrity [scripts/dev/v05-e2e.sh:158-167]().
- **Phase 2a & 3**: Spawns sandboxes from chain heads, probes execution signatures, compacts chains, and validates pack v2 manifest generation and materialization [scripts/dev/v05-e2e.sh:8-16]().

Sources: `scripts/dev/v05-e2e.sh:1-179`

---

# Page: MicroVM Backend (Firecracker)

# MicroVM Backend (Firecracker)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DESIGN-v0.4-PHASE6.md](DESIGN-v0.4-PHASE6.md)
- [DESIGN-v0.4.md](DESIGN-v0.4.md)
- [docs/VENDORED-FIRECRACKER.md](docs/VENDORED-FIRECRACKER.md)
- [scripts/dev/test-wp-uffd-memfd.py](scripts/dev/test-wp-uffd-memfd.py)

</details>



## Purpose and Scope

The MicroVM backend provides an optional, hardware-accelerated KVM/Firecracker execution path for Sandstorm, complementing the default gVisor (`runsc`) container runtime. Designed for high-density, secure sandbox isolation with rapid fork-on-write branching, this subsystem spans three core crates and a patched Firecracker VMM: `sandstorm-vmm` for VM lifecycle management, `sandstorm-uffd` for page-level write-protection and live-forking, and `sandstorm-cli` for developer operations. 

For full technical deep-dives, see the designated child pages:
- [Snapshots, Chains & Branching](#3.1)
- [Userfaultfd & Live Fork](#3.2)
- [Guest Rootfs, Kernel & Agent](#3.3)
- [CLI (sandstorm-cli)](#3.4)

```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI["CLI & Tooling"]
        VMM["VM Management"]
        UFFD["Live Fork / UFFD"]
        Agent["Guest Agent"]
    end

    subgraph "Code Entity Space"
        C_CLI["crates/sandstorm-cli"]
        C_VMM["crates/sandstorm-vmm"]
        C_UFFD["crates/sandstorm-uffd"]
        C_AGENT["crates/sandstorm-agent"]
    end

    CLI --> C_CLI
    VMM --> C_VMM
    UFFD --> C_UFFD
    Agent --> C_AGENT

    C_VMM -.->|"uses memfd/chain"| docs1[docs/VENDORED-FIRECRACKER.md:57-61]
    C_UFFD -.->|"provides WpBranch"| design1[DESIGN-v0.4-PHASE6.md:14-22]

    style CLI fill:none,stroke:#000,stroke-width:1px
    style VMM fill:none,stroke:#000,stroke-width:1px
    style UFFD fill:none,stroke:#000,stroke-width:1px
    style Agent fill:none,stroke:#000,stroke-width:1px
    style C_CLI fill:none,stroke:#000,stroke-width:1px
    style C_VMM fill:none,stroke:#000,stroke-width:1px
    style C_UFFD fill:none,stroke:#000,stroke-width:1px
    style C_AGENT fill:none,stroke:#000,stroke-width:1px
    style docs1 fill:none,stroke:#000,stroke-width:1px
    style design1 fill:none,stroke:#000,stroke-width:1px
```
*Sources: `docs/VENDORED-FIRECRACKER.md:57-61` [docs/VENDORED-FIRECRACKER.md:57-61](), `DESIGN-v0.4-PHASE6.md:14-22` [DESIGN-v0.4-PHASE6.md:14-22]()*

---

## 3.1 Snapshots, Chains & Branching

Snapshot chains and fork-on-write branch semantics allow parent microVMs to be cloned into specialized child sandboxes without repeating cold-boot overhead. The VMM backend handles memory layouts using anonymous memory files (`memfd`), organizing incremental state changes into hierarchical snapshot chains with automated compaction.

For detailed technical analysis of chain management, memory backing descriptors, and cgroup resource containment, see [Snapshots, Chains & Branching](#3.1).

Sources: `docs/VENDORED-FIRECRACKER.md:57-61` [docs/VENDORED-FIRECRACKER.md:57-61]()

---

## 3.2 Userfaultfd & Live Fork

To achieve sub-10ms branch latency, Sandstorm implements an asynchronous live-fork mechanism leveraging userfaultfd write-protection (`UFFD_WP`). Because upstream Firecracker hardcodes `MAP_PRIVATE` for guest memory, Sandstorm relies on a vendored Firecracker branch that adds an opt-in `shared` configuration field for `MAP_SHARED` memfd mappings and `SnapshotType::VmstateOnly` [docs/VENDORED-FIRECRACKER.md:7-20]().

For detailed mechanics on raw page tracking, userfaultfd protocol handling, and the upstream Firecracker patch, see [Userfaultfd & Live Fork](#3.2).

```mermaid
graph TD
    subgraph "Live Fork Execution Flow"
        Start["BranchRequest"] --> UFFD["WpBranch::begin"]
        UFFD --> Pause["Pause Firecracker"]
        Pause --> Vmstate["SnapshotType::VmstateOnly"]
        Vmstate --> WP["Arm UFFDIO_WRITEPROTECT"]
        WP --> Resume["Resume Parent VM"]
        Resume --> Copy["Background Bulk Copy & Fault Handler"]
    end

    style Start fill:none,stroke:#000,stroke-width:1px
    style UFFD fill:none,stroke:#000,stroke-width:1px
    style Pause fill:none,stroke:#000,stroke-width:1px
    style Vmstate fill:none,stroke:#000,stroke-width:1px
    style WP fill:none,stroke:#000,stroke-width:1px
    style Resume fill:none,stroke:#000,stroke-width:1px
    style Copy fill:none,stroke:#000,stroke-width:1px
```
*Sources: `docs/VENDORED-FIRECRACKER.md:7-20` [docs/VENDORED-FIRECRACKER.md:7-20](), `DESIGN-v0.4-PHASE6.md:14-22` [DESIGN-v0.4-PHASE6.md:14-22]()*

Sources: `docs/VENDORED-FIRECRACKER.md:7-73` [docs/VENDORED-FIRECRACKER.md:7-72](), `DESIGN-v0.4-PHASE6.md:1-72` [DESIGN-v0.4-PHASE6.md:1-72]()

---

## 3.3 Guest Rootfs, Kernel & Agent

Guest environments are built using reproducible scripts (`build-rootfs.sh`) bundled with a custom minimalist kernel and the `rootfs-init` guest agent. The agent runs inside the microVM via a dedicated serial/vsock channel, orchestrating file streaming, environment configuration, and execution health checks.

For detailed instructions on rootfs generation, kernel compilation, and agent test suites, see [Guest Rootfs, Kernel & Agent](#3.3).

Sources: `docs/VENDORED-FIRECRACKER.md:44-51` [docs/VENDORED-FIRECRACKER.md:44-51]()

---

## 3.4 CLI (`sandstorm-cli`)

The `sandstorm-cli` utility exposes administrative and developer verbs for managing the MicroVM backend. It provides introspection commands (`doctor`), benchmarking suites (`bench`, `wp_bench`), sandbox control interfaces (`sandbox`), and image registry interactions (`hub pull/pack`, `from-image`).

For detailed documentation on CLI verbs and developer console simulations, see [CLI (sandstorm-cli)](#3.4).

Sources: `scripts/dev/test-wp-uffd-memfd.py:1-40` [scripts/dev/test-wp-uffd-memfd.py:1-40]()

---

# Page: Snapshots, Chains & Branching

# Snapshots, Chains & Branching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DESIGN-v0.4-USER-API.md](DESIGN-v0.4-USER-API.md)
- [bench/chain-spawn/RESULTS-v0.5.md](bench/chain-spawn/RESULTS-v0.5.md)
- [bench/chain-spawn/bench-chain-spawn.py](bench/chain-spawn/bench-chain-spawn.py)
- [bench/chain-spawn/bench.log](bench/chain-spawn/bench.log)
- [bench/chain-spawn/chain-build.csv](bench/chain-spawn/chain-build.csv)
- [bench/chain-spawn/chain-spawn.csv](bench/chain-spawn/chain-spawn.csv)
- [bench/chain-spawn/correctness.csv](bench/chain-spawn/correctness.csv)
- [bench/pause-window/multi-branch-sweep.csv](bench/pause-window/multi-branch-sweep.csv)
- [bench/pause-window/sweep-multi-branch.sh](bench/pause-window/sweep-multi-branch.sh)
- [docs/design/diff-snapshots.md](docs/design/diff-snapshots.md)

</details>



## Purpose and Scope
This page documents the technical architecture of snapshot chains, diff snapshots, and fork-on-write (CoW) branching semantics within Sandstorm's microVM backend (`sandstorm-vmm`). It details how Sandstorm minimizes microVM pause windows during `BRANCH` operations by transitioning from full memory dumps to sparse diff snapshots (`snapshot_type: "Diff"`), manages per-sandbox shadow memory files, and implements multi-layer snapshot chaining for rapid instantiation without full disk duplication.

Sources: `docs/design/diff-snapshots.md`(), `DESIGN-v0.4-USER-API.md`()

---

## Diff Snapshots and Shadow File Mechanics
To avoid the high latency of serializing full memory images (such as writing 4 GiB of guest RAM during every branch), Sandstorm leverages Firecracker's dirty page tracking (`track_dirty_pages: true` on `/machine-config`) and sparse diff snapshots.

### Mechanism and Data Flow
When a source sandbox branches, the daemon coordinates memory state extraction using sparse files and shadow copies:

```mermaid
graph TD
    subgraph "Natural Language Space to Code Entity Space"
    SourceVM["Source MicroVM"] -->| "triggers branch" | API["sandstorm-controller API"]
    API -->| "calls" | VmSnap["Vm::snapshot_diff_to"]
    VmSnap -->| "generates sparse file" | DiffFile["memory_diff (sparse)"]
    DiffFile -->| "merged by background task" | ShadowFile["shadow_file (per-sandbox)"]
    ShadowFile -->| "mmap MAP_PRIVATE" | ChildVM["Child MicroVM RAM"]
    end

    style VmSnap stroke:#333,stroke-width:2px
    style DiffFile stroke:#333,stroke-width:2px
    style ShadowFile stroke:#333,stroke-width:2px
    style ChildVM stroke:#333,stroke-width:2px
```
*Figure 1: Diff snapshot generation, merging pipeline, and code entity mappings.*

Sources: `docs/design/diff-snapshots.md`()

1. The daemon pauses the source virtual machine via the Firecracker API (`snapshot/create` with `snapshot_type: "Diff"`) [docs/design/diff-snapshots.md:48-49]().
2. Firecracker writes a sparse diff file (`memory_diff`) containing only pages dirtied since the last snapshot or boot, using `lseek(SEEK_HOLE)` over clean regions [docs/design/diff-snapshots.md:23-25]().
3. The dirty bitmap is cleared, resetting the tracking window [docs/design/diff-snapshots.md:28-29]().
4. A background task merges the sparse `memory_diff` onto a per-sandbox shadow memory file (`shadow_file`) via `apply_diff`, keeping overhead proportional to $O(\text{dirty pages})$ rather than $O(\text{memory size})$ [docs/design/diff-snapshots.md:52-55]().
5. Child microVMs spawn by memory-mapping the shadow file via `mmap(shadow_file, MAP_PRIVATE)` [docs/design/diff-snapshots.md:56]().

### API and Data Structures
The core Rust interface defined in `sandstorm-vmm` exposes the following components:

| Function / Struct | Role / Behavior |
|---|---|
| `Vm::snapshot_diff_to` | Writes vmstate and a sparse `memory_diff` file containing only dirtied pages [docs/design/diff-snapshots.md:107-116]() |
| `DiffSnapshot` | Struct containing `vmstate`, `memory_diff`, `logical_size_bytes`, and `volumes` specs [docs/design/diff-snapshots.md:118-125]() |
| `apply_diff` | Merges non-hole pages from a sparse diff file onto a base `memory.bin` in place [docs/design/diff-snapshots.md:127-130]() |

Sources: `docs/design/diff-snapshots.md`()

---

## Snapshot Chains and Branching Topology
Sandstorm v0.5 introduces stacked diff snapshot chains, allowing child microVMs to spawn directly from a chain head while preserving parent-child lineage.

### Chain Architecture & Reconstruction
A chain consists of a base image (Layer 0) followed by sequential diff layers. When spawning a sandbox from a chain head, the daemon resolves the parent lineage, verifies content hashes, and assembles the memory state.

```mermaid
graph LR
    subgraph "Chain Architecture & Code Mapping"
    L0["demo-pyt (L0 Base)"] -->| "parent_tag" | L1["chain-bench-l1 (L1)"]
    L1 -->| "parent_tag" | L2["chain-bench-l2 (L2)"]
    L2 -->| "parent_tag" | L3["chain-bench-l3 (L3)"]
    L3 -->| "assembled via registry" | Asm["crates/sandstorm-vmm/src/lib.rs"]
    end

    style L0 stroke:#333,stroke-width:2px
    style L1 stroke:#333,stroke-width:2px
    style L2 stroke:#333,stroke-width:2px
    style L3 stroke:#333,stroke-width:2px
    style Asm stroke:#333,stroke-width:2px
```
*Figure 2: Multi-layer snapshot chain hierarchy and controller assembly mapping.*

Sources: `bench/chain-spawn/RESULTS-v0.5.md`(), `bench/chain-spawn/bench-chain-spawn.py`()

### Storage and Runtime Tax
Benchmark results across depth-0 to depth-3 chains illustrate the trade-offs between chain depth and spawn latency:

| Chain Depth | Head Label | p50 Spawn Latency (ms) | Correctness Pass Rate |
|---|---|---|---|
| Depth 0 | `demo-pyt` (L0) | 59 ms [bench/chain-spawn/RESULTS-v0.5.md:62]() | 0/10 (Control) [bench/chain-spawn/RESULTS-v0.5.md:94]() |
| Depth 1 | `chain-bench-l1` (L1) | 751 ms [bench/chain-spawn/RESULTS-v0.5.md:63]() | 10/10 [bench/chain-spawn/RESULTS-v0.5.md:95]() |
| Depth 2 | `chain-bench-l2` (L2) | 1,222 ms [bench/chain-spawn/RESULTS-v0.5.md:64]() | 20/20 [bench/chain-spawn/RESULTS-v0.5.md:96]() |
| Depth 3 | `chain-bench-l3` (L3) | 1,668 ms [bench/chain-spawn/RESULTS-v0.5.md:65]() | 30/30 [bench/chain-spawn/RESULTS-v0.5.md:97]() |

The runtime tax is approximately **+460 ms per added link**, primarily due to the SHA-256 verification pass over the 512 MiB base memory image during chain traversal and assembly [bench/chain-spawn/RESULTS-v0.5.md:9]().

Sources: `bench/chain-spawn/RESULTS-v0.5.md`()

---

## Live Fork Semantics & Pause-Window Reduction
To achieve sub-50 ms branching without interrupting active guest workloads, v0.4 introduces `--live` branching mode using userfaultfd write-protection (`UFFD_WP`) and async dirty-page copying.

### Comparison of Branch Modes
Caller-facing APIs and CLI verbs support different isolation and pause trade-offs:

| Mode Flag | Source Pause Time | Persistence Flow | Use Case |
|---|---|---|---|
| `--full` | ~1,000–4,000 ms [docs/design/diff-snapshots.md:9-10]() | Synchronous full memory dump | Standard fallback |
| `--diff` | ~60–250 ms [docs/design/diff-snapshots.md:58-60]() | Synchronous diff memory dump | Moderate performance |
| `--live` | ~3–10 ms [DESIGN-v0.4-USER-API.md:27-28]() | Asynchronous background copy | High-frequency agent branching |

Sources: `DESIGN-v0.4-USER-API.md`(), `docs/design/diff-snapshots.md`()

---

## Benchmarking & Verification Sweeps
Multi-branch sweeps validate that consecutive diff operations correctly reset dirty windows and maintain stable pause durations.

```bash
# Example multi-branch sweep invocation
sweep-multi-branch.sh --tag mem-2048 --iterations 5
```

Data collected from `sweep-multi-branch.sh` indicates that physical bytes written per diff stay bounded to active working sets (approx. 390 KB to 1.1 MB per branch interval), preventing memory bloat across sequential branches.

Sources: `bench/pause-window/sweep-multi-branch.sh`(), `bench/pause-window/multi-branch-sweep.csv`()

---

# Page: Userfaultfd & Live Fork

# Userfaultfd & Live Fork

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [0001-feat-mem-backend-shared-option-for-MAP-SHARED.patch](0001-feat-mem-backend-shared-option-for-MAP-SHARED.patch)
- [DESIGN-v0.4-PHASE3-SPIKE.md](DESIGN-v0.4-PHASE3-SPIKE.md)
- [FIRECRACKER-UPSTREAM-PROPOSAL.md](FIRECRACKER-UPSTREAM-PROPOSAL.md)
- [docs/INTEGRATION-BOXLITE.md](docs/INTEGRATION-BOXLITE.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [docs/assets/doctor-14pass.webp](docs/assets/doctor-14pass.webp)
- [docs/design/userfaultfd.md](docs/design/userfaultfd.md)
- [experiments/v0.4-kvm-uffd-wp-poc/Cargo.toml](experiments/v0.4-kvm-uffd-wp-poc/Cargo.toml)
- [experiments/v0.4-kvm-uffd-wp-poc/RESULTS.md](experiments/v0.4-kvm-uffd-wp-poc/RESULTS.md)
- [experiments/v0.4-kvm-uffd-wp-poc/src/main.rs](experiments/v0.4-kvm-uffd-wp-poc/src/main.rs)
- [experiments/v0.4-kvm-uffd-wp-poc/src/uffd_raw.rs](experiments/v0.4-kvm-uffd-wp-poc/src/uffd_raw.rs)
- [experiments/v0.4-memfd-share-spike/README.md](experiments/v0.4-memfd-share-spike/README.md)
- [experiments/v0.4-memfd-share-spike/map-private-test.py](experiments/v0.4-memfd-share-spike/map-private-test.py)
- [experiments/v0.4-memfd-share-spike/spike.py](experiments/v0.4-memfd-share-spike/spike.py)
- [experiments/v0.4-restore-poc/Cargo.toml](experiments/v0.4-restore-poc/Cargo.toml)
- [experiments/v0.4-restore-poc/RESULTS.md](experiments/v0.4-restore-poc/RESULTS.md)
- [experiments/v0.4-restore-poc/src/main.rs](experiments/v0.4-restore-poc/src/main.rs)
- [scripts/dev/test-shared.sh](scripts/dev/test-shared.sh)

</details>



## Purpose and Scope
This page details the architectural design, spike results, upstream Firecracker patch, and implementation of the `sandstorm-uffd` crate (`wp_snapshot.rs`, `raw.rs`, `probe.rs`). It covers how Sandstorm achieves sub-10 ms live branching ("live fork") using `UFFDIO_WRITEPROTECT` (UFFD_WP), `memfd` backing with `MAP_SHARED` semantics, and cooperative guest memory observation.

Sources: `docs/design/userfaultfd.md:1-83()`, `DESIGN-v0.4-PHASE3-SPIKE.md:1-40()`

---

## 1. Architectural Design & The CoW Dilemma

In standard microVM restoration, Firecracker mmaps guest memory using `MAP_PRIVATE` [FIRECRACKER-UPSTREAM-PROPOSAL.md:18-38()]. While this enables efficient kernel-managed page-cache deduplication for clean pages across multiple children, it introduces a severe latency penalty during live branching (`POST /v1/sandboxes/:id/branch`). The source VM must be paused while `vm.snapshot_to()` synchronously flushes `memory.bin` to disk—taking anywhere from 150 ms (tmpfs) to several seconds (SATA SSD) depending on guest memory size [docs/design/userfaultfd.md:20-33()].

A naive implementation replacing `File` backends with userfaultfd (`MemoryBackend::Userfault`) fails because `UFFDIO_COPY`-based fault handling forces every child to instantiate private copies of faulted pages, destroying memory-efficient fan-out [docs/design/userfaultfd.md:39-81()].

To solve this without sacrificing density, Sandstorm designed a **write-protect-mediated live fork** using `memfd` and `UFFD_WP`:
1. Source VM guest RAM is backed by an anonymous `memfd` rather than a tmpfs file [docs/design/userfaultfd.md:83-107()].
2. Firecracker mmaps the `memfd` with `MAP_SHARED` [FIRECRACKER-UPSTREAM-PROPOSAL.md:40-57()].
3. At branch time, the controller arms `UFFDIO_WRITEPROTECT` on the backing memory region [docs/design/userfaultfd.md:109-124()].
4. The source VM resumes instantly (~3 ms pause window), while an asynchronous background handler captures dirtied pages via userfaultfd events [docs/design/userfaultfd.md:109-129()].

```mermaid
graph TD
    subcode["Code Entity Space"]
    SourceVM[""vmm::vstate::memory::snapshot_file""] --> Memfd[""nix::sys::memfd::memfd_create""]
    Memfd --> SharedMap[""libc::MAP_SHARED""]
    SharedMap --> UffdReg[""sandstorm_uffd::raw::register_wp""]
    UffdReg --> WpBranch[""sandstorm_uffd::wp_snapshot::WpBranch""]

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Natural Language to Code Entity Mapping for Live Fork*

Sources: `docs/design/userfaultfd.md:39-129()`, `FIRECRACKER-UPSTREAM-PROPOSAL.md:40-67()`

---

## 2. The Memfd `MAP_SHARED` Spike & Upstream Firecracker Patch

### The Firecracker Blocker
Upstream Firecracker hardcodes `libc::MAP_PRIVATE` when restoring guest memory from files [FIRECRACKER-UPSTREAM-PROPOSAL.md:18-33()]. Because `MAP_PRIVATE` isolates guest writes via copy-on-write, an external process holding an mmap of the same backing file cannot observe guest writes through its own view [FIRECRACKER-UPSTREAM-PROPOSAL.md:40-66()].

### The Cross-Process `memfd` Spike
Empirical spikes proved that a `memfd` created by a parent process can be securely opened by a child (or external controller) via procfs (`/proc/<pid>/fd/<N>`), and writes made through shared mappings propagate correctly when `MAP_SHARED` is used [experiments/v0.4-memfd-share-spike/spike.py:1-77(), experiments/v0.4-memfd-share-spike/map-private-test.py:1-120()].

### The Upstream Patch (`mem_backend.shared`)
To expose `MAP_SHARED` without breaking existing users, Sandstorm developed an opt-in patch for Firecracker (`deeplethe/firecracker:sandstorm-v0.4-mem-backend-shared-v1.12`) [DESIGN-v0.4-PHASE3-SPIKE.md:1-5()]:

```rust
// Extracted from Firecracker vmm config / persist modules
pub struct MemBackendConfig {
    pub backend_type: MemBackendType,
    pub backend_path: PathBuf,
    #[serde(default)]
    pub shared: bool,
}
```
*(See patch implementation details in `0001-feat-mem-backend-shared-option-for-MAP-SHARED.patch:91-140()`)*

Operators can verify the patch using the development script `scripts/dev/test-shared.sh`, which asserts that `shared: true` results in `rw-s` (MAP_SHARED) permissions in `/proc/<pid>/maps` [scripts/dev/test-shared.sh:1-86()].

```mermaid
graph TD
    subcode2["Code Entity Space"]
    ConfigParse[""api_server::request::snapshot::parse_put_snapshot_load""] --> Restoring[""vmm::persist::restore_from_snapshot""]
    Restoring --> MemFromFile[""vmm::persist::guest_memory_from_file""]
    MemFromFile --> SnapFile[""vmm::vstate::memory::snapshot_file""]
    SnapFile --> MmapCall[""libc::mmap(MAP_SHARED)""]

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Snapshot Restore Data Flow and `MAP_SHARED` Branching*

Sources: `DESIGN-v0.4-PHASE3-SPIKE.md:1-120()`, `FIRECRACKER-UPSTREAM-PROPOSAL.md:1-180()`, `0001-feat-mem-backend-shared-option-for-MAP-SHARED.patch:1-140()`, `scripts/dev/test-shared.sh:1-86()`

---

## 3. UFFD_WP & KVM Integration Proof of Concept

A critical architectural question for UFFD_WP-based live branching is whether write-protection armed on host virtual memory addresses (VMAs) correctly intercepts writes performed by a KVM guest through Extended Page Tables (EPT) or Nested Page Tables (NPT) [experiments/v0.4-kvm-uffd-wp-poc/src/main.rs:1-33()].

The integration PoC (`experiments/v0.4-kvm-uffd-wp-poc/`) validates this mechanic:
1. Creates a 1 MiB `memfd`, mmaps it with `MAP_SHARED`, and registers it with `uffd` in write-protect mode (`UFFDIO_WRITEPROTECT`) [experiments/v0.4-kvm-uffd-wp-poc/src/main.rs:64-141()].
2. Boots a test VCPU executing a real-mode write instruction (`mov [0x1000], al`) [experiments/v0.4-kvm-uffd-wp-poc/src/main.rs:55-130()].
3. Asserts that the uffd background thread successfully catches the page fault event via MMU notifiers, copies the pre-write marker into a snapshot buffer, and clears write-protection to let the guest proceed [experiments/v0.4-kvm-uffd-wp-poc/src/main.rs:142-175()].

Sources: `experiments/v0.4-kvm-uffd-wp-poc/src/main.rs:1-175()`

---

## 4. Component Architecture (`sandstorm-uffd`)

The `sandstorm-uffd` crate implements the user-space fault handling and write-protection snapshot primitives. The core modules and their responsibilities are outlined below:

| Module | Key Functions / Structs | Role |
| :--- | :--- | :--- |
| `wp_snapshot.rs` | `WpBranch`, `begin()`, `bulk_copy_clean()`, `finalize()` | Orchestrates the UFFD_WP arming, dirty page collection, and asynchronous snapshot generation during live fork. |
| `raw.rs` | `create_uffd()`, `register_wp()`, `writeprotect()` | Safe Rust wrappers around raw userfaultfd ioctl calls (`UFFDIO_REGISTER`, `UFFDIO_WRITEPROTECT`). |
| `probe.rs` | Kernel feature detection | Verifies host kernel support for `UFFDIO_FEATURE_PAGEFAULT_FLAG_WP` and unprivileged userfaultfd permissions. |

Sources: `docs/design/userfaultfd.md:1-137()`, `DESIGN-v0.4-PHASE3-SPIKE.md:1-20()`

---

# Page: Guest Rootfs, Kernel & Agent

# Guest Rootfs, Kernel & Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rootfs-init/tests/test_agent_env.py](rootfs-init/tests/test_agent_env.py)
- [rootfs-init/tests/test_agent_stream.py](rootfs-init/tests/test_agent_stream.py)
- [scripts/build-guest-kernel.sh](scripts/build-guest-kernel.sh)
- [scripts/build-rootfs.sh](scripts/build-rootfs.sh)
- [scripts/host-tap.sh](scripts/host-tap.sh)
- [scripts/install-guest-kernel.sh](scripts/install-guest-kernel.sh)
- [scripts/netns-setup.sh](scripts/netns-setup.sh)
- [scripts/setup-host.sh](scripts/setup-host.sh)
- [scripts/tests/build-rootfs-cleanup-static.sh](scripts/tests/build-rootfs-cleanup-static.sh)

</details>



## Purpose and Scope
This section covers the creation of bootable guest root filesystems (`scripts/build-rootfs.sh`), guest kernel acquisition and compilation (`scripts/install-guest-kernel.sh`, `scripts/build-guest-kernel.sh`), and the internal architecture of the guest agent and initialization script (`rootfs-init/sandstorm-agent.py`), alongside their corresponding test suites (`rootfs-init/tests/test_agent_env.py`, `rootfs-init/tests/test_agent_stream.py`).

---

## 1. Rootfs Construction (`build-rootfs.sh`)

The script `scripts/build-rootfs.sh` builds a writable ext4 root filesystem from any Docker image, pre-installing requested packages and embedding the Sandstorm guest agent [scripts/build-rootfs.sh:1-33]().

### Implementation Steps
1. **Container Export**: Pulls or inspects the source image, creates an unstarted container instance, and exports its filesystem using `docker export` piped into `tar` inside a secure temporary directory (`/tmp/sandstorm-rootfs-XXXXX`) [scripts/build-rootfs.sh:35-86]().
2. **Environment Materialization**: Extracts the Docker image's `Config.Env` `PATH` and writes it to `/etc/environment`. This ensures toolchains (such as Go or Cargo) installed in custom Docker paths are correctly recognized by the guest agent [scripts/build-rootfs.sh:88-108]().
3. **Chroot APT Installation**: Binds `/proc`, `/sys`, and `/dev` into the work directory and executes `chroot` to run `apt-get install` non-interactively for any extra packages requested, followed by cache cleaning [scripts/build-rootfs.sh:110-134]().
4. **Agent Integration**: Copies `sandstorm-init.sh` and `sandstorm-agent.py` into the rootfs root and removes the root password for development convenience [scripts/build-rootfs.sh:137-150]().
5. **Sparse Image Generation**: Uses `truncate` to allocate a sparse file of specified size (default 2048 MiB) and runs `mkfs.ext4` with `-d` to populate it from the rootfs directory tree atomically [scripts/build-rootfs.sh:152-170]().

### Safety and Cleanup
To prevent regression of issue #264, the `cleanup()` function explicitly verifies that bind mounts (`dev`, `sys`, `proc`) are unmounted and uses path validation before executing `rm -rf` on temporary directories [scripts/build-rootfs.sh:41-61](), which is validated by static testing [scripts/tests/build-rootfs-cleanup-static.sh:1-10]().

```mermaid
graph TD
    A["Image: build-rootfs.sh"] --> B["docker create"]
    B --> C["docker export"]
    C --> D["Extract Config.Env PATH"]
    D --> E["Bind Mounts /proc /sys /dev"]
    E --> F["chroot apt-get install"]
    F --> G["Install sandstorm-agent.py"]
    G --> H["truncate + mkfs.ext4"]
    
    subgraph "Cleanup Guard"
    I["script: cleanup()"] --> J["umount -l"]
    J --> K["mountpoint check"]
    K --> L["rm -rf /tmp/sandstorm-rootfs-*"]
    end

    Sources: scripts/build-rootfs.sh:1-170, scripts/tests/build-rootfs-cleanup-static.sh:1-11
```

Sources: `scripts/build-rootfs.sh:1-170`, `scripts/tests/build-rootfs-cleanup-static.sh:1-11`

---

## 2. Guest Kernel (`install-guest-kernel.sh` & `build-guest-kernel.sh`)

Sandstorm microVMs require a modern Linux kernel to prevent CRNG starvation and initialization stalls (issues #218 and #225) [scripts/install-guest-kernel.sh:12-18](). Two paths are supported: downloading an official Firecracker CI image or building from source.

### Download Path (`install-guest-kernel.sh`)
By default, `scripts/install-guest-kernel.sh` fetches Firecracker's CI-blessed `vmlinux-6.1.141` from AWS S3, verifies its SHA-256 checksum against a pinned constant (`EXPECTED_SHA256`), and installs it to `/var/lib/sandstorm/kernels/vmlinux` [scripts/install-guest-kernel.sh:40-93]().

### Build Path (`build-guest-kernel.sh`)
When `--build` is specified, the script invokes `scripts/build-guest-kernel.sh`, which performs the following steps:
1. Clones a shallow copy of Linux 6.1 LTS (`--branch v6.1 --depth 1`) [scripts/build-guest-kernel.sh:54-97]().
2. Downloads Firecracker's reference microvm configuration for x86_64 [scripts/build-guest-kernel.sh:62-105]().
3. Asserts entropy-relevant flags are enabled: `CONFIG_HW_RANDOM_VIRTIO`, `CONFIG_RANDOM_TRUST_CPU`, and `CONFIG_VMGENID` [scripts/build-guest-kernel.sh:107-115]().
4. Compiles `vmlinux` using all available CPU cores via `make vmlinux -j$(nproc)` [scripts/build-guest-kernel.sh:117-122]().

Sources: `scripts/install-guest-kernel.sh:1-118`, `scripts/build-guest-kernel.sh:1-143`

---

## 3. Guest Init & Agent (`sandstorm-agent.py`)

The guest agent runs inside the microVM, communicating over a Unix domain socket or vsock channel to manage command execution, streaming I/O, and environment variable resolution.

### Key Functions and Modules
* `_load_container_env(path)`: Parses container environment files like `/etc/environment`, stripping quotes and handling `=` assignments while ignoring comments [rootfs-init/tests/test_agent_env.py:62-130]().
* `_subprocess_env(caller_env)`: Merges caller-supplied environment variables on top of the base container environment (`GUEST_ENV`) [rootfs-init/tests/test_agent_env.py:132-169]().
* `BufferedLineReader`: Implements non-blocking line buffering via `has_complete_line()` and `try_readline()` to process incoming frames without blocking on socket reads [rootfs-init/tests/test_agent_stream.py:74-129]().

```mermaid
graph TD
    A["socket conn"] --> B["BufferedLineReader"]
    B --> C["has_complete_line()"]
    C --> D["try_readline()"]
    D --> E["handle() dispatch loop"]
    E --> F["_load_container_env()"]
    E --> G["_subprocess_env()"]
    G --> H["Subprocess PTY / Pipe Execution"]

    Sources: rootfs-init/tests/test_agent_stream.py:74-129, rootfs-init/tests/test_agent_env.py:62-169
```

Sources: `rootfs-init/tests/test_agent_stream.py:74-129`, `rootfs-init/tests/test_agent_env.py:62-169`

---

## 4. Testing Suite for Agent & Rootfs

The codebase includes robust test harnesses for validating both agent environment semantics and coalesced stream frames.

### Environment Unit Tests (`test_agent_env.py`)
`TestLoadContainerEnv` validates parsing of simple key-value pairs, quoted strings, comments, and missing files [rootfs-init/tests/test_agent_env.py:59-130](). `TestSubprocessEnv` tests merging behavior, ensuring caller overrides take precedence while preserving guest variables like `PATH` and `CARGO_HOME` [rootfs-init/tests/test_agent_env.py:132-169]().

### Stream & Coalesced Frame Tests (`test_agent_stream.py`)
`TestBufferedLineReaderCoalesced` and `TestHandleStreamCoalescedFrame` verify that when an initial stream request and the first input message arrive in a single TCP read, `BufferedLineReader` retains the excess input and delivers it properly without hanging [rootfs-init/tests/test_agent_stream.py:74-191]().

Sources: `rootfs-init/tests/test_agent_env.py:1-184`, `rootfs-init/tests/test_agent_stream.py:1-191`

---

# Page: CLI (sandstorm-cli)

# CLI (sandstorm-cli)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [docs/HUB.md](docs/HUB.md)
- [registry.json](registry.json)
- [scripts/dev/console-sim.py](scripts/dev/console-sim.py)
- [scripts/dev/cross-machine.sh](scripts/dev/cross-machine.sh)
- [sdk/python/pyproject.toml](sdk/python/pyproject.toml)

</details>



## Purpose and Scope
This leaf page covers the implementation, verb structure, and data flows of the `sandstorm` command-line interface (`sandstorm-cli`), located within the Sandstorm workspace [Cargo.toml:6](). The CLI serves as the primary operator and developer touchpoint, providing command verbs for fleet diagnostics (`doctor`), microVM performance testing (`bench`, `wp_bench`), sandbox lifecycle management (`sandbox`), snapshot registry distribution (`hub pull`, `hub pack`), and image translation (`from-image`). Additionally, this page examines developer simulation tools like `console-sim.py` for testing management UI consoles against synthetic node fleets [scripts/dev/console-sim.py:1-149]().

---

## 1. CLI Command Surface & Architecture

The `sandstorm` command-line utility is built using `clap` with derive macros [Cargo.toml:29]() to parse arguments and environment variables prefixed with `SANDSTORM_*` [CHANGELOG.md:13](). It acts as a thin client over the local daemon (`sandstormd`) or interacts directly with storage layers, snapshots, and remote registries.

### Verb Summary Table

| Verb / Subcommand | Description | Key Parameters |
| :--- | :--- | :--- |
| `doctor` | Runs host pre-flight checks (KVM availability, `userfaultfd` support, cgroup controllers, runsc/Firecracker binaries). | `--strict`, `--json` |
| `bench` / `wp_bench` | Executes microVM branching benchmarks and Userfaultfd Write-Protection (`UFFD_WP`) fault-storm tests. | `--iterations`, `--concurrency` |
| `sandbox` | Manages active sandboxes (list, inspect, terminate, exec). | `list`, `inspect`, `delete`, `exec` |
| `hub pull` | Fetches snapshot packs from the sandstorm Hub registry (`registry.json`) or custom mirrors [registry.json:1-3](), [docs/HUB.md:1-27](). | `<owner>/<name>`, `--hub`, `--tag` |
| `hub pack` | Compresses snapshot directories into v1 or v2 `.sandstorm-snapshot.tar.zst` bundles with rootfs sidecars [docs/HUB.md:50-108](). | `<snapshot-dir>`, `--output` |
| `from-image` | Converts standard container images or raw rootfs tarballs into Sandstorm-compatible ext4 rootfs files. | `--image`, `--output` |

### Diagram: CLI Command Dispatch to Internal Modules

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Operator / Developer CLI Request"]
        A["sandstorm hub pull deeplethe/python-numpy"] --> B[CLI Argument Parser]
        C["sandstorm doctor"] --> B
        D["sandstorm sandbox list"] --> B
    end

    subgraph CodeEntitySpace["sandstorm-cli Crates & Handlers"]
        B --> E["crates/sandstorm-cli/src/main.rs"]
        E --> F["HubClient::pull()"]
        E --> G["DoctorCommand::run()"]
        E --> H["SandboxClient::list_all()"]
        F --> I["registry.json Fetcher"]
        F --> J["Zstd Tarball Extractor"]
    end

    F -.-> K["docs/HUB.md"]
    I -.-> L["registry.json"]

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:1px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Association between operator CLI commands and underlying `sandstorm-cli` handlers.*

Sources: [Cargo.toml:6](), [registry.json:1-3](), [docs/HUB.md:1-27]()

---

## 2. Diagnostic & Benchmarking Verbs (`doctor`, `bench`, `wp_bench`)

### Host Diagnostics (`doctor`)
The `doctor` verb validates the virtualization and isolation capabilities of the host machine prior to daemon initialization:
* **KVM Subsystem**: Verifies `/dev/kvm` read/write permissions and CPU virtualization flags (`vmx`, `svm`).
* **Userfaultfd**: Checks kernel support for `UFFD_FEATURE_THREAD_ID` and `UFFD_FEATURE_PAGE_FAULT_FLAG_WP` required by `sandstorm-uffd` [Cargo.toml:7]().
* **Cgroups v2**: Ensures unified cgroup hierarchy mounts are active for memory, cpuset, and pids controllers.
* **Runtime Binaries**: Locates and validates `runsc` (gVisor) or Firecracker binary paths and socket directories.

### Performance Benchmarks (`bench`, `wp_bench`)
* `bench`: Measures fork-on-write branch latency by spawning microVM or sandbox clones from warm memory snapshots and timing the first successful response or state clone.
* `wp_bench`: Stress-tests the Userfaultfd write-protection tracking overhead (`UFFD_WP`) by triggering high-frequency dirtying sweeps across memory regions and measuring page-fault handling latency.

Sources: [Cargo.toml:6-12](), [CHANGELOG.md:1-126]()

---

## 3. Sandbox Management and Image Translation (`sandbox`, `from-image`)

### Sandbox Subcommands
The `sandbox` verb family interfaces directly with the master control plane or local node agent sockets:
* `sandstorm sandbox list`: Queries active sandboxes, returning UUIDs, associated memory tiers (Hot, Frozen, Snapshot, Detached), and gateway proxy ports [CHANGELOG.md:119-124]().
* `sandstorm sandbox delete <id>`: Issues a tear-down request, releasing network namespaces (`netns`), veth interfaces, and host-side port proxy rules.

### Rootfs Conversion (`from-image`)
The `from-image` command takes container layers or standard OCI image tarballs and provisions them into the layout required by the microVM backend:
1. Extracts root layers into an `ext4` filesystem image of fixed or dynamic size.
2. Applies guest agent bootstrap hooks (`sandstorm-agent.py` and guest init scripts).
3. Caches the resulting rootfs in `/var/cache/sandstorm/<image>.ext4` or `$SANDSTORM_RUN_CACHE` as a content-addressed artifact [docs/HUB.md:69-79]().

Sources: [docs/HUB.md:69-79](), [CHANGELOG.md:119-124]()

---

## 4. Hub Registry Integration (`hub pull`, `hub pack`)

The Hub architecture provides namespace-resolved snapshot distribution without a central database or authentication service, relying on `registry.json` and GitHub Releases asset storage [registry.json:1-3](), [docs/HUB.md:1-27]().

### Hub Pull Data Flow
When a user executes `sandstorm pull <owner>/<name>`:
1. The CLI fetches `registry.json` from the canonical GitHub raw URL (or overrides via `--hub <url>` / `SANDSTORM_HUB_URL`) [registry.json:1-3](), [docs/HUB.md:26-27]().
2. It locates the requested package version, extraction memory requirements, and download URL [registry.json:5-28]().
3. It downloads the `.sandstorm-snapshot.tar.zst` bundle and verifies its SHA-256 checksum [registry.json:10](), [docs/HUB.md:22-24]().
4. If a rootfs sidecar (`<sha256>.rootfs.zst`) is referenced in the manifest, it downloads and places it into the secure rootfs cache directory, validating that target paths reside strictly inside sandstorm-managed directories (preventing path traversal attacks) [docs/HUB.md:72-85]().

### Diagram: Hub Pull and Verification Pipeline

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Operator Command"]
        A["sandstorm pull deeplethe/postgres-fixture"] --> B["HubClient"]
    end

    subgraph CodeEntitySpace["Registry & Extraction Execution"]
        B --> C["Fetch registry.json"]
        C --> D["Parse Package Metadata & SHA-256"]
        D --> E["Download .sandstorm-snapshot.tar.zst"]
        E --> F["Verify Tarball Checksum"]
        F --> G["Extract Chain Links (v1 or v2)"]
        G --> H["Validate & Place Rootfs Sidecar .rootfs.zst"]
    end

    C -.-> I["registry.json"]
    E -.-> J["GitHub Releases Asset"]
    H -.-> K["docs/HUB.md"]

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:1px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Data flow and validation steps during a `sandstorm hub pull` operation.*

Sources: [registry.json:1-130](), [docs/HUB.md:1-147]()

---

## 5. Developer Console & Fleet Simulation (`console-sim.py`)

To facilitate frontend and CLI development against simulated fleets without deploying physical multi-node clusters, the repository provides `scripts/dev/console-sim.py` [scripts/dev/console-sim.py:1-149]().

### Simulation Architecture
* **Node Threads (`Node` class)**: Spawns independent threads simulating edge worker nodes (`edge-1`, `edge-2`, etc.) [scripts/dev/console-sim.py:44-108](). Each simulated node periodically polls the master control plane (`POST /v1/node/poll`), reporting free memory, PSI pressure averages (`pressure_some_avg10`), and held sandbox tiers [scripts/dev/console-sim.py:74-88]().
* **Command Processing**: Interprets master commands (`create`, `set_tier`, `destroy`), periodically injecting synthetic failures (e.g., OOM conditions, gofer process exits) to test control plane resiliency [scripts/dev/console-sim.py:89-106]().
* **Client Workload Generator (`client()` function)**: Simulates fluctuating API traffic creating and deleting sandboxes (`POST /v1/sandboxes`, `DELETE /v1/sandboxes/{id}`) with Poisson-distributed request rates [scripts/dev/console-sim.py:110-131]().

Sources: [scripts/dev/console-sim.py:1-149]()

---

# Page: APIs and SDKs

# APIs and SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-npm.yml](.github/workflows/publish-npm.yml)
- [docs/API.md](docs/API.md)
- [recipes/langgraph-react/requirements.txt](recipes/langgraph-react/requirements.txt)
- [sdk/typescript/README.md](sdk/typescript/README.md)
- [sdk/typescript/package-lock.json](sdk/typescript/package-lock.json)
- [sdk/typescript/package.json](sdk/typescript/package.json)

</details>



## Purpose and Scope

This page provides a high-level overview of the external interfaces exposed by the Sandstorm control plane. Sandstorm offers a JSON/HTTP REST API (`/v1`) for direct integration, alongside official client libraries and bindings in Python, TypeScript, and the Model Context Protocol (MCP). These interfaces allow external services, orchestration tools, and AI agents to programmatically provision, snapshot, branch, and execute code inside isolated microVMs or sandboxes.

For granular endpoint specifications, package structures, and implementation details, refer to the respective child pages:
- [HTTP /v1 API Reference](#4.1)
- [Python SDK](#4.2)
- [TypeScript SDK](#4.3)
- [MCP Server](#4.4)

Sources: [docs/API.md:1-15](), [sdk/typescript/README.md:1-15]()

---

## 4.1. HTTP /v1 API Reference

The Sandstorm control plane exposes a JSON and HTTP API running by default on `127.0.0.1:8889` (supporting TLS via `--tls-cert` and `--tls-key`) [docs/API.md:3-7]. Authentication is handled via bearer tokens when started with `--token-file`, requiring an `Authorization: Bearer <token>` header for all endpoints except liveness probes [docs/API.md:5-10]. 

The API is versioned via URI prefixes (`/v1`), where breaking changes require a new major prefix while maintaining backward compatibility for the previous major version for one minor release [docs/API.md:12-14]. Core functional areas include:
- **Discovery and Health**: `/healthz` for unauthenticated liveness checks, `/version` for daemon and API level reporting, and `/metrics` for Prometheus text exposition [docs/API.md:18-70].
- **Nodes**: Management of fleet nodes via registration, listening modes, and revocation (`POST /v1/nodes`, `POST /v1/node/revoke/:id`) [docs/API.md:74-128].
- **Snapshots**: Creation, listing, inspection, and cascading deletion of microVM rootfs snapshots (`POST /v1/snapshots`, `DELETE /v1/snapshots/:tag`) [docs/API.md:131-197].

```mermaid
graph TD
    Client["Client / SDK"] -->|HTTP /v1| Gateway["api.rs HTTP Router"]
    Gateway -->|Healthz| Health["GET /healthz"]
    Gateway -->|Metrics| Metrics["GET /metrics"]
    Gateway -->|Nodes| NodeHandler["POST /v1/nodes"]
    Gateway -->|Snapshots| SnapshotHandler["POST /v1/snapshots"]
    SnapshotHandler -->|Disk State| SnapshotDir["/var/lib/sandstorm/snapshots"]

    style Client fill:#none,stroke:#333,stroke-width:2px
    style Gateway fill:#none,stroke:#333,stroke-width:2px
```
*Figure 1: HTTP API routing architecture bridging external client payloads to backend request handlers in `api.rs`.*

Sources: [docs/API.md:1-197]()

For details, see [HTTP /v1 API Reference](#4.1).

---

## 4.2. Python SDK

The Python SDK (`sandstorm-sdk`) provides a synchronous and asynchronous client interface mirroring the REST API surface. It encapsulates low-level HTTP interactions into intuitive `Controller` and `Sandbox` classes, allowing developers to spawn isolated environments, execute shell commands, evaluate code snippets, and perform fast copy-on-write `branch()` operations directly from Python applications or AI workflows.

Sources: [sdk/typescript/README.md:52-83]()

For details, see [Python SDK](#4.2).

---

## 4.3. TypeScript SDK

The TypeScript SDK (`@deeplethe/sandstorm`) provides native TypeScript bindings for Node.js (>=20) applications [sdk/typescript/package.json:2-39]. Distributed via npm with provenance verification, the library exports `Controller` and `Sandbox` classes that communicate with the sandstorm daemon over HTTP using standard fetch APIs [sdk/typescript/README.md:16-94].

The package defines its build pipeline and testing framework around TypeScript and Vitest [sdk/typescript/package.json:41-52]. It offers full parity with the Python SDK, translating camelCase method arguments into the snake-case wire format expected by the daemon [sdk/typescript/README.md:52-70].

```mermaid
graph TD
    TSClient["@deeplethe/sandstorm Controller"] -->|HTTP REST| Daemon["sandstormd /v1"]
    subgraph "sdk/typescript/src"
        ControllerClass["Controller"] --> SandboxClass["Sandbox"]
        SandboxClass -->|exec / eval / branch| TSClient
    end

    style TSClient fill:#none,stroke:#333,stroke-width:2px
    style ControllerClass fill:#none,stroke:#333,stroke-width:2px
```
*Figure 2: TypeScript SDK component hierarchy in `@deeplethe/sandstorm` connecting application logic to the control plane.*

Sources: [sdk/typescript/package.json:1-57](), [sdk/typescript/README.md:1-94]()

For details, see [TypeScript SDK](#4.3).

---

## 4.4. MCP Server

Sandstorm provides Model Context Protocol (MCP) server bindings under the `sdk/mcp` directory. This integration exposes sandstorm capabilities as MCP tools, allowing AI coding assistants and agent runtimes (such as Claude Desktop, Cursor, or Cline) to dynamically spawn sandboxes, run tests, and branch execution contexts over a standard `stdio` transport layer [sdk/typescript/README.md:138-141].

Sources: [sdk/typescript/README.md:138-141]()

For details, see [MCP Server](#4.4).

---

# Page: HTTP /v1 API Reference

# HTTP /v1 API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/sandstorm-core/src/master/metrics.rs](crates/sandstorm-core/src/master/metrics.rs)
- [docs/API.md](docs/API.md)

</details>



## Purpose and Scope

This document provides a comprehensive, endpoint-by-endpoint reference for the Sandstorm HTTP `/v1` control plane API. It details the transport mechanisms, authentication model, versioning strategy, discovery probes, node registration/revocation workflows, and snapshot registry operations exposed by the `sandstormd` master control plane.

Sources: [docs/API.md:1-17]()

---

## Authentication Model & Transport

The sandstorm controller exposes a JSON/HTTP API, defaulting to `127.0.0.1:8889` [docs/API.md:3](). Administrators can pass `--tls-cert` and `--tls-key` flags to enforce HTTPS [docs/API.md:4](). 

When the daemon starts with `--token-file`, all incoming routes—except the unauthenticated liveness probe `/healthz`—require a standard HTTP Bearer token authorization header [docs/API.md:5-10]():

```http
Authorization: Bearer <contents-of-token-file>
```

API versioning follows a strict major-version prefix scheme (`/v1`, `/v2`). Breaking changes introduce a new `/vN` prefix, while the controller maintains support for the previous major version in parallel for one minor release following the new release [docs/API.md:12-15]().

```mermaid
graph TD
    Client["HTTP Client"] -->|"Request + Bearer Token"| Server["api.rs HTTP Router"]
    Server -->|"/healthz"| Health["Bypasses Auth Check"]
    Server -->|"All other /v* routes"| Auth["auth.rs Token Validation"]
    Auth -->|Valid| Handler["Route Handlers (Master API)"]
    Auth -->|Invalid/Missing| Reject["401 Unauthorized"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: API Authentication and Routing Flow*

Sources: [docs/API.md:1-16]()

---

## Status, Discovery & Metrics Endpoints

### GET /healthz
Acts as a liveness probe for load balancers and container orchestrators. It always returns `200 OK` and bypasses authentication entirely so that probes succeed without needing a deployment credential [docs/API.md:20-23]().

Response body:
```json
{ "ok": true }
```

### GET /metrics
Exposes Prometheus text exposition format (`text/plain; version=0.0.4`) [docs/API.md:31](). Unlike `/healthz`, this endpoint requires the bearer token because it reveals detailed inventory data, including node identities, free memory capacities, and fleet topology [docs/API.md:31-33]().

The metrics infrastructure (`crates/sandstorm-core/src/master/metrics.rs`) is hand-rolled rather than relying on heavy third-party metrics crates, maintaining minimal overhead and fast atomic updates (`Histogram::observe`) [crates/sandstorm-core/src/master/metrics.rs:1-80]().

| Metric Category | Code Entity / Series | Description |
|---|---|---|
| **Counters** | `sandstorm_sandbox_creates_total{outcome}`, `sandstorm_sandbox_deletes_total`, `sandstorm_demotions_total{to}` | Control plane task requests and their respective outcomes [docs/API.md:49]() |
| **Histograms** | `sandstorm_http_request_duration_seconds{method,route}`, `sandstorm_store_lock_wait_seconds`, `sandstorm_store_lock_held_seconds`, `sandstorm_demote_sweep_seconds` | Request latency distributions bucketed across 14 exponential thresholds [docs/API.md:50](), [crates/sandstorm-core/src/master/metrics.rs:46-48]() |
| **Gauges** | `sandstorm_nodes{state}`, `sandstorm_node_*{node,pool}`, `sandstorm_sandboxes{tier}`, `sandstorm_sandboxes_failed`, `sandstorm_snapshots`, `sandstorm_snapshot_bytes` | Point-in-time fleet state derived via indexed `COUNT(*)` SQLite queries [docs/API.md:51](), [crates/sandstorm-core/src/master/metrics.rs:13-18]() |

```mermaid
graph TD
    Scraper["Prometheus Scraper"] -->|"GET /metrics + Token"| MetricsAPI["master/metrics.rs HTTP Handler"]
    MetricsAPI -->|"Read AtomicCounters"| Counters["Counters (Creates/Deletes)"]
    MetricsAPI -->|"Read Histogram Buckets"| Histograms["Histograms (Latencies)"]
    MetricsAPI -->|"SQL COUNT(*)"| SQLiteStore["SQLite State Store (Gauges)"]
    SQLiteStore -->|"Fast Indexed Aggregates"| MetricsAPI

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Metrics Scraping and Aggregation Data Flow*

### GET /version
Returns the current build version and active API specification version [docs/API.md:66-70]().

```json
{ "version": "0.1.0", "api": "v1" }
```

Sources: [docs/API.md:18-72](), [crates/sandstorm-core/src/master/metrics.rs:1-193]()

---

## Node Management Endpoints

Nodes operate via two connection patterns, both executing identical reconciliation logic, differing only in which party initiates the TCP connection [docs/API.md:76-78]().

| Mode | Node Command | Joining Mechanism | Use Case |
|---|---|---|---|
| **Listen** | `serve --node --listen 0.0.0.0:80` | Master dials the node address using a provided pairing code [docs/API.md:81]() | When the master network can directly reach the node [docs/API.md:81]() |
| **Pull** | `serve --node --master-url …` | Node redeems a registration token against the master [docs/API.md:82]() | When only the node can reach the master (e.g. behind NAT) [docs/API.md:82]() |

### POST /v1/nodes
Takes over a listening node that is already installed and running [docs/API.md:84-87]().

Request payload:
```json
{
  "address": "10.2.4.17:80",
  "pairing_code": "68fed7b4…<64 hex>.<32 hex>",
  "node_id": "f3",
  "pool": "default"
}
```

- `address`: IPv4 or `[IPv6]:port` (port defaults to 80 if omitted) [docs/API.md:98]().
- `pairing_code`: Formatted as `<certificate-SHA-256>.<secret>`, stored by the node at `/var/lib/sandstorm/pki/node/pairing-code` on first boot [docs/API.md:92,105-107](). The master pins the node TLS certificate against the first half and validates the secret on every request [docs/API.md:107-109]().

Response codes:
- `201 Created`: Node successfully added; master has initiated control.
- `400 Bad Request`: Malformed address or pairing code format.
- `409 Conflict`: A node with this ID is already connected and polling.
- `502 Bad Gateway`: Node unreachable, certificate mismatch, or secret rejected.

### POST /v1/node/revoke/:id
Revokes trust for a specified node. Polling node certificates are permanently rejected, and listening nodes are no longer contacted by the control plane [docs/API.md:124-126]().

Sources: [docs/API.md:74-130]()

---

## Snapshot Registry Endpoints

### POST /v1/snapshots
Builds a snapshot from a freshly booted parent microVM and registers it under a specified tag [docs/API.md:133-136](). Blocks for `boot_wait_secs` to allow userspace initialization within the guest [docs/API.md:136]().

Request payload:
```json
{
  "tag": "py",
  "kernel": "/var/lib/sandstorm/kernels/vmlinux-6.1",
  "rootfs": "/var/lib/sandstorm/rootfs/python.ext4",
  "rw": true,
  "tap": "sandstorm-tap0",
  "boot_wait_secs": 10
}
```

Response (`201 Created`):
```json
{
  "tag": "py",
  "dir": "/var/lib/sandstorm/snapshots/py",
  "created_at_unix": 1717000000
}
```

### GET /v1/snapshots
Returns a JSON list of registered snapshot information structures (`[SnapshotInfo, ...]`) [docs/API.md:167-169]().

### DELETE /v1/snapshots/:tag
Removes the registry record and deletes associated on-disk snapshot files (`204 No Content`) [docs/API.md:171-174]().

**v0.5 Chain Safety Rules**: When a snapshot serves as the recorded `parent_tag` for dependent snapshots, the daemon rejects deletion with `409 Conflict` unless explicit query parameters override the protection [docs/API.md:177-179]().

| Query Parameter | Effect |
|---|---|
| `?cascade=true` | Recursively deletes the target tag along with all descendant snapshots in the subtree [docs/API.md:183]() |
| `?force=true` | Deletes the tag immediately, leaving dependent child snapshots orphaned (rendering them unable to restore) [docs/API.md:184]() |

Passing both parameters simultaneously returns a `400 Bad Request` error [docs/API.md:186-187]().

Sources: [docs/API.md:131-197]()

---

# Page: Python SDK

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [scripts/dev/cross-machine.sh](scripts/dev/cross-machine.sh)
- [sdk/python/pyproject.toml](sdk/python/pyproject.toml)
- [sdk/python/tests/test_send.py](sdk/python/tests/test_send.py)

</details>



## Purpose and Scope

The `sandstorm-sdk` package provides the official Python bindings for interacting with the Sandstorm microVM fleet primitive and its master control plane [sdk/python/pyproject.toml:5-8](). Distributed via PyPI and imported under the namespace `sandstorm` [CHANGELOG.md:17-18](), the SDK exposes an E2B-compatible developer experience for spawning, managing, and communicating with fork-on-write sandboxes and container environments.

Sources: [CHANGELOG.md:17-18](), [sdk/python/pyproject.toml:5-8]()

---

## Package Configuration & Metadata

The package build configuration is defined using `setuptools` with modern metadata specifications targeting Python 3.9 and above [sdk/python/pyproject.toml:1-12](). The core runtime files are packaged under the `sandstorm` directory namespace [sdk/python/pyproject.toml:20-21]().

```toml
[project]
name = "sandstorm-sdk"
version = "0.5.3"
description = "Open-source fork-on-write microVM sandbox primitive (E2B-compatible surface)"
requires-python = ">=3.9"
```

Sources: [sdk/python/pyproject.toml:1-21]()

---

## Controller and Sandbox Architecture

The Python SDK revolves around two primary abstractions:
1. `Controller`: Manages communication with the `sandstormd` master control plane to orchestrate global fleet state, node pools, templates, and sandbox allocations.
2. `Sandbox`: Represents an active microVM or sandbox instance, handling direct TCP/IP communications with the guest agent, command execution, and lifecycle actions (such as pause, resume, and termination).

The architecture mapping between high-level operations and underlying code entities is illustrated below:

```mermaid
graph TD
    UserScript["User Python Script"] -->|Instantiates| ControllerClass["Controller"]
    UserScript -->|Instantiates| SandboxClass["Sandbox"]
    ControllerClass -->|HTTP /v1 API| MasterPlane["sandstormd Master"]
    SandboxClass -->|TCP Agent Protocol| GuestAgent["Guest Agent / Sandbox"]
    SandboxClass -->|Parses Targets| SplitHostPort["_split_host_port"]
    SandboxClass -->|Executes RPC| SendMethod["_send"]

    subcode1["Code Entities"]
    ControllerClass -.->|"sandstorm.controller"| SandboxClass
    SandboxClass -.->|"sandstorm.sandbox.Sandbox"| SplitHostPort
    SandboxClass -.->|"sandstorm.sandbox.Sandbox._send"| SendMethod
end
```
*Figure 1: SDK Component Interaction Map bridging user workflows to `sandstorm` internal classes.*

Sources: [sdk/python/tests/test_send.py:18-19](), [sdk/python/tests/test_send.py:71-72]()

---

## Robustness, Target Parsing, and Guest Communication

Target address parsing and socket communication within the `Sandbox` class incorporate strict error handling and edge-case resolution, particularly validated through regression test suites [sdk/python/tests/test_send.py:1-11]().

### Host-Port Parsing (`_split_host_port`)
Target addresses passed to sandboxes can utilize standard IPv4, hostnames, or bracketed IPv6 formats. The helper function `_split_host_port` ensures robust parsing without falling back to naive string slicing (such as `rpartition(":")` which fails on IPv6 brackets) [sdk/python/tests/test_send.py:1-35]().

```mermaid
graph TD
    InputTarget["Target String input"] --> CheckFormat{"Contains Brackets?"}
    CheckFormat -->|Yes| ParseIPv6["Strip Brackets & Extract Port via urlsplit"]
    CheckFormat -->|No| ParseStandard["Standard rpartition ':'"]
    ParseIPv6 --> ReturnTuple["Return (host, port) tuple"]
    ParseStandard --> ReturnTuple
    ReturnTuple --> Validate["Validate Port and Host existence"]
    Validate -->|Malformed| RaiseValueError["Raise ValueError"]
    Validate -->|Valid| Success["Proceed to socket connection"]

    subcode2["Code Entities"]
    ParseIPv6 -.->|"_split_host_port"| sdk_test["sdk/python/tests/test_send.py"]
end
```
*Figure 2: Target parsing and validation flow inside `_split_host_port`.*

### Socket Communication & Empty Response Handling
The `Sandbox._send()` method handles JSON payload transmissions over TCP to the guest agent [sdk/python/tests/test_send.py:47-68](). It guards against abrupt server disconnections by ensuring that empty response bodies raise a descriptive `RuntimeError` rather than propagating an ambiguous `json.decoder.JSONDecodeError` [sdk/python/tests/test_send.py:81-88]().

Sources: [sdk/python/tests/test_send.py:1-94]()

---

## Testing & Regression Assurance

The test suite located under `sdk/python/tests/` verifies SDK behavior without requiring a live virtualization daemon or guest agent. By spinning up in-process TCP servers and mocking target connections, tests guarantee the correctness of:
- IPv4, hostname, and complex IPv6 target parsing (`test_split_ipv4`, `test_split_ipv6_bracketed`) [sdk/python/tests/test_send.py:23-38]().
- Malformed target rejection (`test_split_malformed_raises_valueerror`) [sdk/python/tests/test_send.py:41-45]().
- JSON payload roundtrips (`test_send_roundtrip_ok`) [sdk/python/tests/test_send.py:75-79]().
- Graceful error translation on dropped socket connections (`test_send_empty_response_raises_clear_error`) [sdk/python/tests/test_send.py:81-89]().

Sources: [sdk/python/tests/test_send.py:1-94]()

---

# Page: TypeScript SDK

# TypeScript SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-npm.yml](.github/workflows/publish-npm.yml)
- [bench/live-fork-pause-window/bench-hugepages.py](bench/live-fork-pause-window/bench-hugepages.py)
- [recipes/langgraph-react/requirements.txt](recipes/langgraph-react/requirements.txt)
- [sdk/typescript/.gitignore](sdk/typescript/.gitignore)
- [sdk/typescript/README.md](sdk/typescript/README.md)
- [sdk/typescript/package-lock.json](sdk/typescript/package-lock.json)
- [sdk/typescript/package.json](sdk/typescript/package.json)
- [sdk/typescript/src/controller.ts](sdk/typescript/src/controller.ts)
- [sdk/typescript/src/index.ts](sdk/typescript/src/index.ts)
- [sdk/typescript/src/sandbox.ts](sdk/typescript/src/sandbox.ts)
- [sdk/typescript/src/types.ts](sdk/typescript/src/types.ts)
- [sdk/typescript/tests/controller.test.ts](sdk/typescript/tests/controller.test.ts)

</details>



The `@deeplethe/sandstorm` package (`sdk/typescript`) provides an official TypeScript and JavaScript client for interacting with the `sandstorm-controller` daemon REST API. It mirrors the Python SDK's capabilities while integrating native async/await patterns, zero-dependency fetch semantics, strict camelCase-to-snake_case wire serialization, and higher-level sandbox wrappers designed for AI agent runtimes.

Sources: [sdk/typescript/package.json:1-57](), [sdk/typescript/README.md:1-54]()

---

## 1. Package Structure & Distribution

The SDK is organized as an ES module targeting Node.js 20+. It exposes a clean top-level export surface in `src/index.ts` while internally separating concerns into REST transport (`controller.ts`), high-level process wrappers (`sandbox.ts`), and wire protocol type definitions (`types.ts`).

```mermaid
graph TD
    subcode["Code Entity Space"]
        A["src/index.ts"] --> B["src/controller.ts"]
        A --> C["src/sandbox.ts"]
        A --> D["src/types.ts"]
        B -->|"uses types"| D
        C -->|"wraps"| B
    end

    subsystem["System / Runtime"]
        B -->|"HTTP /v1 API"| E["sandstorm-controller"]
    end

    style subcode fill:none,stroke:#000,stroke-width:1px
    style subsystem fill:none,stroke:#000,stroke-width:1px
```
Sources: [sdk/typescript/src/index.ts:1-38](), [sdk/typescript/package.json:23-31]()

---

## 2. Controller Implementation & Wire Protocol

The `Controller` class in `src/controller.ts` manages communication with the sandstorm daemon over HTTP. It automatically injects authorization tokens (`Authorization: Bearer <token>`), serializes camelCase SDK options into snake_case JSON payloads expected by the Rust backend, and handles custom timeout and fetch implementations.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Ctrl as "Controller"
    participant Wire as "HTTP Fetch"
    participant Daemon as "sandstorm-controller"

    User->>Ctrl: "spawnSandboxes({ snapshotTag: 'py', liveFork: true })"
    Note over Ctrl: "Translate camelCase to snake_case"
    Ctrl->>Wire: "POST /v1/sandboxes { snapshot_tag: 'py', live_fork: true }"
    Wire->>Daemon: "HTTP Request"
    Daemon-->>Wire: "201 Created [SandboxInfo[]]"
    Wire-->>Ctrl: "Response Body"
    Ctrl-->>User: "Parsed SandboxInfo[]"
```
Sources: [sdk/typescript/src/controller.ts:79-163](), [sdk/typescript/tests/controller.test.ts:39-60]()

### Error Handling

Non-2xx HTTP responses from the daemon throw a `ControllerError`, exposing the HTTP status code, response body, and target URL for granular inspection (e.g., distinguishing a `404` missing sandbox from a `409` tag collision) [sdk/typescript/src/controller.ts:21-35]().

```ts
import { ControllerError } from "@deeplethe/sandstorm";

try {
  await ctrl.getSandbox("sb-missing");
} catch (e) {
  if (e instanceof ControllerError && e.status === 404) {
    // Handle missing sandbox
  }
}
```
Sources: [sdk/typescript/src/controller.ts:21-35](), [sdk/typescript/README.md:113-125]()

---

## 3. High-Level Sandbox Abstractions (`Sandbox`)

The `Sandbox` class in `src/sandbox.ts` wraps a single live sandbox instance, aligning with standard agent orchestration primitives (such as E2B or Daytona SDKs). It provides direct methods for running commands (`exec`), evaluating code (`eval`), pinging the guest agent (`ping`), and taking forks (`branch`).

The `Sandbox.with()` static method implements a resource-management pattern that guarantees sandbox termination even if exceptions are thrown during execution [sdk/typescript/src/sandbox.ts:122-133]().

```ts
// Automatic lifecycle management: spawn -> execute -> kill
const result = await Sandbox.with(
  { snapshotTag: "python-3-12-slim" },
  async (sb) => sb.exec(["python3", "-c", "print(2+2)"]),
);
console.log(result.stdout); // "4\n"
```
Sources: [sdk/typescript/src/sandbox.ts:28-134](), [sdk/typescript/README.md:19-24]()

Sources: [sdk/typescript/src/sandbox.ts:1-134]()

---

## 4. Wire-Level Types & Branch Modes

File `src/types.ts` defines TypeScript interfaces corresponding to the daemon's wire format (`crates/sandstorm-controller/src/api.rs`) [sdk/typescript/src/types.ts:1-7](). 

It includes definitions for `SnapshotInfo`, `SandboxInfo`, `SpawnOptions`, and canonical `BranchMode` selectors supporting `full`, `diff`, and `live` (UFFD_WP) branching workflows [sdk/typescript/src/types.ts:9-134]().

```mermaid
graph TD
    A["BranchOptions"] -->|"mode: full"| B["Full Guest RAM Copy"]
    A -->|"mode: diff"| C["Firecracker Diff Snapshot"]
    A -->|"mode: live"| D["UFFD_WP Live Fork Stream"]
    A -->|"diff: true (legacy)"| C
```
Sources: [sdk/typescript/src/types.ts:71-112](), [sdk/typescript/tests/controller.test.ts:74-126]()

Sources: [sdk/typescript/src/types.ts:1-134]()

---

## 5. Testing, Build, and CI Publishing

The SDK uses `vitest` for unit testing mock fetch interactions [sdk/typescript/tests/controller.test.ts:1-25](). TypeScript compilation is handled via `tsc` [sdk/typescript/package.json:41-47]().

Automated publishing via GitHub Actions (`publish-npm.yml`) verifies that package versions match release tags (`ts-v*`), runs the build and test suites using modern Node and npm runtimes, and publishes with npm provenance enabled [__github/workflows/publish-npm.yml:1-49]().

```bash
# Local development commands
pnpm install
pnpm test
pnpm build
```
Sources: [sdk/typescript/package.json:38-56](), [.github/workflows/publish-npm.yml:1-48]()

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/mcp-agent/README.md](recipes/mcp-agent/README.md)
- [recipes/mcp-agent/demo.py](recipes/mcp-agent/demo.py)
- [sdk/mcp/README.md](sdk/mcp/README.md)
- [sdk/mcp/pyproject.toml](sdk/mcp/pyproject.toml)
- [sdk/mcp/tests/test_stdio.py](sdk/mcp/tests/test_stdio.py)

</details>



## Purpose and Scope

The `sandstorm-mcp` package provides Model Context Protocol (MCP) bindings for Sandstorm microVM sandboxes [sdk/mcp/pyproject.toml:6-8](). It acts as a stateless Model Context Protocol server communicating via stdio transport [sdk/mcp/README.md:32-34](), translating tool calls from MCP-aware clients (such as Claude Desktop, Claude Code, Cursor, and Cline) [sdk/mcp/README.md:3-5]() into HTTP requests directed at the `sandstorm-controller` daemon [sdk/mcp/README.md:32-34]().

Sources: [sdk/mcp/pyproject.toml:1-37](), [sdk/mcp/README.md:1-47]()

---

## MCP Server Architecture & Tool Set

The server exposes 11 core tools that map 1:1 onto the underlying `sandstorm-controller` REST API endpoints [sdk/mcp/README.md:32-34](). The entry point for the console script is defined as `sandstorm_mcp.server:main` [sdk/mcp/pyproject.toml:33-35]().

| MCP Tool Name | Description |
|---|---|
| `list_snapshots` | Retrieve available parent snapshot templates [sdk/mcp/README.md:13]() |
| `create_snapshot` | Build a new snapshot from kernel and rootfs [sdk/mcp/README.md:14]() |
| `spawn_sandboxes` | Fork $N$ children from a template, supporting prewarm flags [sdk/mcp/README.md:15]() |
| `branch_sandbox` | Branch a running sandbox into a new tag, supporting `diff: bool` for copy-on-write [sdk/mcp/README.md:16]() |
| `list_sandboxes` | List currently live sandboxes [sdk/mcp/README.md:17]() |
| `get_sandbox` | Inspect a single sandbox by identifier [sdk/mcp/README.md:18]() |
| `exec_command` | Execute a shell command inside a target sandbox [sdk/mcp/README.md:19]() |
| `eval_code` | Evaluate Python code against the warmed PID-1 process [sdk/mcp/README.md:20]() |
| `wait_for_text` | Poll a file inside the guest container for a marker string [sdk/mcp/README.md:21]() |
| `ping_sandbox` | Perform a health check on a sandbox [sdk/mcp/README.md:22]() |
| `kill_sandbox` | Terminate a running sandbox instance [sdk/mcp/README.md:23]() |

```mermaid
graph TD
    Client["NaturalLanguageClient"] -->|JSON-RPC| Server["sandstorm_mcp.server:main"]
    Server -->|HTTP| Controller["sandstorm-controller REST API"]
    Controller -->|Manages| Sandbox["MicroVM / Sandbox Lifecycle"]

    sub5["Code Entity Mapping"]
    sub5 --> T1["list_snapshots"]
    sub5 --> T2["branch_sandbox"]
    sub5 --> T3["exec_command"]
```
*Figure 1: Bridging Natural Language Client Operations to Code Entity Space (`sandstorm_mcp.server:main`)*

Sources: [sdk/mcp/pyproject.toml:33-35](), [sdk/mcp/README.md:7-35]()

---

## Configuration & Environment Variables

The MCP server relies on specific environment variables for daemon discovery, authentication, and request pacing [sdk/mcp/README.md:48-57]().

| Environment Variable | Default Value | Purpose |
|---|---|---|
| `SANDSTORM_URL` | `http://127.0.0.1:8889` | Base URL of the sandstorm controller [sdk/mcp/README.md:52-54]() |
| `SANDSTORM_TOKEN` | *unset* | Bearer token required when daemon runs with `--token-file` [sdk/mcp/README.md:52-55]() |
| `SANDSTORM_HTTP_TIMEOUT` | `60` | Per-request timeout limit in seconds [sdk/mcp/README.md:52-56]() |

Client configuration files (such as `claude_desktop_config.json` or `~/.cursor/mcp.json`) invoke the server via the `sandstorm-mcp` binary command string [sdk/mcp/README.md:60-106]().

Sources: [sdk/mcp/README.md:48-135]()

---

## Transport & Stdio Integration Tests

The MCP server communicates using standard input/output (stdio) JSON-RPC streams handled by the upstream `mcp` Python library [sdk/mcp/tests/test_stdio.py:1-38](). 

The test suite verifies correct server initialization and complete tool set registration via `test_stdio_initialize_and_tool_registration` [sdk/mcp/tests/test_stdio.py:22-38]().

```mermaid
sequenceDiagram
    participant Test as "test_stdio.py:test_stdio_initialize_and_tool_registration"
    participant Stdio as "mcp.client.stdio.stdio_client"
    participant Server as "sandstorm_mcp.server:main"
    
    Test->>Stdio: "Spawn StdioServerParameters"
    Stdio->>Server: "Launch subprocess (sys.executable -m sandstorm_mcp.server)"
    Test->>Server: "ClientSession.initialize()"
    Server-->>Test: "ServerInfo (name: sandstorm)"
    Test->>Server: "ClientSession.list_tools()"
    Server-->>Test: "EXPECTED_TOOLS (11 tools)"
```
*Figure 2: Stdio Transport Protocol Interaction and Test Validation Sequence*

Sources: [sdk/mcp/tests/test_stdio.py:1-38]()

---

## End-to-End Verification (`recipes/mcp-agent`)

Host-side verification is supported via the `recipes/mcp-agent/demo.py` harness [recipes/mcp-agent/demo.py:1-181](). This script mimics host-side agents by spawning `sandstorm-mcp` as a subprocess over stdio, exercising snapshot listing, sandbox spawning, command execution, and branch creation with `diff=true` [recipes/mcp-agent/demo.py:99-181]().

```python
# Core session execution pattern from recipes/mcp-agent/demo.py
server = StdioServerParameters(
    command="sandstorm-mcp",
    env={
        "SANDSTORM_URL": os.environ.get("SANDSTORM_URL", "http://127.0.0.1:8889"),
        "SANDSTORM_TOKEN": os.environ.get("SANDSTORM_TOKEN", ""),
    },
)
```

Sources: [recipes/mcp-agent/demo.py:1-181](), [recipes/mcp-agent/README.md:1-151]()

---

# Page: Fleet Operations & Deployment

# Fleet Operations & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DESIGN.md](DESIGN.md)
- [bench/fleet/README.md](bench/fleet/README.md)
- [bench/fleet/loadtest.py](bench/fleet/loadtest.py)
- [docs/RUNBOOK.md](docs/RUNBOOK.md)
- [packaging/install.sh](packaging/install.sh)
- [scripts/fleet.sh](scripts/fleet.sh)

</details>



## Purpose and Scope

This page provides a high-level overview of provisioning, packaging, and operating a multi-node fleet of `sandstormd` nodes managed by a central master control plane. Sandstorm fleet operations leverage automated bootstrap scripts, secure token exchange, systemd unit hardening, and observability metrics to scale sandbox microVMs and sandboxes across physical hosts.

For deep technical details, see the child pages:
- [Node Bootstrap & Installation](#5.1)
- [Packaging & Releases](#5.2)
- [Hub Snapshot Registry](#5.3)
- [Operations Runbook & Observability](#5.4)

---

## 5.1 Node Bootstrap & Installation

Provisioning new worker nodes into a sandstorm fleet relies on a trust-on-first-use (TOFU) CA fingerprinting pipeline implemented in `packaging/install.sh`. Registration tokens carry a SHA-256 fingerprint prefix (`<fingerprint>.<secret>`) allowing nodes to securely fetch, verify, and install the master's static binary [packaging/install.sh:1-35]().

The installation script writes a robust `systemd` service unit (`sandstorm-node.service`) configured with necessary Linux capabilities (`CAP_SYS_ADMIN`, `CAP_NET_ADMIN`, `CAP_SETFCAP`, etc.) and process sandboxing (`ProtectSystem=strict`, `NoNewPrivileges=true`) to manage network namespaces and `runsc` runtimes [packaging/install.sh:110-157](). Fleet-wide orchestration is managed via `scripts/fleet.sh`, which provides verbs (`up`, `add`, `seed`, `verify`, `down`) to stand up or tear down multi-node topologies safely [scripts/fleet.sh:1-43]().

For details, see [Node Bootstrap & Installation](#5.1).

```mermaid
graph TD
    subgraph "Natural Language Space: Fleet Provisioning"
        MasterServer["Master Control Plane"] -->|"GET /install.sh + token"| NodeMachine["Target Worker Node"]
        NodeMachine -->|"Verify CA fingerprint via openssl"| CAValidate["CA Validation"]
        CAValidate -->|"Fetch binary & write unit"| SystemdService["sandstorm-node.service"]
    end

    subgraph "Code Entity Space: Provisioning Modules"
        MasterServer -.->|"serves"| InstallScript["packaging/install.sh"]
        NodeMachine -.->|"runs"| SandstormNodeBin["sandstormd serve --node"]
        SystemdService -.->|"ExecStart"| SandstormNodeBin
    end

    classDef default fill:#ffffff,stroke:#52606d,color:#1f2933;
```

**Sources:** `packaging/install.sh`, `scripts/fleet.sh`

---

## 5.2 Packaging & Releases

Distributing `sandstorm` across diverse environments requires multiple packaging targets, including Arch Linux PKGBUILDs, container definitions (`Dockerfile`), and Kubernetes manifests. Release pipelines automate cross-compilation and publishing workflows for Rust crates, Python SDKs (PyPI), and TypeScript SDKs (npm).

For details, see [Packaging & Releases](#5.2).

**Sources:** `DESIGN.md`

---

## 5.3 Hub Snapshot Registry

The Hub Snapshot Registry coordinates base images and snapshot bundles across the fleet. It relies on a structured `registry.json` schema, v1/v2 pack layouts, and sidecar rootfs definitions to enable rapid pull and pack flows while ensuring extraction security.

For details, see [Hub Snapshot Registry](#5.3).

**Sources:** `DESIGN.md`

---

## 5.4 Operations Runbook & Observability

Day-to-day operations and production hardening are guided by the operator runbook (`docs/RUNBOOK.md`). The control plane exposes Prometheus metrics on its telemetry port (`/metrics`), capturing key operational signals such as active sandboxes, store lock contention (`sandstorm_store_lock_wait_seconds`), HTTP latencies, and node memory pressure indicators [docs/RUNBOOK.md:1-89]().

Fleet capacity and scheduling efficiency can be evaluated under load using `bench/fleet/loadtest.py`, which simulates concurrent sandbox creation storms across registered nodes, monitors tier transitions, and cross-references client latency percentiles against server-side telemetry [bench/fleet/loadtest.py:1-42](), [bench/fleet/README.md:1-35]().

For details, see [Operations Runbook & Observability](#5.4).

```mermaid
graph TD
    subgraph "Natural Language Space: Telemetry & Load Testing"
        LoadTester["Load Test Harness (loadtest.py)"] -->|"Concurrent API Requests"| MasterAPI["Master Control Plane API"]
        MasterAPI -->|"Scrape /metrics"| Prometheus["Prometheus Monitoring"]
        MasterAPI -->|"Audit Events"| AuditLog["/var/log/sandstorm/audit.log"]
    end

    subgraph "Code Entity Space: Observability Modules"
        LoadTester -.->|"drives"| LoadTestScript["bench/fleet/loadtest.py"]
        MasterAPI -.->|"exposes"| MetricsEndpoint["metrics.rs"]
        AuditLog -.->|"records"| AuditModule["audit.rs"]
    end

    classDef default fill:#ffffff,stroke:#52606d,color:#1f2933;
```

**Sources:** `docs/RUNBOOK.md`, `bench/fleet/loadtest.py`, `bench/fleet/README.md`

---

# Page: Node Bootstrap & Installation

# Node Bootstrap & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/fleet/README.md](bench/fleet/README.md)
- [bench/fleet/loadtest.py](bench/fleet/loadtest.py)
- [packaging/install.sh](packaging/install.sh)
- [scripts/dev/two-nodes.sh](scripts/dev/two-nodes.sh)
- [scripts/fleet.sh](scripts/fleet.sh)

</details>



## Purpose & Scope
This page details the node bootstrap and installation pipeline for Sandstorm, covering how worker nodes establish cryptographic trust with the master control plane, how the installation script (`packaging/install.sh`) provisions binaries and systemd units, how fleet-wide orchestration (`scripts/fleet.sh`) manages multi-node lifecycles, and how node pooling and admission integrate into the architecture.

Sources: `packaging/install.sh:1-10`, `scripts/fleet.sh:1-19`

---

## 1. Trust Pipeline & Node Token Architecture

Because running an installer script as root on an untrusted network presents severe security exposures, Sandstorm uses a cryptographic token pinning mechanism to ensure that worker nodes securely authenticate with the master control plane without requiring inbound open firewall ports.

The node registration token is structured as `<fingerprint>.<secret>`, where `<fingerprint>` is the SHA-256 hash of the master's Certificate Authority (CA) public certificate `[packaging/install.sh:16-20]`, `[packaging/install.sh:57-61]`.

```
+-----------------------------------------------------------------------------------------+
|                                  Node Bootstrap Flow                                    |
|                                                                                         |
|  [Admin Panel / Master] ---> Mint Token (<fingerprint>.<secret>)                        |
|                                         |                                               |
|  [Worker Node (root)]   ---> Execute `install.sh`                                       |
|                                         v                                               |
|                         [install.sh] Extract PIN from Token                             |
|                                         v                                               |
|                         [install.sh] Fetch $MASTER/ca.pem                               |
|                                         v                                               |
|                         [openssl] Verify SHA-256(ca.pem) == PIN                         |
|                                         v                                               |
|                         [curl] Fetch $MASTER/sandstormd --cacert ca.pem                 |
|                                         v                                               |
|                         [systemd] Install & Start sandstorm-node.service                |
+-----------------------------------------------------------------------------------------+
```

*Figure 1: Cryptographic trust pipeline in `packaging/install.sh` validating the CA fingerprint before executing binary installation.*

Sources: `packaging/install.sh:13-85`, `scripts/dev/two-nodes.sh:27-29`

---

## 2. Node Systemd Service & Hardening

Once the binary is verified and placed at `/usr/local/bin/sandstormd`, `packaging/install.sh` generates a hardened systemd unit file (`/etc/systemd/system/sandstorm-node.service`) `[packaging/install.sh:39-41]`, `[packaging/install.sh:110-115]`. 

The service executes the daemon in node mode, connecting either via reverse dial-out (`--master-url`) or inbound listening (`--listen`) `[packaging/install.sh:102-125]`:

```ini
[Service]
Type=simple
ExecStart=/usr/local/bin/sandstormd serve --node \
  --master-url $MASTER \
  --node-id $NODE_ID \
  --state-db $STATE/node.db \
  --pki-dir $STATE/pki \
  --work-dir $STATE
Restart=on-failure
RestartSec=2s
TimeoutStopSec=15s
LimitNOFILE=524288
```

To safely manage kernel namespaces, `runsc` (gVisor), and `iptables` rules without granting unnecessary global privileges, the service enforces strict capability bounding and namespacing properties `[packaging/install.sh:132-157]`:

| Capability / Setting | Role in Node Agent Operation |
| :--- | :--- |
| `CAP_SYS_ADMIN` | Required for network namespace creation (`ip netns add`) and mount isolation. |
| `CAP_NET_ADMIN` | Required for configuring `veth` pairs, routing, and `SANDSTORM-COLD` iptables chains. |
| `CAP_DAC_OVERRIDE` | Bypasses permission checks on overlay mounts to prevent `EPERM` read-only mount errors `[packaging/install.sh:137-140]`. |
| `CAP_SETFCAP` | Required by `runsc`'s gofer process when re-executing `/proc/self/exe` `[packaging/install.sh:145-149]`. |
| `CAP_NET_BIND_SERVICE` | Allows binding to privileged ports (e.g., port 80 when `--listen` is active) `[packaging/install.sh:141-144]`. |
| `ProtectSystem=strict` | Hardens filesystem accessibility, limiting read/write scope. |
| `PrivateTmp=true` | Isolates temporary directories per service execution. |

Sources: `packaging/install.sh:110-157`

---

## 3. Fleet Operations via `scripts/fleet.sh`

Multi-node fleets are managed using `scripts/fleet.sh`, which automates standing up control planes and worker nodes across arbitrary SSH targets `[scripts/fleet.sh:1-13]`.

```
+-----------------------------------------------------------------------------------------+
|                              Fleet Orchestration Pipeline                               |
|                                                                                         |
|  [User CLI] ---> `fleet.sh up`                                                          |
|                     |                                                                   |
|                     +---> snapshot_host() [Pre-install baseline collection]             |
|                     +---> install_master() [Deploy sandstorm-master.service]            |
|                     +---> mint_node_token() [/v1/node-tokens API]                       |
|                     +---> install_node() [Remote execution of install.sh via SSH]       |
|                                         v                                               |
|  [User CLI] ---> `fleet.sh verify`                                                      |
|                     |                                                                   |
|                     +---> Check /healthz & node registration count                      |
|                                         v                                               |
|  [User CLI] ---> `fleet.sh down`                                                        |
|                     |                                                                   |
|                     +---> Revert iptables rules (via `iptables-save` replay)            |
|                     +---> Remove netns (`sandstorm-*`), binaries, and state dirs        |
+-----------------------------------------------------------------------------------------+
```

*Figure 2: Execution workflow for `scripts/fleet.sh`, mapping high-level fleet commands to underlying host snapshotting, remote installation, and state teardown functions.*

### Key Fleet Commands

* **`fleet.sh up`**: Snapshots host configuration via `snapshot_host()`, provisions the master control plane, generates node tokens via API calls, and triggers remote node installations `[scripts/fleet.sh:95-130]`, `[scripts/fleet.sh:136-150]`.
* **`fleet.sh add`**: Joins an already running node to an existing master using its pairing code `[scripts/fleet.sh:118-125]`.
* **`fleet.sh seed`**: Pre-seeds sandbox templates and base rootfs environments.
* **`fleet.sh verify`**: Validates control plane reachability, mTLS handshakes, and node telemetry reporting.
* **`fleet.sh down`**: Safely tears down worker configurations. Crucially, iptables cleanup replays exact rules captured from `iptables -S` rather than reconstructing match syntax, preventing stale firewall rules (`-m conntrack` vs `-m state`) from lingering on production hosts `[scripts/fleet.sh:34-43]`.

Sources: `scripts/fleet.sh:1-43`, `scripts/fleet.sh:95-150`

---

## 4. Multi-Node Pool Topology & Scheduler Integration

When nodes register with the master, they report hardware fingerprints (CPU model, kernel version, memory capacity). 

If a node's hardware fingerprint differs from the active pool specification, the scheduler automatically assigns it to a *derived pool* (e.g., `default#<fp8>`) `[bench/fleet/README.md:41-47]`. This isolation is mandatory because `runsc` checkpoint/restore states cannot cross heterogeneous CPU architectures or kernel boundaries.

### Two-Node Local Orchestration Test
In development environments, `scripts/dev/two-nodes.sh` provisions a local master and two worker nodes (`n-a`, `n-b`) on a single machine to validate least-loaded placement algorithms and mTLS token verification without multi-machine infrastructure `[scripts/dev/two-nodes.sh:1-40]`:

```bash
# Minting a node token programmatically via the master API
NT() { A -X POST -d '{"pool":"default"}' "https://127.0.0.1:9543/v1/node-tokens" \
      | python3 -c 'import json,sys;print(json.load(sys.stdin)["token"])'; }
```

The placement scheduler evaluates registered nodes and distributes sandboxes evenly across available worker resources based on heartbeat telemetry, free memory, and PSI (Pressure Stall Information) metrics `[scripts/dev/two-nodes.sh:72-88]`, `[scripts/fleet.sh:56-83]`.

Sources: `bench/fleet/README.md:40-48`, `scripts/dev/two-nodes.sh:25-88`, `scripts/fleet.sh:56-83`

---

# Page: Packaging & Releases

# Packaging & Releases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-pypi-mcp.yml](.github/workflows/publish-pypi-mcp.yml)
- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [packaging/arch/.SRCINFO](packaging/arch/.SRCINFO)
- [packaging/arch/PKGBUILD](packaging/arch/PKGBUILD)
- [packaging/arch/README.md](packaging/arch/README.md)
- [packaging/k8s/README.md](packaging/k8s/README.md)

</details>



This section covers the packaging pipelines, release workflows, containerization strategies, and distribution mechanisms for Sandstorm (`sandstorm`, `sandstormd`), the Python SDK (`sandstorm-sdk`), and related artifacts.

## Overview & Release Artifacts

Sandstorm releases are orchestrated through GitHub Actions workflows triggered by semantic tags (`v*` for core binaries and Python SDK, `mcp-v*` for the Model Context Protocol bindings). 

```mermaid
graph TD
    Tag["Push Tag v*"] --> ReleaseWorkflow[".github/workflows/release.yml"]
    
    ReleaseWorkflow --> BuildBinaries["Cargo Build Release Workspace"]
    ReleaseWorkflow --> BuildDocker["Build + Push Docker Image"]
    
    BuildBinaries --> Tarball["sandstorm-v*-x86_64-linux.tar.gz"]
    Tarball --> GHRelease["GitHub Release (softprops/action-gh-release)"]
    
    BuildDocker --> GHCR["ghcr.io/deeplethe/sandstormd:latest"]
    
    GHRelease --> TriggerPyPI["Trigger publish-pypi.yml"]
    TriggerPyPI --> PyPI["PyPI (sandstorm-sdk via OIDC)"]

    style Tag fill:none,stroke:#000,stroke-width:2px
    style ReleaseWorkflow fill:none,stroke:#000,stroke-width:2px
    style GHRelease fill:none,stroke:#000,stroke-width:2px
    style PyPI fill:none,stroke:#000,stroke-width:2px
```
*Sources: [.github/workflows/release.yml](), [.github/workflows/publish-pypi.yml]()*

## Core Binaries & GitHub Releases

The primary build workflow [`release.yml`](.github/workflows/release.yml) compiles the workspace binaries (`sandstorm` and `sandstormd`) targeting `x86_64-linux` via stable Rust (`dtolnay/rust-toolchain`) [.github/workflows/release.yml:39-62](). 

- **Staging Artifacts**: Binaries are packaged into a gzipped tarball (`sandstorm-${GITHUB_REF_NAME}-x86_64-linux.tar.gz`) alongside a `SHA256SUMS` file [.github/workflows/release.yml:52-62]().
- **GitHub Release Creation**: Utilizing `softprops/action-gh-release`, the release is published with auto-generated notes [.github/workflows/release.yml:63-78](). It attempts to use `RELEASE_PAT` to propagate downstream events, falling back to `GITHUB_TOKEN` [.github/workflows/release.yml:66-70]().

Sources: [.github/workflows/release.yml:39-78]()

## Container Images (`Dockerfile`)

The containerization strategy separates the build-time environment from the runtime daemon execution [Dockerfile:1-47]().

- **Builder Stage**: Uses `rust:1.83-slim-bookworm`, copying workspace manifests (`Cargo.toml`, `Cargo.lock`, `rust-toolchain.toml`), crates, and experiments directories to build the release binary `sandstormd` [Dockerfile:17-27]().
- **Runtime Stage**: Uses `debian:bookworm-slim` with necessary runtime dependencies (`ca-certificates`, `iproute2`) [Dockerfile:30-33](). Creates a dedicated system user/group `sandstorm` for privilege separation and exposes port `8889` [Dockerfile:39-47]().
- **Execution Requirements**: The container requires `--privileged` (or equivalent `CAP_NET_ADMIN`, `CAP_SYS_ADMIN`, and KVM access) to manage network namespaces and control cgroups [Dockerfile:3-7]().

```mermaid
graph TD
    Builder["rust:1.83-slim-bookworm Builder"] -->|Cargo Build| Bin["target/release/sandstormd"]
    Bin --> Runtime["debian:bookworm-slim Runtime"]
    Runtime --> User["sandstorm System User"]
    User --> Entrypoint["ENTRYPOINT /usr/local/bin/sandstormd serve"]

    style Builder fill:none,stroke:#000,stroke-width:2px
    style Runtime fill:none,stroke:#000,stroke-width:2px
    style Entrypoint fill:none,stroke:#000,stroke-width:2px
```
*Sources: [Dockerfile:1-48]*

## Kubernetes Manifests (`packaging/k8s`)

Sandstorm can be deployed as a single-node controller Pod on Kubernetes (e.g., `k3s v1.35` on Ubuntu 24.04 with KVM) [packaging/k8s/README.md:1-12](). 

- **Architecture Model**: One controller Pod hosts $N$ sandbox children. The Kubernetes scheduler invokes the Pod creation workflow once, bypassing the overhead of spinning up separate pods per sandbox [packaging/k8s/README.md:13-16]().
- **Prerequisites**: Nodes must expose `/dev/kvm` (VMX/SVM enabled) and maintain a unified cgroup v2 hierarchy at `/sys/fs/cgroup/sandstorm/` [packaging/k8s/README.md:49-58]().

Sources: [packaging/k8s/README.md:1-58]()

## Arch Linux PKGBUILD (`packaging/arch`)

The Arch Linux community package `sandstorm-bin` distributes prebuilt binaries through the Arch packaging ecosystem [packaging/arch/PKGBUILD:1-110, packaging/arch/README.md:1-40]().

- **Dependencies**: Depends on distribution packages including `firecracker>=1.10`, `gcc-libs`, `glibc`, and `iproute2` [packaging/arch/PKGBUILD:10-16]().
- **Service Configuration**: The `prepare()` function modifies the bundled systemd service unit (`sandstorm-controller.service`) to match Arch paths (`/usr/bin/sandstorm-controller`), sets up strict sandboxing flags (`StateDirectoryMode=0700`, `CacheDirectory=sandstorm`), and configures `SystemCallFilter` allowances for `mount`, `umount2`, and `capset` required by network namespace operations [packaging/arch/PKGBUILD:44-55]().

```mermaid
graph TD
    PKGBUILD["packaging/arch/PKGBUILD"] --> Fetch["Download Tarball & Unit File"]
    Fetch --> Prep["prepare() Patch Systemd Unit"]
    Prep --> Check["check() Validate Binaries & Directives"]
    Check --> Package["package() Install to /usr/bin & /usr/lib/systemd"]

    style PKGBUILD fill:none,stroke:#000,stroke-width:2px
    style Prep fill:none,stroke:#000,stroke-width:2px
    style Package fill:none,stroke:#000,stroke-width:2px
```
*Sources: [packaging/arch/PKGBUILD:44-109], [packaging/arch/README.md:1-24]*

## SDK Publishing & PyPI OIDC

Python SDKs (`sandstorm-sdk` and `sandstorm-mcp`) are published automatically using PyPI's Trusted Publishers (OIDC) integration, eliminating long-lived repository secrets [.github/workflows/publish-pypi.yml:1-66, .github/workflows/publish-pypi-mcp.yml:1-65]().

- **Release Automation Chain**:
  1. A push tag matching `v*` triggers [`release.yml`](.github/workflows/release.yml).
  2. Upon GitHub Release creation, the `publish-pypi.yml` workflow fires [.github/workflows/publish-pypi.yml:10-15]().
  3. The workflow verifies that the SDK version defined in `sdk/python/pyproject.toml` matches the GitHub release tag [.github/workflows/publish-pypi.yml:38-49]().
  4. It builds source distributions and wheels via `python -m build` and uploads them via `pypa/gh-action-pypi-publish` with `skip-existing: true` for idempotency [.github/workflows/publish-pypi.yml:51-66]().
- **Model Context Protocol (MCP) Binding**: A parallel workflow [`publish-pypi-mcp.yml`](.github/workflows/publish-pypi-mcp.yml) handles the `sandstorm-mcp` package under the `mcp-v*` tag prefix [.github/workflows/publish-pypi-mcp.yml:1-65]().

Sources: [.github/workflows/publish-pypi.yml:1-66](), [.github/workflows/publish-pypi-mcp.yml:1-65]()

---

# Page: Hub Snapshot Registry

# Hub Snapshot Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/HUB.md](docs/HUB.md)
- [registry.json](registry.json)

</details>



## Purpose and Scope

The Hub Snapshot Registry is Sandstorm's namespace-resolved snapshot distribution primitive. It enables one-liner distribution of pre-warmed microVM snapshots, bases, and fixtures via `registry.json` mappings and content-addressed tarballs hosted on GitHub Releases [docs/HUB.md:1-28](). This page documents the `registry.json` schema, the v1 and v2 pack on-the-wire layouts, the pull and pack execution flow, content-addressed rootfs sidecars, and extraction security mitigations [docs/HUB.md:50-147]().

Sources: [docs/HUB.md:1-28](), [docs/HUB.md:50-147]()

---

## Registry Schema (`registry.json`)

The registry state is defined by a root-level JSON document (`registry.json`) that maps package identifiers in the `<owner>/<name>` namespace to metadata and version pointers [registry.json:1-5](). 

Each package entry contains a human-readable description and a `versions` mapping (containing at least `latest` and a specific version tag such as `v1`) [registry.json:5-28](). Version objects specify:
- `url`: The download URL pointing to the `.sandstorm-snapshot.tar.zst` asset [registry.json:9-10]().
- `sha256`: Cryptographic hash used by the CLI to verify the downloaded archive [registry.json:10]().
- `size_bytes`: Compressed archive size in bytes [registry.json:11]().
- `memory_mib`: Required guest memory allocation in MiB [registry.json:12]().
- `base_image`: The upstream container image or base used to construct the recipe [registry.json:13]().
- `recipe_path`: Path to the local build recipe directory [registry.json:14]().
- `created_at`: ISO 8601 timestamp of pack creation [registry.json:15]().
- `release_tag`: The GitHub release tag hosting the asset [registry.json:16]().

Clients can override the default registry URL via the `--hub <url>` CLI flag or the `SANDSTORM_HUB_URL` environment variable [docs/HUB.md:26-27]().

Sources: [registry.json:1-28](), [docs/HUB.md:1-27]()

---

## Pack Formats: v1 and v2 Layouts

Sandstorm bundles use zstd-compressed tarballs (`.sandstorm-snapshot.tar.zst`) containing a TOML manifest at the root [docs/HUB.md:50-53](). Two on-the-wire layouts coexist:

### v1 — Single Snapshot
The v1 layout represents a single snapshot directory (retained as the default for base images) [docs/HUB.md:55-59]():
```text
manifest.toml
snapshot.json
vmstate
memory.bin
rootfs.ext4         # present only when rootfs is internal to the snapshot dir
```
`manifest.toml` specifies `sandstorm_pack_version = 1` along with individual file `sha256` digests, which are verified upon extraction [docs/HUB.md:65-67]().

### v2 — Chained Snapshot
Emitted when `sandstorm pack` is invoked on a snapshot whose `snapshot.json` defines a `parent_tag`, the v2 bundle encapsulates the entire ancestor chain so that `unpack` materializes one snapshot directory per chain link [docs/HUB.md:92-106]():
```text
manifest.toml          # sandstorm_pack_version = 2, chain[] = root -> head
<tag-0>/snapshot.json   ┐
<tag-0>/vmstate         │ root base
<tag-0>/memory.bin      │
<tag-0>/rootfs.ext4     ┘
<tag-1>/...             # first diff link
<tag-2>/...             # head
```
The manifest's `chain` field orders links from root to head using `ChainLinkMeta` entries [docs/HUB.md:108-135](). Older clients encountering v2 packs reject them with a version error (`MAX_SUPPORTED_PACK_VERSION = 2`), while the top-level `parent_tag` field preserves backward compatibility for v1 parsers [docs/HUB.md:137-142]().

Sources: [docs/HUB.md:50-142]()

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Registry["registry.json"]
        PullCmd["sandstorm pull deeplethe/langgraph-react"]
        PackCmd["sandstorm pack"]
    end

    subgraph "CodeEntitySpace"
        JsonParse["RegistrySchemaParser"]
        Downloader["HTTPClientFetcher"]
        ShaVerify["SHA256ChecksumValidator"]
        UnpackEngine["SnapshotUnpackEngine"]
    end

    Registry -->|"maps <owner>/<name>"| JsonParse
    PullCmd -->|"resolves URL & SHA256"| Downloader
    Downloader -->|"downloads .tar.zst"| ShaVerify
    ShaVerify -->|"passes verified stream"| UnpackEngine
    PackCmd -->|"emits v1/v2 layout"| UnpackEngine

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: [registry.json:1-28](), [docs/HUB.md:14-25](), [docs/HUB.md:50-145]()

---

## Pull, Pack, and Sidecar Flow

When a user executes `sandstorm pull`, the CLI fetches `registry.json`, locates the requested package version, downloads the zstd archive, verifies its SHA-256 checksum, and extracts it into `$XDG_DATA_HOME/sandstorm/snapshots/<tag>/` [docs/HUB.md:22-25]().

### Rootfs Sidecars
For `from-image` bakes, the rootfs is stored externally at `/var/cache/sandstorm/<image>.ext4` (or `$SANDSTORM_RUN_CACHE`) to avoid duplicating heavy file systems inside the snapshot tarball [docs/HUB.md:69-72](). 
- `pack` records the rootfs path in `manifest.rootfs` and emits a content-addressed `<sha256>.rootfs.zst` sidecar compressed with `zstd -19` alongside the pack [docs/HUB.md:72-76]().
- On `pull`/`unpack`, Sandstorm restores the sidecar to its recorded absolute path, bypassing downloads if an identical SHA-256 hash already exists locally [docs/HUB.md:76-78]().
- The sidecar URL is derived as a sibling of the primary pack URL [docs/HUB.md:86-88]().

Sources: [docs/HUB.md:22-25](), [docs/HUB.md:69-89]()

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserPull["sandstorm pull <owner>/<name>"]
        SidecarUpload["Release Asset Sibling Upload"]
    end

    subgraph "CodeEntitySpace"
        FetchRegistry["RegistryClient::fetch()"]
        VerifyChecksum["HashValidator::verify()"]
        SidecarCheck["RootfsSidecarResolver::check_cache()"]
        ExtractArchive["TarZstDecoder::unpack()"]
    end

    UserPull --> FetchRegistry
    FetchRegistry --> VerifyChecksum
    VerifyChecksum --> SidecarCheck
    SidecarCheck -->|"Cache Miss"| ExtractArchive
    SidecarCheck -->|"Cache Hit (SHA match)"| ExtractArchive
    SidecarUpload -->|"sibling <sha>.rootfs.zst"| SidecarCheck

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: [docs/HUB.md:22-25](), [docs/HUB.md:69-89]()

---

## Extraction Security & Path Validation

To prevent path traversal and arbitrary file overwrite vulnerabilities during extraction, Sandstorm enforces strict security checks:
1. **Tag Validation**: Every `chain[].tag` is validated against strict alphanumeric, dash, and underscore rules (`alnum/dash/underscore`) *before* any file body is extracted [docs/HUB.md:144-147](). Bundles declaring malicious tags such as `tag = "../etc"` are rejected at manifest-parse time [docs/HUB.md:144-147](). Multi-link bundles also reject explicit `--tag <override>` flags to prevent broken chain links [docs/HUB.md:144-147]().
2. **Sidecar Placement Validation**: Rootfs sidecar target paths are strictly validated [docs/HUB.md:79-82](). The destination path must reside inside a Sandstorm-managed root (the data directory, its `snapshots/` tree, `/var/cache/sandstorm`, or `$SANDSTORM_RUN_CACHE`) [docs/HUB.md:79-82](). Any attempt to output outside these roots (e.g., targeting `/etc`) is intercepted and refused [docs/HUB.md:79-82]().

Sources: [docs/HUB.md:79-82](), [docs/HUB.md:144-147]()

---

# Page: Operations Runbook & Observability

# Operations Runbook & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DESIGN.md](DESIGN.md)
- [crates/sandstorm-core/src/master/metrics.rs](crates/sandstorm-core/src/master/metrics.rs)
- [docs/RUNBOOK.md](docs/RUNBOOK.md)
- [docs/density-v0.6.md](docs/density-v0.6.md)

</details>



This page covers operational procedures, Prometheus metrics exposition, console UI telemetry, pressure signals, and troubleshooting runbooks for Sandstorm fleets and nodes.

---

## 1. Host Bring-up & Operational Procedures

Setting up a production or evaluation Sandstorm host involves provisioning the required Linux kernel environment, configuring systemd services, handling authentication tokens, and rotating audit logs.

### Host Prerequisites
- x86_64 Linux kernel 5.10+ (5.20+ recommended for `vmgenid` virtio-device driver RNG re-seeds).
- KVM access (`/dev/kvm` available with user permissions in the `kvm` group) [docs/RUNBOOK.md:10-17]().
- Firecracker binary v1.7+ available in `$PATH` [docs/RUNBOOK.md:10-17]().
- cgroup v2 unified hierarchy mounted at `/sys/fs/cgroup` [docs/RUNBOOK.md:10-17]().

### Installation & Systemd Service
The control plane daemon and CLI binaries are installed via cargo release builds [docs/RUNBOOK.md:18-37](). The daemon is managed via systemd using `sandstorm-controller.service` [docs/RUNBOOK.md:26](). Authentication tokens are auto-generated into `/etc/sandstorm/token` with `0600` permissions [docs/RUNBOOK.md:27-29]().

```bash
sudo bash scripts/setup-host.sh
sudo bash scripts/netns-setup.sh 100
cargo build --release
sudo install -m 0755 target/release/sandstorm-controller /usr/local/bin/
sudo install -m 0755 target/release/sandstorm /usr/local/bin/
sudo install -m 0644 packaging/systemd/sandstorm-controller.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now sandstorm-controller
```[docs/RUNBOOK.md:21-36]()

### Audit Logs & Rotation
Requests to the control plane append JSON objects to `/var/log/sandstorm/audit.log` [docs/RUNBOOK.md:71-77](). Log rotation via `logrotate` invokes a `SIGHUP` or graceful reload signal to `sandstorm-controller`, which flushes open writers and atomically reopens the log target without dropping in-flight client requests [docs/RUNBOOK.md:79-87]().

Sources: [docs/RUNBOOK.md:1-88]()

---

## 2. Prometheus Metrics & Exposition

Sandstorm implements a hand-rolled Prometheus metrics exporter rather than depending on heavy exposition crates, keeping overhead minimal and tailored specifically to database-backed fleet gauges and route latency histograms [crates/sandstorm-core/src/master/metrics.rs:1-19]()

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Operational Telemetry Concepts"]
        ScrapeReq["Prometheus Scrape Request"]
        RouteLat["Route Latency Tracking"]
        FleetGauges["Active Fleet Gauges"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        HttpHandler["api.rs HTTP Route Handler"]
        HistImpl["Histogram::observe()"]
        MetricsModule["metrics.rs render()"]
        StoreQuery["Store::count_active()"]
    end

    ScrapeReq --> HttpHandler
    HttpHandler --> MetricsModule
    RouteLat --> HistImpl
    HistImpl --> MetricsModule
    FleetGauges --> StoreQuery
    StoreQuery --> MetricsModule

    classDef default fill:#ffffff,stroke:#52606d,color:#1f2933;
```
*Diagram: Bridging telemetry concepts to `crates/sandstorm-core/src/master/metrics.rs` code structures.*

### Metric Types & Collection Strategy
The exposition provides three primary metric primitives:
1. **Counters**: Control plane request totals and outcome classifications [crates/sandstorm-core/src/master/metrics.rs:9-13]().
2. **Histograms**: Hand-rolled atomic bucketing over defined upper bounds (`BUCKETS`) measuring route execution latency [crates/sandstorm-core/src/master/metrics.rs:41-80](). Latencies are indexed by matched route pattern (e.g., `/v1/sandboxes/:id`) to prevent metric cardinality explosions [crates/sandstorm-core/src/master/metrics.rs:21-25]().
3. **Gauges**: Fleet state counts calculated dynamically via SQL `COUNT(*)` queries on indexed columns during scrape time, avoiding heavy `.len()` memory allocations over full row collections [crates/sandstorm-core/src/master/metrics.rs:12-18]().

Sources: [crates/sandstorm-core/src/master/metrics.rs:1-110]()

---

## 3. Panel & Console UI Observability

The control plane exposes an internal HTML console UI providing real-time fleet observation, sliding-window latency calculation via `HistSnap`, and node health monitoring.

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Console & Panel UI"]
        UIPoll["Console UI Polling Loop"]
        DiffCalc["Sliding Window Latency Delta"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        MetricsSnap["Histogram::snap()"]
        HistDelta["HistSnap::since()"]
        QuantileCalc["HistSnap::quantile()"]
    end

    UIPoll --> MetricsSnap
    MetricsSnap --> HistDelta
    HistDelta --> QuantileCalc

    classDef default fill:#ffffff,stroke:#52606d,color:#1f2933;
```
*Diagram: Console UI latency delta calculations mapped to metrics structures.*

The console evaluates running rates over short intervals by maintaining previous `HistSnap` states and computing differentials via `HistSnap::since()` [crates/sandstorm-core/src/master/metrics.rs:111-145](). Quantiles are estimated across configured latency buckets via linear interpolation in `HistSnap::quantile()` [crates/sandstorm-core/src/master/metrics.rs:152-168]().

Sources: [crates/sandstorm-core/src/master/metrics.rs:111-185]()

---

## 4. Pressure Signals & Admission Control

Host density and admission limits are managed using kernel memory metrics and Pressure Stall Information (PSI) rather than relying solely on raw free memory measurements [docs/density-v0.6.md:84-95]().

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Host Pressure & Overcommit"]
        PsiMonitor["PSI Memory Stall Tracking"]
        AdmissionGuard["Master Admission Control Floor"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        ReclaimCheck["reclaim.rs Tier Evaluation"]
        SwapBuffer["zswap / zram Swap Backstop"]
        CgroupMax["cgroupv2 memory.max Quota"]
    end

    PsiMonitor --> ReclaimCheck
    AdmissionGuard --> CgroupMax
    ReclaimCheck --> SwapBuffer

    classDef default fill:#ffffff,stroke:#52606d,color:#1f2933;
```
*Diagram: Pressure signals and admission enforcement mapped to runtime components.*

### Admission Triggers
- **Memory Floors**: The master stops placing new sandboxes when available memory drops below configured thresholds (e.g., 512 MiB floor) [docs/density-v0.6.md:32]().
- **PSI Metrics**: Free memory alone can be misleading when swap absorbs pressure andapparent per-sandbox memory costs drop while latency degrades [docs/density-v0.6.md:86-90](). Sandstorm tracks PSI `some` averages to gauge true system congestion before locking up node operations [docs/density-v0.6.md:25-34]().

Sources: [docs/density-v0.6.md:1-105](), [DESIGN.md:138-146]()

---

## 5. Troubleshooting & Failure Modes

Common production failure modes, root causes, and remediation procedures are outlined below:

| Failure Symptom | Probable Cause | Remediation / Runbook Action |
| :--- | :--- | :--- |
| **Daemon Bind Error** (`bind 127.0.0.1:8889` fails) | Port conflict from a stale daemon or conflicting process. | Inspect listeners with `ss -ltnp | grep 8889`, kill stale processes using `pkill -f sandstorm-controller`, and restart systemd unit [docs/RUNBOOK.md:93-96](). |
| **`POST /v1/sandboxes` Returns 500** (`restore_many` failure) | Kernel mismatch between snapshot and host, or exhausted `/tmp` storage / cgroup memory limits. | Re-create snapshots against the current host kernel, free `/tmp` space, or adjust `memory_limit_mib` quotas [docs/RUNBOOK.md:98-107](). |
| **Sandbox Exec/Eval Timeouts** | Network namespace mismatch or unprovisioned tap devices. | Re-run network setup scripts to populate `/var/run/netns/sandstorm-child-*` [docs/RUNBOOK.md:108-114](). |
| **Reconcile Prunes All Sandboxes** | Host reboot or daemon restart invalidating underlying Firecracker PIDs. | Expect state loss on host reboots; recreate sandboxes from existing Hub snapshots [docs/RUNBOOK.md:116-122](). |

Sources: [docs/RUNBOOK.md:91-124]()

---

# Page: Benchmarks & Performance Engineering

# Benchmarks & Performance Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/BOXLITE.md](bench/BOXLITE.md)
- [bench/OPENSANDBOX.md](bench/OPENSANDBOX.md)
- [bench/README.md](bench/README.md)
- [bench/compare-all.py](bench/compare-all.py)

</details>



## Purpose & Scope

The `bench/` directory contains the benchmarking harnesses, comparative suites, and performance engineering instrumentation used to evaluate Sandstorm's fork-on-write microVM and container cloning speeds [bench/README.md:1-28](). Sandstorm's performance architecture prioritizes sub-second parallel spawning, minimal memory footprints through copy-on-write sharing, and predictable tail latencies under heavy fleet loads. 

This page serves as a high-level parent overview of Sandstorm's performance testing methodologies, comparative evaluations, and load testing infrastructure. For granular technical details, architectural probes, and deep-dive result sets, please refer to the dedicated child pages.

Sources: `bench/README.md:1-28()`

---

## 6.1 Pause-Window Benchmarks

The pause-window benchmarking harness measures the branch pause latency, diff sweep durations, and fork-on-write synchronization costs across kernel versions and snapshot layouts. These benchmarks track how quickly a paused parent state can branch into an isolated child instance while preserving clean memory and namespace boundaries.

For complete details on measurement harnesses, diff sweeps, historical v0.2/v0.3 results, and the multi-round ext4 delayed-allocation investigation (`posix_fallocate` fixes, `perf`, `bpftrace`, and off-CPU profiling probes), see [Pause-Window Benchmarks](#6.1).

Sources: `bench/README.md:1-49()`

---

## 6.2 Fleet Load Testing

Fleet load testing validates Sandstorm's scaling limits under high-concurrency workloads. Using automation scripts such as `bench/fleet loadtest.py`, the system simulates high-density node allocation, concurrent sandbox boots, and sustained request throughput against mixed execution profiles.

```mermaid
graph TD
    sub5["FleetLoadtest"] --> sub6["WorkloadRunner"]
    sub6 --> sub7["SandboxSpawner"]
    sub7 --> sub8["ResultAggregator"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Fleet load testing execution flow mapping test suites to execution tasks.*

Sources: `bench/README.md:21-27()`

For detailed workload configurations, baseline performance suites, recorded result sets, and scaling charts, see [Fleet Load Testing](#6.2).

Sources: `bench/README.md:1-49()`

---

## 6.3 Comparative & Specialized Benchmarks

Sandstorm evaluates its fork-on-write performance against alternative sandbox runtimes including Docker, gVisor, Firecracker, CubeSandbox, Boxlite, and OpenSandbox [bench/README.md:23-48](). The unified benchmark driver `bench/compare-all.py` executes parallel workloads across these backends to measure wall-clock initialization and execution times under identical hardware conditions (Ubuntu 24.04, Linux 6.14, 20 vCPU, 30 GiB RAM, KVM enabled) [bench/README.md:11-18, bench/compare-all.py:1-15]().

```mermaid
graph TD
    CA["compare-all.py"] --> BS["bench_sandstorm"]
    CA --> BD["bench_docker"]
    CA --> BB["bench_boxlite"]
    CA --> BO["bench_opensandbox"]
    BS --> SSDK["Sandstorm SDK"]
    BB --> BSDK["Boxlite SDK"]
    BO --> OSDK["OpenSandbox SDK"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Comparative benchmark dispatcher architecture mapping runner functions to respective SDK integrations.*

Specialized probes evaluate live-fork mechanics, Kernel Samepage Merging (KSM) behavior, `memfd` sharing, and chart generation pipelines (`bench/generate_charts.py`) [bench/README.md:26](). For comparative results against Boxlite [bench/BOXLITE.md:1-66]() and OpenSandbox [bench/OPENSANDBOX.md:1-79](), chart generation scripts, and specialized probe documentation, see [Comparative & Specialized Benchmarks](#6.3).

Sources: `bench/README.md:11-64()`, `bench/compare-all.py:1-201()`, `bench/BOXLITE.md:1-67()`, `bench/OPENSANDBOX.md:1-80()`

---

# Page: Pause-Window Benchmarks

# Pause-Window Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/pause-window/README.md](bench/pause-window/README.md)
- [bench/pause-window/RESULTS-v0.2.md](bench/pause-window/RESULTS-v0.2.md)
- [bench/pause-window/agent-sweep-ssd.csv](bench/pause-window/agent-sweep-ssd.csv)
- [bench/pause-window/agent.py](bench/pause-window/agent.py)
- [bench/pause-window/analyze.py](bench/pause-window/analyze.py)
- [bench/pause-window/diff-real-sweep-ssd.csv](bench/pause-window/diff-real-sweep-ssd.csv)
- [bench/pause-window/diff-real-sweep-tmpfs.csv](bench/pause-window/diff-real-sweep-tmpfs.csv)
- [bench/pause-window/diff-sweep-ssd.csv](bench/pause-window/diff-sweep-ssd.csv)
- [bench/pause-window/diff-sweep-tmpfs.csv](bench/pause-window/diff-sweep-tmpfs.csv)
- [bench/pause-window/dirtier.py](bench/pause-window/dirtier.py)
- [bench/pause-window/echo_server.py](bench/pause-window/echo_server.py)
- [bench/pause-window/make-multi-branch-chart.py](bench/pause-window/make-multi-branch-chart.py)
- [bench/pause-window/run.sh](bench/pause-window/run.sh)
- [bench/pause-window/ssd-sweep.csv](bench/pause-window/ssd-sweep.csv)
- [bench/pause-window/sweep-agent.sh](bench/pause-window/sweep-agent.sh)
- [bench/pause-window/sweep-diff-real.sh](bench/pause-window/sweep-diff-real.sh)
- [bench/pause-window/sweep-diff.sh](bench/pause-window/sweep-diff.sh)
- [bench/pause-window/test_analyze.py](bench/pause-window/test_analyze.py)
- [bench/pause-window/tmpfs-sweep.csv](bench/pause-window/tmpfs-sweep.csv)
- [bench/pause-window/v0.3.4-before-after.png](bench/pause-window/v0.3.4-before-after.png)

</details>



## Purpose and Scope

The `bench/pause-window/` directory contains measurement frameworks, automated sweep scripts, and empirical results tracking the latency of firecracker snapshotting and branch creation (`BRANCH` operations) in `sandstormd`. This page provides a high-level overview of the v0.2 storage backend comparisons, v0.3 diff-snapshot evaluations, and visualization tools. 

For a deep dive into the multi-round ext4 delayed-allocation investigation and the resulting `posix_fallocate` patch, see [Multi-Branch Anomaly Investigation](#6.1.1).

---

## 1. Measurement Harness & Benchmark Architecture

Sandstorm evaluates branch pause windows using automated shell harnesses and guest-side memory-dirtying workloads. The benchmarking pipeline orchestrates sandbox spawning, guest command execution via REST endpoints, and synchronous `BRANCH` requests.

```mermaid
graph TD
    sub5[""Orchestrator Sandbox Spawn""] --> sub6[""Guest Agent Execution""]
    sub6 --> sub7[""dirtier.py Memory Touch""]
    sub7 --> sub8[""POST /v1/sandboxes/:id/branch""]
    sub8 --> sub9[""Host Storage Tier tmpfs / SSD""]

    classDef default stroke:#000,fill:none;
```
*Figure 1: Benchmark execution flow from orchestrator invocation to storage write.*

The benchmarking suite relies on `bench/pause-window/sweep-agent.sh` to drive controlled memory sweeps [bench/pause-window/sweep-agent.sh:1-118](), while `bench/pause-window/dirtier.py` executes precise page allocations inside guest instances to simulate active workloads [bench/pause-window/dirtier.py:1-86]().

Sources:
- `bench/pause-window/sweep-agent.sh` [bench/pause-window/sweep-agent.sh:1-118]()
- `bench/pause-window/dirtier.py` [bench/pause-window/dirtier.py:1-86]()

---

## 2. v0.2 Results: Storage Backend & Memory Sweeps

Empirical results documented in `bench/pause-window/RESULTS-v0.2.md` demonstrate that the pause window for a 513 MiB sandbox is dominated by snapshot-write throughput rather than control-plane overhead [bench/pause-window/RESULTS-v0.2.md:1-164](). 

| Storage Backend | Pause Window (513 MiB Source) | Effective Throughput |
|---|---:|---:|
| **tmpfs (`/dev/shm`, RAM-backed)** | **163 ms ± 7 ms** | ~3,000 MiB/s |
| **SATA SSD (`/dev/sda2`)** | **4,262 ms ± 414 ms** | ~140 MiB/s |

Key insights from the v0.2 memory size sweep (`256 MiB` to `4096 MiB`) include:
1. **Linear Scaling**: Pause duration scales linearly with source memory size across both storage backends [bench/pause-window/RESULTS-v0.2.md:131-137]().
2. **Cold-Cache Penalties**: The first `BRANCH` operation following a fresh spawn exhibits a 2–9× latency penalty due to host page-cache faulting during initial memory mapping [bench/pause-window/RESULTS-v0.2.md:138-154]().
3. **App-Level Transparency**: In-guest TCP ping/pong agents survive the pause window without dropped packets, observing baseline round-trip times immediately post-resume [bench/pause-window/RESULTS-v0.2.md:29-37]().

Sources:
- `bench/pause-window/RESULTS-v0.2.md` [bench/pause-window/RESULTS-v0.2.md:1-164]()
- `bench/pause-window/ssd-sweep.csv` [bench/pause-window/ssd-sweep.csv:1-16]()
- `bench/pause-window/tmpfs-sweep.csv` [bench/pause-window/tmpfs-sweep.csv:1-16]()

---

## 3. v0.3 Diff Sweeps & Workload Stress

Building upon full-snapshot baselines, v0.3 introduces diff-snapshot capabilities (`measure_diff: true` and `diff: true`). The harness measures how active memory modifications impact branch times via `bench/pause-window/sweep-diff.sh` and `bench/pause-window/sweep-agent.sh` [bench/pause-window/sweep-agent.sh:1-118]().

```mermaid
graph TD
    sub1[""sweep-diff.sh A/B Test""] --> sub2[""sandbox/branch API Call""]
    sub2 --> sub3[""Vm::snapshot_diff_to""]
    sub3 --> sub4[""diff_physical_bytes Calculation""]

    classDef default stroke:#000,fill:none;
```
*Figure 2: Diff-snapshot benchmarking pipeline.*

When memory dirtying is constrained (e.g., idle sources), diff snapshots drastically reduce pause times. However, as the guest-dirtied footprint increases (measured via `bench/pause-window/dirtier.py`), the cost of writing modified physical pages scales proportionally, eventually matching full-snapshot costs when high percentages of memory are dirtied [bench/pause-window/dirtier.py:1-86]().

Sources:
- `bench/pause-window/sweep-diff.sh` [bench/pause-window/sweep-diff.sh:1-69]()
- `bench/pause-window/agent-sweep-ssd.csv` [bench/pause-window/agent-sweep-ssd.csv:1-43]()
- `bench/pause-window/diff-sweep-ssd.csv` [bench/pause-window/diff-sweep-ssd.csv:1-16]()

---

## 4. Performance Visualization & Chart Generation

Benchmark results are rendered into publication-quality charts using `bench/pause-window/make-multi-branch-chart.py` [bench/pause-window/make-multi-branch-chart.py:1-78](). This script processes consecutive `BRANCH` sweep logs to generate comparative performance figures like `v0.3.4-before-after.png` [bench/pause-window/v0.3.4-before-after.png:1-34]().

```mermaid
graph TD
    sub10[""RESULTS-v0.3.md Sweep Table""] --> sub11[""make-multi-branch-chart.py""]
    sub11 --> sub12[""v0.3.4-before-after.png""]

    classDef default stroke:#000,fill:none;
```
*Figure 3: Chart generation workflow from raw data to visualization.*

Sources:
- `bench/pause-window/make-multi-branch-chart.py` [bench/pause-window/make-multi-branch-chart.py:1-78]()
- `bench/pause-window/v0.3.4-before-after.png` [bench/pause-window/v0.3.4-before-after.png:1-34]()

---

## 5. Multi-Branch Anomaly Investigation

During multi-branch sweeps, engineers observed severe latency spikes (up to 2,700 ms) on intermediate branch operations. The root-cause analysis traced this behavior to ext4 delayed-allocation metadata compounding. 

For the complete diagnostic narrative, probe scripts (`perf`, `bpftrace`, `strace`), and the `posix_fallocate` resolution, see the child page:
- [Multi-Branch Anomaly Investigation](#6.1.1)

Sources:
- `bench/pause-window/make-multi-branch-chart.py` [bench/pause-window/make-multi-branch-chart.py:51-60]()

---

# Page: Multi-Branch Anomaly Investigation

# Multi-Branch Anomaly Investigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/pause-window/PROBE-multi-branch-anomaly.md](bench/pause-window/PROBE-multi-branch-anomaly.md)
- [bench/pause-window/RESULTS-v0.3.md](bench/pause-window/RESULTS-v0.3.md)
- [bench/pause-window/probe-bpftrace-fc.sh](bench/pause-window/probe-bpftrace-fc.sh)
- [bench/pause-window/probe-futex-trace.sh](bench/pause-window/probe-futex-trace.sh)
- [bench/pause-window/probe-multi-branch-strace.sh](bench/pause-window/probe-multi-branch-strace.sh)
- [bench/pause-window/probe-offcpu.sh](bench/pause-window/probe-offcpu.sh)
- [bench/pause-window/probe-perf-flamegraph.sh](bench/pause-window/probe-perf-flamegraph.sh)
- [bench/pause-window/probe-perf-hybrid.sh](bench/pause-window/probe-perf-hybrid.sh)
- [bench/pause-window/probe-syscall-poll.sh](bench/pause-window/probe-syscall-poll.sh)

</details>



## Purpose and Scope

This page documents the technical investigation and root-cause attribution of the multi-branch pause growth anomaly (tracked in issue #146) encountered during consecutive Firecracker diff-snapshot branch operations in Sandstorm. It details the five-round forensic probe conducted between May 20 and May 23, 2026, the diagnostic script suite (`strace`, `perf`, `bpftrace`, off-CPU tracing), and the ultimate resolution shipped in v0.3.4 (commit `e06285f`, PR #152) involving ext4 delayed-allocation behavior and `posix_fallocate` [bench/pause-window/PROBE-multi-branch-anomaly.md:1-10]().

---

## 1. Anomaly Overview & Symptoms

When executing consecutive `diff: true` branch operations from a running source sandbox (e.g., using the `coding-agent-fork-prewarm-v1` image), benchmark runners observed a sharp latency degradation. While the initial branches (BRANCH 1–2) completed with pause windows around 188–397 ms, later branches (BRANCH 6–10) exhibited a severe jump to 850–1500 ms [bench/pause-window/PROBE-multi-branch-anomaly.md:48-65]().

The anomaly manifested across consecutive trials as shown in the raw summary metrics:

```
branch_idx,pause_ms,diff_ms,diff_physical_bytes,strace_calls
1,351,349,1867776,1078
2,188,187,389120,709
3,248,246,798720,861
4,582,580,434176,732
5,397,395,417792,734
6,856,854,389120,717
7,972,970,425984,734
```

Sources: [bench/pause-window/PROBE-multi-branch-anomaly.md:45-60]()

---

## 2. The Five-Round Investigative Probe

The investigation proceeded through five distinct diagnostic rounds to isolate whether the wall-time inflation stemmed from I/O bottlenecks, kernel scheduling, syscall count growth, or user-space CPU consumption.

```mermaid
graph TD
    A["InitialHypothesis: UserSpaceCpu"] -->|Round1: strace -c| B["Finding: Syscall Time < 2% of Wall"]
    B -->|Round2: 199Hz ustack profiling| C["Finding: Few On-CPU Samples in FC"]
    C -->|Round3: off-CPU sched_switch| D["Finding: FC is 99.7% Off-CPU in Kernel Sleep"]
    D -->|Round4: futex & syscall poll| E["Finding: Blocked in ext4 Writeback / Block Allocation"]
    E -->|Round5: Root Cause Confirmed| F["Resolution: posix_fallocate Fix v0.3.4"]

    subgraph CodeSpace ["Diagnostic Tooling & Subsystems"]
        G["probe-multi-branch-strace.sh"]
        H["probe-bpftrace-fc.sh"]
        I["probe-offcpu.sh"]
        J["probe-futex-trace.sh"]
        K["probe-syscall-poll.sh"]
    end

    G -.-> A
    H -.-> C
    I -.-> D
    J -.-> E
    K -.-> E
```
Sources: [bench/pause-window/PROBE-multi-branch-anomaly.md:1-170](), [bench/pause-window/probe-multi-branch-strace.sh:1-89](), [bench/pause-window/probe-bpftrace-fc.sh:1-94](), [bench/pause-window/probe-offcpu.sh:1-111](), [bench/pause-window/probe-futex-trace.sh:1-120](), [bench/pause-window/probe-syscall-poll.sh:1-104]()

### Round 1: Syscall and Data Volume Attribution
Using whole-process `strace -c` aggregation across sequential branches, researchers established that total system call counts remained tightly bounded (709–1078 calls per branch) and total time spent in kernel syscalls accounted for at most ~2% (3–10 ms) of the total wall clock time (188–972 ms) [bench/pause-window/PROBE-multi-branch-anomaly.md:79-88](). Furthermore, `diff_physical_bytes` actually *shrunk* in later slower branches (300–700 KB) compared to BRANCH 1 (1.8 MB), ruling out data volume growth [bench/pause-window/PROBE-multi-branch-anomaly.md:81-83]().

### Rounds 2 & 3: Moving Beyond On-CPU Blindness
Initial user-space profiling (`probe-bpftrace-fc.sh` sampling at 199 Hz and `probe-perf-flamegraph.sh`) yielded surprisingly sparse sample counts inside the Firecracker process [bench/pause-window/probe-bpftrace-fc.sh:1-94](), [bench/pause-window/probe-perf-flamegraph.sh:1-95](). Introducing `probe-offcpu.sh` via the `sched:sched_switch` and `sched:sched_wakeup` BPF tracepoints revealed the breakthrough: Firecracker was **off-CPU for ~99.7% of the slow window**, parked inside kernel sleep states rather than spinning in user-space CPU loops [bench/pause-window/probe-offcpu.sh:1-111]().

### Rounds 4 & 5: Futex Contention & Ext4 Latency
Polling `/proc/$pid/syscall` at 200 Hz (`probe-syscall-poll.sh`) alongside futex uaddr tracking (`probe-futex-trace.sh`) pointed directly to kernel page cache synchronization and block allocation delays [bench/pause-window/probe-futex-trace.sh:1-120](), [bench/pause-window/probe-syscall-poll.sh:1-104](). 

The underlying culprit was **ext4 delayed allocation (`delalloc`) combined with writeback throttling**. When Firecracker repeatedly created diff snapshots writing sparse updates to memory/snapshot backing files, ext4 deferred physical block allocation. As the number of unwritten delayed allocation blocks accumulated, subsequent fsync/write operations triggered synchronous kernel writeback throttling, blocking the Firecracker worker thread on block allocation and inode metadata locks.

---

## 3. Diagnostic Probe Scripts & Methodology

The anomaly investigation relied on a suite of specialized probe scripts located in `bench/pause-window/`. Each script isolates a specific subsystem layer.

| Script Name | Target Subsystem / Mechanism | Primary Diagnostic Output |
| :--- | :--- | :--- |
| `probe-multi-branch-strace.sh` [bench/pause-window/probe-multi-branch-strace.sh:1-89]() | Syscall distribution via `strace -c` | Per-branch summary CSV (`summary.csv`) tracking `pause_ms`, `diff_ms`, and aggregate syscall times [bench/pause-window/probe-multi-branch-strace.sh:48-81]() |
| `probe-bpftrace-fc.sh` [bench/pause-window/probe-bpftrace-fc.sh:1-94]() | User-space CPU hot spots via `profile:hz:199` | User-space stack trace sample counts for the Firecracker PID [bench/pause-window/probe-bpftrace-fc.sh:54-60]() |
| `probe-perf-flamegraph.sh` [bench/pause-window/probe-perf-flamegraph.sh:1-95]() | DWARF-unwound CPU flamegraphs | SVG call graphs (`.svg`, `.folded`) during the slow branch regime [bench/pause-window/probe-perf-flamegraph.sh:79-87]() |
| `probe-offcpu.sh` [bench/pause-window/probe-offcpu.sh:1-111]() | Kernel scheduler blocking via `sched_switch` | Kernel stacks paired with total sleep duration in microseconds (`@offcpu_us`) [bench/pause-window/probe-offcpu.sh:52-75]() |
| `probe-futex-trace.sh` [bench/pause-window/probe-futex-trace.sh:1-120]() | Futex contention via `sys_enter_futex` / `sys_exit_futex` | Histograms of wait time and call counts grouped by `uaddr` and operation [bench/pause-window/probe-futex-trace.sh:50-71]() |
| `probe-syscall-poll.sh` [bench/pause-window/probe-syscall-poll.sh:1-104]() | High-frequency polling of `/proc/$pid/syscall` at 200 Hz | Real-time syscall state logs during the execution window [bench/pause-window/probe-syscall-poll.sh:44-55]() |

Sources: [bench/pause-window/probe-multi-branch-strace.sh:1-89](), [bench/pause-window/probe-bpftrace-fc.sh:1-94](), [bench/pause-window/probe-perf-flamegraph.sh:1-95](), [bench/pause-window/probe-offcpu.sh:1-111](), [bench/pause-window/probe-futex-trace.sh:1-120](), [bench/pause-window/probe-syscall-poll.sh:1-104]()

---

## 4. Code Architecture & Subsystem Interaction

The relationship between Sandstorm's node controller API, the Firecracker VMM backend, and the kernel storage layer during diff snapshot execution is mapped below:

```mermaid
graph LR
    subgraph ControlPlane ["Sandstorm Controller (sandstorm-core)"]
        A["master/api.rs"] -->|POST /v1/sandboxes/:id/branch| B["node/runtime.rs"]
    end

    subgraph VMMBackend ["Firecracker Process"]
        B -->|PUT /snapshot/create| C["Firecracker vCPU / Snapshot Worker"]
        C -->|pwrite / fsync| D["Sparse Memory File / Diff Snapshot"]
    end

    subgraph KernelStorage ["Linux Kernel VFS / Storage"]
        D -->|Delayed Allocation| E["ext4 Delalloc Blocks"]
        E -->|Writeback Throttle| F["Sync Block Allocation / wait_for_stable_page"]
    end

    style ControlPlane fill:none,stroke:#000,stroke-width:1px
    style VMMBackend fill:none,stroke:#000,stroke-width:1px
    style KernelStorage fill:none,stroke:#000,stroke-width:1px
```
Sources: [bench/pause-window/PROBE-multi-branch-anomaly.md:1-170](), [bench/pause-window/RESULTS-v0.3.md:1-50]()

---

## 5. Resolution and Architectural Impact

The anomaly was fully resolved in v0.3.4 (commit `e06285f`, PR #152) by integrating explicit pre-allocation handling (`posix_fallocate`) into the snapshot file generation path, eliminating ext4 delayed-allocation surprises and restoring flat sub-250ms pause windows across unlimited consecutive branches [bench/pause-window/PROBE-multi-branch-anomaly.md:3-8]().

### Revised Planning Implications for Issue #118
1. **Phase 2 (`io_uring` writer):** Confirmed to assist specifically with bulk memory copying (`std::fs::copy` of base `memory.bin`), but does not directly alter diff snapshot syscall patterns [bench/pause-window/PROBE-multi-branch-anomaly.md:25-30]().
2. **Phase 3 (Background Tick Snapshots):** Re-scoped to avoid cumulative metadata scaling and delayed allocation traps by incorporating pre-allocated backing files [bench/pause-window/PROBE-multi-branch-anomaly.md:31-37]().

---

Sources:
- [bench/pause-window/PROBE-multi-branch-anomaly.md:1-166]()
- [bench/pause-window/RESULTS-v0.3.md:1-143]()
- [bench/pause-window/probe-perf-hybrid.sh:1-95]()
- [bench/pause-window/probe-perf-flamegraph.sh:1-95]()
- [bench/pause-window/probe-offcpu.sh:1-111]()
- [bench/pause-window/probe-futex-trace.sh:1-120]()
- [bench/pause-window/probe-syscall-poll.sh:1-104]()
- [bench/pause-window/probe-bpftrace-fc.sh:1-94]()
- [bench/pause-window/probe-multi-branch-strace.sh:1-89]()

---

# Page: Fleet Load Testing

# Fleet Load Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/fleet/README.md](bench/fleet/README.md)
- [bench/fleet/apps.sh](bench/fleet/apps.sh)
- [bench/fleet/apps/srv.py](bench/fleet/apps/srv.py)
- [bench/fleet/apps/web.py](bench/fleet/apps/web.py)
- [bench/fleet/baselines.py](bench/fleet/baselines.py)
- [bench/fleet/charts.py](bench/fleet/charts.py)
- [bench/fleet/loadtest.py](bench/fleet/loadtest.py)
- [bench/fleet/results/2026-10-26/README.md](bench/fleet/results/2026-10-26/README.md)
- [bench/fleet/results/2026-10-26/cross-node/app.py](bench/fleet/results/2026-10-26/cross-node/app.py)
- [bench/fleet/results/2026-10-26/cross-node/xr.sh](bench/fleet/results/2026-10-26/cross-node/xr.sh)
- [bench/fleet/results/2026-10-26/per_node.csv](bench/fleet/results/2026-10-26/per_node.csv)
- [bench/fleet/results/2026-10-26/r3/bare.jsonl](bench/fleet/results/2026-10-26/r3/bare.jsonl)
- [bench/fleet/results/2026-10-26/r3/heavy.jsonl](bench/fleet/results/2026-10-26/r3/heavy.jsonl)
- [bench/fleet/results/2026-10-26/r3/herd.jsonl](bench/fleet/results/2026-10-26/r3/herd.jsonl)
- [bench/fleet/results/2026-10-26/r3/mixed.jsonl](bench/fleet/results/2026-10-26/r3/mixed.jsonl)
- [bench/fleet/suite-master.sh](bench/fleet/suite-master.sh)
- [bench/fleet/suite-node.sh](bench/fleet/suite-node.sh)
- [bench/fleet/summary.py](bench/fleet/summary.py)
- [bench/fleet/workloads.py](bench/fleet/workloads.py)
- [crates/sandstorm-core/src/master/api.rs](crates/sandstorm-core/src/master/api.rs)
- [packaging/install.sh](packaging/install.sh)
- [scripts/fleet.sh](scripts/fleet.sh)

</details>



The fleet load testing framework (`bench/fleet/`) evaluates the control plane scalability, placement distribution, admission control behavior, and node-level gateway performance of Sandstorm v0.6 clusters [bench/fleet/README.md:1-14](). Unlike single-host microbenchmarks (`bench/`), the fleet harness exercises the master HTTP API concurrently across multiple nodes, capturing both client-observed latencies and server-side metrics [bench/fleet/loadtest.py:1-42]().

---

## The `loadtest.py` Harness & Client Architecture

The core load testing engine is implemented in `bench/fleet/loadtest.py`. It bypasses the standard Python SDK to measure exact HTTP wall times over raw sockets via a minimal custom `Client` implementation [bench/fleet/loadtest.py:75-80]().

### Key Classes and Functions

*   `Client` [bench/fleet/loadtest.py:75-121](): Manages base URLs, bearer tokens [bench/fleet/loadtest.py:98](), optional TLS context setup [bench/fleet/loadtest.py:86-90](), and executes raw HTTP methods via `urllib.request` [bench/fleet/loadtest.py:101-106](). The `call` method returns a tuple of `(status, parsed-or-text, seconds)`, explicitly capturing HTTP 503 capacity refusals as data rather than raising exceptions [bench/fleet/loadtest.py:92-96]().
*   `parse_exposition` [bench/fleet/loadtest.py:126-150](): Parses Prometheus exposition text format emitted by `/metrics`, mapping metric names to lists of label dictionaries and float values [bench/fleet/loadtest.py:132-150]().
*   `histogram_quantile` [bench/fleet/loadtest.py:169-183](): Implements Prometheus-compatible linear interpolation over histogram bucket series (`le` boundaries) [bench/fleet/loadtest.py:172-183]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Load Test CLI Run"] --> B["Preflight Health & Metrics Baseline"]
        B --> C["Concurrent Worker Ramp"]
        C --> D["Hold Window & Periodic Tier Sampling"]
        D --> E["Teardown & Cleanup Verification"]
    end

    subgraph "Code Entity Space"
        B --> F["bench/fleet/loadtest.py:Client.call"]
        C --> G["bench/fleet/loadtest.py:Client.call(POST /v1/sandboxes)"]
        D --> H["bench/fleet/loadtest.py:parse_exposition"]
        E --> I["bench/fleet/loadtest.py:Client.call(DELETE)"]
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [bench/fleet/loadtest.py:75-150](), [bench/fleet/README.md:26-35]()*

Sources: [bench/fleet/loadtest.py:1-183](), [bench/fleet/README.md:1-35]()

---

## Workloads & Gateway Traffic Simulation

While `loadtest.py` measures sandbox lifecycle and creation rates, `bench/fleet/workloads.py` simulates real-world agent traffic [bench/fleet/loadtest.py:1-12](), [bench/fleet/workloads.py:1-23](). Requests target node-level gateways directly using sandbox-specific tokens, avoiding master bottlenecking and testing wake-on-traffic cold-start paths [bench/fleet/workloads.py:1-10]().

### Workload Types and Execution Modes
*   `sleep`: Spawns sandboxes and tracks idle state transitions [bench/fleet/workloads.py:11]().
*   `herd`: Triggers simultaneous requests across variable working set sizes [bench/fleet/workloads.py:12]().
*   `mixed`: Drives mixed request rates across phases using Zipfian distribution models [bench/fleet/workloads.py:12](), [bench/fleet/suite-node.sh:19]().
*   `sizes`: Benchmarks template variants with diverse memory configurations (`app16`, `app64`, `app256`) [bench/fleet/workloads.py:13]().
*   `fill`: Fills a node or fleet up to its memory ceiling to measure admission limits and failure modes [bench/fleet/workloads.py:14]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        W1["Agent Workload Simulation"] --> W2["Fleet Gateway Discovery"]
        W2 --> W3["Sandbox Gateway Proxy Request"]
        W3 --> W4["Wake-on-Traffic Cold Restore"]
    end

    subgraph "Code Entity Space"
        W1 --> C1["bench/fleet/workloads.py:Fleet.__init__"]
        W2 --> C2["bench/fleet/workloads.py:Fleet.wait_ready"]
        W3 --> C3["bench/fleet/workloads.py:request"]
        W4 --> C4["bench/fleet/apps/srv.py:H.do_GET"]
    end

    style W1 fill:#fff,stroke:#333,stroke-width:2px
    style C1 fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [bench/fleet/workloads.py:51-160](), [bench/fleet/apps/srv.py:15-22]*

Sources: [bench/fleet/workloads.py:1-160](), [bench/fleet/apps/srv.py:1-27]()

---

## Fleet Provisioning & Application Packaging

Running fleet benchmarks requires standing up a multi-node environment using `scripts/fleet.sh` and populating template root filesystems with `bench/fleet/apps.sh` [bench/fleet/apps.sh:1-16]().

### Application Setup and Template Registration
Templates represent different runtime profiles, from minimal sleepers to numpy-backed memory workloads (`srv.py`) [bench/fleet/apps.sh:8-16]():

```bash
APPS="idle:128 web:128 app16:160 app64:224 app256:448 app512:704 app1024:1216"
```

The script copies benchmark apps to nodes (`/tmp/srv.py`, `/tmp/web.py`) [bench/fleet/apps.sh:29](), constructs minimal rootfs hierarchies featuring bind mounts (`/usr`, `/lib`, `/lib64`, `/bin`, `/sbin`, `/etc/alternatives`) [bench/fleet/apps.sh:34-40](), and registers them with the master control plane via `POST /v1/templates` [bench/fleet/apps.sh:47-52]().

| App Name | Memory Cap (MiB) | Description |
| :--- | :--- | :--- |
| `idle` | 128 | Sleeping Python process with no HTTP handler [bench/fleet/apps.sh:37,56] |
| `web` | 128 | Minimal Python HTTP server (`web.py`) returning static responses [bench/fleet/apps/web.py:11-17] |
| `appN` | 16 — 1024 | Python numpy app (`srv.py`) allocating an $N$ MiB heap read on every request [bench/fleet/apps/srv.py:9-21] |

Sources: [scripts/fleet.sh:1-43](), [bench/fleet/apps.sh:1-61](), [bench/fleet/apps/srv.py:1-27](), [bench/fleet/apps/web.py:1-22]()

---

## Test Suites & Execution Framework

Fleet evaluation splits execution across two complementary scripts: `suite-master.sh` (running on the master control plane) and `suite-node.sh` (running concurrently on each node) [bench/fleet/suite-master.sh:1-11](), [bench/fleet/suite-node.sh:1-10]().

*   **Master Suite (`suite-master.sh`)**: Manages master-side idle timer configurations via systemd drop-ins (`/etc/systemd/system/sandstorm-master.service.d/bench.conf`), executes global wall-clock load tests, and handles fleet draining [bench/fleet/suite-master.sh:20-50]().
*   **Node Suite (`suite-node.sh`)**: Drives local node gateways over loopback to eliminate network latency variance, running repeated mixed workload phases (`mixed40`, `mixed80`, `sleep`, `sizes`, `herd`) [bench/fleet/suite-node.sh:1-30]().

Sources: [bench/fleet/suite-master.sh:1-70](), [bench/fleet/suite-node.sh:1-30]()

---

## Baselines & Comparative Runtimes

To evaluate Sandstorm's density and tiering efficiency against standard runtime isolation primitives, `bench/fleet/baselines.py` runs identical workloads without Sandstorm's control plane or memory tiering [bench/fleet/baselines.py:1-32]().

### Supported Runtimes
*   `process`: Raw unisolated Python process [bench/fleet/baselines.py:19]().
*   `bwrap`: Bubblewrap namespace isolation (mount, pid, ipc, uts) sharing host network [bench/fleet/baselines.py:20]().
*   `runc`: Standard OCI container via Docker/runc with bridge networking [bench/fleet/baselines.py:21]().
*   `runsc`: gVisor secure sandbox runtime (matching Sandstorm's execution backend) without tiering [bench/fleet/baselines.py:22-23]().
*   `podman`: Podman with `crun` and container checkpoint/restore via CRIU [bench/fleet/baselines.py:24-28]().

Instances are spawned sequentially until host available memory (`MemAvailable`) drops below a 512 MiB floor — the exact reserve limit maintained by Sandstorm nodes [bench/fleet/baselines.py:13-17]().

Sources: [bench/fleet/baselines.py:1-181]()

---

## Result Summarization & Analysis

Results generated by workloads and baselines are aggregated and formatted via `bench/fleet/summary.py` [bench/fleet/summary.py:1-12](). It parses JSON lines output files, computes percentile distributions ($p_{50}$, $p_{90}$, $p_{99}$) for latencies and startup durations, and generates comparative terminal reports for mixed traffic, spot probes, and density baselines [bench/fleet/summary.py:18-96]().

Sources: [bench/fleet/summary.py:1-112]()

---

# Page: Comparative & Specialized Benchmarks

# Comparative & Specialized Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/CUBESANDBOX.md](bench/CUBESANDBOX.md)
- [bench/chain-spawn/RESULTS-v0.5.1-pip-chain.md](bench/chain-spawn/RESULTS-v0.5.1-pip-chain.md)
- [bench/chain-spawn/bench-v0.5.1-pip-chain.log](bench/chain-spawn/bench-v0.5.1-pip-chain.log)
- [bench/chart-memory-per.png](bench/chart-memory-per.png)
- [bench/chart-spawn-100.png](bench/chart-spawn-100.png)
- [bench/cube-bench.py](bench/cube-bench.py)
- [bench/cube-replay.sh](bench/cube-replay.sh)
- [bench/generate_charts.py](bench/generate_charts.py)
- [bench/ksm-memfd/RESULTS.md](bench/ksm-memfd/RESULTS.md)
- [bench/ksm-memfd/probe.py](bench/ksm-memfd/probe.py)
- [bench/live-fork-pause-window/RESULTS-v0.4.md](bench/live-fork-pause-window/RESULTS-v0.4.md)
- [bench/live-fork-pause-window/bench-live-fork.csv](bench/live-fork-pause-window/bench-live-fork.csv)
- [bench/live-fork-pause-window/bench-live-fork.py](bench/live-fork-pause-window/bench-live-fork.py)
- [docs/assets/charts/gen_charts.py](docs/assets/charts/gen_charts.py)
- [docs/assets/charts/pause-vs-dirty-ssd.png](docs/assets/charts/pause-vs-dirty-ssd.png)
- [docs/assets/charts/pause-vs-mem-ssd.png](docs/assets/charts/pause-vs-mem-ssd.png)

</details>



## Purpose and Scope
This page details the specialized benchmarks, comparative evaluations, and kernel feature probes located in the `bench/` tree. It covers performance comparisons between Sandstorm and alternative microVM or container runtimes (such as CubeSandbox, Boxlite, OpenSandbox, and Firecracker), chain-spawn mechanics (`bench/chain-spawn/`), KSM/memfd memory sharing probes (`bench/ksm-memfd/`), and charting generation pipelines (`bench/generate_charts.py`).

Sources: `bench/CUBESANDBOX.md:1-30`, `bench/generate_charts.py:1-25`, `bench/ksm-memfd/RESULTS.md:1-15`

---

## 1. Comparative Benchmarks & Runtime Ratios

Sandstorm is benchmarked against alternative runtimes on a uniform bare-metal host configuration to eliminate nested virtualization artifacts. The host environment is characterized by an Intel 12th-Gen Core i7-12700 (20 vCPU, VT-x active), 30–32 GiB DDR4 RAM, running Ubuntu 24.04 with Linux 6.14 on ext4/XFS storage.

### Runtime Performance Table (N=100 Numpy Workload)
The standard benchmark workload (`bench/compare-all.py`) issues $N=100$ concurrent requests to spawn a sandbox, execute `import numpy; numpy.zeros(5).tolist()`, and tear down the instance.

| Runtime / Backend | Spawn Time ($N=100$ Wall-Clock) | Host Memory Delta / Sandbox | Key Bottleneck / Architectural Style |
| :--- | :--- | :--- | :--- |
| **Sandstorm** | `101 ms` | `0.12 MiB` | Snapshot CoW fork-from-warm via `sandstorm-vmm` |
| **Firecracker (Cold)** | `759 ms` | `84.3 MiB` | Cold-boot one microVM per request |
| **CubeSandbox** | `1,056 ms` (Fast) / `20,304 ms` (Slow) | `5.0 MiB` | Pool reuse vs. live `mkfs.ext4` + reflink copy |
| **BoxLite** | `113,209 ms` | `—` | Fresh KVM microVM running OCI rootfs per sandbox |
| **OpenSandbox** | `121,958 ms` | `—` | Docker runtime daemon API wrapper |
| **gVisor (`runsc`)** | `288,557 ms` | `—` | OCI secure syscall interception runtime |
| **Docker (`runc`)** | `335,278 ms` | `4.3 MiB` | Standard container isolation |

### Chart Generation Pipeline
Benchmark results are compiled and rendered into publication-ready charts using `bench/generate_charts.py` and `docs/assets/charts/gen_charts.py`. Matplotlib runs in an headless `Agg` backend to output figures such as `bench/chart-spawn-100.png` and `bench/chart-memory-per.png`.

```mermaid
graph TD
    A["compare-all.py JSON Output"] -->|Environment Override| B["bench/generate_charts.py"]
    C["docs/assets/charts/gen_charts.py"] -->|Reads CSV Sweeps| D["bench/pause-window/diff-real-sweep-ssd.csv"]
    B --> E["bench/chart-spawn-100.png"]
    B --> F["bench/chart-memory-per.png"]
    C --> G["pause-vs-mem-ssd.png"]
    C --> H["pause-vs-dirty-ssd.png"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G,H default;
```
*Diagram 1: Natural Language Space to Code Entity Space for Benchmark Chart Generation.*

Sources: `bench/CUBESANDBOX.md:5-30`, `bench/generate_charts.py:1-60`, `docs/assets/charts/gen_charts.py:1-45`

---

## 2. CubeSandbox Evaluation & Storage Race Analysis

Evaluating CubeSandbox (`v0.2.0`) alongside Sandstorm revealed critical storage-layer failure modes under concurrent load. 

### CubeSandbox Storage Timeout Mechanics
When executing concurrent sandbox creations with a template size of `2 GiB` (`bench/cube-replay.sh`), Cube's worker pool invokes `mkfs.ext4` combined with XFS reflink copies. Under high concurrency ($N=100$), individual `mkfs.ext4` processes exceed the hard-coded `cmdTimeout = 3 s` defined in Cube's `storage/shell.go`. 
* **Symptom:** Subsequent filesystem reads encounter `bad magic number in superblock` errors (`newExt4RawByReflinkCopy failed`).
* **Fast-Path Resolution:** Reusing pre-formatted pool entries matching `pool_default_format_size_list` avoids live formatting entirely, dropping mean wall-clock time to `1,056 ± 14 ms` with a `100%` success rate.

Sources: `bench/CUBESANDBOX.md:79-140`, `bench/cube-replay.sh:1-70`

---

## 3. Chain-Spawn Benchmarks & Snapshot Compaction

The `bench/chain-spawn/` harness measures incremental snapshot layering depth (`L0` through `L3`) using real PyPI package installations (`numpy`, `pandas`, `scikit-learn`) on guest Linux kernels.

### Chain Depth vs. Incremental Tax
Each link added to a snapshot chain introduces a deterministic memory serialization overhead based on host SHA-256 throughput (~1.1 GiB/s).

```mermaid
graph LR
    L0["demo-pyt L0 Base (python:3.12-slim)"] -->|snapshot-diff + pip numpy| L1["py-numpy L1 (+778 ms p50)"]
    L1 -->|snapshot-diff + pip pandas| L2["py-pandas L2 (+1229 ms p50)"]
    L2 -->|snapshot-diff + pip sklearn| L3["py-sklearn L3 (+1700 ms p50)"]
    L3 -->|snapshot-compact| Flat["py-sklearn-flat (78 ms p50)"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class L0,L1,L2,L3,Flat default;
```
*Diagram 2: Chain-Spawn & Snapshot Compaction Data Flow.*

### Performance Breakdown Table
Measured across 10 iterations per head (`bench/chain-spawn/RESULTS-v0.5.1-pip-chain.md`):

| Layer / State | Chain Depth | p50 Wall-Clock | p90 Wall-Clock | Incremental Tax ($\Delta p50$) |
| :--- | :---: | :---: | :---: | :---: |
| **L0 (`demo-pyt`)** | 0 | `75 ms` | `79 ms` | — |
| **L1 (`+numpy`)** | 1 | `778 ms` | `786 ms` | `+703 ms` |
| **L2 (`+pandas`)** | 2 | `1,229 ms` | `1,258 ms` | `+451 ms` |
| **L3 (`+sklearn`)** | 3 | `1,700 ms` | `1,703 ms` | `+471 ms` |
| **Flat-Equiv** | 0 | `78 ms` | `79 ms` | *Compacted (Flattens tax to 0)* |

* **Operational Guidance:** Use `snapshot-diff` chains during agent experimentation to avoid redundant installations, then invoke `snapshot-compact` to flatten lineage for production fleets.

Sources: `bench/chain-spawn/RESULTS-v0.5.1-pip-chain.md:1-105`, `bench/chain-spawn/bench-v0.5.1-pip-chain.log:1-40`

---

## 4. Specialized Probes: KSM & Memfd Shared Mappings

The probe script `bench/ksm-memfd/probe.py` evaluates whether Linux Kernel Samepage Merging (`KSM`) can de-duplicate `memfd`-backed `MAP_SHARED` memory regions marked with `MADV_MERGEABLE`.

```mermaid
graph TD
    Probe["bench/ksm-memfd/probe.py"] -->|Configure sysfs| KSM["/sys/kernel/mm/ksm"]
    Probe --> Case1["Allocate anonymous-private + MADV_MERGEABLE"]
    Probe --> Case2["Allocate memfd_create + MAP_SHARED + MADV_MERGEABLE"]
    Case1 --> Scan1["ksmd Scans Pages"]
    Case2 --> Scan2["ksmd Scans Pages"]
    Scan1 --> Res1["pages_sharing > 0 (Merged Successfully)"]
    Scan2 --> Res2["pages_sharing == 0 (Not Scanned / Merged)"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class Probe,KSM,Case1,Case2,Scan1,Scan2,Res1,Res2 default;
```
*Diagram 3: KSM Memfd Probe Architecture and Execution Flow.*

### Probe Findings
As documented in `bench/ksm-memfd/RESULTS.md`, Linux `ksmd` successfully targets private anonymous memory allocations (`anonymous-private`), but does **not** merge identical page contents across `memfd` backed `MAP_SHARED` mappings. Consequently, Sandstorm avoids relying on controller-side `memfd` merge hints, utilizing `sandstorm doctor` health checks to validate KSM readiness instead.

Sources: `bench/ksm-memfd/probe.py:1-192`, `bench/ksm-memfd/RESULTS.md:1-52`

---

# Page: Recipes & Integrations

# Recipes & Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/INTEGRATION-CUBESANDBOX.md](docs/INTEGRATION-CUBESANDBOX.md)
- [recipes/README.md](recipes/README.md)
- [recipes/cube-langgraph/README.md](recipes/cube-langgraph/README.md)
- [recipes/jupyter-kernel/README.md](recipes/jupyter-kernel/README.md)
- [recipes/jupyter-kernel/build.sh](recipes/jupyter-kernel/build.sh)
- [recipes/langgraph-react/DEMO.md](recipes/langgraph-react/DEMO.md)
- [recipes/postgres-fixture/README.md](recipes/postgres-fixture/README.md)
- [recipes/postgres-fixture/build.sh](recipes/postgres-fixture/build.sh)
- [recipes/postgres-fixture/demo.py](recipes/postgres-fixture/demo.py)

</details>



## Purpose & Scope

The `recipes/` directory provides prebaked rootfs image definitions, initialization scripts, and framework integrations designed to demonstrate sandstorm's core fork-on-write capability (`[recipes/README.md:1-7]`). While the primary marketing framing targets AI agents requiring millisecond-scale parallel branching, the underlying primitive provides hardware-isolated `KVM` microVM child clones from a warmed parent for any workload (`[recipes/README.md:3-6]`). 

This parent page provides a high-level overview of the recipe catalog, third-party integrations (such as Tencent Cloud's CubeSandbox), and agent framework harnesses. For detailed implementation mechanics, see [Base Image Recipes](#7.1) and [Agent Branching Demos](#7.2).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["PythonNumPyRecipe"]
      B["PostgresFixtureRecipe"]
      C["JupyterKernelRecipe"]
      D["CubeSandboxIntegration"]
    end
    subgraph "CodeEntitySpace"
      E["recipes/python-numpy/build.sh"]
      F["recipes/postgres-fixture/build.sh"]
      G["recipes/jupyter-kernel/build.sh"]
      H["docs/INTEGRATION-CUBESANDBOX.md"]
    end
    A --> E
    B --> F
    C --> G
    D --> H
```
Sources: `[recipes/README.md:1-20]`, `[docs/INTEGRATION-CUBESANDBOX.md:1-21]`, `[recipes/postgres-fixture/build.sh:1-38]`

---

## Catalog of Prebaked Base Images

Sandstorm recipes transform public OCI/Docker images into warmed parent rootfs snapshots (`[recipes/README.md:35-38]`). By performing expensive initialization steps—such as Python package imports, database `initdb`, or toolchain compilation—once during parent build time, subsequent child forks inherit the exact post-warmup memory and disk state via `mmap` copy-on-write (`[recipes/README.md:59-71]`).

| Problem Solved | Recipe Directory | Base Image / Toolchain | Performance Advantage |
|---|---|---|---|
| **Database Test Fixtures** | `recipes/postgres-fixture/` | `postgres:16` | `initdb` runs once at parent build; child fork gets ready-to-query DB in ~10 ms (`[recipes/README.md:16-16]`, `[recipes/postgres-fixture/README.md:27-28]`). |
| **Code-Interpreter Agents** | `recipes/jupyter-kernel/` | `quay.io/jupyter/scipy-notebook` | Full SciPy stack pre-imported; ~1 ms per fresh kernel session (`[recipes/README.md:18-18]`, `[recipes/jupyter-kernel/README.md:10-16]`). |
| **Browser Automation Farms** | `recipes/playwright-browser/` | `mcr.microsoft.com/playwright` | Warmed headless Chromium at ~10 ms instead of ~2 s cold boot (`[recipes/README.md:17-17]`). |
| **General Compute Fan-Out** | `recipes/python-numpy/` | `python:3.12-slim` | Canonical benchmark rootfs measuring pause windows and multi-branch memory scaling (`[recipes/README.md:19-19]`). |

For deep-dive instructions on `build.sh` patterns, bundle structures, and execution harnesses, see [Base Image Recipes](#7.1).

Sources: `[recipes/README.md:10-72]`, `[recipes/postgres-fixture/README.md:1-58]`, `[recipes/jupyter-kernel/README.md:1-33]`

---

## Agent Branching & Parallelism Demos

Stateful AI agents often need to explore multiple reasoning paths concurrently from the exact same in-flight conversational and memory state (`[recipes/README.md:14-14]`). Sandstorm provides host-side orchestration scripts that capture a running agent, fork multiple grandchildren via `POST /v1/sandboxes/:id/branch`, and inject distinct prompt hints via side-channel files (`[recipes/langgraph-react/DEMO.md:11-32]`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["LangGraphReActDemo"]
      B["CrewAIFanout"]
      C["SpeculativeAgent"]
    end
    subgraph "CodeEntitySpace"
      D["recipes/langgraph-react/demo.sh"]
      E["recipes/crewai-fanout/"]
      F["recipes/speculative-agent/"]
    end
    A --> D
    B --> E
    C --> F
```
Sources: `[recipes/README.md:14-14]`, `[recipes/langgraph-react/DEMO.md:91-99]`

The integration harnesses cover major multi-agent and workflow frameworks, including LangGraph ReAct, CrewAI, AutoGen, OpenAI Swarm, and Model Context Protocol (MCP) clients (`[recipes/README.md:27-34]`). For step-by-step benchmark methodologies, log outputs, and divergence metrics, see [Agent Branching Demos](#7.2).

Sources: `[recipes/README.md:14-34]`, `[recipes/langgraph-react/DEMO.md:1-66]`

---

## Third-Party Integrations: CubeSandbox

Sandstorm can operate alongside full cluster runtimes like Tencent Cloud's CubeSandbox (`[docs/INTEGRATION-CUBESANDBOX.md:1-11]`). While CubeSandbox provides multi-node cluster scheduling and an E2B-compatible REST API (`[docs/INTEGRATION-CUBESANDBOX.md:11-19]`), Sandstorm provides a specialized fork-on-write primitive (`[docs/INTEGRATION-CUBESANDBOX.md:11-17]`).

| Component | Sandstorm (`sandstormd`) | CubeSandbox (`CubeMaster` / `Cubelet`) |
|---|---|---|
| **Hypervisor / VMM** | Firecracker (`[docs/INTEGRATION-CUBESANDBOX.md:12-13]`) | Custom rust-vmm VMM (`[docs/INTEGRATION-CUBESANDBOX.md:12-13]`) |
| **Fork-on-Write** | Shipped (`POST /v1/sandboxes/:id/branch`) (`[docs/INTEGRATION-CUBESANDBOX.md:14-17]`) | Roadmap item ("Event-level snapshot rollback") (`[docs/INTEGRATION-CUBESANDBOX.md:17-17]`) |
| **Clustering** | Single-node daemon fleet primitive (`[docs/INTEGRATION-CUBESANDBOX.md:18-18]`) | Multi-node cluster with master/node architecture (`[docs/INTEGRATION-CUBESANDBOX.md:18-18]`) |

Engineers deploying both systems can route steady-state, E2B-compatible agent tasks to CubeSandbox while utilizing Sandstorm for high-frequency fork-and-explore workloads (`[recipes/cube-langgraph/README.md:46-86]`).

Sources: `[docs/INTEGRATION-CUBESANDBOX.md:1-100]`, `[recipes/cube-langgraph/README.md:1-147]`

---

# Page: Base Image Recipes

# Base Image Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [recipes/README.md](recipes/README.md)
- [recipes/agent-workbench/README.md](recipes/agent-workbench/README.md)
- [recipes/agent-workbench/build.sh](recipes/agent-workbench/build.sh)
- [recipes/coding-agent/README.md](recipes/coding-agent/README.md)
- [recipes/coding-agent/build.sh](recipes/coding-agent/build.sh)
- [recipes/e2b-codeinterpreter/README.md](recipes/e2b-codeinterpreter/README.md)
- [recipes/e2b-codeinterpreter/build.sh](recipes/e2b-codeinterpreter/build.sh)
- [recipes/e2b-codeinterpreter/demo.py](recipes/e2b-codeinterpreter/demo.py)
- [recipes/jupyter-kernel/README.md](recipes/jupyter-kernel/README.md)
- [recipes/jupyter-kernel/build.sh](recipes/jupyter-kernel/build.sh)
- [recipes/nodejs/README.md](recipes/nodejs/README.md)
- [recipes/nodejs/build.sh](recipes/nodejs/build.sh)
- [recipes/playwright-browser/README.md](recipes/playwright-browser/README.md)
- [recipes/playwright-browser/build.sh](recipes/playwright-browser/build.sh)
- [recipes/postgres-fixture/README.md](recipes/postgres-fixture/README.md)
- [recipes/postgres-fixture/build.sh](recipes/postgres-fixture/build.sh)
- [recipes/postgres-fixture/demo.py](recipes/postgres-fixture/demo.py)
- [rootfs-init/tests/README.md](rootfs-init/tests/README.md)
- [rootfs-init/tests/e2e-playwright.sh](rootfs-init/tests/e2e-playwright.sh)
- [rootfs-init/tests/fake-warmup.py](rootfs-init/tests/fake-warmup.py)
- [rootfs-init/tests/smoke-sdk.py](rootfs-init/tests/smoke-sdk.py)
- [rootfs-init/tests/smoke-test.sh](rootfs-init/tests/smoke-test.sh)

</details>



## Purpose & Scope
This page details the implementation patterns for Sandstorm's base image recipes (`recipes/`) [recipes/README.md:1-20](). A recipe is a self-contained catalog entry that transforms a public OCI/Docker image into a warmed, snapshot-ready ext4 rootfs (`parent.ext4`) [recipes/README.md:35-52](). By running initialization hooks (such as database `initdb` or browser process launching) *before* taking the VM snapshot, Sandstorm enables child microVMs to inherit the fully warmed runtime state via copy-on-write (`mmap CoW`), reducing cold-start latencies from seconds to milliseconds [recipes/README.md:10-19]().

---

## 1. Recipe Architecture & The `build.sh` Lifecycle

Every recipe follows a uniform build pattern orchestrated by a local shell script `recipes/<name>/build.sh` [recipes/README.md:35-43](). The process delegates base image pulling and filesystem creation to the core utility script `scripts/build-rootfs.sh`, mounts the resulting ext4 loop device, injects recipe-specific warmup hooks and configuration environment variables, and prepares the image for the `sandstorm snapshot` command [recipes/playwright-browser/build.sh:10-151](), [recipes/postgres-fixture/build.sh:12-68]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Upstream OCI Image"] --> B["RootFS Conversion"]
        B --> C["Warmup Script Injection"]
        C --> D["MicroVM Snapshot"]
        D --> E["Fork-on-Write Children"]
    end

    subgraph "Code Entity Space"
        O["Image string in recipes/<name>/build.sh"] --> S["scripts/build-rootfs.sh"]
        S --> M["Loop Mount & chroot / bind-mounts"]
        M --> W["/opt/sandstorm-warmup.js or custom binaries"]
        W --> E2["sandstorm snapshot --tag <name>"]
        E2 --> F["sandstorm fork -n N --per-child-netns"]
    end

    A -.-> O
    B -.-> S
    C -.-> M
    C -.-> W
    D -.-> E2
    E -.-> F

    style A fill:#fff,stroke:#000,stroke-width:1px
    style O fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [recipes/README.md:35-52](), [recipes/playwright-browser/build.sh:10-166](), [recipes/postgres-fixture/build.sh:12-79]()*

---

## 2. Core Recipe Catalog & Implementation Patterns

The `recipes/` directory houses specialized definitions tailored to distinct high-throughput workloads [recipes/README.md:10-19](). Each recipe optimizes a specific runtime stack.

### 2.1. `python-numpy`
* **Parent Image**: `python:3.12-slim` + `python3-numpy` [recipes/README.md:63]()
* **Size**: ~1.5 GB [recipes/README.md:63]()
* **Purpose**: Serves as the canonical fan-out benchmark measuring baseline microVM fork performance and memory inheritance [recipes/README.md:19](), [recipes/README.md:63](). Because standard Python imports and NumPy initialization occur inside the parent prior to snapshotting, forked children possess an immediately ready numerical computing environment.

### 2.2. `postgres-fixture`
* **Parent Image**: `postgres:16` [recipes/postgres-fixture/build.sh:17]()
* **Size**: ~500 MB [recipes/README.md:64]()
* **Purpose**: Runs `initdb` and pre-launches the PostgreSQL `postmaster` process during the build phase [recipes/postgres-fixture/README.md:1-7](). 
* **Implementation Pattern**: The build script [recipes/postgres-fixture/build.sh:12-79]() injects python3 dependencies (required by `sandstorm-init.sh`) and installs `/usr/local/bin/sandstorm-pg-warmup` [recipes/postgres-fixture/build.sh:21-60](). The environment is declared in `/etc/sandstorm-recipe.env` [recipes/postgres-fixture/build.sh:62-68]():
```bash
SANDSTORM_WARMUP_CMD=/usr/local/bin/sandstorm-pg-warmup
SANDSTORM_RECIPE=postgres-fixture
PG_USER=sandstorm
PG_DATABASE=sandstorm_test
```
Each child fork obtains an isolated database with an identical schema seed in ~10 ms, avoiding the ~2 second `initdb` and container startup penalty [recipes/postgres-fixture/README.md:16-32]().

### 2.3. `playwright-browser`
* **Parent Image**: `mcr.microsoft.com/playwright:v1.50.0-jammy` [recipes/playwright-browser/build.sh:18]()
* **Size**: ~2.5 GB rootfs, ~1.5 GiB resident memory after warm-up [recipes/playwright-browser/build.sh:8-9]()
* **Purpose**: Browser automation fan-out for AI agents (e.g., web-scraping, computer-use UI automation) [recipes/playwright-browser/README.md:21-44]().
* **Implementation Pattern**: The build script loop-mounts the rootfs, binds host `/proc`, `/sys`, and `/dev` directories, executes a chroot `npm install` for the matching `playwright` module version, and drops an asynchronous Node.js warmup script at `/opt/sandstorm-warmup.js` [recipes/playwright-browser/build.sh:32-141](). 
* **Gotchas**: Requires `--mem-size-mib 2048` or higher during `sandstorm snapshot` to prevent Chromium from triggering OOM killer conditions inside the microVM [recipes/playwright-browser/README.md:10-20]().

### 2.4. `jupyter-kernel`
* **Parent Image**: `quay.io/jupyter/scipy-notebook:latest` [recipes/jupyter-kernel/build.sh:12]()
* **Size**: ~3 GB rootfs, ~700 MiB memory image [recipes/jupyter-kernel/README.md:32]()
* **Purpose**: Jupyter code interpreter environments with pre-imported SciPy, Pandas, NumPy, and scikit-learn stacks [recipes/jupyter-kernel/README.md:1-6]().
* **Implementation Pattern**: Leverages `--boot-wait-secs 20` during snapshot creation to allow IPython and the SciPy stack to fully populate memory pages prior to freezing [recipes/jupyter-kernel/build.sh:1-29]().

### 2.5. Additional Runtimes (`nodejs`, `coding-agent`, `e2b-codeinterpreter`)
* **`nodejs`**: Built on `node:22-slim` (~250 MB); optimized for lightweight JavaScript/TypeScript execution [recipes/README.md:70]().
* **`coding-agent`**: Built on `python:3.12` + git + ruff + black + pytest (~1.8 GB); supplies a complete developer toolchain for SWE-style autonomous coding agents [recipes/README.md:69]().
* **`e2b-codeinterpreter`**: Built from `e2bdev/code-interpreter` (~600 MB); provides a lightweight alternative aligned with Anthropic/OpenAI code execution tutorials [recipes/README.md:68]().

---

## 3. Warmup Protocols & Agent Integration

Sandstorm guest agents coordinate with application runtimes using line-delimited JSON protocols over standard input/output (`stdin`/`stdout`) [recipes/playwright-browser/build.sh:62-141](). 

```mermaid
graph TD
    subgraph "Host Environment"
        A["sandstorm-controller / SDK Client"] -->|"TCP / v1 API"| B["sandstorm-agent.py (PID 1)"]
    end

    subgraph "Guest MicroVM Runtime Space"
        B -->|"stdin / stdout IPC"| C["sandstorm-warmup.js (Node / Python)"]
        C -->|"Chromium CDP / Interpreter"| D["Warmed Application State"]
    end

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [recipes/playwright-browser/build.sh:62-141](), [rootfs-init/tests/README.md:1-22]*

### Protocol Specification
When the guest system boots, `sandstorm-agent.py` evaluates the `SANDSTORM_WARMUP_CMD` defined in `/etc/sandstorm-recipe.env` [recipes/playwright-browser/build.sh:143-151]().
1. **Readiness Handshake**: The warmup process emits a single JSON object to `stdout` once initialization completes [recipes/playwright-browser/build.sh:68-95]():
   ```json
   {"ready": true}
   ```
2. **Request Execution**: The agent multiplexes `Sandbox.eval()` requests into the warmup process via `stdin` [recipes/playwright-browser/build.sh:68-76]():
   ```json
   {"id": "1", "code": "await page.goto('https://example.com'); return await page.title();"}
   ```
3. **Reply & Serialization**: The warmup process executes the code against the warmed context and returns serialized results [recipes/playwright-browser/build.sh:97-130]():
   ```json
   {"id": "1", "result": "Example Domain"}
   ```
   *Special Number Sentinels*: Non-finite numbers (`NaN`, `Infinity`, `-Infinity`) are converted to string sentinels (`__js_NaN__`, `__js_Infinity__`, `__js_-Infinity__`) to prevent JSON serialization faults and allow proper reconstruction in the Python or TypeScript SDKs [recipes/playwright-browser/build.sh:109-124](), [rootfs-init/tests/smoke-sdk.py:1-53]().

---
*Sources: [recipes/README.md:1-82](), [recipes/playwright-browser/build.sh:1-166](), [recipes/postgres-fixture/build.sh:1-84](), [recipes/postgres-fixture/README.md:1-164](), [recipes/jupyter-kernel/build.sh:1-29](), [rootfs-init/tests/README.md:1-43]*

---

# Page: Agent Branching Demos

# Agent Branching Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/autogen-branch/README.md](recipes/autogen-branch/README.md)
- [recipes/autogen-branch/demo.py](recipes/autogen-branch/demo.py)
- [recipes/ci-parallel-pytest/README.md](recipes/ci-parallel-pytest/README.md)
- [recipes/ci-parallel-pytest/build.sh](recipes/ci-parallel-pytest/build.sh)
- [recipes/ci-parallel-pytest/demo.py](recipes/ci-parallel-pytest/demo.py)
- [recipes/ci-parallel-pytest/test_project/pyproject.toml](recipes/ci-parallel-pytest/test_project/pyproject.toml)
- [recipes/ci-parallel-pytest/test_project/tests/test_arithmetic.py](recipes/ci-parallel-pytest/test_project/tests/test_arithmetic.py)
- [recipes/ci-parallel-pytest/test_project/tests/test_numpy_ops.py](recipes/ci-parallel-pytest/test_project/tests/test_numpy_ops.py)
- [recipes/ci-parallel-pytest/test_project/tests/test_pandas_etl.py](recipes/ci-parallel-pytest/test_project/tests/test_pandas_etl.py)
- [recipes/ci-parallel-pytest/test_project/tests/test_sklearn_models.py](recipes/ci-parallel-pytest/test_project/tests/test_sklearn_models.py)
- [recipes/ci-parallel-pytest/test_project/tests/test_text_processing.py](recipes/ci-parallel-pytest/test_project/tests/test_text_processing.py)
- [recipes/coding-agent-fork/README.md](recipes/coding-agent-fork/README.md)
- [recipes/coding-agent-fork/demo.sh](recipes/coding-agent-fork/demo.sh)
- [recipes/coding-agent-fork/results-2026-05-19/branch.json](recipes/coding-agent-fork/results-2026-05-19/branch.json)
- [recipes/coding-agent-fork/results-2026-05-19/minimal-agent.log](recipes/coding-agent-fork/results-2026-05-19/minimal-agent.log)
- [recipes/coding-agent-fork/results-2026-05-19/rewrite-agent.log](recipes/coding-agent-fork/results-2026-05-19/rewrite-agent.log)
- [recipes/coding-agent-fork/results-2026-05-19/rewrite-init-py.txt](recipes/coding-agent-fork/results-2026-05-19/rewrite-init-py.txt)
- [recipes/coding-agent-fork/results-2026-05-19/skip-agent.log](recipes/coding-agent-fork/results-2026-05-19/skip-agent.log)
- [recipes/coding-agent-fork/results-2026-05-19/skip-init-py.txt](recipes/coding-agent-fork/results-2026-05-19/skip-init-py.txt)
- [recipes/coding-agent-fork/results-2026-05-19/source-agent.log](recipes/coding-agent-fork/results-2026-05-19/source-agent.log)
- [recipes/coding-agent-fork/results-2026-05-19/source-init-py.txt](recipes/coding-agent-fork/results-2026-05-19/source-init-py.txt)
- [recipes/crewai-fanout/README.md](recipes/crewai-fanout/README.md)
- [recipes/crewai-fanout/demo.py](recipes/crewai-fanout/demo.py)
- [recipes/langgraph-react/README.md](recipes/langgraph-react/README.md)
- [recipes/langgraph-react/agent.py](recipes/langgraph-react/agent.py)
- [recipes/langgraph-react/build.sh](recipes/langgraph-react/build.sh)
- [recipes/langgraph-react/demo.sh](recipes/langgraph-react/demo.sh)
- [recipes/langgraph-react/results-2026-05-17/branch.json](recipes/langgraph-react/results-2026-05-17/branch.json)
- [recipes/langgraph-react/results-2026-05-17/child-cost-transcript.jsonl](recipes/langgraph-react/results-2026-05-17/child-cost-transcript.jsonl)
- [recipes/langgraph-react/results-2026-05-17/child-minimal-transcript.jsonl](recipes/langgraph-react/results-2026-05-17/child-minimal-transcript.jsonl)
- [recipes/langgraph-react/results-2026-05-17/child-thorough-transcript.jsonl](recipes/langgraph-react/results-2026-05-17/child-thorough-transcript.jsonl)
- [recipes/langgraph-react/results-2026-05-17/source-parent-transcript.jsonl](recipes/langgraph-react/results-2026-05-17/source-parent-transcript.jsonl)
- [recipes/langgraph-react/results-2026-05-17/summary.json](recipes/langgraph-react/results-2026-05-17/summary.json)
- [recipes/langgraph-react/results-2026-05-17/summary.md](recipes/langgraph-react/results-2026-05-17/summary.md)
- [recipes/langgraph-react/results-2026-05-18/branch.json](recipes/langgraph-react/results-2026-05-18/branch.json)
- [recipes/langgraph-react/results-2026-05-18/child-cost-transcript.jsonl](recipes/langgraph-react/results-2026-05-18/child-cost-transcript.jsonl)
- [recipes/langgraph-react/results-2026-05-18/child-minimal-transcript.jsonl](recipes/langgraph-react/results-2026-05-18/child-minimal-transcript.jsonl)
- [recipes/langgraph-react/results-2026-05-18/child-thorough-transcript.jsonl](recipes/langgraph-react/results-2026-05-18/child-thorough-transcript.jsonl)
- [recipes/langgraph-react/results-2026-05-18/source-parent-transcript.jsonl](recipes/langgraph-react/results-2026-05-18/source-parent-transcript.jsonl)
- [recipes/langgraph-react/results-2026-05-18/summary.json](recipes/langgraph-react/results-2026-05-18/summary.json)
- [recipes/langgraph-react/summarize.py](recipes/langgraph-react/summarize.py)
- [recipes/openai-swarm/README.md](recipes/openai-swarm/README.md)
- [recipes/openai-swarm/demo.py](recipes/openai-swarm/demo.py)
- [recipes/speculative-agent/README.md](recipes/speculative-agent/README.md)
- [recipes/speculative-agent/demo.py](recipes/speculative-agent/demo.py)

</details>



## Purpose and Scope
This page documents the agent branching and fan-out demonstration suite located under `recipes/`. These demos illustrate how Sandstorm's core primitives (`BRANCH` with `diff=true`, fleet spawning, and isolated microVM execution) solve fundamental limitations in current AI agent frameworks, such as cold-start overheads, process-level state contamination, and lack of true fork-on-write semantics. We cover implementation patterns, data flows, and runtime metrics for `speculative-agent`, `autogen-branch`, `crewai-fanout`, `openai-swarm`, `langgraph-react`, and parallel CI workflows.

Sources: [recipes/speculative-agent/README.md:1-16](), [recipes/autogen-branch/demo.py:1-47]()

---

## 1. Speculative Execution Pattern (`speculative-agent`)
The `speculative-agent` recipe implements the speculative-decoding pattern from LLM serving as an agent decision primitive. When an agent reaches a decision point, it clones its active sandbox via `BRANCH`, fans out multiple children pursuing different strategies in parallel across isolated microVMs, and uses a judge to select the winner [recipes/speculative-agent/README.md:1-40]().

### Implementation and Data Flow
The orchestration script provisions a source sandbox, executes a setup pass, and calls `Controller.branch_sandbox(..., diff=true)` [recipes/speculative-agent/README.md:44-50](). It then spawns grandchildren using `Controller.spawn_sandboxes()`, where each child inherits pre-loaded Python state and libraries like NumPy without re-import penalties [recipes/speculative-agent/README.md:47-52]().

```mermaid
graph TD
    Source[""SourceSandbox (Python+NumPy Warm)""] -->|""Controller.branch_sandbox(diff=true)""| Branch[""BranchTag (v0.3 Fast Path ~200ms)""]
    Branch -->|""Controller.spawn_sandboxes(n=3)""] ChildLoop[""ChildMicroVM: loop""]
    Branch -->|""Controller.spawn_sandboxes(n=3)""] ChildFormula[""ChildMicroVM: formula""]
    Branch -->|""Controller.spawn_sandboxes(n=3)""] ChildNumpy[""ChildMicroVM: numpy""]
    ChildLoop --> Judge[""judge(StrategyResult)""]
    ChildFormula --> Judge
    ChildNumpy --> Judge
    Judge -->|""Fastest Correct Answer""| Winner[""Selected Strategy Winner""]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 1: Speculative agent branch-and-fan-out data flow and entity mapping.*

Sources: [recipes/speculative-agent/README.md:1-56](), [recipes/speculative-agent/demo.py:116-160]()

---

## 2. Framework Integrations (`autogen-branch`, `crewai-fanout`, `openai-swarm`)

Sandstorm integrates into existing multi-agent frameworks by providing drop-in execution backends and tool wrappers that expose copy-on-write branching without modifying core orchestration loops.

### AutoGen Integration (`autogen-branch`)
AutoGen is integrated by implementing `autogen_core.code_executor.CodeExecutor` via `SandstormCommandLineCodeExecutor`, which routes `execute_code_blocks` calls to `Controller.exec_command()` [recipes/autogen-branch/demo.py:86-135](). Mid-conversation branching captures accumulated filesystem and memory state into a new snapshot tag [recipes/autogen-branch/demo.py:24-29]().

```python
# Core execution mapping in autogen-branch
result = self._controller.exec_command(
    self._sandbox_id,
    ["python3", "-c", block.code],
    timeout_secs=30,
)
```
[recipes/autogen-branch/demo.py:120-124]()

Sources: [recipes/autogen-branch/README.md:1-48](), [recipes/autogen-branch/demo.py:72-154]()

### CrewAI Integration (`crewai-fanout`)
CrewAI agents execute tool calls inside dedicated sandboxes using `SandstormRun`, a subclass of `CrewAI`'s `BaseTool` [recipes/crewai-fanout/demo.py:102-141](). Sandboxes are provisioned in bulk via `Controller.spawn_sandboxes()`, isolating agents from shared-GIL or package-import contamination [recipes/crewai-fanout/README.md:9-21]().

```python
# CrewAI tool execution binding
def _run(self, code: str) -> str:
    result = controller.exec_command(
        self.sandbox_id,
        ["python3", "-c", code],
        timeout_secs=30,
    )
    return result.get("stdout", "").strip()
```
[recipes/crewai-fanout/demo.py:128-140]()

Sources: [recipes/crewai-fanout/README.md:1-40](), [recipes/crewai-fanout/demo.py:77-141]()

### OpenAI Swarm Integration (`openai-swarm`)
In Swarm-style handoffs, agent handoffs are coupled with a `do_handoff()` helper that executes `Controller.branch_sandbox()` and updates the active `SandstormRunner.sandbox_id` in-place [recipes/openai-swarm/demo.py:85-134](). This allows the receiving agent to inherit scratch files (such as `/tmp/notes.json`) from the sending agent [recipes/openai-swarm/README.md:22-38]().

Sources: [recipes/openai-swarm/README.md:1-39](), [recipes/openai-swarm/demo.py:84-135]()

```mermaid
graph TD
    AgentFramework[""AgentFramework (AutoGen / CrewAI / Swarm)""] -->|""Adapter Layer""| SandstormSDK[""sandstorm.Controller""]
    SandstormSDK -->|""exec_command()""| CodeExec[""SandstormCommandLineCodeExecutor""]
    SandstormSDK -->|""spawn_sandboxes()""| CrewTool[""SandstormRun (CrewAI BaseTool)""]
    SandstormSDK -->|""branch_sandbox()""| Handoff[""do_handoff() (OpenAI Swarm)""]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 2: Agent framework bindings mapping to Sandstorm SDK entities.*

Sources: [recipes/autogen-branch/demo.py:86-154](), [recipes/crewai-fanout/demo.py:102-141](), [recipes/openai-swarm/demo.py:85-134]()

---

## 3. Long-Running ReAct & Branch-and-Fan-Out (`langgraph-react`)
The `langgraph-react` recipe simulates a complex planning agent that runs steps, hits a decision boundary, triggers a daemon `BRANCH`, and fans out three children with different steering prompts [recipes/langgraph-react/demo.sh:5-18]().

### Orchestrator and Agent Architecture
1. **Daemon Orchestration (`demo.sh`)**: Spawns a source sandbox, launches `agent.py` in the background via `guest_exec()`, polls `/tmp/sandstorm-agent-stdout.log` for the ready marker, invokes `POST /v1/sandboxes/{id}/branch`, and spawns three grandchildren [recipes/langgraph-react/demo.sh:65-149]().
2. **Side-Channel Steering (`agent.py`)**: Before every LLM request, the agent reads `/tmp/sandstorm-hint.txt`. If populated, the hint is appended as a system steering message [recipes/langgraph-react/agent.py:90-106](). Grandchildren receive distinct hints (`thorough`, `minimal`, `cost`) post-branching [recipes/langgraph-react/demo.sh:151-164]().
3. **Transcript Rendering (`summarize.py`)**: Parses JSONL event streams (`start`, `think`, `tool_call`, `hint`, `answer`, `stop`) to compile `summary.md` and `summary.json` [recipes/langgraph-react/summarize.py:27-90]().

Sources: [recipes/langgraph-react/demo.sh:1-115](), [recipes/langgraph-react/agent.py:61-127](), [recipes/langgraph-react/summarize.py:46-90]()

---

## 4. Code-Editing & Parallel Testing (`ci-parallel-pytest`)
The `ci-parallel-pytest` recipe demonstrates running isolated Python test suites concurrently across a fleet of microVMs [recipes/ci-parallel-pytest/README.md:1-20](). By utilizing warm snapshots containing pre-installed scientific computing libraries (`numpy`, `pandas`, `scikit-learn`), test directories are fanned out and executed in parallel without shared filesystem interference or lock contention.

Sources: [recipes/ci-parallel-pytest/README.md:1-25]()

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-typescript.yml](.github/workflows/ci-typescript.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/pr-policy.yml](.github/workflows/pr-policy.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [scripts/dev/panel.sh](scripts/dev/panel.sh)

</details>



## Purpose and Scope

This page provides a high-level overview of the development workflow for Sandstorm, covering contribution guidelines, continuous integration (CI) enforcement, and local developer harnesses. Detailed technical specifications, deep-dive procedures, and experimental proofs of concept are maintained in the respective child pages:
- For contribution rules and CI pipeline definitions, see [CI Pipelines & Contribution Policy](#8.1).
- For local harness execution scripts and experiments, see [Developer Scripts & Experiments](#8.2).

Sources: `CONTRIBUTING.md:1-54`, `.github/workflows/ci.yml:1-17`

---

## CI Pipelines & Contribution Policy

Sandstorm enforces a strict branch and contribution model to ensure code quality and traceability. Daily development targets the `dev` branch, while `main` represents the stable release line [CONTRIBUTING.md:3-8]. Pull requests to `main` are restricted exclusively to the `dev` branch via automated policy enforcement (`.github/workflows/pr-policy.yml`) [CONTRIBUTING.md:7-8, .github/workflows/pr-policy.yml:9-30].

Automated validation runs across multiple environments using GitHub Actions, validating Rust targets, Python benchmarks, agent environments, TypeScript SDKs, and Model Context Protocol (MCP) toolchains [.github/workflows/ci.yml:16-117]. Additionally, every commit requires a Developer Certificate of Origin (DCO) sign-off (`git commit --signoff`) [CONTRIBUTING.md:17-27].

For full details regarding pipeline configurations, matrix builds, backend labeling (`backend:gvisor` vs `backend:firecracker`), and branch restrictions, see [CI Pipelines & Contribution Policy](#8.1).

### CI and Branch Promotion Flow

```mermaid
graph TD
    sub1[""Developer Commit""] -->|"git commit --signoff"| sub2[""dev Branch""]
    sub2 -->|push event| sub3[".github/workflows/ci.yml"]
    sub3 -->|rust target| sub4["cargo test --all"]
    sub3 -->|python target| sub5["test_agent_env.py"]
    sub2 -->|"PR promotion"| sub6[".github/workflows/pr-policy.yml"]
    sub6 -->|validation gate| sub7["main Branch"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
Sources: `.github/workflows/ci.yml:1-117`, `.github/workflows/pr-policy.yml:1-31`, `CONTRIBUTING.md:1-28`

---

## Developer Scripts & Experiments

Local development leverages orchestration scripts located in the `scripts/dev/` directory to spin up master control planes, configure node agents, execute mTLS handshakes, and validate single-node or multi-node topologies [scripts/dev/panel.sh:15-88]. For instance, `scripts/dev/panel.sh` automates a comprehensive end-to-end test of the web panel, token generation, API endpoints (`/v1/node-bootstrap`), and `systemd` service provisioning [scripts/dev/panel.sh:15-82].

Experimental architectures (such as userfaultfd (`UFFD`) and `memfd` live-fork proofs of concept) are staged separately before integration into the primary `sandstorm-core` or `sandstorm-vmm` crates. 

For a complete breakdown of the developer harness utilities, testing scripts, and experimental features, see [Developer Scripts & Experiments](#8.2).

### Local Developer Harness Architecture

```mermaid
graph TD
    sub1[""Harness Entrypoint""] -->|"shell invocation"| sub2["scripts/dev/panel.sh"]
    sub2 -->|binary execution| sub3["sandstormd serve"]
    sub3 -->|token issuance| sub4["/v1/node-bootstrap"]
    sub2 -->|service install| sub5["sandstorm-node.service"]
    sub2 -->|metrics query| sub6["/v1/nodes"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
Sources: `scripts/dev/panel.sh:1-99`, `CONTRIBUTING.md:29-54`

---

# Page: CI Pipelines & Contribution Policy

# CI Pipelines & Contribution Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-typescript.yml](.github/workflows/ci-typescript.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/pr-policy.yml](.github/workflows/pr-policy.yml)
- [.github/workflows/publish-pypi-mcp.yml](.github/workflows/publish-pypi-mcp.yml)
- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [packaging/k8s/README.md](packaging/k8s/README.md)
- [scripts/dev/panel.sh](scripts/dev/panel.sh)

</details>



## Purpose & Scope

This page details the continuous integration (CI) infrastructure, GitHub Actions workflows, contribution workflows, branch models, and release automation for the Sandstorm codebase. It defines how code flows from developer workstations through validation gates (`dev` and `main`) to downstream consumers (Rust binaries, Python SDKs, TypeScript packages, and container registries).

---

## Branch Model & Contribution Policy

Sandstorm enforces a strict dual-branch model and contribution gate to maintain stability across the stable release line and daily development.

- **`dev`**: The default repository branch where all feature, fix, documentation, and dependency pull requests land [CONTRIBUTING.md:3-6]().
- **`main`**: The stable release line. Pull requests to `main` are accepted exclusively from the repository's `dev` branch [CONTRIBUTING.md:7-8]().
- **Developer Certificate of Origin (DCO)**: Every commit must be signed off to certify compliance with licensing terms using `git commit --signoff` [CONTRIBUTING.md:17-27]().
- **Backend Categorization**: Issues and PRs are triaged using backend labels (`backend:gvisor` and `backend:firecracker`) to separate default gVisor runtimes from hardware-dependent KVM/Firecracker components [CONTRIBUTING.md:29-53]().

Title: "Branch Model and PR Policy Architecture"
```mermaid
graph TD
    Developer[""Contributor Workstation""] -->|"opens PR against"| DevBranch[""dev branch .github/workflows/ci.yml""]
    DevBranch -->|"rust & sdk checks pass"| MergeDev[""Merge to dev""]
    MergeDev -->|"maintainer PR"| MainBranch[""main branch .github/workflows/pr-policy.yml""]
    MainBranch -->|"pr_policy_job"| ReleaseTrigger[""Release Tag v*""]
    ReleaseTrigger -->|"triggers"| ReleaseWorkflow[".github/workflows/release.yml"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
Sources: [CONTRIBUTING.md:3-16](), [.github/workflows/ci.yml:1-16](), [.github/workflows/pr-policy.yml:1-30](), [.github/workflows/release.yml:1-32]()

---

## Continuous Integration (CI) Pipelines

The CI system uses several specialized GitHub Actions workflows to isolate test environments across languages (Rust, Python, TypeScript) and frameworks (Model Context Protocol).

### Core Rust & Python CI (`ci.yml`)
The main CI pipeline (`.github/workflows/ci.yml`) runs on every push and pull request to `dev` and `main` [.github/workflows/ci.yml:1-8](). It executes five parallel jobs:
1. **`rust`**: Checks out code, configures the stable Rust toolchain via `dtolnay/rust-toolchain`, uses `Swatinem/rust-cache`, and executes `cargo fmt`, `cargo clippy`, `cargo build --all`, and `cargo test --all` [.github/workflows/ci.yml:16-32]().
2. **`bench-python`**: Runs pure-stdlib Python unit tests under `bench/pause-window/`, compiles benchmark agents, and verifies `run.sh` script syntax [.github/workflows/ci.yml:33-52]().
3. **`agent-python`**: Executes `rootfs-init` unit and stream tests (`tests/test_agent_env.py`, `tests/test_agent_stream.py`) verifying guest agent PID 1 protocol logic [.github/workflows/ci.yml:53-69]().
4. **`sdk-python`**: Installs `sdk/python` in editable mode and runs `pytest` [.github/workflows/ci.yml:70-85]().
5. **`mcp-python`**: Tests the Model Context Protocol server (`sdk/mcp`) via a matrix strategy supporting `mcp==1.2.0` and `mcp>=1.2,<2` using `astral-sh/setup-uv` [.github/workflows/ci.yml:86-116]().

### TypeScript SDK CI (`ci-typescript.yml`)
Triggered specifically by changes under `sdk/typescript/` or its workflow definition [.github/workflows/ci-typescript.yml:1-14](). It executes a test matrix across Node.js versions `20` and `22` [.github/workflows/ci-typescript.yml:23-33](). It upgrades to npm 11 to resolve Arborist dependency parsing bugs with Vitest 4, then runs linting, building, and test suites [.github/workflows/ci-typescript.yml:49-53]().

Title: "CI Job Matrix and Execution Flow"
```mermaid
graph TD
    Trigger[""GitHub PR or Push Event""] --> RustJob[""rust job ci.yml""]
    Trigger --> BenchPy[""bench-python job ci.yml""]
    Trigger --> AgentPy[""agent-python job ci.yml""]
    Trigger --> SDKPy[""sdk-python job ci.yml""]
    Trigger --> MCPPy[""mcp-python job matrix ci.yml""]
    Trigger --> TSCI[""test job ci-typescript.yml""]

    RustJob -->|"cargo test --all"| ResultPass[""CI Gate Passed""]
    BenchPy -->|"unittest test_analyze.py"| ResultPass
    AgentPy -->|"test_agent_env.py"| ResultPass
    SDKPy -->|"pytest sdk/python"| ResultPass
    MCPPy -->|"test_stdio.py"| ResultPass
    TSCI -->|"npm test"| ResultPass

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
Sources: [.github/workflows/ci.yml:1-116](), [.github/workflows/ci-typescript.yml:1-53]()

---

## Release & Publishing Automation

Release pipelines handle artifact compilation, container distribution, and PyPI package publishing.

- **Release Workflow (`release.yml`)**: Triggered by git tags matching `v*` [.github/workflows/release.yml:28-32](). It compiles release binaries (`sandstorm`, `sandstormd`), packs them into a `.tar.gz` archive with SHA256 checksums, and creates a GitHub Release via `softprops/action-gh-release` [.github/workflows/release.yml:39-78](). It also builds and pushes the controller container image to `ghcr.io` using Docker Buildx [.github/workflows/release.yml:79-105]().
- **PyPI Publishing (`publish-pypi.yml` & `publish-pypi-mcp.yml`)**: Utilizes PyPI Trusted Publishers (OIDC) via GitHub Actions `id-token: write` permissions [._github/workflows/publish-pypi.yml:28-30](). It verifies that package versions in `pyproject.toml` match release tags before building wheels/sdist and uploading them idempotently (`skip-existing: true`) [.github/workflows/publish-pypi.yml:38-66]().

Title: "Release and Publishing Pipeline Architecture"
```mermaid
graph TD
    TagPush[""Git Tag Push v*""] --> ReleaseYml[""release.yml binaries job""]
    ReleaseYml --> GHRelease[""GitHub Release Creation""]
    GHRelease --> DockerBuild[""ghcr.io/deeplethe/sandstormd Docker Image""]
    GHRelease --> TriggerPyPI[""trigger-publish-pypi job""]
    TriggerPyPI --> PublishPyPI[""publish-pypi.yml OIDC Workflow""]
    PublishPyPI --> PyPI[""PyPI sandstorm-sdk Package""]

    MCPTag[""Git Tag Push mcp-v*""] --> PublishMCP[""publish-pypi-mcp.yml""]
    PublishMCP --> PyPIMCP[""PyPI sandstorm-mcp Package""]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
Sources: [.github/workflows/release.yml:1-132](), [.github/workflows/publish-pypi.yml:1-66](), [.github/workflows/publish-pypi-mcp.yml:1-65]()

---

## Pull Request Policy Enforcement

To prevent bypassing the branch model, `.github/workflows/pr-policy.yml` monitors pull requests targeting `main` using the `pull_request_target` event [._github/workflows/pr-policy.yml:1-11](). 

- **Security Model**: The workflow executes entirely within the context of the protected base branch and never checks out or executes untrusted PR code [.github/workflows/pr-policy.yml:5-7]().
- **Validation**: It checks `github.repository` and `github.event.pull_request.head.ref`, rejecting any PR whose head is not the repository's own `dev` branch with a explicit error log [.github/workflows/pr-policy.yml:20-30]().

Sources: [.github/workflows/pr-policy.yml:1-30]()

---

# Page: Developer Scripts & Experiments

# Developer Scripts & Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [0001-feat-mem-backend-shared-option-for-MAP-SHARED.patch](0001-feat-mem-backend-shared-option-for-MAP-SHARED.patch)
- [DESIGN-v0.4-PHASE3-SPIKE.md](DESIGN-v0.4-PHASE3-SPIKE.md)
- [DESIGN-v0.4-PHASE6.md](DESIGN-v0.4-PHASE6.md)
- [DESIGN-v0.4-USE-CASES.md](DESIGN-v0.4-USE-CASES.md)
- [FIRECRACKER-UPSTREAM-PROPOSAL.md](FIRECRACKER-UPSTREAM-PROPOSAL.md)
- [docs/VENDORED-FIRECRACKER.md](docs/VENDORED-FIRECRACKER.md)
- [experiments/v0.4-kvm-uffd-wp-poc/Cargo.toml](experiments/v0.4-kvm-uffd-wp-poc/Cargo.toml)
- [experiments/v0.4-kvm-uffd-wp-poc/RESULTS.md](experiments/v0.4-kvm-uffd-wp-poc/RESULTS.md)
- [experiments/v0.4-kvm-uffd-wp-poc/src/main.rs](experiments/v0.4-kvm-uffd-wp-poc/src/main.rs)
- [experiments/v0.4-kvm-uffd-wp-poc/src/uffd_raw.rs](experiments/v0.4-kvm-uffd-wp-poc/src/uffd_raw.rs)
- [experiments/v0.4-memfd-share-spike/README.md](experiments/v0.4-memfd-share-spike/README.md)
- [experiments/v0.4-memfd-share-spike/map-private-test.py](experiments/v0.4-memfd-share-spike/map-private-test.py)
- [experiments/v0.4-memfd-share-spike/spike.py](experiments/v0.4-memfd-share-spike/spike.py)
- [scripts/dev/e2e-live-branch.py](scripts/dev/e2e-live-branch.py)
- [scripts/dev/test-shared.sh](scripts/dev/test-shared.sh)
- [scripts/dev/test-wp-uffd-memfd.py](scripts/dev/test-wp-uffd-memfd.py)

</details>



## Purpose and Scope

This page documents the developer scripts harness (`scripts/dev/`) and proof-of-concept experiments (`experiments/`) used to prototype, validate, and test Sandstorm's advanced sandbox primitives. This includes the `scripts/dev/test-shared.sh` validation tool for Firecracker memory mappings, the `scripts/dev/e2e-live-branch.py` end-to-end live branch harness, and the `experiments/` proofs of concept covering userfaultfd write-protection (`UFFD_WP`) under KVM and cross-process `memfd` sharing via `/proc/<pid>/fd/<N>`.

---

## 1. Developer Harness & Script Catalog (`scripts/dev/`)

The `scripts/dev/` directory contains active validation harnesses and smoke tests used during development of the v0.4 live-fork path and Firecracker backend integrations.

### Shared Mapping Test (`test-shared.sh`)

The `test-shared.sh` script validates whether the vendored Firecracker binary correctly respects the `shared: true` configuration option by inspecting `/proc/<fc_pid>/maps` for `rw-s` (MAP_SHARED) versus `rw-p` (MAP_PRIVATE) memory mappings [docs/VENDORED-FIRECRACKER.md:44-51](). It expects an existing snapshot and requires the patched binary path set in `$FC_BIN` [docs/VENDORED-FIRECRACKER.md:44-51]().

### End-to-End Live Branch Harness (`e2e-live-branch.py`)

The `e2e-live-branch.py` script executes an end-to-end smoke test for the v0.4 live-fork chain [scripts/dev/e2e-live-branch.py:1-28](). It performs the following sequence:
1. Stands up an isolated `sandstorm-controller` instance bound to `127.0.0.1:8890` with a temporary `firecracker` wrapper that injects `--no-seccomp` (bypassing Firecracker's vmm-thread seccomp filter restrictions on `userfaultfd`) [scripts/dev/e2e-live-branch.py:10-18]().
2. Issues a `POST /v1/sandboxes` request with `live_fork: true` to spawn a memfd-backed sandbox from a prewarmed snapshot (`coding-agent-fork-prewarm-v1`) [scripts/dev/e2e-live-branch.py:15-18]().
3. Issues a `POST /v1/sandboxes/<id>/branch` request with `{"live": true, "wait": true}` to measure synchronous pause latency (`pause_ms`) [scripts/dev/e2e-live-branch.py:17-19]().
4. Issues an asynchronous branch request (`wait: false`) and polls `GET /v1/snapshots` until the snapshot tag transitions to `status=ready` [scripts/dev/e2e-live-branch.py:19-22]().

### UFFD Memfd Smoke Test (`test-wp-uffd-memfd.py`)

The `test-wp-uffd-memfd.py` script replicates the controller-side initialization sequence for Phase 6.1.5:
1. Creates a `memfd` using `memfd_create()`, resizes it via `ftruncate()`, and populates it from an existing `memory.bin` [scripts/dev/test-wp-uffd-memfd.py:89-106]().
2. Launches Firecracker with `backend_path = /proc/$$/fd/<memfd>` and `shared: true` [scripts/dev/test-wp-uffd-memfd.py:110-132]().
3. Invokes `PUT /uffd/wp`, causing Firecracker to create a `userfaultfd`, register write-protection mode against its memory VMA, and transmit the file descriptor over a UNIX domain socket via `SCM_RIGHTS` [scripts/dev/test-wp-uffd-memfd.py:147-177]().

```mermaid
title "Developer Harness Code Mapping"
graph TD
    A["E2E Live Branch Harness"] -->|runs| B["scripts/dev/e2e-live-branch.py"]
    C["Shared Mapping Validator"] -->|inspects maps| D["scripts/dev/test-shared.sh"]
    E["UFFD Memfd Smoke Test"] -->|exercises fd pass| F["scripts/dev/test-wp-uffd-memfd.py"]
    B -->|controls daemon| G["crates/sandstorm-controller/src/http.rs"]
    D -->|reads mappings| H["/proc/<fc_pid>/maps"]
```
Sources: `docs/VENDORED-FIRECRACKER.md`, `scripts/dev/e2e-live-branch.py`, `scripts/dev/test-wp-uffd-memfd.py`

---

## 2. Firecracker Fork & Upstream Integration

Sandstorm v0.4 requires modifications to Firecracker's snapshot-restore memory mapping path. Upstream Firecracker hardcodes `MAP_PRIVATE` when restoring snapshots via the `File` backend, causing guest writes to copy-on-write into Firecracker's private memory and isolating them from external monitoring tools [FIRECRACKER-UPSTREAM-PROPOSAL.md:17-39](), [docs/VENDORED-FIRECRACKER.md:5-9]().

### The Vendored Fork (`deeplethe/firecracker`)

To decouple Sandstorm development from upstream release cadences, Sandstorm maintains a patched branch (`sandstorm-v0.4-mem-backend-shared-v1.12`) on `deeplethe/firecracker` [DESIGN-v0.4-PHASE3-SPIKE.md:3-4](), [docs/VENDORED-FIRECRACKER.md:12-14](). The fork includes:
- **`cc3632b72`**: Adds an opt-in `shared: bool` field to `MemBackendConfig` and plumbs `MAP_SHARED` into `memory::snapshot_file` [0001-feat-mem-backend-shared-option-for-MAP-SHARED.patch:81-139](), [docs/VENDORED-FIRECRACKER.md:17]().
- **`fe2b39026`**: Opens the memory file with `O_RDWR` when `shared=true` to prevent `mmap(..., MAP_SHARED, ...)` from returning `EACCES` on read-only descriptors [docs/VENDORED-FIRECRACKER.md:19]().
- **`c5dff4bb1`**: Introduces `SnapshotType::VmstateOnly`, allowing Firecracker to write vmstate JSON without writing a `memory.bin` payload [DESIGN-v0.4-PHASE6.md:32-38](), [docs/VENDORED-FIRECRACKER.md:20]().
- **`7d80afade`**: Implements the `PUT /uffd/wp` endpoint to create a userfaultfd inside Firecracker, register write-protection on the guest memory VMA, and transmit the file descriptor via `SCM_RIGHTS` [docs/VENDORED-FIRECRACKER.md:21]().

```mermaid
title "Firecracker Patch Pipeline Code Mapping"
graph TD
    A["API Request Parser"] -->|parses config| B["src/firecracker/src/api_server/request/snapshot.rs"]
    B -->|populates struct| C["src/vmm/src/vmm_config/snapshot.rs::MemBackendConfig"]
    C -->|passes flag| D["src/vmm/src/persist.rs::restore_from_snapshot"]
    D -->|selects mmap flags| E["src/vmm/src/vstate/memory.rs::snapshot_file"]
    E -->|maps memory| F["libc::MAP_SHARED or libc::MAP_PRIVATE"]
```
Sources: `DESIGN-v0.4-PHASE3-SPIKE.md`, `FIRECRACKER-UPSTREAM-PROPOSAL.md`, `docs/VENDORED-FIRECRACKER.md`, `0001-feat-mem-backend-shared-option-for-MAP-SHARED.patch`

---

## 3. UFFD & Memfd Proofs of Concept (`experiments/`)

The `experiments/` directory isolates core kernel mechanisms into self-contained proofs of concept prior to integration into `sandstorm-core`.

### Cross-Process Memfd Sharing Spike (`experiments/v0.4-memfd-share-spike/`)

The `spike.py` script validates whether a `memfd` created in parent process A can be opened by child process B via `/proc/<parent_pid>/fd/<N>`, and whether writes propagate across processes [experiments/v0.4-memfd-share-spike/spike.py:1-77](). 
- **Stage 1**: Same-process re-open via `/proc/self/fd` succeeds [experiments/v0.4-memfd-share-spike/spike.py:33-38]().
- **Stage 2**: Child process opens parent's memfd path (`/proc/<parent_pid>/fd/<N>`) [experiments/v0.4-memfd-share-spike/spike.py:40-48]().
- **Stage 3**: Writes performed through the child's file descriptor are immediately visible in the parent's mmap [experiments/v0.4-memfd-share-spike/spike.py:50-76]().

The `map-private-test.py` script further confirms that if the consumer maps the shared memfd with `MAP_PRIVATE`, copy-on-write breaks the shared visibility path, proving that Firecracker's stock `MAP_PRIVATE` behavior is incompatible with live-fork memory monitoring [experiments/v0.4-memfd-share-spike/map-private-test.py:58-101]().

### KVM Guest Writes with UFFD_WP (`experiments/v0.4-kvm-uffd-wp-poc/`)

The `v0.4-kvm-uffd-wp-poc` proof of concept answers whether write-protection (`UFFDIO_WRITEPROTECT`) armed on a host VMA produces userspace page faults when a guest writes to memory via `KVM_RUN` (exercising EPT/NPT translation rather than host MMU page tables) [experiments/v0.4-kvm-uffd-wp-poc/src/main.rs:1-29]().
- **Implementation**: Sets up a 1 MiB memfd, maps it into KVM as a guest physical memory region, arms `UFFDIO_WRITEPROTECT` over the region using `uffd_raw::writeprotect`, and runs a 16-bit real-mode guest writing to memory [experiments/v0.4-kvm-uffd-wp-poc/src/main.rs:64-141]().
- **Validation**: The background uffd handler thread successfully intercepts the page fault generated by the guest's EPT-mediated write, captures the pre-write snapshot state, and clears write-protection to allow execution to proceed [experiments/v0.4-kvm-uffd-wp-poc/src/main.rs:143-176]().

```mermaid
title "PoC Component Architecture"
graph TD
    A["experiments/v0.4-memfd-share-spike/spike.py"] -->|tests cross-process| B["/proc/<pid>/fd/<N>"]
    C["experiments/v0.4-memfd-share-spike/map-private-test.py"] -->|verifies failure of| D["MAP_PRIVATE CoW isolation"]
    E["experiments/v0.4-kvm-uffd-wp-poc/src/main.rs"] -->|drives KVM & UFFD| F["kvm_ioctls::VcpuExit"]
    F -->|triggers EPT fault| G["experiments/v0.4-kvm-uffd-wp-poc/src/uffd_raw.rs"]
```
Sources: `experiments/v0.4-memfd-share-spike/README.md`, `experiments/v0.4-memfd-share-spike/spike.py`, `experiments/v0.4-memfd-share-spike/map-private-test.py`, `experiments/v0.4-kvm-uffd-wp-poc/src/main.rs`

---

## 4. Phase 6 Live Branch Architecture (`DESIGN-v0.4-PHASE6.md`)

Phase 6 implements the asynchronous `mode="live"` branch path, reducing source VM pause times from ~150 ms to under 10 ms [DESIGN-v0.4-PHASE6.md:1-24]().

### Control Flow and Data Path

1. **Memfd Initialization**: `sandstorm-controller` creates a `memfd`, populates it with the parent snapshot's `memory.bin`, and hands Firecracker the path `/proc/self/fd/<N>` [docs/VENDORED-FIRECRACKER.md:57]().
2. **Vmstate Snapshot**: Firecracker executes a `SnapshotType::VmstateOnly` snapshot, serializing vmstate JSON without performing a synchronous memory dump [DESIGN-v0.4-PHASE6.md:16-17]().
3. **UFFD Registration via SCM_RIGHTS**: Firecracker creates its own `userfaultfd` internally, registers write-protection mode against its memory VMA, and transmits the file descriptor over a UNIX domain socket to `sandstorm-controller` [DESIGN-v0.4-PHASE6.md:66-70]().
4. **Asynchronous Bulk Copy**: While the source VM resumes execution, a background task copies clean pages from the memfd into the destination `memory.bin`, while the userfaultfd handler thread catches concurrent guest writes and flushes them [DESIGN-v0.4-PHASE6.md:19-21]().

Sources: `DESIGN-v0.4-PHASE6.md`, `docs/VENDORED-FIRECRACKER.md`

---

# Page: Glossary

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