<!-- source: DeepWiki mcp.deepwiki.com · repo mvschwarz/openrig · page 3 Rig Lifecycle and Orchestration · fetched 2026-11-13 -->

# Rig Lifecycle and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/daemon/src/domain/restore-orchestrator.ts](packages/daemon/src/domain/restore-orchestrator.ts)
- [packages/daemon/src/domain/rig-expansion-service.ts](packages/daemon/src/domain/rig-expansion-service.ts)
- [packages/daemon/src/domain/rig-repository.ts](packages/daemon/src/domain/rig-repository.ts)
- [packages/daemon/src/domain/rigspec-instantiator.ts](packages/daemon/src/domain/rigspec-instantiator.ts)
- [packages/daemon/src/domain/rigspec-preflight.ts](packages/daemon/src/domain/rigspec-preflight.ts)
- [packages/daemon/src/domain/runtime-adapter.ts](packages/daemon/src/domain/runtime-adapter.ts)
- [packages/daemon/src/domain/seat-attention-reconciler.ts](packages/daemon/src/domain/seat-attention-reconciler.ts)
- [packages/daemon/src/domain/startup-orchestrator.ts](packages/daemon/src/domain/startup-orchestrator.ts)
- [packages/daemon/src/domain/types.ts](packages/daemon/src/domain/types.ts)
- [packages/daemon/src/server.ts](packages/daemon/src/server.ts)
- [packages/daemon/src/startup.ts](packages/daemon/src/startup.ts)
- [packages/daemon/test/helpers/test-app.ts](packages/daemon/test/helpers/test-app.ts)
- [packages/daemon/test/permission-policy-discovery.test.ts](packages/daemon/test/permission-policy-discovery.test.ts)
- [packages/daemon/test/pod-rigspec-instantiator.test.ts](packages/daemon/test/pod-rigspec-instantiator.test.ts)
- [packages/daemon/test/reconcile-warning-order.test.ts](packages/daemon/test/reconcile-warning-order.test.ts)
- [packages/daemon/test/restore-orchestrator.test.ts](packages/daemon/test/restore-orchestrator.test.ts)
- [packages/daemon/test/rig-expansion-route.test.ts](packages/daemon/test/rig-expansion-route.test.ts)
- [packages/daemon/test/rig-repository.test.ts](packages/daemon/test/rig-repository.test.ts)
- [packages/daemon/test/seat-attention-reconciler.test.ts](packages/daemon/test/seat-attention-reconciler.test.ts)
- [packages/daemon/test/startup-orchestrator.test.ts](packages/daemon/test/startup-orchestrator.test.ts)

</details>



## Purpose and Scope

This parent page outlines how OpenRig specifies, instantiates, launches, snapshots, and restores coding topologies consisting of rigs, pods, and seats. The control plane manages agent lifecycles transactionally from declarative YAML configurations handled by `RigSpecCodec` [packages/daemon/src/domain/rigspec-instantiator.ts:16-17]() through persistence, container/terminal startup, runtime harness provisioning via `StartupOrchestrator` [packages/daemon/src/domain/startup-orchestrator.ts:121-136](), and state recovery managed by `RestoreOrchestrator` [packages/daemon/src/domain/restore-orchestrator.ts:151-156]().

