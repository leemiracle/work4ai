<!-- source: DeepWiki mcp.deepwiki.com · repo yc-software/qm · page 10 Deployments (Web Apps) · fetched 2026-11-19 -->

# Deployments (Web Apps)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/deploy/deploy-service.ts](src/deploy/deploy-service.ts)
- [src/deploy/fly-deploy-provider.ts](src/deploy/fly-deploy-provider.ts)
- [test/deploy-store.test.ts](test/deploy-store.test.ts)
- [test/fly-deploy-provider.test.ts](test/fly-deploy-provider.test.ts)
- [test/publish-primitive.test.ts](test/publish-primitive.test.ts)

</details>



This page provides a high-level overview of the **Deployments** system, which allows agents to build, deploy, and manage custom web applications and services directly from the sandbox. This capability bridges conversational workflows and production services, providing the infrastructure for hosting web UIs, internal tools, and persistent backend services.

For full technical details, see the child pages:
- [Deploy Service & Providers](#10.1) — Covers the deploy service lifecycle (`create`, `update`, `rollback`, `reap`), Docker, AWS, and Fly.io deploy providers, shared provider logic, `deploy-fs`, app shell, path serving, and warming pages.
- [Deployment Layer & Surface Cache](#10.2) — Covers the deployment layer store (`deploy/layers/<org>/`), surface cache, ambient judgment store, channel policy, and ack-emoji picks.

---

### System Architecture

The deployment architecture centers around `DeployService`, which orchestrates state between `DeployStore` and pluggable `DeployProvider` implementations (such as Docker, AWS ECS, and Fly.io Machines).

#### Component Architecture
```mermaid
graph TD
    subgraph "Code Entity Space"
        DS["DeployService (src/deploy/deploy-service.ts)"]
        DStore["DeployStore (src/deploy/deploy-store.ts)"]
        FlyProv["FlyDeployProvider (src/deploy/fly-deploy-provider.ts)"]
        DockerProv["DockerDeployProvider"]
    end

    subgraph "Natural Language Space"
        "Agent Publish Request" --> DS
        DS -->|"Persists Metadata & Versions"| DStore
        DS -->|"Dispatches Machine Provision"| FlyProv
        DS -->|"Dispatches Container"| DockerProv
    end
```
**Sources:** [src/deploy/deploy-service.ts:64-101](), [src/deploy/deploy-store.ts:8-13](), [src/deploy/fly-deploy-provider.ts:9-13]()

---

### Core Components

#### 1. Deploy Service & Providers
The `DeployService` interface defines the core lifecycle management primitives: `deploy`, `redeploy`, `rollbackDeployment`, `archiveDeployment`, and `reapIdleDeployments` [src/deploy/deploy-service.ts:64-101](). It delegates hosting duties to concrete `DeployProvider` instances. Supported providers include local Docker containers, AWS ECS Fargate, and Fly.io Machines (`FlyDeployProvider`) [src/deploy/fly-deploy-provider.ts:9-13]().

For details, see [Deploy Service & Providers](#10.1).

**Sources:** [src/deploy/deploy-service.ts:64-101](), [src/deploy/fly-deploy-provider.ts:9-13]()

#### 2. Deployment Layer & Surface Cache
Organization-specific configurations, skills, and templates are synchronized from the repository's deployment layer (`deploy/layers/<org>/`). This layer integrates with the surface cache and ambient judgment stores to track message states, channel policies, and agent evaluations across scopes.

For details, see [Deployment Layer & Surface Cache](#10.2).

**Sources:** [src/deploy/deploy-store.ts:8-13](), [test/publish-primitive.test.ts:90-114]()

---

### Deployment Lifecycle

When an agent invokes a publish action, the source files are gathered from the sandbox filesystem, archived or committed, registered in the `DeployStore`, and applied via the selected provider.

#### Deployment Lifecycle Sequence
```mermaid
sequenceDiagram
    participant Agent as "Agent Sandbox"
    participant Svc as "DeployService (src/deploy/deploy-service.ts)"
    participant Store as "DeployStore (src/deploy/deploy-store.ts)"
    participant Provider as "FlyDeployProvider (src/deploy/fly-deploy-provider.ts)"

    Agent->>Svc: deploy(DeployInput)
    Svc->>Store: create() / addVersion()
    Store-->>Svc: DeploymentVersion
    Svc->>Provider: apply(deployment, version)
    Provider-->>Svc: DeployEndpoint
    Svc-->>Agent: Reachable URL (/d/<name>/)
```
**Sources:** [src/deploy/deploy-service.ts:66-70](), [src/deploy/fly-deploy-provider.ts:3-5](), [src/deploy/deploy-store.ts:21-35]()

---

