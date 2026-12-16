<!-- source: DeepWiki mcp.deepwiki.com · repo deeplethe/sandstorm · page 2 Core Daemon Architecture (sandstorm-core) · fetched 2026-11-16 -->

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

