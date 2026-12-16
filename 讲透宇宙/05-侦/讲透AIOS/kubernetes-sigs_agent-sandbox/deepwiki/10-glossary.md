<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes-sigs/agent-sandbox · page 10 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/dev-rules/SKILL.md](.agents/skills/dev-rules/SKILL.md)
- [.agents/skills/k8s-api-conventions/SKILL.md](.agents/skills/k8s-api-conventions/SKILL.md)
- [.agents/skills/k8s-api-conventions/references/api-conventions.md](.agents/skills/k8s-api-conventions/references/api-conventions.md)
- [.coderabbit.yaml](.coderabbit.yaml)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/api.md](docs/api.md)
- [docs/performance-tuning.md](docs/performance-tuning.md)
- [docs/release.md](docs/release.md)
- [extensions/api/v1beta1/sandboxclaim_types.go](extensions/api/v1beta1/sandboxclaim_types.go)
- [extensions/api/v1beta1/sandboxtemplate_types.go](extensions/api/v1beta1/sandboxtemplate_types.go)
- [extensions/api/v1beta1/zz_generated.deepcopy.go](extensions/api/v1beta1/zz_generated.deepcopy.go)
- [helm/crds/extensions.agents.x-k8s.io_sandboxclaims.yaml](helm/crds/extensions.agents.x-k8s.io_sandboxclaims.yaml)
- [helm/crds/extensions.agents.x-k8s.io_sandboxtemplates.yaml](helm/crds/extensions.agents.x-k8s.io_sandboxtemplates.yaml)
- [k8s/crds/extensions.agents.x-k8s.io_sandboxclaims.yaml](k8s/crds/extensions.agents.x-k8s.io_sandboxclaims.yaml)
- [k8s/crds/extensions.agents.x-k8s.io_sandboxtemplates.yaml](k8s/crds/extensions.agents.x-k8s.io_sandboxtemplates.yaml)
- [roadmap.md](roadmap.md)
- [site/content/docs/performance-assessment/_index.md](site/content/docs/performance-assessment/_index.md)
- [test/e2e/extensions/shutdown_policy_test.go](test/e2e/extensions/shutdown_policy_test.go)
- [test/e2e/parallelism_test.go](test/e2e/parallelism_test.go)
- [test/e2e/warmpool_benchmark_test.go](test/e2e/warmpool_benchmark_test.go)

</details>



## Purpose and Scope

This wiki page provides a comprehensive reference of all codebase-specific terms, abbreviations, Custom Resource Definitions (CRDs), label keys, annotation keys, and domain concepts required by onboarding engineers working on `agent-sandbox`. Every entry includes code pointers to ground the definitions in the actual implementation.

Sources: [README.md:15-18](), [AGENTS.md:9-12]()

---

## Core Concepts & CRDs

### Sandbox (Core)
The fundamental unit of isolation in the system. A `Sandbox` represents a single, stateful workload with a stable identity and persistent storage, implemented as a Kubernetes Pod, Service, and optional PVCs [README.md:26-32]().
*   **Implementation:** The `SandboxReconciler` manages the lifecycle of these underlying resources [AGENTS.md:23-23]().
*   **API Type:** `Sandbox` (Group: `agents.x-k8s.io/v1beta1`) [AGENTS.md:11-11](), [docs/api.md:114-133]().
*   **Key Logic:** Uses a `NameHash` to link children resources via the `agents.x-k8s.io/sandbox-name-hash` label and handles expiry via the `Lifecycle` spec [docs/api.md:40-55]().

### SandboxTemplate (Extension)
A reusable blueprint for creating Sandboxes. It defines the `PodTemplate` and `NetworkPolicy` requirements [README.md:38-38]().
*   **Implementation:** Used by the `SandboxClaim` and `SandboxWarmPool` controllers to stamp out new `Sandbox` resources [AGENTS.md:24-24]().
*   **Network Management:** The template allows defining ingress and egress rules that are applied to the sandbox environment [k8s/crds/extensions.agents.x-k8s.io_sandboxtemplates.yaml:38-131]().

