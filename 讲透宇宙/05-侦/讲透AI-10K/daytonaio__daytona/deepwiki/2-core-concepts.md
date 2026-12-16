<!-- source: DeepWiki mcp.deepwiki.com · repo daytonaio/daytona · page 2 Core Concepts · fetched 2026-11-19 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [PREPARING_YOUR_CHANGES.md](PREPARING_YOUR_CHANGES.md)
- [README.md](README.md)
- [apps/docs/src/assets/docs/sandbox-states.drawio.xml](apps/docs/src/assets/docs/sandbox-states.drawio.xml)
- [apps/docs/src/assets/docs/sandbox-states.svg](apps/docs/src/assets/docs/sandbox-states.svg)
- [apps/docs/src/components/SandboxDiagram.astro](apps/docs/src/components/SandboxDiagram.astro)
- [apps/docs/src/content/docs/en/sandboxes.mdx](apps/docs/src/content/docs/en/sandboxes.mdx)
- [apps/docs/src/content/docs/en/snapshots.mdx](apps/docs/src/content/docs/en/snapshots.mdx)
- [images/sandbox/Dockerfile](images/sandbox/Dockerfile)
- [images/sandbox/README.md](images/sandbox/README.md)
- [libs/sdk-python/README.md](libs/sdk-python/README.md)
- [libs/sdk-ruby/LICENSE](libs/sdk-ruby/LICENSE)
- [libs/sdk-ruby/README.md](libs/sdk-ruby/README.md)
- [libs/sdk-typescript/README.md](libs/sdk-typescript/README.md)
- [libs/sdk-typescript/package.json](libs/sdk-typescript/package.json)
- [tsconfig.base.json](tsconfig.base.json)

</details>



This page introduces the fundamental concepts and terminology used throughout Daytona. Understanding these concepts is essential for working with the platform, whether through the SDK, API, Dashboard, or CLI.

