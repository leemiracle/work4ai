<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes/minikube · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/minikube/cmd/start.go](cmd/minikube/cmd/start.go)
- [cmd/minikube/cmd/start_flags.go](cmd/minikube/cmd/start_flags.go)
- [deploy/addons/logviewer/logviewer-rbac.yaml](deploy/addons/logviewer/logviewer-rbac.yaml)
- [pkg/drivers/none/none.go](pkg/drivers/none/none.go)
- [pkg/minikube/bootstrapper/bootstrapper.go](pkg/minikube/bootstrapper/bootstrapper.go)
- [pkg/minikube/bootstrapper/certs.go](pkg/minikube/bootstrapper/certs.go)
- [pkg/minikube/bootstrapper/certs_test.go](pkg/minikube/bootstrapper/certs_test.go)
- [pkg/minikube/bootstrapper/kubeadm/kubeadm.go](pkg/minikube/bootstrapper/kubeadm/kubeadm.go)
- [pkg/minikube/cluster/cluster.go](pkg/minikube/cluster/cluster.go)
- [pkg/minikube/config/types.go](pkg/minikube/config/types.go)
- [pkg/minikube/constants/constants.go](pkg/minikube/constants/constants.go)
- [pkg/minikube/node/config.go](pkg/minikube/node/config.go)
- [pkg/minikube/node/start.go](pkg/minikube/node/start.go)
- [pkg/util/constants.go](pkg/util/constants.go)

</details>



## Purpose and Scope

This document provides a high-level overview of the minikube project, its architecture, and core components. minikube is a tool that implements a local Kubernetes cluster on macOS, Linux, and Windows, primarily designed for local Kubernetes application development.

