# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [OWNERS](OWNERS)
- [README.md](README.md)
- [SECURITY_CONTACTS](SECURITY_CONTACTS)
- [cmd/kind/app/main.go](cmd/kind/app/main.go)
- [cmd/kind/app/main_test.go](cmd/kind/app/main_test.go)
- [code-of-conduct.md](code-of-conduct.md)
- [logo/LICENSE](logo/LICENSE)
- [logo/logo.png](logo/logo.png)
- [logo/logo.svg](logo/logo.svg)
- [main.go](main.go)
- [pkg/cmd/kind/root.go](pkg/cmd/kind/root.go)
- [pkg/cmd/logger.go](pkg/cmd/logger.go)
- [site/config.toml](site/config.toml)
- [site/content/_index.md](site/content/_index.md)
- [site/content/docs/user/quick-start.md](site/content/docs/user/quick-start.md)

</details>



KIND (Kubernetes IN Docker) is a tool for running local Kubernetes clusters using Docker container "nodes". It was primarily designed for testing Kubernetes itself but has evolved to support local development and continuous integration (CI) workflows. KIND creates Kubernetes clusters by running the necessary components inside Docker containers that simulate nodes, offering a lightweight and portable solution for local Kubernetes development. [README.md:5-7](), [site/content/_index.md:6-8]()

## Purpose and Key Features

KIND provides developers with a fast, lightweight, and reproducible way to run Kubernetes clusters locally. Its primary goals are:

1.  **Local Kubernetes testing environment**: Run conformant Kubernetes clusters locally for development and testing without requiring a cloud provider or physical infrastructure. [README.md:6-7]()
2.  **Kubernetes development and testing**: Support the development of Kubernetes itself, enabling contributors to test changes easily. [README.md:6-7]()
3.  **Local CI/CD pipelines**: Provide a reliable environment for testing applications against a real Kubernetes cluster. [README.md:6-7]()

Key features include:
*   **Multi-node and HA support**: Supports multi-node (including High Availability) clusters. [README.md:133-133](), [site/content/_index.md:82-82]()
*   **Build from Source**: Supports building Kubernetes release builds from source using make, bash, or docker. [README.md:134-135](), [site/content/_index.md:83-85]()
*   **Cross-platform**: Supports Linux, macOS, and Windows. [README.md:136-136](), [site/content/_index.md:86-86]()
*   **Certified**: CNCF certified conformant Kubernetes installer. [README.md:137-137](), [site/content/_index.md:87-87]()
*   **Runtime Flexibility**: Works with Docker, Podman, or nerdctl. [README.md:8-8](), [site/content/_index.md:9-9]()

Sources: [README.md:4-15](), [site/content/_index.md:6-18](), [README.md:131-137](), [site/content/_index.md:80-87]()

## System Architecture Overview

KIND consists of several interacting components: Go packages for logic, a CLI for user interaction, and specialized Docker images. [README.md:12-16](), [site/content/_index.md:13-18]()

### Component Relationship
The following diagram maps CLI commands to the underlying Go packages and runtime entities.

```mermaid
graph TD
    subgraph "CLI Layer [pkg/cmd/kind]"
        ROOT["kind (root)"]
        CREATE["create.NewCommand"]
        BUILD["build.NewCommand"]
    end
    
    subgraph "Logic Layer [pkg/cluster]"
        CTX["cluster.Context"]
        PROV["cluster.Provider"]
    end
    
    subgraph "Build Layer [pkg/build]"
        NODE_BUILD["nodeimage.Build"]
    end
    
    subgraph "Container Runtime Space"
        DOCKER["Docker/Podman/Nerdctl Engine"]
        NODE_CONT["Container 'Node'"]
    end

    ROOT --> CREATE
    ROOT --> BUILD
    CREATE --> CTX
    CTX --> PROV
    PROV --> DOCKER
    DOCKER --> NODE_CONT
    BUILD --> NODE_BUILD
    NODE_BUILD --> DOCKER
```
Sources: [README.md:12-16](), [site/content/_index.md:13-18](), [pkg/cmd/kind/root.go:43-82](), [pkg/cmd/kind/create/create.go:1-30](), [pkg/cmd/kind/build/build.go:1-30]()

## How KIND Works

KIND bootstraps each "node" (container) using `kubeadm`. [README.md:18-18](), [site/content/_index.md:20-20]()

### Creation Workflow
The following sequence illustrates the data flow from a user command to a running cluster, specifically highlighting the interaction between the `kind` CLI and the container runtime.

```mermaid
sequenceDiagram
    participant User
    participant Main as "app.Main (cmd/kind/app/main.go)"
    participant CLI as "kind.NewCommand (pkg/cmd/kind/root.go)"
    participant Provider as "Provider (Docker/Podman/Nerdctl)"
    participant Container as "Node Container (systemd)"
    participant Kubeadm as "kubeadm (inside container)"
    
    User->>Main: kind create cluster
    Main->>CLI: Execute()
    CLI->>Provider: Pull/Check kindest/node image
    CLI->>Provider: Run container with systemd enabled
    Provider->>Container: Start Container
    CLI->>Container: Signal setup (mounts, sysctls)
    CLI->>Kubeadm: Run kubeadm init/join
    Kubeadm-->>Container: Start Kubelet/Control Plane
    CLI->>User: Export Kubeconfig
```
Sources: [README.md:18-18](), [site/content/docs/user/quick-start.md:145-170](), [cmd/kind/app/main.go:35-59](), [pkg/cmd/kind/root.go:43-82]()

## Node Image Architecture

KIND nodes are Docker containers running specialized images (hosted at `kindest/node`) written to run `systemd`, `containerd`, and Kubernetes components. [README.md:15-15](), [site/content/docs/user/quick-start.md:149-152]()

| Component | Role in KIND Node |
|-----------|-------------------|
| `systemd` | Init system to manage kubelet and containerd services. |
| `containerd` | The CRI runtime inside the node container to run pods. |
| `kubeadm` | Used to bootstrap the Kubernetes control plane and join nodes. |
| `kubelet` | The primary node agent. |

Sources: [README.md:15-18](), [site/content/docs/user/quick-start.md:149-151]()

## Getting Started

### Installation
Users can install KIND via release binaries, package managers, or from source. [site/content/docs/user/quick-start.md:16-30]()

*   **Binary**: Download from the releases page and move to `$PATH`. [site/content/docs/user/quick-start.md:30-35](), [README.md:37-41]()
*   **Go Install**: `go install sigs.k8s.io/kind@v0.32.0`. [README.md:26-26](), [site/content/docs/user/quick-start.md:89-89]()
*   **Make**: Build reproducibly with `make build`. [README.md:35-35](), [site/content/docs/user/quick-start.md:72-81]()

### Basic Usage
```bash
# Create a cluster
kind create cluster

# Create with a specific image (Kubernetes version)
kind create cluster --image kindest/node:v1.31.0

# Delete a cluster
kind delete cluster
```
Sources: [site/content/docs/user/quick-start.md:145-169](), [README.md:89-97](), [site/content/_index.md:34-44]()

## Versioning and Releases

KIND follows semantic versioning. The CLI includes a `version` command to check the current build. [pkg/cmd/kind/root.go:79-79](), [site/content/docs/user/quick-start.md:151-151]()

Stable releases (e.g., v0.32.0) are recommended for CI usage. [site/content/docs/user/quick-start.md:26-27](), [site/config.toml:70-70]()

```mermaid
graph LR
    subgraph "CLI Root [pkg/cmd/kind/root.go]"
        ROOT_CMD["NewCommand"]
    end
    subgraph "Version Command [pkg/cmd/kind/version/version.go]"
        V_CMD["NewCommand"]
        V_FUNC["Version()"]
    end

    ROOT_CMD --> V_CMD
    V_CMD --> V_FUNC
```
Sources: [pkg/cmd/kind/root.go:79-79](), [pkg/cmd/kind/version/version.go:1-35]()

## Community and Support

KIND is a Kubernetes SIG-Testing project. [README.md:118-118](), [site/content/_index.md:67-67]()

