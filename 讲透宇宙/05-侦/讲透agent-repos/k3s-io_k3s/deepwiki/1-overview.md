<!-- source: DeepWiki mcp.deepwiki.com · repo k3s-io/k3s · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.manifest](Dockerfile.manifest)
- [Dockerfile.test](Dockerfile.test)
- [GOVERNANCE.md](GOVERNANCE.md)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [docker-compose.yml](docker-compose.yml)
- [docs/adrs/add-dual-stack-support-to-netpol-agent.md](docs/adrs/add-dual-stack-support-to-netpol-agent.md)
- [docs/adrs/deprecating-and-removing-flags.md](docs/adrs/deprecating-and-removing-flags.md)
- [docs/adrs/gh-branch-strategy.md](docs/adrs/gh-branch-strategy.md)
- [docs/adrs/record-architecture-decisions.md](docs/adrs/record-architecture-decisions.md)
- [docs/adrs/standalone-containerd.md](docs/adrs/standalone-containerd.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [install.sh](install.sh)
- [install.sh.sha256sum](install.sh.sha256sum)
- [k3s.service](k3s.service)
- [package/rpm/install.sh](package/rpm/install.sh)
- [pkg/agent/config/config.go](pkg/agent/config/config.go)
- [pkg/agent/flannel/setup.go](pkg/agent/flannel/setup.go)
- [pkg/agent/run.go](pkg/agent/run.go)
- [pkg/agent/syssetup/setup.go](pkg/agent/syssetup/setup.go)
- [pkg/cli/agent/agent.go](pkg/cli/agent/agent.go)
- [pkg/cli/cmds/agent.go](pkg/cli/cmds/agent.go)
- [pkg/cli/cmds/server.go](pkg/cli/cmds/server.go)
- [pkg/cli/server/server.go](pkg/cli/server/server.go)
- [pkg/daemons/agent/agent.go](pkg/daemons/agent/agent.go)
- [pkg/daemons/config/types.go](pkg/daemons/config/types.go)
- [pkg/daemons/control/server.go](pkg/daemons/control/server.go)
- [pkg/server/server.go](pkg/server/server.go)
- [pkg/server/types.go](pkg/server/types.go)
- [tests/docker/selinux/selinux_test.go](tests/docker/selinux/selinux_test.go)
- [tests/install/ubuntu-2404/Vagrantfile](tests/install/ubuntu-2404/Vagrantfile)

</details>



## Purpose and Scope

This document provides a comprehensive overview of K3s, explaining its purpose as a lightweight Kubernetes distribution, its architectural philosophy, and key differentiators from standard Kubernetes. It covers the fundamental design decisions, component organization, and distribution model that make K3s suitable for edge, IoT, and resource-constrained environments.

For detailed information about specific subsystems, see:
- Installation processes and mechanisms: [Installation & Distribution](#2)
- Runtime architecture and component lifecycle: [Core Runtime Architecture](#3)
- Embedded services and controllers: [Embedded Services & Controllers](#4)
- Build system and artifact generation: [Build System & Infrastructure](#5)

Sources: [pkg/cli/server/server.go:51-57](), [pkg/server/server.go:51-98](), [pkg/agent/run.go:55-115]()

## What is K3s

K3s is a certified, production-ready Kubernetes distribution designed to be lightweight, easy to install, and suitable for resource-constrained environments. It packages Kubernetes and all required dependencies into a single binary of less than 100MB, making it ideal for edge computing, IoT devices, CI/CD pipelines, and development environments.

The project maintains forks of core Kubernetes components (`k8s.io/*` replaced with `github.com/k3s-io/kubernetes` in `go.mod`) to optimize them for lightweight deployments while remaining fully compliant with upstream Kubernetes APIs and conformance tests.

Sources: [go.mod:38-78](), [pkg/cli/server/server.go:51-65](), [README.md:1-36]()

## Architectural Philosophy

### Single Binary Design

K3s implements a **multicall binary pattern** where a single executable (`k3s`) can operate as different components based on how it is invoked (`os.Args[0]` or subcommand dispatch). This design dramatically reduces disk footprint and simplifies deployment.

```mermaid
graph TB
    Binary["k3s_binary<br/>(multicall executable)"]
    
    Binary --> Server["pkg/cli/server/server.go<br/>Run()"]
    Binary --> Agent["pkg/cli/agent/agent.go<br/>Run()"]
    Binary --> Kubectl["kubectl<br/>CLI utility"]
    Binary --> Crictl["crictl<br/>Runtime CLI"]
    Binary --> EtcdSnapshot["etcd-snapshot<br/>Backup subcommand"]
    
    Server --> ControlPlane["pkg/daemons/control/server.go<br/>Server()"]
    Server --> DataStore["go.etcd.io/etcd<br/>or Kine Datastore"]
    Server --> EmbeddedAgent["Embedded Agent<br/>(optional)"]
    
    Agent --> Kubelet["k8s.io/kubelet<br/>Kubelet"]
    Agent --> KubeProxy["k8s.io/kube-proxy<br/>KubeProxy"]
    Agent --> Containerd["github.com/containerd/containerd/v2<br/>Containerd"]
    Agent --> Tunnel["pkg/agent/tunnel<br/>Tunnel Client"]

    style Binary fill:none
    style Server fill:none
    style Agent fill:none
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for multicall binary dispatch.*

Sources: [go.mod:11-31](), [pkg/cli/server/server.go:51-57](), [pkg/daemons/control/server.go:69-106]()

### Embedded Components Philosophy

Unlike standard Kubernetes which requires separate installation of essential services, K3s embeds critical components directly into the distribution via module replacements and statically compiled runtimes:

| Component | Purpose | Standard K8s | K3s Approach |
|-----------|---------|--------------|--------------|
| **Container Runtime** | Run containers | Separate installation (containerd/CRI-O) | Embedded containerd (`github.com/k3s-io/containerd/v2`) |
| **CNI Plugin** | Pod networking | Manual installation (Calico/Flannel/etc) | Embedded Flannel (`github.com/flannel-io/flannel`) |
| **CoreDNS** | Cluster DNS | Addon | Embedded manifest |
| **Ingress Controller** | HTTP routing | Separate installation | Embedded Traefik |
| **Metrics Server** | Resource metrics | Addon | Embedded manifest |
| **Storage Provisioner** | Dynamic volumes | Cloud-specific/manual | Embedded local-path-provisioner |
| **Service Load Balancer** | LoadBalancer services | Cloud-specific | Embedded Klipper LB |

Sources: [go.mod:11-22](), [pkg/daemons/config/types.go:34-104]()

### Kubernetes Fork Strategy

K3s maintains strategic forks of core Kubernetes ecosystem components to optimize for size, performance, and specific use cases. These forks are declared via `replace` directives in `go.mod`.

```mermaid
graph LR
    subgraph "Upstream Projects"
        K8sUpstream["kubernetes/kubernetes<br/>v1.37.0"]
        ContainerdUpstream["containerd/containerd<br/>v2.3.4"]
        EtcdUpstream["etcd-io/etcd<br/>v3.7.1"]
    end
    
    subgraph "K3s Forks"
        K8sFork["github.com/k3s-io/kubernetes<br/>v1.37.0-k3s1"]
        ContainerdFork["github.com/k3s-io/containerd/v2<br/>v2.3.4-k3s1"]
        EtcdFork["go.etcd.io/etcd<br/>v3.7.1-k3s1"]
    end
    
    subgraph "K3s Binary Execution"
        K3sExec["github.com/k3s-io/k3s<br/>Multicall Binary"]
    end
    
    K8sUpstream -.sync.-> K8sFork
    ContainerdUpstream -.sync.-> ContainerdFork
    EtcdUpstream -.sync.-> EtcdFork
    
    K8sFork --> K3sExec
    ContainerdFork --> K3sExec
    EtcdFork --> K3sExec

    style K3sExec fill:none
```

Sources: [go.mod:11-76]()

## Key Differentiators from Standard Kubernetes

### 1. Installation Simplicity

K3s provides a single installation script (`install.sh`) that automates downloading the binary, configuring systemd or OpenRC services, and setting up necessary system states.

Sources: [install.sh:1-132]()

### 2. Resource Footprint

By running core control plane components inside a single process and embedding lightweight container runtimes and storage providers, K3s achieves a significantly smaller memory and binary footprint compared to upstream Kubernetes toolchains.

Sources: [README.md:13-52]()

### 3. Database Flexibility

K3s supports multiple datastore backends through `github.com/k3s-io/kine` or embedded etcd (`go.etcd.io/etcd/server/v3`):
- SQLite (default for single-server)
- Embedded etcd (HA clusters)
- External PostgreSQL, MySQL, MariaDB via Kine

Sources: [go.mod:26-31](), [pkg/cli/cmds/server.go:60-63](), [pkg/daemons/control/server.go:69-106]()

### 4. Simplified Network Architecture

K3s utilizes a built-in WebSocket tunnel system (`remotedialer`) managed via `pkg/agent/tunnel` and `pkg/daemons/control` to enable secure, bi-directional communication between the control plane and worker nodes without requiring direct public exposure of the kubelet API port.

Sources: [pkg/daemons/control/server.go:40-65](), [pkg/agent/run.go:157-159]()

### 5. Cloud Controller Manager Integration

K3s integrates a lightweight cloud controller manager (`pkg/cloudprovider`) for node lifecycle management and service load balancing (`ServiceLB`).

Sources: [pkg/daemons/control/server.go:99-103](), [pkg/agent/run.go:25]()

## Core Components Map

The following diagram maps high-level system components to their exact code entry points and execution flow structures in the codebase:

```mermaid
graph TB
    subgraph "Server Control Plane"
        ServerCLI["pkg/cli/server/server.go<br/>Run()"]
        ServerCore["pkg/server/server.go<br/>StartServer()"]
        ControlPlane["pkg/daemons/control/server.go<br/>Server()"]
        APIServer["k8s.io/kubernetes/pkg/controlplane<br/>apiServer()"]
        Scheduler["k8s.io/kubernetes/pkg/scheduler<br/>scheduler()"]
        ControllerMgr["k8s.io/kubernetes/pkg/controller<br/>controllerManager()"]
    end
    
    subgraph "Agent Runtime"
        AgentCLI["pkg/cli/agent/agent.go<br/>Run()"]
        AgentCore["pkg/agent/run.go<br/>run()"]
        AgentConfig["pkg/agent/config/config.go<br/>Get()"]
        Kubelet["k8s.io/kubernetes/pkg/kubelet"]
    end
    
    ServerCLI --> ServerCore
    ServerCore --> ControlPlane
    ControlPlane --> APIServer
    ControlPlane --> Scheduler
    ControlPlane --> ControllerMgr
    
    AgentCLI --> AgentCore
    AgentCore --> AgentConfig
    AgentCore --> Kubelet

    style ServerCLI fill:none
    style AgentCLI fill:none
```
*Diagram 2: Code Entity Space mapping for Server and Agent initialization flows.*

Sources: [pkg/cli/server/server.go:51-57](), [pkg/server/server.go:72-78](), [pkg/daemons/control/server.go:67-106](), [pkg/agent/run.go:55-115](), [pkg/agent/config/config.go:49-75]()

## Distribution and Packaging Model

K3s produces self-contained binaries, container images (`rancher/k3s`), and air-gapped image bundles packaged via build scripts and container definitions.

Sources: [Dockerfile.test:1-14](), [install.sh:102-105]()

## Version and Release Management

K3s versioning follows the upstream Kubernetes release tag appended with the K3s patch level (e.g., `v1.37.0-k3s1`). Version resolution and update channels are controlled via channel definitions and release metadata.

Sources: [go.mod:38-78](), [install.sh:94-100]()

## Configuration Philosophy

K3s emphasizes convention over configuration, providing robust defaults (such as default cluster CIDRs, service CIDRs, and data directories) while permitting overrides via CLI flags, environment variables (`K3S_*`), and YAML configuration files.

Sources: [install.sh:16-101](), [pkg/cli/cmds/server.go:121-189](), [pkg/daemons/config/types.go:169-200]()

## Summary

K3s provides a complete, conformant Kubernetes distribution optimized for lightweight execution through a single multicall binary architecture, embedded container runtimes (`containerd`), integrated storage and networking (`Flannel`, `local-path-provisioner`), and streamlined control-plane initialization routines.

Sources: [go.mod:1-78](), [pkg/cli/server/server.go:51-73](), [README.md:1-52]()

---

