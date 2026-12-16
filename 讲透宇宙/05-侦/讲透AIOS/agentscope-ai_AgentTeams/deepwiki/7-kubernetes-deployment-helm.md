<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/AgentTeams · page 7 Kubernetes Deployment (Helm) · fetched 2026-11-16 -->

# Kubernetes Deployment (Helm)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-image.yml](.github/workflows/build-image.yml)
- [.github/workflows/helm-lint.yml](.github/workflows/helm-lint.yml)
- [docs/design/architecture.md](docs/design/architecture.md)
- [docs/usage/deployment/kubernetes.md](docs/usage/deployment/kubernetes.md)
- [docs/usage/development.md](docs/usage/development.md)
- [docs/zh-cn/design/architecture.md](docs/zh-cn/design/architecture.md)
- [docs/zh-cn/usage/deployment/kubernetes.md](docs/zh-cn/usage/deployment/kubernetes.md)
- [docs/zh-cn/usage/development.md](docs/zh-cn/usage/development.md)
- [tests/check-installer-qwenpaw-runtime-options.sh](tests/check-installer-qwenpaw-runtime-options.sh)
- [tests/test-build-workflows.py](tests/test-build-workflows.py)

</details>



The purpose of this page is to provide a high-level overview of the Helm chart for production Kubernetes deployments, covering chart structure, configuration values, CRDs, RBAC, and local kind development. 

As a parent page, this document outlines the architecture and design of the Kubernetes deployment plane. For deep technical details, see the child pages:
- **[Helm Chart Reference](#7.1)** — Detailed chart values, credentials, matrix, gateway, storage, controller deployment, RBAC, preflight LLM checks, AppService mode, and cloud integrations.
- **[Local Kubernetes Development](#7.2)** — `hack/` scripts for local kind clusters (`local-k8s-up.sh`, `kind-config.yaml`, `mirror-images.sh`) and in-cluster controller development.

## High-Level Overview

The AgentTeams platform uses a Helm chart (`helm/agentteams/`) to manage the deployment of the control plane and its dependent infrastructure (Matrix homeservers, AI gateways, and object storage) in Kubernetes. The `agentteams-controller` coordinates agent workloads via Custom Resources.

### System Topology (Natural Language to Code)

The following diagram maps high-level deployment concepts to the specific Kubernetes entities and configuration keys defined in the Helm chart and the controller's internal configuration.

**Diagram: Deployment Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        A["AgentTeamsCluster"]
        B["CommunicationLayer"]
        C["TrafficAndSecurity"]
        D["PersistenceLayer"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space (Helm/K8s)"]
        A1["agentteams-controller-Deployment"]
        A2["agentteams.io/v1beta1-CRDs"]
        B1["tuwunel-StatefulSet"]
        C1["higress-gateway-Service"]
        D1["minio-StatefulSet"]
    end

    A --- A1
    A --- A2
    B --- B1
    C --- C1
    D --- D1
```
Sources: [helm/agentteams/templates/controller/deployment.yaml:3-25](), [helm/agentteams/values.yaml:36-131]()

## Chart Structure and Components

The `agentteams` Helm chart integrates several sub-systems into a unified deployment. It relies on configurable options for storage providers (`minio` or `oss`) and gateway providers (`higress` or `ai-gateway`).

| Component | Role | Code Entity / Image |
| :--- | :--- | :--- |
| **Controller** | Reconciles `Worker`, `Team`, `Human`, `Manager` CRDs | `agentteams-controller` [helm/agentteams/templates/controller/deployment.yaml:26-27]() |
| **Gateway** | Handles LLM API routing and Consumer Token auth | `higress` [helm/agentteams/values.yaml:82-83]() |
| **Matrix** | Provides the chat transport for Agent collaboration | `tuwunel` [helm/agentteams/values.yaml:49-53]() |
| **Storage** | S3-compatible bucket for SOUL.md and state sync | `minio` [helm/agentteams/values.yaml:108-112]() |

For comprehensive parameter documentation, see **[Helm Chart Reference](#7.1)**.

Sources: [helm/agentteams/templates/controller/deployment.yaml:25-37](), [helm/agentteams/values.yaml:36-131]()

## Configuration and Values

The deployment is configured via `values.yaml`. Key configuration areas include:

*   **Credentials & Preflight Checks:** Management of Matrix registration tokens, admin passwords, global LLM API keys, and preflight LLM probe jobs (`preflight.llm.enabled`) [helm/agentteams/values.yaml:16-33]().
*   **Storage Configuration:** Supports managed MinIO or external Alibaba Cloud OSS buckets via STS credentials [helm/agentteams/values.yaml:98-131]().
*   **Gateway Provider:** Supports managed Higress or external AI-Gateway integrations [helm/agentteams/values.yaml:78-90]().
*   **AppService Normalization:** Matrix AppService integration (`matrix.appservice.enabled`) allows the controller to provision accounts without passwords [helm/agentteams/values.yaml:41-48]().

For a full list of configuration options, see **[Helm Chart Reference](#7.1)**.

Sources: [helm/agentteams/values.yaml:16-168]()

## Resource Lifecycle and Reconcile

When deployed in Kubernetes, the `agentteams-controller` runs as a Go operator, watching Custom Resources and managing agent lifecycles through a reconciliation loop.

**Diagram: Controller Reconcile Logic**
```mermaid
sequenceDiagram
    participant U as "Operator (kubectl/agt)"
    participant K as "K8s API Server"
    participant C as "agentteams-controller"
    participant P as "Worker Pods"

    U->>K: "Apply Worker YAML (agentteams.io/v1beta1)"
    K->>C: "Watch Event (Informer)"
    C->>C: "Resolve Worker Runtime Image"
    C->>K: "Create Pod + ConfigMap + Secret"
    K->>P: "Schedule & Run (entrypoint.sh)"
    P->>C: "Sync Status via agt CLI"
    C->>K: "Update Worker Status"
```
Sources: [helm/agentteams/templates/controller/deployment.yaml:71-90]()

## Local Development (Kind)

For local development, scripts in `hack/` bootstrap a local **kind** cluster, mirroring the production Helm deployment by building and loading local images into the cluster.

*   **Cluster Creation & Sideloading:** Automated cluster setup and local image caching for controller and worker runtimes.
*   **Declarative Testing:** Using wrapper scripts to test declarative YAML resources against running local instances.

For detailed setup instructions and script usage, see **[Local Kubernetes Development](#7.2)**.

Sources: [helm/agentteams/values.yaml:4-5]()

---

