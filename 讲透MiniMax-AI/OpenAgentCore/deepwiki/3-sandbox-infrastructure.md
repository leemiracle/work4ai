<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/OpenAgentCore · page 3 Sandbox Infrastructure · fetched 2026-12-14 -->

# Sandbox Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/e2e/sandbox-lifecycle.spec.ts](apps/web/e2e/sandbox-lifecycle.spec.ts)
- [apps/web/src/i18n/locales/zh-CN/sandbox.ts](apps/web/src/i18n/locales/zh-CN/sandbox.ts)
- [contracts/agents-api/sandbox-deployment.md](contracts/agents-api/sandbox-deployment.md)
- [contracts/agents-api/zh/sandbox-deployment.md](contracts/agents-api/zh/sandbox-deployment.md)
- [docs/getting-started/nodes.md](docs/getting-started/nodes.md)
- [docs/sandbox-provider.md](docs/sandbox-provider.md)
- [docs/zh/getting-started/nodes.md](docs/zh/getting-started/nodes.md)
- [docs/zh/sandbox-provider.md](docs/zh/sandbox-provider.md)
- [services/core/internal/deployment/allocations.go](services/core/internal/deployment/allocations.go)
- [services/core/internal/deployment/allocations_test.go](services/core/internal/deployment/allocations_test.go)
- [services/core/internal/deployment/suspension_pressure.go](services/core/internal/deployment/suspension_pressure.go)
- [services/core/internal/execution/runtime_compute.go](services/core/internal/execution/runtime_compute.go)
- [services/core/internal/execution/runtime_lost_compute_test.go](services/core/internal/execution/runtime_lost_compute_test.go)
- [services/core/internal/execution/runtime_replacement_test.go](services/core/internal/execution/runtime_replacement_test.go)
- [services/core/internal/persistence/postgres/deploymentpg/retention_pressure_test.go](services/core/internal/persistence/postgres/deploymentpg/retention_pressure_test.go)
- [services/core/internal/persistence/postgres/deploymentpg/suspension_pressure_test.go](services/core/internal/persistence/postgres/deploymentpg/suspension_pressure_test.go)
- [services/core/internal/sandbox/sandbox_provider.go](services/core/internal/sandbox/sandbox_provider.go)

</details>



The Sandbox Infrastructure is responsible for providing and managing the isolated execution environments (sandboxes) where agent turns are executed. This involves a flexible system of pluggable sandbox providers, node management for self-hosted environments, and robust capacity management. This page provides a high-level overview of these components and their interrelationships.

## Sandbox Provider Protocol

The Sandbox Provider Protocol defines the interface that OpenAgentCore uses to interact with various sandbox environments. This protocol is implemented by different providers, allowing OpenAgentCore to support diverse execution backends like `microsandbox`, Docker, and E2B. The core of this protocol is the `SandboxProvider` interface [services/core/internal/sandbox/sandbox_provider.go]() and the `ConfigurationAdapter` [docs/sandbox-provider.md:28-30]().

Providers handle the lifecycle of an "Allocation," which represents a Core-owned compute lease for an Environment [docs/sandbox-provider.md:11](). This includes creating, observing, renewing, and killing compute instances. The protocol also defines mechanisms for suspension pressure, snapshot identity management, and recovery from lost compute.

For details, see [Sandbox Provider Protocol](#3.1).

Sources:
- [docs/sandbox-provider.md]()
- [services/core/internal/sandbox/sandbox_provider.go]()

## Nodes: Enrollment, Generations, and Rollout

Nodes are Linux hosts that run sandboxes for Core-hosted Sessions when using `microsandbox` or Docker as the backend [docs/getting-started/nodes.md:5](). E2B does not require nodes. Nodes are enrolled with OpenAgentCore using one-time enrollment tokens [docs/getting-started/nodes.md:27-30](). The `oac-node` CLI tool facilitates this enrollment process, downloading necessary files and setting up the node service [docs/getting-started/nodes.md:30-32]().

Nodes operate with "generations" of the Runtime, ensuring that updates to the sandbox configuration or Runtime images are rolled out safely. This involves generation fencing, readiness diagnostics, and mechanisms for deployment resets [docs/getting-started/nodes.md:101-106]().

### Node Enrollment and Lifecycle

```mermaid
graph TD
    A["Operator in Web Console"] --> B{{"POST /core/v1/sandbox/enrollment-tokens"}};
    B --> C["Core Service"];
    C --> D["Enrollment Token (one-time)"];
    D --> E["Operator runs 'oac-node' CLI on Host"];
    E --> F["Node Installer Payload Download"];
    F --> G["Node Registers with Core"];
    G --> H["Node Connects to Core"];
    H --> I["Node Becomes Ready"];
    I --> J["Core Allocates Sandboxes to Node"];

    subgraph Node Host
        E -- "Downloads & Executes" --> F;
        F -- "Sets up 'oac-node' service" --> G;
        G -- "Communicates with Core" --> H;
        H -- "Reports Readiness" --> I;
    end

    subgraph Core Service
        B;
        C;
        J;
    end
```
Sources:
- [docs/getting-started/nodes.md]()
- [contracts/agents-api/sandbox-deployment.md]()

### Sandbox Deployment and Node Interaction

```mermaid
graph TD
    A[Core Service] --> B{{"POST /core/v1/sandbox/deployment"}};
    B --> C[Deployment Configuration (DB)];
    C --> D[Node Enrollment];
    D --> E[Node (oac-node service)];
    E --> F[Sandbox Provider (e.g., microsandbox)];
    F --> G[Sandbox Environment];
    G --> H[Runtime Daemon];
    H --> A;

    subgraph Deployment Configuration
        C -- "Specifies Provider, Resources, Runtime" --> E;
    end

    subgraph Node Lifecycle
        E -- "Prepares Runtime Generations" --> F;
        F -- "Creates/Manages Sandboxes" --> G;
        G -- "Executes Agent Turns" --> H;
        H -- "Communicates via Core-Runtime Protocol" --> A;
    end

    subgraph Core API Routes
        A -- "GET /core/v1/sandbox/deployment" --> C;
        A -- "PATCH /core/v1/sandbox/deployment" --> C;
        A -- "POST /core/v1/sandbox/deployment/reset" --> C;
        A -- "POST /core/v1/sandbox/enrollment-tokens" --> D;
        A -- "GET /core/v1/sandbox/nodes" --> E;
        A -- "PATCH /core/v1/sandbox/nodes/{node_id}" --> E;
    end
```
Sources:
- [contracts/agents-api/sandbox-deployment.md]()
- [docs/getting-started/nodes.md]()

For details, see [Nodes: Enrollment, Generations, and Rollout](#3.2).

Sources:
- [docs/getting-started/nodes.md]()
- [contracts/agents-api/sandbox-deployment.md]()

## Workspace Storage

Workspace storage deals with how the filesystem for each sandbox environment is managed. OpenAgentCore supports various workspace filesystem adapters, allowing for flexible storage configurations. This includes modes like NFS/XFS quota management and the ability to configure independent workspace storage [docs/getting-started/nodes.md:19]().

The workspace storage configuration is part of the overall sandbox deployment and is communicated to nodes during their binding process. This ensures that sandboxes have access to their persistent workspace data, which is crucial for agent operations.

For details, see [Workspace Storage](#3.3).

Sources:
- [docs/getting-started/nodes.md]()

---