*   **Maintainers**: Current maintainers include `@aojea`, `@BenTheElder`, and `@stmcginnis`. [README.md:120-121](), [OWNERS:4-10](), [site/content/_index.md:69-70]()
*   **Slack**: `#kind` channel on Kubernetes Slack. [README.md:116-116](), [site/content/_index.md:65-65]()
*   **Issues**: [GitHub Issue Tracker](https://github.com/kubernetes-sigs/kind/issues). [README.md:117-117](), [site/content/_index.md:66-66]()

Sources: [README.md:111-129](), [OWNERS:1-14](), [site/content/_index.md:60-78]()

---

# Page: Architecture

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

# Page: Node Image Architecture

# Node Image Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [images/base/Dockerfile](images/base/Dockerfile)
- [images/base/Makefile](images/base/Makefile)
- [images/base/README.md](images/base/README.md)
- [images/base/files/LICENSES/README.txt](images/base/files/LICENSES/README.txt)
- [images/base/files/etc/containerd/config.toml](images/base/files/etc/containerd/config.toml)
- [images/base/files/etc/crictl.yaml](images/base/files/etc/crictl.yaml)
- [images/base/files/etc/default/kubelet](images/base/files/etc/default/kubelet)
- [images/base/files/etc/sysctl.d/10-network-magic.conf](images/base/files/etc/sysctl.d/10-network-magic.conf)
- [images/base/files/etc/sysctl.d/10-network-security.conf](images/base/files/etc/sysctl.d/10-network-security.conf)
- [images/base/files/etc/systemd/system/containerd.service](images/base/files/etc/systemd/system/containerd.service)
- [images/base/files/etc/systemd/system/kubelet.service](images/base/files/etc/systemd/system/kubelet.service)
- [images/base/files/etc/systemd/system/kubelet.service.d/10-kubeadm.conf](images/base/files/etc/systemd/system/kubelet.service.d/10-kubeadm.conf)
- [images/base/files/etc/systemd/system/kubelet.service.d/11-kind.conf](images/base/files/etc/systemd/system/kubelet.service.d/11-kind.conf)
- [images/base/files/etc/systemd/system/kubelet.slice](images/base/files/etc/systemd/system/kubelet.slice)
- [images/base/files/etc/systemd/system/undo-mount-hacks.service](images/base/files/etc/systemd/system/undo-mount-hacks.service)
- [images/base/files/kind/README.txt](images/base/files/kind/README.txt)
- [images/base/files/kind/bin/create-kubelet-cgroup-v2.sh](images/base/files/kind/bin/create-kubelet-cgroup-v2.sh)
- [images/base/files/kind/bin/mount-product-files.sh](images/base/files/kind/bin/mount-product-files.sh)
- [images/base/files/kind/bin/undo-mount-hacks.sh](images/base/files/kind/bin/undo-mount-hacks.sh)
- [images/base/files/usr/local/bin/clean-install](images/base/files/usr/local/bin/clean-install)
- [images/base/files/usr/local/bin/entrypoint](images/base/files/usr/local/bin/entrypoint)
- [images/base/scripts/third_party/gimme/LICENSE](images/base/scripts/third_party/gimme/LICENSE)
- [images/base/scripts/third_party/gimme/README.md](images/base/scripts/third_party/gimme/README.md)
- [images/base/scripts/third_party/gimme/gimme](images/base/scripts/third_party/gimme/gimme)
- [images/local-path-helper/Dockerfile](images/local-path-helper/Dockerfile)
- [images/local-path-helper/Makefile](images/local-path-helper/Makefile)
- [images/local-path-helper/README.md](images/local-path-helper/README.md)
- [images/local-path-helper/stage-binary-and-deps.sh](images/local-path-helper/stage-binary-and-deps.sh)
- [images/local-path-provisioner/Dockerfile](images/local-path-provisioner/Dockerfile)
- [images/local-path-provisioner/Makefile](images/local-path-provisioner/Makefile)
- [images/local-path-provisioner/README.md](images/local-path-provisioner/README.md)
- [images/node/README.md](images/node/README.md)
- [pkg/apis/config/defaults/image.go](pkg/apis/config/defaults/image.go)
- [pkg/build/nodeimage/const.go](pkg/build/nodeimage/const.go)
- [pkg/build/nodeimage/const_cni.go](pkg/build/nodeimage/const_cni.go)
- [pkg/build/nodeimage/const_storage.go](pkg/build/nodeimage/const_storage.go)
- [pkg/build/nodeimage/defaults.go](pkg/build/nodeimage/defaults.go)
- [pkg/build/nodeimage/doc.go](pkg/build/nodeimage/doc.go)
- [pkg/build/nodeimage/helpers.go](pkg/build/nodeimage/helpers.go)

</details>



This document describes the architecture of KIND node images, how they are built, and their internal structure. A node image in KIND is a Docker container image that contains all the components necessary to run a Kubernetes node. These node images are used as the building blocks when creating a Kubernetes cluster with KIND.

## Overview

KIND uses specially crafted container images that can run both a container runtime and Kubernetes components inside a Docker container. This is achieved through a multi-stage build process resulting in a container image based on Debian that can run systemd, containerd, and Kubernetes components.

```mermaid
flowchart TD
    subgraph "KIND Node Image"
        direction TB
        base["Base Image (Debian)"]
        systemd["systemd"]
        containerd["containerd + runc"]
        kube["Kubernetes Components"]
        cni["CNI (kindnetd)"]
        storage["Storage (local-path-provisioner)"]
        
        base --> systemd
        base --> containerd
        base --> kube
        kube --> cni
        kube --> storage
    end
    
    subgraph "Runtime"
        docker["Docker/Podman/Nerdctl Host"]
    end
    
    docker --- "KIND Node Image"
```

Sources: [images/base/Dockerfile:23-24](), [images/base/Dockerfile:47-58](), [images/node/README.md:8-11]()

## Base Image Components

The KIND node image is built on a Debian base image and includes several key components:

1.  **System and Container Runtime**:
    *   `systemd` as the init system [images/base/Dockerfile:76-76]()
    *   `containerd` as the container runtime [images/base/Dockerfile:125-140]()
    *   `runc` for running containers [images/base/Dockerfile:143-154]()
    *   `crictl` for CRI interaction [images/base/Dockerfile:157-168]()
    *   `fuse-overlayfs` for improved container filesystem performance in rootless mode [images/base/Dockerfile:78-78]()

2.  **Kubernetes Components**:
    *   `kubelet`, `kubeadm`, and `kubectl` binaries [images/node/README.md:9-9]()
    *   Pre-pulled Kubernetes component images stored in `/kind/images/` [images/node/README.md:10-10]()

3.  **Networking**:
    *   `kindnetd` as the default CNI provider [pkg/build/nodeimage/const_cni.go:23-25]()
    *   `iptables`, `nftables`, and `iproute2` for network rules [images/base/Dockerfile:77-77]()

4.  **Storage**:
    *   `local-path-provisioner` for PersistentVolumes [pkg/build/nodeimage/const_storage.go:29-31]()

```mermaid
flowchart TD
    subgraph "Base Image Layers [images/base/Dockerfile]"
        direction TB
        debian["Debian trixie-slim"]
        sys_pkg["System Packages\n(systemd, iptables, kmod)"]
        cri["Container Runtime\n(containerd, runc, crictl)"]
        cni["CNI Plugins"]
        k8s["Kubernetes Binaries"]
        config["Configuration Files"]
    end
    
    debian --> sys_pkg
    sys_pkg --> cri
    cri --> cni
    cni --> k8s
    k8s --> config
```

Sources: [images/base/Dockerfile:23-42](), [images/base/Dockerfile:73-90](), [images/base/Dockerfile:125-180]()

## Node Image Build Process

The KIND node image is built using a multi-stage process. While the base image is built via a standard Dockerfile, the final node image is often built programmatically using Docker `run`, `exec`, and `commit` for performance reasons when handling large Kubernetes artifacts.

### Build Logic and Entrypoint

The node image includes a specialized `entrypoint` script that handles environment detection (such as User Namespaces/Rootless mode) and runtime configuration.

| Function/Entity | Location | Description |
| :--- | :--- | :--- |
| `entrypoint` | [images/base/files/usr/local/bin/entrypoint:1-1]() | Main script that initializes the node container. |
| `validate_userns` | [images/base/files/usr/local/bin/entrypoint:51-71]() | Checks for required cgroup delegation in rootless mode. |
| `configure_containerd` | [images/base/files/usr/local/bin/entrypoint:113-148]() | Auto-selects snapshotter (e.g., `fuse-overlayfs` vs `overlayfs`). |
| `fix_mount` | [images/base/files/usr/local/bin/entrypoint:160-192]() | Remounts `/sys` read-only and handles mount permissions. |

```mermaid
sequenceDiagram
    participant Host as "Docker Host"
    participant Entry as "entrypoint [bin/entrypoint]"
    participant Sysd as "systemd [/sbin/init]"
    
    Host->>Entry: Start Container
    Entry->>Entry: validate_userns()
    Entry->>Entry: configure_containerd()
    Entry->>Entry: fix_mount()
    Entry->>Sysd: exec /sbin/init
    Sysd->>Sysd: Start kubelet.service
    Sysd->>Sysd: Start containerd.service
```

Sources: [images/base/files/usr/local/bin/entrypoint:1-192](), [images/base/Dockerfile:90-97]()

## Containerd and Container Runtime

The container runtime is configured to support Kubernetes requirements within a containerized environment.

*   **Snapshotters**: Defaults to `overlayfs`, but the `entrypoint` can switch it to `native` (for ZFS) or `fuse-overlayfs` (for rootless/UserNS) [images/base/files/usr/local/bin/entrypoint:113-131]().
*   **Cgroups**: Explicitly configured to use `SystemdCgroup = true` [images/base/files/etc/containerd/config.toml:24-24]().
*   **Sandbox**: Uses a fixed sandbox (pause) image [images/base/files/etc/containerd/config.toml:37-37]().

Sources: [images/base/files/etc/containerd/config.toml:1-43](), [images/base/files/usr/local/bin/entrypoint:113-148]()

## Kubernetes Service Integration

Kubernetes components are managed by `systemd` inside the node container.

*   **Kubelet Service**: Defined in `kubelet.service`, it depends on a configuration file at `/var/lib/kubelet/config.yaml` [images/base/files/etc/systemd/system/kubelet.service:10-10]().
*   **Kubeadm Drop-ins**: Standard kubeadm configurations are provided in `10-kubeadm.conf` [images/base/files/etc/systemd/system/kubelet.service.d/10-kubeadm.conf:1-1]().
*   **KIND Specifics**: Additional flags are provided via `11-kind.conf` [images/base/files/etc/systemd/system/kubelet.service.d/11-kind.conf:1-1]().

Sources: [images/base/files/etc/systemd/system/kubelet.service:1-26](), [images/base/Dockerfile:94-95]()

## Default Image Specifications

KIND maintains a set of default images and versions for its components to ensure compatibility.

| Component | Code Identifier | Default Value / Path |
| :--- | :--- | :--- |
| Base Image | `DefaultBaseImage` | `docker.io/kindest/base:v20260601-995e8fa5` [pkg/build/nodeimage/defaults.go:25]() |
| Node Image | `Image` | `kindest/node:v1.36.1@sha256:3489...` [pkg/apis/config/defaults/image.go:21]() |
| kindnetd | `kindnetdImage` | `docker.io/kindest/kindnetd:v20260528-9350166c` [pkg/build/nodeimage/const_cni.go:23]() |
| Storage | `storageProvisionerImage` | `docker.io/kindest/local-path-provisioner:v20260521-9fb22683` [pkg/build/nodeimage/const_storage.go:29]() |

Sources: [pkg/build/nodeimage/defaults.go:19-25](), [pkg/apis/config/defaults/image.go:1-21](), [pkg/build/nodeimage/const_cni.go:23-25](), [pkg/build/nodeimage/const_storage.go:29-31]()

---

# Page: Cluster Provisioning

# Cluster Provisioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/build/nodeimage/internal/kube/builder_docker.go](pkg/build/nodeimage/internal/kube/builder_docker.go)
- [pkg/cluster/constants/constants.go](pkg/cluster/constants/constants.go)
- [pkg/cluster/internal/create/actions/action.go](pkg/cluster/internal/create/actions/action.go)
- [pkg/cluster/internal/create/actions/config/config.go](pkg/cluster/internal/create/actions/config/config.go)
- [pkg/cluster/internal/create/actions/kubeadminit/init.go](pkg/cluster/internal/create/actions/kubeadminit/init.go)
- [pkg/cluster/internal/create/actions/kubeadmjoin/join.go](pkg/cluster/internal/create/actions/kubeadmjoin/join.go)
- [pkg/cluster/internal/create/actions/loadbalancer/loadbalancer.go](pkg/cluster/internal/create/actions/loadbalancer/loadbalancer.go)
- [pkg/cluster/internal/create/actions/waitforready/waitforready.go](pkg/cluster/internal/create/actions/waitforready/waitforready.go)
- [pkg/cluster/internal/create/create.go](pkg/cluster/internal/create/create.go)
- [pkg/cluster/internal/delete/delete.go](pkg/cluster/internal/delete/delete.go)
- [pkg/cluster/internal/kubeadm/config.go](pkg/cluster/internal/kubeadm/config.go)
- [pkg/cluster/internal/kubeconfig/internal/kubeconfig/merge.go](pkg/cluster/internal/kubeconfig/internal/kubeconfig/merge.go)
- [pkg/cluster/internal/kubeconfig/internal/kubeconfig/merge_test.go](pkg/cluster/internal/kubeconfig/internal/kubeconfig/merge_test.go)
- [pkg/cluster/internal/kubeconfig/internal/kubeconfig/paths.go](pkg/cluster/internal/kubeconfig/internal/kubeconfig/paths.go)
- [pkg/cluster/internal/kubeconfig/internal/kubeconfig/paths_test.go](pkg/cluster/internal/kubeconfig/internal/kubeconfig/paths_test.go)
- [pkg/cluster/internal/kubeconfig/internal/kubeconfig/remove_test.go](pkg/cluster/internal/kubeconfig/internal/kubeconfig/remove_test.go)
- [pkg/cluster/internal/kubeconfig/internal/kubeconfig/write.go](pkg/cluster/internal/kubeconfig/internal/kubeconfig/write.go)
- [pkg/cluster/internal/kubeconfig/internal/kubeconfig/write_test.go](pkg/cluster/internal/kubeconfig/internal/kubeconfig/write_test.go)
- [pkg/cluster/internal/kubeconfig/kubeconfig.go](pkg/cluster/internal/kubeconfig/kubeconfig.go)
- [pkg/cluster/internal/loadbalancer/config.go](pkg/cluster/internal/loadbalancer/config.go)
- [pkg/cluster/internal/loadbalancer/config_test.go](pkg/cluster/internal/loadbalancer/config_test.go)
- [pkg/cluster/internal/loadbalancer/const.go](pkg/cluster/internal/loadbalancer/const.go)
- [pkg/cluster/internal/loadbalancer/doc.go](pkg/cluster/internal/loadbalancer/doc.go)
- [pkg/cluster/internal/logs/logs.go](pkg/cluster/internal/logs/logs.go)
- [pkg/cluster/internal/providers/common/cgroups.go](pkg/cluster/internal/providers/common/cgroups.go)
- [pkg/cluster/internal/providers/common/doc.go](pkg/cluster/internal/providers/common/doc.go)
- [pkg/cluster/internal/providers/common/getport.go](pkg/cluster/internal/providers/common/getport.go)
- [pkg/cluster/internal/providers/common/getport_test.go](pkg/cluster/internal/providers/common/getport_test.go)
- [pkg/cluster/internal/providers/common/images.go](pkg/cluster/internal/providers/common/images.go)
- [pkg/cluster/internal/providers/common/images_test.go](pkg/cluster/internal/providers/common/images_test.go)
- [pkg/cluster/internal/providers/common/logs.go](pkg/cluster/internal/providers/common/logs.go)
- [pkg/cluster/internal/providers/common/namer.go](pkg/cluster/internal/providers/common/namer.go)
- [pkg/cluster/internal/providers/common/namer_test.go](pkg/cluster/internal/providers/common/namer_test.go)
- [pkg/cluster/internal/providers/docker/constants.go](pkg/cluster/internal/providers/docker/constants.go)
- [pkg/cluster/internal/providers/docker/node.go](pkg/cluster/internal/providers/docker/node.go)
- [pkg/cluster/internal/providers/docker/provision.go](pkg/cluster/internal/providers/docker/provision.go)
- [pkg/cluster/internal/providers/docker/util.go](pkg/cluster/internal/providers/docker/util.go)
- [pkg/cluster/internal/providers/nerdctl/constants.go](pkg/cluster/internal/providers/nerdctl/constants.go)
- [pkg/cluster/internal/providers/nerdctl/node.go](pkg/cluster/internal/providers/nerdctl/node.go)
- [pkg/cluster/internal/providers/nerdctl/provision.go](pkg/cluster/internal/providers/nerdctl/provision.go)
- [pkg/cluster/internal/providers/podman/constants.go](pkg/cluster/internal/providers/podman/constants.go)
- [pkg/cluster/internal/providers/podman/node.go](pkg/cluster/internal/providers/podman/node.go)
- [pkg/cluster/internal/providers/podman/provision.go](pkg/cluster/internal/providers/podman/provision.go)
- [pkg/cluster/internal/providers/podman/util.go](pkg/cluster/internal/providers/podman/util.go)
- [pkg/cluster/nodeutils/util.go](pkg/cluster/nodeutils/util.go)
- [pkg/cluster/nodeutils/util_test.go](pkg/cluster/nodeutils/util_test.go)
- [pkg/errors/aggregate.go](pkg/errors/aggregate.go)
- [pkg/errors/aggregate_forked.go](pkg/errors/aggregate_forked.go)
- [pkg/errors/doc.go](pkg/errors/doc.go)
- [pkg/errors/errors.go](pkg/errors/errors.go)
- [pkg/exec/default.go](pkg/exec/default.go)
- [pkg/exec/doc.go](pkg/exec/doc.go)
- [pkg/exec/helpers.go](pkg/exec/helpers.go)
- [pkg/exec/local.go](pkg/exec/local.go)
- [pkg/exec/types.go](pkg/exec/types.go)

</details>



This document describes how KIND provisions and configures Kubernetes clusters using containers as nodes. It covers the end-to-end process from node container creation through Kubernetes initialization to a fully functional cluster.

For information on how the node images themselves are built and what they contain, see [Node Image Architecture](#2.1). For details on how networking is implemented between nodes and services, see [Networking Implementation](#2.3).

## Provisioning Architecture

KIND's cluster provisioning system uses a provider-based architecture to support multiple container runtimes (Docker, Podman, Nerdctl) while maintaining a consistent interface.

```mermaid
flowchart TD
    subgraph "High-Level Flow"
        User["User"] --> CLI["kind CLI"]
        CLI --> Provider["Provider Interface"]
        Provider --> Docker["Docker Provider"]
        Provider --> Podman["Podman Provider"]
        Provider --> Nerdctl["Nerdctl Provider"]
        
        Docker --> Containers["Container Nodes"]
        Podman --> Containers
        Nerdctl --> Containers
        
        Containers --> Actions["Cluster Setup Actions"]
        Actions --> Kubernetes["Running Kubernetes Cluster"]
    end
```

Sources: [pkg/cluster/internal/create/create.go:69-142](), [pkg/cluster/internal/providers/docker/provision.go:38-130](), [pkg/cluster/internal/providers/podman/provision.go:38-126]()

### Provider Interface

The core of the provisioning system is the `Provider` interface that abstracts container runtime operations. The CLI uses this interface to interact with different backends without needing to know the underlying implementation details.

```mermaid
classDiagram
    class Provider {
        <<interface>>
        +Provision(status *cli.Status, cfg *config.Cluster) error
        +ListClusters() []string
        +ListNodes(cluster string) []nodes.Node
        +DeleteNodes([]nodes.Node) error
        +GetAPIServerEndpoint(cluster string) string
        +GetAPIServerInternalEndpoint(cluster string) string
        +CollectLogs(dir string, nodes []nodes.Node) error
        +Info() *ProviderInfo
    }
    
    Provider <|-- DockerProvider
    Provider <|-- PodmanProvider
    Provider <|-- NerdctlProvider
```

Sources: [pkg/cluster/internal/providers/docker/provision.go:38-130](), [pkg/cluster/internal/providers/podman/provision.go:38-126](), [pkg/cluster/internal/create/create.go:69-73]()

## Cluster Creation Process

When a KIND cluster is created via `create.Cluster`, the following sequence of operations occurs:

```mermaid
sequenceDiagram
    participant User as "User/Client"
    participant Provider as "Provider"
    participant Nodes as "Node Containers"
    participant Actions as "Setup Actions"
    
    User->>Provider: Cluster(logger, provider, opts)
    Provider->>Provider: alreadyExists(p, name)
    
    Provider->>Nodes: p.Provision(status, config)
    Note over Nodes: Creates Bridge Network & Containers
    
    Provider->>Actions: loadbalancer.NewAction()
    Actions->>Nodes: Set up external load balancer (Envoy)
    
    Provider->>Actions: configaction.NewAction()
    Actions->>Nodes: writeKubeadmConfig to /kind/kubeadm.conf
    
    Provider->>Actions: kubeadminit.NewAction()
    Actions->>Nodes: kubeadm init --config=/kind/kubeadm.conf
    
    Provider->>Actions: installcni.NewAction()
    Actions->>Nodes: Install kindnetd CNI
    
    Provider->>Actions: installstorage.NewAction()
    Actions->>Nodes: Install local-path-provisioner
    
    Provider->>Actions: kubeadmjoin.NewAction()
    Actions->>Nodes: kubeadm join (Workers/Secondary CP)
    
    Provider->>Actions: waitforready.NewAction()
    Actions->>Nodes: Poll kubectl get nodes for 'Ready'
    
    Provider->>User: kubeconfig.Export()
```

Sources: [pkg/cluster/internal/create/create.go:69-172](), [pkg/cluster/internal/create/actions/kubeadminit/init.go:46-100](), [pkg/cluster/internal/create/actions/kubeadmjoin/join.go:45-73]()

## Node Container Provisioning

### Container Creation Planning

Each provider implementation (Docker, Podman) defines a `planCreation` function to calculate the necessary container arguments and roles before execution.

```mermaid
flowchart TD
    Provision["Provider.Provision()"] --> EnsureImages["Ensure node images"]
    EnsureImages --> EnsureNetwork["Ensure container network"]
    EnsureNetwork --> PlanCreation["planCreation()"]
    
    PlanCreation --> CommonArgs["commonArgs()"]
    PlanCreation --> PlanLB["runArgsForLoadBalancer()"]
    PlanCreation --> PlanNodes["runArgsForNode()"]
    
    PlanNodes --> RoleSwitch{"node.Role?"}
    RoleSwitch -- "ControlPlane" --> CPArgs["Append API Port Mapping"]
    RoleSwitch -- "Worker" --> WorkerArgs["Standard Node Args"]
    
    CPArgs --> CreateContainer["createContainer()"]
    WorkerArgs --> CreateContainer
    PlanLB --> CreateContainer
```

Sources: [pkg/cluster/internal/providers/docker/provision.go:38-130](), [pkg/cluster/internal/providers/podman/provision.go:38-126]()

### Container Configuration

Node containers are provisioned with specific configuration to support Kubernetes:

| Configuration | Purpose | Implementation |
|---------------|---------|----------------|
| Network | Inter-node communication | `--net <networkName>` |
| Privileged Mode | Support container-in-container | `--privileged` flag |
| Volumes | Data persistence, runtime storage | `/var`, `/tmp`, `/run` mounts |
| Port Mappings | API server access | `ExtraPortMappings` to `common.APIServerInternalPort` |
| Labels | Identify cluster membership | `sigs.k8s.io/kind/cluster=<name>` |
| Restart Policy | Recovery from host reboot | `--restart=on-failure:1` |
| Cgroup Namespace | Isolation | `--cgroupns=private` |

Sources: [pkg/cluster/internal/providers/docker/provision.go:133-175](), [pkg/cluster/internal/providers/podman/provision.go:129-141](), [pkg/cluster/internal/providers/docker/provision.go:102-110]()

## Cluster Configuration and Initialization

### Configuration Generation

The `configaction.Action` handles generating the `kubeadm` configuration data and writing it to the nodes. It uses the `kubeadm.ConfigData` struct to hold parameters for the template.

```mermaid
flowchart LR
    ConfigAction["configaction.Execute()"] --> GetNodes["nodeutils.InternalNodes()"]
    GetNodes --> GetEndpoint["Provider.GetAPIServerInternalEndpoint()"]
    GetEndpoint --> GenConfigs["getKubeadmConfig()"]
    
    GenConfigs --> CreateConfigData["kubeadm.ConfigData struct"]
    CreateConfigData --> Derive["ConfigData.Derive()"]
    Derive --> RenderTemplate["kubeadm.ConfigTemplateBetaV2"]
    RenderTemplate --> WriteConfig["writeKubeadmConfig()"]
```

Sources: [pkg/cluster/internal/create/actions/config/config.go:47-116](), [pkg/cluster/internal/kubeadm/config.go:34-84](), [pkg/cluster/internal/kubeadm/config.go:118-178]()

### Kubeadm ConfigData

The `ConfigData` structure contains all the parameters needed to generate kubeadm configuration:

| Field | Description |
|-------|-------------|
| `ClusterName` | Name of the KIND cluster |
| `KubernetesVersion` | Version string detected from the node image |
| `ControlPlaneEndpoint` | Internal load balancer or bootstrap node address |
| `APIServerAddress` | External listen IP for the API server |
| `Token` | Well-known KIND bootstrap token |
| `KubeProxyMode` | `iptables`, `ipvs`, `nftables`, or `none` |
| `IPFamily` | `IPv4`, `IPv6`, or `DualStack` |
| `NodeProvider` | Runtime identifier (e.g., "docker") |

Sources: [pkg/cluster/internal/kubeadm/config.go:34-84](), [pkg/cluster/internal/create/actions/config/config.go:70-85]()

## Cluster Initialization Actions

### Control Plane Initialization

The `kubeadminit.NewAction` initializes the first control plane node (bootstrap node). It also handles certificate distribution for HA clusters and removes control plane taints for single-node clusters.

```mermaid
flowchart TD
    InitAction["action.Execute()"] --> GetBootstrapNode["nodeutils.BootstrapControlPlaneNode()"]
    GetBootstrapNode --> RunKubeadmInit["kubeadm init --config=/kind/kubeadm.conf"]
    RunKubeadmInit --> HA_Check{"Multi-node?"}
    HA_Check -- "Yes" --> CopyCerts["nodeutils.CopyNodeToNode (certs/keys)"]
    HA_Check -- "No" --> RemoveTaint["kubectl taint nodes --all node-role...-"]
    RemoveTaint --> RemoveLBLabel["kubectl label nodes --all node.kubernetes.io/exclude...-"]
```

Sources: [pkg/cluster/internal/create/actions/kubeadminit/init.go:46-173]()

### Worker Node Joining

The `kubeadmjoin.Action` manages joining secondary control planes and workers. Secondary control planes are joined sequentially to avoid race conditions, while workers are joined concurrently.

```mermaid
flowchart LR
    JoinAction["Action.Execute()"] --> CP_Join["joinSecondaryControlPlanes()"]
    CP_Join --> Sequential["Run runKubeadmJoin sequentially"]
    
    JoinAction --> Worker_Join["joinWorkers()"]
    Worker_Join --> Concurrent["errors.UntilErrorConcurrent()"]
    
    Sequential --> JoinCmd["kubeadm join --config /kind/kubeadm.conf"]
    Concurrent --> JoinCmd
```

Sources: [pkg/cluster/internal/create/actions/kubeadmjoin/join.go:45-117]()

### Waiting for Cluster Readiness

The `waitforready.Action` polls the API server until the control plane nodes report a `Ready` status or the timeout is reached. It uses `kubectl` inside the node container to check status conditions.

```mermaid
flowchart LR
    WaitAction["Action.Execute()"] --> GetCP["nodeutils.ControlPlaneNodes()"]
    GetCP --> Poll["waitForReady()"]
    Poll --> Kubectl["kubectl get nodes --selector=node-role..."]
    Kubectl --> JSONPath["-o=jsonpath='{.items..status.conditions[-1:].status}'"]
```

Sources: [pkg/cluster/internal/create/actions/waitforready/waitforready.go:46-98](), [pkg/cluster/internal/create/actions/waitforready/waitforready.go:102-132]()

## Load Balancer Provisioning

For High Availability (HA) clusters with multiple control plane nodes, KIND provisions an external load balancer using Envoy to distribute traffic to the API servers.

| Component | Detail |
|-----------|--------|
| **Image** | `docker.io/envoyproxy/envoy:v1.36.2` |
| **Node Role** | `external-load-balancer` |
| **Config** | Dynamic configuration via Envoy's file-based discovery |
| **Health Check** | Integrated health checking for control plane backends |

Sources: [pkg/cluster/internal/loadbalancer/const.go:20](), [pkg/cluster/internal/providers/docker/provision.go:47-50](), [pkg/cluster/internal/providers/podman/provision.go:46-49]()

## Kubeconfig Management

Once provisioning is complete, KIND exports the kubeconfig to the host to allow user interaction. It performs backoff retries to handle potential locking failures on the host's kubeconfig file.

```mermaid
flowchart TD
    Export["kubeconfig.Export()"] --> GetConfig["Provider.GetKubeconfig()"]
    GetConfig --> ReadFromNode["cat /etc/kubernetes/admin.conf"]
    ReadFromNode --> RenameContext["Rename context to 'kind-<name>'"]
    RenameContext --> WriteFile["Write to host $KUBECONFIG"]
```

Sources: [pkg/cluster/internal/create/create.go:153-162](), [pkg/cluster/internal/create/create.go:188-198]()

---

# Page: Networking Implementation

# Networking Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.go-version](.go-version)
- [hack/make-rules/test.sh](hack/make-rules/test.sh)
- [images/base/files/etc/sysctl.d/10-network-magic.conf](images/base/files/etc/sysctl.d/10-network-magic.conf)
- [images/kindnetd/Dockerfile](images/kindnetd/Dockerfile)
- [images/kindnetd/cmd/kindnetd/cni.go](images/kindnetd/cmd/kindnetd/cni.go)
- [images/kindnetd/cmd/kindnetd/main.go](images/kindnetd/cmd/kindnetd/main.go)
- [images/kindnetd/cmd/kindnetd/masq.go](images/kindnetd/cmd/kindnetd/masq.go)
- [images/kindnetd/cmd/kindnetd/routes.go](images/kindnetd/cmd/kindnetd/routes.go)
- [images/kindnetd/go.mod](images/kindnetd/go.mod)
- [images/kindnetd/go.sum](images/kindnetd/go.sum)
- [pkg/cluster/constants/constants.go](pkg/cluster/constants/constants.go)
- [pkg/cluster/internal/create/actions/loadbalancer/loadbalancer.go](pkg/cluster/internal/create/actions/loadbalancer/loadbalancer.go)
- [pkg/cluster/internal/loadbalancer/config.go](pkg/cluster/internal/loadbalancer/config.go)
- [pkg/cluster/internal/loadbalancer/config_test.go](pkg/cluster/internal/loadbalancer/config_test.go)
- [pkg/cluster/internal/loadbalancer/const.go](pkg/cluster/internal/loadbalancer/const.go)
- [pkg/cluster/internal/loadbalancer/doc.go](pkg/cluster/internal/loadbalancer/doc.go)
- [pkg/cluster/internal/providers/docker/network.go](pkg/cluster/internal/providers/docker/network.go)
- [pkg/cluster/internal/providers/docker/network_test.go](pkg/cluster/internal/providers/docker/network_test.go)
- [pkg/cluster/internal/providers/docker/provision.go](pkg/cluster/internal/providers/docker/provision.go)
- [pkg/cluster/internal/providers/nerdctl/OWNERS](pkg/cluster/internal/providers/nerdctl/OWNERS)
- [pkg/cluster/internal/providers/nerdctl/images.go](pkg/cluster/internal/providers/nerdctl/images.go)
- [pkg/cluster/internal/providers/nerdctl/network.go](pkg/cluster/internal/providers/nerdctl/network.go)
- [pkg/cluster/internal/providers/nerdctl/network_test.go](pkg/cluster/internal/providers/nerdctl/network_test.go)
- [pkg/cluster/internal/providers/nerdctl/provision.go](pkg/cluster/internal/providers/nerdctl/provision.go)
- [pkg/cluster/internal/providers/nerdctl/util.go](pkg/cluster/internal/providers/nerdctl/util.go)
- [pkg/cluster/internal/providers/podman/network.go](pkg/cluster/internal/providers/podman/network.go)
- [pkg/cluster/internal/providers/podman/provision.go](pkg/cluster/internal/providers/podman/provision.go)
- [pkg/internal/cli/override.go](pkg/internal/cli/override.go)
- [pkg/internal/integration/integration.go](pkg/internal/integration/integration.go)
- [pkg/internal/runtime/runtime.go](pkg/internal/runtime/runtime.go)

</details>



This document describes the network architecture and implementation details of KIND (Kubernetes IN Docker). It explains how KIND establishes networking between container nodes, implements pod-to-pod communication, and handles external connectivity.

## Overview

KIND implements a custom networking solution using a combination of Docker/Podman networking for node connectivity and a specialized CNI (Container Network Interface) implementation called `kindnetd` for pod networking. This approach enables pod-to-pod communication across nodes and proper integration with Kubernetes networking features.

## Docker and Podman Network Architecture

KIND creates a dedicated bridge network (defaulting to name `kind`) to connect all cluster nodes. Instead of using the default bridge network, KIND uses a user-defined network that provides embedded DNS resolution between containers.

```mermaid
flowchart TD
    subgraph "Container Host"
        Runtime["Docker / Podman Engine"]
        KindNetwork["'kind' Network<br>(Bridge)"]
        
        subgraph "KIND Cluster"
            CP["Control Plane Node<br>(Container)"]
            W1["Worker Node 1<br>(Container)"]
            LB["External Load Balancer<br>(Envoy Container)"]
        end
        
        Runtime --- KindNetwork
        KindNetwork --- CP
        KindNetwork --- W1
        KindNetwork --- LB
    end
```

Sources: [pkg/cluster/internal/providers/docker/network.go:47-48](), [pkg/cluster/internal/providers/docker/provision.go:133-141](), [pkg/cluster/internal/providers/podman/provision.go:129-134]()

### Network Creation and Management

KIND manages the lifecycle of the container network to avoid subnet collisions and handle IP family requirements.

1.  **Subnet Generation**: For IPv6, KIND generates a unique subnet from the ULA `fc00::/8` range based on a hash of the network name. [pkg/cluster/internal/providers/docker/network.go:64-69]()
2.  **Collision Handling**: If a network creation fails due to a pool overlap, KIND increments an "attempt" counter to generate a new deterministic subnet. [pkg/cluster/internal/providers/docker/network.go:100-125]()
3.  **MTU Discovery**: KIND attempts to match the MTU of the default bridge network. [pkg/cluster/internal/providers/docker/network.go:164-176]()

```mermaid
sequenceDiagram
    participant P as "Provider (docker/podman)"
    participant E as "Container Engine"
    
    P->>E: network inspect <name>
    alt Network Missing
        P->>P: generateULASubnetFromName(name, attempt)
        P->>E: network create --ipv6 --subnet <subnet> <name>
        Note over P,E: Retries with new subnet if pool overlaps
    else Network Exists
        P->>E: removeDuplicateNetworks(name)
    end
```

Sources: [pkg/cluster/internal/providers/docker/network.go:50-126](), [pkg/cluster/internal/providers/docker/network.go:136-147]()

## Kindnetd: The KIND CNI Implementation

`kindnetd` is a specialized networking daemon that runs as a DaemonSet. It is built as a distroless image containing the `kindnetd` binary and `iptables` tools. [images/kindnetd/Dockerfile:37-41]()

### Kindnetd Responsibilities

`kindnetd` performs four primary functions:
1.  **CNI Configuration**: Writes the `.conflist` file using the `ptp` plugin and `host-local` IPAM. [images/kindnetd/cmd/kindnetd/main.go:158-161]()
2.  **Route Reconciliation**: Programs static routes to other nodes' PodCIDRs via their `InternalIP`. [images/kindnetd/cmd/kindnetd/main.go:51-54]()
3.  **IP Masquerade**: Manages `iptables` rules to allow pod-to-pod traffic without SNAT while masquerading outbound traffic. [images/kindnetd/cmd/kindnetd/main.go:163-164]()
4.  **Network Policy**: Implements Kubernetes Network Policies via the `sigs.k8s.io/kube-network-policies` library. [images/kindnetd/cmd/kindnetd/main.go:217-230]()

### Logic and Data Flow

```mermaid
flowchart LR
    subgraph "kindnetd (images/kindnetd/cmd/kindnetd)"
        direction TB
        CW["CNIConfigWriter"]
        MA["IPMasqAgent"]
        NR["makeNodesReconciler"]
        NP["dataplane.Config"]
    end
    
    subgraph "Node State"
        direction TB
        PCIDR["Node.Spec.PodCIDRs"]
        ADDR["Node.Status.Addresses"]
    end
    
    subgraph "System Config"
        direction TB
        CNIF["/etc/cni/net.d/10-kindnet.conflist"]
        IPT["iptables (KIND-MASQ-AGENT)"]
        RT["IP Routes (Netlink)"]
    end
    
    PCIDR --> CW --> CNIF
    PCIDR --> MA --> IPT
    ADDR --> NR --> RT
    NP --> |"NFTableName"| NFT["nftables"]
```

Sources: [images/kindnetd/cmd/kindnetd/main.go:158-161](), [images/kindnetd/cmd/kindnetd/main.go:184-212](), [images/kindnetd/cmd/kindnetd/main.go:225-230](), [images/kindnetd/cmd/kindnetd/main.go:215-215]()

## IP Family Implementation

KIND detects the IP family (IPv4, IPv6, or DualStack) by inspecting the `POD_SUBNET` environment variable.

| Family | Condition | Component Action |
| :--- | :--- | :--- |
| **IPv4** | `len(v4) > 0` | Starts `masqAgentIPv4` |
| **IPv6** | `len(v6) > 0` | Starts `masqAgentIPv6` |
| **DualStack** | `v4` and `v6` present | Starts both Masq Agents |

Sources: [images/kindnetd/cmd/kindnetd/main.go:173-183](), [images/kindnetd/cmd/kindnetd/main.go:186-212]()

## Envoy-Based Load Balancer

In multi-control-plane clusters, KIND provisions an external load balancer node. This node runs the `envoyproxy/envoy` image. [pkg/cluster/internal/loadbalancer/const.go:20-20]()

### Load Balancer Configuration
The load balancer is configured dynamically using Envoy's filesystem-based xDS (CDS/LDS).
*   **LDS (Listener Discovery Service)**: Defines a listener on the `APIServerPort` (default 6443). [pkg/cluster/internal/loadbalancer/config.go:70-85]()
*   **CDS (Cluster Discovery Service)**: Defines a cluster of backend control-plane nodes with health checks targeting `/healthz`. [pkg/cluster/internal/loadbalancer/config.go:89-134]()

```mermaid
flowchart TD
    subgraph "LB Container (Envoy)"
        E["Envoy Process"]
        LDS["lds.yaml (Listener)"]
        CDS["cds.yaml (Cluster)"]
        E --> LDS
        E --> CDS
    end
    
    subgraph "Control Plane Nodes"
        CP1["Control Plane 1:6443"]
        CP2["Control Plane 2:6443"]
    end
    
    CDS --> CP1
    CDS --> CP2
```

Sources: [pkg/cluster/internal/loadbalancer/config.go:38-59](), [pkg/cluster/internal/loadbalancer/config.go:181-188]()

## Provisioning Logic

During cluster creation, the providers (`docker` or `podman`) calculate the necessary networking arguments for each node container.

*   **Port Mappings**: Control-plane nodes receive port mappings for the API server. [pkg/cluster/internal/providers/docker/provision.go:104-110]()
*   **Systemd Integration**: KIND nodes run systemd; networking setup ensures `/run` and `/tmp` are writable tmpfs mounts to support systemd-networkd or other services. [pkg/cluster/internal/providers/podman/provision.go:194-197]()
*   **DNS Search**: Search domains can be passed via `KIND_DNS_SEARCH` environment variables. [pkg/cluster/internal/providers/podman/provision.go:169-171]()

Sources: [pkg/cluster/internal/providers/docker/provision.go:38-129](), [pkg/cluster/internal/providers/podman/provision.go:38-126]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/kind/app/main.go](cmd/kind/app/main.go)
- [cmd/kind/app/main_test.go](cmd/kind/app/main_test.go)
- [main.go](main.go)
- [pkg/cmd/doc.go](pkg/cmd/doc.go)
- [pkg/cmd/iostreams.go](pkg/cmd/iostreams.go)
- [pkg/cmd/kind/build/build.go](pkg/cmd/kind/build/build.go)
- [pkg/cmd/kind/completion/completion.go](pkg/cmd/kind/completion/completion.go)
- [pkg/cmd/kind/completion/powershell/powershell.go](pkg/cmd/kind/completion/powershell/powershell.go)
- [pkg/cmd/kind/create/create.go](pkg/cmd/kind/create/create.go)
- [pkg/cmd/kind/delete/delete.go](pkg/cmd/kind/delete/delete.go)
- [pkg/cmd/kind/export/export.go](pkg/cmd/kind/export/export.go)
- [pkg/cmd/kind/get/get.go](pkg/cmd/kind/get/get.go)
- [pkg/cmd/kind/load/load.go](pkg/cmd/kind/load/load.go)
- [pkg/cmd/kind/root.go](pkg/cmd/kind/root.go)
- [pkg/cmd/logger.go](pkg/cmd/logger.go)

</details>



This document provides a high-level overview of the KIND (Kubernetes IN Docker) command-line interface. It details the command structure, global flags, and the primary subcommands used to manage local Kubernetes clusters. For deep technical details on specific operations, refer to the child pages: [Creating Clusters](#3.1), [Loading Images](#3.2), and [Building Node Images](#3.3).

## Command Structure

KIND is built using the `cobra` library [pkg/cmd/kind/root.go:23](). The CLI follows a hierarchical structure where the root `kind` command delegates to specialized subcommands. The application entry point is a stub in the root directory [main.go:24-26]() that invokes the `Main` function in the `app` package [cmd/kind/app/main.go:35-39]().

### CLI Entry Point to Code Mapping
The following diagram maps the CLI commands to their corresponding implementation packages and initialization functions.

```mermaid
flowchart TD
    subgraph "CLI Command Space"
        K["kind"]
        KC["create cluster"]
        KD["delete cluster(s)"]
        KL["load docker-image/image-archive"]
        KB["build node-image"]
        KG["get clusters/nodes/kubeconfig"]
        KE["export logs/kubeconfig"]
        KCOMP["completion bash/zsh/fish/powershell"]
    end

    subgraph "Code Entity Space"
        root["NewCommand() in pkg/cmd/kind/root.go"]
        create["NewCommand() in pkg/cmd/kind/create/create.go"]
        delete["NewCommand() in pkg/cmd/kind/delete/delete.go"]
        load["NewCommand() in pkg/cmd/kind/load/load.go"]
        build["NewCommand() in pkg/cmd/kind/build/build.go"]
        get["NewCommand() in pkg/cmd/kind/get/get.go"]
        export["NewCommand() in pkg/cmd/kind/export/export.go"]
        completion["NewCommand() in pkg/cmd/kind/completion/completion.go"]
    end

    K -- "initializes" --> root
    root -- "AddCommand" --> create
    root -- "AddCommand" --> delete
    root -- "AddCommand" --> load
    root -- "AddCommand" --> build
    root -- "AddCommand" --> get
    root -- "AddCommand" --> export
    root -- "AddCommand" --> completion

    KC -.-> create
    KD -.-> delete
    KL -.-> load
    KB -.-> build
    KG -.-> get
    KE -.-> export
    KCOMP -.-> completion
```
Sources: [pkg/cmd/kind/root.go:73-80](), [cmd/kind/app/main.go:52](), [pkg/cmd/kind/completion/completion.go:34-51]()

## Global Flags

The root command defines persistent flags that affect the behavior of all subcommands, primarily focusing on logging and output control via the `flagpole` struct [pkg/cmd/kind/root.go:37-40]().

| Flag | Short | Type | Description |
|------|-------|------|-------------|
| `--verbosity` | `-v` | `int32` | Info log verbosity; higher values produce more output [pkg/cmd/kind/root.go:58-64](). |
| `--quiet` | `-q` | `bool` | Silences all stderr output [pkg/cmd/kind/root.go:65-71](). |

The `Run` function in the entry point package checks for the `--quiet` flag early using `checkQuiet` [cmd/kind/app/main.go:62-79]() to initialize a `log.NoopLogger{}` and discard `ErrOut` [cmd/kind/app/main.go:43-50]().

Sources: [pkg/cmd/kind/root.go:37-71](), [cmd/kind/app/main.go:43-50](), [cmd/kind/app/main.go:62-79]()

## Main Command Groups

### Cluster Lifecycle
*   **`create cluster`**: Provisions a new Kubernetes cluster. It supports flags for configuration files, node images, and waiting for control-plane readiness. For details, see [Creating Clusters](#3.1).
*   **`delete cluster`**: Deletes a specific cluster by name [pkg/cmd/kind/delete/delete.go:46]().
*   **`delete clusters`**: Deletes multiple clusters [pkg/cmd/kind/delete/delete.go:47]().

### Image Management
*   **`load docker-image`**: Sideloads an image from the host's Docker daemon into cluster nodes.
*   **`load image-archive`**: Sideloads an image from a `.tar` archive.
For details, see [Loading Images](#3.2).

### Image Building
*   **`build node-image`**: Compiles a custom KIND node image from Kubernetes source, a release tarball, or an existing image [pkg/cmd/kind/build/build.go:46](). For details, see [Building Node Images](#3.3).

### State Inspection (`get`)
The `get` command group [pkg/cmd/kind/get/get.go:32-52]() is used to list resources managed by KIND.

| Subcommand | Description | Implementation Package |
|------------|-------------|------------------------|
| `clusters` | Lists existing KIND clusters by name. | `pkg/cmd/kind/get/clusters` |
| `nodes` | Lists nodes for a specific cluster. | `pkg/cmd/kind/get/nodes` |
| `kubeconfig` | Prints the kubeconfig for a given cluster. | `pkg/cmd/kind/get/kubeconfig` |

Sources: [pkg/cmd/kind/get/get.go:48-51](), [pkg/cmd/kind/delete/delete.go:32-49]()

### Data Export (`export`)
*   **`export logs`**: Collects logs from all nodes in a cluster [pkg/cmd/kind/export/export.go:47]().
*   **`export kubeconfig`**: Writes the cluster kubeconfig to a file [pkg/cmd/kind/export/export.go:48]().

## Provider Interaction

KIND interacts with the underlying container runtime through a provider abstraction. The CLI commands initialize a logger—potentially with a spinner if in a smart terminal [pkg/cmd/logger.go:31-37]()—and execute logic through this provider.

### CLI Execution and Logging Flow
This diagram shows how the `app.Run` function prepares the environment before executing the Cobra command.

```mermaid
flowchart TD
    subgraph "Initialization"
        MAIN["app.Main()"]
        RUN["app.Run()"]
        CQ["checkQuiet()"]
        NL["cmd.NewLogger()"]
        IS["env.IsSmartTerminal()"]
        SP["cli.NewSpinner()"]
    end

    subgraph "Execution"
        NC["kind.NewCommand()"]
        EXEC["cobra.Command.Execute()"]
        LE["logError()"]
    end

    MAIN --> RUN
    RUN --> CQ
    RUN --> NL
    NL --> IS
    IS -- "true" --> SP
    RUN --> NC
    RUN --> EXEC
    EXEC -- "error" --> LE
```
Sources: [cmd/kind/app/main.go:35-59](), [pkg/cmd/logger.go:31-37](), [cmd/kind/app/main.go:82-108]()

## Shell Completion

KIND provides built-in support for generating shell completion scripts. This functionality is implemented in the `completion` package [pkg/cmd/kind/completion/completion.go:18]().

*   **`kind completion bash`** [pkg/cmd/kind/completion/completion.go:48]()
*   **`kind completion zsh`** [pkg/cmd/kind/completion/completion.go:47]()
*   **`kind completion fish`** [pkg/cmd/kind/completion/completion.go:49]()
*   **`kind completion powershell`**: Uses the `GenPowerShellCompletion` method from the parent command [pkg/cmd/kind/completion/powershell/powershell.go:34]().

The `completion` command provides detailed installation instructions for each shell in its long description [pkg/cmd/kind/completion/completion.go:54-78]().

Sources: [pkg/cmd/kind/completion/completion.go:34-78](), [pkg/cmd/kind/completion/powershell/powershell.go:28-37]()

---

# Page: Creating Clusters

# Creating Clusters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pkg/cluster/createoption.go](pkg/cluster/createoption.go)
- [pkg/cluster/internal/create/actions/action.go](pkg/cluster/internal/create/actions/action.go)
- [pkg/cluster/internal/create/actions/config/config.go](pkg/cluster/internal/create/actions/config/config.go)
- [pkg/cluster/internal/create/actions/installstorage/storage.go](pkg/cluster/internal/create/actions/installstorage/storage.go)
- [pkg/cluster/internal/create/create.go](pkg/cluster/internal/create/create.go)
- [pkg/cluster/internal/delete/delete.go](pkg/cluster/internal/delete/delete.go)
- [pkg/cluster/internal/kubeconfig/kubeconfig.go](pkg/cluster/internal/kubeconfig/kubeconfig.go)
- [pkg/cmd/kind/create/cluster/createcluster.go](pkg/cmd/kind/create/cluster/createcluster.go)
- [pkg/cmd/kind/delete/cluster/deletecluster.go](pkg/cmd/kind/delete/cluster/deletecluster.go)
- [pkg/cmd/kind/delete/clusters/deleteclusters.go](pkg/cmd/kind/delete/clusters/deleteclusters.go)
- [site/config.toml](site/config.toml)
- [site/content/_index.md](site/content/_index.md)
- [site/content/docs/user/quick-start.md](site/content/docs/user/quick-start.md)

</details>



This page details how to create Kubernetes clusters using KIND (Kubernetes IN Docker) and explains the various configuration options available. KIND allows you to create local Kubernetes clusters by running "nodes" as Docker containers, providing a lightweight environment for development, testing, and continuous integration.

For information about loading container images into clusters, see [Loading Images](3.2). For building custom node images, see [Building Node Images](3.3).

## Basic Cluster Creation

The simplest way to create a cluster with KIND is to run:

```bash
kind create cluster
```

This command bootstraps a Kubernetes cluster using a pre-built node image hosted at `kindest/node`. By default, the cluster is named `kind`.

Sources:
- [site/content/docs/user/quick-start.md:147-151]()
- [site/content/docs/user/quick-start.md:161-162]()
- [README.md:89-91]()

## Cluster Creation Workflow

The creation process is managed by a `Provider` which coordinates node provisioning and Kubernetes initialization via a series of discrete `actions.Action` implementations.

### Code Entity Space: Creation Logic
The following diagram maps the logical steps of cluster creation to the internal Go packages and functions.

```mermaid
flowchart TD
    subgraph "pkg/cmd/kind/create/cluster"
        Start["NewCommand"] --> RunE["runE"]
    end

    subgraph "pkg/cluster"
        RunE --> NewProvider["NewProvider"]
        NewProvider --> Create["Provider.Create"]
    end

    subgraph "pkg/cluster/internal/create"
        Create --> Provision["p.Provision (Node Containers)"]
        Provision --> Actions["Execute actionsToRun"]
        
        subgraph "actions.Action Implementations"
            Actions --> LB["loadbalancer.NewAction()"]
            LB --> Config["configaction.NewAction()"]
            Config --> Init["kubeadminit.NewAction()"]
            Init --> CNI["installcni.NewAction()"]
            CNI --> Storage["installstorage.NewAction()"]
            Storage --> Join["kubeadmjoin.NewAction()"]
            Join --> Wait["waitforready.NewAction()"]
        end
    end

    subgraph "pkg/cluster/internal/kubeconfig"
        Wait --> Export["Export()"]
    end
```

Sources:
- [pkg/cmd/kind/create/cluster/createcluster.go:45-56]()
- [pkg/cmd/kind/create/cluster/createcluster.go:97-124]()
- [pkg/cluster/internal/create/create.go:69-142]()
- [pkg/cluster/internal/create/create.go:111-131]()

## Command-Line Options

The `create cluster` command supports several flags defined in the `flagpole` struct. These flags allow users to override configuration without a YAML file.

| Flag | Flagpole Field | Description |
|------|----------------|-------------|
| `--name`, `-n` | `Name` | Cluster name, overrides `KIND_CLUSTER_NAME` and config (default "kind"). [pkg/cmd/kind/create/cluster/createcluster.go:57-63]() |
| `--config` | `Config` | Path to a kind config file. Use `-` to read from stdin. [pkg/cmd/kind/create/cluster/createcluster.go:64-69]() |
| `--image` | `ImageName` | Node docker image to use (e.g., `kindest/node:v1.30.0`). [pkg/cmd/kind/create/cluster/createcluster.go:70-75]() |
| `--kubeconfig` | `Kubeconfig` | Sets explicit kubeconfig path instead of `$KUBECONFIG`. [pkg/cmd/kind/create/cluster/createcluster.go:88-93]() |
| `--wait` | `Wait` | Duration to wait for control plane readiness (e.g., `30s`). [pkg/cmd/kind/create/cluster/createcluster.go:82-87]() |
| `--retain` | `Retain` | If true, nodes are NOT deleted if creation fails. [pkg/cmd/kind/create/cluster/createcluster.go:76-81]() |

Sources:
- [pkg/cmd/kind/create/cluster/createcluster.go:35-42]()
- [site/content/docs/user/quick-start.md:153-169]()

## Configuration and API Mapping

KIND uses a configuration-as-code approach. CLI flags and files are converted into `CreateOption` types which are then applied to the internal `ClusterOptions` struct.

### Code Entity Space: Configuration Flow

```mermaid
classDiagram
    class flagpole {
        +String Name
        +String Config
        +String ImageName
        +Duration Wait
    }
    class CreateOption {
        <<interface>>
        +apply(*internalcreate.ClusterOptions)
    }
    class internalcreate_ClusterOptions {
        +Config *config.Cluster
        +String NodeImage
        +Duration WaitForReady
        +bool Retain
    }
    class Provider {
        +Create(name, ...CreateOption)
    }

    flagpole ..> CreateOption : runE transforms flags
    CreateOption ..> internalcreate_ClusterOptions : apply() modifies
    Provider ..> internalcreate_ClusterOptions : internal.create.Cluster consumes
```

Sources:
- [pkg/cluster/createoption.go:28-30]()
- [pkg/cluster/internal/create/create.go:53-66]()
- [pkg/cmd/kind/create/cluster/createcluster.go:110-119]()

## Multi-Node and HA Topologies

Advanced topologies are defined via the `v1alpha4` configuration file. KIND supports single-node, multi-node, and High-Availability (HA) control plane clusters.

### High-Availability (HA)
For HA, specify multiple nodes with the `control-plane` role. KIND will automatically provision an external load balancer container (using Envoy) to distribute traffic to the API servers.

```yaml
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
nodes:
- role: control-plane
- role: control-plane
- role: control-plane
- role: worker
```

Sources:
- [pkg/cluster/internal/create/create.go:112-112]()
- [README.md:133-134]()
- [site/content/_index.md:82-82]()

## Implementation Details

### Kubeadm Configuration
KIND generates `kubeadm` configuration files dynamically for each node. The `configaction.NewAction()` executes the logic found in `pkg/cluster/internal/create/actions/config/config.go`. It gathers node IPs, sets the `ControlPlaneEndpoint`, and applies patches for `containerd`.

Sources:
- [pkg/cluster/internal/create/actions/config/config.go:47-85]()
- [pkg/cluster/internal/create/actions/config/config.go:119-148]()

### Kubeconfig Management
Once the cluster is ready, KIND exports the kubeconfig. It retrieves the `admin.conf` from a control plane node and merges it into the local kubeconfig file. If the cluster is accessed from the host, KIND overrides the server endpoint to use the mapped host port.

Sources:
- [pkg/cluster/internal/kubeconfig/kubeconfig.go:35-41]()
- [pkg/cluster/internal/kubeconfig/kubeconfig.go:89-105]()

## Container Runtime Support

KIND abstracts the underlying container runtime through the `Provider` interface. It auto-detects the installed runtime in the following order:
1. **Docker**
2. **Podman**
3. **Nerdctl**

The runtime is determined by `runtime.GetDefault(logger)` during provider initialization.

Sources:
- [pkg/cmd/kind/create/cluster/createcluster.go:98-101]()
- [site/content/docs/user/quick-start.md:171-171]()
- [README.md:8-8]()

## Troubleshooting

If cluster creation fails, KIND's default behavior is to delete the failed nodes to clean up resources. To debug, use the `--retain` flag. This skips the call to `delete.Cluster` in the error handling path, allowing users to inspect container logs or execute commands inside the nodes.

Sources:
- [pkg/cluster/internal/create/create.go:103-108]()
- [pkg/cluster/internal/create/create.go:136-141]()
- [pkg/cluster/createoption.go:73-81]()

---

# Page: Loading Images

# Loading Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/build/nodeimage/internal/container/docker/image_test.go](pkg/build/nodeimage/internal/container/docker/image_test.go)
- [pkg/cluster/internal/providers/docker/images.go](pkg/cluster/internal/providers/docker/images.go)
- [pkg/cluster/internal/providers/podman/images.go](pkg/cluster/internal/providers/podman/images.go)
- [pkg/cluster/internal/providers/podman/images_test.go](pkg/cluster/internal/providers/podman/images_test.go)
- [pkg/cluster/nodeutils/util.go](pkg/cluster/nodeutils/util.go)
- [pkg/cluster/nodeutils/util_test.go](pkg/cluster/nodeutils/util_test.go)
- [pkg/cmd/kind/export/kubeconfig/kubeconfig.go](pkg/cmd/kind/export/kubeconfig/kubeconfig.go)
- [pkg/cmd/kind/export/logs/logs.go](pkg/cmd/kind/export/logs/logs.go)
- [pkg/cmd/kind/get/clusters/clusters.go](pkg/cmd/kind/get/clusters/clusters.go)
- [pkg/cmd/kind/get/kubeconfig/kubeconfig.go](pkg/cmd/kind/get/kubeconfig/kubeconfig.go)
- [pkg/cmd/kind/get/nodes/nodes.go](pkg/cmd/kind/get/nodes/nodes.go)
- [pkg/cmd/kind/load/docker-image/docker-image.go](pkg/cmd/kind/load/docker-image/docker-image.go)
- [pkg/cmd/kind/load/docker-image/docker-image_test.go](pkg/cmd/kind/load/docker-image/docker-image_test.go)
- [pkg/cmd/kind/load/image-archive/image-archive.go](pkg/cmd/kind/load/image-archive/image-archive.go)

</details>



This page documents how to load container images into KIND clusters. KIND (Kubernetes IN Docker) runs Kubernetes inside Docker containers, so images must be explicitly loaded into the cluster nodes to be accessible to the container runtime.

## Overview

When testing applications on a KIND cluster, you often need to use custom images built on your host. Since KIND nodes are isolated containers with their own internal `containerd` instances, they do not automatically see images in your host's Docker/Podman daemon. KIND provides two primary commands for sideloading images:

1.  `kind load docker-image`: Loads images directly from your host's Docker daemon.
2.  `kind load image-archive`: Loads images from pre-exported `.tar` archives.

### Implementation Architecture

The following diagram illustrates the relationship between the CLI commands and the underlying package structure.

```mermaid
flowchart TD
    subgraph "CLI Layer"
        DI_CMD["pkg/cmd/kind/load/docker-image"]
        IA_CMD["pkg/cmd/kind/load/image-archive"]
    end

    subgraph "Core Logic"
        Provider["cluster.Provider"]
        NodeUtils["pkg/cluster/nodeutils"]
    end

    subgraph "Node Execution"
        CTR["ctr (containerd CLI)"]
        CRICTL["crictl (CRI CLI)"]
    end

    DI_CMD --> Provider
    IA_CMD --> Provider
    DI_CMD --> NodeUtils
    IA_CMD --> NodeUtils
    
    NodeUtils -- "Executes" --> CTR
    NodeUtils -- "Inspects" --> CRICTL
```

**Sources:**
- [pkg/cmd/kind/load/docker-image/docker-image.go:18-39]()
- [pkg/cmd/kind/load/image-archive/image-archive.go:18-35]()
- [pkg/cluster/nodeutils/util.go:17-32]()

---

## Loading Docker Images

The `kind load docker-image` command streamlines the process of moving an image from the host Docker daemon into KIND nodes.

### Workflow and Data Flow

1.  **Validation**: The CLI checks if the specified images exist in the host Docker daemon using `docker image inspect` [pkg/cmd/kind/load/docker-image/docker-image.go:93-99]().
2.  **Node Selection**: It identifies the target nodes in the cluster. By default, it targets all internal nodes (Control Plane and Workers) [pkg/cmd/kind/load/docker-image/docker-image.go:120-130]().
3.  **Optimization Check**: For each node, it checks if the image ID already exists. If the ID exists but the tag is missing, it performs a "Smart Re-tag" [pkg/cmd/kind/load/docker-image/docker-image.go:139-166]().
4.  **Transfer**: If the image is missing, KIND runs `docker save` to a temporary tarball on the host [pkg/cmd/kind/load/docker-image/docker-image.go:179-184]().
5.  **Import**: The tarball is streamed into the node and imported via `containerd` [pkg/cmd/kind/load/docker-image/docker-image.go:187-193]().

### Sequence of Code Entities

The diagram below maps the natural language steps to specific functions in the codebase.

```mermaid
sequenceDiagram
    participant CLI as "pkg/cmd/kind/load/docker-image.runE"
    participant DockerHost as "Host Docker Daemon"
    participant NodeUtils as "pkg/cluster/nodeutils"
    participant KindNode as "KIND Node Container"

    CLI->>DockerHost: "docker image inspect -f {{.Id}} [imageName]"
    Note over CLI, DockerHost: [pkg/cmd/kind/load/docker-image/docker-image.go:215-228]()
    DockerHost-->>CLI: imageID (e.g., "sha256:...")

    loop For each candidate node
        CLI->>NodeUtils: checkIfImageReTagRequired(node, imageID, imageName, ImageTags)
        Note over CLI, NodeUtils: [pkg/cmd/kind/load/docker-image/docker-image.go:139]()
        NodeUtils->>KindNode: "crictl inspecti [imageID]"
        Note over NodeUtils, KindNode: [pkg/cluster/nodeutils/util.go:146-153]()
        KindNode-->>NodeUtils: Image tags (e.g., "repoTags": ["tag1", "tag2"])
        NodeUtils-->>CLI: exists, reTagRequired, sanitizedImageName

        alt reTagRequired is true
            CLI->>NodeUtils: ReTagImage(node, imageID, sanitizedImageName)
            Note over CLI, NodeUtils: [pkg/cmd/kind/load/docker-image/docker-image.go:148]()
            NodeUtils->>KindNode: "ctr --namespace=k8s.io images tag --force [imageID] [imageName]"
            Note over NodeUtils, KindNode: [pkg/cluster/nodeutils/util.go:169-172]()
        else image not present
            CLI->>CLI: Add node to selectedNodes
            Note over CLI: [pkg/cmd/kind/load/docker-image/docker-image.go:158]()
        end
    end

    opt If selectedNodes is not empty
        CLI->>DockerHost: "docker save -o [tempTarPath] [imageNames...]"
        Note over CLI, DockerHost: [pkg/cmd/kind/load/docker-image/docker-image.go:209-212]()
        DockerHost-->>CLI: Image tarball created at tempTarPath

        loop For each selected node (concurrently)
            CLI->>NodeUtils: loadImage(tempTarPath, selectedNode)
            Note over CLI, NodeUtils: [pkg/cmd/kind/load/docker-image/docker-image.go:190]()
            NodeUtils->>KindNode: "ctr --namespace=k8s.io images import --all-platforms --digests --snapshotter=[snapshotter] -"
            Note over NodeUtils, KindNode: [pkg/cluster/nodeutils/util.go:81-91]()
        end
    end
```

**Sources:**
- [pkg/cmd/kind/load/docker-image/docker-image.go:139-166]()
- [pkg/cmd/kind/load/docker-image/docker-image.go:209-212]()
- [pkg/cluster/nodeutils/util.go:81-91]()
- [pkg/cluster/nodeutils/util.go:169-172]()
- [pkg/cmd/kind/load/docker-image/docker-image.go:215-228]()
- [pkg/cluster/nodeutils/util.go:146-153]()
- [pkg/cmd/kind/load/docker-image/docker-image.go:148]()
- [pkg/cmd/kind/load/docker-image/docker-image.go:158]()
- [pkg/cmd/kind/load/docker-image/docker-image.go:190]()

---

## Loading Image Archives

The `kind load image-archive` command is used when you already have a `.tar` file generated by `docker save`, `podman save`, or a build tool.

### Technical Implementation
Unlike `docker-image`, which manages temporary files, `image-archive` directly opens the provided file paths and streams them to the nodes [pkg/cmd/kind/load/image-archive/image-archive.go:145-153]().

- **Concurrency**: Images are loaded into multiple nodes concurrently using `errors.UntilErrorConcurrent` [pkg/cmd/kind/load/image-archive/image-archive.go:141]().
- **Multi-Image Archives**: KIND suggests saving multiple images into a single archive for better performance, as it reduces the overhead of establishing streams to the nodes [pkg/cmd/kind/load/image-archive/image-archive.go:53-56]().

**Sources:**
- [pkg/cmd/kind/load/image-archive/image-archive.go:87-98]()
- [pkg/cmd/kind/load/image-archive/image-archive.go:134-142]()

---

## Internal Mechanisms

### Containerd Integration
KIND interacts with the node's container runtime primarily through the `ctr` and `crictl` binaries. 

The function `LoadImageArchive` [pkg/cluster/nodeutils/util.go:81-91]() performs the following:
1.  **Snapshotter Detection**: It calls `getSnapshotter(n)` which parses the node's `containerd config dump` [pkg/cluster/nodeutils/util.go:93-126](). It supports both containerd v1 (config version 2) and v2 (config version 3, 4). The `parseSnapshotter` function [pkg/cluster/nodeutils/util.go:101-126]() handles different config versions to extract the correct snapshotter.
2.  **Namespace**: Images are always imported into the `k8s.io` namespace to be visible to Kubernetes.
3.  **Command**: 
    ```bash
    ctr --namespace=k8s.io images import --all-platforms --digests --snapshotter=[detected] -
    ```

### Smart Re-tagging Logic
The `checkIfImageReTagRequired` helper [pkg/cmd/kind/load/docker-image/docker-image.go:139]() prevents redundant transfers. If a node has an image with the matching SHA but is missing the specific repository/tag string requested, KIND executes `ctr images tag` [pkg/cluster/nodeutils/util.go:169-172](). This is instantaneous compared to a full image transfer. The `sanitizeImage` function [pkg/cmd/kind/load/docker-image/docker-image_test.go:67-104]() is used to normalize image names (e.g., adding `docker.io/library/` prefix) before checking for tags.

### Node Targeting
KIND differentiates between "Internal Nodes" (those running Kubernetes components) and "External Nodes" (like load balancers).
- `InternalNodes` filter: Selects nodes with roles `worker` or `control-plane` [pkg/cluster/nodeutils/roles.go:47-59]().
- Images are typically loaded into all internal nodes to ensure Pods can schedule anywhere without pull failures.

**Sources:**
- [pkg/cluster/nodeutils/util.go:81-91]()
- [pkg/cluster/nodeutils/util.go:93-126]()
- [pkg/cluster/nodeutils/util.go:101-126]()
- [pkg/cluster/nodeutils/roles.go:47-59]()
- [pkg/cmd/kind/load/docker-image/docker-image.go:139]()
- [pkg/cluster/nodeutils/util.go:169-172]()
- [pkg/cmd/kind/load/docker-image/docker-image_test.go:67-104]()

---

## Troubleshooting

| Issue | Verification Command | Code Reference |
| :--- | :--- | :--- |
| **Image not found in node** | `docker exec [node] crictl images` | [pkg/cluster/nodeutils/util.go:129]() |
| **Wrong Snapshotter** | `docker exec [node] containerd config dump` | [pkg/cluster/nodeutils/util.go:93]() |
| **Missing Nodes** | `kind get nodes --name [cluster]` | [pkg/cmd/kind/get/nodes/nodes.go:40]() |

**Sources:**
- [pkg/cluster/nodeutils/util.go:93-144]()
- [pkg/cmd/kind/get/nodes/nodes.go:40-67]()

---

# Page: Building Node Images

# Building Node Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hack/build/init-buildx.sh](hack/build/init-buildx.sh)
- [hack/release/build/cross.sh](hack/release/build/cross.sh)
- [hack/release/build/push-node.sh](hack/release/build/push-node.sh)
- [images/Makefile.common.in](images/Makefile.common.in)
- [pkg/build/nodeimage/build.go](pkg/build/nodeimage/build.go)
- [pkg/build/nodeimage/build_test.go](pkg/build/nodeimage/build_test.go)
- [pkg/build/nodeimage/buildcontext.go](pkg/build/nodeimage/buildcontext.go)
- [pkg/build/nodeimage/imageimporter.go](pkg/build/nodeimage/imageimporter.go)
- [pkg/build/nodeimage/internal/container/docker/archive.go](pkg/build/nodeimage/internal/container/docker/archive.go)
- [pkg/build/nodeimage/internal/container/docker/image.go](pkg/build/nodeimage/internal/container/docker/image.go)
- [pkg/build/nodeimage/internal/container/docker/pull.go](pkg/build/nodeimage/internal/container/docker/pull.go)
- [pkg/build/nodeimage/internal/container/docker/run.go](pkg/build/nodeimage/internal/container/docker/run.go)
- [pkg/build/nodeimage/internal/kube/bits.go](pkg/build/nodeimage/internal/kube/bits.go)
- [pkg/build/nodeimage/internal/kube/builder.go](pkg/build/nodeimage/internal/kube/builder.go)
- [pkg/build/nodeimage/internal/kube/builder_docker.go](pkg/build/nodeimage/internal/kube/builder_docker.go)
- [pkg/build/nodeimage/internal/kube/builder_remote.go](pkg/build/nodeimage/internal/kube/builder_remote.go)
- [pkg/build/nodeimage/internal/kube/builder_tarball.go](pkg/build/nodeimage/internal/kube/builder_tarball.go)
- [pkg/build/nodeimage/internal/kube/source.go](pkg/build/nodeimage/internal/kube/source.go)
- [pkg/build/nodeimage/options.go](pkg/build/nodeimage/options.go)
- [pkg/cluster/internal/providers/docker/util.go](pkg/cluster/internal/providers/docker/util.go)
- [pkg/cluster/internal/providers/podman/util.go](pkg/cluster/internal/providers/podman/util.go)
- [pkg/cmd/kind/build/nodeimage/nodeimage.go](pkg/cmd/kind/build/nodeimage/nodeimage.go)

</details>



This document documents the technical implementation and workflows for building custom node images for KIND (Kubernetes IN Docker) using the `kind build node-image` command.

## Overview of Node Images

A KIND node image is a specialized container image designed to act as a Kubernetes node. It encapsulates the entire environment required for a node, including a container runtime, systemd for process management, and the necessary Kubernetes components.

### Node Image Structure

The build process transforms a base image (typically Debian-based) into a functional Kubernetes node by injecting "Bits" (binaries and images).

```mermaid
flowchart TD
    subgraph "buildContext.buildImage [pkg/build/nodeimage/buildcontext.go]"
        BC["buildContext Struct"]
        Base["Base Image"]
        Bits["kube.Bits (Binaries & Tars)"]
        Container["Build Container"]
        
        BC -->|"createBuildContainer()"| Container
        Container -->|"docker cp"| Binaries["/usr/bin/kube*"]
        Container -->|"prePullImagesAndWriteManifests()"| Registry["Internal containerd Storage"]
        Bits -.-> Binaries
        Bits -.-> Registry
        
        Container -->|"docker commit"| FinalImage["Custom Node Image"]
    end
```

Sources: [pkg/build/nodeimage/buildcontext.go:48-58](), [pkg/build/nodeimage/buildcontext.go:77-151]()

## Build Types and Selection

KIND supports multiple build types to accommodate different developer workflows. The `detectBuildType` function determines the strategy based on the input parameter provided to the command.

| Build Type | Parameter Format | Implementation | Description |
| :--- | :--- | :--- | :--- |
| **Source** | Directory path or empty | `dockerBuilder` | Compiles Kubernetes from a local git checkout. |
| **Release** | SemVer (e.g., `v1.31.0`) | `NewReleaseBuilder` | Downloads official release artifacts from `dl.k8s.io`. |
| **URL** | `http://` or `https://` | `NewURLBuilder` | Downloads a custom Kubernetes server tarball. |
| **File** | Local file path | `NewTarballBuilder` | Uses a pre-downloaded Kubernetes server tarball. |
| **CI** | `ci/` prefix | `NewCIBuilder` | Resolves a CI version marker and downloads artifacts. |

Sources: [pkg/build/nodeimage/build.go:57-143](), [pkg/build/nodeimage/build.go:155-178]()

## The Build Pipeline

The core logic resides in `pkg/build/nodeimage`. The process is split into two phases: obtaining the Kubernetes "Bits" and assembling the image.

### Phase 1: Obtaining Kubernetes Bits

The `kube.Builder` interface defines the contract for gathering binaries (`kubeadm`, `kubelet`, `kubectl`) and core component images (`kube-apiserver.tar`, etc.).

```mermaid
classDiagram
    class Builder {
        <<interface>>
        +Build() (Bits, error)
    }
    class Bits {
        <<interface>>
        +BinaryPaths() []string
        +ImagePaths() []string
        +Version() string
    }
    class dockerBuilder {
        -kubeRoot string
        -arch string
        +Build() Bits
    }
    class remoteBuilder {
        -url string
        +Build() Bits
    }
    class tarballBuilder {
        -tarballPath string
        +Build() Bits
    }

    Builder <|-- dockerBuilder
    Builder <|-- remoteBuilder
    Builder <|-- tarballBuilder
    Builder ..> Bits : produces
```

*   **Source Build (`dockerBuilder`)**: Executes `make quick-release-images` inside the Kubernetes source directory. It targets specific binaries using `KUBE_EXTRA_WHAT`. For Kubernetes versions older than `v1.21.0-beta.1`, it falls back to `build/run.sh make all`. [pkg/build/nodeimage/internal/kube/builder_docker.go:53-146]()
*   **Remote/CI Build**: Downloads the `kubernetes-server-linux-$ARCH.tar.gz` archive and extracts it. [pkg/build/nodeimage/build.go:101-124]()

### Phase 2: Image Assembly

Once the `Bits` are ready, `buildContext.buildImage` performs the following:

1.  **Container Creation**: Starts a temporary container from the `baseImage`. [pkg/build/nodeimage/buildcontext.go:84]()
2.  **Binary Injection**: Copies Kubernetes binaries to `/usr/bin/` and sets execution permissions via `chmod +x`. [pkg/build/nodeimage/buildcontext.go:101-114]()
3.  **Image Sideloading**: Starts a temporary `containerd` instance inside the build container to import the core component tarballs (apiserver, proxy, etc.) into the internal storage. [pkg/build/nodeimage/imageimporter.go:36-65](), [pkg/build/nodeimage/buildcontext.go:130]()
4.  **Finalization**: Sets the `ENTRYPOINT` to `["/usr/local/bin/entrypoint", "/sbin/init"]`, clears proxy environment variables, and commits the container to a new image. [pkg/build/nodeimage/buildcontext.go:136-147]()

Sources: [pkg/build/nodeimage/buildcontext.go:77-151](), [pkg/build/nodeimage/imageimporter.go:26-93]()

## Cross-Compilation and Architecture

KIND supports building images for `amd64` and `arm64`. The architecture is determined by the `--arch` flag or defaults to the host's `runtime.GOARCH`.

*   **Architecture Verification**: The build process checks if the requested architecture is supported via `supportedArch`. [pkg/build/nodeimage/build.go:53-56](), [pkg/build/nodeimage/build.go:180-189]()
*   **Dockerized Build**: When building from source, `dockerBuilder` passes `KUBE_BUILD_PLATFORMS` to the Kubernetes make system to ensure binaries are compiled for the target architecture. [pkg/build/nodeimage/internal/kube/builder_docker.go:72]()
*   **Multi-Arch Manifests**: The `push-node.sh` script automates building for multiple architectures and combining them into a single manifest list using `docker manifest create`. [hack/release/build/push-node.sh:68-83]()

Sources: [pkg/build/nodeimage/build.go:38](), [pkg/build/nodeimage/internal/kube/builder_docker.go:148-150](), [hack/release/build/push-node.sh:40-41]()

## Implementation Details

### Image Importer

To populate the node image's internal container storage without a running Docker daemon, KIND uses a `containerdImporter`. This helper starts `containerd` inside the build container, waits for the socket at `/run/containerd/containerd.sock`, and uses `ctr` to import images.

```mermaid
sequenceDiagram
    participant BC as buildContext
    participant CI as containerdImporter
    participant C as Build Container

    BC->>CI: Prepare()
    CI->>C: nohup containerd &
    BC->>CI: WaitForReady()
    CI->>C: loop: check /run/containerd/containerd.sock
    CI->>C: ctr info
    BC->>CI: LoadCommand()
    BC->>C: cat image.tar | ctr images import -
    BC->>CI: End()
    CI->>C: pkill containerd
```

Sources: [pkg/build/nodeimage/imageimporter.go:36-93](), [pkg/build/nodeimage/buildcontext.go:130]()

### Flagpole and CLI Mapping

The `kind build node-image` command uses a `flagpole` struct to capture CLI arguments before passing them to the `nodeimage.Build` function via functional options.

| Flag | Flagpole Field | Default |
| :--- | :--- | :--- |
| `--type` | `BuildType` | `""` (Auto-detected) |
| `--image` | `Image` | `kindest/node:latest` |
| `--base-image` | `BaseImage` | `kindest/base:v...` |
| `--arch` | `Arch` | `runtime.GOARCH` |

Sources: [pkg/cmd/kind/build/nodeimage/nodeimage.go:29-35](), [pkg/cmd/kind/build/nodeimage/nodeimage.go:57-81](), [pkg/build/nodeimage/build.go:38-43]()

## Related Pages

*   [Node Image Architecture](#2.1) - Details on the internal structure of the resulting image.
*   [Creating Clusters](#3.1) - How to use the built image with `kind create cluster --image`.

Sources: [pkg/cmd/kind/build/nodeimage/nodeimage.go:17-27]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/apis/config/v1alpha4/default.go](pkg/apis/config/v1alpha4/default.go)
- [pkg/apis/config/v1alpha4/doc.go](pkg/apis/config/v1alpha4/doc.go)
- [pkg/apis/config/v1alpha4/types.go](pkg/apis/config/v1alpha4/types.go)
- [pkg/apis/config/v1alpha4/yaml.go](pkg/apis/config/v1alpha4/yaml.go)
- [pkg/apis/config/v1alpha4/zz_generated.deepcopy.go](pkg/apis/config/v1alpha4/zz_generated.deepcopy.go)
- [pkg/build/nodeimage/containerd.go](pkg/build/nodeimage/containerd.go)
- [pkg/cluster/internal/kubeadm/const.go](pkg/cluster/internal/kubeadm/const.go)
- [pkg/cluster/internal/kubeadm/doc.go](pkg/cluster/internal/kubeadm/doc.go)
- [pkg/cluster/internal/kubeconfig/internal/kubeconfig/encode.go](pkg/cluster/internal/kubeconfig/internal/kubeconfig/encode.go)
- [pkg/cluster/internal/kubeconfig/internal/kubeconfig/read.go](pkg/cluster/internal/kubeconfig/internal/kubeconfig/read.go)
- [pkg/cluster/internal/providers/docker/network_integration_test.go](pkg/cluster/internal/providers/docker/network_integration_test.go)
- [pkg/internal/apis/config/convert_v1alpha4.go](pkg/internal/apis/config/convert_v1alpha4.go)
- [pkg/internal/apis/config/default.go](pkg/internal/apis/config/default.go)
- [pkg/internal/apis/config/encoding/convert.go](pkg/internal/apis/config/encoding/convert.go)
- [pkg/internal/apis/config/encoding/load.go](pkg/internal/apis/config/encoding/load.go)
- [pkg/internal/apis/config/types.go](pkg/internal/apis/config/types.go)
- [pkg/internal/apis/config/validate.go](pkg/internal/apis/config/validate.go)
- [pkg/internal/apis/config/validate_test.go](pkg/internal/apis/config/validate_test.go)
- [pkg/internal/apis/config/zz_generated.deepcopy.go](pkg/internal/apis/config/zz_generated.deepcopy.go)
- [pkg/internal/patch/doc.go](pkg/internal/patch/doc.go)
- [pkg/internal/patch/json6902patch.go](pkg/internal/patch/json6902patch.go)
- [pkg/internal/patch/kubeadm_merge.go](pkg/internal/patch/kubeadm_merge.go)
- [pkg/internal/patch/kubeyaml.go](pkg/internal/patch/kubeyaml.go)
- [pkg/internal/patch/kubeyaml_test.go](pkg/internal/patch/kubeyaml_test.go)
- [pkg/internal/patch/matchinfo.go](pkg/internal/patch/matchinfo.go)
- [pkg/internal/patch/mergepatch.go](pkg/internal/patch/mergepatch.go)
- [pkg/internal/patch/resource.go](pkg/internal/patch/resource.go)
- [pkg/internal/patch/toml.go](pkg/internal/patch/toml.go)
- [pkg/internal/patch/toml_test.go](pkg/internal/patch/toml_test.go)
- [site/content/docs/user/kind-example-config.yaml](site/content/docs/user/kind-example-config.yaml)
- [site/data/apiVersions.yaml](site/data/apiVersions.yaml)
- [site/layouts/index.redirects](site/layouts/index.redirects)

</details>



This page documents the configuration system for KIND (Kubernetes IN Docker), which allows users to customize their local Kubernetes clusters. Configuration in KIND is handled through YAML files that specify cluster properties, node characteristics, networking options, and more. For specific details about cluster configuration options, see [Cluster Configuration Options](#4.1), and for networking-specific configuration, refer to [Networking Configuration](#4.2).

## Configuration File Format and Usage

KIND uses a YAML-based configuration format following Kubernetes conventions. Configuration files require specifying both the resource type and version:

```yaml
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
# additional configuration...
```

This minimal configuration is valid, and KIND will apply defaults for unspecified settings. To use a configuration file, pass it to the `kind create cluster` command:

```bash
kind create cluster --config=config.yaml
```

If there's a conflict between CLI parameters and configuration file values, the CLI parameters typically take precedence.

Sources: [site/content/docs/user/kind-example-config.yaml:3-4](), [pkg/apis/config/v1alpha4/types.go:19-27]()

## Configuration Structure and Components

The configuration is defined by the `Cluster` struct in the `v1alpha4` API package. This struct serves as the blueprint for the YAML configuration.

### Configuration Entity Mapping

The following diagram maps the high-level configuration concepts to the specific Go types defined in the codebase.

```mermaid
classDiagram
    class Cluster {
        +string Name
        +[]Node Nodes
        +Networking Networking
        +map[string]bool FeatureGates
        +map[string]string RuntimeConfig
        +[]string KubeadmConfigPatches
        +[]PatchJSON6902 KubeadmConfigPatchesJSON6902
        +[]string ContainerdConfigPatches
        +[]string ContainerdConfigPatchesJSON6902
    }
    class Node {
        +NodeRole Role
        +string Image
        +map[string]string Labels
        +[]Mount ExtraMounts
        +[]PortMapping ExtraPortMappings
        +[]string KubeadmConfigPatches
        +[]PatchJSON6902 KubeadmConfigPatchesJSON6902
    }
    class Networking {
        +ClusterIPFamily IPFamily
        +int32 APIServerPort
        +string APIServerAddress
        +string PodSubnet
        +string ServiceSubnet
        +bool DisableDefaultCNI
        +ProxyMode KubeProxyMode
        +[]string DNSSearch
    }
    class Mount {
        +string HostPath
        +string ContainerPath
        +bool Readonly
        +string Propagation
        +bool SelinuxRelabel
    }
    class PortMapping {
        +int32 ContainerPort
        +int32 HostPort
        +string ListenAddress
        +PortMappingProtocol Protocol
    }
    class PatchJSON6902 {
        +string Group
        +string Version
        +string Kind
        +string Patch
    }

    Cluster "1" *-- "many" Node : contains
    Cluster "1" *-- "1" Networking : configures
    Node "1" *-- "many" Mount : uses
    Node "1" *-- "many" PortMapping : uses
    Cluster "1" *-- "many" PatchJSON6902 : applies
    Node "1" *-- "many" PatchJSON6902 : applies

    style Cluster stroke-width:2px
    style Node stroke-width:2px
    style Networking stroke-width:2px
    style Mount stroke-width:2px
    style PortMapping stroke-width:2px
    style PatchJSON6902 stroke-width:2px
```

Sources: [pkg/apis/config/v1alpha4/types.go:19-87](), [pkg/apis/config/v1alpha4/types.go:96-151](), [pkg/apis/config/v1alpha4/types.go:160-196](), [pkg/apis/config/v1alpha4/types.go:205-210](), [pkg/apis/config/v1alpha4/types.go:219-224]()

## Configuration Processing Flow

When a user provides a configuration file, KIND performs a multi-step transformation: it parses the versioned API (v1alpha4), applies defaults, and converts it to an internal representation used by the cluster provider.

```mermaid
sequenceDiagram
    participant U as "User"
    participant L as "encoding.Load()"
    participant P as "encoding.Parse()"
    participant D as "v1alpha4.SetDefaultsCluster()"
    participant C as "config.Convertv1alpha4()"
    participant V as "config.Validate()"

    U->>L: kind create cluster --config=cfg.yaml
    L->>P: Read raw bytes (pkg/internal/apis/config/encoding/load.go:45-48)()
    P->>P: Unmarshal to v1alpha4.TypeMeta (pkg/internal/apis/config/encoding/load.go:58-61)()
    P->>P: Unmarshal to v1alpha4.Cluster (pkg/internal/apis/config/encoding/load.go:71-74)()
    P->>D: Apply v1alpha4 defaults (pkg/apis/config/v1alpha4/default.go:24-79)()
    P->>C: Convert to internal Cluster struct (pkg/internal/apis/config/encoding/load.go:76)()
    C->>V: Validate internal config (pkg/internal/apis/config/validate.go:37-102)()
    V-->>U: Proceed to Cluster Creation
```

Sources: [pkg/internal/apis/config/encoding/load.go:35-81](), [pkg/internal/apis/config/convert_v1alpha4.go:24-48](), [pkg/internal/apis/config/validate.go:37-102](), [pkg/apis/config/v1alpha4/default.go:24-79]()

## Cluster-Wide Configuration Options

### Cluster Name
You can give your cluster a custom name in the config, though it is overridden by the `--name` flag or `KIND_CLUSTER_NAME` environment variable.
```yaml
name: my-custom-cluster
```
Sources: [pkg/apis/config/v1alpha4/types.go:23-25](), [pkg/internal/apis/config/default.go:31-33]()

### Feature Gates and Runtime Config
Enable Kubernetes feature gates or toggle API server `--runtime-config` flags directly through the cluster object.
```yaml
featureGates:
  "CSIMigration": true
runtimeConfig:
  "api/alpha": "false"
```
Sources: [pkg/apis/config/v1alpha4/types.go:38-47]()

## Networking Configuration

The `networking` field controls the cluster's IP stack and service connectivity. For details, see [Networking Configuration](#4.2).

### IP Family and Subnets
KIND supports `ipv4`, `ipv6`, and `dual` stack families. Default subnets are automatically assigned based on the family if not provided.
*   **IPv4 Default**: Pod `10.244.0.0/16`, Service `10.96.0.0/16` [pkg/internal/apis/config/default.go:64-65](), [pkg/internal/apis/config/default.go:81-82]()
*   **IPv6 Default**: Pod `fd00:10:244::/56`, Service `fd00:10:96::/112` [pkg/internal/apis/config/default.go:66-69](), [pkg/internal/apis/config/default.go:83-84]()
*   **Dual-Stack Default**: Pod `10.244.0.0/16,fd00:10:244::/56`, Service `10.96.0.0/16,fd00:10:96::/112` [pkg/internal/apis/config/default.go:70-71](), [pkg/internal/apis/config/default.go:85-86]()

Sources: [pkg/internal/apis/config/default.go:63-88]()

### API Server and CNI
The API server typically listens on `127.0.0.1` at a random port to allow multiple clusters on one host. Users can also set `disableDefaultCNI: true` to bypass the installation of `kindnetd`.

Sources: [pkg/apis/config/v1alpha4/types.go:167-191]()

## Node Configuration

Nodes are the building blocks of the cluster. Each node entry in the `nodes` list corresponds to a container. For details, see [Cluster Configuration Options](#4.1).

### Roles and Topology
Nodes can have the role `control-plane` or `worker`. If multiple control-plane nodes are defined, KIND implicitly provisions an external load balancer.
```yaml
nodes:
- role: control-plane
- role: control-plane
- role: worker
```
Sources: [pkg/apis/config/v1alpha4/types.go:27-31](), [pkg/internal/apis/config/types.go:115-123]()

### Per-Node Customization
*   **ExtraMounts**: Bind host paths to the node container. [pkg/apis/config/v1alpha4/types.go:116-118]()
*   **ExtraPortMappings**: Expose container ports to the host (essential for Ingress). [pkg/apis/config/v1alpha4/types.go:120-122]()
*   **Labels**: Apply Kubernetes labels to the node during registration. [pkg/apis/config/v1alpha4/types.go:111-112]()

Sources: [pkg/apis/config/v1alpha4/types.go:111-122]()

## Kubeadm and Containerd Customization

KIND allows deep customization of the underlying components via patches. For details, see [Cluster Configuration Options](#4.1).

### Kubeadm Patches
Users can provide `kubeadmConfigPatches` (Strategic Merge Patches) or `kubeadmConfigPatchesJSON6902` to modify the configuration generated for `kubeadm init` or `kubeadm join`.
```yaml
kubeadmConfigPatches:
- |
  apiVersion: kubelet.config.k8s.io/v1beta1
  kind: KubeletConfiguration
  evictionHard:
    nodefs.available: "0%"
kubeadmConfigPatchesJSON6902:
- group: kubeadm.k8s.io
  version: v1beta3
  kind: ClusterConfiguration
  patch: |
    - op: add
      path: /apiServer/certSANs/-
      value: my-hostname
```
Sources: [pkg/apis/config/v1alpha4/types.go:49-73](), [site/content/docs/user/kind-example-config.yaml:5-21]()

### Containerd Patches
Similarly, `containerdConfigPatches` allow merging TOML snippets into the node's containerd configuration, which is useful for configuring private registries or mirror settings. `ContainerdConfigPatchesJSON6902` provides JSON 6902 patches for containerd configuration.

Sources: [pkg/apis/config/v1alpha4/types.go:75-86]()

## Configuration Validation

KIND validates the configuration using the `Validate()` method on the internal cluster object. This ensures that:
1.  At least one `control-plane` node exists. [pkg/internal/apis/config/validate.go:91-96]()
2.  IP families match the provided subnets. [pkg/internal/apis/config/validate.go:55-58](), [pkg/internal/apis/config/validate.go:60-63]()
3.  Port mappings do not conflict. [pkg/internal/apis/config/validate.go:144-209]()
4.  Cluster names are valid for container runtimes. [pkg/internal/apis/config/validate.go:40-43]()

Sources: [pkg/internal/apis/config/validate.go:37-102](), [pkg/internal/apis/config/validate.go:144-209]()

## Child Pages
For more detailed information, please refer to:
-   [Cluster Configuration Options](#4.1) — Detailed node roles, mounts, and patches.
-   [Networking Configuration](#4.2) — IP families, subnets, and registry integration.

---

# Page: Cluster Configuration Options

# Cluster Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/apis/config/v1alpha4/default.go](pkg/apis/config/v1alpha4/default.go)
- [pkg/apis/config/v1alpha4/doc.go](pkg/apis/config/v1alpha4/doc.go)
- [pkg/apis/config/v1alpha4/types.go](pkg/apis/config/v1alpha4/types.go)
- [pkg/apis/config/v1alpha4/yaml.go](pkg/apis/config/v1alpha4/yaml.go)
- [pkg/build/nodeimage/containerd.go](pkg/build/nodeimage/containerd.go)
- [pkg/cluster/internal/kubeconfig/internal/kubeconfig/encode.go](pkg/cluster/internal/kubeconfig/internal/kubeconfig/encode.go)
- [pkg/cluster/internal/kubeconfig/internal/kubeconfig/read.go](pkg/cluster/internal/kubeconfig/internal/kubeconfig/read.go)
- [pkg/internal/apis/config/convert_v1alpha4.go](pkg/internal/apis/config/convert_v1alpha4.go)
- [pkg/internal/apis/config/default.go](pkg/internal/apis/config/default.go)
- [pkg/internal/apis/config/encoding/convert.go](pkg/internal/apis/config/encoding/convert.go)
- [pkg/internal/apis/config/encoding/load.go](pkg/internal/apis/config/encoding/load.go)
- [pkg/internal/apis/config/encoding/load_test.go](pkg/internal/apis/config/encoding/load_test.go)
- [pkg/internal/apis/config/encoding/testdata/invalid-kind.yaml](pkg/internal/apis/config/encoding/testdata/invalid-kind.yaml)
- [pkg/internal/apis/config/encoding/testdata/v1alpha4/invalid-bad-indent.yaml](pkg/internal/apis/config/encoding/testdata/v1alpha4/invalid-bad-indent.yaml)
- [pkg/internal/apis/config/encoding/testdata/v1alpha4/invalid-bogus-field.yaml](pkg/internal/apis/config/encoding/testdata/v1alpha4/invalid-bogus-field.yaml)
- [pkg/internal/apis/config/encoding/testdata/v1alpha4/valid-full-ha.yaml](pkg/internal/apis/config/encoding/testdata/v1alpha4/valid-full-ha.yaml)
- [pkg/internal/apis/config/encoding/testdata/v1alpha4/valid-kind-patches.yaml](pkg/internal/apis/config/encoding/testdata/v1alpha4/valid-kind-patches.yaml)
- [pkg/internal/apis/config/encoding/testdata/v1alpha4/valid-kind-workers-patches.yaml](pkg/internal/apis/config/encoding/testdata/v1alpha4/valid-kind-workers-patches.yaml)
- [pkg/internal/apis/config/encoding/testdata/v1alpha4/valid-many-fields.yaml](pkg/internal/apis/config/encoding/testdata/v1alpha4/valid-many-fields.yaml)
- [pkg/internal/apis/config/encoding/testdata/v1alpha4/valid-minimal-two-nodes.yaml](pkg/internal/apis/config/encoding/testdata/v1alpha4/valid-minimal-two-nodes.yaml)
- [pkg/internal/apis/config/encoding/testdata/v1alpha4/valid-minimal.yaml](pkg/internal/apis/config/encoding/testdata/v1alpha4/valid-minimal.yaml)
- [pkg/internal/apis/config/encoding/testdata/v1alpha4/valid-port-and-mount.yaml](pkg/internal/apis/config/encoding/testdata/v1alpha4/valid-port-and-mount.yaml)
- [pkg/internal/apis/config/types.go](pkg/internal/apis/config/types.go)
- [pkg/internal/apis/config/validate.go](pkg/internal/apis/config/validate.go)
- [pkg/internal/apis/config/validate_test.go](pkg/internal/apis/config/validate_test.go)
- [pkg/internal/patch/toml.go](pkg/internal/patch/toml.go)
- [pkg/internal/patch/toml_test.go](pkg/internal/patch/toml_test.go)
- [site/content/docs/user/configuration.md](site/content/docs/user/configuration.md)
- [site/content/docs/user/ingress.md](site/content/docs/user/ingress.md)
- [site/content/docs/user/rootless.md](site/content/docs/user/rootless.md)
- [site/static/examples/config-with-mounts.yaml](site/static/examples/config-with-mounts.yaml)
- [site/static/examples/config-with-port-mapping.yaml](site/static/examples/config-with-port-mapping.yaml)
- [site/static/examples/ingress/usage.yaml](site/static/examples/ingress/usage.yaml)

</details>



This page documents the available configuration options for KIND (Kubernetes IN Docker) clusters. It covers how to customize cluster creation through a configuration file, including networking settings, node configurations, feature gates, and advanced options using the `v1alpha4` schema.

## Configuration File Basics

KIND uses YAML configuration files that follow Kubernetes-style versioning. The current version is `kind.x-k8s.io/v1alpha4`. To use a configuration file when creating a cluster, use the `--config` flag:

```bash
kind create cluster --config=config.yaml
```

A minimal valid configuration looks like:

```yaml
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
```

This minimal configuration will create a single-node cluster with default settings. Any values not specified in the config file will use KIND's built-in defaults.

Sources: [pkg/apis/config/v1alpha4/types.go:20-25](), [pkg/apis/config/v1alpha4/types.go:89-94](), [pkg/internal/apis/config/encoding/load.go:64-77]()

## Configuration Data Flow

The following diagram illustrates how cluster configuration is loaded, converted, and validated within the codebase.

### Configuration Processing Pipeline
```mermaid
graph TD
    "YAML_File"["YAML Config File"] -- "encoding.Parse()" --> "v1alpha4.Cluster"["v1alpha4.Cluster Struct"]
    "v1alpha4.Cluster" -- "config.Convertv1alpha4()" --> "Internal_Cluster"["Internal Cluster Struct"]
    "Internal_Cluster" -- "config.SetDefaultsCluster()" --> "Defaulted_Cluster"["Defaulted Cluster Struct"]
    "Defaulted_Cluster" -- "Cluster.Validate()" --> "Ready_Config"["Validated Internal Config"]

    subgraph "pkg/internal/apis/config/encoding/load.go"
    "encoding.Parse()"
    end

    subgraph "pkg/internal/apis/config/convert_v1alpha4.go"
    "config.Convertv1alpha4()"
    end

    subgraph "pkg/internal/apis/config/default.go"
    "config.SetDefaultsCluster()"
    end

    subgraph "pkg/internal/apis/config/validate.go"
    "Cluster.Validate()"
    end
```
Sources: [pkg/internal/apis/config/encoding/load.go:56-81](), [pkg/internal/apis/config/convert_v1alpha4.go:24-48](), [pkg/internal/apis/config/default.go:29-93](), [pkg/internal/apis/config/validate.go:37-102]()

## Cluster-Wide Configuration Options

### Name
You can give your cluster a custom name. This will be overridden by the `--name` flag or `KIND_CLUSTER_NAME` environment variable if present.
```yaml
name: my-custom-cluster
```
Sources: [pkg/apis/config/v1alpha4/types.go:23-25](), [pkg/internal/apis/config/default.go:31-33]()

### Feature Gates
A map of Kubernetes feature gates to enable or disable. These are passed to all Kubernetes components as flags or in config.
```yaml
featureGates:
  "CSIMigration": true
```
Sources: [pkg/apis/config/v1alpha4/types.go:38-42](), [pkg/internal/apis/config/types.go:42-46]()

### Runtime Config
Keys and values translated into `--runtime-config` values for the `kube-apiserver`, primarily used to enable alpha APIs.
```yaml
runtimeConfig:
  "api/alpha": "true"
```
Sources: [pkg/apis/config/v1alpha4/types.go:44-47](), [pkg/internal/apis/config/types.go:48-51]()

## Networking Configuration

The `Networking` struct manages cluster-wide network settings.

| Field | Description | Default |
|-------|-------------|---------|
| `ipFamily` | Cluster network model (`ipv4`, `ipv6`, or `dual`) | `ipv4` |
| `apiServerAddress` | The IP address for the API Server to listen on | `127.0.0.1` (IPv4) or `::1` (IPv6) |
| `apiServerPort` | The host port for the API Server | Random (or `-1` for backend choice) |
| `podSubnet` | CIDR used for pod IPs | `10.244.0.0/16` (IPv4), `fd00:10:244::/56` (IPv6) |
| `serviceSubnet` | CIDR used for service VIPs | `10.96.0.0/16` (IPv4), `fd00:10:96::/112` (IPv6) |
| `kubeProxyMode` | Mode for kube-proxy (`iptables`, `ipvs`, `nftables`, `none`) | `iptables` |
| `disableDefaultCNI` | If true, `kindnetd` is not installed | `false` |

Sources: [pkg/apis/config/v1alpha4/types.go:164-194](), [pkg/internal/apis/config/types.go:126-155](), [pkg/internal/apis/config/default.go:50-92]()

## Node Configuration

The `Nodes` list defines the topology of the cluster. If unset, it defaults to a single `control-plane` node.

### Node Roles
- `control-plane`: Identifies a node that hosts a Kubernetes control-plane. In single-node clusters, control-plane nodes also act as worker nodes. [pkg/internal/apis/config/types.go:116-120]()
- `worker`: Identifies a node that hosts a Kubernetes worker. [pkg/internal/apis/config/types.go:121-122]()

Sources: [pkg/apis/config/v1alpha4/types.go:156-162](), [pkg/internal/apis/config/types.go:115-123]()

### Node Entity Mapping
The following diagram bridges the YAML configuration fields to the internal Go structs used during cluster provisioning.

```mermaid
classDiagram
    class Node {
        +NodeRole Role
        +string Image
        +map[string]string Labels
        +[]Mount ExtraMounts
        +[]PortMapping ExtraPortMappings
        +[]string KubeadmConfigPatches
        +[]PatchJSON6902 KubeadmConfigPatchesJSON6902
    }
    class Mount {
        +string HostPath
        +string ContainerPath
        +bool Readonly
        +MountPropagation Propagation
        +bool SelinuxRelabel
    }
    class PortMapping {
        +int32 ContainerPort
        +int32 HostPort
        +string ListenAddress
        +PortMappingProtocol Protocol
    }
    class PatchJSON6902 {
        +string Group
        +string Version
        +string Kind
        +string Patch
    }
    Node "1" *-- "many" Mount : ExtraMounts
    Node "1" *-- "many" PortMapping : ExtraPortMappings
    Node "1" *-- "many" PatchJSON6902 : KubeadmConfigPatchesJSON6902
```
Sources: [pkg/apis/config/v1alpha4/types.go:99-151](), [pkg/apis/config/v1alpha4/types.go:236-258](), [pkg/apis/config/v1alpha4/types.go:266-282](), [pkg/apis/config/v1alpha4/types.go:284-290]()

### ExtraMounts and ExtraPortMappings
- **extraMounts**: Describes additional mount points for the node container. These may be used to bind a hostPath. [pkg/apis/config/v1alpha4/types.go:116-118]()
  - Example:
    ```yaml
    nodes:
    - role: control-plane
      extraMounts:
      - hostPath: /path/to/my/data
        containerPath: /my/data
        readOnly: true
        propagation: Bidirectional
        selinuxRelabel: true
    ```
- **extraPortMappings**: Describes additional port mappings for the node container binded to a host Port. [pkg/apis/config/v1alpha4/types.go:120-122]()
  - Example:
    ```yaml
    nodes:
    - role: control-plane
      extraPortMappings:
      - containerPort: 80
        hostPort: 8080
        listenAddress: "127.0.0.1"
        protocol: TCP
    ```
  - For rootless container runtimes, special host requirements apply for binding to privileged ports (e.g., 80, 443). [site/content/docs/user/rootless.md:175-207]()

Sources: [pkg/apis/config/v1alpha4/types.go:116-122](), [site/static/examples/config-with-mounts.yaml:1-34]()

## Advanced Patching

KIND supports several patching mechanisms to customize component configuration without maintaining a custom node image.

### Kubeadm Config Patches
Applied to the generated `kubeadm` config. The `kind` field must match the target object, and if `apiVersion` is specified, it will only be applied to matching objects. Cluster-level patches are applied before node-level patches.
- `kubeadmConfigPatches`: Inline YAML blob-strings applied as merge patches. [pkg/apis/config/v1alpha4/types.go:49-58]()
- `kubeadmConfigPatchesJSON6902`: Applied as JSON 6902 patches. [pkg/apis/config/v1alpha4/types.go:60-73]()

Sources: [pkg/apis/config/v1alpha4/types.go:49-73](), [pkg/internal/apis/config/types.go:53-61]()

### Containerd Config Patches
Applied to every node's `containerd` config in the order listed.
- `containerdConfigPatches`: TOML strings applied as merge patches. If the `version` field in these patches doesn't match `containerd` config, it will not be applied. [pkg/apis/config/v1alpha4/types.go:75-80]()
- `containerdConfigPatchesJSON6902`: YAML or JSON formatting RFC 6902 JSON patches. These are not currently version-aware. [pkg/apis/config/v1alpha4/types.go:82-86]()

Sources: [pkg/apis/config/v1alpha4/types.go:75-86](), [pkg/internal/patch/toml.go:33-80]()

## Validation Logic

KIND performs extensive validation on the final configuration before proceeding with cluster creation. The `Validate()` method of the `Cluster` struct orchestrates these checks. [pkg/internal/apis/config/validate.go:37-102]()

| Component | Validation Rule |
|-----------|-----------------|
| **Cluster Name** | Must match regex `^[a-z0-9.-]+$` [pkg/internal/apis/config/validate.go:41-44]() |
| **Node Roles** | Must have at least one `control-plane` node [pkg/internal/apis/config/validate.go:92-96]() |
| **Subnets** | Must be valid CIDRs matching the chosen `ipFamily` [pkg/internal/apis/config/validate.go:61-68]() |
| **Ports** | Host and Container ports must be in range -1 to 65535 (inclusive) [pkg/internal/apis/config/validate.go:211-217]() |
| **Port Duplicates** | Checks for duplicate `ListenAddress:HostPort/Protocol` combinations [pkg/internal/apis/config/validate.go:144-209]() |

Sources: [pkg/internal/apis/config/validate.go:33-102](), [pkg/internal/apis/config/validate.go:144-209](), [pkg/internal/apis/config/validate.go:211-217]()

---

# Page: Networking Configuration

# Networking Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hack/make-rules/test.sh](hack/make-rules/test.sh)
- [pkg/cluster/internal/providers/docker/network.go](pkg/cluster/internal/providers/docker/network.go)
- [pkg/cluster/internal/providers/docker/network_test.go](pkg/cluster/internal/providers/docker/network_test.go)
- [pkg/cluster/internal/providers/podman/network.go](pkg/cluster/internal/providers/podman/network.go)
- [pkg/internal/cli/override.go](pkg/internal/cli/override.go)
- [pkg/internal/integration/integration.go](pkg/internal/integration/integration.go)
- [site/content/docs/user/configuration.md](site/content/docs/user/configuration.md)
- [site/content/docs/user/ingress.md](site/content/docs/user/ingress.md)
- [site/content/docs/user/local-registry.md](site/content/docs/user/local-registry.md)
- [site/content/docs/user/private-registries.md](site/content/docs/user/private-registries.md)
- [site/content/docs/user/rootless.md](site/content/docs/user/rootless.md)
- [site/static/examples/ingress/usage.yaml](site/static/examples/ingress/usage.yaml)
- [site/static/examples/kind-gcr.sh](site/static/examples/kind-gcr.sh)
- [site/static/examples/kind-with-registry.sh](site/static/examples/kind-with-registry.sh)

</details>



This page documents how to configure networking for KIND (Kubernetes IN Docker) clusters. KIND provides flexible networking options that allow you to customize IP address families, subnets, and other network-related settings to suit your specific requirements.

## Overview of KIND's Networking

KIND's networking system is built to provide a seamless Kubernetes networking experience while running inside Docker containers. It manages node-to-node connectivity via a dedicated Docker network and pod-to-pod connectivity via a custom CNI.

```mermaid
flowchart TD
    subgraph "Host Machine"
        DockerNetwork["Docker Network: 'kind'"]
        HostNetwork["Host Network"]
    end
    
    subgraph "KIND Cluster"
        subgraph "Control Plane Node"
            CP_CNI["kindnetd CNI"]
            CP_kubelet["kubelet"]
            CP_kube_proxy["kube-proxy"]
        end
        
        subgraph "Worker Nodes"
            W_CNI["kindnetd CNI"]
            W_kubelet["kubelet"] 
            W_kube_proxy["kube-proxy"]
        end
    end
    
    DockerNetwork <--> CP_CNI
    DockerNetwork <--> W_CNI
    CP_CNI <--> W_CNI
    DockerNetwork <--> HostNetwork
```

Sources: 
- [site/content/docs/user/configuration.md:202-203]()
- [site/static/examples/kind-with-registry.sh:48-52]()

## Network Configuration Options

KIND provides various network configuration options through the `networking` field in the `Cluster` configuration (API version `v1alpha4`).

```yaml
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
networking:
  ipFamily: ipv4
  apiServerAddress: "127.0.0.1"
  apiServerPort: 6443
  podSubnet: "10.244.0.0/16"
  serviceSubnet: "10.96.0.0/16"
  kubeProxyMode: "iptables"
  disableDefaultCNI: false
```

Sources:
- [site/content/docs/user/configuration.md:23-24]()
- [site/content/docs/user/configuration.md:100-101]()

### IP Family

The `ipFamily` field determines the IP protocol used by the cluster. KIND supports IPv4 (default), IPv6, and Dual-Stack.

| Value | Description | Requirements |
|-------|-------------|--------------|
| `ipv4` | IPv4-only cluster (default) | Standard Docker/Podman setup. |
| `ipv6` | IPv6-only cluster | Host must have IPv6 enabled (`net.ipv6.conf.all.disable_ipv6 = 0`). |
| `dual` | Dual-stack cluster | KIND 0.11+ and Kubernetes 1.20+. |

**Note on IPv6 for Windows/macOS**: Because IPv6 port forwards do not work on these platforms, you must set `apiServerAddress: 127.0.0.1` to use an IPv4 forward for the API Server. [site/content/docs/user/configuration.md:122-132]()

Sources:
- [site/content/docs/user/configuration.md:104-151]()
- [hack/ci/e2e-k8s.sh:102-102]()

### Pod and Service Subnets

You can customize the CIDR ranges for pods and services. Default values are assigned based on the `ipFamily`.

| IP Family | Pod Subnet | Service Subnet |
|-----------|------------|----------------|
| IPv4 | `10.244.0.0/16` | `10.96.0.0/16` |
| IPv6 | `fd00:10:244::/56` | `fd00:10:96::/112` |

Example custom configuration:
```yaml
networking:
  podSubnet: "10.244.0.0/16"
  serviceSubnet: "10.96.0.0/12"
```

Sources:
- [site/content/docs/user/configuration.md:174-198]()

### KubeProxy Mode

`kubeProxyMode` controls how `kube-proxy` handles service routing. While `iptables` is the default, other modes like `ipvs` or `nftables` (in newer K8s versions) can be configured.

Sources:
- [site/content/docs/user/configuration.md:219-221]()
- [hack/ci/e2e-k8s.sh:103-103]()

### API Server Access

By default, the API server listens on a random port on `127.0.0.1`. It is **strongly recommended** to keep the default address for security.

```yaml
networking:
  apiServerAddress: "127.0.0.1"
  apiServerPort: 6443
```

Sources:
- [site/content/docs/user/configuration.md:153-172]()

### Disabling Default CNI

KIND ships with `kindnetd`, a simple CNI based on `ptp` and `host-local` plugins. To use a different CNI (e.g., Calico, Cilium), set `disableDefaultCNI: true`. [site/content/docs/user/configuration.md:200-205]()

```yaml
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
networking:
  disableDefaultCNI: true
```

Sources:
- [site/content/docs/user/configuration.md:200-216]()

---

## Local and Private Registry Integration

KIND supports several methods for using container registries that are not public.

### Local Registry Integration
To avoid pushing images to a remote registry, you can run a local registry container and connect it to the KIND network.

```mermaid
flowchart LR
    subgraph "Host"
        Registry["Local Registry Container\n(localhost:5001)"]
    end
    subgraph "KIND Cluster"
        Node["KIND Node"]
        Pod["Pod"]
    end
    Registry -- "Connected to 'kind' network" --- Node
    Node -- "Pulls from" --- Registry
```
Title: "Local Registry Integration"
Sources:
- [site/static/examples/kind-with-registry.sh:4-52]()
- [site/content/docs/user/local-registry.md:14-57]()

The standard implementation involves:
1. Creating a registry container (e.g., `registry:3`). [site/static/examples/kind-with-registry.sh:19-25]()
2. Connecting the registry to the `kind` Docker network. [site/static/examples/kind-with-registry.sh:63-66]()
3. Configuring `containerd` via `containerdConfigPatches` to map `localhost:5001` to the registry container. [site/static/examples/kind-with-registry.sh:37-59]()

### Private Registry Authentication
For registries requiring credentials (like GCR), there are three main approaches:

1.  **ImagePullSecrets**: Standard Kubernetes mechanism. [site/content/docs/user/private-registries.md:15-20]()
2.  **Side-loading**: Use `kind load docker-image <image>` to move images from the host directly into the node's container runtime. [site/content/docs/user/private-registries.md:27-32]()
3.  **Node Credentials**: Mount a `config.json` to `/var/lib/kubelet/config.json` on each node or manually `docker cp` credentials and restart the `kubelet` service. [site/content/docs/user/private-registries.md:39-54]()

```mermaid
graph TD
    A[Private Registry Authentication] --> B{Method?};
    B -- "Kubernetes Native" --> C[ImagePullSecrets];
    B -- "Host-based Image Transfer" --> D[Side-Load Images with `kind load`];
    B -- "Direct Node Configuration" --> E[Add Credentials to Nodes];
    E -- "Persistent" --> F[Mount `config.json` via `extraMounts`];
    E -- "Programmatic / Temporary" --> G[Copy `config.json` and Restart Kubelet];
    G -- "Example: GCR Access Token" --> H[Use `gcloud auth print-access-token` and `docker login`];
    G -- "Example: GCR Service Account" --> I[Use `cat keyfile.json` and `docker login`];
```
Title: "Private Registry Authentication Methods"
Sources:
- [site/content/docs/user/private-registries.md:15-82]()
- [site/static/examples/kind-gcr.sh:31-38]()

---

## Rootless Networking Considerations

When running KIND in rootless mode (Docker/Podman rootless), certain networking features are restricted.

### Kernel Module Requirements
Rootless containers often lack host-level `iptables` modules. You must manually load them on the host:
- `ip_tables`, `iptable_nat`, `ip6_tables`, `ip6table_nat`. [site/content/docs/user/rootless.md:92-95]()

```mermaid
graph TD
    A[Rootless Container Runtime] --> B{Networking Component Requires iptables?};
    B -- "Yes" --> C[Check Host Kernel Modules];
    C -- "Missing Modules" --> D[Load `ip6_tables`, `ip6table_nat`, `ip_tables`, `iptable_nat`];
    D --> E[Restart `systemd-modules-load.service` or Reboot];
    C -- "Modules Present" --> F[Proceed with Networking];
```
Title: "Rootless Networking: iptables Module Check"
Sources:
- [site/content/docs/user/rootless.md:77-120]()

### Privileged Ports
Rootless runtimes cannot bind to ports < 1024. If using `extraPortMappings` for Ingress (ports 80/443), you must either:
1.  Map to high ports (e.g., `hostPort: 8080`). [site/content/docs/user/rootless.md:188-195]()
2.  Lower the privileged port start: `sysctl net.ipv4.ip_unprivileged_port_start=80`. [site/content/docs/user/rootless.md:207-216]()

Sources:
- [site/content/docs/user/rootless.md:77-120]()
- [site/content/docs/user/rootless.md:174-216]()

## Ingress Support

Since `cloud-provider-kind` v0.9.0, KIND natively supports `LoadBalancer` services, which simplifies Ingress setup. [site/content/docs/user/ingress.md:12-13]()

1.  Create the cluster. [site/content/docs/user/ingress.md:33]()
2.  Run `cloud-provider-kind`. [site/content/docs/user/ingress.md:30-31]()
3.  Deploy an Ingress controller or use the built-in support. [site/content/docs/user/ingress.md:18-22]()
4.  The Ingress will receive an `External IP` from the Docker network range (e.g., `172.18.0.5`). [site/content/docs/user/ingress.md:56-57]()

Sources:
- [site/content/docs/user/ingress.md:11-58]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/content/docs/contributing/development.md](site/content/docs/contributing/development.md)
- [site/content/docs/user/configuration.md](site/content/docs/user/configuration.md)
- [site/content/docs/user/ingress.md](site/content/docs/user/ingress.md)
- [site/content/docs/user/known-issues.md](site/content/docs/user/known-issues.md)
- [site/content/docs/user/loadbalancer.md](site/content/docs/user/loadbalancer.md)
- [site/content/docs/user/resources.md](site/content/docs/user/resources.md)
- [site/content/docs/user/rootless.md](site/content/docs/user/rootless.md)
- [site/content/docs/user/using-wsl2.md](site/content/docs/user/using-wsl2.md)
- [site/content/docs/user/working-offline.md](site/content/docs/user/working-offline.md)
- [site/static/examples/ingress/usage.yaml](site/static/examples/ingress/usage.yaml)
- [site/static/examples/loadbalancer/usage.yaml](site/static/examples/loadbalancer/usage.yaml)

</details>



This page covers advanced usage scenarios and features of KIND (Kubernetes IN Docker) that go beyond basic cluster creation. These topics include high-level networking integrations, environment-specific configurations like WSL2, and specialized operation modes such as rootless or offline usage.

For specific detailed guides on these topics, refer to the following child pages:
- [Setting Up Ingress](#5.1) — Configuring Ingress controllers and port mappings.
- [Using KIND with WSL2](#5.2) — Running KIND on Windows Subsystem for Linux 2.
- [Using Load Balancers](#5.3) — Implementing `LoadBalancer` services via `cloud-provider-kind`.
- [Rootless and Offline Usage](#5.4) — Running without root privileges or internet access.

## Multi-Node and High Availability Clusters

KIND supports creating clusters with multiple nodes, including high-availability (HA) control plane configurations.

### Multi-Node Cluster Configuration

You can create a multi-node cluster by specifying multiple nodes in your cluster configuration file:

```yaml
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
nodes:
- role: control-plane
- role: worker
- role: worker
```

This creates a cluster with one control plane node and two worker nodes. While these additional nodes don't add more real compute capacity (as they all run on the same host), they are useful for testing Kubernetes features like scheduling, node affinity, and rolling updates.

Sources: [site/content/docs/user/configuration.md:21-27](), [site/content/docs/user/configuration.md:39-40]()

### High Availability Control Plane

For testing HA configurations, you can create a cluster with multiple control plane nodes. KIND handles the automated setup of an external load balancer (based on HAProxy) to front the API servers when multiple control plane nodes are detected.

```yaml
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
nodes:
- role: control-plane
- role: control-plane
- role: control-plane
- role: worker
```

Sources: [site/content/docs/user/configuration.md:163-167]()

## Advanced Networking and Service Exposure

KIND offers several advanced networking options for specific use cases, ranging from IP family selection to custom CNI implementations.

### IP Family Configuration

By default, KIND uses IPv4. However, you can configure IPv6-only or dual-stack clusters by setting the `ipFamily` under the `networking` field in the `v1alpha4` configuration.

```yaml
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
networking:
  ipFamily: dual # Options: ipv4, ipv6, dual
```

Sources: [site/content/docs/user/configuration.md:104-106](), [site/content/docs/user/configuration.md:143-151]()

### Customizing Service Exposure

KIND allows you to map ports from the host to the KIND nodes using `extraPortMappings`. This is essential for exposing services like Ingress controllers on ports 80 and 443.

```yaml
nodes:
- role: control-plane
  extraPortMappings:
  - containerPort: 80
    hostPort: 80
    protocol: TCP
```

For details on integrating with external traffic, see [Setting Up Ingress](#5.1) and [Using Load Balancers](#5.3).

Sources: [site/content/docs/user/configuration.md:155-167](), [site/content/docs/user/ingress.md:14-22]()

### Networking Component Relationship

The following diagram bridges the high-level networking concepts to the specific configuration entities used in the KIND codebase.

**Diagram: Networking Entity Mapping**
```mermaid
graph TD
    subgraph "Cluster Configuration (v1alpha4)"
        Config["Cluster Struct"]
        NetOpts["Networking Struct"]
        PortMap["ExtraPortMapping Struct"]
    end

    subgraph "Code Implementation"
        Kindnetd["kindnetd (CNI)"]
        KubeProxy["kube-proxy (iptables/ipvs/nftables)"]
        LB["cloud-provider-kind"]
    end

    Config -->|"contains"| NetOpts
    NetOpts -->|"ipFamily"| Kindnetd
    NetOpts -->|"kubeProxyMode"| KubeProxy
    PortMap -->|"hostPort mapping"| DockerRuntime["Container Runtime Port Forwarding"]
    LB -.->|"provisions"| ExternalLB["LoadBalancer Service"]

```
Sources: [site/content/docs/user/configuration.md:39-40](), [site/content/docs/user/configuration.md:99-106](), [site/content/docs/user/configuration.md:200-216]()

## Environment-Specific Usage

### WSL2 (Windows Subsystem for Linux)
KIND is fully compatible with WSL2, but users may need to address kernel module limitations (e.g., `xt_recent` for session affinity) by building custom kernels. For details, see [Using KIND with WSL2](#5.2).

Sources: [site/content/docs/user/using-wsl2.md:9-12](), [site/content/docs/user/using-wsl2.md:96-100]()

### Rootless Operation
KIND supports Rootless Docker, Podman, and nerdctl. This requires a host with cgroup v2 and specific systemd configurations to delegate controllers to the user session. For details, see [Rootless and Offline Usage](#5.4).

Sources: [site/content/docs/user/rootless.md:9-15](), [site/content/docs/user/rootless.md:19-32]()

## Troubleshooting and Diagnostics

When working with advanced configurations, the primary diagnostic tool is the log export command.

```bash
kind export logs
```

If a cluster fails to start during complex provisioning (e.g., custom `kubeadmConfigPatches`), use the `--retain` flag to keep the failed node containers alive for manual inspection via `docker exec`.

Sources: [site/content/docs/user/known-issues.md:46-49]()

### Advanced Workflow Visualization

This diagram illustrates how advanced user configurations (like patches and mounts) flow through the KIND provisioner to the final Kubernetes components.

**Diagram: Configuration Injection Flow**
```mermaid
graph LR
    subgraph "Input Space"
        YAML["Cluster Config (YAML)"]
        Patches["kubeadmConfigPatches"]
        Mounts["extraMounts"]
    end

    subgraph "KIND Internal Logic"
        Provisioner["Cluster Provisioner"]
        Kubeadm["kubeadm init/join"]
    end

    subgraph "Resulting Node"
        Kubelet["kubelet.service"]
        APIServer["kube-apiserver.yaml"]
        StaticPods["/etc/kubernetes/manifests"]
    end

    YAML --> Provisioner
    Patches --> Kubeadm
    Mounts --> Provisioner
    Provisioner --> Kubeadm
    Kubeadm --> APIServer
    Provisioner --> Kubelet
    Provisioner --> StaticPods
```
Sources: [site/content/docs/user/configuration.md:292-304](), [site/content/docs/user/configuration.md:413-428]()

---

# Page: Setting Up Ingress

# Setting Up Ingress

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/content/docs/user/configuration.md](site/content/docs/user/configuration.md)
- [site/content/docs/user/ingress.md](site/content/docs/user/ingress.md)
- [site/content/docs/user/rootless.md](site/content/docs/user/rootless.md)
- [site/static/examples/config-with-port-mapping.yaml](site/static/examples/config-with-port-mapping.yaml)
- [site/static/examples/ingress/deploy-ingress-nginx.yaml](site/static/examples/ingress/deploy-ingress-nginx.yaml)
- [site/static/examples/ingress/usage.yaml](site/static/examples/ingress/usage.yaml)

</details>



## Purpose and Scope

This document provides a technical guide for setting up Ingress controllers in a KIND (Kubernetes IN Docker) cluster. Ingress exposes HTTP and HTTPS routes from outside the cluster to services within the cluster [site/content/docs/user/ingress.md:9-16](). This guide covers native Ingress support via `cloud-provider-kind`, the `extraPortMappings` configuration for local development, and specific requirements for rootless environments.

## Native Ingress with cloud-provider-kind

Since version v0.9.0, `cloud-provider-kind` natively supports Ingress and Gateway API without requiring third-party ingress controllers by default [site/content/docs/user/ingress.md:11-22]().

### Implementation Workflow

The built-in support leverages the LoadBalancer lifecycle managed by the cloud provider to assign external IPs to Ingress resources.

```mermaid
flowchart TD
    subgraph "Host Environment"
        CPK["cloud-provider-kind binary"]
    end

    subgraph "KIND Cluster"
        subgraph "Kubernetes API"
            ING["Ingress Object"]
            SVC["Service Object"]
        end
        
        subgraph "Networking"
            KNET["kindnetd CNI"]
            LB["Built-in LoadBalancer"]
        end
    end

    CPK -->|watches| ING
    ING -->|references| SVC
    CPK -->|provisions| LB
    LB -->|updates status| ING
    LB -.->|routes traffic| SVC
```
Title: Native Ingress Workflow
Sources: [site/content/docs/user/ingress.md:11-22]()

### Verification
When using `cloud-provider-kind`, the `ADDRESS` field of the Ingress object is automatically populated with a reachable IP from the Docker network [site/content/docs/user/ingress.md:52-58]().

```bash
kubectl get ingress example-ingress -o jsonpath='{.status.loadBalancer.ingress[0].ip}'
```

Sources: [site/content/docs/user/ingress.md:52-71]()

## Manual Setup via extraPortMappings

For users not using a cloud provider integration, KIND allows mapping host ports directly to the control-plane node. This is essential for traditional controllers like NGINX or Contour.

### Cluster Configuration
The `extraPortMappings` field in the `v1alpha4` configuration maps a `hostPort` on the machine to a `containerPort` on the KIND node [site/content/docs/user/rootless.md:188-195]().

| Field | Description |
| :--- | :--- |
| `containerPort` | The port the Ingress Controller listens on inside the container (usually 80/443). |
| `hostPort` | The port on the host machine (e.g., 80, 8080). |
| `listenAddress` | (Optional) The host IP to bind to. |
| `protocol` | (Optional) The protocol to use, one of TCP, UDP, SCTP. TCP is the default. |

```yaml
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
nodes:
- role: control-plane
  # port forward 80 on the host to 80 on this node
  extraPortMappings:
  - containerPort: 80
    hostPort: 80
    # optional: set the bind address on the host
    # 0.0.0.0 is the current default
    listenAddress: "127.0.0.1"
    # optional: set the protocol to one of TCP, UDP, SCTP.
    # TCP is the default
    protocol: TCP
```
Sources: [site/static/examples/config-with-port-mapping.yaml:1-15]()

## Rootless Mode Requirements

Running Ingress in rootless Docker, Podman, or nerdctl environments introduces specific kernel and configuration constraints [site/content/docs/user/rootless.md:9-11]().

### Kernel Module Dependencies
Rootless environments often lack default iptables modules for user processes. These must be manually loaded to ensure the CNI and Ingress controllers can route traffic [site/content/docs/user/rootless.md:79-82](). Required modules include:
- `ip6_tables`
- `ip6table_nat`
- `ip_tables`
- `iptable_nat`

Sources: [site/content/docs/user/rootless.md:91-96]()

### Resource Limits and Privileged Ports
1. **PID Limits**: Ingress NGINX is susceptible to low PID limits. In Podman, `pids_limit` should be increased (e.g., to 65536) in `containers.conf` [site/content/docs/user/rootless.md:129-143]().
2. **inotify**: Ingress controllers monitor many files; `fs.inotify.max_user_watches` should be increased to `524288` [site/content/docs/user/rootless.md:151-163]().
3. **Privileged Ports**: Rootless containers cannot bind to ports < 1024 by default. To allow binding to 80/443, set `net.ipv4.ip_unprivileged_port_start=80` via `sysctl` [site/content/docs/user/rootless.md:176-208]().

Sources: [site/content/docs/user/rootless.md:129-216]()

## Example: Deploying Applications with Ingress

A standard Ingress setup involves an application `Pod`, a `Service`, and an `Ingress` resource [site/static/examples/ingress/usage.yaml:1-56]().

### Code-to-System Mapping

```mermaid
graph LR
    subgraph "K8s Resources (usage.yaml)"
        ING["Ingress: example-ingress"]
        SVC_F["Service: foo-service"]
        SVC_B["Service: bar-service"]
        POD_F["Pod: foo-app"]
        POD_B["Pod: bar-app"]
    end

    subgraph "Controller Logic"
        NGX["ingress-nginx-controller"]
        WH["ValidatingWebhookConfiguration"]
    end

    ING -->|path: /foo| SVC_F
    ING -->|path: /bar| SVC_B
    SVC_F -->|selector: app=foo| POD_F
    SVC_B -->|selector: app=bar| POD_B
    NGX -->|watches| ING
    WH -->|validates| ING
```
Title: Ingress Application Deployment Flow
Sources: [site/static/examples/ingress/usage.yaml:1-77](), [site/static/examples/ingress/deploy-ingress-nginx.yaml:237-243]()

### NGINX Controller Components
The NGINX deployment includes several critical entities defined in `deploy-ingress-nginx.yaml`:
- **Namespace**: `ingress-nginx` [site/static/examples/ingress/deploy-ingress-nginx.yaml:2-7]().
- **ServiceAccount**: `ingress-nginx` for controller permissions [site/static/examples/ingress/deploy-ingress-nginx.yaml:11-20]().
- **ValidatingWebhook**: `ingress-nginx-admission` to check Ingress syntax before persistence [site/static/examples/ingress/deploy-ingress-nginx.yaml:237-243]().

Sources: [site/static/examples/ingress/deploy-ingress-nginx.yaml:1-243]()

---

# Page: Using KIND with WSL2

# Using KIND with WSL2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/content/docs/contributing/development.md](site/content/docs/contributing/development.md)
- [site/content/docs/user/known-issues.md](site/content/docs/user/known-issues.md)
- [site/content/docs/user/loadbalancer.md](site/content/docs/user/loadbalancer.md)
- [site/content/docs/user/resources.md](site/content/docs/user/resources.md)
- [site/content/docs/user/using-wsl2.md](site/content/docs/user/using-wsl2.md)
- [site/content/docs/user/working-offline.md](site/content/docs/user/working-offline.md)
- [site/static/examples/loadbalancer/usage.yaml](site/static/examples/loadbalancer/usage.yaml)

</details>



This document provides guidance on using KIND (Kubernetes IN Docker) with Windows Subsystem for Linux 2 (WSL2). It covers setup, configuration, and troubleshooting KIND in the WSL2 environment, enabling you to run local Kubernetes clusters on Windows through Linux containers.

For general KIND installation and usage, see [Creating Clusters](#3.1). For known issues beyond WSL2-specific ones, see [Advanced Topics](#5).

## Architecture Overview

The following diagram illustrates how KIND operates within the WSL2 environment:

```mermaid
graph TD
    subgraph "Windows Host"
        Windows["Windows 10/11"]
        WSL2["WSL2 Linux Kernel"]
    end
    
    subgraph "WSL2 Linux Distribution"
        LinuxDistro["Ubuntu/Debian/etc."]
        
        subgraph "Container Runtime"
            Docker["Docker Engine"]
            Podman["Podman (Alternative)"]
            Nerdctl["Nerdctl (Alternative)"]
        end
        
        KIND["kind CLI"]
        
        subgraph "KIND Cluster"
            ControlPlane["Control Plane Node Container"]
            Worker1["Worker Node Container"]
            Worker2["Worker Node Container (Optional)"]
            
            ControlPlane --- Worker1
            ControlPlane --- Worker2
        end
        
        KIND --> |"creates"| ControlPlane
        KIND --> |"creates"| Worker1
        KIND --> |"creates"| Worker2
        
        Docker --> |"manages"| ControlPlane
        Docker --> |"manages"| Worker1
        Docker --> |"manages"| Worker2
    end
    
    Windows --> |"hosts"| WSL2
    WSL2 --> |"runs"| LinuxDistro
```
Sources: [site/content/docs/user/using-wsl2.md:1-12]()

## Prerequisites

### Windows Requirements

- Windows 10 May 2020 Update (build 19041) or newer [site/content/docs/user/using-wsl2.md:9-9]()
- Windows 11 [site/content/docs/user/using-wsl2.md:17-17]()
- Hardware virtualization support enabled in BIOS/UEFI [site/content/docs/user/using-wsl2.md:36-36]()

For installation in a virtual machine:
- Host with nested virtualization support [site/content/docs/user/using-wsl2.md:23-28]()
- At least 8GB of memory (static allocation recommended) [site/content/docs/user/using-wsl2.md:26-27]()
- At least 80GB disk space [site/content/docs/user/using-wsl2.md:30-30]()

Sources: [site/content/docs/user/using-wsl2.md:14-37]()

## Setting Up WSL2

1. Enable required Windows features by running as administrator in PowerShell: [site/content/docs/user/using-wsl2.md:49-53]()

```powershell
Enable-WindowsOptionalFeature -Online -FeatureName VirtualMachinePlatform, Microsoft-Windows-Subsystem-Linux
```

2. Reboot when prompted. [site/content/docs/user/using-wsl2.md:55-55]()
3. Configure WSL2 as the default WSL version: [site/content/docs/user/using-wsl2.md:56-59]()

```powershell
wsl --set-default-version 2
```

4. Install a Linux distribution from the Microsoft Store or using manual installation. [site/content/docs/user/using-wsl2.md:60-60]()
5. Launch your Linux distribution. [site/content/docs/user/using-wsl2.md:61-61]()

Sources: [site/content/docs/user/using-wsl2.md:44-62]()

## Setting Up Docker in WSL2

You have two options for running Docker in WSL2:

```mermaid
flowchart TD
    Start["Docker Setup Options"] --> Desktop["Option 1: Docker Desktop with WSL2 backend"]
    Start --> Native["Option 2: Native Docker installation in WSL2"]
    
    Desktop --> DesktopInstall["Install Docker Desktop for Windows<br>Enable WSL2 integration"]
    Native --> NativeInstall["Install Docker directly in<br>WSL2 distribution"]
    
    DesktopInstall --> Verify["Verify Docker installation<br>with 'docker --version'"]
    NativeInstall --> Verify
```

### Option 1: Docker Desktop with WSL2 Backend

Install Docker Desktop for Windows with WSL2 integration via the official Docker installer. [site/content/docs/user/using-wsl2.md:65-65]()

### Option 2: Native Docker in WSL2

Alternatively, docker can be installed in WSL2 without using Docker Desktop. [site/content/docs/user/using-wsl2.md:67-70]()

Sources: [site/content/docs/user/using-wsl2.md:63-71]()

## Accessing Kubernetes Services from Windows

When running KIND in WSL2, accessing services requires additional configuration because Windows can't directly access the internal KIND network.

### Port Mapping Approach

```mermaid
sequenceDiagram
    participant Windows as "Windows Host"
    participant WSL2 as "WSL2 Distribution"
    participant Kind as "KIND Cluster"
    participant Service as "Kubernetes Service"
    
    Note over Windows,Service: Configure port forwarding when creating cluster
    Windows->>WSL2: Access via localhost:hostPort
    WSL2->>Kind: Forward to containerPort
    Kind->>Service: Route to Service:nodePort
    Service-->>Kind: Response
    Kind-->>WSL2: Forward response
    WSL2-->>Windows: Receive on localhost:hostPort
```

1. Prepare a cluster configuration file (`cluster-config.yml`) with `extraPortMappings` to export the NodePort: [site/content/docs/user/using-wsl2.md:76-87]()

```yaml
# cluster-config.yml
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
nodes:
- role: control-plane
  extraPortMappings:
  - containerPort: 30000
    hostPort: 30000
    protocol: TCP
```

2. Create the cluster using the configuration: [site/content/docs/user/using-wsl2.md:89-89]()

```bash
kind create cluster --config=cluster-config.yml
```

3. Create a deployment and a NodePort service in the cluster: [site/content/docs/user/using-wsl2.md:90-91]()

```bash
kubectl create deployment nginx --image=nginx --port=80
kubectl create service nodeport nginx --tcp=80:80 --node-port=30000
```

4. Access the service from Windows or WSL2 using `localhost` and the specified `hostPort`: [site/content/docs/user/using-wsl2.md:92-92]()

```bash
curl localhost:30000
```
Sources: [site/content/docs/user/using-wsl2.md:74-94]()

## Advanced Configuration

### Services with Session Affinity

Kubernetes Services configured with `sessionAffinity: ClientIP` require the `xt_recent` kernel module. This module is not present in the default WSL2 kernel, which can prevent session affinity from working correctly and may cause subsequent services to be inaccessible. To enable this feature, you must compile a custom WSL2 kernel. [site/content/docs/user/using-wsl2.md:96-101]()

The process involves building a custom kernel and configuring WSL2 to use it.

1.  **Build a kernel with `xt_recent` module enabled**:
    First, run a Docker container to serve as a build environment.
    ```bash
    docker run --name wsl-kernel-builder --rm -it ubuntu:latest bash
    ```
    Inside the container, set the desired WSL kernel version, install dependencies, clone the WSL2-Linux-Kernel repository, enable the `CONFIG_NETFILTER_XT_MATCH_RECENT` option in the kernel configuration, and compile the kernel. [site/content/docs/user/using-wsl2.md:102-124]()

    ```bash
    WSL_COMMIT_REF=linux-msft-wsl-6.6.87.2-1 # change this line to the version you want to build

    # Install dependencies
    apt update
    apt install -y git build-essential flex bison libssl-dev libelf-dev bc dwarves python3 cpio

    # Checkout WSL2 Kernel repo
    mkdir src
    cd src
    git init
    git remote add origin https://github.com/microsoft/WSL2-Linux-Kernel.git
    git config --local gc.auto 0
    git -c protocol.version=2 fetch --no-tags --prune --progress --no-recurse-submodules --depth=1 origin +${WSL_COMMIT_REF}:refs/remotes/origin/build/linux-msft-wsl-5.15.y
    git checkout --progress --force -B build/linux-msft-wsl-5.15.y refs/remotes/origin/build/linux-msft-wsl-5.15.y

    # Enable xt_recent kernel module
    sed -i 's/# CONFIG_NETFILTER_XT_MATCH_RECENT is not set/CONFIG_NETFILTER_XT_MATCH_RECENT=y/' Microsoft/config-wsl

    # Compile the kernel 
    make -j2 KCONFIG_CONFIG=Microsoft/config-wsl
    ```
    After compilation, copy the newly built kernel (`bzImage`) from the Docker container to your Windows host. [site/content/docs/user/using-wsl2.md:126-128]()

    ```bash
    docker cp wsl-kernel-builder:/src/arch/x86/boot/bzImage .
    ```

2.  **Configure WSL to use the newly built kernel**:
    Create a `.wslconfig` file in `C:\Users\<your-user-name>\` and specify the path to your custom kernel. [site/content/docs/user/using-wsl2.md:129-135]()

    ```toml
    [wsl2]
    kernel=c:\\path\\to\\your\\kernel\\bzImage
    ```
Sources: [site/content/docs/user/using-wsl2.md:96-135]()

## Troubleshooting

### Failure to Create Cluster on WSL2

Cluster creation may fail if the WSL2 environment has improper cgroup configurations or resource constraints. [site/content/docs/user/known-issues.md:43-43]()

### Resource Constraints during Build

Building KIND's node image may fail due to running out of memory on Docker for Windows. It is recommended to allocate at least 8GB of RAM to the Docker engine. This can be configured in Docker Desktop's Advanced settings. [site/content/docs/user/known-issues.md:97-143]()

### Pod Errors Due to "too many open files"

This issue is often caused by `inotify` limits on the host system, which are not namespaced and can affect containers. [site/content/docs/user/known-issues.md:30-30]()

Sources: [site/content/docs/user/known-issues.md:30-143]()

## Helpful Tips for WSL2

1.  **Terminate WSL2 to save memory**: WSL2 instances do not shut down automatically when their windows are closed. To explicitly terminate a WSL2 instance and free up resources, open an administrative PowerShell prompt and run `wsl --terminate <distro>`. [site/content/docs/user/using-wsl2.md:139-139]()

2.  **Check status of WSL2 distros**: To view the status of all installed WSL distributions, including whether they are running and their WSL version, use `wsl --list --verbose`. [site/content/docs/user/using-wsl2.md:140-140]()

3.  **Convert WSL1 to WSL2**: If you have an existing WSL1 distribution, you can convert it to WSL2 using `wsl --set-version <distro> 2`. [site/content/docs/user/using-wsl2.md:141-141]()

4.  **Alternative for accessing workloads**: Besides `extraPortMappings`, you can use `kubectl port-forward --address=0.0.0.0` to expose services from your KIND cluster to the host machine. This allows access from Windows applications. [site/content/docs/user/using-wsl2.md:142-142]()

Sources: [site/content/docs/user/using-wsl2.md:137-144]()

---

# Page: Using Load Balancers

# Using Load Balancers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/cluster/constants/constants.go](pkg/cluster/constants/constants.go)
- [pkg/cluster/internal/create/actions/loadbalancer/loadbalancer.go](pkg/cluster/internal/create/actions/loadbalancer/loadbalancer.go)
- [pkg/cluster/internal/loadbalancer/config.go](pkg/cluster/internal/loadbalancer/config.go)
- [pkg/cluster/internal/loadbalancer/config_test.go](pkg/cluster/internal/loadbalancer/config_test.go)
- [pkg/cluster/internal/loadbalancer/const.go](pkg/cluster/internal/loadbalancer/const.go)
- [pkg/cluster/internal/loadbalancer/doc.go](pkg/cluster/internal/loadbalancer/doc.go)
- [pkg/cluster/internal/providers/docker/provision.go](pkg/cluster/internal/providers/docker/provision.go)
- [pkg/cluster/internal/providers/nerdctl/provision.go](pkg/cluster/internal/providers/nerdctl/provision.go)
- [pkg/cluster/internal/providers/podman/provision.go](pkg/cluster/internal/providers/podman/provision.go)
- [site/content/docs/contributing/development.md](site/content/docs/contributing/development.md)
- [site/content/docs/user/known-issues.md](site/content/docs/user/known-issues.md)
- [site/content/docs/user/loadbalancer.md](site/content/docs/user/loadbalancer.md)
- [site/content/docs/user/resources.md](site/content/docs/user/resources.md)
- [site/content/docs/user/using-wsl2.md](site/content/docs/user/using-wsl2.md)
- [site/content/docs/user/working-offline.md](site/content/docs/user/working-offline.md)
- [site/static/examples/loadbalancer/usage.yaml](site/static/examples/loadbalancer/usage.yaml)

</details>



This document explains how to use and configure `LoadBalancer` type services in KIND (Kubernetes IN Docker) clusters. Load balancers provide a way to expose your Kubernetes services to external traffic with a stable external IP address. While KIND has an internal load balancer for API server high availability, exposing user workloads requires the [Cloud Provider KIND](https://github.com/kubernetes-sigs/cloud-provider-kind) integration.

## Overview of Load Balancers in KIND

In a standard Kubernetes environment, `LoadBalancer` services integrate with cloud provider APIs (e.g., AWS ELB, GCP LB). Since KIND runs locally, it requires a specialized controller to bridge the Docker/Podman network to the host.

KIND manages two distinct types of load balancers:
1. **Implicit Load Balancer**: An Envoy-based proxy created automatically for HA clusters to balance traffic across multiple control-plane nodes [pkg/cluster/internal/providers/docker/provision.go:58-81](), [pkg/cluster/internal/loadbalancer/const.go:20-20]().
2. **User Service Load Balancer**: Managed by the external `cloud-provider-kind` binary, which provisions containers to route traffic to Kubernetes Services [site/content/docs/user/loadbalancer.md:21-31]().

### Data Flow: Cloud Provider KIND

```mermaid
graph TD
    subgraph "Host Machine"
        Client["External Client"]
        CPK["cloud-provider-kind (Binary)"]
    end
    
    subgraph "Docker/Podman Infrastructure"
        LB_Cont["Load Balancer Container"]
        KIND_Node["KIND Node (Worker/Control-Plane)"]
    end

    Client -- "Traffic to External IP" --> LB_Cont
    LB_Cont -- "Container Networking" --> KIND_Node
    CPK -- "Watches K8s API" --> KIND_Node
    CPK -- "Provisions" --> LB_Cont

    style CPK stroke-dasharray: 5 5
```
Sources: [site/content/docs/user/loadbalancer.md:31-31](), [pkg/cluster/internal/providers/docker/provision.go:47-50]()

## Installing Cloud Provider KIND

Cloud Provider KIND runs as a standalone binary on your host. It connects to the KIND cluster and the container runtime (Docker or Podman) to provision routing containers [site/content/docs/user/loadbalancer.md:31-31]().

**Installation via Go:**
```bash
go install sigs.k8s.io/cloud-provider-kind@latest
```
Sources: [site/content/docs/user/loadbalancer.md:21-29]()

## Using LoadBalancer Services

To use a load balancer, deploy a service with `type: LoadBalancer`. Cloud Provider KIND will detect this and assign an `EXTERNAL-IP` [site/content/docs/user/loadbalancer.md:33-45]().

### Example Service Configuration
```yaml
{{% readFile "static/examples/loadbalancer/usage.yaml" %}}
```
Sources: [site/content/docs/user/loadbalancer.md:33-45](), [site/static/examples/loadbalancer/usage.yaml]()

### Verification
Once the service is applied, verify the external IP assignment:
```bash
LB_IP=$(kubectl get svc/foo-service -o=jsonpath='{.status.loadBalancer.ingress[0].ip}')
```
```bash
# should output foo and bar on separate lines 
for _ in {1..10}; do
  curl ${LB_IP}:5678
done
```
Sources: [site/content/docs/user/loadbalancer.md:49-58]()

## Internal Architecture: The API Server Load Balancer

When KIND is configured with multiple control-plane nodes, it creates an "implicit" load balancer node [pkg/cluster/internal/providers/docker/provision.go:47-50](). This node runs **Envoy** to distribute `kubectl` and internal component traffic across the control-plane replicas [pkg/cluster/internal/loadbalancer/config.go:35-59]().

### Code Entity Mapping: Load Balancer Provisioning

The following diagram maps the provisioning logic for the internal load balancer used for HA control planes.

```mermaid
flowchart TD
    subgraph "KIND Cluster Creation"
        A[kind create cluster] --> B{planCreation()}
    end

    subgraph "Container Runtime Provisioning (Docker/Podman)"
        B --> C{config.ClusterHasImplicitLoadBalancer()}
        C -- "true" --> D[runArgsForLoadBalancer()]
        D --> E[createContainer(name, args)]
    end

    subgraph "Load Balancer Configuration"
        E --> F{Action.Execute()}
        F --> G[nodeutils.ExternalLoadBalancerNode()]
        G --> H[nodeutils.SelectNodesByRole(ControlPlaneNodeRoleValue)]
        H --> I{loadbalancer.ConfigData}
        I --> J[loadbalancer.Config(..., ProxyLDSConfigTemplate)]
        I --> K[loadbalancer.Config(..., ProxyCDSConfigTemplate)]
        J --> L[nodeutils.WriteFile(..., ProxyConfigPathLDS)]
        K --> M[nodeutils.WriteFile(..., ProxyConfigPathCDS)]
        L & M --> N[chmod & mv commands]
    end

    subgraph "Envoy Configuration Templates"
        style J fill:#fff,stroke:#333,stroke-width:2px
        style K fill:#fff,stroke:#333,stroke-width:2px
        style L fill:#fff,stroke:#333,stroke-width:2px
        style M fill:#fff,stroke:#333,stroke-width:2px
        style N fill:#fff,stroke:#333,stroke-width:2px
        ProxyLDSConfigTemplate["loadbalancer.ProxyLDSConfigTemplate"]
        ProxyCDSConfigTemplate["loadbalancer.ProxyCDSConfigTemplate"]
        DynamicFilesystemConfigTemplate["loadbalancer.DynamicFilesystemConfigTemplate"]
        ProxyConfigPathLDS["loadbalancer.ProxyConfigPathLDS"]
        ProxyConfigPathCDS["loadbalancer.ProxyConfigPathCDS"]
        ProxyConfigPath["loadbalancer.ProxyConfigPath"]
    end

    J -- "uses" --> ProxyLDSConfigTemplate
    K -- "uses" --> ProxyCDSConfigTemplate
    D -- "generates bootstrap command using" --> DynamicFilesystemConfigTemplate
    L -- "writes to" --> ProxyConfigPathLDS
    M -- "writes to" --> ProxyConfigPathCDS
    D -- "uses" --> ProxyConfigPath
```
Sources: [pkg/cluster/internal/providers/docker/provision.go:38-81](), [pkg/cluster/internal/providers/podman/provision.go:38-78](), [pkg/cluster/internal/loadbalancer/const.go:20-20](), [pkg/cluster/internal/loadbalancer/config.go:29-33](), [pkg/cluster/internal/loadbalancer/config.go:70-85](), [pkg/cluster/internal/loadbalancer/config.go:164-188](), [pkg/cluster/constants/constants.go:34-39](), [pkg/cluster/internal/create/actions/loadbalancer/loadbalancer.go:43-75](), [pkg/cluster/internal/create/actions/loadbalancer/loadbalancer.go:84-91](), [pkg/cluster/internal/create/actions/loadbalancer/loadbalancer.go:94-106]()

### Envoy Configuration Lifecycle
The internal load balancer uses a dynamic filesystem-based xDS configuration [pkg/cluster/internal/loadbalancer/config.go:35-38]().
1. **Template Generation**: The `Action.Execute` function in the loadbalancer package gathers control-plane node IPs [pkg/cluster/internal/create/actions/loadbalancer/loadbalancer.go:43-75]().
2. **Config Rendering**: `ConfigData` is passed to `ProxyLDSConfigTemplate` (Listeners) and `ProxyCDSConfigTemplate` (Clusters) [pkg/cluster/internal/loadbalancer/config.go:29-33](), [pkg/cluster/internal/create/actions/loadbalancer/loadbalancer.go:84-91]().
3. **Atomic Update**: Config files are written to temporary paths in the load balancer container and moved to their final locations (`cds.yaml`, `lds.yaml`) to trigger an Envoy reload [pkg/cluster/internal/create/actions/loadbalancer/loadbalancer.go:94-106]().

## Load Balancer vs. Extra Port Mappings

| Feature | `cloud-provider-kind` (LoadBalancer) | `extraPortMappings` |
| :--- | :--- | :--- |
| **IP Assignment** | Dynamic External IP from Docker network [site/content/docs/user/loadbalancer.md:31-31]() | `127.0.0.1` or host IP [pkg/cluster/internal/providers/docker/provision.go:67-67]() |
| **Lifecycle** | Provisioned at Service creation | Fixed at cluster creation [pkg/cluster/internal/providers/docker/provision.go:103-110]() |
| **Port Management** | Automated by controller | Manual in `kind-config.yaml` |
| **Use Case** | Production-like service testing | Simple ingress or local development |

Sources: [site/content/docs/user/loadbalancer.md:9-18](), [pkg/cluster/internal/providers/docker/provision.go:100-110]()

## Troubleshooting

### WSL2 Considerations
On WSL2, the kernel may lack the `xt_recent` module required for `sessionAffinity: ClientIP`. If load balancers fail to route traffic correctly with session affinity enabled, a custom kernel build may be required [site/content/docs/user/using-wsl2.md:96-102]().

### Common Issues
*   **Snap Docker**: If Docker is installed via Snap, `kind build` or config exports may fail due to `$TMPDIR` access restrictions [site/content/docs/user/known-issues.md:87-92]().
*   **IPv6 Port Forwarding**: Docker's implementation of IPv6 port forwarding can be inconsistent; ensure your `IPFamily` matches your environment's capabilities [site/content/docs/user/known-issues.md:37-37](), [pkg/cluster/internal/providers/docker/provision.go:178-180]().

Sources: [site/content/docs/user/known-issues.md:1-100](), [site/content/docs/user/using-wsl2.md:96-136]()

---

# Page: Rootless and Offline Usage

# Rootless and Offline Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/cluster/internal/providers/common/cgroups.go](pkg/cluster/internal/providers/common/cgroups.go)
- [site/content/docs/contributing/development.md](site/content/docs/contributing/development.md)
- [site/content/docs/user/configuration.md](site/content/docs/user/configuration.md)
- [site/content/docs/user/ingress.md](site/content/docs/user/ingress.md)
- [site/content/docs/user/known-issues.md](site/content/docs/user/known-issues.md)
- [site/content/docs/user/loadbalancer.md](site/content/docs/user/loadbalancer.md)
- [site/content/docs/user/resources.md](site/content/docs/user/resources.md)
- [site/content/docs/user/rootless.md](site/content/docs/user/rootless.md)
- [site/content/docs/user/using-wsl2.md](site/content/docs/user/using-wsl2.md)
- [site/content/docs/user/working-offline.md](site/content/docs/user/working-offline.md)
- [site/static/examples/ingress/usage.yaml](site/static/examples/ingress/usage.yaml)
- [site/static/examples/loadbalancer/usage.yaml](site/static/examples/loadbalancer/usage.yaml)

</details>



This page provides technical details on running KIND in restricted environments, specifically focusing on rootless container runtimes (Docker, Podman, nerdctl) and airgapped/offline scenarios where external registry access is unavailable.

## Rootless Usage

Starting with version 0.11.0, KIND supports running nodes using rootless container providers. This allows users to spin up Kubernetes clusters without requiring `sudo` or root privileges on the host machine.

### Provider and Host Requirements

Rootless operation depends heavily on the host's cgroup configuration and the container runtime version.

| Requirement | Minimum Version / Setting |
| :--- | :--- |
| **Docker** | 20.10+ [site/content/docs/user/rootless.md:13-13]() |
| **Podman** | 3.0+ [site/content/docs/user/rootless.md:14-14]() |
| **nerdctl** | 1.7+ [site/content/docs/user/rootless.md:15-15]() |
| **Cgroup** | v2 (Unified Hierarchy) [site/content/docs/user/rootless.md:19-21]() |
| **Systemd** | 252+ for automatic cgroup delegation [site/content/docs/user/rootless.md:38-44]() |

### Cgroup v2 and Delegation

Rootless KIND requires cgroup v2 to manage resources within the user namespace. Users can verify their runtime's cgroup version via `docker info`, `podman info`, or `nerdctl info` [site/content/docs/user/rootless.md:29-31]().

If `systemd` is older than version 252, manual cgroup delegation must be enabled for user services by creating a drop-in configuration at `/etc/systemd/system/user@.service.d/delegate.conf` with `Delegate=yes` [site/content/docs/user/rootless.md:51-63]().

### Networking and Privileged Ports

Rootless containers often lack the ability to load host-level iptables modules, which can break standard networking components like Ingress controllers. To mitigate this, specific modules (`ip6_tables`, `ip6table_nat`, `ip_tables`, `iptable_nat`) should be pre-loaded on the host [site/content/docs/user/rootless.md:79-106]().

Furthermore, unprivileged users cannot bind to ports below 1024. For `extraPortMappings` (e.g., exposing port 80/443), users should either:
1. Map to high-numbered host ports (e.g., `hostPort: 8080`) [site/content/docs/user/rootless.md:180-195]().
2. Modify `net.ipv4.ip_unprivileged_port_start` to a lower value like 80 [site/content/docs/user/rootless.md:200-208]().

### Rootless Resource Limits

Rootless runtimes (especially Podman) often enforce lower default PID limits. For complex workloads like Ingress NGINX, it is recommended to increase `pids_limit` in `containers.conf` to a value such as 65536 [site/content/docs/user/rootless.md:127-144]().

**Sources:**
- [site/content/docs/user/rootless.md:9-208]()
- [site/content/docs/user/known-issues.md:30-31]()

---

## Offline Usage

KIND can operate in airgapped environments by utilizing pre-built node images and manually sideloading required components.

### Working with Pre-built Node Images

The primary requirement for offline usage is the availability of the `kindest/node` image on the local host. In an environment with internet access, the image should be pulled by its digest to ensure immutability [site/content/docs/user/working-offline.md:15-21]().

**Data Flow: Transferring Images to Offline Host**

1. **Pull:** `docker pull kindest/node:v1.31.0@sha256:...`
2. **Save:** `docker save -o node.tar kindest/node:v1.31.0` [site/content/docs/user/working-offline.md:41-47]()
3. **Transport:** Move `node.tar` via physical media/internal network.
4. **Load:** `docker load -i node.tar` [site/content/docs/user/working-offline.md:49-58]()
5. **Tag:** `docker tag <ID> kindest/node:v1.31.0` [site/content/docs/user/working-offline.md:60-67]()

Once loaded, the cluster can be created using the `--image` flag:
`kind create cluster --image kindest/node:v1.31.0` [site/content/docs/user/working-offline.md:69-72]()

### High Availability (HA) Considerations

In HA configurations (multiple control-plane nodes), KIND utilizes an external load balancer based on HAProxy. In an offline environment, the HAProxy image must also be manually pulled and loaded [site/content/docs/user/working-offline.md:137-156](). The specific image tag required is defined in the loadbalancer internal package [site/content/docs/user/working-offline.md:175-175]().

### Building Images Offline

Building a node image via `kind build node-image` requires significant external dependencies (Go toolchain, Kubernetes source, base images). It is recommended to perform the build at least once in an online environment to populate local caches before attempting an offline build [site/content/docs/user/working-offline.md:88-95]().

**Sources:**
- [site/content/docs/user/working-offline.md:1-175]()
- [site/content/docs/user/quick-start.md]() (referenced for building)

---

## Technical Architecture Diagrams

### Rootless Provider Integration
This diagram illustrates how KIND interacts with the container runtime in rootless mode and the host-level requirements for cgroup management.

```mermaid
graph TD
    subgraph "Host_User_Space"
        KIND_CLI["kind CLI"]
        subgraph "Rootless_Runtime"
            DOCKER_D["Rootless Docker/Podman Daemon"]
            NODE_CONT["KIND Node Container"]
        end
    end

    subgraph "Host_Kernel_Space"
        CGROUP_V2["Cgroup v2 Hierarchy"]
        IPTABLES["Iptables Modules (ip_tables, iptable_nat)"]
        SYSCTL["sysctl (ip_unprivileged_port_start)"]
    end

    KIND_CLI -->|"Connect via Unix Socket"| DOCKER_D
    DOCKER_D -->|"Manage Resources"| CGROUP_V2
    NODE_CONT -->|"Request Port Binding"| SYSCTL
    NODE_CONT -->|"Network Rules"| IPTABLES
```
**Sources:**
- [site/content/docs/user/rootless.md:9-15]()
- [site/content/docs/user/rootless.md:19-39]()
- [site/content/docs/user/rootless.md:79-106]()

### Offline Node Provisioning Flow
This diagram maps the offline image management process to the CLI and runtime entities.

```mermaid
sequenceDiagram
    participant User as "User (Offline Host)"
    participant CLI as "kind CLI (create cluster)"
    participant Runtime as "Container Runtime (Docker/Podman)"
    participant Storage as "Local Image Store"

    Note over User, Storage: Image must be pre-loaded via 'docker load'
    User->>Storage: "docker load -i node_image.tar"
    User->>Storage: "docker tag ... kindest/node:v1.31.0"
    
    User->>CLI: "kind create cluster --image kindest/node:v1.31.0"
    CLI->>Runtime: "Check if image exists locally"
    Runtime->>Storage: "Lookup kindest/node:v1.31.0"
    Storage-->>Runtime: "Image Found"
    Runtime-->>CLI: "Image Present"
    
    CLI->>Runtime: "Create Container (Node)"
    Note right of Runtime: Uses local image, no pull attempted
```
**Sources:**
- [site/content/docs/user/working-offline.md:41-72]()
- [site/content/docs/user/working-offline.md:155-160]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [OWNERS](OWNERS)
- [SECURITY_CONTACTS](SECURITY_CONTACTS)
- [code-of-conduct.md](code-of-conduct.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [hack/ci/build-all.sh](hack/ci/build-all.sh)
- [hack/make-rules/update/all.sh](hack/make-rules/update/all.sh)
- [hack/make-rules/update/deps.sh](hack/make-rules/update/deps.sh)
- [hack/make-rules/update/generated.sh](hack/make-rules/update/generated.sh)
- [hack/make-rules/update/gofmt.sh](hack/make-rules/update/gofmt.sh)
- [hack/make-rules/verify/all.sh](hack/make-rules/verify/all.sh)
- [hack/make-rules/verify/generated.sh](hack/make-rules/verify/generated.sh)
- [hack/make-rules/verify/lint.sh](hack/make-rules/verify/lint.sh)
- [hack/make-rules/verify/shellcheck.sh](hack/make-rules/verify/shellcheck.sh)
- [hack/tools/.golangci.yml](hack/tools/.golangci.yml)
- [hack/tools/go.mod](hack/tools/go.mod)
- [hack/tools/go.sum](hack/tools/go.sum)
- [hack/tools/tools.go](hack/tools/tools.go)
- [pkg/cluster/internal/create/actions/installcni/cni.go](pkg/cluster/internal/create/actions/installcni/cni.go)
- [site/content/docs/contributing/1.0-roadmap.md](site/content/docs/contributing/1.0-roadmap.md)
- [site/content/docs/contributing/getting-started.md](site/content/docs/contributing/getting-started.md)
- [site/content/docs/contributing/project-scope.md](site/content/docs/contributing/project-scope.md)
- [site/content/docs/user/auditing.md](site/content/docs/user/auditing.md)

</details>



## Overview

This document provides information for developers who want to contribute to KIND (Kubernetes IN Docker). It covers setting up a development environment, running tests locally, and understanding the CI/CD workflows used to maintain the project's quality.

KIND is a [CNCF](https://www.cncf.io/) project and follows the standard [Kubernetes contributor guidelines][site/content/docs/contributing/getting-started.md:19-19](). Before contributing, you must sign the [CNCF CLA][site/content/docs/contributing/getting-started.md:30-31]().

## Development Environment Setup

KIND is written in [Go][site/content/docs/contributing/getting-started.md:75-75](). While the Makefiles automatically handle Go versions, it is recommended to install the version specified in the [`.go-version`][site/content/docs/contributing/getting-started.md:79-79]() file.

To set up a development environment:

1.  **Install Git and Docker**: Required for source control and cluster creation [site/content/docs/contributing/getting-started.md:48-60]().
2.  **Clone the repository**:
    ```bash
    git clone https://github.com/kubernetes-sigs/kind
    cd kind
    ```
3.  **Build KIND**:
    ```bash
    make build
    ```

Sources: [site/content/docs/contributing/getting-started.md:44-84](), [OWNERS:1-10]()

## Development Workflow

The typical development cycle involves local development, unit testing, and then running end-to-end (E2E) tests.

```mermaid
flowchart TD
    subgraph "LocalDevelopment"["Local Development"]
        Clone["Clone Repository"]
        Dev["Develop Features / Fix Bugs"]
        UnitTest["Run Unit Tests (go test)"]
        LocalBuild["Build kind Binary (make build)"]
    end

    subgraph "TestingValidation"["Testing & Validation"]
        E2E["Run e2e.sh"]
        K8sE2E["Run e2e-k8s.sh (Conformance)"]
    end

    subgraph "CI_CD"["CI/CD Workflows"]
        PR["Submit Pull Request"]
        GHA["GitHub Actions"]
        DockerWF["Docker Workflow"]
        PodmanWF["Podman Workflow"]
        VMWF["VM Workflow (Rootless)"]
    end

    Clone --> Dev
    Dev --> UnitTest
    UnitTest --> LocalBuild
    LocalBuild --> E2E
    E2E --> K8sE2E
    K8E2E --> PR
    PR --> GHA
    GHA --> DockerWF & PodmanWF & VMWF
```

Sources: [site/content/docs/contributing/getting-started.md:123-132](), [site/content/docs/contributing/project-scope.md:29-33]()

## Child Pages

For detailed information on specific areas of development and testing, refer to the following child pages:

### [CI/CD Workflows](#6.1)
Details the continuous integration and delivery workflows. KIND uses GitHub Actions to test across various runtimes (Docker, Podman, Nerdctl) and environments (IPv4, IPv6, Rootless).
*   **Key Files**: `.github/workflows/docker.yaml`, `.github/workflows/podman.yml`, `.github/workflows/vm.yaml`.

### [End-to-End Testing](#6.2)
Explains how KIND is used for Kubernetes E2E testing. This includes the `e2e-k8s.sh` script which automates building node images, creating clusters, and running Ginkgo-based conformance tests.
*   **Key Files**: `hack/ci/e2e-k8s.sh`, `hack/ci/e2e.sh`.

### [Release Process](#6.3)
Documents how KIND releases are created. This covers versioning, cross-compilation for different architectures (AMD64, ARM64), and the automated publishing of node images.
*   **Key Goals**: Automated publishing of release-based node images [site/content/docs/contributing/1.0-roadmap.md:47-47]().

## Project Priorities and Roadmap

The project's development is guided by specific priorities:
1.  **P-1**: Bootstrapping KIND (tooling, documentation, conformance) [site/content/docs/contributing/project-scope.md:19-34]().
2.  **P0**: Support testing Kubernetes (kubeadm, node skew, CI jobs) [site/content/docs/contributing/project-scope.md:36-54]().
3.  **P1**: Support testing Kubernetes applications (improving "kind as a library") [site/content/docs/contributing/project-scope.md:57-77]().

For the full list of goals, see the [1.0 Roadmap][site/content/docs/contributing/1.0-roadmap.md:15-50]().

## System Entity Mapping

This diagram bridges the conceptual testing stages to the specific scripts and tools used in the codebase.

```mermaid
flowchart LR
    subgraph "ToolSpace"["Tool Space"]
        KIND_CLI["kind CLI"]
        GINKGO["Ginkgo"]
        KUBEADM["kubeadm"]
        SHELLCHECK["shellcheck"]
        GOLANGCI_LINT["golangci-lint"]
        GOTESTSUM["gotestsum"]
        DEEPCOPY_GEN["deepcopy-gen"]
    end

    subgraph "ScriptSpace"["Script Space (hack/ci/, hack/make-rules/)"]
        E2E_SH["hack/ci/e2e.sh"]
        E2E_K8S_SH["hack/ci/e2e-k8s.sh"]
        BUILD_ALL_SH["hack/ci/build-all.sh"]
        SHELLCHECK_SH["hack/make-rules/verify/shellcheck.sh"]
        LINT_SH["hack/make-rules/verify/lint.sh"]
        GENERATED_SH["hack/make-rules/update/generated.sh"]
        DEPS_SH["hack/make-rules/update/deps.sh"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        NODE_IMG["Node Image"]
        CONF_TEST["Conformance Tests"]
        ARTIFACTS["_artifacts/"]
        GO_MOD["go.mod"]
        GO_SUM["go.sum"]
        TOOLS_GO["hack/tools/tools.go"]
        ZZ_GENERATED_DEEPCOPY_GO["zz_generated.deepcopy.go"]
        KINDNETD_CNI_GO["pkg/cluster/internal/create/actions/installcni/cni.go"]
    end

    E2E_SH -- "calls" --> E2E_K8S_SH
    E2E_K8S_SH -- "triggers" --> BUILD_ALL_SH
    BUILD_ALL_SH -- "uses" --> KIND_CLI
    KIND_CLI -- "builds" --> NODE_IMG
    E2E_K8S_SH -- "executes" --> GINKGO
    GINKGO -- "runs" --> CONF_TEST
    E2E_K8S_SH -- "collects to" --> ARTIFACTS

    SHELLCHECK_SH -- "uses" --> SHELLCHECK
    LINT_SH -- "uses" --> GOLANGCI_LINT
    GENERATED_SH -- "uses" --> DEEPCOPY_GEN
    DEPS_SH -- "manages" --> GO_MOD
    DEPS_SH -- "manages" --> GO_SUM
    TOOLS_GO -- "defines" --> GOLANGCI_LINT
    TOOLS_GO -- "defines" --> DEEPCOPY_GEN
    TOOLS_GO -- "defines" --> GOTESTSUM
    GENERATED_SH -- "generates" --> ZZ_GENERATED_DEEPCOPY_GO
    KINDNETD_CNI_GO -- "references" --> ZZ_GENERATED_DEEPCOPY_GO
```

Sources: [hack/ci/e2e-k8s.sh:72-85](), [hack/ci/e2e.sh:1-20](), [site/content/docs/contributing/project-scope.md:48-53](), [hack/make-rules/verify/shellcheck.sh:1-86](), [hack/make-rules/verify/lint.sh:1-100](), [hack/make-rules/update/generated.sh:1-41](), [hack/make-rules/update/deps.sh:1-100](), [hack/tools/tools.go:1-33](), [go.mod:1-37](), [go.sum:1-44](), [pkg/cluster/internal/create/actions/installcni/cni.go:1-134]()

## Contributing Documentation

Documentation is managed via Hugo and is located in the `site/` directory [site/content/docs/contributing/getting-started.md:130-132](). Contributors are encouraged to improve documentation as part of the "Beta" and "GA" requirements [site/content/docs/contributing/1.0-roadmap.md:19-22]().

Sources: [site/content/docs/contributing/getting-started.md:160-161](), [site/content/docs/contributing/1.0-roadmap.md:19-20]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md)
- [.github/ISSUE_TEMPLATE/cleanup.md](.github/ISSUE_TEMPLATE/cleanup.md)
- [.github/ISSUE_TEMPLATE/documentation.md](.github/ISSUE_TEMPLATE/documentation.md)
- [.github/ISSUE_TEMPLATE/enhancement.md](.github/ISSUE_TEMPLATE/enhancement.md)
- [.github/actions/setup-env/action.yaml](.github/actions/setup-env/action.yaml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/docker.yaml](.github/workflows/docker.yaml)
- [.github/workflows/nerdctl.yaml](.github/workflows/nerdctl.yaml)
- [.github/workflows/podman.yml](.github/workflows/podman.yml)
- [.github/workflows/vm.yaml](.github/workflows/vm.yaml)
- [hack/boilerplate/boilerplate.Dockerfile.txt](hack/boilerplate/boilerplate.Dockerfile.txt)
- [hack/boilerplate/boilerplate.go.txt](hack/boilerplate/boilerplate.go.txt)
- [hack/boilerplate/boilerplate.sh.txt](hack/boilerplate/boilerplate.sh.txt)
- [hack/boilerplate/verify_boilerplate.py](hack/boilerplate/verify_boilerplate.py)
- [hack/ci/cache-wrapper.sh](hack/ci/cache-wrapper.sh)
- [hack/ci/init-vm.sh](hack/ci/init-vm.sh)
- [hack/ci/lima-helper.sh](hack/ci/lima-helper.sh)
- [hack/ci/push-latest-cli/cloudbuild.yaml](hack/ci/push-latest-cli/cloudbuild.yaml)
- [hack/ci/push-latest-cli/push-latest-cli.sh](hack/ci/push-latest-cli/push-latest-cli.sh)
- [hack/make-rules/verify/boilerplate.sh](hack/make-rules/verify/boilerplate.sh)
- [images/base/cloudbuild.yaml](images/base/cloudbuild.yaml)
- [images/kindnetd/cloudbuild.yaml](images/kindnetd/cloudbuild.yaml)
- [images/local-path-helper/cloudbuild.yaml](images/local-path-helper/cloudbuild.yaml)
- [images/local-path-provisioner/cloudbuild.yaml](images/local-path-provisioner/cloudbuild.yaml)
- [pkg/build/nodeimage/internal/kube/tar.go](pkg/build/nodeimage/internal/kube/tar.go)

</details>



This document details the continuous integration and delivery workflows used in KIND (Kubernetes IN Docker). It covers the automated testing processes that ensure code quality and reliability across different container runtimes and configurations. For information about how KIND is used for Kubernetes end-to-end testing, see [End-to-End Testing](6.2). For details about how KIND releases are created and published, see [Release Process](6.3).

## Workflow Architecture Overview

KIND uses GitHub Actions for CI/CD, with separate workflows for different container runtimes. These workflows run automatically on pull requests to the main branch and can also be triggered manually via `workflow_dispatch`.

### CI/CD Workflow Architecture

```mermaid
graph TD
    PR["Pull Request"] --> DockerWF[".github/workflows/docker.yaml"]
    MT["workflow_dispatch"] --> DockerWF
    PR --> PodmanWF[".github/workflows/podman.yml"]
    MT --> PodmanWF
    PR --> NerdctlWF[".github/workflows/nerdctl.yaml"]
    MT --> NerdctlWF
    PR --> VMWF[".github/workflows/vm.yaml"]
    MT --> VMWF
    
    DockerWF --> SetupEnv[".github/actions/setup-env"]
    PodmanWF --> SetupEnv
    NerdctlWF --> SetupEnv
    
    DockerWF --> CreateCluster["kind create cluster"]
    PodmanWF --> CreateCluster
    NerdctlWF --> CreateCluster
    VMWF --> CreateCluster
    
    CreateCluster --> RunTests["kubectl wait/get"]
    RunTests --> ExportLogs["kind export logs"]
    ExportLogs --> Cleanup["kind delete cluster"]
```

Sources: [.github/workflows/docker.yaml:1-5](), [.github/workflows/podman.yml:1-5](), [.github/workflows/nerdctl.yaml:1-5](), [.github/workflows/vm.yaml:1-5]()

## Provider-Specific Workflows

KIND tests across multiple container runtimes using provider-specific workflows:

### Docker Workflow
The Docker workflow tests KIND with the Docker container runtime on `ubuntu-24.04` [.github/workflows/docker.yaml:17]().
- Runs a build matrix with `ipv4`/`ipv6` and `singleNode`/`multiNode`/`multiMaster` configurations [.github/workflows/docker.yaml:21-23]().
- Tests loading a Docker image using `/usr/local/bin/kind load docker-image busybox` [.github/workflows/docker.yaml:78-82]().
- Exports logs to `/tmp/kind/logs` and uploads them as artifacts [.github/workflows/docker.yaml:83-95]().

### Podman Workflow
The Podman workflow tests KIND with the Podman container runtime on `ubuntu-24.04` [.github/workflows/podman.yml:17]().
- Uses the `KIND_EXPERIMENTAL_PROVIDER: "podman"` environment variable [.github/workflows/podman.yml:28]().
- Installs `dnsmasq` for custom networks and a specific `crun` version (1.14.3) to resolve compatibility issues [.github/workflows/podman.yml:40-49]().
- Runs a test matrix including `ipv4`/`ipv6` and `singleNode`/`multiNode` [.github/workflows/podman.yml:21-23]().

### Nerdctl Workflow
The Nerdctl workflow tests KIND with the nerdctl container runtime on `ubuntu-24.04` [.github/workflows/nerdctl.yaml:17]().
- Explicitly removes Docker and Podman to ensure a clean nerdctl/containerd environment [.github/workflows/nerdctl.yaml:39-42]().
- Installs the nerdctl full package and enables the `containerd` service [.github/workflows/nerdctl.yaml:44-47]().
- Uses `KIND_EXPERIMENTAL_PROVIDER: "nerdctl"` [.github/workflows/nerdctl.yaml:30]().

### VM Workflow (Lima)
The VM workflow tests KIND in a virtualized environment using Lima on `ubuntu-24.04` [.github/workflows/vm.yaml:17]().
- Tests Fedora templates with both Docker and Podman providers in `rootful` and `rootless` modes [.github/workflows/vm.yaml:23-35]().
- Uses a helper script `hack/ci/lima-helper.sh` to execute commands inside the VM [.github/workflows/vm.yaml:39]().
- For rootless Docker, it disables the rootful daemon and runs `dockerd-rootless-setuptool.sh install` [.github/workflows/vm.yaml:86-95]().

## Test Matrix and Environment Setup

### Matrix Configuration

| Provider | OS Template | IP Family | Deployment Types | Rootless Support |
| :--- | :--- | :--- | :--- | :--- |
| Docker | Ubuntu | IPv4, IPv6 | Single, Multi, Multi-Master | N/A (Standard) |
| Podman | Ubuntu | IPv4, IPv6 | Single, Multi | N/A (Standard) |
| Nerdctl | Ubuntu | IPv4 | Single, Multi | N/A (Standard) |
| VM (Docker) | Fedora | N/A | Single | Rootful, Rootless |
| VM (Podman) | Fedora | N/A | Single | Rootful, Rootless |

Sources: [.github/workflows/docker.yaml:21-23](), [.github/workflows/podman.yml:21-23](), [.github/workflows/nerdctl.yaml:21-23](), [.github/workflows/vm.yaml:21-35]()

### Go Environment and Tooling
Workflows standardize the Go environment using the version defined in `.go-version` [.github/workflows/vm.yaml:45-55](). Binary dependencies and linters are managed via Go modules in the `hack/tools` directory.

```mermaid
classDiagram
    class Tools {
        <<module>>
        sigs.k8s.io/kind/hack/tools
    }
    class Dependencies {
        golangci-lint/v2
        gotestsum
        code-generator
    }
    class VerifyScripts {
        shellcheck.sh
        lint.sh
        generated.sh
    }
    Tools --> Dependencies : require
    VerifyScripts ..> Tools : uses
```

Sources: [hack/tools/go.mod:1-9](), [hack/tools/tools.go:10-19](), [hack/make-rules/verify/shellcheck.sh:1-30]()

## Workflow Process Detail

### Initialization and Build
The `setup-env` action handles the core environment preparation [.github/actions/setup-env/action.yaml](). For CI verification of KIND's own sources, `hack/ci/build-all.sh` triggers a cross-platform build via `hack/release/build/cross.sh` [hack/ci/build-all.sh:21-26]().

### Cluster Lifecycle in CI
1.  **Creation**: Clusters are created using `kind create cluster` with a YAML configuration passed via stdin [.github/workflows/docker.yaml:35-41]().
2.  **Validation**: The workflow waits for the `kube-dns` pods to be ready using `kubectl wait` [.github/workflows/docker.yaml:74]().
3.  **Logging**: `kind export logs /tmp/kind/logs` is called regardless of success or failure to ensure debugability [.github/workflows/docker.yaml:84-88]().
4.  **Cleanup**: `kind delete cluster` is executed at the end of the job [.github/workflows/docker.yaml:98]().

## Artifact Delivery (CLI Push)

KIND automates the delivery of the latest CLI binaries to Google Cloud Storage (GCS) via `hack/ci/push-latest-cli/push-latest-cli.sh`.

```mermaid
graph LR
    Build["hack/release/build/cross.sh"] --> Tarball["tar (bin/platform.tgz)"]
    Tarball --> GCS["gsutil cp (k8s-staging-kind)"]
    E2EScript["hack/ci/e2e-k8s.sh"] --> GCS
```

-   **Binaries**: Built for all platforms and uploaded to `gs://${BUCKET}/${version}/kind-${platform}` [hack/ci/push-latest-cli/push-latest-cli.sh:41-64]().
-   **Bundles**: A tarball containing the `kind` binary and `e2e-k8s.sh` is created for consumption by Kubernetes CI [hack/ci/push-latest-cli/push-latest-cli.sh:50-57]().
-   **Versioning**: Uploads are tagged with both `latest` and the short git commit hash [hack/ci/push-latest-cli/push-latest-cli.sh:31-39]().

Sources: [hack/ci/push-latest-cli/push-latest-cli.sh:20-70]()

## CI Verification Scripts

KIND employs several verification scripts to maintain code health:
-   **Shellcheck**: `hack/make-rules/verify/shellcheck.sh` lints all shell scripts in the repository, using a Docker-based shellcheck if the local version doesn't match `0.9.0` [hack/make-rules/verify/shellcheck.sh:28-30, 75-84]().
-   **Linting**: Uses `golangci-lint` as defined in `hack/tools/go.mod` [hack/tools/go.mod:6]().

Sources: [hack/make-rules/verify/shellcheck.sh:49-52](), [hack/tools/go.mod:1-9]()

---

# Page: End-to-End Testing

# End-to-End Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hack/ci/e2e-k8s.sh](hack/ci/e2e-k8s.sh)
- [hack/ci/e2e.sh](hack/ci/e2e.sh)
- [pkg/cluster/internal/kubeadm/config_test.go](pkg/cluster/internal/kubeadm/config_test.go)
- [pkg/internal/apis/config/encoding/load_test.go](pkg/internal/apis/config/encoding/load_test.go)
- [pkg/internal/apis/config/encoding/testdata/v1alpha4/valid-kind-workers-patches.yaml](pkg/internal/apis/config/encoding/testdata/v1alpha4/valid-kind-workers-patches.yaml)
- [pkg/internal/apis/config/encoding/testdata/v1alpha4/valid-port-and-mount.yaml](pkg/internal/apis/config/encoding/testdata/v1alpha4/valid-port-and-mount.yaml)
- [site/content/docs/user/local-registry.md](site/content/docs/user/local-registry.md)
- [site/content/docs/user/private-registries.md](site/content/docs/user/private-registries.md)
- [site/static/examples/kind-gcr.sh](site/static/examples/kind-gcr.sh)
- [site/static/examples/kind-with-registry.sh](site/static/examples/kind-with-registry.sh)

</details>



This page documents the end-to-end (E2E) testing framework and practices in KIND (Kubernetes IN Docker). End-to-end testing in KIND serves two key purposes: validating KIND's functionality as a Kubernetes cluster provisioner and enabling Kubernetes itself to be tested using KIND as the infrastructure provider.

## Overview

KIND's end-to-end testing system enables running Kubernetes conformance and feature tests against KIND-provisioned clusters. This ensures that KIND creates valid Kubernetes clusters that behave correctly according to Kubernetes specifications. The testing framework is designed to be used both in Continuous Integration (CI) environments and by developers locally.

```mermaid
flowchart TD
    subgraph "KIND E2E Testing System"
        direction LR
        build["Build KIND & Node Image"]
        create["Create Test Cluster"]
        test["Run K8s E2E Tests"]
        export["Export Logs"]
        cleanup["Delete Cluster"]
    end

    build --> create
    create --> test
    test --> export
    export --> cleanup
```

Sources: [hack/ci/e2e-k8s.sh:1-20](), [hack/ci/e2e.sh:1-20]()

## Test Infrastructure

KIND's end-to-end testing infrastructure consists of shell scripts that orchestrate cluster creation, test execution, and result collection. The primary components include:

1.  **`e2e-k8s.sh`**: The core logic script. It builds Kubernetes components, creates a KIND cluster with specific patches (like log verbosity), and executes the Ginkgo-based E2E test suite [hack/ci/e2e-k8s.sh:71-84]().
2.  **`e2e.sh`**: A wrapper script that handles environment setup, including installing the `kind` binary to a temporary directory before calling `e2e-k8s.sh` [hack/ci/e2e.sh:31-47]().
3.  **Local/Private Registry Integration**: Scripts like `kind-with-registry.sh` provide patterns for testing clusters with local container registries [site/static/examples/kind-with-registry.sh:1-30]().

```mermaid
flowchart TD
    subgraph "Test Infrastructure Components"
        e2e["hack/ci/e2e.sh<br>(Main Test Entry Point)"]
        e2e_k8s["hack/ci/e2e-k8s.sh<br>(K8s Test Runner)"]
        kind_binary["kind Binary"]
        k8s_repo["Kubernetes Repository"]
        artifacts["Test Artifacts<br>(Logs, Results)"]
    end
    
    e2e --> kind_binary
    e2e --> e2e_k8s
    e2e_k8s --> kind_binary
    e2e_k8s --> k8s_repo
    e2e_k8s --> artifacts
```

Sources: [hack/ci/e2e-k8s.sh:41-58](), [hack/ci/e2e.sh:31-47](), [site/static/examples/kind-with-registry.sh:1-11]()

## Running Kubernetes E2E Tests

The core of KIND's testing is running the standard Kubernetes E2E test suite. The `e2e-k8s.sh` script manages this process through several key functions:

### Build Phase
The `build()` function compiles necessary Kubernetes binaries including `kubectl`, `e2e.test`, and the `ginkgo` runner. It also builds the node image from the current Kubernetes checkout using `kind build node-image` [hack/ci/e2e-k8s.sh:71-84]().

### Cluster Provisioning
The `create_cluster()` function generates a `kind-config.yaml` dynamically. It typically provisions a 3-node cluster (1 control-plane, 2 workers) to satisfy conformance requirements [hack/ci/e2e-k8s.sh:97-110](). It applies `kubeadmConfigPatches` to set component log levels and optimize container log rotation [hack/ci/e2e-k8s.sh:113-157](). The `kubeadmConfigPatches` section includes configurations for both `v1beta4` and `v1beta3` API versions of `kubeadm.k8s.io`, ensuring compatibility across different Kubernetes versions [hack/ci/e2e-k8s.sh:119-190](). The appropriate `kubeadm` API version is selected based on the Kubernetes version being tested [pkg/cluster/internal/kubeadm/config_test.go:23-49]().

### Test Execution Configuration
The framework is highly configurable via environment variables:

| Variable | Purpose | Default |
|----------|---------|---------|
| `FOCUS` | Ginkgo focus regex | `[Conformance]` [hack/ci/e2e-k8s.sh:24]() |
| `SKIP` | Ginkgo skip regex | Unset [hack/ci/e2e-k8s.sh:23]() |
| `FEATURE_GATES` | JSON map of feature gates | `{}` [hack/ci/e2e-k8s.sh:32-35]() |
| `RUNTIME_CONFIG` | API server --runtime-config | `{}` [hack/ci/e2e-k8s.sh:36-39]() |
| `IP_FAMILY` | IPv4, IPv6, or dual-stack | `ipv4` [hack/ci/e2e-k8s.sh:102]() |

```mermaid
sequenceDiagram
    participant User
    participant E2E as e2e-k8s.sh
    participant KIND as kind
    participant K8s as Kubernetes E2E
    
    User->>E2E: Run with config variables
    E2E->>KIND: build node-image
    E2E->>E2E: make all WHAT=cmd/kubectl test/e2e/e2e.test
    E2E->>KIND: create cluster --config=kind-config.yaml
    Note over KIND: Applies kubeadm patches & feature gates
    KIND-->>E2E: Cluster Ready
    E2E->>K8s: Run ginkgo e2e.test
    K8s-->>E2E: Results
    E2E->>KIND: export logs
    E2E->>KIND: delete cluster
```

Sources: [hack/ci/e2e-k8s.sh:87-202](), [hack/ci/e2e-k8s.sh:41-58]()

## Registry Integration for CI

For CI environments that require pulling images from private or local registries, KIND provides several integration strategies:

### Local Registry Hosting
The `kind-with-registry.sh` script demonstrates how to run a local Docker registry and connect it to the KIND network [site/static/examples/kind-with-registry.sh:4-11](). It uses `containerdConfigPatches` to configure the nodes to recognize the local registry via `certs.d` [site/static/examples/kind-with-registry.sh:23-30](). This configuration ensures that `localhost:5001` on the host is rerouted to the `kind-registry:5000` container within the cluster, allowing consistent image pulling and pushing [site/content/docs/user/local-registry.md:38-41]().

### Private Registry Credentials
To use private registries like GCR, KIND supports mounting `config.json` to nodes or programmatically injecting credentials.
*   **Mounting**: Use `extraMounts` to map a host Docker config to `/var/lib/kubelet/config.json` [site/content/docs/user/private-registries.md:44-54](). This is a common pattern for providing credentials or certificates [site/content/docs/user/private-registries.md:101-107]().
*   **Runtime Injection**: The `kind-gcr.sh` example shows how to `docker cp` credentials into running nodes and restart the `kubelet.service` via `systemctl` [site/static/examples/kind-gcr.sh:31-38](). This method involves creating a temporary Docker config with access tokens and then distributing it to each node [site/static/examples/kind-gcr.sh:22-26]().

Sources: [site/static/examples/kind-with-registry.sh:40-52](), [site/content/docs/user/private-registries.md:104-113](), [site/static/examples/kind-gcr.sh:31-38](), [site/content/docs/user/local-registry.md:38-41]()

## Integration and Unit Testing

Beyond E2E testing of Kubernetes, KIND contains its own internal test suites:

*   **Unit Tests**: Focused on individual package logic. Run via `hack/make-rules/test.sh` with the `MODE=unit` flag, which sets `-short` and `-tags=nointegration` [hack/make-rules/test.sh:37-38](). An example is `TestLoadCurrent` in `pkg/internal/apis/config/encoding/load_test.go`, which tests the loading of KIND cluster configuration files [pkg/internal/apis/config/encoding/load_test.go:23-125]().
*   **Integration Tests**: Test KIND's internal providers (like the Docker provider's network logic). The `MaybeSkip` function in `pkg/internal/integration` is used to skip these when `testing.Short()` is true [pkg/internal/integration/integration.go:30-34]().
*   **Network Tests**: Specific tests for Docker network creation, subnet generation (ULA `fc00::/8`), and duplicate network removal [pkg/cluster/internal/providers/docker/network_test.go:26-59]().

```mermaid
flowchart TD
    subgraph "KIND Internal Testing"
        test_sh["hack/make-rules/test.sh"]
        unit["Unit Tests<br>(nointegration tag)"]
        integration["Integration Tests<br>(TestIntegration prefix)"]
        
        subgraph "Docker Provider Tests"
            net_test["Test_generateULASubnetFromName"]
            sort_test["Test_sortNetworkInspectEntries"]
        end

        subgraph "Config Encoding Tests"
            load_test["TestLoadCurrent<br>(pkg/internal/apis/config/encoding/load_test.go)"]
        end
    end
    
    test_sh --> unit
    test_sh --> integration
    unit --> load_test
    integration --> net_test
    integration --> sort_test
```

Sources: [hack/make-rules/test.sh:32-41](), [pkg/internal/integration/integration.go:30-34](), [pkg/cluster/internal/providers/docker/network_test.go:72-162](), [pkg/internal/apis/config/encoding/load_test.go:23-125]()

## Debugging and Artifacts

When an E2E test fails, the `cleanup()` function in `e2e-k8s.sh` ensures that logs are preserved before the cluster is destroyed.
*   **Log Export**: The script runs `kind export logs "${ARTIFACTS}"` if a cluster creation was attempted [hack/ci/e2e-k8s.sh:48-51]().
*   **Retention**: The `kind create cluster` command is called with the `--retain` flag in CI scripts to keep nodes alive for inspection if the creation itself fails [hack/ci/e2e-k8s.sh:197-202]().
*   **Signal Handling**: A `trap` is set for `INT` and `TERM` signals to ensure the `GINKGO_PID` is killed and cleanup is performed [hack/ci/e2e-k8s.sh:62-68]().

Sources: [hack/ci/e2e-k8s.sh:43-58](), [hack/ci/e2e-k8s.sh:62-68]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [RELEASE.md](RELEASE.md)
- [hack/build/README.md](hack/build/README.md)
- [hack/build/goinstalldir.sh](hack/build/goinstalldir.sh)
- [hack/build/gotoolchain.sh](hack/build/gotoolchain.sh)
- [hack/build/init-buildx.sh](hack/build/init-buildx.sh)
- [hack/build/setup-go.sh](hack/build/setup-go.sh)
- [hack/release/build/cross.sh](hack/release/build/cross.sh)
- [hack/release/build/push-node.sh](hack/release/build/push-node.sh)
- [hack/release/create.sh](hack/release/create.sh)
- [hack/release/get-contributors.sh](hack/release/get-contributors.sh)
- [hack/release/push-node.sh](hack/release/push-node.sh)
- [images/Makefile.common.in](images/Makefile.common.in)
- [pkg/cmd/kind/version/version.go](pkg/cmd/kind/version/version.go)
- [pkg/cmd/kind/version/version_test.go](pkg/cmd/kind/version/version_test.go)

</details>



This document describes the process for creating and publishing KIND (Kubernetes IN Docker) releases. It covers versioning logic, release automation scripts, cross-compilation of binaries, and the lifecycle of node images.

## Purpose and Scope

This page documents the technical implementation of creating, building, and publishing KIND releases. It focuses on the release automation scripts and workflows used by maintainers to produce consistent, reproducible releases and multi-architecture container images.

## Release Overview

The KIND release process is divided into three phases: publishing node images, cutting the CLI release, and updating documentation.

TITLE: Release Lifecycle
```mermaid
flowchart TB
    subgraph "Phase 1: Node Images"
        direction TB
        build_node["Build & Push to Staging (push-node.sh)"]
        test_node["Test Staging Image in CI"]
        promote_node["Promote to Docker Hub (crane cp)"]
        update_def["Update defaults/image.go with Digest"]
    end

    subgraph "Phase 2: CLI Release"
        direction TB
        run_create["Run create.sh"]
        update_code["Update version.go (Core & PreRelease)"]
        cross_build["Cross-Compile Binaries (cross.sh)"]
        tag_git["Tag & Commit vX.Y.Z"]
        next_alpha["Set next vX.Y.Z-alpha"]
    end

    subgraph "Phase 3: Documentation"
        direction TB
        gen_contrib["Generate Contributor List"]
        gh_release["Create GitHub Release & Upload Assets"]
        bump_docs["Update README.md & site/config.toml"]
    end

    build_node --> test_node
    test_node --> promote_node
    promote_node --> update_def
    update_def --> run_create
    run_create --> update_code
    update_code --> cross_build
    cross_build --> tag_git
    tag_git --> next_alpha
    next_alpha --> gen_contrib
    gen_contrib --> gh_release
    gh_release --> bump_docs
```

Sources: [RELEASE.md:18-202](), [hack/release/create.sh:66-76](), [hack/release/build/push-node.sh:65-83]()

## Version Management

KIND uses Semantic Versioning 2.0.0. The version string is constructed dynamically in `pkg/cmd/kind/version/version.go` using a combination of hardcoded constants and build-time injections.

### Version String Construction
The function `version(core, preRelease, commit, commitCount)` [pkg/cmd/kind/version/version.go:35-52]() assembles the version:
1. **Core**: The base version (e.g., `0.32.0`) defined in `versionCore` [pkg/cmd/kind/version/version.go:61]().
2. **Pre-release**: Appended if `versionPreRelease` is not empty (e.g., `-alpha`) [pkg/cmd/kind/version/version.go:65]().
3. **Commit Count**: If provided via `gitCommitCount`, it is appended to the pre-release (e.g., `-alpha.15`) [pkg/cmd/kind/version/version.go:69]().
4. **Build Metadata**: A 14-character short hash of `gitCommit` is appended with a `+` prefix for pre-release versions [pkg/cmd/kind/version/version.go:46-50]().

### Build-Time Injection
The `Makefile` injects metadata into the binary using linker flags (`-X`):
- `gitCommit`: Captured via `git rev-parse HEAD` [Makefile:29]().
- `gitCommitCount`: Calculated using `git describe --tags` [Makefile:31]().

These are mapped to the `sigs.k8s.io/kind/pkg/cmd/kind/version` package variables during the `go build` process [Makefile:60-62]().

Sources: [pkg/cmd/kind/version/version.go:31-73](), [Makefile:56-62]()

## Release Automation Scripts

### create.sh
The `hack/release/create.sh` script orchestrates the CLI release. It requires `gsed` (GNU sed) to perform in-place updates of the Go source files [hack/release/create.sh:35-42]().

**Execution Flow:**
1. **Release Commit**: Sets `versionCore` to the target release and clears `versionPreRelease`. It then commits and tags (e.g., `v0.31.0`) [hack/release/create.sh:67-69]().
2. **Binary Build**: Calls `hack/release/build/cross.sh` to generate release artifacts [hack/release/create.sh:71]().
3. **Next Alpha**: Updates `versionCore` to the next planned version and sets `versionPreRelease` to `alpha`. It commits and tags (e.g., `v0.32.0-alpha`) [hack/release/create.sh:74-76]().

Sources: [hack/release/create.sh:18-87]()

### cross.sh
This script handles cross-compilation for five target platforms: `windows/amd64`, `darwin/amd64`, `darwin/arm64`, `linux/amd64`, and `linux/arm64` [hack/release/build/cross.sh:43-47]().

It uses `xargs -P` to run builds in parallel based on the `PARALLELISM` variable (default 6) [hack/release/build/cross.sh:25-37](). After compilation, it generates `.sha256sum` files for every binary in the `bin/` directory [hack/release/build/cross.sh:52-55]().

Sources: [hack/release/build/cross.sh:20-56]()

## Node Image Publishing

Node images must be published before the CLI release because their digests are hardcoded into KIND's default configuration.

### Multi-Architecture Builds
The `hack/release/build/push-node.sh` script (for Kubernetes versions < 1.31) and `hack/release/push-node.sh` (for Kubernetes versions >= 1.31) automate this process.

The older `hack/release/build/push-node.sh` script:
1. **Environment Setup**: Ensures QEMU is registered via `binfmt` to allow cross-arch container execution [hack/release/build/push-node.sh:33]().
2. **Architecture Selection**: Defaults to `amd64` and `arm64` [hack/release/build/push-node.sh:40]().
3. **Build Execution**: Invokes `kind build node-image` for each architecture against a local Kubernetes source tree (`KUBEROOT`) [hack/release/build/push-node.sh:70]().
4. **Manifest Creation**: Pushes individual images to the registry and creates a Docker manifest list to unify them under a single tag [hack/release/build/push-node.sh:77-82]().

The newer `hack/release/push-node.sh` script, used for Kubernetes v1.31+ [hack/release/push-node.sh:16](), takes the Kubernetes version as an argument [hack/release/push-node.sh:28](). It also initializes `buildx` [hack/release/push-node.sh:39]() and then calls `kind build node-image` for each architecture, passing the Kubernetes version directly [hack/release/push-node.sh:56](). Similar to the older script, it pushes individual images and creates a manifest list [hack/release/push-node.sh:63-68]().

TITLE: Node Image Build Logic
```mermaid
graph LR
    subgraph "Code Entities"
        push_node_sh["hack/release/build/push-node.sh"]
        push_node_v1_31_sh["hack/release/push-node.sh"]
        kind_bin["kind binary"]
        k8s_src["KUBEROOT (Kubernetes Source)"]
        k8s_version["Kubernetes Version String"]
    end

    subgraph "Execution"
        push_node_sh -- "1. calls" --> kind_bin
        kind_bin -- "2. builds from" --> k8s_src
        push_node_sh -- "3. pushes" --> reg_staging["Registry (gcr.io/k8s-staging-kind)"]
        reg_staging -- "4. manifests" --> multi_arch_staging["Multi-arch Image Tag"]

        push_node_v1_31_sh -- "1. calls" --> kind_bin
        kind_bin -- "2. builds for" --> k8s_version
        push_node_v1_31_sh -- "3. pushes" --> reg_staging
        reg_staging -- "4. manifests" --> multi_arch_staging
    end
```

Sources: [hack/release/build/push-node.sh:18-83](), [hack/release/push-node.sh:16-69](), [RELEASE.md:18-56]()

## Build System Infrastructure

KIND uses a tiered build system involving Makefiles and helper scripts to ensure consistency across environments.

### Go Toolchain Management
- **.go-version**: A file containing the required Go version [images/Makefile.common.in:28]().
- **gotoolchain.sh**: Reads `.go-version` and exports the `GOTOOLCHAIN` variable [hack/build/gotoolchain.sh]().
- **setup-go.sh**: Uses the `gimme` tool to install and configure the specific Go environment if the host version does not match [hack/build/setup-go.sh:32-44]().

### Image Build Framework
All KIND-related images (base, node, etc.) share logic via `images/Makefile.common.in`.
- **buildx**: Used for multi-platform builds [images/Makefile.common.in:30-36]().
- **init-buildx.sh**: Initializes a `docker-container` driver builder named `kind-builder` and sets up QEMU for Linux hosts [hack/build/init-buildx.sh:29-40]().

TITLE: Build Infrastructure Mapping
```mermaid
classDiagram
    class Makefile {
        +COMMIT
        +COMMIT_COUNT
        +KIND_BUILD_FLAGS
        +kind()
    }
    class SetupGo {
        +GO_VERSION
        +GOTOOLCHAIN
        +eval gimme()
    }
    class InitBuildx {
        +docker buildx create()
        +binfmt/qemu
    }
    class VersionGo {
        +versionCore
        +versionPreRelease
        +Version()
    }

    Makefile ..> SetupGo : calls hack/build/setup-go.sh
    Makefile ..> VersionGo : injects -X flags
    InitBuildx ..> Makefile : provides buildx context
```

Sources: [Makefile:24-62](), [hack/build/setup-go.sh:28-48](), [hack/build/init-buildx.sh:16-40](), [images/Makefile.common.in:1-55]()

## Release Checklist Summary

| Step | Action | Reference |
| :--- | :--- | :--- |
| **1** | Build node images for `amd64`/`arm64` | `push-node.sh` [RELEASE.md:26]() |
| **2** | Promote staging images to `kindest/node` | `crane cp` [RELEASE.md:62]() |
| **3** | Update `pkg/apis/config/defaults/image.go` | Digest update [RELEASE.md:79]() |
| **4** | Run release script | `create.sh <ver> <next>` [RELEASE.md:99]() |
| **5** | Generate contributors | `get-contributors.sh` [hack/release/get-contributors.sh:24-46]() |
| **6** | Publish GitHub Release | Upload `bin/kind-*` [RELEASE.md:153]() |
| **7** | Update Documentation | `README.md` & `config.toml` [RELEASE.md:175]()

Sources: [RELEASE.md:204-227]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.go-version](.go-version)
- [Makefile](Makefile)
- [README.md](README.md)
- [hack/build/gotoolchain.sh](hack/build/gotoolchain.sh)
- [hack/build/setup-go.sh](hack/build/setup-go.sh)
- [hack/release/create.sh](hack/release/create.sh)
- [images/base/Dockerfile](images/base/Dockerfile)
- [images/base/README.md](images/base/README.md)
- [images/base/files/etc/containerd/config.toml](images/base/files/etc/containerd/config.toml)
- [images/base/files/usr/local/bin/entrypoint](images/base/files/usr/local/bin/entrypoint)
- [images/kindnetd/Dockerfile](images/kindnetd/Dockerfile)
- [images/kindnetd/cmd/kindnetd/cni.go](images/kindnetd/cmd/kindnetd/cni.go)
- [images/kindnetd/cmd/kindnetd/main.go](images/kindnetd/cmd/kindnetd/main.go)
- [images/kindnetd/cmd/kindnetd/masq.go](images/kindnetd/cmd/kindnetd/masq.go)
- [images/kindnetd/cmd/kindnetd/routes.go](images/kindnetd/cmd/kindnetd/routes.go)
- [images/kindnetd/go.mod](images/kindnetd/go.mod)
- [images/kindnetd/go.sum](images/kindnetd/go.sum)
- [images/node/README.md](images/node/README.md)
- [pkg/apis/config/defaults/image.go](pkg/apis/config/defaults/image.go)
- [pkg/apis/config/v1alpha4/default.go](pkg/apis/config/v1alpha4/default.go)
- [pkg/apis/config/v1alpha4/types.go](pkg/apis/config/v1alpha4/types.go)
- [pkg/build/nodeimage/const.go](pkg/build/nodeimage/const.go)
- [pkg/build/nodeimage/const_cni.go](pkg/build/nodeimage/const_cni.go)
- [pkg/build/nodeimage/const_storage.go](pkg/build/nodeimage/const_storage.go)
- [pkg/build/nodeimage/defaults.go](pkg/build/nodeimage/defaults.go)
- [pkg/build/nodeimage/doc.go](pkg/build/nodeimage/doc.go)
- [pkg/build/nodeimage/helpers.go](pkg/build/nodeimage/helpers.go)
- [pkg/cluster/internal/create/actions/kubeadminit/init.go](pkg/cluster/internal/create/actions/kubeadminit/init.go)
- [pkg/cluster/internal/create/actions/kubeadmjoin/join.go](pkg/cluster/internal/create/actions/kubeadmjoin/join.go)
- [pkg/cluster/internal/create/actions/waitforready/waitforready.go](pkg/cluster/internal/create/actions/waitforready/waitforready.go)
- [pkg/cluster/internal/kubeadm/config.go](pkg/cluster/internal/kubeadm/config.go)
- [pkg/cluster/internal/providers/docker/provider.go](pkg/cluster/internal/providers/docker/provider.go)
- [pkg/cluster/internal/providers/nerdctl/provider.go](pkg/cluster/internal/providers/nerdctl/provider.go)
- [pkg/cluster/internal/providers/podman/provider.go](pkg/cluster/internal/providers/podman/provider.go)
- [pkg/cluster/internal/providers/provider.go](pkg/cluster/internal/providers/provider.go)
- [pkg/cluster/provider.go](pkg/cluster/provider.go)
- [pkg/cmd/kind/version/version.go](pkg/cmd/kind/version/version.go)
- [pkg/cmd/kind/version/version_test.go](pkg/cmd/kind/version/version_test.go)
- [pkg/internal/apis/config/convert_v1alpha4.go](pkg/internal/apis/config/convert_v1alpha4.go)
- [pkg/internal/apis/config/default.go](pkg/internal/apis/config/default.go)
- [pkg/internal/apis/config/types.go](pkg/internal/apis/config/types.go)
- [pkg/internal/apis/config/validate.go](pkg/internal/apis/config/validate.go)
- [pkg/internal/apis/config/validate_test.go](pkg/internal/apis/config/validate_test.go)
- [pkg/internal/version/doc.go](pkg/internal/version/doc.go)
- [pkg/internal/version/version.go](pkg/internal/version/version.go)
- [pkg/internal/version/version_test.go](pkg/internal/version/version_test.go)
- [pkg/log/doc.go](pkg/log/doc.go)
- [pkg/log/types.go](pkg/log/types.go)
- [site/config.toml](site/config.toml)
- [site/content/_index.md](site/content/_index.md)
- [site/content/docs/contributing/development.md](site/content/docs/contributing/development.md)
- [site/content/docs/user/configuration.md](site/content/docs/user/configuration.md)
- [site/content/docs/user/ingress.md](site/content/docs/user/ingress.md)
- [site/content/docs/user/known-issues.md](site/content/docs/user/known-issues.md)
- [site/content/docs/user/loadbalancer.md](site/content/docs/user/loadbalancer.md)
- [site/content/docs/user/quick-start.md](site/content/docs/user/quick-start.md)
- [site/content/docs/user/resources.md](site/content/docs/user/resources.md)
- [site/content/docs/user/rootless.md](site/content/docs/user/rootless.md)
- [site/content/docs/user/using-wsl2.md](site/content/docs/user/using-wsl2.md)
- [site/content/docs/user/working-offline.md](site/content/docs/user/working-offline.md)
- [site/static/examples/ingress/usage.yaml](site/static/examples/ingress/usage.yaml)
- [site/static/examples/loadbalancer/usage.yaml](site/static/examples/loadbalancer/usage.yaml)

</details>



This glossary defines technical terms, jargon, and domain-specific concepts used within the KIND (Kubernetes IN Docker) codebase. It provides an overview of how these concepts are implemented and links them to specific code entities.

## Core Concepts

### Node Image
A "Node Image" is a container image designed to act as a Kubernetes node. Unlike standard application containers, a KIND node image runs `systemd` as PID 1 to manage system services like `containerd`, `kubelet`, and `ssh`.

*   **Implementation**: Built using a multi-stage Dockerfile that installs essential networking tools (`iptables`, `iproute2`), container runtimes (`containerd`, `runc`), and Kubernetes binaries.
*   **Key Files**:
    *   `images/base/Dockerfile`: Defines the base OS (Debian) and systemd setup [images/base/Dockerfile:23-91]().
    *   `pkg/build/nodeimage/defaults.go`: Defines the default node image name `kindest/node:latest` [pkg/build/nodeimage/defaults.go:20-20]().
    *   `pkg/apis/config/defaults/image.go`: Defines the specific tagged version used by default [pkg/apis/config/defaults/image.go:21-21]().

Sources: [images/base/Dockerfile:23-91](), [pkg/build/nodeimage/defaults.go:20-20](), [pkg/apis/config/defaults/image.go:21-21]()

### Entrypoint
The script that serves as the `ENTRYPOINT` for the node container. It handles critical environment setup before handing control to `systemd`.

*   **Behavior**:
    1.  Detects if running in a User Namespace (Rootless) [images/base/files/usr/local/bin/entrypoint:35-39]().
    2.  Configures `containerd` snapshotters based on the underlying filesystem (e.g., using `fuse-overlayfs` for ZFS or rootless) [images/base/files/usr/local/bin/entrypoint:113-148]().
    3.  Applies proxy settings to the systemd environment [images/base/files/usr/local/bin/entrypoint:150-158]().
    4.  Fixes mount permissions for user namespace compatibility [images/base/files/usr/local/bin/entrypoint:160-187]().

Sources: [images/base/files/usr/local/bin/entrypoint:35-39](), [images/base/files/usr/local/bin/entrypoint:113-148](), [images/base/files/usr/local/bin/entrypoint:150-158](), [images/base/files/usr/local/bin/entrypoint:160-187]()

### Provider
An abstraction layer that allows KIND to interact with different container runtimes (Docker, Podman, or Nerdctl) to provision the "node" containers.

*   **Implementation**: Each provider implements logic to translate KIND cluster configurations into runtime-specific CLI arguments (e.g., `--privileged`, `--cgroupns=private`).
*   **Key Entities**:
    *   `planCreation`: Logic to determine which containers need to be created [pkg/cluster/internal/providers/docker/provider.go](), [pkg/cluster/internal/providers/podman/provider.go]().
    *   `commonArgs`: Generates standard flags like `--detach` and `--net` [pkg/cluster/internal/providers/docker/provider.go]().

Sources: [pkg/cluster/internal/providers/docker/provider.go](), [pkg/cluster/internal/providers/podman/provider.go]()

### Kindnetd
KIND's default CNI (Container Network Interface) implementation. It is a minimal daemonset that handles pod networking and basic network policy.

*   **Implementation**: Defined as a static manifest within the Go code.
*   **Key Entity**: `defaultCNIManifest` in `pkg/build/nodeimage/const_cni.go` [pkg/build/nodeimage/const_cni.go:28-160]().

Sources: [pkg/build/nodeimage/const_cni.go:28-160]()

---

## Technical Jargon & Implementation Mapping

### Node Provisioning Flow
The following diagram maps the natural language "Cluster Creation" process to the internal code entities and data structures.

**Diagram: Cluster Provisioning Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User runs 'kind create cluster'"]
        B["KIND determines Node Roles"]
        C["KIND creates Containers"]
        D["KIND runs Kubeadm"]
    end

    subgraph "Code Entity Space"
        A --> API["pkg/internal/apis/config.Cluster"]
        API --> PLAN["planCreation() in providers"]
        PLAN --> ARGS["runArgsForNode()"]
        ARGS --> EXEC["createContainerWithWaitUntilSystemdReachesMultiUserSystem()"]
        EXEC --> KUBEADM["pkg/cluster/internal/kubeadm.ConfigData"]
    end

    PLAN -- "Labels nodes" --> LABELS["clusterLabelKey / nodeRoleLabelKey"]
    KUBEADM -- "Generates" --> TEMPLATE["ConfigTemplateBetaV2"]
```
Sources: [pkg/cluster/internal/providers/docker/provider.go](), [pkg/cluster/internal/providers/podman/provider.go](), [pkg/cluster/internal/kubeadm/config.go:34-110]()

### Node Image Layers
KIND node images are constructed through several layers to ensure all dependencies for a Kubernetes node are present within a single container.

**Diagram: Node Image Hierarchy**
```mermaid
graph BT
    subgraph "Container Image Layers"
        BASE["Base Image (Debian Slim)"]
        SYS["Systemd & Basic Utils"]
        RUNTIME["Container Runtime (Containerd/Runc)"]
        K8S["Kubernetes Binaries (Kubelet/Kubeadm)"]
        FINAL["kindest/node Image"]
    end

    subgraph "Code Reference"
        BASE_FILE["images/base/Dockerfile"]
        GO_BUILD["go-build stage"]
        BIN_CONST["pkg/build/nodeimage/defaults.go"]
    end

    BASE --> SYS
    SYS --> RUNTIME
    RUNTIME --> K8S
    K8S --> FINAL

    BASE_FILE -. "defines" .-> BASE
    GO_BUILD -. "compiles" .-> RUNTIME
    BIN_CONST -. "names" .-> FINAL
```
Sources: [images/base/Dockerfile:23-141](), [pkg/build/nodeimage/defaults.go:20-25]()

---

## Terminology Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ControlPlaneEndpoint** | The address of the external load balancer or the bootstrap node for the API server. | [pkg/cluster/internal/kubeadm/config.go:39-39]() |
| **ExtraMounts** | User-defined host paths to be mounted into the node containers. | [pkg/apis/config/v1alpha4/types.go]() |
| **Implicit LoadBalancer** | An Envoy-based container automatically created when multiple control-plane nodes are defined. | [pkg/cluster/internal/providers/docker/provider.go]() |
| **Snapshotter** | The `containerd` mechanism for managing container filesystems (e.g., `overlayfs`, `fuse-overlayfs`). | [images/base/files/usr/local/bin/entrypoint:113-117]() |
| **UserNS (Rootless)** | Running KIND without root privileges, requiring specific cgroup and subuid/subgid mapping. | [images/base/files/usr/local/bin/entrypoint:35-39]() |
| **CgroupDriver** | The mechanism used to manage cgroups, defaulted to `systemd` in KIND. | [pkg/cluster/internal/kubeadm/config.go:121-121]() |

Sources: [pkg/cluster/internal/kubeadm/config.go:34-178](), [pkg/cluster/internal/providers/docker/provider.go](), [images/base/files/usr/local/bin/entrypoint:1-187](), [pkg/apis/config/v1alpha4/types.go]()