For detailed technical references, refer to the child pages:
- [RigSpec and AgentSpec Schemas](#3.1) — YAML spec schema, codec, exporter, spec library, preflight validation, permission policies.
- [Instantiation, Bootstrap and Expansion](#3.2) — `PodRigInstantiator`, preflight, `BootstrapOrchestrator`, `RigExpansionService`, session naming, profile/agent manifest resolution.
- [Startup and Seat Lifecycle](#3.3) — `StartupOrchestrator`, `SeatLifecycleService` verbs, node launcher, handover/successor sessions, node inventory projections.
- [Snapshots, Restore and Crash Cart](#3.4) — `SnapshotCapture`, restore plan preview, `RestoreOrchestrator`, restore-check service, restore packets, crash cart recovery flow.
- [Bundles and Package Distribution](#3.5) — `RigBundle` assembly, integrity hashing, archive format, conflict detection, import/export and package install flows.

Diagram: Lifecycle Orchestration Flow (Natural Language to Code Entities)
```mermaid
graph TD
  Spec["YAML Spec Source"] -->|Parse & Validate| Codec["RigSpecCodec & RigSpecSchema"]
  Codec -->|Pipeline Orchestration| Boot["BootstrapOrchestrator"]
  Boot -->|Materialize Topology| Inst["PodRigInstantiator"]
  Inst -->|Provision Seats| Launch["StartupOrchestrator"]
  Launch -->|Capture State| Snap["SnapshotCapture"]
  Snap -->|Rehydrate Flow| Rest["RestoreOrchestrator"]
```
*Figure 1: High-level lifecycle orchestration flow bridging domain operations to core code components.*

Sources:
- [packages/daemon/src/domain/rigspec-instantiator.ts:33-160]()
- [packages/daemon/src/domain/bootstrap-orchestrator.ts:90-128]()
- [packages/daemon/src/domain/rigspec-codec.ts:1-15]()
- [packages/daemon/src/domain/restore-orchestrator.ts:151-170]()

---

## 3.1 RigSpec and AgentSpec Schemas

Rigs are defined via declarative schema specifications (`RigSpec` and `AgentSpec`) parsed through strict YAML codecs. Preflight validation executed by `RigSpecPreflight` [packages/daemon/src/domain/rigspec-preflight.ts:26-130]() ensures binary dependencies, workspace directories, permission policies, and runtime environments exist before any database mutations occur.

For full details on YAML validation rules, codecs, exporters, spec libraries, and permission policy attachments, see [RigSpec and AgentSpec Schemas](#3.1).

Sources:
- [packages/daemon/src/domain/rigspec-preflight.ts:23-125]()
- [packages/daemon/src/domain/rigspec-instantiator.ts:68-90]()

---

## 3.2 Instantiation, Bootstrap and Expansion

Instantiation materializes validated specifications into atomic database records across rigs, pods, and nodes. The `BootstrapOrchestrator` governs external dependency installations, package mapping, and runtime verification, while `RigExpansionService` dynamically grows active rig topologies at runtime [packages/daemon/src/domain/rigspec-instantiator.ts:104-145]().

Diagram: Instantiation and Expansion Code Architecture
```mermaid
graph TD
  UpCmd["upCommand / POST /api/up"] -->|Route Dispatch| UpRoute["upRoutes"]
  UpRoute -->|Invoke Bootstrap| Boot["BootstrapOrchestrator"]
  Boot -->|Materialize Pods| Inst["PodRigInstantiator"]
  Inst -->|Expand Live Rig| Expand["RigExpansionService"]
  Expand -->|Launch Nodes| Launcher["NodeLauncher"]
  Launcher -->|Register Session| SessReg["SessionRegistry"]
```
*Figure 2: Instantiation and expansion architecture mapping CLI/API requests to database and process registries.*

For details on `PodRigInstantiator`, preflight checks, `BootstrapOrchestrator`, `RigExpansionService`, session naming conventions, and manifest resolution, see [Instantiation, Bootstrap and Expansion](#3.2).

Sources:
- [packages/daemon/src/domain/rigspec-instantiator.ts:33-160]()
- [packages/daemon/src/domain/bootstrap-orchestrator.ts:90-160]()
- [packages/daemon/src/domain/rig-expansion-service.ts:23-127]()

---

## 3.3 Startup and Seat Lifecycle

Once topologies are materialized, `StartupOrchestrator` [packages/daemon/src/domain/startup-orchestrator.ts:121-136]() and session management services handle runtime harness startup, pre-launch file delivery, challenge-response verification, and readiness polling. Concurrently, seat lifecycle handlers track occupant tenures and generation stamps.

For details on startup sequences, seat lifecycles, node launchers, and handover mechanisms, see [Startup and Seat Lifecycle](#3.3).

Sources:
- [packages/daemon/src/domain/rigspec-instantiator.ts:144-161]()
- [packages/daemon/src/domain/startup-orchestrator.ts:1-136]()
- [packages/daemon/test/pod-rigspec-instantiator.test.ts:80-143]()

---

## 3.4 Snapshots, Restore and Crash Cart

State management centers around point-in-time snapshot capture and restorative rehydration. `SnapshotCapture` persists snapshot payloads into SQLite, while `RestoreOrchestrator` and restore check services coordinate rehydrate eligibility, plan previews, process lineage validation, and crash cart recovery.

For details on `SnapshotCapture`, restore plans, `RestoreOrchestrator`, and crash cart recovery flows, see [Snapshots, Restore and Crash Cart](#3.4).

Sources:
- [packages/daemon/src/domain/snapshot-capture.ts:1-50]()
- [packages/daemon/src/domain/restore-orchestrator.ts:151-200]()

---

## 3.5 Bundles and Package Distribution

To facilitate distribution across environments, rigs can be packaged into archive bundles (`RigBundle`). This subsystem handles bundle assembly, integrity hashing, archive structure validation, conflict detection, and import/export workflows.

For details on `RigBundle` assembly, archive formats, integrity hashing, and import/export flows, see [Bundles and Package Distribution](#3.5).

Sources:
- [packages/daemon/src/domain/bootstrap-orchestrator.ts:135-155]()
- [packages/daemon/src/domain/bundle-content-routing.ts:1-30]()

---