For detailed information about specific subsystems:
- Cluster lifecycle and startup flow: see [Cluster Lifecycle Management](#2)
- Driver implementations: see [Driver Architecture](#3)
- Container runtime management: see [Container Runtime Management](#4)
- Addon system: see [Addon System](#5)
- Build and release processes: see [Build and Release System](#8)

---

## What is minikube

minikube creates a single-node or multi-node Kubernetes cluster inside a virtual machine (VM), container, or on bare metal. It supports the latest stable release of Kubernetes with standard features including LoadBalancer (via tunnel), NodePorts, Persistent Volumes, Ingress, and Dashboard. The project is part of Kubernetes SIG Cluster Lifecycle.

**Primary Goals:**
- Best tool for local Kubernetes application development
- Support all Kubernetes features that fit within local development constraints
- Cross-platform compatibility (macOS, Linux, Windows)

**Sources:** [README.md:1-86]()

---

## High-Level Architecture

minikube's architecture is organized into several distinct layers, each with specific responsibilities:

```mermaid
graph TB
    subgraph "User Layer"
        CLI["CLI Commands<br/>minikube start|stop|delete|addons|..."]
    end
    
    subgraph "Orchestration Layer"
        StartCmd["cmd/minikube/cmd/start.go<br/>runStart()<br/>provisionWithDriver()"]
        ConfigMgmt["pkg/minikube/config<br/>ClusterConfig<br/>LoadProfile/SaveProfile"]
        NodeMgmt["pkg/minikube/node<br/>Provision()<br/>Start()"]
    end
    
    subgraph "Driver Layer"
        DriverRegistry["pkg/minikube/registry<br/>DriverState<br/>driver.Suggest()"]
        KICDriver["pkg/drivers/kic<br/>Docker/Podman"]
        VMDrivers["VM Drivers<br/>KVM2/VirtualBox/Hyperkit"]
        NoneDriver["pkg/drivers/none<br/>Bare Metal"]
    end
    
    subgraph "Runtime Layer"
        CRuntimeMgr["pkg/minikube/cruntime<br/>Manager interface<br/>New()/Enable()"]
        Runtimes["Docker/containerd/CRI-O<br/>implementations"]
    end
    
    subgraph "Bootstrap Layer"
        Kubeadm["pkg/minikube/bootstrapper/kubeadm<br/>Bootstrapper.StartCluster()<br/>init()/restartPrimaryControlPlane()"]
        Certs["pkg/minikube/bootstrapper<br/>SetupCerts()<br/>generateSharedCACerts()"]
    end
    
    CLI --> StartCmd
    StartCmd --> ConfigMgmt
    StartCmd --> NodeMgmt
    NodeMgmt --> DriverRegistry
    DriverRegistry --> KICDriver
    DriverRegistry --> VMDrivers
    DriverRegistry --> NoneDriver
    NodeMgmt --> CRuntimeMgr
    CRuntimeMgr --> Runtimes
    NodeMgmt --> Kubeadm
    Kubeadm --> Certs
```

**Sources:** [cmd/minikube/cmd/start.go:1-2700](), [pkg/minikube/node/start.go:1-1000](), [pkg/minikube/cluster/cluster.go:1-75]()

---

## Core Components

### Command-Line Interface

The primary user interface is the `minikube` CLI, with the `start` command being the most critical. The CLI is implemented using the Cobra library and Viper for configuration management.

**Key Command Structure:**
- `startCmd` (cobra.Command) - Entry point at [cmd/minikube/cmd/start.go:118-123]()
- `runStart()` - Main execution function at [cmd/minikube/cmd/start.go:158-305]()
- Flag initialization in [cmd/minikube/cmd/start_flags.go:156-214]()

The command flow:
1. Parse and validate flags
2. Load or generate cluster configuration
3. Select and validate driver
4. Provision machine/container
5. Bootstrap Kubernetes
6. Configure networking and addons

**Sources:** [cmd/minikube/cmd/start.go:1-2700](), [cmd/minikube/cmd/start_flags.go:1-400]()

### Driver Abstraction System

minikube supports multiple virtualization and containerization platforms through a driver abstraction layer. The driver system is managed by the registry package:

```mermaid
graph LR
    UserInput["--driver flag or<br/>auto-detection"]
    SelectDriver["selectDriver()<br/>cmd/minikube/cmd/start.go:711-816"]
    DriverStatus["driver.Status()<br/>returns DriverState"]
    DriverSuggest["driver.Suggest()<br/>evaluates & ranks drivers"]
    
    KIC["KIC Driver<br/>pkg/drivers/kic"]
    KVM["KVM2 Driver<br/>pkg/drivers/kvm"]
    VBox["VirtualBox Driver"]
    None["None Driver<br/>pkg/drivers/none"]
    
    ProvisionNode["node.Provision()<br/>pkg/minikube/node/start.go:371-409"]
    StartMachine["startMachine()<br/>creates host via libmachine"]
    
    UserInput --> SelectDriver
    SelectDriver --> DriverStatus
    SelectDriver --> DriverSuggest
    DriverSuggest --> KIC
    DriverSuggest --> KVM
    DriverSuggest --> VBox
    DriverSuggest --> None
    DriverStatus --> ProvisionNode
    ProvisionNode --> StartMachine
```

**Driver Types:**
- **KIC (Kubernetes in Container):** Docker/Podman-based, most popular for development
- **VM Drivers:** KVM2, VirtualBox, Hyperkit, Hyper-V, VMware, QEMU
- **None Driver:** Runs directly on host (bare metal), no isolation

**Sources:** [cmd/minikube/cmd/start.go:711-816](), [pkg/drivers/none/none.go:1-237]()

### Container Runtime Management

minikube abstracts container runtime configuration through the `cruntime.Manager` interface. The system automatically configures the selected runtime (Docker, containerd, or CRI-O) before starting Kubernetes:

**Key Types:**
- `cruntime.Manager` interface - Defines common operations across runtimes
- `cruntime.Config` struct - Configuration for runtime initialization at [pkg/minikube/node/start.go:413-421]()
- Runtime implementations in `pkg/minikube/cruntime/`

**Configuration Flow:**
```mermaid
graph TB
    ConfigureRuntimes["configureRuntimes()<br/>pkg/minikube/node/start.go:412-483"]
    CRuntimeNew["cruntime.New()<br/>creates Manager instance"]
    Enable["cr.Enable()<br/>starts runtime & disables others"]
    WaitSocket["waitForCRISocket()<br/>ensures CRI socket exists"]
    WaitVersion["waitForCRIVersion()<br/>validates runtime is working"]
    
    ConfigureRuntimes --> CRuntimeNew
    CRuntimeNew --> Enable
    Enable --> WaitSocket
    WaitSocket --> WaitVersion
```

The `cgroupDriver()` function at [pkg/minikube/node/start.go:495-524]() determines the appropriate cgroup driver (cgroupfs vs systemd) based on the driver type and host OS configuration.

**Sources:** [pkg/minikube/node/start.go:412-524](), [cmd/minikube/cmd/start.go:348-363]()

### Kubernetes Bootstrapping

minikube uses kubeadm to bootstrap Kubernetes clusters. The bootstrapping system is defined by the `bootstrapper.Bootstrapper` interface at [pkg/minikube/bootstrapper/bootstrapper.go:38-53]():

```mermaid
graph TB
    BootstrapperInterface["Bootstrapper interface<br/>pkg/minikube/bootstrapper/bootstrapper.go"]
    KubeadmImpl["kubeadm.Bootstrapper<br/>pkg/minikube/bootstrapper/kubeadm/kubeadm.go"]
    
    StartCluster["StartCluster()<br/>Entry point"]
    InitPrimary["init()<br/>Primary control-plane init"]
    RestartCP["restartPrimaryControlPlane()<br/>Restart existing cluster"]
    JoinCluster["JoinCluster()<br/>Add worker/secondary CP"]
    
    SetupCerts["SetupCerts()<br/>Generate & distribute certificates"]
    ApplyCNI["applyCNI()<br/>Configure CNI plugin"]
    WaitForNode["WaitForNode()<br/>Health checks"]
    
    BootstrapperInterface -.implements.-> KubeadmImpl
    KubeadmImpl --> StartCluster
    StartCluster --> InitPrimary
    StartCluster --> RestartCP
    InitPrimary --> SetupCerts
    InitPrimary --> ApplyCNI
    InitPrimary --> WaitForNode
```

**Key Operations:**
- Certificate generation and distribution: [pkg/minikube/bootstrapper/certs.go:67-191]()
- kubeadm init execution: [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:174-300]()
- Control-plane restart logic: [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:597-753]()

**Sources:** [pkg/minikube/bootstrapper/bootstrapper.go:1-69](), [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:1-1800](), [pkg/minikube/bootstrapper/certs.go:1-600]()

### Configuration and State Management

minikube maintains cluster configuration through structured types and persistent storage:

**Core Configuration Types:**

| Type | Location | Purpose |
|------|----------|---------|
| `config.ClusterConfig` | [pkg/minikube/config/types.go:36-112]() | Complete cluster configuration including driver, resources, nodes |
| `config.KubernetesConfig` | [pkg/minikube/config/types.go:115-140]() | Kubernetes-specific settings (version, runtime, network) |
| `config.Node` | [pkg/minikube/config/types.go:143-151]() | Per-node configuration (IP, port, role) |
| `config.Profile` | [pkg/minikube/config/types.go:27-33]() | High-level profile representation |

**Configuration Persistence:**
- Profiles stored in `~/.minikube/profiles/<name>/config.json`
- Loaded via `config.Load()` and saved via `config.Write()`
- Certificate storage in `~/.minikube/` (shared CA) and `~/.minikube/profiles/<name>/` (profile-specific)

**Sources:** [pkg/minikube/config/types.go:1-184](), [cmd/minikube/cmd/start.go:195-208]()

---

## Cluster Creation Flow

The following diagram illustrates the high-level flow when creating a new cluster with `minikube start`:

```mermaid
sequenceDiagram
    participant User
    participant runStart as "runStart()<br/>start.go"
    participant selectDriver as "selectDriver()"
    participant provisionWithDriver as "provisionWithDriver()"
    participant nodeProvision as "node.Provision()"
    participant nodeStart as "node.Start()"
    participant configureRuntimes as "configureRuntimes()"
    participant bootstrapper as "Bootstrapper<br/>(kubeadm)"
    
    User->>runStart: minikube start
    runStart->>runStart: Parse flags & validate
    runStart->>runStart: Load/generate ClusterConfig
    runStart->>selectDriver: Select driver
    selectDriver-->>runStart: DriverState
    runStart->>provisionWithDriver: Provision with driver
    provisionWithDriver->>nodeProvision: Create machine/container
    nodeProvision-->>provisionWithDriver: Runner, Host
    provisionWithDriver->>nodeStart: Start node
    nodeStart->>configureRuntimes: Configure container runtime
    configureRuntimes-->>nodeStart: cruntime.Manager
    nodeStart->>bootstrapper: StartCluster()
    bootstrapper->>bootstrapper: SetupCerts()
    bootstrapper->>bootstrapper: init() or restartPrimaryControlPlane()
    bootstrapper->>bootstrapper: applyCNI()
    bootstrapper->>bootstrapper: WaitForNode()
    bootstrapper-->>nodeStart: Success
    nodeStart-->>User: Cluster ready
```

**Sources:** [cmd/minikube/cmd/start.go:158-305](), [cmd/minikube/cmd/start.go:307-408](), [pkg/minikube/node/start.go:96-258]()

---

## Key Features and Capabilities

### Multi-Cluster Support
minikube supports running multiple independent clusters via profiles. Each profile has its own configuration, stored in `~/.minikube/profiles/<profile-name>/`. The default profile is `"minikube"` defined in [pkg/minikube/constants/constants.go:49]().

### Multi-Node Clusters
Supports multi-node clusters including:
- **High Availability (HA):** Three control-plane nodes (flag `--ha`)
- **Custom node count:** Specified via `--nodes` flag
- Worker nodes and secondary control-plane nodes join via `JoinCluster()` method

### Driver Support Matrix

| Driver Type | Examples | Use Case |
|-------------|----------|----------|
| Container | Docker, Podman | Fast, lightweight, most popular |
| VM | KVM2, VirtualBox, Hyperkit, Hyper-V | Full isolation, production-like |
| Bare Metal | None | Direct host execution, CI/CD |

### Runtime Support
All three CRI-compliant runtimes:
- **Docker:** Default, includes cri-dockerd for Kubernetes 1.24+
- **containerd:** Lightweight, widely used in production
- **CRI-O:** Kubernetes-native runtime

### Kubernetes Version Flexibility
- Default version: `v1.34.3` at [pkg/minikube/constants/constants.go:37]()
- Newest supported: `v1.35.0-rc.1` at [pkg/minikube/constants/constants.go:40]()
- Oldest supported: `v1.28.0` at [pkg/minikube/constants/constants.go:43]()
- Custom version via `--kubernetes-version` flag
- No-Kubernetes mode: `--no-kubernetes` flag

**Sources:** [README.md:18-38](), [pkg/minikube/constants/constants.go:36-46](), [cmd/minikube/cmd/start_flags.go:54-214]()

---

## System Constants and Defaults

Key system defaults defined in [pkg/minikube/constants/constants.go]():

| Constant | Value | Description |
|----------|-------|-------------|
| `DefaultClusterName` | `"minikube"` | Default profile name |
| `APIServerPort` | `8443` | Default API server port |
| `DockerDaemonPort` | `2376` | Docker daemon port inside node |
| `DefaultServiceCIDR` | `"10.96.0.0/12"` | Service IP range |
| `ClusterDNSDomain` | `"cluster.local"` | Kubernetes DNS domain |
| `ControlPlaneAlias` | `"control-plane.minikube.internal"` | API server DNS alias |
| `DefaultCertExpiration` | `time.Hour * 24 * 365 * 3` | Certificate validity (3 years) |

**Container Runtime Defaults:**
- Default runtime: Auto-detected (empty string means auto)
- Supported: `"docker"`, `"containerd"`, `"crio"`
- Cgroup driver: `"systemd"` (default for modern systems)

**Sources:** [pkg/minikube/constants/constants.go:36-147]()

---

## Important Code Entry Points

For developers looking to understand or modify minikube:

```mermaid
graph TD
    Main["main()<br/>cmd/minikube/main.go"]
    RootCmd["rootCmd<br/>cmd/minikube/cmd/root.go"]
    
    StartCmd["startCmd.Run = runStart<br/>cmd/minikube/cmd/start.go:118-123"]
    RunStart["runStart()<br/>Line 158"]
    ProvisionWithDriver["provisionWithDriver()<br/>Line 307"]
    StartWithDriver["startWithDriver()<br/>Line 478"]
    
    NodeProvision["node.Provision()<br/>pkg/minikube/node/start.go:371"]
    NodeStart["node.Start()<br/>pkg/minikube/node/start.go:96"]
    
    BootstrapperStartCluster["Bootstrapper.StartCluster()<br/>pkg/minikube/bootstrapper/kubeadm/kubeadm.go:399"]
    KubeadmInit["kubeadm init<br/>Line 174-300"]
    
    Main --> RootCmd
    RootCmd --> StartCmd
    StartCmd --> RunStart
    RunStart --> ProvisionWithDriver
    RunStart --> StartWithDriver
    ProvisionWithDriver --> NodeProvision
    StartWithDriver --> NodeStart
    NodeStart --> BootstrapperStartCluster
    BootstrapperStartCluster --> KubeadmInit
```

**Primary Entry Points:**
1. **CLI Entry:** `runStart()` at [cmd/minikube/cmd/start.go:158-305]()
2. **Node Provisioning:** `node.Provision()` at [pkg/minikube/node/start.go:371-409]()
3. **Node Start:** `node.Start()` at [pkg/minikube/node/start.go:96-258]()
4. **Kubernetes Bootstrap:** `Bootstrapper.StartCluster()` at [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:399-449]()
5. **Driver Selection:** `selectDriver()` at [cmd/minikube/cmd/start.go:711-816]()

**Sources:** [cmd/minikube/cmd/start.go:1-2700](), [pkg/minikube/node/start.go:1-1000](), [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:1-1800]()

---

## Architecture Principles

minikube's architecture follows several key principles:

1. **Driver Abstraction:** Unified interface across different virtualization/container platforms
2. **Runtime Abstraction:** Consistent API for Docker, containerd, and CRI-O
3. **Kubeadm-based:** Leverages official Kubernetes bootstrapping tool
4. **Profile Isolation:** Each cluster is independent with its own configuration
5. **Extensibility:** Addon system for additional functionality
6. **Cross-platform:** Single codebase supporting Linux, macOS, and Windows

**Sources:** [README.md:1-86](), [cmd/minikube/cmd/start.go:1-2700]()

---

