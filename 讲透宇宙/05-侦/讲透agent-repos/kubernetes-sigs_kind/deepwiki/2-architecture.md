<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes-sigs/kind · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/cluster/doc.go](pkg/cluster/doc.go)
- [pkg/cluster/internal/providers/docker/provider.go](pkg/cluster/internal/providers/docker/provider.go)
- [pkg/cluster/internal/providers/nerdctl/provider.go](pkg/cluster/internal/providers/nerdctl/provider.go)
- [pkg/cluster/internal/providers/podman/provider.go](pkg/cluster/internal/providers/podman/provider.go)
- [pkg/cluster/internal/providers/provider.go](pkg/cluster/internal/providers/provider.go)
- [pkg/cluster/provider.go](pkg/cluster/provider.go)
- [site/content/docs/design/base-image.md](site/content/docs/design/base-image.md)
- [site/content/docs/design/initial.md](site/content/docs/design/initial.md)
- [site/content/docs/design/node-image.md](site/content/docs/design/node-image.md)
- [site/content/docs/design/principles.md](site/content/docs/design/principles.md)

</details>



This page describes the high-level architecture of KIND (Kubernetes IN Docker), explaining how the system is designed and how its major components interact.

KIND is a tool for running local Kubernetes clusters using container nodes. It enables users to create, manage, and interact with Kubernetes clusters locally by leveraging containerization technology. Unlike traditional Kubernetes deployments that run directly on virtual machines or bare metal, KIND runs Kubernetes control plane and worker nodes as containers.

## System Overview

KIND is designed with modularity in mind to support different container runtimes while maintaining a consistent user experience through a `Provider` abstraction.

```mermaid
graph TD
    User["User"]
    CLI["KIND CLI"]
    ProviderInterface["internalproviders.Provider"]
    Docker["docker.provider"]
    Podman["podman.provider"]
    Nerdctl["nerdctl.provider"]
    NodeImage["Node Image"]
    Cluster["Kubernetes Cluster"]
    
    User -->|"kind create cluster"| CLI
    CLI --> ProviderInterface
    ProviderInterface -->|"implements"| Docker
    ProviderInterface -->|"implements"| Podman
    ProviderInterface -->|"implements"| Nerdctl
    Docker & Podman & Nerdctl -->|"run containers using"| NodeImage
    Docker & Podman & Nerdctl -->|"Provision()"| Cluster
```

Sources:
- [pkg/cluster/provider.go:55-59]()
- [pkg/cluster/provider.go:117-129]()
- [pkg/cluster/internal/providers/docker/provider.go:50-53]()
- [pkg/cluster/internal/providers/podman/provider.go:52-55]()
- [site/content/docs/design/initial.md:22-30]()

## Core Components

KIND consists of several key components that work together to create and manage Kubernetes clusters:

