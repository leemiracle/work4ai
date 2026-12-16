<!-- source: DeepWiki mcp.deepwiki.com · repo triggerdotdev/trigger.dev · page 5 Coordinator and Provider Services · fetched 2026-11-16 -->

# Coordinator and Provider Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/supervisor/package.json](apps/supervisor/package.json)
- [apps/supervisor/src/clients/kubernetes.ts](apps/supervisor/src/clients/kubernetes.ts)
- [apps/supervisor/src/env.test.ts](apps/supervisor/src/env.test.ts)
- [apps/supervisor/src/env.ts](apps/supervisor/src/env.ts)
- [apps/supervisor/src/envUtil.test.ts](apps/supervisor/src/envUtil.test.ts)
- [apps/supervisor/src/envUtil.ts](apps/supervisor/src/envUtil.ts)
- [apps/supervisor/src/index.ts](apps/supervisor/src/index.ts)
- [apps/supervisor/src/services/failedPodHandler.ts](apps/supervisor/src/services/failedPodHandler.ts)
- [apps/supervisor/src/util.ts](apps/supervisor/src/util.ts)
- [apps/supervisor/src/workloadManager/docker.ts](apps/supervisor/src/workloadManager/docker.ts)
- [apps/supervisor/src/workloadManager/kubernetes.test.ts](apps/supervisor/src/workloadManager/kubernetes.test.ts)
- [apps/supervisor/src/workloadManager/kubernetes.ts](apps/supervisor/src/workloadManager/kubernetes.ts)
- [apps/supervisor/src/workloadManager/kubernetesPodSpec.ts](apps/supervisor/src/workloadManager/kubernetesPodSpec.ts)
- [apps/supervisor/src/workloadManager/runCrd.cluster.test.ts](apps/supervisor/src/workloadManager/runCrd.cluster.test.ts)
- [apps/supervisor/src/workloadManager/runCrd.test.ts](apps/supervisor/src/workloadManager/runCrd.test.ts)
- [apps/supervisor/src/workloadManager/runCrd.ts](apps/supervisor/src/workloadManager/runCrd.ts)
- [apps/supervisor/src/workloadManager/types.ts](apps/supervisor/src/workloadManager/types.ts)
- [apps/webapp/.gitignore](apps/webapp/.gitignore)
- [docs/self-hosting/env/supervisor.mdx](docs/self-hosting/env/supervisor.mdx)
- [hosting/k8s/helm/templates/supervisor.yaml](hosting/k8s/helm/templates/supervisor.yaml)
- [internal-packages/observability-map/src/adapters/remix.test.ts](internal-packages/observability-map/src/adapters/remix.test.ts)
- [knip.ts](knip.ts)
- [packages/cli-v3/src/entryPoints/managed-run-controller.ts](packages/cli-v3/src/entryPoints/managed-run-controller.ts)
- [packages/core/src/v3/schemas/runEngine.ts](packages/core/src/v3/schemas/runEngine.ts)

</details>



## Purpose and scope

This section introduces the supervisor and provider layer that connects platform run orchestration to infrastructure used to execute workloads. The supervisor app composes a workload manager, a workload API server, and supporting services; the workload manager abstracts over backends such as Kubernetes and Docker. For implementation details, see the child pages linked below. [apps/supervisor/src/index.ts:117-134]()

Sources: [apps/supervisor/src/index.ts:117-134]()

---

## Architecture overview

At a high level, the supervisor has two related responsibilities: it communicates with the platform on behalf of worker capacity, and it serves workload requests from task runners. Provider implementations supply the infrastructure-specific operations behind the `WorkloadManager` type, while `WorkloadServer` exposes HTTP and WebSocket communication for workloads. [apps/supervisor/src/index.ts:5-10]()[apps/supervisor/src/index.ts:117-134]()

The diagrams below connect those system roles to code entities so readers can locate the implementation. The supervisor entry point imports Kubernetes, Docker, and Run CRD managers, and wires a workload server and a workload manager into `ManagedSupervisor`. [apps/supervisor/src/index.ts:5-10]()[apps/supervisor/src/index.ts:20-34]()[apps/supervisor/src/index.ts:117-134]()

**Diagram: Supervisor roles mapped to code entities**

```mermaid
graph LR
    Platform["PlatformAPI"]
    WorkerClient["SupervisorHttpClient"]
    Supervisor["ManagedSupervisor"]
    ManagerType["WorkloadManager"]
    K8s["KubernetesWorkloadManager"]
    Docker["DockerWorkloadManager"]
    RunCrd["RunCrdWorkloadManager"]
    WorkloadServer["WorkloadServer"]
    Runner["WorkloadClient"]

    Platform --> WorkerClient
    WorkerClient --> Supervisor
    Supervisor --> ManagerType
    ManagerType --> K8s
    ManagerType --> Docker
    ManagerType --> RunCrd
    Supervisor --> WorkloadServer
    WorkloadServer <--> Runner
```

Sources: [apps/supervisor/src/index.ts:5-10]()[apps/supervisor/src/index.ts:20-34]()[apps/supervisor/src/index.ts:117-134]()

**Diagram: Platform communication names mapped to code entities**

```mermaid
graph LR
    Coordinator["SupervisorCoordinator"]
    Client["SupervisorHttpClient"]
    Connect["connect"]
    Dequeue["dequeue"]
    Heartbeat["heartbeatWorker"]
    PlatformRoutes["/engine/v1/worker-actions/*"]

    Coordinator --> Client
    Client --> Connect
    Client --> Dequeue
    Client --> Heartbeat
    Connect --> PlatformRoutes
    Dequeue --> PlatformRoutes
    Heartbeat --> PlatformRoutes
```

