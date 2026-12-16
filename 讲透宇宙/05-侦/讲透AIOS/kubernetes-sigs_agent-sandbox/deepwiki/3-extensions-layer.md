<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes-sigs/agent-sandbox · page 3 Extensions Layer · fetched 2026-11-16 -->

# Extensions Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.md](docs/api.md)
- [extensions/api/v1beta1/sandboxclaim_types.go](extensions/api/v1beta1/sandboxclaim_types.go)
- [extensions/api/v1beta1/sandboxtemplate_types.go](extensions/api/v1beta1/sandboxtemplate_types.go)
- [extensions/api/v1beta1/zz_generated.deepcopy.go](extensions/api/v1beta1/zz_generated.deepcopy.go)
- [helm/crds/extensions.agents.x-k8s.io_sandboxclaims.yaml](helm/crds/extensions.agents.x-k8s.io_sandboxclaims.yaml)
- [helm/crds/extensions.agents.x-k8s.io_sandboxtemplates.yaml](helm/crds/extensions.agents.x-k8s.io_sandboxtemplates.yaml)
- [k8s/crds/extensions.agents.x-k8s.io_sandboxclaims.yaml](k8s/crds/extensions.agents.x-k8s.io_sandboxclaims.yaml)
- [k8s/crds/extensions.agents.x-k8s.io_sandboxtemplates.yaml](k8s/crds/extensions.agents.x-k8s.io_sandboxtemplates.yaml)
- [test/e2e/extensions/shutdown_policy_test.go](test/e2e/extensions/shutdown_policy_test.go)
- [test/e2e/parallelism_test.go](test/e2e/parallelism_test.go)
- [test/e2e/warmpool_benchmark_test.go](test/e2e/warmpool_benchmark_test.go)

</details>



The **Extensions Layer** is an optional API group (`extensions.agents.x-k8s.io`) that provides high-level abstractions on top of the core `Sandbox` resource. While the core controller manages the lifecycle of individual sandboxes (Pods, Services, PVCs), the extensions layer introduces templates for reuse, claims for fast allocation, and warm pools for latency reduction.

The extensions layer is enabled via the `--extensions` flag in the `agent-sandbox-controller` [cmd/agent-sandbox-controller/main.go:96-96]().

### Extension Resource Composition

The extensions work together to provide a seamless "warm start" experience for agents. A `SandboxClaim` targets a `SandboxWarmPool` (which in turn references a `SandboxTemplate`) to request a sandbox; the controller then attempts to fulfill this claim by adopting a pre-warmed `Sandbox` from the pool.

**Natural Language to Code Entity Mapping**

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        User["User"] -->|defines| TmplDef["Template Definition"]
        User -->|submits| ClaimReq["Claim Request"]
        User -->|configures| PoolDef["Pool Definition"]
    end

    subgraph "Code_Entity_Space"
        ST_CRD["SandboxTemplate v1beta1"]
        SC_CRD["SandboxClaim v1beta1"]
        SWP_CRD["SandboxWarmPool v1beta1"]
    end

    subgraph "Core_Entity_Space"
        SB_CRD["Sandbox v1beta1"]
    end

    TmplDef --> ST_CRD
    ClaimReq --> SC_CRD
    PoolDef --> SWP_CRD
    SC_CRD --> SWP_Ref["SandboxWarmPoolRef"]
    SWP_Ref --> SWP_CRD
    SWP_CRD --> ST_Ref["SandboxTemplateRef"]
    ST_Ref --> ST_CRD
    SWP_CRD --> SB_CRD
    SC_CRD -->|adopts| SB_CRD