1.  **CLI Interface**: The command-line interface that users interact with.
2.  **Provider Interface**: An abstraction layer defined in `pkg/cluster/internal/providers/provider.go` that allows KIND to work with different container runtimes.
3.  **Node Image**: A specialized container image containing systemd, containerd, and Kubernetes binaries. For details, see [Node Image Architecture](#2.1).
4.  **Cluster Provisioning**: The logic in `pkg/cluster/internal/create` that orchestrates container creation and Kubernetes initialization. For details, see [Cluster Provisioning](#2.2).
5.  **Networking**: Implementation of pod-to-pod and node-to-node communication. For details, see [Networking Implementation](#2.3).

```mermaid
flowchart TD
    subgraph "pkg/cluster/internal/create"
        Create["create.Cluster()"]
        Actions["actions.Action"]
    end

    subgraph "pkg/cluster/internal/providers"
        Interface["Provider Interface"]
        Docker["docker.NewProvider()"]
        Podman["podman.NewProvider()"]
        Nerdctl["nerdctl.NewProvider()"]
    end

    subgraph "Kubernetes Bootstrap"
        Kubeadm["kubeadminit.Action"]
        CNI["installcni.Action"]
    end

    Create -->|"calls"| Interface
    Interface -.-> Docker
    Interface -.-> Podman
    Interface -.-> Nerdctl
    Create -->|"executes"| Actions
    Actions -.-> Kubeadm
    Actions -.-> CNI
```

Sources:
- [pkg/cluster/internal/create/create.go:111-131]()
- [pkg/cluster/internal/create/actions/action.go:34-36]()
- [pkg/cluster/provider.go:185-196]()

## Node Image Architecture

The KIND node image is a specialized container image designed to run Kubernetes components. It serves as the "OS" for the cluster nodes. It includes `systemd` to manage processes like `kubelet` and `containerd`.

For deep technical details on the build process and internal structure, see [Node Image Architecture](#2.1).

Sources:
- [site/content/docs/design/initial.md:66-74]()
- [site/content/docs/design/principles.md:27-32]()

## Cluster Provisioning

Provisioning is handled by the `pkg/cluster/internal/create` package. The process starts by creating container nodes using the selected provider (Docker, Podman, or Nerdctl) and then executes a series of `Action` steps to turn those containers into a Kubernetes cluster.

| Step | Action Implementation | Description |
| :--- | :--- | :--- |
| **Node Creation** | `Provider.Provision` | Creates the actual Docker/Podman/Nerdctl containers. |
| **Config Generation** | `configaction.NewAction` | Generates `kubeadm` configuration files inside the nodes. |
| **Initialization** | `kubeadminit.NewAction` | Runs `kubeadm init` on the first control-plane node. |
| **Join** | `kubeadmjoin.NewAction` | Runs `kubeadm join` on worker and additional control-plane nodes. |

For the full lifecycle and configuration details, see [Cluster Provisioning](#2.2).

Sources:
- [pkg/cluster/internal/create/create.go:102-131]()
- [pkg/cluster/internal/create/actions/config/config.go:47-153]()
- [pkg/cluster/internal/providers/docker/provider.go:63-94]()
- [pkg/cluster/internal/providers/podman/provider.go:65-100]()
- [pkg/cluster/internal/providers/nerdctl/provider.go:85-117]()

## Provider Interface

KIND uses a provider interface to abstract away the container runtime details. This allows KIND to support multiple backends while keeping the core logic runtime-agnostic.

```mermaid
classDiagram
    class Provider {
        <<interface>>
        +Provision(status, cfg)
        +ListClusters()
        +ListNodes(cluster)
        +DeleteNodes(nodes)
        +GetAPIServerEndpoint(cluster)
        +GetAPIServerInternalEndpoint(cluster)
    }
    
    class docker_provider {
        +Provision()
        +GetAPIServerEndpoint()
    }
    
    class podman_provider {
        +Provision()
        +GetAPIServerEndpoint()
    }

    class nerdctl_provider {
        +Provision()
        +GetAPIServerEndpoint()
    }
    
    Provider <|.. docker_provider
    Provider <|.. podman_provider
    Provider <|.. nerdctl_provider
```

The provider is detected automatically using `DetectNodeProvider()` [pkg/cluster/provider.go:117]() which checks for the availability of the runtime binaries on the host.

Sources:
- [pkg/cluster/provider.go:117-129]()
- [pkg/cluster/internal/providers/provider.go:30-52]()
- [pkg/cluster/internal/providers/docker/provider.go:50-62]()
- [pkg/cluster/internal/providers/podman/provider.go:52-62]()
- [pkg/cluster/internal/providers/nerdctl/provider.go:65-77]()

## Networking Implementation

Networking in KIND ensures that the host can reach the Kubernetes API and that pods can communicate across nodes. It leverages a dedicated bridge network (usually named `kind`) and a lightweight CNI called `kindnetd`.

For details on IP families (IPv4/IPv6), subnets, and the Envoy-based load balancer, see [Networking Implementation](#2.3).

Sources:
- [pkg/cluster/internal/providers/docker/provider.go:71-79]()
- [pkg/cluster/internal/providers/podman/provider.go:77-85]()
- [pkg/cluster/internal/providers/nerdctl/provider.go:91-94]()
- [pkg/cluster/internal/create/actions/config/config.go:70-85]()

## Design Principles

The architecture follows several core principles:
- **No External State**: All state is stored in the container labels and filesystems. KIND does not manage a local database. [site/content/docs/design/principles.md:94-102]()
- **Hermeticity**: Operations should be reproducible and avoid external dependencies where possible. [site/content/docs/design/principles.md:86-92]()
- **Degrade Gracefully**: KIND attempts to fall back to alternative methods (e.g., pulling images if pre-loading fails) to ensure the cluster can still boot. [site/content/docs/design/principles.md:12-23]()

Sources:
- [site/content/docs/design/principles.md:1-110]()

---

