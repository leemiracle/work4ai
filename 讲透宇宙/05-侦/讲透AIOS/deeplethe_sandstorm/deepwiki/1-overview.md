<!-- source: DeepWiki mcp.deepwiki.com · repo deeplethe/sandstorm · page 1 Overview · fetched 2026-11-16 -->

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