### SandboxClaim (Extension)
A request for a Sandbox. It abstracts the creation process, allowing for "warm starts" (adopting from a pool) or "cold starts" (creating from a template) [README.md:39-39]().
*   **Implementation:** `SandboxClaimReconciler` handles the logic of finding a warm sandbox or creating a new one [AGENTS.md:24-24]().
*   **Adoption:** Employs optimistic concurrency to adopt sandboxes from a warm pool, handling conflicts [extensions/api/v1beta1/sandboxclaim_types.go:110-112]().

### SandboxWarmPool (Extension)
A pool of pre-allocated, "ready" Sandboxes created from a specific `SandboxTemplate`. This reduces the "Time-to-Ready" for new claims [README.md:40-40]().
*   **Implementation:** `SandboxWarmPoolReconciler` maintains the desired number of replicas [AGENTS.md:24-24]().
*   **GC Logic:** Automatically replaces "stuck" sandboxes that fail to become ready within a grace period [site/content/docs/performance-assessment/_index.md:19-19]().

### SandboxBlueprint
A shared configuration structure common to both `Sandbox` and `SandboxTemplate` that defines the `PodTemplate`, `PersistentVolumeClaimTemplates`, and blueprint metadata while excluding runtime-only fields like `operatingMode` and `lifecycle` [docs/api.md:135-142]().

### OperatingMode
An enum defining the desired operational state of a `Sandbox`: `Running` (backing pod should exist and run) or `Suspended` (backing pod is terminated while retaining metadata/storage) [docs/api.md:174-180]().

### ShutdownPolicy
Determines what happens to the `Sandbox` custom resource itself when its `shutdownTime` expiry is reached (`Retain` clears status and flags expiry via conditions, or `Delete` removes the custom resource entirely) [docs/api.md:54-54](). For `SandboxClaim`, additional policies like `DeleteForeground` are available [extensions/api/v1beta1/sandboxclaim_types.go:46-59]().

Sources: [README.md:26-40](), [AGENTS.md:11-24](), [docs/api.md:40-180](), [extensions/api/v1beta1/sandboxclaim_types.go:46-59](), [k8s/crds/extensions.agents.x-k8s.io_sandboxtemplates.yaml:38-131]()

---

## Technical Terms, Mechanisms & Architecture Concepts

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **NameHash** | A deterministic hash used to generate unique, stable labels for resource selection. | [AGENTS.md:11-11]() |
| **Write-Behind Window** | A deferred metadata patching window that batches pod metadata updates within a bound. | [site/content/docs/performance-assessment/_index.md:32-32]() |
| **Refill Bucket** | A per-pool token bucket (`MaxRefillRate`) that smooths out warm pool replacement generation rates to prevent API server flooding. | [site/content/docs/performance-assessment/_index.md:26-26]() |
| **WarmPool Expectations** | A tracking structure that records in-flight create/delete actions per pool to prevent cache lag race conditions. | [site/content/docs/performance-assessment/_index.md:19-19]() |
| **Warm Start** | Allocating an existing Sandbox from a `SandboxWarmPool` to a `SandboxClaim`. | [extensions/api/v1beta1/sandboxclaim_types.go:110-112]() |
| **Cold Start** | Creating a brand new `Sandbox` resource from a `SandboxTemplate`. This is forced if `env` or `volumeClaimTemplates` are specified in `SandboxClaimSpec`. | [extensions/api/v1beta1/sandboxclaim_types.go:128-138]() |
| **Reconciler** | The controller-runtime component that implements the reconciliation loop for a CRD. | [AGENTS.md:23-24]() |
| **Batch Size** | Max Sandboxes the `SandboxWarmPoolReconciler` creates/deletes in one loop. | [site/content/docs/performance-assessment/_index.md:21-21]() |
| **KEP Terminology** | Kubernetes Enhancement Proposal design specifications governing architecture standardization (e.g., runtime classes, metadata propagation). | [roadmap.md:12-12]() |

Sources: [AGENTS.md:11-24](), [site/content/docs/performance-assessment/_index.md:19-32](), [extensions/api/v1beta1/sandboxclaim_types.go:110-138](), [roadmap.md:12-12]()

---