```
Sources: [extensions/api/v1beta1/sandboxclaim_types.go:85-90](), [k8s/crds/extensions.agents.x-k8s.io_sandboxclaims.yaml:8-12]()

---

## 3.1 SandboxTemplate and SandboxTemplateReconciler

The `SandboxTemplate` resource defines a reusable blueprint for sandboxes. It encapsulates the `PodTemplate` (container images, resources, volumes) and optional `NetworkPolicy` configuration [extensions/api/v1beta1/sandboxtemplate_types.go:99-123]().

*   **Network Policy Management**: The reconciler manages `NetworkPolicy` objects based on the template's spec. It supports `Managed` (default) and `Unmanaged` modes for fine-grained control over network isolation [extensions/api/v1beta1/sandboxtemplate_types.go:42-50]().
*   **Secure Default Policy**: The system encourages a "Secure Default" posture, providing baseline egress/ingress rules to block sensitive destinations like Cloud Metadata servers and internal RFC1918 ranges when rules are omitted in `Managed` mode [extensions/api/v1beta1/sandboxtemplate_types.go:103-107]().
*   **Blueprint Composition**: `SandboxTemplateSpec` includes a `SandboxBlueprint` which contains the `PodTemplate` and `VolumeClaimTemplates` shared with the core `Sandbox` type [extensions/api/v1beta1/sandboxtemplate_types.go:97-97]().

For details, see [SandboxTemplate and SandboxTemplateReconciler](#3.1).

Sources: [extensions/api/v1beta1/sandboxtemplate_types.go:27-123](), [k8s/crds/extensions.agents.x-k8s.io_sandboxtemplates.yaml:7-10]()

---

## 3.2 SandboxClaim and SandboxClaimReconciler

The `SandboxClaim` is the primary interface for consumers to request a sandbox. It decouples the request from specific infrastructure by targeting a template or warm pool reference [extensions/api/v1beta1/sandboxclaim_types.go:110-113]().

*   **Adoption vs. Cold Start**: The `SandboxClaimReconciler` attempts to find and "claim" a ready `Sandbox` from a pool. If a warm candidate is not immediately available, the reconciler may wait during a grace period before falling back to a cold start [extensions/api/v1beta1/sandboxclaim_types.go:110-113]().
*   **Lifecycle and Expiry**: Claims support a `ShutdownPolicy` (`Delete`, `DeleteForeground`, or `Retain`) and TTL-based expiration [extensions/api/v1beta1/sandboxclaim_types.go:43-58](). The `ShutdownTime` governs when the claim expires [extensions/api/v1beta1/sandboxclaim_types.go:63-71]().
*   **Status Propagation**: The claim status tracks the assigned `Sandbox` state and conditions, providing a stable reference for clients [extensions/api/v1beta1/sandboxclaim_types.go:142-150]().

For details, see [SandboxClaim and SandboxClaimReconciler](#3.2).

Sources: [extensions/api/v1beta1/sandboxclaim_types.go:41-83](), [k8s/crds/extensions.agents.x-k8s.io_sandboxclaims.yaml:2-18]()

---

## 3.3 SandboxWarmPool and SandboxWarmPoolReconciler

The `SandboxWarmPool` maintains a specified number of "ready" sandboxes in the background to minimize startup latency for incoming claims.

*   **Pool Scaling**: The `SandboxWarmPoolReconciler` ensures the number of available sandboxes matches the `replicas` count.
*   **Expectations Tracking**: To prevent churn, the reconciler uses an expectations tracker to account for in-flight sandbox creations and deletions before they are observed in the informer cache.
*   **Garbage Collection**: The reconciler identifies and deletes "stuck" warm pool sandboxes that fail to reach readiness within a grace period.
*   **Refill Shaping**: Refill behavior can be shaped using replenish delays and refill rates to cap the rate of sandbox creations per second.

For details, see [SandboxWarmPool and SandboxWarmPoolReconciler](#3.3).

Sources: [test/e2e/warmpool_benchmark_test.go:157-167]()

---

### Extension Resource Interaction Flow

The following diagrams illustrate how user requirements and lifecycle states bridge natural language operations to the code entity space.

**Natural Language Lifecycle to Code Mapping**

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        FastAlloc["Fast Allocation Request"] -->|claims| WarmSandbox["Warm Sandbox"]
        ScheduledTerm["Scheduled Termination"] -->|enforces| ForegroundDelete["Foreground Cascade Deletion"]
        PoolMaintenance["Pool Maintenance"] -->|scales| WarmPoolReplica["Warm Pool Replicas"]
    end

    subgraph "Code_Entity_Space"
        SC_Type["SandboxClaimSpec"]
        Lifecycle_Type["Lifecycle"]
        SWP_Type["SandboxWarmPoolSpec"]
    end

    FastAlloc --> SC_Type
    ScheduledTerm --> Lifecycle_Type
    PoolMaintenance --> SWP_Type
```
Sources: [extensions/api/v1beta1/sandboxclaim_types.go:61-83](), [test/e2e/extensions/shutdown_policy_test.go:37-88]()

**Resource Interaction Flow**

```mermaid
graph LR
    subgraph "API_Objects"
        SC["SandboxClaim v1beta1"]
        SWP["SandboxWarmPool v1beta1"]
        ST["SandboxTemplate v1beta1"]
    end

    subgraph "Core_Resources"
        SB["Sandbox v1beta1"]
        Pod["Pod v1"]
    end

    SC -->|references| SWP
    SWP -->|references| ST
    SWP -.->|pre-provisions| SB
    SC -->|adopts| SB
    SB -->|manages| Pod
```
Sources: [extensions/api/v1beta1/sandboxclaim_types.go:110-113]()

---

### Observability and Metrics

The extensions layer integrates with the internal metrics subsystem to track startup latency and pool performance.

*   **Latency Tracking**: The `SandboxClaim` controller records latency from creation to readiness (`ClaimStartupLatency`) and from first observation to readiness (`ClaimControllerStartupLatency`).
*   **Launch Types**: Metrics distinguish between `warm` (adopted from a pool) and `cold` (freshly created) launches to measure the performance benefit of warm pools.
*   **Point-in-Time Monitoring**: The `AgentSandboxesDesc` metric provides a breakdown of sandboxes by namespace, readiness, and ownership.

Sources: []()

---

