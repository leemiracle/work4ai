<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes-sigs/agent-sandbox · page 9 Controller Configuration Reference · fetched 2026-11-16 -->

# Controller Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/agent-sandbox-controller/cacheoptions.go](cmd/agent-sandbox-controller/cacheoptions.go)
- [cmd/agent-sandbox-controller/cacheoptions_test.go](cmd/agent-sandbox-controller/cacheoptions_test.go)
- [cmd/agent-sandbox-controller/main.go](cmd/agent-sandbox-controller/main.go)
- [cmd/agent-sandbox-controller/rest_client_metrics_test.go](cmd/agent-sandbox-controller/rest_client_metrics_test.go)
- [controllers/pod_cache_transform_test.go](controllers/pod_cache_transform_test.go)
- [controllers/sandbox_podtemplate_fields_test.go](controllers/sandbox_podtemplate_fields_test.go)
- [docs/configuration.md](docs/configuration.md)
- [extensions/controllers/sandboxwarmpool_controller.go](extensions/controllers/sandboxwarmpool_controller.go)
- [extensions/controllers/sandboxwarmpool_controller_test.go](extensions/controllers/sandboxwarmpool_controller_test.go)
- [extensions/controllers/sandboxwarmpool_overcreation_test.go](extensions/controllers/sandboxwarmpool_overcreation_test.go)
- [extensions/controllers/warmpool_expectations.go](extensions/controllers/warmpool_expectations.go)
- [extensions/controllers/warmpool_expectations_test.go](extensions/controllers/warmpool_expectations_test.go)
- [helm/README.md](helm/README.md)
- [helm/templates/_controller-args.tpl](helm/templates/_controller-args.tpl)
- [helm/templates/servicemonitor.yaml](helm/templates/servicemonitor.yaml)
- [helm/values.yaml](helm/values.yaml)
- [test/e2e/extensions/warmpool_rollout_test.go](test/e2e/extensions/warmpool_rollout_test.go)

</details>





This page serves as a complete reference for the command-line flags, performance tuning parameters, and operational configurations available for the `agent-sandbox-controller` binary (`cmd/agent-sandbox-controller/main.go`). It details concurrency controls, write-behind windows, API client sharding, caching options (`--cache-label-selectors`), leader election, TLS, tracing, profiling, and extension toggles, alongside practical deployment examples.