For detailed information about specific topics:
- Sandbox creation and management → [Sandboxes](#2.1)
- Snapshot creation and distribution → [Snapshots and Images](#2.2)
- Runner infrastructure → [Runners](#2.3)
- Organization setup and permissions → [Organizations and Multi-tenancy](#2.4)
- Infrastructure distribution → [Regions and Infrastructure](#2.5)

---

## Overview of Core Entities

Daytona's architecture is built around four primary concepts that work together to provide isolated execution environments:

Daytona Core Entity Relationships
```mermaid
graph TB
    subgraph "Core Concepts"
        Sandbox["Sandbox<br/>(Isolated Execution Environment)"]
        Snapshot["Snapshot<br/>(Pre-configured Template)"]
        Runner["Runner<br/>(Execution Infrastructure)"]
        Organization["Organization<br/>(Multi-tenancy Boundary)"]
    end
    
    Organization -->|"owns"| Sandbox
    Organization -->|"owns"| Snapshot
    Sandbox -->|"created from"| Snapshot
    Sandbox -->|"executes on"| Runner
    Runner -->|"hosts"| Sandbox
    Runner -->|"has cached"| Snapshot
```

**Sources**: [README.md:28-33](), [apps/docs/src/content/docs/en/sandboxes.mdx:9-17]()

---

## Sandboxes

Sandboxes are **full composable computers** that serve as isolated runtime environments for AI agents and code execution. Each sandbox is a dedicated instance with its own Linux namespaces for processes, network, and filesystem mounts.

Key characteristics:
- **Isolation**: Dedicated kernel, filesystem, and network stack [README.md:28]().
- **Resources**: Default allocation of 1 vCPU, 1GB RAM, and 3GiB disk, scalable up to 4 vCPUs and 8GB RAM for standard organizations [apps/docs/src/content/docs/en/sandboxes.mdx:11]().
- **GPU Support**: Specialized GPU sandboxes (e.g., `daytona-gpu`) support up to 16 vCPUs and 192GB RAM for model inference and CUDA workloads [apps/docs/src/content/docs/en/sandboxes.mdx:118-121]().
- **Performance**: Capable of spinning up in under 90ms [README.md:30]().
- **Runtime Support**: Native support for Python, TypeScript, and JavaScript [apps/docs/src/content/docs/en/sandboxes.mdx:9]().

For details, see [Sandboxes](#2.1).

**Sources**: [README.md:28-30](), [apps/docs/src/content/docs/en/sandboxes.mdx:9-17](), [apps/docs/src/content/docs/en/sandboxes.mdx:118-121]()

---

## Snapshots and Images

Snapshots are reusable sandbox templates built from Docker or OCI compatible images. They capture the base operating system, language runtimes, and system packages required for a consistent environment [apps/docs/src/content/docs/en/snapshots.mdx:9-11]().

- **Declarative Builder**: Allows defining environments programmatically via SDK rather than manual Dockerfile management [README.md:32](), [apps/docs/src/content/docs/en/snapshots.mdx:27]().
- **OCI Compatibility**: Snapshots can be created from public images (e.g., `python:3.12`), local images, or private registries [apps/docs/src/content/docs/en/snapshots.mdx:24-26]().
- **Default Image**: Daytona provides a default image containing popular AI libraries like `langchain`, `pydantic-ai`, `torch`, and `transformers` [images/sandbox/Dockerfile:48-75]().

For details, see [Snapshots and Images](#2.2).

**Sources**: [README.md:30-32](), [apps/docs/src/content/docs/en/snapshots.mdx:9-27](), [images/sandbox/Dockerfile:48-75]()

---

## Runners

Runners are the compute nodes that power Daytona's compute plane. They are responsible for the actual execution and lifecycle management of sandbox containers.

- **Responsibilities**: Creating, starting, stopping, and managing the Docker containers that host sandboxes [README.md:61]().
- **Scaling**: Runners handle massive parallelization of workloads and manage unlimited persistence for stateful agent operations [README.md:30]().
- **Execution Model**: Runners host the `daemon` process inside the sandbox, which acts as the code execution agent [README.md:69]().

For details, see [Runners](#2.3).

**Sources**: [README.md:30-69]()

---

## Organizations and Multi-tenancy

Daytona implements a strict multi-tenant architecture where organizations serve as the primary boundary for resource isolation and governance [README.md:38]().

- **Ownership**: Every sandbox and snapshot belongs to an organization.
- **Governance**: Organizations manage members, roles, API keys, and resource quotas [README.md:44-54]().
- **Isolation**: Organizations provide operational controls for standardizing Daytona usage across teams [README.md:38]().

For details, see [Organizations and Multi-tenancy](#2.4).

**Sources**: [README.md:38-54]()

---

## Regions and Infrastructure

Infrastructure is distributed across geographic regions to provide low-latency access and meet data residency requirements.

- **Targeting**: Users can specify a `target` region (e.g., `us-east-1`, `eu`) when initializing the SDK or creating sandboxes [libs/sdk-python/README.md:25](), [apps/docs/src/content/docs/en/sandboxes.mdx:135]().
- **Resource Distribution**: Specific resources, such as GPU sandboxes, may be restricted to certain regions like `us-east-1` [apps/docs/src/content/docs/en/sandboxes.mdx:126]().

For details, see [Regions and Infrastructure](#2.5).

**Sources**: [libs/sdk-python/README.md:25](), [apps/docs/src/content/docs/en/sandboxes.mdx:126-135]()

---

## Conceptual Entity Mapping

The following diagrams bridge natural language concepts to the primary components and entities found in the codebase.

Code Plane Distribution
```mermaid
graph LR
    subgraph "Interface Plane"
        SDK["SDK (libs/sdk-*)"]
        CLI["CLI (apps/cli)"]
    end

    subgraph "Control Plane"
        API["API Server (apps/api)"]
    end

    subgraph "Compute Plane"
        Runner["Runner (apps/runner)"]
        Daemon["Sandbox Daemon (apps/daemon)"]
    end

    SDK -- "REST API" --> API
    CLI -- "REST API" --> API
    API -- "Orchestrates" --> Runner
    Runner -- "Manages" --> Daemon
```

**Sources**: [README.md:55-69]()

System Entity Map
| Concept | Code Entity / Service | Responsibility |
| :--- | :--- | :--- |
| **Sandbox** | `Sandbox` (SDK Type) | Programmatic interface for environment operations [libs/sdk-python/README.md:50]() |
| **Snapshot** | `Snapshot` (SDK Type) | Reusable environment template [libs/sdk-python/README.md:89]() |
| **Daemon** | `daemon` (App) | Code execution agent running inside sandboxes [README.md:69]() |
| **API** | `api` (NestJS App) | Primary entry point for platform operations [README.md:67]() |

**Sources**: [README.md:67-69](), [libs/sdk-python/README.md:50-89]()

---

