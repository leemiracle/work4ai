<!-- source: DeepWiki mcp.deepwiki.com · repo yc-software/qm · page 7 Sandbox & Agent Computer · fetched 2026-11-19 -->

# Sandbox & Agent Computer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sandbox-preservation.md](docs/sandbox-preservation.md)
- [src/sandbox/e2b-sandbox.ts](src/sandbox/e2b-sandbox.ts)
- [src/sandbox/modal-sandbox.ts](src/sandbox/modal-sandbox.ts)
- [src/sandbox/sandbox.ts](src/sandbox/sandbox.ts)
- [test/e2b-sandbox.test.ts](test/e2b-sandbox.test.ts)
- [test/modal-sandbox.test.ts](test/modal-sandbox.test.ts)

</details>



This page provides an overview of the per-scope isolated execution environment (the "agent computer") and the pluggable backend model used by QM. Sandboxes maintain state across turns, enabling installed tools, cloned repositories, and running processes to persist within a scope's lifecycle [src/sandbox/sandbox.ts:1-13]().

Sources: [src/sandbox/sandbox.ts:1-13]()

---

### Core-to-Sandbox Architecture & Abstraction

The headless core interacts with execution environments through the `Sandbox` interface defined in `src/sandbox/sandbox.ts`. Each sandbox instance exposes methods for provisioning, command execution, file system operations, and process session management.

```mermaid
graph TD
  subgraph "Core Runtime Space"
    ORCH["Agent Orchestrator"]
    SB_DEF["Sandbox Interface\n[src/sandbox/sandbox.ts:177-205]()"]
  end

  subgraph "Pluggable Backends"
    MODAL["Modal Sandbox\n[src/sandbox/modal-sandbox.ts:95]()"]
    E2B["E2B Sandbox\n[src/sandbox/e2b-sandbox.ts:83]()"]
    DOCKER["Local Docker / Containers"]
  end

  ORCH -->|"Calls provision/run"| SB_DEF
  SB_DEF -->|"Implemented by"| MODAL
  SB_DEF -->|"Implemented by"| E2B
  SB_DEF -->|"Implemented by"| DOCKER
```
**Sources:** [src/sandbox/sandbox.ts:177-205](), [src/sandbox/modal-sandbox.ts:95](), [src/sandbox/e2b-sandbox.ts:83]()

---

### 7.1 Sandbox Backends

QM supports a pluggable backend model via the `Sandbox` interface (`[src/sandbox/sandbox.ts:177-205]()`). Concrete backends include local Docker, AWS Firecracker MicroVM, Sprites, Smolmachines, E2B (`[src/sandbox/e2b-sandbox.ts:83]()`), Modal (`[src/sandbox/modal-sandbox.ts:95]()`), Porter, and Agent37. Backends handle connection leasing, warm start vs. cold start detection, and command dispatch.

For details on individual backend implementations, client wrappers, routing, and process sessions, see **[Sandbox Backends](#7.1)**.

Sources: [src/sandbox/sandbox.ts:177-205](), [src/sandbox/e2b-sandbox.ts:83](), [src/sandbox/modal-sandbox.ts:95]()

---

### 7.2 Sandbox Migration, Snapshots & RO Layers

To maintain persistent working state across container restarts and provider limits, sandboxes utilize home directory snapshots (`[docs/sandbox-preservation.md:1-15]()`), read-only layer composition (`materializeRoLayers`), and build scripts. Snapshot mechanics support both portable tar archives and provider-native checkpoints (e.g., Modal native snapshots and E2B pause-on-timeout).

```mermaid
graph TD
  subgraph "Snapshot & Recovery Space"
    PREV["Preservation Logic\n[docs/sandbox-preservation.md:1-15]()"]
    SNAP_OPS["homeSnapshotOps\n[src/sandbox/modal-sandbox.ts:122]()"]
    STORE["DurableMap Store\n[src/sandbox/modal-sandbox.ts:109]()"]
  end

  PREV -->|"Triggers checkpoint"| SNAP_OPS
  SNAP_OPS -->|"Persists metadata"| STORE
```
**Sources:** [docs/sandbox-preservation.md:1-15](), [src/sandbox/modal-sandbox.ts:109-134]()

For details on image migration, read-only layer composition, and environment variable injection, see **[Sandbox Migration, Snapshots & RO Layers](#7.2)**.

Sources: [docs/sandbox-preservation.md:1-15](), [src/sandbox/modal-sandbox.ts:109-134]()

---

### 7.3 Porter Backend (Kubernetes Sandboxes & Apps)

The Porter integration provides Kubernetes-backed sandboxes and applications via `porter-sandbox`, `porter-client`, and `porter-deploy-provider`. It enforces egress proxy policies and provisions container workloads using custom `porter/apps` manifests.

For configuration guides, manifest schemas, and egress policies, see **[Porter Backend (Kubernetes Sandboxes & Apps)](#7.3)**.

Sources: [src/sandbox/sandbox.ts:34-40]()

---

### 7.4 Background Processes & Monitors

Sandboxes support long-running processes via process session primitives (`startProcess`, `readProcess`, `writeStdin`, `signalProcess`). The background execution broker and process registry track active jobs across turns and manage automated cleanup via the process reaper and monitor poller.

For details on process session lifecycles, monitors, and the background exec broker, see **[Background Processes & Monitors](#7.4)**.

Sources: [src/sandbox/sandbox.ts:192-202]()

---