As a parent page, this document provides an overview of controller configuration and links to specialized child pages for security permissions and project governance:
- For details on generated permissions, ClusterRoles, and service account bindings, see [RBAC and Cluster Permissions](#9.1).
- For guidelines on contributing, code ownership, release workflows, and AI coding agent conventions, see [Contributing and Project Governance](#9.2).

Sources: [cmd/agent-sandbox-controller/main.go:57-135](), [docs/configuration.md:1-42]()

## Command-Line Flags Reference

### Core Controller Settings
These flags control the basic operation, cluster domain resolution, and core resource management of the controller binary.

| Flag | Default | Description |
| :--- | :--- | :--- |
| `--extensions` | `false` | Enables the extensions controllers (`SandboxClaim`, `SandboxWarmPool`, `SandboxTemplate`) [cmd/agent-sandbox-controller/main.go:104](), [docs/configuration.md:54](). |
| `--leader-elect` | `true` | Enables leader election to ensure only one active controller manager runs in the cluster [cmd/agent-sandbox-controller/main.go:100-102](), [docs/configuration.md:49](). |
| `--leader-election-namespace` | `""` | Namespace for the leader election lease resource [cmd/agent-sandbox-controller/main.go:103](), [docs/configuration.md:50](). |
| `--cache-label-selectors` | `false` | Scope Pod and Service informer caches to objects with the `agents.x-k8s.io/sandbox-name-hash` label [cmd/agent-sandbox-controller/main.go:86](), [docs/configuration.md:36](). |

Sources: [cmd/agent-sandbox-controller/main.go:86-104](), [docs/configuration.md:36-54]()

### Concurrency and Performance
The controller uses the `controller-runtime` worker queue model. Increasing worker counts allows processing more resource changes simultaneously, which is critical for high-density agent environments.

| Flag | Default | Description |
| :--- | :--- | :--- |
| `--sandbox-concurrent-workers` | `100` | Max concurrent reconciles for the core Sandbox controller [docs/configuration.md:9](). |
| `--sandbox-claim-concurrent-workers` | `50` | Max concurrent reconciles for the SandboxClaim controller [docs/configuration.md:10](). |
| `--sandbox-warm-pool-concurrent-workers` | `1` | Max concurrent reconciles for the SandboxWarmPool controller [docs/configuration.md:11](). |
| `--sandbox-template-concurrent-workers` | `1` | Max concurrent reconciles for the SandboxTemplate controller [docs/configuration.md:12](). |
| `--sandbox-warm-pool-max-batch-size` | `300` | Max sandboxes the SandboxWarmPool controller creates or deletes in a single batch [docs/configuration.md:13](). |
| `--sandbox-warm-pool-readiness-grace-period` | `5m` | Time a warm pool sandbox may stay non-Ready before being replaced [docs/configuration.md:15](). |
| `--sandbox-warm-pool-unschedulable-recheck-interval` | `1m` | Requeue interval for pools holding unschedulable sandboxes [docs/configuration.md:16](). |
| `--sandbox-warm-pool-replenish-delay` | `0` | Deferral window for creating replacements after warm pool adoption [docs/configuration.md:28](). |
| `--sandbox-warm-pool-max-refill-rate` | `0` | Caps the rate (creates/sec) at which replacement sandboxes are created via a token bucket [docs/configuration.md:27](). |
| `--kube-api-qps` | `-1` | QPS limit for the Kubernetes API client (-1 means no client-side rate limiting) [cmd/agent-sandbox-controller/main.go:121](), [docs/configuration.md:17](). |
| `--kube-api-burst` | `10` | Burst limit for the Kubernetes API client [cmd/agent-sandbox-controller/main.go:122](), [docs/configuration.md:18](). |
| `--api-connections` | `1` | Number of independent HTTP/2 connections to the API server to bypass `SETTINGS_MAX_CONCURRENT_STREAMS` limits [cmd/agent-sandbox-controller/main.go:123-129](), [docs/configuration.md:23](). |
| `--separate-watch-connection` | `false` | Give the manager's informer cache a dedicated HTTP/2 connection to isolate watch frames [cmd/agent-sandbox-controller/main.go:130-134](), [docs/configuration.md:22](). |
| `--sandbox-write-behind-window` | `0` | Coalescing window for the Sandbox controller's recoverable metadata-only writes [docs/configuration.md:37](). |
| `--enable-warm-pool-eviction` | `true` | Mark pods created by a warm pool as ready-to-evict by default [docs/configuration.md:29](). |
| `--disable-sandbox-events` | `false` | Disable Kubernetes Event emission from the Sandbox controller [docs/configuration.md:33](). |
| `--disable-claim-events` | `false` | Disable Kubernetes Event emission from the SandboxClaim controller [docs/configuration.md:34](). |
| `--disable-claim-observability-annotations` | `false` | Skip persisting SandboxClaim observability annotations [docs/configuration.md:35](). |

Sources: [cmd/agent-sandbox-controller/main.go:70-134](), [docs/configuration.md:7-37]()

### Observability: Metrics, Tracing, and Profiling
The controller exposes Prometheus metrics endpoints, OpenTelemetry (OTLP) tracing capabilities, and Go `pprof` endpoints.

| Flag | Default | Description |
| :--- | :--- | :--- |
| `--metrics-bind-address` | `:8080` | The address the Prometheus metrics endpoint binds to [cmd/agent-sandbox-controller/main.go:58](), [docs/configuration.md:44](). |
| `--health-probe-bind-address` | `:8081` | Address the health probe endpoints (`/healthz`, `/readyz`) bind to [cmd/agent-sandbox-controller/main.go:61](). |
| `--enable-tracing` | `false` | Enable OpenTelemetry tracing via OTLP [cmd/agent-sandbox-controller/main.go:105](), [helm/values.yaml:40](). |
| `--enable-pprof` | `false` | Enable CPU profiling endpoint on the metrics server [cmd/agent-sandbox-controller/main.go:106-107](), [helm/values.yaml:41](). |
| `--enable-pprof-debug` | `false` | Enable all pprof endpoints including sensitive ones [cmd/agent-sandbox-controller/main.go:108-110](), [helm/values.yaml:42](). |
| `--enable-rest-client-metrics` | `true` | Enable client-go REST client histogram metrics [cmd/agent-sandbox-controller/main.go:111-114](), [cmd/agent-sandbox-controller/rest_client_metrics_test.go:29-39](). |

Sources: [cmd/agent-sandbox-controller/main.go:58-120](), [helm/values.yaml:40-48](), [cmd/agent-sandbox-controller/rest_client_metrics_test.go:29-39]()

## System Architecture and Flag Injection

The following diagram bridges the natural language concept of controller configuration flags to the concrete code entities responsible for instantiating workers and subsystems in `cmd/agent-sandbox-controller/main.go`.

Title: "FlagParsingAndManagerSetup"
```mermaid
graph TD
    subgraph "Entrypoint [cmd/agent-sandbox-controller/main.go]"
        A["main"] --> B["flagParse"]
        B --> C{"extensions"}
        C -- "true" --> D["SandboxClaimReconciler"]
        C -- "true" --> E["SandboxWarmPoolReconciler"]
        C -- "true" --> F["SandboxTemplateReconciler"]
        C -- "Always" --> G["SandboxReconciler"]
    end

    subgraph "Manager Setup"
        B --> H["ctrl.NewManager"]
        H --> I["metricsBindAddress"]
        H --> J["healthProbeBindAddress"]
        H --> K["leaderElection"]
    end
```
Sources: [cmd/agent-sandbox-controller/main.go:57-135]()

## Warm Pool Specific Tuning

The warm pool subsystem leverages several rate-limiting and grace period flags to avoid API server saturation during high-burst allocations.

Title: "WarmPoolConfigToCodeMapping"
```mermaid
graph LR
    subgraph "NaturalLanguageSettings"
        N1["Readiness Grace Period"]
        N2["Max Batch Size"]
        N3["Unschedulable Recheck"]
        N4["Replenish Delay"]
        N5["Max Refill Rate"]
    end

    subgraph "CodeEntitySpace [SandboxWarmPoolController]"
        R1["SandboxWarmPoolReconciler.ReadinessGracePeriod"]
        R2["SandboxWarmPoolReconciler.MaxBatchSize"]
        R3["SandboxWarmPoolReconciler.UnschedulableRecheckInterval"]
        R4["SandboxWarmPoolReconciler.ReplenishDelay"]
        R5["sandboxWarmPoolMaxRefillRate"]
    end

    N1 --> R1
    N2 --> R2
    N3 --> R3
    N4 --> R4
    N5 --> R5
```
Sources: [docs/configuration.md:13-28](), [helm/templates/_controller-args.tpl:59-82](), [extensions/controllers/sandboxwarmpool_controller.go:124-128](), [extensions/controllers/sandboxwarmpool_controller.go:117-118](), [extensions/controllers/sandboxwarmpool_controller.go:129-132](), [extensions/controllers/sandboxwarmpool_controller.go:149-154]()

## Deployment Examples

### Using Helm Values
When deploying via Helm, flags are configured under the `controller` mapping in `helm/values.yaml` and translated via templates (`helm/templates/_controller-args.tpl`).

```yaml
controller:
  leaderElect: true
  extensions: true
  sandboxConcurrentWorkers: 50
  sandboxWarmPoolMaxBatchSize: 300
  kubeApiQps: 100
  kubeApiBurst: 200
```
Sources: [helm/values.yaml:34-69](), [helm/templates/_controller-args.tpl:1-95]()

### Using `kubectl patch`
To apply concurrency arguments dynamically to an existing cluster deployment without reinstalling:

```bash
kubectl patch deployment agent-sandbox-controller \
  -n agent-sandbox-system \
  --type='json' \
  -p='[
    {"op": "add", "path": "/spec/template/spec/containers/0/args/-", "value": "--sandbox-concurrent-workers=100"},
    {"op": "add", "path": "/spec/template/spec/containers/0/args/-", "value": "--sandbox-claim-concurrent-workers=50"},
    {"op": "add", "path": "/spec/template/spec/containers/0/args/-", "value": "--sandbox-warm-pool-concurrent-workers=10"},
    {"op": "add", "path": "/spec/template/spec/containers/0/args/-", "value": "--sandbox-warm-pool-max-batch-size=300"}
  ]'
```
Sources: [docs/configuration.md:3-42]()

## Child Pages Reference

- **[RBAC and Cluster Permissions](#9.1)**: Covers generated RBAC manifests, Helm RBAC templates, service accounts, and TokenReview requirements.
- **[Contributing and Project Governance](#9.2)**: Covers `CONTRIBUTING.md`, `OWNERS` file structures, release procedures, security disclosure policies, and AI coding agent skills (`.agents/`).

---