## Sandbox Router & Security Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Pod-IP Cache** | A high-performance cache in the Go `sandbox-router` that maps sandbox IDs directly to Pod IPs to bypass DNS resolution overhead. | [README.md:141-143]() |
| **TokenReview Authz** | Authentication mode using the Kubernetes `TokenReview` API to validate incoming bearer tokens. | [README.md:141-143]() |
| **ScopedToken Authz** | Authorization mode restricting scoped tokens to specific sandbox IDs or namespaces. | [README.md:141-143]() |
| **AllowAll** | An authorization mode in the router that bypasses identity checks for development/testing. | [README.md:141-143]() |
| **mTLS** | Mutual TLS support in the router utilizing hot-reloadable certificates (`tlsutil`) for secure proxy-to-sandbox connections. | [README.md:141-143]() |

Sources: [README.md:141-143]()

---

## Runtime Daemon: sandboxd

The `sandboxd` runtime daemon provides a standardized interface for executing processes and managing files within a sandbox container.

### Process Service (gRPC)
Defined in `process.proto`, this service manages the lifecycle of processes within the container [AGENTS.md:25-27]().

| RPC Method | Description | Implementation Detail |
| :--- | :--- | :--- |
| `Start` | Streams process execution. | Supports bidirectional streaming for stdin/stdout/stderr [AGENTS.md:25-27](). |
| `Execute` | Synchronous execution. | Returns a single `ExecutionResult` [AGENTS.md:25-27](). |
| `WriteStdin` | Sends data to process. | Used for interactive sessions [AGENTS.md:25-27](). |
| `SendSignal` | Sends OS signals. | Used to terminate or pause processes [AGENTS.md:25-27](). |
| `ResizeTTY` | Updates terminal size. | Critical for PTY/terminal-based runtimes [AGENTS.md:25-27](). |

### Filesystem API (REST)
A RESTful interface for file operations, typically exposed alongside the gRPC service [AGENTS.md:25-27]().
*   **Endpoints:** `GET /v1/files/{path}`, `PUT /v1/files/{path}`, `DELETE /v1/files/{path}`.
*   **Discovery:** Uses `SANDBOXD_GRPC_ADDR` and `SANDBOXD_REST_ADDR` environment variables for endpoint location.

Sources: [AGENTS.md:25-27]()

---

## Packaging & Client Integrations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **OLM Bundle / CSV** | Operator Lifecycle Manager metadata package containing ClusterServiceVersion and CRD manifests for operator deployment. | [AGENTS.md:29-29]() |
| **MCP Server** | Model Context Protocol server exposing sandbox operations as LLM tools. | [roadmap.md:36-38]() |
| **DeepAgents** | Integration backend providing LangChain-compatible agent execution environments. | [AGENTS.md:32-34]() |
| **OpenHands** | Workspace provider integration leveraging the Python client SDK. | [AGENTS.md:32-34]() |
| **Gymnasium SandboxEnv** | A Gymnasium-compatible `gym.Env` wrapper around the Python SDK for reinforcement learning. | [AGENTS.md:32-34]() |
| **NeMo-Gym Provider** | Provider registering `agent_sandbox` as a backend via entry-points for RL training workflows. | [AGENTS.md:32-34]() |
| **RewardFn** | Function defining the reward calculation signal in RL integrations. | [AGENTS.md:32-34]() |
| **TerminationFn** | Function determining when an RL training episode should terminate. | [AGENTS.md:32-34]() |

Sources: [AGENTS.md:29-34](), [roadmap.md:36-38]()

---

## Stress Test Harness Phases

The Go stress harness executes standardized benchmark phases to validate performance and stability under load [AGENTS.md:36-39]().

| Phase Name | Description | Code Pointer |
| :--- | :--- | :--- |
| `fill` | Rapidly populates warm pools to capacity to test initial allocation throughput. | [test/e2e/warmpool_benchmark_test.go:100-100]() |
| `probe` | Continuously probes sandbox readiness and health latencies under steady state. | [test/e2e/warmpool_benchmark_test.go:100-100]() |
| `throughput-mif` | Measures maximum insertion frequency (mif) and claim fulfillment velocity. | [test/e2e/warmpool_benchmark_test.go:100-100]() |
| `claims-warm` | Exercises concurrent warm pool adoption and claim processing under burst conditions. | [test/e2e/parallelism_test.go:100-100]() |

