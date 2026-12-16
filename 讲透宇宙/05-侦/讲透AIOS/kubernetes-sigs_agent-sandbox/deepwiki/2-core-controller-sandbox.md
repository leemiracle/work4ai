<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes-sigs/agent-sandbox · page 2 Core Controller: Sandbox · fetched 2026-11-16 -->

# Core Controller: Sandbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/v1beta1/sandbox_types.go](api/v1beta1/sandbox_types.go)
- [controllers/sandbox_controller.go](controllers/sandbox_controller.go)
- [controllers/sandbox_controller_test.go](controllers/sandbox_controller_test.go)
- [extensions/controllers/sandboxclaim_controller.go](extensions/controllers/sandboxclaim_controller.go)
- [extensions/controllers/sandboxclaim_controller_test.go](extensions/controllers/sandboxclaim_controller_test.go)
- [helm/crds/agents.x-k8s.io_sandboxes.yaml](helm/crds/agents.x-k8s.io_sandboxes.yaml)
- [internal/metrics/metrics.go](internal/metrics/metrics.go)
- [internal/metrics/metrics_test.go](internal/metrics/metrics_test.go)
- [internal/metrics/sandbox_collector.go](internal/metrics/sandbox_collector.go)
- [internal/metrics/sandbox_collector_test.go](internal/metrics/sandbox_collector_test.go)
- [internal/metrics/tracing.go](internal/metrics/tracing.go)
- [k8s/crds/agents.x-k8s.io_sandboxes.yaml](k8s/crds/agents.x-k8s.io_sandboxes.yaml)
- [test/e2e/basic_test.go](test/e2e/basic_test.go)
- [test/e2e/mode_test.go](test/e2e/mode_test.go)
- [test/e2e/volumeclaimtemplate_test.go](test/e2e/volumeclaimtemplate_test.go)

</details>





The **Sandbox Controller** is the foundational component of the `agent-sandbox` project, managing the lifecycle of the `Sandbox` Custom Resource Definition (`agents.x-k8s.io/v1beta1`). It orchestrates Kubernetes primitives—Pods, Services, and PersistentVolumeClaims—to provide a unified execution environment for AI agent workloads.

### System Overview and Architecture

The core controller implements a reconciliation loop via `SandboxReconciler`, coordinating resource ownership, field caching, and condition evaluation. To ensure efficiency under high loads, it uses `PodCacheTransform` to strip unnecessary fields from informer caches, retaining only placement data like `spec.nodeName` [controllers/sandbox_controller.go:78-109]().

**Sandbox Resource Mapping**
```mermaid
graph TD
    subgraph "CustomResourceSpace [agents.x-k8s.io/v1beta1]"
        SB["Sandbox (api/v1beta1.Sandbox)"]
    end

    subgraph "KubernetesEntitySpace [core/v1]"
        P["Pod (corev1.Pod)"]
        S["Service (corev1.Service)"]
        PVC["PersistentVolumeClaim (corev1.PersistentVolumeClaim)"]
    end

    SB -->|"reconcilePod"| P
    SB -->|"reconcileService"| S
    SB -->|"reconcilePVCs"| PVC

    style SB stroke-width:4px
```
Sources: [controllers/sandbox_controller.go:78-109](), [k8s/crds/agents.x-k8s.io_sandboxes.yaml:7-17]()

### 2.1. Sandbox API Types

The `Sandbox` CRD defines the user-facing configuration and observed state for isolated workloads. Core structures include `SandboxSpec`, `SandboxStatus`, `SandboxBlueprint`, `OperatingMode` (`Running` or `Suspended`), `Lifecycle`, and `ShutdownPolicy`. The CRD also defines `additionalPrinterColumns` for quick status overview in `kubectl get sandbox` output [k8s/crds/agents.x-k8s.io_sandboxes.yaml:19-28]().

For complete reference on the schema, deepcopy methods, and YAML manifests, see [Sandbox API Types](#2.1).

Sources: [api/v1beta1/sandbox_types.go:27-115](), [k8s/crds/agents.x-k8s.io_sandboxes.yaml:1-157]()

### 2.2. SandboxReconciler: Reconciliation Pipeline

The reconciliation pipeline drives `Sandbox` objects toward their desired state. It handles PersistentVolumeClaim provisioning, pod creation or warm pool adoption, Service mapping, `NameHash` generation (`agents.x-k8s.io/sandbox-name-hash`) [controllers/sandbox_controller.go:52-57](), write-behind patching, and status aggregation. The controller also includes logic for handling cache lag during sandbox creation [extensions/controllers/sandboxclaim_controller.go:106-165]().

**Reconciliation Flow**
```mermaid
sequenceDiagram
    participant K as "KubernetesAPIServer"
    participant R as "SandboxReconciler"
    participant M as "InstrumenterTracer"

    K->>R: "Reconcile(Request)"
    R->>M: "StartSpan(ctx, sandbox, 'ReconcileSandbox')"
    Note over R: "checkSandboxExpiry(sandbox, now)"
    alt "Not Expired"
        Note over R: "reconcilePVCs(ctx, sandbox)"
        Note over R: "reconcilePod(ctx, sandbox, nameHash)"
        Note over R: "reconcileService(ctx, sandbox, nameHash)"
        R->>R: "computeConditions(sandbox, err, svc, pod)"
    else "Expired"
        Note over R: "handleSandboxExpiry(ctx, sandbox)"
    end
    R->>K: "Patch(ctx, sandbox, ...)"
```
Sources: [controllers/sandbox_controller.go:51-76](), [api/v1beta1/sandbox_types.go:45-115]()

For deep-dive technical documentation on the reconciliation loop, caching, and raw patching, see [SandboxReconciler: Reconciliation Pipeline](#2.2).

### 2.3. Observability: Metrics and Tracing

The controller exposes built-in telemetry via Prometheus metrics and OpenTelemetry tracing. Key metrics such as `ClaimStartupLatency`, `ClaimControllerStartupLatency`, and `SandboxCreationLatency` measure operational performance across cold and warm launch paths [internal/metrics/metrics.go:65-126](). The `SandboxCollector` dynamically fetches sandbox counts and aggregates them by various labels like `namespace`, `launch_type`, and `sandbox_template` [internal/metrics/sandbox_collector.go:98-169]().

For details on the internal metrics subsystem, `sandbox_collector`, tracing instrumentation, and Helm monitoring integration, see [Observability: Metrics and Tracing](#2.3).

Sources: [internal/metrics/metrics.go:65-126](), [internal/metrics/metrics_test.go:33-105](), [internal/metrics/sandbox_collector.go:98-169](), [internal/metrics/sandbox_collector_test.go:48-210]()

---

