<!-- source: DeepWiki mcp.deepwiki.com · repo opensandbox-group/OpenSandbox · page 3 Kubernetes Controller & CRDs · fetched 2026-11-16 -->

# Kubernetes Controller & CRDs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/egress/go.mod](components/egress/go.mod)
- [components/egress/go.sum](components/egress/go.sum)
- [components/execd/go.mod](components/execd/go.mod)
- [components/execd/go.sum](components/execd/go.sum)
- [components/ingress/go.mod](components/ingress/go.mod)
- [components/ingress/go.sum](components/ingress/go.sum)
- [components/internal/go.mod](components/internal/go.mod)
- [components/internal/go.sum](components/internal/go.sum)
- [components/nodeagent/go.mod](components/nodeagent/go.mod)
- [components/nodeagent/go.sum](components/nodeagent/go.sum)
- [kubernetes/DEVELOPMENT.md](kubernetes/DEVELOPMENT.md)
- [kubernetes/Dockerfile](kubernetes/Dockerfile)
- [kubernetes/Makefile](kubernetes/Makefile)
- [kubernetes/README.md](kubernetes/README.md)
- [kubernetes/cmd/controller/main.go](kubernetes/cmd/controller/main.go)
- [kubernetes/config/manager/manager.yaml](kubernetes/config/manager/manager.yaml)
- [kubernetes/docs/E2E-TROUBLESHOOTING.md](kubernetes/docs/E2E-TROUBLESHOOTING.md)
- [kubernetes/docs/logging.md](kubernetes/docs/logging.md)
- [kubernetes/docs/telemetry.md](kubernetes/docs/telemetry.md)
- [kubernetes/go.mod](kubernetes/go.mod)
- [kubernetes/go.sum](kubernetes/go.sum)
- [kubernetes/internal/controller/metrics.go](kubernetes/internal/controller/metrics.go)
- [kubernetes/internal/controller/metrics_test.go](kubernetes/internal/controller/metrics_test.go)
- [kubernetes/internal/controller/sandboxsnapshot_controller.go](kubernetes/internal/controller/sandboxsnapshot_controller.go)
- [kubernetes/internal/controller/sandboxsnapshot_controller_test.go](kubernetes/internal/controller/sandboxsnapshot_controller_test.go)
- [kubernetes/internal/controller/sandboxsnapshot_lifecycle.go](kubernetes/internal/controller/sandboxsnapshot_lifecycle.go)
- [kubernetes/internal/telemetry/telemetry.go](kubernetes/internal/telemetry/telemetry.go)
- [kubernetes/internal/telemetry/telemetry_test.go](kubernetes/internal/telemetry/telemetry_test.go)
- [kubernetes/test/e2e/e2e_suite_test.go](kubernetes/test/e2e/e2e_suite_test.go)
- [kubernetes/test/e2e/e2e_test.go](kubernetes/test/e2e/e2e_test.go)
- [kubernetes/test/e2e/testdata/registry-deployment.yaml](kubernetes/test/e2e/testdata/registry-deployment.yaml)
- [kubernetes/test/utils/cluster_mode.go](kubernetes/test/utils/cluster_mode.go)
- [kubernetes/test/utils/utils.go](kubernetes/test/utils/utils.go)
- [manifests/charts/controller/README.md](manifests/charts/controller/README.md)
- [manifests/charts/controller/templates/deployment.yaml](manifests/charts/controller/templates/deployment.yaml)
- [manifests/charts/controller/values.yaml](manifests/charts/controller/values.yaml)

</details>



The **OpenSandbox Kubernetes Controller** is a Kubernetes operator that automates sandbox lifecycle management, resource pooling, batch sandbox delivery, and optional task orchestration within Kubernetes clusters [kubernetes/Makefile:1-18](). It simplifies sandbox provisioning and management by defining and reconciling three primary Custom Resource Definitions (CRDs): `BatchSandbox`, `Pool`, and `SandboxSnapshot` [kubernetes/cmd/controller/main.go:140-144]().

This controller supports optimized batch sandbox delivery, advanced pause/resume capabilities via root filesystem snapshotting as OCI images or QEMU VMState checkpoints, and integrated task scheduling within sandboxes. It is deployed as a Kubernetes Deployment and can be configured and managed via Helm charts [kubernetes/Makefile:3-18]().