Sources: [packages/core/src/v3/runEngineWorker/supervisor/http.ts:41-59]()

---

## 5.1. Coordinator Architecture

The supervisor’s platform-facing client is `SupervisorHttpClient`. Its methods include `connect`, `dequeue`, and `heartbeatWorker`, which send requests to the platform’s `/engine/v1/worker-actions/...` endpoints. The supervisor also configures dequeue behavior and worker identity through environment settings, including `TRIGGER_DEQUEUE_ENABLED`, queue subscriptions, and `TRIGGER_WORKER_INSTANCE_NAME`. [apps/supervisor/src/env.ts:14-27]()[apps/supervisor/src/env.ts:77-99]()

For details, see [Coordinator Architecture](#5.1).

Sources: [apps/supervisor/src/env.ts:14-27]()[apps/supervisor/src/env.ts:77-99]()

---

## 5.2. Provider Architecture

`ManagedSupervisor` holds a `WorkloadManager` and its selected backend. Provider implementations encapsulate infrastructure-specific workload creation and lifecycle behavior; the supervisor entry point imports Kubernetes, Docker, and Run CRD managers. For interface and operation details, see the provider child page. [apps/supervisor/src/index.ts:6-10]()[apps/supervisor/src/index.ts:20-29]()[apps/supervisor/src/index.ts:117-134]()

For details, see [Provider Architecture](#5.2).

Sources: [apps/supervisor/src/index.ts:6-10]()[apps/supervisor/src/index.ts:20-29]()[apps/supervisor/src/index.ts:117-134]()

---

## 5.3. Kubernetes Provider

The supervisor imports `KubernetesWorkloadManager` and `RunCrdWorkloadManager`. The Run CRD manager creates `Runner` custom resources and implements the workload-manager and snapshotter roles. Kubernetes-specific support services include `FailedPodHandler`; the Helm supervisor template configures the service account, RBAC, and supervisor Deployment. [apps/supervisor/src/index.ts:20-26]()[apps/supervisor/src/workloadManager/runCrd.ts:114-138]()[apps/supervisor/src/services/failedPodHandler.ts:19-39]()[hosting/k8s/helm/templates/supervisor.yaml:1-27]()[hosting/k8s/helm/templates/supervisor.yaml:63-89]()

For details, see [Kubernetes Provider](#5.3).

Sources: [apps/supervisor/src/index.ts:20-26]()[apps/supervisor/src/workloadManager/runCrd.ts:114-138]()[apps/supervisor/src/services/failedPodHandler.ts:19-39]()[hosting/k8s/helm/templates/supervisor.yaml:1-27]()[hosting/k8s/helm/templates/supervisor.yaml:63-89]()

---

## 5.4. Docker Provider

`DockerWorkloadManager` is one of the provider implementations imported by the supervisor. The supervisor environment schema includes Docker-related settings for backend configuration; container lifecycle details belong in the child page. [apps/supervisor/src/index.ts:31-31]()[apps/supervisor/package.json:17-27]()

For details, see [Docker Provider](#5.4).

Sources: [apps/supervisor/src/index.ts:31-31]()[apps/supervisor/package.json:17-27]()

---

## 5.5. ZodNamespace Communication Protocol

The workload server uses typed workload request and event definitions from `@trigger.dev/core/v3/workers`, including HTTP request bodies and client/server WebSocket event types. The supervisor’s platform HTTP client also validates responses against schemas. Together, these define typed boundaries between the supervisor, platform, and workload clients. [packages/core/src/v3/runEngineWorker/supervisor/session.ts:1-17]()

For details, see [ZodNamespace Communication Protocol](#5.5).

Sources: [packages/core/src/v3/runEngineWorker/supervisor/session.ts:1-17]()

---

## 5.6. Supervisor Service

`ManagedSupervisor` composes the worker session, dequeue drain, workload server, workload manager, resource monitor, and optional checkpoint and Kubernetes-support services. Its environment schema defines required platform credentials and settings for workload API, dequeue, and backpressure. The workload server provides HTTP and WebSocket endpoints and can integrate with checkpoint and snapshot services. [apps/supervisor/src/env.ts:35-60]()[apps/supervisor/src/env.ts:111-127]()[apps/supervisor/src/index.ts:117-134]()

For details, see [Supervisor Service](#5.6).

Sources: [apps/supervisor/src/env.ts:35-60]()[apps/supervisor/src/env.ts:111-127]()[apps/supervisor/src/index.ts:117-134]()

---

## Related child pages

- [Coordinator Architecture](#5.1) — Coordinator responsibilities, platform communication, and message handling.
- [Provider Architecture](#5.2) — `WorkloadManager` and `TaskOperations` interfaces, plus provider implementations. [apps/supervisor/src/index.ts:6-10]()
- [Kubernetes Provider](#5.3) — Kubernetes managers, Runner CRDs, pod handling, and cleanup. [apps/supervisor/src/workloadManager/runCrd.ts:114-138]()
- [Docker Provider](#5.4) — Docker workload management for self-hosted deployments. [apps/supervisor/src/index.ts:31-31]()
- [ZodNamespace Communication Protocol](#5.5) — Typed workload and supervisor communication. [packages/core/src/v3/runEngineWorker/supervisor/session.ts:1-17]()
- [Supervisor Service](#5.6) — `ManagedSupervisor`, workload server, monitoring, backpressure, and checkpoint integration. [apps/supervisor/src/index.ts:117-134]()

---