Sources: [AGENTS.md:36-39](), [test/e2e/warmpool_benchmark_test.go:100-100](), [test/e2e/parallelism_test.go:100-100]()

---

## Label & Annotation Keys

### Labels
*   `agents.x-k8s.io/sandbox-name-hash`: Used on Pods and Services to link them to a parent `Sandbox`.
*   `agents.x-k8s.io/warm-pool-sandbox`: Identifies a `Sandbox` as belonging to a specific `SandboxWarmPool`.
*   `agents.x-k8s.io/sandbox-template-ref-hash`: Used to ensure a `Sandbox` matches the version of the `SandboxTemplate` it was created from.
*   `agents.x-k8s.io/launch-type`: Tracks if a Sandbox was created via `warm` or `cold` start.

### Annotations
*   `agents.x-k8s.io/sandbox-template-ref`: Tracks the template name used to create the sandbox.
*   `agents.x-k8s.io/controller-first-observed-at`: Used by extension controllers for observability and latency tracking.
*   `agents.x-k8s.io/client-first-requested-at`: Timestamp of the initial client request.
*   `agents.x-k8s.io/claim-first-ready-at`: Timestamp when the claim first reached Ready state.
*   `cluster-autoscaler.kubernetes.io/safe-to-evict`: Applied to warm pool pods to allow autoscaler eviction.
*   `agents.x-k8s.io/webhook-first-observed-at`: Timestamp when the webhook first observed the claim.
*   `agents.x-k8s.io/sandbox-name`: Annotation key applied to `SandboxClaim` to identify the adopted `Sandbox` name [extensions/api/v1beta1/sandboxclaim_types.go:35-35]().

Sources: [extensions/api/v1beta1/sandboxclaim_types.go:35-35]()

---

## System Data Flow & Code Entity Mapping

### Bridge Diagram: SandboxClaim Lifecycle to Code Entities
This diagram bridges natural language concepts to concrete code entities in the extensions controller subsystem.

```mermaid
graph TD
    UserReq["SandboxClaim CRD Request"] --> Reconciler["SandboxClaimReconciler\n(extensions/controllers/sandboxclaim_controller.go)"]
    Reconciler --> CheckPool["WarmPoolRef\n(extensions/api/v1beta1/sandboxclaim_types.go)"]
    CheckPool -->|Warm Sandbox Available| Adopt["AdoptSandbox()\n(extensions/controllers/sandboxclaim_controller.go)"]
    CheckPool -->|Warm Pool Empty / No Warm Pool| Create["CreateSandboxFromTemplate()\n(extensions/controllers/sandboxclaim_controller.go)"]
    Adopt --> SB["Sandbox Object\n(api/v1beta1/sandbox_types.go)"]
    Create --> SB
```
Sources: [extensions/api/v1beta1/sandboxclaim_types.go:110-112](), [AGENTS.md:24-24]()

### Bridge Diagram: Core Sandbox Controller Mapping
This diagram bridges the core `Sandbox` resource abstraction to its controller functions and labeling primitives.

```mermaid
graph TB
    SandboxCRD["Sandbox CRD\n(api/v1beta1/Sandbox)"] --> SandboxRec["SandboxReconciler\n(controllers/sandbox_controller.go)"]
    SandboxRec --> NameHash["SandboxNameHashLabel\n(agents.x-k8s.io/sandbox-name-hash)"]
    SandboxRec --> PVC["ReconcilePVCs()\n(controllers/sandbox_controller.go)"]
    SandboxRec --> Pod["ReconcilePod()\n(controllers/sandbox_controller.go)"]
    SandboxRec --> Svc["ReconcileService()\n(controllers/sandbox_controller.go)"]
    NameHash --> Pod
    NameHash --> Svc
    Pod --> ComputeCond["ComputeConditions()\n(api/v1beta1/sandbox_types.go)"]
```
Sources: [AGENTS.md:23-23](), [docs/api.md:114-133]()