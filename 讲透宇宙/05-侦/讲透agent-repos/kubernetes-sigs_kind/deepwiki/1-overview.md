<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes-sigs/kind · page 1 Overview · fetched 2026-11-19 -->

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