For detailed technical dives, see the child pages:
- [BatchSandbox Controller](#3.1) — Deep dive into BatchSandbox controller: reconciliation, status management, pause/resume, task scheduling strategies, test suite.
- [Pool Controller & Allocator](#3.2) — How the Pool CRD and pool_controller maintain pre-warmed pods: allocator, allocation store, pool strategies, scheduler, capacity metrics, perf tooling.
- [Task Executor](#3.3) — The task-executor component used in Pool templates: process management, task manager, file store, handler server, orchestration for batch/RL workloads.
- [Helm Charts & Deployment](#3.4) — Deploying controller and server via Helm: charts, values.yaml reference, RBAC, CRD installation, ingress-gateway template, umbrella and node-agent charts.
- [Image Committer & Snapshot CRDs](#3.5) — The image-committer binary and SandboxSnapshot CRD controller: containerd image commit, registry push, QEMU VMState checkpoint helper, vmstate-loader.

Sources: [kubernetes/Makefile:1-18](), [kubernetes/cmd/controller/main.go:140-144]()

---

### Core Architecture & CRDs

The controller manager runs as a Kubernetes Deployment (`controller-manager`) and reconciles the desired state of these custom resources [kubernetes/Makefile:1-18]().

| Custom Resource      | Purpose                                           | Key Responsibilities                                                                                      |
|----------------------|-------------------------------------------------|-----------------------------------------------------------------------------------------------------------|
| **`BatchSandbox`**   | Defines one or more identical sandboxes.         | Manages replica count, automatic expiration (TTL), task orchestration, and pause/resume lifecycle states. |
| **`Pool`**           | Maintains pre-warmed sandbox pods for fast allocation. | Manages pool size buffers (min/max), rapid sandbox allocation, and capacity limits [kubernetes/Makefile:11-14](). |
| **`SandboxSnapshot`**| Internal CRD to represent paused sandbox state as OCI images or QEMU VMState. | Tracks snapshot commit jobs, image URIs per container, and ready/failed conditions for pause/resume support [kubernetes/internal/controller/sandboxsnapshot_controller_test.go:65-111](). |

These CRDs implement a robust orchestration layer that enables high-throughput sandbox creation and lifecycle management while integrating persistence and resource optimization techniques [kubernetes/Makefile:1-18]().

Sources: [kubernetes/Makefile:11-14](), [kubernetes/cmd/controller/main.go:140-144](), [kubernetes/internal/controller/sandboxsnapshot_controller_test.go:65-111]()

---

### System Relationship Diagram

This diagram maps natural sandbox lifecycle concepts to Kubernetes controller components and code entities:

**System Relationship: Natural Language Space to Code Entity Space**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserRequest["SandboxRequest"]
        Lifecycle["PauseAndResumeLifecycle"]
        Provisioning["FastSandboxProvisioning"]
    end

    subgraph "CodeEntitySpace_Kubernetes_Controller"
        BatchSB["BatchSandboxCRD\nsandboxv1alpha1.BatchSandbox"]
        PoolCRD["PoolCRD\nsandboxv1alpha1.Pool"]
        SnapCRD["SandboxSnapshotCRD\nsandboxv1alpha1.SandboxSnapshot"]
        
        Manager["ControllerManagerMain\nkubernetes/cmd/controller/main.go"]
        CommitJob["SnapshotLifecycle\nkubernetes/internal/controller/sandboxsnapshot_lifecycle.go"]
        
        TaskExec["TaskExecutorImage\nkubernetes/Makefile:13-14"]
    end

    UserRequest --> BatchSB
    BatchSB --> Manager
    Manager -- "Allocates from Pool" --> PoolCRD
    Lifecycle -- "Triggers Snapshot" --> SnapCRD
    SnapCRD -- "Starts" --> CommitJob
    Provisioning -- "Managed by" --> PoolCRD
    Manager -- "Injects tasks to" --> TaskExec
```

Sources: [kubernetes/Makefile:13-14](), [kubernetes/cmd/controller/main.go:1-60](), [kubernetes/internal/controller/sandboxsnapshot_lifecycle.go:44-66]()

---

### Controller & Snapshot Components

#### BatchSandbox Controller

The `BatchSandbox` controller is the central orchestrator for managing groups of identical sandbox instances. It supports creation via resource pools for low-latency delivery or direct creation in Kubernetes. It handles replica scaling, lifecycle state transitions including pause/resume, and TTL-based cleanup. For details, see [BatchSandbox Controller](#3.1).

Sources: [kubernetes/cmd/controller/main.go:62-67]()

#### Pool Controller & Allocator

The `Pool` controller maintains a configurable number of pre-warmed sandbox pods ready for quick allocation. It balances availability and resource usage by maintaining size buffers and implements capacity limits. For details, see [Pool Controller & Allocator](#3.2).

Sources: [kubernetes/Makefile:11-14]()

#### Task Executor

The `task-executor` component is a dedicated service managed by the controller infrastructure. It orchestrates the primary sandbox process for batch and Reinforcement Learning (RL) workloads, handling process management and file synchronization. For details, see [Task Executor](#3.3).

Sources: [kubernetes/Makefile:13-14]()

#### Image Committer & Snapshot CRDs

The `image-committer` binary and `SandboxSnapshot` controller manage containerd image commits, registry pushes, and advanced QEMU VMState checkpoints/loaders. For details, see [Image Committer & Snapshot CRDs](#3.5).

Sources: [kubernetes/internal/controller/sandboxsnapshot_lifecycle.go:44-66]()

---

### Pause and Resume (Rootfs Snapshot & QEMU VMState)

OpenSandbox supports pausing a sandbox by committing its container root filesystem as an OCI image or capturing QEMU migration streams, releasing runtime resources, and later resuming from that snapshot. This ensures efficient resource usage and faster sandbox lifecycle management.

**Sequence: Sandbox Pause and Resume Workflow**
```mermaid
sequenceDiagram
    participant S as OpensandboxServer
    participant C as ControllerManager
    participant J as SandboxSnapshotReconciler
    participant R as OCIRegistry

    S->>C: "BatchSandboxPatchPause"
    C->>J: "handlePendingCreateCommitJob"
    J->>R: "PushSnapshotOrVMState"
    R-->>J: "JobCompletesSuccessfully"
    J->>C: "TransitionBatchSandboxPaused"
    C->>C: "ReleasePodResources"
```

Sources: [kubernetes/Makefile:15-18](), [kubernetes/internal/controller/sandboxsnapshot_lifecycle.go:44-142]()

Key points:
- Persistence is achieved via rootfs snapshots or QEMU VMState images stored in an OCI registry [kubernetes/Makefile:17-18]().
- The `image-committer` binary performs the commit, push, and checkpoint routines for snapshots [kubernetes/Makefile:15-16]().
- Resuming the sandbox involves restarting the pod from the snapshot image with appropriate image pull secrets injected [kubernetes/internal/controller/sandboxsnapshot_lifecycle.go:44-142]().

For full implementation details and operational workflows, see [Helm Charts & Deployment](#3.4) and [Image Committer & Snapshot CRDs](#3.5).

Sources: [kubernetes/Makefile:15-18](), [kubernetes/internal/controller/sandboxsnapshot_lifecycle.go:44-142]()

---

### Deployment & Configuration

The controller is deployed as a Kubernetes Deployment named `opensandbox-controller-manager`. Its configuration and lifecycle are managed via Helm charts located under `manifests/charts/controller`. Key configurable parameters include container images, resource limits, concurrency settings, and snapshot registry secrets [kubernetes/Makefile:8-18]().

#### Key Controller Parameters and Flags

| Parameter / Flag              | Description                                                    | Default / Source                              |
|------------------------------|----------------------------------------------------------------|-----------------------------------------------|
| `controller.image.repository`| The container image repository for the controller             | `sandbox-registry.cn-zhangjiakou.cr.aliyuncs.com/opensandbox/controller` [kubernetes/Makefile:8]() |
| `controller.image.tag`        | Controller image tag                                           | Chart appVersion or overridden tag            |
| `controller.replicaCount`     | Number of controller replicas                                  | 1                                             |
| `controller.kubeClient.qps`  | Kubernetes client rate limiter QPS                             | 100                                           |
| `controller.kubeClient.burst`| Kubernetes client burst limit                                  | 200                                           |
| `controller.leaderElection.enabled`| Enable leader election for HA                                | true                                          |
| `--snapshot-registry`         | OCI registry prefix for snapshot images                       | `docker-registry.default.svc.cluster.local:5000` [kubernetes/Makefile:18]() |
| `--image-committer-image`     | Image used by the commit Job during snapshotting              | `image-committer:dev` [kubernetes/Makefile:15]() |

The Helm chart installation sequence requires first installing the `base` chart for CRDs and RBAC, then the controller chart for deployment. CRDs are managed independently by the base chart to allow flexibility and safer upgrades.

Basic install example:

```bash
helm install base manifests/charts/base
helm install opensandbox-controller manifests/charts/controller \
  --set controller.image.repository=<your-registry>/opensandbox-controller \
  --set controller.image.tag=v0.1.0 \
  --namespace opensandbox-system \
  --create-namespace
```

The controller exposes health and readiness probes on port 8081, metrics (optional), and supports customization of pod security contexts, tolerations, and affinity via Helm values.

Sources: [kubernetes/Makefile:8-18]()

---

### Summary

OpenSandbox's Kubernetes controller ecosystem coordinates high-performance sandbox lifecycle management through three main CRDs — `BatchSandbox`, `Pool`, and `SandboxSnapshot` — with multiple specialized controller components. The system supports batch sandbox delivery, prewarmed pooled sandbox allocation, pause/resume via filesystem and VM snapshots, and integrated task execution inside sandboxes. The entire stack is deployed and managed declaratively with Helm charts and custom resource manifests, enabling scalable and efficient sandbox orchestration in Kubernetes.

For full technical details and code-level understanding, consult the corresponding child pages:
- [BatchSandbox Controller](#3.1)
- [Pool Controller & Allocator](#3.2)
- [Task Executor](#3.3)
- [Helm Charts & Deployment](#3.4)
- [Image Committer & Snapshot CRDs](#3.5)

Sources: [kubernetes/Makefile:1-18]()

---

# End of Page 3: Kubernetes Controller & CRDs

---

