# Page: Overview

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

# Page: Cluster Lifecycle Management

# Cluster Lifecycle Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/minikube/cmd/start.go](cmd/minikube/cmd/start.go)
- [cmd/minikube/cmd/start_flags.go](cmd/minikube/cmd/start_flags.go)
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



This document provides a technical overview of how minikube manages the lifecycle of Kubernetes clusters including creation, starting, stopping, and deletion. It covers the core architecture, key components, and workflows involved in cluster management operations. For detailed information about profile management, see [Profile Management](#2.2), and for driver-specific details, see [Driver Architecture](#3).

## Overview of Cluster Lifecycle

Minikube's cluster lifecycle management encompasses a set of operations to create, maintain, and remove local Kubernetes clusters while providing a consistent user experience across different virtualization platforms and environments.

```mermaid
flowchart TD
    subgraph "Lifecycle Commands"
        startCmd["start command"]
        stopCmd["stop command"]
        deleteCmd["delete command"]
        profileCmd["profile command"]
    end

    subgraph "Internal Core Process"
        startCmd --> validateConfig["Validate Configuration"]
        validateConfig --> selectDriver["Select & Validate Driver"]
        selectDriver --> provision["Provision Machine/Container"]
        provision --> bootstrap["Bootstrap Kubernetes"]
        
        stopCmd --> stopMachine["Stop Machine/Container"]
        stopCmd --> preserveState["Preserve Cluster State"]
        
        deleteCmd --> cleanup["Clean Up Resources"]
        deleteCmd --> removeConfig["Remove Configuration"]
        
        profileCmd --> switchContext["Switch Active Profile"]
    end

    subgraph "Configuration Persistence"
        configFiles[".minikube/profiles/{profile}/config.json"]
        validateConfig --> configFiles
        provision --> configFiles
        preserveState --> configFiles
        removeConfig --> configFiles
        switchContext --> configFiles
    end
```

Sources:
- [cmd/minikube/cmd/start.go:113-119](). Defines the start command
- [cmd/minikube/cmd/stop.go:52-57](). Defines the stop command
- [cmd/minikube/cmd/delete.go:64-70](). Defines the delete command
- [cmd/minikube/cmd/config/profile.go:33-98](). Defines the profile command

## Profile Architecture

Minikube uses profiles to support managing multiple clusters. Each profile represents a separate Kubernetes cluster with its own configuration, machine state, and Kubernetes context.

```mermaid
classDiagram
    class Profile {
        +Name string
        +Status string
        +Config *ClusterConfig
        +Active bool
        +ActiveKubeContext bool
    }
    
    class ClusterConfig {
        +Name string
        +Driver string
        +KubernetesConfig KubernetesConfig
        +Nodes []Node
        +Memory int
        +CPUs int
        +DiskSize int
        +ContainerRuntime string
        +... other fields
    }
    
    class Node {
        +Name string
        +IP string
        +Port int
        +KubernetesVersion string
        +ContainerRuntime string
        +ControlPlane bool
        +Worker bool
    }
    
    class KubernetesConfig {
        +KubernetesVersion string
        +ClusterName string
        +APIServerName string
        +ContainerRuntime string
        +NetworkPlugin string
        +ServiceCIDR string
        +ExtraOptions ExtraOptionSlice
    }
    
    Profile --> ClusterConfig : contains
    ClusterConfig --> KubernetesConfig : contains
    ClusterConfig --> "1..*" Node : contains
```

Sources:
- [pkg/minikube/config/types.go:27-33](). Profile struct definition
- [pkg/minikube/config/types.go:36-112](). ClusterConfig struct definition
- [pkg/minikube/config/types.go:114-140](). KubernetesConfig struct definition
- [pkg/minikube/config/types.go:142-151](). Node struct definition

## Cluster Start Process

Starting a cluster involves selecting a driver, provisioning resources, and bootstrapping Kubernetes. This is managed through a complex workflow with validation at each step.

```mermaid
sequenceDiagram
    participant User
    participant StartCmd as Start Command
    participant Driver as Driver System
    participant Provision as Provisioner
    participant Bootstrap as Bootstrapper
    participant Config as Config System
    
    User->>StartCmd: minikube start [flags]
    StartCmd->>Config: Load/Validate Config
    StartCmd->>Driver: Select Driver
    
    alt Using existing cluster
        StartCmd->>Driver: Validate Driver Matches
    else New cluster
        StartCmd->>Driver: Auto-detect or Use Specified
    end
    
    StartCmd->>Driver: Download/Update Driver
    
    alt --download-only flag
        StartCmd-->>User: Exit after download
    else Normal start
        StartCmd->>Provision: Provision("start")
        Provision->>Driver: Create/Start Machine
        
        Provision->>Bootstrap: StartCluster()
        Bootstrap->>Bootstrap: Configure Container Runtime
        Bootstrap->>Bootstrap: Configure kubeadm
        Bootstrap->>Bootstrap: Apply CNI
        Bootstrap->>Bootstrap: Start Control Plane
        
        alt Multi-node cluster
            loop For each additional node
                Provision->>Driver: Create Node
                Bootstrap->>Bootstrap: Generate Token
                Bootstrap->>Bootstrap: Join Cluster
            end
        end
        
        StartCmd->>Config: Save Final Configuration
        StartCmd->>User: Success Message
    end
```

The start operation follows these key steps:

1. **Configuration Validation**: Validates the profile, driver, and Kubernetes version.
2. **Driver Selection**: Either uses the specified driver or auto-detects an appropriate one.
3. **Machine Provisioning**: Creates or starts the VM/container for the cluster.
4. **Kubernetes Bootstrap**: Sets up container runtime and bootstraps Kubernetes using kubeadm.
5. **Addon Activation**: Enables specified addons once the cluster is running.

Sources:
- [cmd/minikube/cmd/start.go:154-293](). Main start command execution
- [cmd/minikube/cmd/start.go:295-396](). Provisioning with driver
- [cmd/minikube/cmd/start.go:456-509](). Starting with driver
- [pkg/minikube/node/start.go:95-257](). Node startup implementation

### Driver Selection Process

When starting a cluster, minikube must select an appropriate driver based on user preferences and system compatibility.

```mermaid
flowchart TD
    start["Driver Selection"]
    
    start --> existingCheck{"Is using existing\ncluster?"}
    existingCheck -->|Yes| useExisting["Use existing driver"]
    
    existingCheck -->|No| explicitCheck{"User specified\na driver?"}
    explicitCheck -->|Yes| validate["Validate specified driver"]
    
    explicitCheck -->|No| detect["Auto-detect available drivers"]
    detect --> priority["Prioritize by preference:\n1. Docker/Podman\n2. VM Drivers\n3. SSH/None"]
    
    priority --> compatible{"Is driver\ncompatible?"}
    compatible -->|Yes| selectDriver["Select driver"]
    compatible -->|No| tryNext["Try next driver"]
    
    validate --> driverValid{"Is driver valid?"}
    driverValid -->|Yes| selectDriver
    driverValid -->|No| error["Exit with error"]
    
    tryNext --> moreOptions{"More options?"}
    moreOptions -->|Yes| detect
    moreOptions -->|No| noDrivers["Exit: No suitable driver found"]
```

Sources:
- [cmd/minikube/cmd/start.go:685-789](). Driver selection function
- [cmd/minikube/cmd/start.go:897-966](). Driver validation function
- [cmd/minikube/cmd/start_flags.go:230-269](). Driver flag initialization

### Machine Provisioning

The provisioning phase creates or starts the virtual machine or container that will host the Kubernetes cluster.

```mermaid
flowchart TD
    provision["Provision()"]
    
    provision --> driver{"Driver Type?"}
    driver -->|KIC| downloadKICImage["Download KIC Base Image"]
    driver -->|VM| cacheImages["Cache K8s Images"]
    driver -->|None/SSH| skipCaching["Skip Image Caching"]
    
    downloadKICImage --> hostSetup["Configure Host Network"]
    cacheImages --> startMachine["Start Machine"]
    skipCaching --> setupSSH["Setup SSH Connection"]
    
    hostSetup --> startContainer["Start Container"]
    startMachine --> provisionMachine["Provision Machine"]
    setupSSH --> validateSSH["Validate SSH Connection"]
    
    startContainer --> returnRunner["Return Command Runner"]
    provisionMachine --> returnRunner
    validateSSH --> returnRunner
    
    returnRunner --> done["Return Runner, API, and Host"]
```

Sources:
- [pkg/minikube/node/start.go:370-408](). Provision function
- [cmd/minikube/cmd/start.go:295-396](). provisionWithDriver function

### Kubernetes Bootstrapping

Once the machine or container is provisioned, minikube bootstraps Kubernetes using kubeadm.

```mermaid
sequenceDiagram
    participant StartNode as Start Process
    participant Bootstrapper as Bootstrapper
    participant Kubeadm as Kubeadm
    participant ContainerRuntime as Container Runtime
    participant CNI as CNI Plugin
    
    StartNode->>Bootstrapper: StartCluster()
    Bootstrapper->>ContainerRuntime: Configure Runtime
    
    Bootstrapper->>Kubeadm: Generate kubeadm.yaml
    Bootstrapper->>Kubeadm: kubeadm init
    
    Kubeadm->>Kubeadm: Generate certificates
    Kubeadm->>Kubeadm: Create static pod manifests
    Kubeadm->>Kubeadm: Start control plane
    
    Bootstrapper->>CNI: Apply CNI configuration
    Bootstrapper->>Bootstrapper: Wait for API server
    Bootstrapper->>Bootstrapper: Wait for system pods
    
    Bootstrapper->>StartNode: Return kubeconfigg
```

Sources:
- [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:390-440](). StartCluster function
- [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:174-291](). init function
- [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:339-367](). applyCNI function

## Cluster Stop Process

Stopping a cluster preserves its configuration and state while shutting down the underlying machine or container.

```mermaid
flowchart TD
    User["User: minikube stop"] --> stopCmd["Stop Command"]
    stopCmd --> scheduledCheck{"Scheduled stop?"}
    
    scheduledCheck -->|Yes| schedule["Schedule stop via timer"]
    scheduledCheck -->|No| profiles["Get profiles to stop"]
    
    profiles --> single{"Single or all?"}
    single -->|All| getAllProfiles["Get all valid profiles"]
    single -->|Single| getCurrentProfile["Get current profile"]
    
    getAllProfiles --> forEachProfile["For each profile"]
    getCurrentProfile --> stopProfile["Stop profile"]
    
    forEachProfile --> stopProfile
    
    stopProfile --> loadAPI["Load libmachine API"]
    loadAPI --> forEachNode["For each node in profile"]
    
    forEachNode --> machineStop["Stop machine"]
    machineStop --> contextCheck{"Keep context?"}
    
    contextCheck -->|No| removeContext["Remove kubectl context"]
    contextCheck -->|Yes| skipContext["Skip context management"]
    
    removeContext --> done["Return stopped count"]
    skipContext --> done
```

The `stop` command performs these actions:

1. **Determine targets**: Either stop a single cluster or all profiles based on the `--all` flag.
2. **Stop machines**: Uses the appropriate driver to stop the VM or container for each node.
3. **Context management**: Optionally removes the kubectl context for the stopped cluster.
4. **State preservation**: Maintains all configuration files, keeping the cluster's state intact.

Sources:
- [cmd/minikube/cmd/stop.go:72-123](). Main stop command execution
- [cmd/minikube/cmd/stop.go:125-155](). Profile stopping function
- [cmd/minikube/cmd/stop.go:157-182](). Machine stopping function

## Cluster Deletion Process

Deleting a cluster removes all resources, configurations, and state associated with the cluster.

```mermaid
flowchart TD
    User["User: minikube delete"] --> deleteCmd["Delete Command"]
    
    deleteCmd --> purgeCheck{"Purge flag set?"}
    purgeCheck -->|Yes, Multiple Profiles| enforceAll["Require --all flag"]
    purgeCheck -->|No| profilesCheck{"Delete all?"}
    
    profilesCheck -->|Yes| listAllProfiles["List all profiles"]
    profilesCheck -->|No| currentProfile["Get current profile"]
    
    listAllProfiles --> deleteProfiles["Delete all profiles"]
    currentProfile --> deleteOneProfile["Delete single profile"]
    
    deleteOneProfile --> profileExists{"Profile exists?"}
    profileExists -->|Yes| deleteProfile["Delete profile"]
    profileExists -->|No| orphanedResources["Clean orphaned resources"]
    
    deleteProfile --> unpauseCluster["Unpause if needed"]
    unpauseCluster --> deleteHosts["Delete machine hosts"]
    deleteHosts --> clearDirs["Delete directories"]
    clearDirs --> removeConfig["Remove config"]
    removeConfig --> deleteContext["Delete kubectl context"]
    
    deleteProfiles --> forEachProfile["For each profile"]
    forEachProfile --> deleteProfile
    
    deleteContext --> allDone["Done"]
    orphanedResources --> allDone
    
    purgeCheck -->|Yes, Single Profile| minikubeDir["Purge .minikube directory"]
    enforceAll --> exit["Exit with usage error"]
    minikubeDir --> printImageCleanup["Print image cleanup commands"]
```

Deletion handles these key steps:

1. **Resource removal**: Stops and removes all VMs or containers.
2. **Configuration cleanup**: Deletes configuration files and directories.
3. **Context cleanup**: Removes the kubectl context for the deleted cluster.
4. **Complete purge**: With the `--purge` flag, removes the entire .minikube directory.

Sources:
- [cmd/minikube/cmd/delete.go:210-287](). Main delete command execution
- [cmd/minikube/cmd/delete.go:300-306](). DeleteProfiles function
- [cmd/minikube/cmd/delete.go:328-381](). deleteProfile function
- [cmd/minikube/cmd/delete.go:427-467](). deleteHosts and configuration deletion

## Configuration Management

Minikube's configuration system manages the state of clusters through profile-specific configuration files.

```mermaid
classDiagram
    class ConfigSystem {
        +Load(name) ClusterConfig
        +SaveProfile(name, cfg) error
        +DeleteProfile(name) error
        +ListProfiles() ([]*Profile, []*Profile, error)
    }
    
    class Profile {
        +Name string
        +Status string
        +Config *ClusterConfig
        +Active bool
        +ActiveKubeContext bool
        +IsValid() bool
    }
    
    class ClusterConfig {
        +Name string
        +Driver string
        +Nodes[] Node
        +KubernetesConfig KubernetesConfig
    }
    
    class ProfileLocation {
        +Path: $MINIKUBE_HOME/profiles/{profile}/config.json
    }
    
    ConfigSystem --> Profile : manages
    Profile --> ClusterConfig : contains
    Profile --> ProfileLocation : stored in
```

Configuration files are stored in `$MINIKUBE_HOME/profiles/{profile}/config.json` and contain all the necessary information to recreate the cluster state, including:

- Driver configuration
- Kubernetes version and settings
- Node definitions and specifications
- Addon configurations

Sources:
- [pkg/minikube/config/profile.go:137-172](). SaveProfile function
- [pkg/minikube/config/profile.go:174-181](). DeleteProfile function
- [pkg/minikube/config/profile.go:188-233](). ListProfiles function
- [pkg/minikube/config/profile.go:289-296](). LoadProfile function

## Handling Multi-Node Clusters

Minikube supports multi-node clusters, including high-availability setups with multiple control-plane nodes.

```mermaid
flowchart TD
    start["Start Cluster"] --> firstNode["Start Primary Control Plane"]
    firstNode --> ha{"HA Cluster?"}
    
    ha -->|Yes| addCP["Add Secondary Control Planes"]
    ha -->|No| workers{"Additional Workers?"}
    
    addCP --> addWorkers["Add Worker Nodes"]
    workers -->|Yes| addWorkers
    workers -->|No| done["Cluster Running"]
    
    addWorkers --> done
    
    subgraph "Node Addition Process"
        createNode["Create Node VM/Container"]
        joinToken["Generate Join Token"]
        joinNode["Run kubeadm join"]
        labelNode["Label and Untaint Node"]
    end
    
    addCP --> createNode
    addWorkers --> createNode
    createNode --> joinToken
    joinToken --> joinNode
    joinNode --> labelNode
```

When creating a multi-node cluster:

1. The primary control-plane node is started first
2. For HA clusters, additional control-plane nodes are added
3. Worker nodes are added as requested
4. Each additional node joins the cluster using a token from the primary control-plane

Sources:
- [cmd/minikube/cmd/start.go:467-504](). Multi-node startup logic
- [pkg/minikube/node/start.go:313-366](). Node joining function
- [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:754-779](). JoinCluster function

## Integration with kubectl

Minikube manages the kubectl configuration to enable seamless interaction with the created clusters.

```mermaid
flowchart LR
    subgraph "Minikube Operations"
        start["Cluster Start"]
        stop["Cluster Stop"]
        delete["Cluster Delete"]
        profile["Profile Switch"]
    end
    
    subgraph "Kubeconfig Management"
        kubeconfigUpdate["Update Kubeconfig"]
        contextSwitch["Set Current Context"]
        contextDelete["Delete Context"]
    end
    
    start --> kubeconfigUpdate
    kubeconfigUpdate --> contextSwitch
    
    stop --> contextCheck{"keepContext?"}
    contextCheck -->|No| contextDelete
    contextCheck -->|Yes| keepContext["Leave Context"]
    
    delete --> contextDelete
    
    profile --> profileCheck{"keepContext?"}
    profileCheck -->|No| contextSwitch
    profileCheck -->|Yes| suggestCtx["Suggest Context Command"]
```

The integration includes:

- Creating and updating kubeconfig entries when starting clusters
- Switching the current context when changing profiles
- Optionally preserving contexts when stopping clusters
- Removing contexts when deleting clusters

Sources:
- [pkg/minikube/node/start.go:277-303](). startPrimaryControlPlane with kubeconfig updates
- [cmd/minikube/cmd/stop.go:148-152](). Context handling during stop
- [cmd/minikube/cmd/delete.go:458-466](). Context deletion during cluster deletion
- [cmd/minikube/cmd/config/profile.go:86-97](). Context switching during profile changes

## Conclusion

Minikube's cluster lifecycle management provides a comprehensive system for creating, managing, and removing local Kubernetes clusters. Understanding these internals can help with troubleshooting issues and extending minikube's functionality.

The system is designed to be driver-agnostic, supporting various virtualization technologies while providing a consistent user experience. Configuration management ensures that cluster state is preserved appropriately during the entire lifecycle.

---

# Page: Cluster Startup Process

# Cluster Startup Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/minikube/cmd/start.go](cmd/minikube/cmd/start.go)
- [cmd/minikube/cmd/start_flags.go](cmd/minikube/cmd/start_flags.go)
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



This document provides a detailed technical walkthrough of the `minikube start` command execution flow, including driver selection, machine provisioning, container runtime configuration, and Kubernetes bootstrapping.

## 1. Overview of Cluster Startup

The cluster startup process is orchestrated by the `runStart()` function in [cmd/minikube/cmd/start.go:158-305](). This function coordinates multiple subsystems to transform user input into a running Kubernetes cluster.

**High-Level Control Flow: runStart() to Running Cluster**

```mermaid
flowchart TD
    runStart["runStart()\ncmd/start.go:158"] --> displayVersion["displayVersion()\nshow minikube version"]
    displayVersion --> validateProfile["validateProfileName()\ncheck profile name validity"]
    validateProfile --> loadConfig["config.Load()\nload existing cluster config"]
    loadConfig --> selectDriver["selectDriver()\ncmd/start.go:711-816"]
    selectDriver --> provisionWithDriver["provisionWithDriver()\ncmd/start.go:307-408"]
    provisionWithDriver --> nodeProvision["node.Provision()\nnode/start.go:371-409"]
    nodeProvision --> nodeStart["node.Start()\nnode/start.go:96-258"]
    nodeStart --> configureRuntimes["configureRuntimes()\nnode/start.go:412-483"]
    configureRuntimes --> startPrimaryControlPlane["startPrimaryControlPlane()\nnode/start.go:278-313"]
    startPrimaryControlPlane --> kubeadmInit["kubeadm.init()\nkubeadm.go:175-300"]
    kubeadmInit --> applyCNI["applyCNI()\nkubeadm.go:348-376"]
    applyCNI --> waitForNode["WaitForNode()\nkubeadm.go:504-594"]
    waitForNode --> enableAddons["addons.Enable()\nenable configured addons"]
    enableAddons --> updateKubeconfig["kubeconfig.Update()\nwrite kubeconfig"]
    updateKubeconfig --> showKubectlInfo["showKubectlInfo()\ndisplay connection info"]
```

Sources:
- [cmd/minikube/cmd/start.go:158-305]()
- [pkg/minikube/node/start.go:96-258]()
- [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:175-300]()

## 2. Command Initialization and Flag Processing

### 2.1 Flag Registration and Binding

Flags are registered during package initialization via `init()` in [cmd/minikube/cmd/start.go:107-115](). The function calls `initMinikubeFlags()`, `initKubernetesFlags()`, and `initDriverFlags()` to register all available flags, then binds them to viper for configuration management.

Key flag categories:

| Category | Key Flags | Definition Location |
|----------|-----------|---------------------|
| Minikube | `--cpus`, `--memory`, `--disk-size`, `--nodes` | [cmd/minikube/cmd/start_flags.go:156-213]() |
| Kubernetes | `--kubernetes-version`, `--extra-config`, `--feature-gates` | [cmd/minikube/cmd/start_flags.go:217-231]() |
| Driver | `--driver`, `--container-runtime`, `--network` | [cmd/minikube/cmd/start_flags.go:234-277]() |
| Networking | `--cni`, `--dns-domain`, `--service-cluster-ip-range` | [cmd/minikube/cmd/start_flags.go:188-191]() |

### 2.2 runStart() Entry Point Flow

**Validation and Initialization Sequence**

```mermaid
flowchart TD
    runStart["runStart(cmd, args)\ncmd/start.go:158"] --> parseOptions["flags.CommandOptions()\nparse all command flags"]
    parseOptions --> initTrace["pkgtrace.Initialize()\nsetup tracing if enabled"]
    initTrace --> displayVersion["displayVersion()\nout.Step() version info"]
    displayVersion --> cleanupPreloads["download.CleanUpOlderPreloads()\nclean old preload tarballs"]
    cleanupPreloads --> checkForce["viper.GetBool(force)\ncheck --force flag"]
    checkForce --> validateProfileName["validateProfileName()\ncheck alphanumeric + dashes"]
    validateProfileName --> loadExisting["config.Load(ClusterFlagValue())\nload existing cluster config"]
    loadExisting --> decision{"existing != nil?"}
    decision -- "Yes" --> upgradeExisting["upgradeExistingConfig()\nupdate config with new flags"]
    decision -- "No" --> validateNew["validateProfileName()\nensure unique profile name"]
    upgradeExisting --> validateDriver
    validateNew --> validateDriver["validateSpecifiedDriver()\ncheck driver compatibility"]
    validateDriver --> validateK8s["validateKubernetesVersion()\nverify k8s version valid"]
    validateK8s --> validateRuntime["validateContainerRuntime()\ncheck runtime compatibility"]
    validateRuntime --> selectDriver["selectDriver(existing, options)\nreturns DriverState"]
```

Sources:
- [cmd/minikube/cmd/start.go:158-305]()
- [cmd/minikube/cmd/start.go:191-208]()
- [cmd/minikube/cmd/start_flags.go:156-213]()

## 3. Driver Selection and Validation

### 3.1 selectDriver() Logic

The `selectDriver()` function at [cmd/minikube/cmd/start.go:711-816]() implements a three-tier selection strategy that returns `(pick registry.DriverState, alts []registry.DriverState, specified bool)`:

**Driver Selection Decision Tree**

```mermaid
flowchart TD
    selectDriver["selectDriver(existing, options)\ncmd/start.go:711"] --> setLibvirtURI["driver.SetLibvirtURI()\nset KVM URI if needed"]
    setLibvirtURI --> checkExisting{"existing != nil?"}
    checkExisting -- "Yes" --> useExisting["hostDriver(existing, options)\nget driver from config"]
    useExisting --> getStatus["driver.Status(old)\nget DriverState"]
    getStatus --> returnExisting["return ds, nil, true\nuse existing driver"]
    
    checkExisting -- "No" --> checkFlag{"viper.GetString('driver')?"}
    checkFlag -- "Set" --> checkDeprecated{"vm-driver also set?"}
    checkDeprecated -- "Yes" --> warnDeprecated["out.WarningT()\nwarn about deprecated flag"]
    checkDeprecated -- "No" --> useSpecified
    warnDeprecated --> useSpecified["driver.Status(d)\nget DriverState for specified"]
    useSpecified --> validateSpecified{"ds.Name == ''?"}
    validateSpecified -- "Yes" --> exitUnsupported["exit.Message()\ndriver not supported on OS/arch"]
    validateSpecified -- "No" --> returnSpecified["return ds, nil, true\nuse specified driver"]
    
    checkFlag -- "Not Set" --> autoSelect["driver.Choices(vm, options)\nget available drivers"]
    autoSelect --> suggest["driver.Suggest(choices)\npick, alts, rejects"]
    suggest --> checkPick{"pick.Name == ''?"}
    checkPick -- "Yes" --> displayRejects["display rejection reasons\nfor installed and available drivers"]
    displayRejects --> exitNoDriver["exit.Message()\nno usable driver found"]
    checkPick -- "No" --> returnPick["return pick, alts, false\nauto-selected driver + alternatives"]
```

**Driver Priority and Selection Criteria**

| Priority | Criteria | Example Drivers |
|----------|----------|-----------------|
| 1 | Existing cluster driver | Previous `--driver` choice |
| 2 | User-specified via `--driver` flag | `docker`, `kvm2`, `virtualbox` |
| 3 | Auto-detected based on `driver.Suggest()` | Best available for host OS |

Sources:
- [cmd/minikube/cmd/start.go:711-816]()
- [pkg/minikube/driver/driver.go]() (referenced via `driver.Status()`, `driver.Choices()`)

### 3.2 Driver Validation: validateDriver()

After selection, `validateDriver()` at [cmd/minikube/cmd/start.go:924-993]() performs health checks:

```mermaid
flowchart TD
    validateDriver["validateDriver(ds, existing)\ncmd/start.go:924"] --> checkSupported["driver.Supported(driverName)\ncheck OS/arch support"]
    checkSupported --> supportedCheck{"supported?"}
    supportedCheck -- "No" --> exitUnsupported["exit.Message(DrvUnsupportedOS)"]
    supportedCheck -- "Yes" --> checkDownloadOnly{"downloadOnly?"}
    checkDownloadOnly -- "Yes" --> returnEarly["return\nskip health checks"]
    checkDownloadOnly -- "No" --> checkState["check ds.State fields:\nInstalled, Running, Healthy"]
    checkState --> checkImprovement{"st.NeedsImprovement?"}
    checkImprovement -- "Yes" --> showImprovement["out.Styled(Improvement)\nshow optimization suggestion"]
    checkImprovement -- "No" --> checkObsolete
    showImprovement --> checkObsolete{"ds.Priority == Obsolete?"}
    checkObsolete -- "Yes" --> exitObsolete["exit.Message(PROVIDER_OBSOLETE)"]
    checkObsolete -- "No" --> checkError{"st.Error != nil?"}
    checkError -- "No" --> returnOK["return nil\ndriver validated"]
    checkError -- "Yes" --> checkInstalled{"st.Installed?"}
    checkInstalled -- "No" --> exitNotFound["exit.Message(PROVIDER_NOT_FOUND)"]
    checkInstalled -- "Yes" --> checkRunning{"st.Running?"}
    checkRunning -- "No" --> exitNotRunning["exit.Message(PROVIDER_NOT_RUNNING)"]
    checkRunning -- "Yes" --> exitError["exit.Message(PROVIDER_ERROR)"]
```

Sources:
- [cmd/minikube/cmd/start.go:924-993]()
- [pkg/minikube/registry/drvs]() (referenced via `registry.DriverState`)

### 3.3 provisionWithDriver() Orchestration

The `provisionWithDriver()` function at [cmd/minikube/cmd/start.go:307-408]() coordinates driver initialization:

1. **Validate and Configure**: Calls `validateDriver()`, `autoSetDriverOptions()`, and driver-specific validation
2. **Get Kubernetes Version**: Resolves version via `getKubernetesVersion(existing)`
3. **Update Driver**: Downloads/updates driver binaries via `updateDriver(driverName)`
4. **Generate Config**: Creates `ClusterConfig` and `Node` via `generateClusterConfig()`
5. **Provision**: Calls `node.Provision()` to create the machine/container
6. **Return Starter**: Returns populated `node.Starter` struct for subsequent bootstrapping

Sources:
- [cmd/minikube/cmd/start.go:307-408]()
- [cmd/minikube/cmd/start.go:537-547]() (updateDriver implementation)

## 4. Node Provisioning

### 4.1 node.Provision() Function Flow

The `Provision()` function at [pkg/minikube/node/start.go:371-409]() creates or starts the machine/container:

**Machine Provisioning Sequence**

```mermaid
flowchart TD
    Provision["node.Provision(cc, n, delOnFail, options)\nnode/start.go:371"] --> setStep["register.Reg.SetStep(StartingNode)\nupdate progress"]
    setStep --> outputStep["out.Step(ThumbsUp)\nshow starting message"]
    outputStep --> checkKIC{"driver.IsKIC(cc.Driver)?"}
    checkKIC -- "Yes" --> beginKICDownload["beginDownloadKicBaseImage(&kicGroup)\nstart base image download"]
    checkKIC -- "No" --> checkBareMetal{"driver.BareMetal()?"}
    beginKICDownload --> checkBareMetal
    checkBareMetal -- "No" --> beginCache["beginCacheKubernetesImages(&cacheGroup)\nstart k8s image caching"]
    checkBareMetal -- "Yes" --> saveProfile
    beginCache --> saveProfile["config.SaveProfile()\nsave config before provisioning"]
    saveProfile --> handleDownloadOnly["handleDownloadOnly()\nif --download-only, wait and exit"]
    handleDownloadOnly --> waitKIC{"driver.IsKIC()?"}
    waitKIC -- "Yes" --> waitKICDownload["waitDownloadKicBaseImage(&kicGroup)\nwait for base image"]
    waitKIC -- "No" --> startMachine
    waitKICDownload --> startMachine["startMachine(cc, n, delOnFail, options)\nnode/start.go:411"]
    startMachine --> returnValues["return:\n  - command.Runner\n  - bool preExists\n  - libmachine.API\n  - *host.Host\n  - error"]
```

### 4.2 startMachine() Implementation

The `startMachine()` function (called by `Provision()`) manages the machine lifecycle:

**Machine Lifecycle Management**

```mermaid
flowchart TD
    startMachine["startMachine(cc, n, delOnFail, options)"] --> getAPI["machine.NewAPIClient(options)\nget libmachine API"]
    getAPI --> machineName["config.MachineName(cc, n)\ngenerate machine name"]
    machineName --> checkExists["api.Exists(machineName)\ncheck if machine exists"]
    checkExists --> existsDecision{"exists?"}
    existsDecision -- "No" --> createHost["machine.CreateHost(api, cc, n)\ncreate new machine"]
    existsDecision -- "Yes" --> loadHost["api.Load(machineName)\nload existing host"]
    loadHost --> checkCompatible["machine.FixHost(api, cc, n)\nfix/update host config"]
    checkCompatible --> fixedHost
    createHost --> fixedHost["host *libmachine.host\nmachine is ready"]
    fixedHost --> getRunner["machine.CommandRunner(host)\nget command.Runner"]
    getRunner --> getIP["host.Driver.GetIP()\nget machine IP"]
    getIP --> updateNode["n.IP = ip\nupdate node config"]
    updateNode --> saveUpdated["config.SaveNode(cc, n)\nsave node with IP"]
    saveUpdated --> provision["machine.Provision(cc, n, host)\nrun provisioner script"]
    provision --> returnMachine["return runner, preExists, api, host, nil"]
```

Sources:
- [pkg/minikube/node/start.go:371-409]()
- [pkg/minikube/machine/machine.go]() (referenced for machine operations)

### 4.3 ClusterConfig and Node Structures

The configuration is represented by two key structs:

**ClusterConfig Fields (Subset)**

| Field | Type | Purpose |
|-------|------|---------|
| `Name` | `string` | Cluster/profile name |
| `Driver` | `string` | Driver name (docker, kvm2, etc.) |
| `KubernetesConfig` | `KubernetesConfig` | K8s-specific settings |
| `Nodes` | `[]Node` | List of cluster nodes |
| `Memory`, `CPUs`, `DiskSize` | `int` | Resource allocation |
| `APIServerPort` | `int` | API server port (default 8443) |

**Node Fields**

| Field | Type | Purpose |
|-------|------|---------|
| `Name` | `string` | Node name (e.g., "minikube", "minikube-m02") |
| `IP` | `string` | Node IP address (assigned during provisioning) |
| `Port` | `int` | API server port for this node |
| `KubernetesVersion` | `string` | K8s version for this node |
| `ControlPlane` | `bool` | Whether this is a control plane node |
| `Worker` | `bool` | Whether this is a worker node |

Sources:
- [pkg/minikube/config/types.go:36-112]()
- [pkg/minikube/config/types.go:143-151]()

## 5. Container Runtime Configuration

### 5.1 configureRuntimes() Function

After provisioning, `node.Start()` calls `configureRuntimes()` at [pkg/minikube/node/start.go:412-483]() to set up the container runtime:

**Runtime Configuration Workflow**

```mermaid
flowchart TD
    configureRuntimes["configureRuntimes(runner, cc, kv)\nnode/start.go:412"] --> createConfig["co = cruntime.Config{\n  Type: cc.ContainerRuntime,\n  Socket: cc.CRISocket,\n  Runner: runner,\n  ...}"]
    createConfig --> newRuntime["cr = cruntime.New(co)\ninstantiate runtime manager"]
    newRuntime --> provokePodman{"co.Type == CRIO?"}
    provokePodman -- "Yes" --> runPodman["runner.RunCmd('podman version')\ntrigger 87-podman.conflist creation"]
    provokePodman -- "No" --> configureLoopback
    runPodman --> configureLoopback["cni.ConfigureLoopbackCNI(runner)\nensure loopback CNI configured"]
    configureLoopback --> configureDefaults["cni.ConfigureDefaultBridgeCNIs(runner)\ndisable conflicting CNIs"]
    configureDefaults --> checkDocker{"co.Type == Docker?"}
    checkDocker -- "Yes" --> ensureContainerd["configure containerd.New()\nsetup containerd for Docker"]
    ensureContainerd --> containerdEnable["containerd.Enable(false, cgroupDriver, inUserNS)\nenable containerd without disabling others"]
    checkDocker -- "No" --> enableRuntime
    containerdEnable --> enableRuntime["cr.Enable(disableOthers, cgroupDriver, inUserNS)\nenable primary runtime"]
    enableRuntime --> waitSocket["waitForCRISocket(runner, socketPath, 60, 1)\nwait for socket to exist"]
    waitSocket --> waitVersion["waitForCRIVersion(runner, socketPath, 60, 10)\nverify crictl version works"]
    waitVersion --> returnRuntime["return cr\ncruntime.Manager interface"]
```

### 5.2 Runtime Manager Interface

The `cruntime.Manager` interface provides a unified API across Docker, containerd, and CRI-O:

| Method | Purpose |
|--------|---------|
| `Enable(disableOthers, cgroupDriver, inUserNamespace bool)` | Start and configure the runtime |
| `Disable()` | Stop the runtime service |
| `SocketPath()` | Return CRI socket path |
| `Version()` | Get runtime version string |
| `ListContainers(opts)` | List running containers |
| `PullImages(images []string)` | Pre-pull container images |

### 5.3 Cgroup Driver Selection

The `cgroupDriver()` function at [pkg/minikube/node/start.go:495-524]() determines the cgroup driver:

**Cgroup Driver Decision Logic**

```mermaid
flowchart TD
    cgroupDriver["cgroupDriver(cc)\nnode/start.go:495"] --> checkForceFlag{"viper.GetBool('force-systemd')?"}
    checkForceFlag -- "Yes" --> returnSystemd1["return 'systemd'\nforced via --force-systemd"]
    checkForceFlag -- "No" --> checkEnv{"MINIKUBE_FORCE_SYSTEMD env?"}
    checkEnv -- "Yes" --> returnSystemd2["return 'systemd'\nforced via env"]
    checkEnv -- "No" --> checkVM{"driver.IsVM(cc.Driver)?"}
    checkVM -- "Yes" --> returnCgroupfs1["return 'cgroupfs'\nVM drivers use cgroupfs ISO"]
    checkVM -- "No" --> checkSSH{"driver.IsSSH(cc.Driver)?"}
    checkSSH -- "Yes" --> returnCgroupfs2["return 'cgroupfs'\nremote assumed cgroupfs"]
    checkSSH -- "No" --> detectHost["detect.CgroupDriver()\ndetect from host OS"]
    detectHost --> returnDetected["return detected driver\nsystemd or cgroupfs"]
```

Sources:
- [pkg/minikube/node/start.go:412-483]()
- [pkg/minikube/node/start.go:495-524]()
- [pkg/minikube/cruntime/cruntime.go]() (interface definition)

## 6. Kubernetes Bootstrapping

### 6.1 node.Start() Control Flow

The `Start()` function at [pkg/minikube/node/start.go:96-258]() orchestrates Kubernetes bootstrapping:

**Start() Function Execution Path**

```mermaid
flowchart TD
    Start["node.Start(starter, options)\nnode/start.go:96"] --> handleNoK8s["handleNoKubernetes(starter)\ncheck if --no-kubernetes"]
    handleNoK8s --> k8sDecision{"stopk8s?"}
    k8sDecision -- "Yes" --> stopK8s["kubeadm.StopKubernetes()\nstop K8s if running"]
    stopK8s --> returnNoK8s["return nil, nil\nexit without K8s"]
    k8sDecision -- "No" --> waitCache["waitCacheRequiredImages(&cacheGroup)\nwait for preload download"]
    waitCache --> parseVersion["util.ParseKubernetesVersion()\nparse semver"]
    parseVersion --> configureRuntime["cr = configureRuntimes(runner, cfg, sv)\nconfigure container runtime"]
    configureRuntime --> showVersion["showVersionInfo(k8sVersion, cr)\nout.Step() with version"]
    showVersion --> addHostAlias["machine.AddHostAlias(runner, HostAlias, hostIP)\nadd host.minikube.internal"]
    addHostAlias --> checkPrimary{"IsPrimaryControlPlane?"}
    checkPrimary -- "Yes" --> startPrimary["startPrimaryControlPlane(starter, cr, options)\nnode/start.go:278"]
    checkPrimary -- "No" --> setupCerts["bs.SetupCerts(cfg, node, cpr)\ncopy certs from primary CP"]
    setupCerts --> updateNode["bs.UpdateNode(cfg, node, cr)\nupdate node config"]
    updateNode --> joinCluster["joinCluster(starter, pcpBs, bs, options)\nnode/start.go:316"]
    startPrimary --> configureMounts["configureMounts(&wg, cfg)\nsetup filesystem mounts"]
    joinCluster --> configureMounts
    configureMounts --> cacheImages["CacheAndLoadImagesInConfig()\nload cached images"]
    cacheImages --> enableAddons["addons.Enable(&wg, cfg, list, ...)\nenable selected addons"]
    enableAddons --> waitNode["bs.WaitForNode(cfg, node, timeout)\nwait for node ready"]
    waitNode --> updateConfig["addons.UpdateConfigToEnable()\nwrite enabled addons to config"]
    updateConfig --> writeConfig["config.Write(profileName, cfg)\nsave final config"]
    writeConfig --> returnSettings["return kubeconfig.Settings, nil"]
```

### 6.2 startPrimaryControlPlane() Implementation

For primary control plane nodes, `startPrimaryControlPlane()` at [pkg/minikube/node/start.go:278-313]() sets up the initial cluster:

**Primary Control Plane Initialization**

```mermaid
flowchart TD
    startPCP["startPrimaryControlPlane(starter, cr, options)\nnode/start.go:278"] --> checkHA{"config.IsHA(cfg)?"}
    checkHA -- "Yes" --> inspectNet["network.Inspect(node.IP)\nget network info"]
    inspectNet --> setVIP["cfg.APIServerHAVIP = n.ClientMax\nset HA VIP address"]
    checkHA -- "No" --> setupKC
    setVIP --> setupKC["kcs = setupKubeconfig(host, cfg, node, name)\ngenerate kubeconfig settings"]
    setupKC --> setupKubeadm["bs = setupKubeadm(api, cfg, node, runner)\nget kubeadm bootstrapper"]
    setupKubeadm --> startCluster["bs.StartCluster(cfg, options)\nkubeadm.go:399"]
    startCluster --> clusterCheck{"err != nil?"}
    clusterCheck -- "Yes" --> logProblems["out.LogEntries(err, logs.FindProblems())\nshow diagnostics"]
    clusterCheck -- "No" --> updateKC["kubeconfig.Update(kcs)\nwrite kubeconfig file"]
    logProblems --> returnErr["return nil, bs, err"]
    updateKC --> returnSuccess["return kcs, bs, nil"]
```

### 6.3 Kubeadm Bootstrapper: StartCluster()

The `StartCluster()` method at [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:399-449]() manages cluster lifecycle:

**Kubeadm StartCluster Logic**

```mermaid
flowchart TD
    StartCluster["StartCluster(cfg, options)\nkubeadm.go:399"] --> unpause["unpause(cfg)\nunpause any paused containers"]
    unpause --> checkConfig["bsutil.ExistingConfig(c)\ncheck for kubeadm.yaml"]
    checkConfig --> configExists{"config exists?"}
    configExists -- "Yes" --> tunnelAPI["tunnelToAPIServer(cfg, options)\nsetup SSH tunnel for QEMU"]
    tunnelAPI --> attemptRestart["restartPrimaryControlPlane(cfg)\nkubeadm.go:597"]
    attemptRestart --> restartCheck{"restart err?"}
    restartCheck -- "No" --> returnOK["return nil\ncluster restarted"]
    restartCheck -- "Yes" --> deleteCluster["DeleteCluster(cfg.KubernetesConfig)\nclean up failed state"]
    configExists -- "No" --> copyConfig["c.RunCmd('sudo cp kubeadm.yaml.new kubeadm.yaml')\ncopy new config"]
    deleteCluster --> copyConfig
    copyConfig --> initCluster["init(cfg, options)\nkubeadm.go:175"]
    initCluster --> initCheck{"init err?"}
    initCheck -- "No" --> returnInitOK["return nil\ncluster initialized"]
    initCheck -- "Yes, not FailFast" --> retryInit["DeleteCluster() + init()\nretry once"]
    initCheck -- "Yes, FailFast" --> returnInitErr["return err\nfail fast error"]
    retryInit --> returnRetryResult["return retry result"]
```

### 6.4 Kubeadm init() Process

The `init()` function at [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:175-300]() executes `kubeadm init`:

**kubeadm init Execution**

```mermaid
flowchart TD
    init["init(cfg, options)\nkubeadm.go:175"] --> parseVersion["util.ParseKubernetesVersion()\nget k8s semver"]
    parseVersion --> createFlags["bsutil.CreateFlagsFromExtraArgs()\nbuild extra flags"]
    createFlags --> newRuntime["cruntime.New()\nget runtime manager"]
    newRuntime --> buildIgnore["build ignore preflight list:\n- DirAvailable checks\n- Port-10250\n- SystemVerification (KIC)\n- FileContent--proc-sys-net-bridge"]
    buildIgnore --> clearStale["clearStaleConfigs(cfg)\nremove old configs with stale IPs"]
    clearStale --> buildCmd["cmd = 'kubeadm init --config /etc/kubernetes/kubeadm.yaml ...'"]
    buildCmd --> execInit["c.StartCmd(exec.CommandContext())\nexecute kubeadm init"]
    execInit --> outputSteps["outputKubeadmInitSteps(kr, &wg)\nstream init progress"]
    outputSteps --> waitComplete["c.WaitCmd(sc)\nwait for completion"]
    waitComplete --> checkTimeout{"context.DeadlineExceeded?"}
    checkTimeout -- "Yes" --> returnTimeout["return ErrInitTimedout"]
    checkTimeout -- "No" --> checkPermission{"Permission denied?"}
    checkPermission -- "Yes" --> returnNoExec["return ErrNoExecLinux"]
    checkPermission -- "No" --> applyCNI["applyCNI(cfg, true)\nkubeadm.go:348"]
    applyCNI --> parallelSetup["parallel goroutines:\n- elevateKubeSystemPrivileges()\n- LabelAndUntaintNode()\n- AdjustResourceLimits()"]
    parallelSetup --> waitParallel["wg.Wait()\nwait for parallel tasks"]
    waitParallel --> tunnelAgain["tunnelToAPIServer(cfg, options)\nensure tunnel is up"]
    tunnelAgain --> returnSuccess["return nil"]
```

Sources:
- [pkg/minikube/node/start.go:96-258]()
- [pkg/minikube/node/start.go:278-313]()
- [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:399-449]()
- [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:175-300]()

### 6.5 Multi-Node: joinCluster()

For additional nodes, `joinCluster()` at [pkg/minikube/node/start.go:316-368]() joins them to the cluster:

**Join Cluster Workflow**

```mermaid
flowchart TD
    joinCluster["joinCluster(starter, cpBs, bs, options)\nnode/start.go:316"] --> checkPreExists{"starter.PreExists?"}
    checkPreExists -- "Yes" --> removeNode["teardown(cfg, node.Name, options)\nremove existing node from cluster"]
    removeNode --> generateToken
    checkPreExists -- "No" --> generateToken["cpBs.GenerateToken(cfg)\ngenerate join token from CP"]
    generateToken --> retryJoin["retry.Expo(join, 10s, 3m)\nretry join with exponential backoff"]
    retryJoin --> joinFunc["join() function:\n- bs.JoinCluster(cfg, node, joinCmd)\n- if error: reset node + retry"]
    joinFunc --> labelNode["cpBs.LabelAndUntaintNode(cfg, node)\napply labels and remove taints"]
    labelNode --> returnJoin["return nil"]
```

Sources:
- [pkg/minikube/node/start.go:316-368]()
- [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:756-780]() (JoinCluster)
- [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:783-816]() (GenerateToken)

## 7. Network Configuration

### 7.1 applyCNI() Implementation

The `applyCNI()` function at [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:348-376]() configures the Container Network Interface:

**CNI Configuration Flow**

```mermaid
flowchart TD
    applyCNI["applyCNI(cfg, registerStep)\nkubeadm.go:348"] --> createCNI["cnm, err = cni.New(&cfg)\ncreate CNI manager"]
    createCNI --> checkDisabled{"cnm is cni.Disabled?"}
    checkDisabled -- "Yes" --> returnNil["return nil\nno CNI to apply"]
    checkDisabled -- "No" --> checkRegister{"registerStep == true?"}
    checkRegister -- "Yes" --> registerStep["register.Reg.SetStep(ConfiguringCNI)\nout.Step(CNI, 'Configuring ...')"]
    checkRegister -- "No" --> styled["out.Styled(CNI, 'Configuring ...')\ndon't register step"]
    registerStep --> apply
    styled --> apply["cnm.Apply(c)\napply CNI to cluster"]
    apply --> returnResult["return err"]
```

**Supported CNI Plugins**

| CNI Plugin | Description | Selected When |
|------------|-------------|---------------|
| `auto` | Auto-detect best CNI | Default if `--cni` not specified |
| `bridge` | Simple bridge networking | `--cni=bridge` or deprecated `--enable-default-cni` |
| `calico` | Calico CNI | `--cni=calico` |
| `cilium` | Cilium CNI | `--cni=cilium` |
| `flannel` | Flannel CNI | `--cni=flannel` |
| `kindnet` | Kind's networking | `--cni=kindnet` |
| Custom path | Custom CNI manifest | `--cni=/path/to/manifest.yaml` |

Sources:
- [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:348-376]()
- [pkg/minikube/cni/cni.go]() (CNI manager interface)

### 7.2 Service CIDR and DNS

Kubernetes service networking is configured via the `ServiceCIDR` field in `KubernetesConfig`:

**Service Networking Configuration**

| Parameter | Default Value | Function |
|-----------|---------------|----------|
| `ServiceCIDR` | `10.96.0.0/12` | CIDR for Kubernetes services |
| `DNSDomain` | `cluster.local` | Cluster DNS domain |
| First Service IP | `10.96.0.1` | Computed via `util.ServiceClusterIP()` |
| DNS Service IP | `10.96.0.10` | Computed via `util.DNSIP()` |

The API server uses these values for `--service-cluster-ip-range` and CoreDNS is configured to serve DNS at `10.96.0.10`.

Sources:
- [pkg/minikube/constants/constants.go:81-82]()
- [pkg/util/constants.go:38-63]()
- [pkg/minikube/config/types.go:128]()

## 8. Cluster Verification

### 8.1 WaitForNode() Verification Logic

The `WaitForNode()` function at [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:504-594]() verifies cluster health:

**Component Verification Sequence**

```mermaid
flowchart TD
    WaitForNode["WaitForNode(cfg, n, timeout)\nkubeadm.go:504"] --> setStep["register.Reg.SetStep(VerifyingKubernetes)\nout.Step(HealthCheck, 'Verifying ...')"]
    setStep --> startKubelet["sysinit.New(c).Start('kubelet')\nensure kubelet is running"]
    startKubelet --> getEndpoint["driver.ControlPlaneEndpoint(&cfg, &cp, driver)\nget API server endpoint"]
    getEndpoint --> getClient["k.client(hostname, port)\nget Kubernetes clientset"]
    getClient --> checkWait{"kverify.ShouldWait(cfg.VerifyComponents)?"}
    checkWait -- "No" --> checkPressure1["kverify.NodePressure(client)\ncheck node conditions"]
    checkPressure1 --> returnEarly["return nil\nskip detailed checks"]
    checkWait -- "Yes" --> checkNodeReady{"cfg.VerifyComponents[NodeReadyKey]?"}
    checkNodeReady -- "Yes" --> waitNodeReady["kverify.WaitNodeCondition(client, name, NodeReady, timeout)\nwait for node Ready"]
    checkNodeReady -- "No" --> getRuntime
    waitNodeReady --> getRuntime["cr = cruntime.New()\nget runtime manager"]
    getRuntime --> checkCP{"n.ControlPlane?"}
    checkCP -- "No" --> checkKubelet
    checkCP -- "Yes" --> checkAPIWait{"cfg.VerifyComponents[APIServerWaitKey]?"}
    checkAPIWait -- "Yes" --> waitAPIProc["kverify.WaitForAPIServerProcess(cr, k, cfg, ...)\nwait for apiserver process"]
    waitAPIProc --> waitAPIHealth["kverify.WaitForHealthyAPIServer(cr, k, cfg, client, ...)\nwait for /healthz endpoint"]
    checkAPIWait -- "No" --> checkSysPods
    waitAPIHealth --> checkSysPods{"cfg.VerifyComponents[SystemPodsWaitKey]?"}
    checkSysPods -- "Yes" --> waitSysPods["kverify.WaitForSystemPods(cr, k, cfg, client, ...)\nwait for kube-system pods"]
    checkSysPods -- "No" --> checkDefaultSA
    waitSysPods --> checkDefaultSA{"cfg.VerifyComponents[DefaultSAWaitKey]?"}
    checkDefaultSA -- "Yes" --> waitSA["kverify.WaitForDefaultSA(client, timeout)\nwait for default ServiceAccount"]
    checkDefaultSA -- "No" --> checkApps
    waitSA --> checkApps{"cfg.VerifyComponents[AppsRunningKey]?"}
    checkApps -- "Yes" --> waitApps["kverify.WaitForAppsRunning(client, list, timeout)\nwait for apps"]
    checkApps -- "No" --> checkKubelet
    waitApps --> checkKubelet{"cfg.VerifyComponents[KubeletKey]?"}
    checkKubelet -- "Yes" --> waitKubeletSvc["kverify.WaitForService(c, 'kubelet', timeout)\nwait for kubelet systemd service"]
    checkKubelet -- "No" --> checkPressure2
    waitKubeletSvc --> checkPressure2["kverify.NodePressure(client)\ncheck node conditions"]
    checkPressure2 --> returnSuccess["return nil"]
```

### 8.2 Verification Components Configuration

The `VerifyComponents` map in `ClusterConfig` controls which checks are performed:

**Default Verification Components**

| Component Key | Default | What It Verifies |
|---------------|---------|------------------|
| `kverify.APIServerWaitKey` | `true` | API server process and /healthz endpoint |
| `kverify.SystemPodsWaitKey` | `true` | kube-system pods (scheduler, controller-manager, etc.) |
| `kverify.DefaultSAWaitKey` | `true` | default ServiceAccount exists |
| `kverify.AppsRunningKey` | `true` | Deployments are running |
| `kverify.KubeletKey` | `true` | kubelet systemd service |
| `kverify.NodeReadyKey` | `false` | Node Ready condition (only if explicitly enabled) |
| `kverify.ExtraKey` | `false` | Extra waiting for pod readiness |

Users can customize verification via the `--wait` flag (default: `["apiserver","system_pods","default_sa","apps_running","kubelet"]`).

Sources:
- [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:504-594]()
- [pkg/minikube/bootstrapper/bsutil/kverify/kverify.go]() (verification functions)
- [cmd/minikube/cmd/start_flags.go:191]()

## 9. Post-Startup Operations

### 9.1 Addons Enablement

Addons are enabled concurrently by `node.Start()` at [pkg/minikube/node/start.go:211-220]():

**Addon Enablement Flow**

```mermaid
flowchart TD
    checkAddons["starter.ExistingAddons != nil?\nnode/start.go:213"] --> getList["list = addons.ToEnable(cfg, existingAddons, addonList)\ncompute addons to enable"]
    getList --> enableAsync["wg.Add(1)\naddons.Enable(&wg, cfg, list, enabledAddons, options)\nstart goroutine"]
    enableAsync --> waitInParallel["wait happens later in node.Start()\nalong with other goroutines"]
    waitInParallel --> receiveEnabled["ea := <-enabledAddons\nreceive enabled addon list"]
    receiveEnabled --> updateConfig["addons.UpdateConfigToEnable(cfg, ea, options)\nwrite enabled addons to config"]
```

**Default vs User-Specified Addons**

| Scenario | Behavior |
|----------|----------|
| New cluster, no `--addons` flag | Enable default addons (e.g., `storage-provisioner`) |
| New cluster, `--addons=list` | Enable specified addons only |
| Existing cluster, no flag | Keep existing addon state |
| Existing cluster, `--addons=list` | Enable additional addons (merge with existing) |

Sources:
- [pkg/minikube/node/start.go:211-253]()
- [pkg/addons/addons.go]() (Enable function)

### 9.2 Kubeconfig Configuration

Kubeconfig is set up in two phases:

1. **Setup Phase** (`setupKubeconfig()` at startPrimaryControlPlane): Generate `kubeconfig.Settings` with cluster endpoint and context
2. **Update Phase** (`kubeconfig.Update(kcs)`): Write kubeconfig file to `~/.kube/config`

**showKubectlInfo() Output Logic**

```mermaid
flowchart TD
    showKubectlInfo["showKubectlInfo(kcs, k8sVersion, rtime, machineName)\nstart.go:574"] --> checkNoK8s{"k8sVersion == NoKubernetesVersion?"}
    checkNoK8s -- "Yes" --> showNoK8s["out.Step(Ready, 'Done! minikube is ready without Kubernetes!')\nout.BoxedWithConfig() with tips"]
    showNoK8s --> returnNoK8s["return nil"]
    checkNoK8s -- "No" --> deferMsg["defer output:\n- if keepContext: show --context flag\n- else: show default context message"]
    deferMsg --> lookupKubectl["exec.LookPath('kubectl')\ncheck if kubectl installed"]
    lookupKubectl --> foundDecision{"kubectl found?"}
    foundDecision -- "No" --> suggestKubectl["out.Styled(Tip, 'kubectl not found. Try: minikube kubectl ...')"]
    suggestKubectl --> returnNotFound["return nil"]
    foundDecision -- "Yes" --> getVersion["kubectlVersion(path)\nget kubectl version"]
    getVersion --> parseVersions["parse client and cluster versions\ncompute minor version skew"]
    parseVersions --> checkSkew{"major mismatch or minorSkew > 1?"}
    checkSkew -- "Yes" --> warnSkew["out.WarningT('kubectl version mismatch')\nout.Infof('Want kubectl v...')"]
    checkSkew -- "No" --> returnOK["return nil"]
    warnSkew --> returnOK
```

Sources:
- [cmd/minikube/cmd/start.go:574-634]()
- [pkg/minikube/kubeconfig/kubeconfig.go]() (Update function)

## 10. Configuration Flow and Data Structures

### 10.1 Configuration Pipeline

**Configuration Flow from User Input to Cluster**

```mermaid
flowchart TD
    userFlags["User CLI Flags\n--driver, --cpus, --memory, etc."] --> viperBind["viper.BindPFlags()\nstart.go:112"]
    viperBind --> loadExisting["config.Load(profileName)\nload existing ClusterConfig if exists"]
    loadExisting --> decision{"existing config?"}
    decision -- "Yes" --> updateFlags["updateExistingConfigFromFlags()\nmerge new flags into existing config"]
    decision -- "No" --> generateNew["generateClusterConfig(cmd, nil, k8sVer, runtime, driver, opts)\nstart.go:1275"]
    updateFlags --> validateConfig["validate merged config:\n- validateDriver()\n- validateKubernetesVersion()\n- validateContainerRuntime()"]
    generateNew --> validateConfig
    validateConfig --> saveProfile["config.SaveProfile(profileName, cc)\nsave ClusterConfig to disk"]
    saveProfile --> provision["node.Provision(cc, n, delOnFail, opts)\ncreate/start machine"]
    provision --> updateIP["update node IP in config\nconfig.SaveNode(cc, n)"]
    updateIP --> kubeadmYaml["bsutil.GenerateKubeadmYAML(cfg)\ngenerate /etc/kubernetes/kubeadm.yaml"]
    kubeadmYaml --> bootstrap["kubeadm.StartCluster(cfg, opts)\nbootstrap Kubernetes"]
    bootstrap --> writeAddons["addons.UpdateConfigToEnable()\nwrite enabled addons"]
    writeAddons --> finalWrite["config.Write(profileName, cfg)\nfinal config save"]
```

### 10.2 Key Data Structures

**ClusterConfig Structure (Partial)**

| Field Group | Key Fields | Source |
|-------------|------------|--------|
| Basic | `Name`, `KeepContext`, `EmbedCerts` | User flags |
| Resources | `Memory`, `CPUs`, `DiskSize` | User flags or defaults |
| Driver | `Driver`, `KicBaseImage`, `MinikubeISO` | selectDriver() + flags |
| Networking | `APIServerPort`, `Network`, `Subnet`, `ExposedPorts` | Flags + driver defaults |
| Kubernetes | `KubernetesConfig` (embedded) | See below |
| Nodes | `Nodes []Node` | Generated during provisioning |
| Features | `Addons map[string]bool`, `VerifyComponents map[string]bool` | Flags + defaults |

**KubernetesConfig Structure**

| Field | Type | Purpose | Default/Source |
|-------|------|---------|----------------|
| `KubernetesVersion` | `string` | K8s version to install | `--kubernetes-version` or stable |
| `ClusterName` | `string` | Cluster name for certs | Profile name |
| `APIServerName` | `string` | API server cert name | `constants.APIServerName` |
| `APIServerIPs` | `[]net.IP` | Additional API server IPs | `--apiserver-ips` |
| `DNSDomain` | `string` | Cluster DNS domain | `cluster.local` |
| `ContainerRuntime` | `string` | Runtime (docker/containerd/crio) | `--container-runtime` or auto |
| `CRISocket` | `string` | CRI socket path | Computed from runtime |
| `ServiceCIDR` | `string` | Service IP range | `10.96.0.0/12` |
| `ImageRepository` | `string` | Container image repo | `--image-repository` or auto |
| `ExtraOptions` | `ExtraOptionSlice` | Additional component flags | `--extra-config` |
| `CNI` | `string` | CNI plugin to use | `--cni` or `auto` |

Sources:
- [pkg/minikube/config/types.go:36-141]()
- [cmd/minikube/cmd/start.go:1275-1580]() (generateClusterConfig)

## 11. Error Handling and Recovery

Minikube includes error handling and recovery mechanisms during the startup process:

1. If a step fails, Minikube attempts to provide meaningful error messages
2. With `--delete-on-failure`, Minikube will delete a failed cluster and retry
3. Minikube can attempt to use alternative drivers if the primary choice fails

```mermaid
flowchart TD
    A["Error during\ncluster startup"] --> B{"--delete-on-failure\nenabled?"}
    B -- "Yes" --> C["Delete failed cluster"]
    C --> D["Retry cluster creation"]
    B -- "No" --> E["Display error\nand exit"]
    D --> F{"Retry successful?"}
    F -- "Yes" --> G["Continue startup"]
    F -- "No" --> E
```

Sources:
- [cmd/minikube/cmd/start.go:611-657]()
- [cmd/minikube/cmd/start.go:226-266]()

## Summary

The Minikube cluster startup process is a complex sequence of operations that handle everything from command-line parsing to full Kubernetes cluster bootstrapping. The key components of this process are:

1. Command-line processing and validation
2. Driver selection and initialization
3. Node provisioning (VM or container)
4. Container runtime configuration
5. Kubernetes bootstrapping with kubeadm
6. Cluster component verification
7. Post-startup configuration (addons, kubeconfig)

Understanding this process helps diagnose issues during cluster startup and provides insight into the internal workings of Minikube.

---

# Page: Kubernetes Bootstrapping with kubeadm

# Kubernetes Bootstrapping with kubeadm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/minikube/cmd/start.go](cmd/minikube/cmd/start.go)
- [cmd/minikube/cmd/start_flags.go](cmd/minikube/cmd/start_flags.go)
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

This document explains how minikube uses kubeadm to bootstrap Kubernetes clusters. It covers the bootstrapper abstraction, kubeadm initialization process, cluster configuration generation, node joining mechanics, and component verification. 

For certificate generation and management details, see [Certificate Management](#2.3). For cluster lifecycle management that calls the bootstrapper, see [Cluster Startup Process](#2.1) and [Profile and Configuration Management](#2.4).

## Overview

Minikube uses kubeadm as its Kubernetes bootstrapper to initialize control plane components and join worker nodes. The bootstrapping system is abstracted through a `Bootstrapper` interface with a single implementation using kubeadm. The bootstrapper handles:

- Running `kubeadm init` to create the control plane
- Generating kubeadm configuration files
- Setting up certificates for cluster communication
- Applying CNI (Container Network Interface) plugins
- Generating join tokens for new nodes
- Running `kubeadm join` to add nodes to the cluster
- Verifying component health after initialization

**Sources:** [pkg/minikube/bootstrapper/bootstrapper.go:38-53](), [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:75-84]()

## Bootstrapper Architecture

```mermaid
graph TB
    Interface["Bootstrapper Interface<br/>pkg/minikube/bootstrapper"]
    KubeadmImpl["kubeadm.Bootstrapper<br/>pkg/minikube/bootstrapper/kubeadm"]
    Factory["Bootstrapper()<br/>pkg/minikube/cluster/cluster.go:42"]
    
    StartCluster["StartCluster()"]
    WaitForNode["WaitForNode()"]
    JoinCluster["JoinCluster()"]
    GenerateToken["GenerateToken()"]
    SetupCerts["SetupCerts()"]
    LabelAndUntaintNode["LabelAndUntaintNode()"]
    
    Interface -->|implements| KubeadmImpl
    Factory -->|creates| KubeadmImpl
    
    KubeadmImpl --> StartCluster
    KubeadmImpl --> WaitForNode
    KubeadmImpl --> JoinCluster
    KubeadmImpl --> GenerateToken
    KubeadmImpl --> SetupCerts
    KubeadmImpl --> LabelAndUntaintNode
    
    StartCluster -->|primary CP| InitFlow["init()"]
    StartCluster -->|existing| RestartFlow["restartPrimaryControlPlane()"]
    
    InitFlow --> ApplyCNI["applyCNI()"]
    RestartFlow --> ApplyCNI
```

**Bootstrapper Interface Methods**

| Method | Purpose | Called By |
|--------|---------|-----------|
| `StartCluster` | Initialize or restart Kubernetes cluster | Primary control plane node start |
| `JoinCluster` | Add node to existing cluster using kubeadm join | Secondary node start |
| `GenerateToken` | Create kubeadm join token with TTL=0 | Before joining nodes |
| `WaitForNode` | Wait for node and components to be ready | After start/join operations |
| `SetupCerts` | Configure certificates for cluster communication | Before starting cluster |
| `LabelAndUntaintNode` | Apply minikube labels and remove taints | After init/join |
| `UpdateNode` | Update node configuration | Node reconfiguration |
| `UpdateCluster` | Update cluster configuration | Cluster reconfiguration |

**Sources:** [pkg/minikube/bootstrapper/bootstrapper.go:38-53](), [pkg/minikube/cluster/cluster.go:42-54](), [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:75-84]()

## Primary Control Plane Initialization

The primary control plane initialization is handled by the `init()` method in the kubeadm bootstrapper. This method runs `kubeadm init` with generated configuration and sets up the cluster foundation.

```mermaid
graph TB
    StartCluster["StartCluster()"]
    ExistingCheck{{"bsutil.ExistingConfig()<br/>checks if /etc/kubernetes/admin.conf exists"}}
    
    RestartPath["restartPrimaryControlPlane()"]
    InitPath["init()"]
    
    ParseVersion["util.ParseKubernetesVersion()<br/>parse k8s version"]
    CreateFlags["bsutil.CreateFlagsFromExtraArgs()<br/>parse extra options"]
    BuildIgnoreList["Build preflight ignore list:<br/>DirAvailable-*, FileAvailable-*,<br/>Port-10250, Swap, NumCPU, Mem"]
    
    ClearStale["clearStaleConfigs()<br/>remove stale config files"]
    
    KubeadmInit["kubeadm init<br/>--config /var/lib/minikube/kubeadm.yaml<br/>--ignore-preflight-errors=..."]
    
    OutputSteps["outputKubeadmInitSteps()<br/>stream output and track:<br/>[certs], [control-plane],<br/>[bootstrap-token]"]
    
    ApplyCNI["applyCNI(cfg)<br/>apply CNI plugin"]
    
    ElevatePriv["elevateKubeSystemPrivileges()<br/>create cluster role binding"]
    LabelUntaint["LabelAndUntaintNode()<br/>apply labels & remove taints"]
    AdjustLimits["bsutil.AdjustResourceLimits()<br/>increase resource limits"]
    
    TunnelAPI["tunnelToAPIServer()<br/>for QEMU with builtin network"]
    
    StartCluster --> ExistingCheck
    ExistingCheck -->|exists| RestartPath
    ExistingCheck -->|not exists| InitPath
    
    InitPath --> ParseVersion
    ParseVersion --> CreateFlags
    CreateFlags --> BuildIgnoreList
    BuildIgnoreList --> ClearStale
    ClearStale --> KubeadmInit
    
    KubeadmInit --> OutputSteps
    OutputSteps --> ApplyCNI
    
    ApplyCNI --> ElevatePriv
    ApplyCNI --> LabelUntaint
    ApplyCNI --> AdjustLimits
    
    ElevatePriv --> TunnelAPI
    LabelUntaint --> TunnelAPI
    AdjustLimits --> TunnelAPI
```

### Kubeadm Init Process

The `init()` method performs the following steps:

1. **Version Parsing**: Extract Kubernetes version using `util.ParseKubernetesVersion()`
2. **Extra Flags**: Build additional flags from `cfg.KubernetesConfig.ExtraOptions`
3. **Preflight Ignore List**: Build list of preflight checks to skip:
   - Directory availability checks for minikube directories
   - File availability checks for manifest files
   - Port 10250 (for "none" driver with existing kubelet)
   - Swap check (for "none" driver)
   - CPU count and memory checks (for resource-constrained environments)
   - System verification (for KIC drivers)
4. **Clear Stale Configs**: Remove existing config files that may have stale IP addresses
5. **Execute kubeadm init**: Run command with timeout of 40 minutes
6. **Stream Output**: Parse and display progress through `outputKubeadmInitSteps()`
7. **Apply CNI**: Configure Container Network Interface plugin
8. **Post-Init Tasks** (run in parallel goroutines):
   - Create cluster role binding for kube-system
   - Apply node labels and remove taints
   - Adjust resource limits (ulimit)

**Sources:** [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:174-300](), [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:233-240]()

### Kubeadm Configuration Generation

Kubeadm configuration is generated by the `bsutil` package and written to `/var/lib/minikube/kubeadm.yaml`. The configuration includes:

**Key Configuration Sections:**

| Section | Fields | Purpose |
|---------|--------|---------|
| `InitConfiguration` | `nodeRegistration`, `localAPIEndpoint` | Node registration settings, API endpoint |
| `ClusterConfiguration` | `kubernetesVersion`, `controlPlaneEndpoint`, `networking`, `apiServer`, `controllerManager`, `scheduler`, `etcd` | Cluster-wide settings |
| `KubeletConfiguration` | `cgroupDriver`, `failSwapOn`, `imageGCHighThresholdPercent` | Kubelet settings |
| `KubeProxyConfiguration` | `mode`, `clusterCIDR` | kube-proxy settings |

The configuration is generated with IP addresses, ports, and custom options from the cluster config.

**Sources:** [pkg/minikube/bootstrapper/bsutil/kubeadm.go]() (referenced but not in provided files)

### Restart Existing Cluster

The `restartPrimaryControlPlane()` method handles restarting an existing cluster:

```mermaid
graph TB
    Restart["restartPrimaryControlPlane()"]
    CompatSymlinks["createCompatSymlinks()<br/>legacy /data/minikube support"]
    
    LoadCP["config.ControlPlane(cfg)<br/>get primary control plane node"]
    UpdateKubeconfig["kubeconfig.UpdateEndpoint()<br/>update kubeconfig with current IP"]
    
    DiffCheck{{"sudo diff -u<br/>kubeadm.yaml vs kubeadm.yaml.new"}}
    
    NoChange["Return early if:<br/>- HA cluster, or<br/>- not VM driver"]
    Reconfigure["Reconfigure cluster"]
    
    StopSystem["stopKubeSystem()<br/>stop kube-system containers"]
    StopKubelet["sysinit.Stop('kubelet')"]
    ClearStale["clearStaleConfigs()<br/>remove stale configs"]
    CopyConfig["sudo cp kubeadm.yaml.new kubeadm.yaml"]
    
    PhaseExec["Execute kubeadm init phases:<br/>- phase certs all<br/>- phase kubeconfig all<br/>- phase kubelet-start<br/>- phase control-plane all<br/>- phase etcd local"]
    
    WaitAPI["kverify.WaitForAPIServerProcess()"]
    WaitHealthy["kverify.WaitForHealthyAPIServer()"]
    ApplyCNI["applyCNI()"]
    WaitSystem["kverify.WaitForSystemPods()"]
    AddonPhase["kubeadm init phase addon"]
    
    Restart --> CompatSymlinks
    CompatSymlinks --> LoadCP
    LoadCP --> UpdateKubeconfig
    UpdateKubeconfig --> DiffCheck
    
    DiffCheck -->|no changes| NoChange
    DiffCheck -->|changes| Reconfigure
    
    Reconfigure --> StopSystem
    StopSystem --> StopKubelet
    StopKubelet --> ClearStale
    ClearStale --> CopyConfig
    CopyConfig --> PhaseExec
    
    PhaseExec --> WaitAPI
    WaitAPI --> WaitHealthy
    WaitHealthy --> ApplyCNI
    ApplyCNI --> WaitSystem
    WaitSystem --> AddonPhase
```

**Sources:** [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:597-752]()

## Node Join Process

Secondary nodes (both control plane and worker) are added to the cluster using `kubeadm join`. The process involves generating a join token from the primary control plane and executing the join command on the new node.

```mermaid
graph TB
    JoinFlow["joinCluster()<br/>pkg/minikube/node/start.go:316"]
    
    PreExists{{"starter.PreExists<br/>node was previously in cluster?"}}
    Teardown["teardown(nodeName)<br/>remove node from cluster"]
    
    GenToken["cpBs.GenerateToken()<br/>from primary control plane"]
    TokenCmd["kubeadm token create<br/>--print-join-command --ttl=0"]
    
    JoinAttempt["bs.JoinCluster()"]
    JoinCmd["kubeadm join<br/>--node-name=name<br/>--cri-socket=unix://socket"]
    
    CPCheck{{"n.ControlPlane?"}}
    AddCPFlags["Add flags:<br/>--control-plane<br/>--apiserver-advertise-address=IP<br/>--apiserver-bind-port=PORT"]
    
    StartKubelet["systemctl daemon-reload &&<br/>systemctl enable kubelet &&<br/>systemctl start kubelet"]
    
    LabelNode["cpBs.LabelAndUntaintNode()<br/>apply labels"]
    
    JoinFlow --> PreExists
    PreExists -->|true| Teardown
    PreExists -->|false| GenToken
    Teardown --> GenToken
    
    GenToken --> TokenCmd
    TokenCmd --> JoinAttempt
    
    JoinAttempt --> JoinCmd
    JoinCmd --> CPCheck
    
    CPCheck -->|true| AddCPFlags
    CPCheck -->|false| StartKubelet
    AddCPFlags --> StartKubelet
    
    StartKubelet --> LabelNode
```

### Token Generation

The `GenerateToken()` method creates a join token with no expiration:

1. Execute: `kubeadm token create --print-join-command --ttl=0`
2. Parse output to get join command
3. Replace `kubeadm` with full path (`bsutil.KubeadmCmdWithPath`)
4. Add `--ignore-preflight-errors=all`
5. Add `--cri-socket` flag with the appropriate socket path (prepended with `unix://` if needed)

The token format includes the API server endpoint and discovery token hash.

**Sources:** [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:782-816](), [pkg/minikube/node/start.go:338-341]()

### Join Command Execution

The `JoinCluster()` method executes the join command:

1. **Base Command**: Use token from `GenerateToken()`
2. **Add Node Name**: `--node-name=<machine-name>`
3. **Control Plane Flags** (if node is control plane):
   - `--control-plane`
   - `--apiserver-advertise-address=<node-ip>`
   - `--apiserver-bind-port=<node-port>`
4. **Execute**: `sudo /bin/bash -c "<join-command>"`
5. **Start Kubelet**: `systemctl daemon-reload && systemctl enable kubelet && systemctl start kubelet`

For control plane nodes, additional certificates are copied from the primary control plane before joining.

**Sources:** [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:756-780](), [pkg/minikube/node/start.go:316-368]()

### Retry Logic

Node joining includes retry logic with exponential backoff:

1. **First Attempt**: Try to join cluster
2. **On Failure**: Run `kubeadm reset --force` to revert any partial changes
3. **Retry**: Attempt join again with exponential backoff (10s initial, 3min max)
4. **Max Duration**: Total retry window is 3 minutes

**Sources:** [pkg/minikube/node/start.go:343-361]()

## CNI Configuration

Container Network Interface (CNI) plugins are applied after kubeadm init to enable pod networking. The `applyCNI()` method configures the CNI based on cluster settings.

```mermaid
graph TB
    ApplyCNI["applyCNI(cfg)"]
    
    CreateCNI["cni.New(&cfg)<br/>create CNI manager"]
    
    CheckDisabled{{"cnm is cni.Disabled?"}}
    
    OutputStep["out.Step(style.CNI)<br/>'Configuring CNI...'"]
    
    CNIApply["cnm.Apply(k.c)<br/>execute CNI-specific apply"]
    
    BridgeCNI["Bridge CNI<br/>default Kubernetes bridge"]
    CalicoCNI["Calico CNI<br/>network policy support"]
    CiliumCNI["Cilium CNI<br/>eBPF-based networking"]
    FlannelCNI["Flannel CNI<br/>simple overlay network"]
    KindnetCNI["Kindnet CNI<br/>kind-style CNI"]
    CustomCNI["Custom CNI<br/>from manifest path"]
    
    ApplyCNI --> CreateCNI
    CreateCNI --> CheckDisabled
    
    CheckDisabled -->|true| Return["return nil<br/>no CNI needed"]
    CheckDisabled -->|false| OutputStep
    
    OutputStep --> CNIApply
    
    CNIApply --> BridgeCNI
    CNIApply --> CalicoCNI
    CNIApply --> CiliumCNI
    CNIApply --> FlannelCNI
    CNIApply --> KindnetCNI
    CNIApply --> CustomCNI
```

### CNI Selection

CNI is selected based on the `--cni` flag or `--network-plugin` (deprecated):

| CNI Value | Implementation | Description |
|-----------|---------------|-------------|
| `auto` | Bridge or Kindnet | Default behavior based on driver |
| `bridge` | Bridge CNI | Standard Kubernetes CNI |
| `calico` | Calico | Network policy support |
| `cilium` | Cilium | eBPF-based networking |
| `flannel` | Flannel | Simple overlay network |
| `kindnet` | Kindnet | Kind-style simple CNI |
| `<path>` | Custom | Path to CNI manifest file |
| (empty) | Disabled | No CNI (user manages networking) |

**Sources:** [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:348-376](), [cmd/minikube/cmd/start_flags.go:190]()

### CNI Application

Each CNI implementation provides an `Apply()` method that:

1. Generates CNI configuration or manifest
2. Copies configuration to `/etc/cni/net.d/` (if needed)
3. Applies manifests using `kubectl apply` (for manifest-based CNIs)
4. Waits for CNI pods to be ready

The CNI is applied both during `init()` and `restartPrimaryControlPlane()` because reboots clear `/etc/cni`.

**Sources:** [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:348-376](), [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:697]()

## Certificate Setup

Certificates are set up before starting the cluster using `SetupCerts()`. This process involves generating shared CA certificates, profile-specific certificates, and copying them to the node.

### Certificate Types

```mermaid
graph TB
    subgraph "Shared CA Certificates"
        CACert["ca.crt<br/>~/.minikube/ca.crt"]
        CAKey["ca.key<br/>~/.minikube/ca.key"]
        ProxyCert["proxy-client-ca.crt<br/>~/.minikube/proxy-client-ca.crt"]
        ProxyKey["proxy-client-ca.key<br/>~/.minikube/proxy-client-ca.key"]
    end
    
    subgraph "Profile Certificates"
        ClientCert["client.crt<br/>~/.minikube/profiles/PROFILE/client.crt"]
        ClientKey["client.key<br/>~/.minikube/profiles/PROFILE/client.key"]
        APIServerCert["apiserver.crt<br/>~/.minikube/profiles/PROFILE/apiserver.crt"]
        APIServerKey["apiserver.key<br/>~/.minikube/profiles/PROFILE/apiserver.key"]
        ProxyClientCert["proxy-client.crt<br/>~/.minikube/profiles/PROFILE/proxy-client.crt"]
        ProxyClientKey["proxy-client.key<br/>~/.minikube/profiles/PROFILE/proxy-client.key"]
    end
    
    subgraph "Guest Locations"
        GuestCerts["/var/lib/minikube/certs/<br/>all certificates copied here"]
        GuestKubeconfig["/var/lib/minikube/kubeconfig<br/>generated for control plane"]
    end
    
    CACert -.->|signs| ClientCert
    CACert -.->|signs| APIServerCert
    ProxyCert -.->|signs| ProxyClientCert
    
    ClientCert -->|copy| GuestCerts
    APIServerCert -->|copy| GuestCerts
    ProxyClientCert -->|copy| GuestCerts
    CACert -->|copy| GuestCerts
    ProxyCert -->|copy| GuestCerts
    
    GuestCerts -->|references| GuestKubeconfig
```

### Certificate Generation Flow

1. **Generate Shared CA Certs** (`generateSharedCACerts`):
   - Check if `ca.crt` and `ca.key` exist and are valid
   - Check if `proxy-client-ca.crt` and `proxy-client-ca.key` exist and are valid
   - Generate if missing or expired using `util.GenerateCACert()`
   - Use mutex lock to prevent concurrent generation

2. **Generate Profile Certs** (`generateProfileCerts`):
   - **Client Certificate**: For `minikube-user` (kubectl access)
   - **API Server Certificate**: For `minikube` with IPs and alternate names:
     - Service IP (first IP from ServiceCIDR)
     - Control plane node IPs
     - HA VIP (if HA cluster)
     - API server alternate names
     - DNS domain alternates
   - **Proxy Client Certificate**: For `aggregator` (API aggregation)
   - Signed by appropriate CA
   - Hash-based naming for IP-dependent certificates

3. **Copy Certificates to Node**:
   - Transfer all certificates to `/var/lib/minikube/certs/`
   - Set proper permissions (0600 for keys, 0644 for certs)
   - Install CA certificate symlinks to `/etc/ssl/certs/`

4. **Control Plane Specific**:
   - Generate kubeconfig at `/var/lib/minikube/kubeconfig`
   - For secondary control planes, copy additional certs from primary:
     - `sa.pub` and `sa.key` (service account keys)
     - `front-proxy-ca.crt` and `front-proxy-ca.key`
     - `etcd/ca.crt` and `etcd/ca.key`

5. **Renew Expired Certificates**:
   - Check existing kubeadm-generated certificates
   - Run `kubeadm certs renew all` if any are expired
   - Only if certificates already exist (skip on first start)

**Sources:** [pkg/minikube/bootstrapper/certs.go:66-191](), [pkg/minikube/bootstrapper/certs.go:194-248](), [pkg/minikube/bootstrapper/certs.go:250-394]()

## Component Verification

After initialization or join, the `WaitForNode()` method verifies that Kubernetes components are healthy and ready.

```mermaid
graph TB
    WaitForNode["WaitForNode(cfg, node, timeout)"]
    
    StartKubelet["sysinit.Start('kubelet')<br/>ensure kubelet is running"]
    
    GetEndpoint["driver.ControlPlaneEndpoint()<br/>get hostname and port"]
    
    CreateClient["k.client(hostname, port)<br/>create Kubernetes client"]
    
    ShouldWait{{"kverify.ShouldWait(cfg.VerifyComponents)<br/>check if waiting is enabled"}}
    
    CheckPressure["kverify.NodePressure(client)<br/>check for resource pressure"]
    
    WaitNode["kverify.WaitNodeCondition(client, name, NodeReady, timeout)<br/>wait for node Ready condition"]
    
    CheckCP{{"n.ControlPlane?"}}
    
    WaitAPIProcess["kverify.WaitForAPIServerProcess()<br/>wait for apiserver process"]
    WaitAPIHealthy["kverify.WaitForHealthyAPIServer()<br/>wait for /healthz endpoint"]
    WaitSystemPods["kverify.WaitForSystemPods()<br/>wait for kube-system pods"]
    WaitDefaultSA["kverify.WaitForDefaultSA()<br/>wait for default service account"]
    WaitAppsRunning["kverify.WaitForAppsRunning()<br/>wait for apps to be running"]
    
    WaitKubelet["kverify.WaitForService('kubelet', timeout)<br/>wait for kubelet service"]
    
    WaitForNode --> StartKubelet
    StartKubelet --> GetEndpoint
    GetEndpoint --> CreateClient
    CreateClient --> ShouldWait
    
    ShouldWait -->|false| CheckPressure
    ShouldWait -->|true| WaitNode
    
    WaitNode --> CheckCP
    
    CheckCP -->|true| WaitAPIProcess
    CheckCP -->|false| WaitKubelet
    
    WaitAPIProcess --> WaitAPIHealthy
    WaitAPIHealthy --> WaitSystemPods
    WaitSystemPods --> WaitDefaultSA
    WaitDefaultSA --> WaitAppsRunning
    WaitAppsRunning --> WaitKubelet
    
    WaitKubelet --> CheckPressure
```

### Verification Components

The verification process checks different components based on `cfg.VerifyComponents` map:

| Component Key | Verification | Default |
|---------------|--------------|---------|
| `apiserver_wait` | API server process and /healthz | Enabled |
| `system_pods_wait` | kube-system pods (apiserver, controller-manager, scheduler, etcd, kube-proxy) | Enabled |
| `default_sa_wait` | Default service account exists | Enabled |
| `apps_running` | Deployments are running | Enabled |
| `node_ready` | Node condition is Ready | Enabled |
| `kubelet` | Kubelet service is active | Enabled |
| `extra` | Extra pods with specific labels | Disabled |

Users can customize verification with `--wait` flag accepting comma-separated list or `all`, `none`, `true`, `false`.

**Sources:** [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:502-594](), [cmd/minikube/cmd/start_flags.go:191]()

### Verification Methods

**API Server Health Check:**
- `kverify.WaitForAPIServerProcess()`: Checks if `kube-apiserver` process is running
- `kverify.WaitForHealthyAPIServer()`: Polls `/healthz` endpoint until it returns 200 OK

**System Pods Check:**
- `kverify.WaitForSystemPods()`: Waits for pods with labels:
  - `tier=control-plane` (kube-apiserver, kube-controller-manager, kube-scheduler)
  - `component=etcd`
  - `k8s-app=kube-proxy`
- Checks pod status is `Running` and containers are ready

**Service Check:**
- `kverify.WaitForService()`: Uses `systemctl is-active` to check service status

**Node Pressure Check:**
- `kverify.NodePressure()`: Checks for resource pressure conditions:
  - MemoryPressure
  - DiskPressure
  - PIDPressure

**Sources:** [pkg/minikube/bootstrapper/bsutil/kverify]() (referenced in code but not in provided files)

## Error Handling and Recovery

The bootstrapper includes several error handling and recovery mechanisms:

### Initialization Timeout

- `init()` uses a context with 40-minute timeout
- If context deadline exceeds, returns `ErrInitTimedout`
- Special handling for "Permission denied" errors (returns `ErrNoExecLinux`)

**Sources:** [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:229-260]()

### Restart Retry Logic

On cluster start failure, if `--delete-on-failure` is set:

1. Delete the cluster
2. Regenerate cluster config
3. Provision all nodes again
4. Start the cluster from scratch

**Sources:** [cmd/minikube/cmd/start.go:636-683]()

### Node Join Retry

Join operations use exponential backoff retry:

1. Attempt join
2. On failure, run `kubeadm reset --force`
3. Retry with exponential backoff (10s initial, 3min total)

**Sources:** [pkg/minikube/node/start.go:360]()

### Preflight Error Handling

Kubeadm init and join commands use `--ignore-preflight-errors` to skip checks that are known to fail in minikube environments:

- Directory and file availability checks (minikube manages these)
- Port 10250 check (for "none" driver)
- Swap check (for "none" driver)  
- CPU/Memory checks (for constrained environments)
- System verification (for container drivers)

**Sources:** [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:187-224]()

## Integration Points

### Called By

- **node.Start()**: Calls `bs.StartCluster()` for primary control plane - [pkg/minikube/node/start.go:301]()
- **node.joinCluster()**: Calls `bs.JoinCluster()` for secondary nodes - [pkg/minikube/node/start.go:345]()
- **cluster.Bootstrapper()**: Factory function creates bootstrapper - [pkg/minikube/cluster/cluster.go:42]()

### Calls To

- **bsutil** package: Kubeadm utilities (command paths, config generation, resource limits) - [pkg/minikube/bootstrapper/bsutil]()
- **kverify** package: Component verification - [pkg/minikube/bootstrapper/bsutil/kverify]()
- **cni** package: CNI configuration - [pkg/minikube/cni]()
- **sysinit** package: Systemd service management - [pkg/minikube/sysinit]()
- **cruntime** package: Container runtime operations - [pkg/minikube/cruntime]()

**Sources:** [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:1-73]()

---

# Page: Certificate Management

# Certificate Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/minikube/cmd/start.go](cmd/minikube/cmd/start.go)
- [cmd/minikube/cmd/start_flags.go](cmd/minikube/cmd/start_flags.go)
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

This document describes minikube's certificate management system, which generates, distributes, renews, and validates the X.509 certificates required for secure Kubernetes cluster communication. This includes the root Certificate Authority (CA), API server certificates, client certificates, and kubeadm-managed certificates.

For information about Kubernetes bootstrapping with kubeadm, see [Kubernetes Bootstrapping with kubeadm](#2.2). For cluster startup process details, see [Cluster Startup Process](#2.1).

## Overview

Minikube manages two categories of certificates:
- **Shared CA certificates**: Root CA and Proxy Client CA shared across all profiles
- **Profile-specific certificates**: API server serving certificates and client certificates unique to each cluster

Certificate generation uses mutex locks to prevent race conditions when multiple minikube instances run concurrently. Certificates are validated before each cluster start and regenerated if expired or invalid.

**Sources**: [pkg/minikube/bootstrapper/certs.go:1-191]()

## Certificate Hierarchy and Types

```mermaid
graph TB
    subgraph "Shared CA Certificates (Global)"
        RootCA["Root CA<br/>ca.crt / ca.key<br/>Subject: minikubeCA"]
        ProxyCA["Proxy Client CA<br/>proxy-client-ca.crt/key<br/>Subject: proxyClientCA"]
    end
    
    subgraph "Profile Certificates (Per Cluster)"
        ClientCert["Client Certificate<br/>client.crt / client.key<br/>Subject: minikube-user"]
        APIServerCert["API Server Certificate<br/>apiserver.crt / apiserver.key<br/>Subject: minikube"]
        ProxyClientCert["Aggregator Proxy Client<br/>proxy-client.crt/key<br/>Subject: aggregator"]
    end
    
    subgraph "Kubeadm-Managed Certificates"
        APIServerKubelet["apiserver-kubelet-client"]
        APIServerEtcd["apiserver-etcd-client"]
        EtcdServer["etcd-server"]
        EtcdPeer["etcd-peer"]
        FrontProxy["front-proxy-client"]
        SA["Service Account Keys<br/>sa.pub / sa.key"]
    end
    
    subgraph "Secondary Control Plane (HA)"
        PCPCerts["Copied from Primary CP:<br/>sa.pub, sa.key<br/>front-proxy-ca.crt/key<br/>etcd-ca.crt/key"]
    end
    
    RootCA --> ClientCert
    RootCA --> APIServerCert
    ProxyCA --> ProxyClientCert
    
    APIServerCert -.used by.-> APIServerKubelet
    APIServerCert -.used by.-> APIServerEtcd
    
    PCPCerts -.replicated.-> SA
```

**Sources**: [pkg/minikube/bootstrapper/certs.go:58-64](), [pkg/minikube/bootstrapper/certs.go:194-248](), [pkg/minikube/bootstrapper/certs.go:250-394]()

### Certificate Specifications

| Certificate Type | Subject | IPs | Alternate Names | CA |
|-----------------|---------|-----|-----------------|-----|
| Root CA | `minikubeCA` | - | - | Self-signed |
| Proxy Client CA | `proxyClientCA` | - | - | Self-signed |
| Client Cert | `minikube-user` | - | - | Root CA |
| API Server | `minikube` | Service IP, node IPs, 10.0.0.1, HA VIP | API server names, DNS aliases | Root CA |
| Proxy Client | `aggregator` | - | - | Proxy CA |

**Sources**: [pkg/minikube/bootstrapper/certs.go:206-245](), [pkg/minikube/bootstrapper/certs.go:304-343]()

## Certificate Generation Process

```mermaid
graph TB
    Start["SetupCerts<br/>certs.go:67"] --> GenShared["generateSharedCACerts<br/>certs.go:194"]
    
    GenShared --> AcquireLock["Acquire Mutex Lock<br/>~/.minikube/ca-certs"]
    AcquireLock --> CheckRoot{Root CA<br/>Valid?}
    
    CheckRoot -->|No| GenRoot["GenerateCACert<br/>ca.crt, ca.key<br/>util.GenerateCACert"]
    CheckRoot -->|Yes| CheckProxy{Proxy CA<br/>Valid?}
    
    GenRoot --> CheckProxy
    CheckProxy -->|No| GenProxy["GenerateCACert<br/>proxy-client-ca.crt/key"]
    CheckProxy -->|Yes| ReleaseLock["Release Lock"]
    GenProxy --> ReleaseLock
    
    ReleaseLock --> GenProfile["generateProfileCerts<br/>certs.go:250"]
    
    GenProfile --> CalcIPs["Calculate API Server IPs:<br/>- ServiceCIDR IP<br/>- All CP node IPs<br/>- HA VIP (if HA)<br/>- 10.0.0.1, 0.0.0.0"]
    
    CalcIPs --> CalcNames["Calculate Alternate Names:<br/>- APIServerNames<br/>- Machine name<br/>- DNS domain aliases<br/>- control-plane.minikube.internal"]
    
    CalcNames --> GenHash["Generate SHA1 hash of<br/>IPs + names for versioning"]
    
    GenHash --> CheckClient{Client Cert<br/>Valid?}
    CheckClient -->|No| GenClient["GenerateSignedCert<br/>client.crt/key<br/>Subject: minikube-user"]
    CheckClient -->|Yes| CheckAPIServer{API Server<br/>Cert Valid?}
    
    GenClient --> CheckAPIServer
    CheckAPIServer -->|No| GenAPIServer["GenerateSignedCert<br/>apiserver.crt/key.hash<br/>Subject: minikube<br/>With IPs and Names"]
    CheckAPIServer -->|Yes| CheckProxyCert{Proxy Client<br/>Valid?}
    
    GenAPIServer --> CopyAPIServer["Copy hash version to<br/>apiserver.crt/key"]
    CopyAPIServer --> CheckProxyCert
    
    CheckProxyCert -->|No| GenProxyCert["GenerateSignedCert<br/>proxy-client.crt/key<br/>Subject: aggregator"]
    CheckProxyCert -->|Yes| Return["Return cert paths"]
    
    GenProxyCert --> Return
```

**Sources**: [pkg/minikube/bootstrapper/certs.go:66-191](), [pkg/minikube/bootstrapper/certs.go:194-248](), [pkg/minikube/bootstrapper/certs.go:250-394]()

### Generation Logic

The `generateSharedCACerts()` function uses a file-based mutex to prevent concurrent writes:

```
Mutex spec: ~/.minikube/ca-certs
Timeout: 1 minute
```

Certificate validation uses the `isValid()` helper which checks:
- Certificate file exists and is readable
- Private key file exists and is readable  
- Certificate is not expired
- Certificate validity period is within expected range

**Sources**: [pkg/minikube/bootstrapper/certs.go:224-232](), [pkg/minikube/bootstrapper/certs.go:496-528]()

## Certificate Distribution

```mermaid
graph TB
    SetupCerts["SetupCerts<br/>certs.go:67"] --> PrepareXfer["Prepare Transfer List:<br/>- Shared CA certs<br/>- Profile certs (if CP)"]
    
    PrepareXfer --> CheckCP{Control Plane<br/>Node?}
    
    CheckCP -->|No| CreateAssets["Create File Assets<br/>for transfer"]
    CheckCP -->|Yes| CheckPrimary{Primary<br/>CP?}
    
    CheckPrimary -->|Yes| CreateKubeconfig["Generate kubeconfig<br/>for node at<br/>vmpath.GuestPersistentDir"]
    CheckPrimary -->|No| CopyCertsFromPCP["Copy certs from Primary CP:<br/>- sa.pub/key<br/>- front-proxy-ca.crt/key<br/>- etcd ca.crt/key"]
    
    CreateKubeconfig --> CreateAssets
    CopyCertsFromPCP --> CreateAssets
    
    CreateAssets --> CollectCA["collectCACerts<br/>Scan system CA directories"]
    
    CollectCA --> AddCAAssets["Add CA cert assets"]
    
    AddCAAssets --> CopyLoop["For each file asset"]
    
    CopyLoop --> CopyFile["cmd.Copy<br/>Transfer to guest"]
    
    CopyFile --> MoreFiles{More<br/>files?}
    MoreFiles -->|Yes| CopyLoop
    MoreFiles -->|No| InstallSymlinks["installCertSymlinks<br/>Create /etc/ssl/certs links"]
    
    InstallSymlinks --> RenewKubeadm["renewExpiredKubeadmCerts<br/>Check and renew if needed"]
    
    RenewKubeadm --> Complete["Complete"]
```

**Sources**: [pkg/minikube/bootstrapper/certs.go:66-191](), [pkg/minikube/bootstrapper/certs.go:126-150]()

### Certificate File Locations

| Location Type | Host Path | Guest Path | Purpose |
|--------------|-----------|------------|---------|
| Shared CA | `~/.minikube/ca.crt` | `/var/lib/minikube/certs/ca.crt` | Root CA certificate |
| Shared CA Key | `~/.minikube/ca.key` | `/var/lib/minikube/certs/ca.key` | Root CA private key |
| Proxy CA | `~/.minikube/proxy-client-ca.crt` | `/var/lib/minikube/certs/front-proxy-ca.crt` | Proxy client CA |
| Proxy CA Key | `~/.minikube/proxy-client-ca.key` | `/var/lib/minikube/certs/front-proxy-ca.key` | Proxy CA key |
| Client Cert | `~/.minikube/profiles/<profile>/client.crt` | N/A | Client authentication |
| Client Key | `~/.minikube/profiles/<profile>/client.key` | N/A | Client key |
| API Server Cert | `~/.minikube/profiles/<profile>/apiserver.crt` | `/var/lib/minikube/certs/apiserver.crt` | API server serving |
| API Server Key | `~/.minikube/profiles/<profile>/apiserver.key` | `/var/lib/minikube/certs/apiserver.key` | API server key |
| Proxy Client | `~/.minikube/profiles/<profile>/proxy-client.crt` | `/var/lib/minikube/certs/proxy-client.crt` | Aggregator proxy |
| Node Kubeconfig | N/A | `/var/lib/minikube/kubeconfig` | Control plane kubeconfig |

**Sources**: [pkg/minikube/bootstrapper/certs.go:199-204](), [pkg/minikube/bootstrapper/certs.go:302-343](), [pkg/minikube/constants/constants.go:146-147](), [pkg/minikube/constants/constants.go:220]()

### File Permissions

Certificates and keys use specific permissions for security:

```
ca.crt:              0644 (world-readable)
ca.key:              0600 (owner-only)
apiserver.crt:       0644 
apiserver.key:       0600
client.crt:          0644
client.key:          0600
proxy-client.crt:    0644
proxy-client.key:    0600
```

The `properPerms()` function determines appropriate permissions based on file extension.

**Sources**: [pkg/minikube/bootstrapper/certs.go:103-108](), [pkg/minikube/bootstrapper/certs.go:448-457]()

## Certificate Renewal and Validation

```mermaid
graph TB
    RenewCerts["renewExpiredKubeadmCerts<br/>certs.go:396"] --> CheckExists{apiserver-kubelet-client<br/>exists?}
    
    CheckExists -->|No| Skip["Skip renewal<br/>First start"]
    CheckExists -->|Yes| LoopCerts["For each cert:<br/>- apiserver-etcd-client<br/>- apiserver-kubelet-client<br/>- etcd-server<br/>- etcd-healthcheck-client<br/>- etcd-peer<br/>- front-proxy-client"]
    
    LoopCerts --> RunCheck["Run: kubeadm certs check-expiration"]
    
    RunCheck --> ParseOutput["Parse output for<br/>certificate validity"]
    
    ParseOutput --> CheckExpiry{Certificate<br/>expired?}
    
    CheckExpiry -->|Yes| SetFlag["expiredCerts = true"]
    CheckExpiry -->|No| NextCert{More<br/>certs?}
    
    SetFlag --> NextCert
    NextCert -->|Yes| LoopCerts
    NextCert -->|No| NeedRenewal{expiredCerts<br/>== true?}
    
    NeedRenewal -->|No| Complete["Complete"]
    NeedRenewal -->|Yes| OutputWarning["Output warning about<br/>expired certificates"]
    
    OutputWarning --> RunRenew["Run: kubeadm certs renew all"]
    
    RunRenew --> RestartStatic["Restart static pods:<br/>- kube-apiserver<br/>- kube-controller-manager<br/>- kube-scheduler<br/>- etcd"]
    
    RestartStatic --> Complete
```

**Sources**: [pkg/minikube/bootstrapper/certs.go:396-446]()

### Validation Process

The `isValid()` function validates certificates by:

1. Checking file existence and readability for cert and key
2. Parsing the X.509 certificate
3. Verifying `NotBefore` is in the past
4. Verifying `NotAfter` is in the future
5. Ensuring validity period is reasonable (not too short/long)

**Sources**: [pkg/minikube/bootstrapper/certs.go:496-528]()

### Expiration Configuration

Certificate expiration is configurable via the `--cert-expiration` flag:

```
Default: 26280h (3 years)
Configurable: any valid time.Duration
Storage: ClusterConfig.CertExpiration
```

**Sources**: [pkg/minikube/constants/constants.go:146-147](), [cmd/minikube/cmd/start_flags.go:206](), [pkg/minikube/config/types.go:90]()

## High Availability (HA) Considerations

```mermaid
graph LR
    subgraph "Primary Control Plane"
        PrimaryCerts["Certificate Generation:<br/>- SA keys<br/>- Front-proxy CA<br/>- Etcd CA"]
    end
    
    subgraph "Secondary Control Plane Nodes"
        PCPCmd["Primary CP Command Runner<br/>pcpCmd"] --> CopyOp["CopyFrom Operation"]
        
        CopyOp --> CopySA["Copy sa.pub/sa.key<br/>from /var/lib/minikube/certs"]
        CopyOp --> CopyProxy["Copy front-proxy-ca.crt/key<br/>from /var/lib/minikube/certs"]
        CopyOp --> CopyEtcd["Copy etcd ca.crt/key<br/>from /var/lib/minikube/certs/etcd"]
        
        CopySA --> Transfer["Transfer to Secondary"]
        CopyProxy --> Transfer
        CopyEtcd --> Transfer
    end
    
    PrimaryCerts --> PCPCmd
```

**Sources**: [pkg/minikube/bootstrapper/certs.go:125-150]()

### HA Certificate Flow

For secondary control plane nodes in HA clusters:

1. Primary control plane generates all CA certificates and keys
2. Secondary nodes skip CA generation
3. Essential certificates copied via `pcpCmd.CopyFrom()`:
   - `sa.pub` and `sa.key` (service account signing keys)
   - `front-proxy-ca.crt` and `front-proxy-ca.key`
   - `etcd/ca.crt` and `etcd/ca.key`
4. Secondary nodes generate their own node-specific certificates signed by copied CAs

This ensures consistent certificate authority across all control plane nodes while maintaining unique node certificates.

**Sources**: [pkg/minikube/bootstrapper/certs.go:125-150](), [pkg/minikube/node/start.go:173-176]()

## Integration with Kubeadm

```mermaid
sequenceDiagram
    participant Start as node.Start
    participant Setup as SetupCerts
    participant Kubeadm as kubeadm init
    participant Renew as renewExpiredKubeadmCerts
    
    Start->>Setup: Call SetupCerts
    Setup->>Setup: Generate CA certs
    Setup->>Setup: Generate profile certs
    Setup->>Setup: Copy certs to guest
    Setup->>Setup: Install CA symlinks
    
    Setup->>Renew: Check kubeadm certs
    
    alt Certs don't exist
        Renew-->>Setup: Skip (first start)
    else Certs exist and valid
        Renew-->>Setup: No action needed
    else Certs expired
        Renew->>Renew: Run kubeadm certs renew all
        Renew->>Renew: Restart static pods
        Renew-->>Setup: Complete
    end
    
    Setup-->>Start: Certs ready
    Start->>Kubeadm: Execute kubeadm init
    
    Note over Kubeadm: Uses certs from<br/>/var/lib/minikube/certs
    
    Kubeadm->>Kubeadm: Generate additional certs:<br/>- apiserver-kubelet-client<br/>- apiserver-etcd-client<br/>- etcd-server, etc.
    
    Kubeadm-->>Start: Complete
```

**Sources**: [pkg/minikube/bootstrapper/certs.go:66-191](), [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:174-300](), [pkg/minikube/node/start.go:173-176]()

### Kubeadm Certificate Commands

Minikube uses the following kubeadm certificate commands:

```bash
# Check expiration
kubeadm certs check-expiration

# Renew all certificates
kubeadm certs renew all

# Phase-specific initialization
kubeadm init phase certs all --config <config>
```

**Sources**: [pkg/minikube/bootstrapper/certs.go:405-442](), [pkg/minikube/bootstrapper/kubeadm/kubeadm.go:663-669]()

## Race Condition Prevention

Certificate generation uses a file-based mutex to prevent corruption when multiple minikube processes run concurrently:

```go
// Lock specification
hold := filepath.Join(globalPath, "ca-certs")
spec := lock.PathMutexSpec(hold)
spec.Timeout = 1 * time.Minute

// Acquire lock
releaser, err := mutex.Acquire(spec)
defer releaser.Release()
```

This ensures only one process generates or modifies shared CA certificates at a time. Profile-specific certificates don't require locking as they're unique per profile.

**Sources**: [pkg/minikube/bootstrapper/certs.go:224-232]()

## System CA Certificates

Minikube collects and installs system CA certificates from the host into the guest:

```go
// Collected from these locations:
/etc/ssl/certs/ca-certificates.crt          (Linux)
/usr/share/ca-certificates/                 (Linux)
/etc/pki/tls/certs/ca-bundle.crt           (RHEL/CentOS)
/etc/ssl/ca-bundle.pem                      (OpenSUSE)
```

The `collectCACerts()` function scans for CA bundles and copies them to the guest, creating symlinks in `/etc/ssl/certs/` for system-wide trust.

**Sources**: [pkg/minikube/bootstrapper/certs.go:110-123](), [pkg/minikube/bootstrapper/certs.go:459-494]()

---

# Page: Profile and Configuration Management

# Profile and Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/minikube/cmd/start.go](cmd/minikube/cmd/start.go)
- [cmd/minikube/cmd/start_flags.go](cmd/minikube/cmd/start_flags.go)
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

This document explains the structure and persistence mechanisms for minikube cluster configurations. It covers the `ClusterConfig` data structure, how configurations are persisted as profiles, and how minikube supports multiple independent clusters. Understanding these concepts is essential for comprehending how minikube manages cluster state and enables multi-cluster workflows.

For information about how these configurations are used during cluster startup, see page 2.1. For driver-specific configuration, see page 3.

## ClusterConfig Structure

The `ClusterConfig` struct is the core data structure that defines a minikube cluster. It contains all configuration parameters needed to provision, start, and manage a Kubernetes cluster.

### Core Structure

```mermaid
classDiagram
    class ClusterConfig {
        +string Name
        +string Driver
        +int Memory
        +int CPUs
        +int DiskSize
        +string MinikubeISO
        +string KicBaseImage
        +int APIServerPort
        +[]Node Nodes
        +KubernetesConfig KubernetesConfig
        +map[string]bool Addons
        +bool KeepContext
        +bool EmbedCerts
        +time.Duration StartHostTimeout
        +time.Duration CertExpiration
    }
    
    class KubernetesConfig {
        +string KubernetesVersion
        +string ClusterName
        +string Namespace
        +string APIServerHAVIP
        +string APIServerName
        +[]string APIServerNames
        +[]net.IP APIServerIPs
        +string DNSDomain
        +string ContainerRuntime
        +string CRISocket
        +string NetworkPlugin
        +string ServiceCIDR
        +string ImageRepository
        +string CNI
        +ExtraOptionSlice ExtraOptions
    }
    
    class Node {
        +string Name
        +string IP
        +int Port
        +string KubernetesVersion
        +string ContainerRuntime
        +bool ControlPlane
        +bool Worker
    }
    
    ClusterConfig "1" *-- "1" KubernetesConfig : contains
    ClusterConfig "1" *-- "1..*" Node : contains
```

Sources: [pkg/minikube/config/types.go:35-112](), [pkg/minikube/config/types.go:114-140](), [pkg/minikube/config/types.go:142-151]()

### ClusterConfig Fields

The `ClusterConfig` struct contains configuration organized into several categories:

**Identity and Core Settings:**
- `Name`: Cluster/profile name
- `Driver`: Driver name (docker, kvm2, hyperkit, etc.)
- `KeepContext`: Whether to preserve kubectl context
- `EmbedCerts`: Whether to embed certificates in kubeconfig

**Resource Allocation:**
- `Memory`: RAM in MB
- `CPUs`: Number of CPUs
- `DiskSize`: Disk size in MB
- `ExtraDisks`: Number of additional disks

**Driver-Specific Configuration:**
- `MinikubeISO`: ISO URL for VM drivers
- `KicBaseImage`: Base image for container drivers (docker/podman)
- `HyperkitVpnKitSock`, `HyperkitVSockPorts`: Hyperkit-specific
- `KVMNetwork`, `KVMQemuURI`, `KVMGPU`: KVM-specific
- `HypervVirtualSwitch`, `HypervUseExternalSwitch`: Hyper-V-specific
- `SSHIPAddress`, `SSHUser`, `SSHKey`, `SSHPort`: SSH driver-specific

**Network Configuration:**
- `APIServerPort`: API server port (default 8443)
- `Network`: Network name for docker/podman drivers
- `Subnet`: Subnet for docker/podman drivers
- `ExposedPorts`: Port mappings for docker/podman
- `ListenAddress`: Listen address for docker/podman

**Cluster Features:**
- `Nodes`: Array of Node configurations
- `Addons`: Map of enabled addons
- `VerifyComponents`: Components to verify at startup
- `MultiNodeRequested`: Whether multi-node was requested

**Storage and Mounting:**
- `ContainerVolumeMounts`: Volume mounts for container drivers
- `MountString`, `Mount9PVersion`, `MountGID`, etc.: Mount configuration

**Registry and Image Configuration:**
- `InsecureRegistry`: Insecure registries
- `RegistryMirror`: Registry mirrors
- `CustomAddonImages`: Custom images for addons
- `CustomAddonRegistries`: Custom registries for addons
- `BinaryMirror`: Mirror for Kubernetes binaries

**Optimization and Behavior:**
- `DisableOptimizations`: Disable local optimizations
- `DisableMetrics`: Disable metrics reporting
- `CertExpiration`: Certificate expiration duration
- `AutoPauseInterval`: Auto-pause interval

Sources: [pkg/minikube/config/types.go:35-112]()

### KubernetesConfig Structure

The `KubernetesConfig` embedded within `ClusterConfig` defines Kubernetes-specific configuration:

| Field | Type | Description |
|-------|------|-------------|
| `KubernetesVersion` | string | Kubernetes version (e.g., "v1.28.0") |
| `ClusterName` | string | Cluster name in Kubernetes |
| `Namespace` | string | Default namespace |
| `APIServerHAVIP` | string | HA virtual IP for multi-control-plane |
| `APIServerName` | string | API server hostname |
| `APIServerNames` | []string | Additional API server hostnames |
| `APIServerIPs` | []net.IP | Additional API server IPs |
| `DNSDomain` | string | Cluster DNS domain (default: cluster.local) |
| `ContainerRuntime` | string | Runtime: docker, containerd, crio |
| `CRISocket` | string | CRI socket path |
| `NetworkPlugin` | string | Deprecated, use CNI |
| `CNI` | string | CNI plugin to use |
| `FeatureGates` | string | Kubernetes feature gates |
| `ServiceCIDR` | string | Service IP range (default: 10.96.0.0/12) |
| `ImageRepository` | string | Image repository override |
| `ExtraOptions` | ExtraOptionSlice | Additional kubeadm options |

Sources: [pkg/minikube/config/types.go:114-140]()

### Node Structure

Each node in a cluster is represented by the `Node` struct:

| Field | Type | Description |
|-------|------|-------------|
| `Name` | string | Node name |
| `IP` | string | Node IP address |
| `Port` | int | API server port for this node |
| `KubernetesVersion` | string | Kubernetes version for this node |
| `ContainerRuntime` | string | Container runtime for this node |
| `ControlPlane` | bool | Whether this is a control-plane node |
| `Worker` | bool | Whether this is a worker node |

Multi-node clusters can have multiple control-plane nodes (HA configuration) and worker nodes.

Sources: [pkg/minikube/config/types.go:142-151]()

## Profile Persistence

### Storage Architecture

Profiles are persisted as JSON files in a well-defined directory structure under `$HOME/.minikube/`:

```mermaid
graph TB
    root["$HOME/.minikube/"]
    
    root --> profiles["profiles/"]
    root --> machines["machines/"]
    root --> certs["ca.crt, ca.key"]
    root --> cache["cache/"]
    
    profiles --> profile1["profile-name/"]
    profiles --> profile2["another-profile/"]
    
    profile1 --> config1["config.json<br/>(ClusterConfig)"]
    profile1 --> client1["client.crt/key"]
    profile1 --> apiserver1["apiserver.crt/key"]
    
    profile2 --> config2["config.json"]
    
    machines --> machine1["profile-name/"]
    machines --> machine2["another-profile/"]
    
    machine1 --> libmachine1["config.json<br/>(libmachine)"]
    machine1 --> id_rsa1["id_rsa"]
    
    machine2 --> libmachine2["config.json"]
```

**Directory Structure:**
- `profiles/<profile-name>/config.json`: Serialized `ClusterConfig`
- `profiles/<profile-name>/*.crt/*.key`: Profile-specific certificates
- `machines/<profile-name>/`: libmachine driver state
- Root-level `ca.crt`/`ca.key`: Shared CA certificates across profiles

Sources: [pkg/minikube/localpath/localpath.go:45-91]()

### Configuration Persistence Functions

**Profile struct:**
```go
type Profile struct {
    Name              string
    Status            string
    Config            *ClusterConfig
    Active            bool
    ActiveKubeContext bool
}
```

**Key Functions:**

| Function | File | Purpose |
|----------|------|---------|
| `config.SaveProfile()` | pkg/minikube/config/profile.go | Saves ClusterConfig to `profiles/<name>/config.json` |
| `config.Load()` | pkg/minikube/config/profile.go | Loads ClusterConfig from disk |
| `config.Write()` | pkg/minikube/config/profile.go | Atomic write of config (save + rename) |
| `config.LoadProfile()` | pkg/minikube/config/profile.go | Loads Profile with status info |
| `config.ListProfiles()` | pkg/minikube/config/profile.go | Lists all profiles in profiles directory |

Sources: [pkg/minikube/config/profile.go:26-33](), [pkg/minikube/config/profile.go:136-172]()

### Configuration Loading Flow

```mermaid
sequenceDiagram
    participant Start as minikube start
    participant Config as config.Load()
    participant FS as Filesystem
    participant Validation as Validation
    
    Start->>Config: Load("profile-name")
    Config->>FS: Read profiles/profile-name/config.json
    
    alt Config exists
        FS->>Config: JSON data
        Config->>Config: json.Unmarshal() to ClusterConfig
        Config->>Validation: Validate config
        Validation->>Config: Valid
        Config->>Start: *ClusterConfig
    else Config not found
        FS->>Config: File not found
        Config->>Start: ErrNotExist
    else Permission denied
        FS->>Config: Permission error
        Config->>Start: ErrPermissionDenied
    end
```

Sources: [pkg/minikube/config/profile.go:224-266]()

### Configuration Writing

The `config.Write()` function performs atomic writes to prevent corruption:

1. Marshal `ClusterConfig` to JSON
2. Write to temporary file `config.json.tmp`
3. Atomically rename to `config.json`

This ensures that configuration is never partially written.

Sources: [pkg/minikube/config/profile.go:183-222]()

## Configuration Generation

### Configuration Creation During Start

When `minikube start` is invoked, configuration is generated through `generateClusterConfig()`:

```mermaid
flowchart TD
    start["minikube start"]
    exists{"Config exists?"}
    load["config.Load(profile)"]
    generate["generateClusterConfig()"]
    update["updateExistingConfigFromFlags()"]
    validate["validateFlags()"]
    save["config.Write()"]
    provision["node.Provision()"]
    
    start --> exists
    exists -->|"Yes"| load
    exists -->|"No"| generate
    load --> update
    generate --> validate
    update --> validate
    validate --> save
    save --> provision
```

**Configuration Generation Steps:**

1. **Check for existing config**: Call `config.Load(profileName)`
2. **Generate new config** (if not exists): `generateClusterConfig()`
   - Parse command-line flags
   - Set resource defaults (CPU, memory, disk)
   - Configure driver-specific settings
   - Initialize `KubernetesConfig`
   - Create initial `Node` entry
3. **Update existing config** (if exists): `updateExistingConfigFromFlags()`
   - Merge flag values with existing config
   - Validate no incompatible changes
4. **Validate configuration**: Driver compatibility, resource requirements
5. **Save to disk**: `config.Write(profileName, clusterConfig)`

Sources: [cmd/minikube/cmd/start.go:1377-1750]()

### generateClusterConfig Function

The `generateClusterConfig()` function constructs a new `ClusterConfig` from command-line flags and defaults:

**Key operations:**
- Memory/CPU/Disk size parsing and validation
- Driver selection and validation
- Kubernetes version resolution
- Network configuration (CIDR, DNS domain, service CIDR)
- Container runtime selection
- CNI configuration
- Addon selection
- Node initialization

Example node creation:
```go
n := config.Node{
    Name:              name,
    Port:              apiServerPort,
    KubernetesVersion: kubernetesVersion,
    ContainerRuntime:  containerRuntime,
    ControlPlane:      true,
    Worker:            !viper.GetBool(ha),
}
```

Sources: [cmd/minikube/cmd/start.go:1377-1750]()

## Multi-Cluster Support

### Profile Isolation

Each profile represents a completely isolated cluster with its own:

- **Compute resources**: Separate VM or container
- **Network**: Independent IP address and networking
- **Storage**: Separate disk images and persistent volumes
- **Configuration**: Independent `ClusterConfig` and `KubernetesConfig`
- **Certificates**: Profile-specific TLS certificates
- **Kubeconfig context**: Separate kubectl context

```mermaid
graph TB
    subgraph "Profile: dev-cluster"
        dev_config["ClusterConfig<br/>Name: dev-cluster"]
        dev_node1["Node: dev-cluster<br/>IP: 192.168.49.2"]
        dev_context["kubectl context:<br/>dev-cluster"]
    end
    
    subgraph "Profile: staging"
        staging_config["ClusterConfig<br/>Name: staging"]
        staging_node1["Node: staging<br/>IP: 192.168.49.3"]
        staging_context["kubectl context:<br/>staging"]
    end
    
    subgraph "Profile: prod-test"
        prod_config["ClusterConfig<br/>Name: prod-test"]
        prod_node1["Node: prod-test-m01<br/>IP: 192.168.49.4<br/>ControlPlane: true"]
        prod_node2["Node: prod-test-m02<br/>IP: 192.168.49.5<br/>ControlPlane: true"]
        prod_node3["Node: prod-test-m03<br/>IP: 192.168.49.6<br/>Worker: true"]
        prod_context["kubectl context:<br/>prod-test"]
    end
```

Sources: [pkg/minikube/config/types.go:35-112]()

### Machine Name Resolution

For each node in a profile, minikube generates a machine name used by libmachine:

**Function: `config.MachineName()`**

```go
func MachineName(cc ClusterConfig, n Node) string {
    if n.Name == "" {
        return cc.Name  // Primary node
    }
    return fmt.Sprintf("%s-%s", cc.Name, n.Name)
}
```

**Examples:**
- Single-node cluster: profile `dev` → machine name `dev`
- Multi-node cluster: profile `prod` with nodes `m01`, `m02` → machine names `prod-m01`, `prod-m02`

Sources: [pkg/minikube/config/profile.go:338-346]()

### Profile Listing and Discovery

The `config.ListProfiles()` function discovers all profiles by scanning the profiles directory:

**Process:**
1. Read `$HOME/.minikube/profiles/` directory
2. For each subdirectory, attempt to load `config.json`
3. Validate loaded configuration
4. Return valid and invalid profiles separately

```mermaid
flowchart TD
    scan["Scan profiles directory"]
    iterate["For each subdirectory"]
    load["Load config.json"]
    validate{"Valid config?"}
    addValid["Add to valid profiles"]
    addInvalid["Add to invalid profiles"]
    return["Return ProfileList"]
    
    scan --> iterate
    iterate --> load
    load --> validate
    validate -->|"Yes"| addValid
    validate -->|"No"| addInvalid
    addValid --> iterate
    addInvalid --> iterate
    iterate --> return
```

**Profile Validation:**
- Config must not be nil
- Driver must be specified
- All nodes must have Kubernetes version

Sources: [pkg/minikube/config/profile.go:64-78](), [pkg/minikube/config/profile.go:298-343]()

## Multi-Node Configuration

### Node Array Structure

The `Nodes` field in `ClusterConfig` is an array that supports multiple nodes within a single cluster:

```go
type ClusterConfig struct {
    // ... other fields ...
    Nodes []Node
}

type Node struct {
    Name              string  // Node name (e.g., "m02", "worker-1")
    IP                string  // Node IP address
    Port              int     // API server port for this node
    KubernetesVersion string  // Can vary per node
    ContainerRuntime  string  // Can vary per node
    ControlPlane      bool    // Is this a control-plane node?
    Worker            bool    // Is this a worker node?
}
```

**Node Roles:**
- **Control-plane only**: `ControlPlane: true, Worker: false`
- **Worker only**: `ControlPlane: false, Worker: true`
- **Both** (single-node cluster): `ControlPlane: true, Worker: true`

Sources: [pkg/minikube/config/types.go:142-151]()

### Adding Nodes

During cluster initialization, the primary node is added first. Additional nodes are added via `node.Add()`:

```mermaid
sequenceDiagram
    participant Start as minikube start --nodes=3
    participant Config as ClusterConfig
    participant Provision as node.Provision()
    participant Add as node.Add()
    
    Start->>Config: Create initial node (m01)
    Start->>Provision: Provision primary control-plane
    
    loop For each additional node
        Start->>Config: Create Node struct
        Start->>Add: node.Add(cfg, node)
        Add->>Provision: Provision node
        Add->>Add: Join to cluster (kubeadm join)
    end
```

When adding nodes, the `Node` struct is created with:
- Auto-generated name: `node.Name(index)` (e.g., "m02", "m03")
- Same Kubernetes version as cluster
- Same container runtime as cluster
- Role determined by index and `--ha` flag

Sources: [cmd/minikube/cmd/start.go:503-526](), [pkg/minikube/node/start.go:370-408]()

### High Availability (HA) Configuration

When `--ha` flag is used, minikube creates a multi-control-plane cluster:

**HA Cluster Configuration:**
1. Creates 3 control-plane nodes minimum
2. Configures `APIServerHAVIP` (virtual IP for load balancing)
3. All control-plane nodes are also marked as workers
4. Uses the last available IP from subnet as HA VIP

```go
if config.IsHA(*starter.Cfg) {
    n, err := network.Inspect(starter.Node.IP)
    starter.Cfg.KubernetesConfig.APIServerHAVIP = n.ClientMax
}
```

**Helper Functions:**
- `config.IsHA(cc ClusterConfig) bool`: Returns true if cluster has multiple control-plane nodes
- `config.IsPrimaryControlPlane(cc ClusterConfig, n Node) bool`: Checks if node is the first control-plane
- `config.ControlPlanes(cc ClusterConfig) []Node`: Returns all control-plane nodes
- `config.ControlPlane(cc ClusterConfig) (Node, error)`: Returns the first available control-plane node

Sources: [pkg/minikube/node/start.go:283-290](), [pkg/minikube/config/profile.go:348-395]()

### Node Naming Convention

**Function: `node.Name(index int) string`**

Generates node names based on index:
- Index 1: Empty string (primary node, uses profile name)
- Index 2+: "m02", "m03", "m04", etc.

Example for profile "production" with 3 nodes:
- Node 1: machine name = "production" (primary)
- Node 2: machine name = "production-m02"
- Node 3: machine name = "production-m03"

Sources: [pkg/minikube/node/name.go:22-31]()

## Profile Validation

### Name Validation

Profile names must satisfy `ProfileNameValid()`:

**Rules:**
- Length > 1
- Match DNS label pattern: `^[a-zA-Z0-9]([a-zA-Z0-9-]*[a-zA-Z0-9])?$`
- Not a reserved keyword: `start`, `stop`, `status`, `delete`, `config`, `open`, `profile`, `addons`, `cache`, `logs`

```go
var profileNameRegex = regexp.MustCompile(`^[a-zA-Z0-9]([a-zA-Z0-9-]*[a-zA-Z0-9])?$`)
var reservedProfileNames = [...]string{
    "start", "stop", "status", "delete", "config",
    "open", "profile", "addons", "cache", "logs",
}
```

Sources: [pkg/minikube/config/profile.go:80-98](), [cmd/minikube/cmd/start.go:191-194]()

### Configuration Validity

A profile configuration is valid when:
1. `ClusterConfig` is not nil
2. `Driver` field is set
3. All nodes have `KubernetesVersion` set

The `Profile.IsValid()` method checks these conditions:

```go
func (p *Profile) IsValid() bool {
    return p.Config != nil && 
           p.Config.Driver != "" && 
           allNodesHaveVersion(p.Config.Nodes)
}
```

Invalid profiles are detected during profile listing and should be deleted.

Sources: [pkg/minikube/config/profile.go:64-78]()

## Integration with Other Systems

### Kubeconfig Integration

Profiles are integrated with kubeconfig management:

1. When setting a profile, the kubeconfig context is updated (unless `--keep-context` was set)
2. When stopping a profile, the kubeconfig context is deactivated (unless `--keep-context-active` is set)
3. When deleting a profile, the kubeconfig context is removed

Sources: [cmd/minikube/cmd/config/profile.go:90-97](), [cmd/minikube/cmd/stop.go:148-152](), [cmd/minikube/cmd/delete.go:458-466]()

### Mount Command Integration

The mount system integrates with profiles to ensure that mount processes are properly tracked and managed:

1. Mount processes record their PIDs in the profile directory
2. When stopping or deleting a profile, these processes are killed
3. Each profile maintains its own mount processes

Sources: [cmd/minikube/cmd/mount.go:284-338](), [cmd/minikube/cmd/delete.go:593-727]()

## Best Practices

1. **Use meaningful profile names** that indicate the purpose of each cluster
2. **Clean up unused profiles** with `minikube delete -p <profile-name>` to free resources
3. **Use the same driver** across profiles for consistency (though not required)
4. **Check profile status** with `minikube profile list` before operations
5. **Use the `--keep-context` flag** when starting profiles if you want to maintain your current kubectl context

## Troubleshooting

Common issues with profiles include:

1. **Invalid profiles** - Detected by `minikube profile list` and can be cleaned with `minikube delete`
2. **Profile name conflicts** - Ensure profile names are unique and follow naming rules
3. **Missing contexts** - If kubeconfig is out of sync, use `minikube update-context` to fix it

For persistent issues with a profile, try:
```
minikube delete -p <profile-name> --purge
```
followed by recreating the profile.

Sources: [cmd/minikube/cmd/delete.go:486-493](), [cmd/minikube/cmd/update-context.go:30-56]()

---

# Page: Driver Architecture

# Driver Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/minikube/cmd/start.go](cmd/minikube/cmd/start.go)
- [cmd/minikube/cmd/start_flags.go](cmd/minikube/cmd/start_flags.go)
- [pkg/drivers/kic/kic.go](pkg/drivers/kic/kic.go)
- [pkg/drivers/kic/oci/cli_runner.go](pkg/drivers/kic/oci/cli_runner.go)
- [pkg/drivers/kic/oci/info.go](pkg/drivers/kic/oci/info.go)
- [pkg/drivers/kic/oci/info_test.go](pkg/drivers/kic/oci/info_test.go)
- [pkg/drivers/kic/oci/network.go](pkg/drivers/kic/oci/network.go)
- [pkg/drivers/kic/oci/oci.go](pkg/drivers/kic/oci/oci.go)
- [pkg/drivers/kic/oci/types.go](pkg/drivers/kic/oci/types.go)
- [pkg/drivers/kic/oci/volumes.go](pkg/drivers/kic/oci/volumes.go)
- [pkg/drivers/none/none.go](pkg/drivers/none/none.go)
- [pkg/minikube/bootstrapper/bootstrapper.go](pkg/minikube/bootstrapper/bootstrapper.go)
- [pkg/minikube/bootstrapper/certs.go](pkg/minikube/bootstrapper/certs.go)
- [pkg/minikube/bootstrapper/certs_test.go](pkg/minikube/bootstrapper/certs_test.go)
- [pkg/minikube/bootstrapper/kubeadm/kubeadm.go](pkg/minikube/bootstrapper/kubeadm/kubeadm.go)
- [pkg/minikube/cluster/cluster.go](pkg/minikube/cluster/cluster.go)
- [pkg/minikube/config/types.go](pkg/minikube/config/types.go)
- [pkg/minikube/constants/constants.go](pkg/minikube/constants/constants.go)
- [pkg/minikube/machine/cluster_test.go](pkg/minikube/machine/cluster_test.go)
- [pkg/minikube/machine/delete.go](pkg/minikube/machine/delete.go)
- [pkg/minikube/machine/fix.go](pkg/minikube/machine/fix.go)
- [pkg/minikube/machine/info.go](pkg/minikube/machine/info.go)
- [pkg/minikube/machine/start.go](pkg/minikube/machine/start.go)
- [pkg/minikube/machine/stop.go](pkg/minikube/machine/stop.go)
- [pkg/minikube/node/config.go](pkg/minikube/node/config.go)
- [pkg/minikube/node/start.go](pkg/minikube/node/start.go)
- [pkg/minikube/registry/drvs/docker/docker.go](pkg/minikube/registry/drvs/docker/docker.go)
- [pkg/minikube/registry/drvs/docker/docker_test.go](pkg/minikube/registry/drvs/docker/docker_test.go)
- [pkg/minikube/registry/registry.go](pkg/minikube/registry/registry.go)
- [pkg/minikube/registry/registry_test.go](pkg/minikube/registry/registry_test.go)
- [pkg/util/constants.go](pkg/util/constants.go)

</details>



## Purpose and Scope

The driver architecture in minikube provides an abstraction layer that enables minikube to run Kubernetes clusters across diverse virtualization and containerization platforms. This system allows minikube to support multiple backends—including Docker, Podman, KVM, VirtualBox, Hyperkit, and bare metal—through a unified interface.

This page covers the driver abstraction system, driver registration, selection mechanisms, and the implementation of different driver types. For information about container runtime management within drivers, see [Container Runtime Management](#4). For details on cluster lifecycle management that uses drivers, see [Cluster Lifecycle Management](#2).

## Driver Abstraction Overview

The driver system is built on a layered architecture that separates platform-specific implementations from the core cluster provisioning logic:

```mermaid
graph TB
    subgraph "CLI Layer"
        StartCmd["minikube start command"]
    end
    
    subgraph "Driver Selection Layer"
        DriverRegistry["Driver Registry<br/>pkg/minikube/registry"]
        SelectDriver["selectDriver()<br/>cmd/minikube/cmd/start.go"]
        AutoDetect["Auto-detection Logic"]
    end
    
    subgraph "Driver Interface"
        BaseDriver["drivers.Driver Interface<br/>- Create()<br/>- Start()<br/>- Stop()<br/>- Kill()<br/>- Remove()<br/>- GetState()"]
    end
    
    subgraph "Driver Implementations"
        KICDriver["KIC Driver<br/>pkg/drivers/kic/kic.go<br/>Docker/Podman"]
        VMDrivers["VM Drivers<br/>KVM, VirtualBox, Hyperkit, etc."]
        NoneDriver["None Driver<br/>pkg/drivers/none/none.go<br/>Bare Metal"]
    end
    
    subgraph "Platform Layer"
        OCI["OCI Operations<br/>pkg/drivers/kic/oci"]
        Libmachine["libmachine API<br/>VM provisioning"]
        LocalExec["Local Execution<br/>Direct host commands"]
    end
    
    StartCmd --> SelectDriver
    SelectDriver --> DriverRegistry
    SelectDriver --> AutoDetect
    DriverRegistry --> BaseDriver
    BaseDriver --> KICDriver
    BaseDriver --> VMDrivers
    BaseDriver --> NoneDriver
    KICDriver --> OCI
    VMDrivers --> Libmachine
    NoneDriver --> LocalExec
```

**Sources:** [cmd/minikube/cmd/start.go:710-816](), [pkg/minikube/registry/registry.go](), [pkg/drivers/kic/kic.go:52-74]()

## Driver Registry System

Drivers register themselves with the registry during package initialization, providing metadata about their capabilities, priority, and platform compatibility.

### Registry Structure

The registry maintains a map of available drivers and their definitions:

```mermaid
graph LR
    subgraph "Registry Components"
        DriverDef["DriverDef<br/>- Name<br/>- Config func<br/>- Init func<br/>- Status func<br/>- Default bool<br/>- Priority"]
        GlobalRegistry["Global registry map<br/>map[string]DriverDef"]
    end
    
    subgraph "Driver Initialization"
        DockerInit["docker.init()<br/>registry.Register()"]
        PodmanInit["podman.init()"]
        KVMInit["kvm2.init()"]
        OtherInit["Other driver init()"]
    end
    
    subgraph "Registry Operations"
        RegisterOp["Register(DriverDef)"]
        DriverOp["Driver(name) DriverDef"]
        ListOp["List() []DriverDef"]
        StatusOp["Status(name) State"]
    end
    
    DockerInit --> RegisterOp
    PodmanInit --> RegisterOp
    KVMInit --> RegisterOp
    OtherInit --> RegisterOp
    RegisterOp --> GlobalRegistry
    GlobalRegistry --> DriverOp
    GlobalRegistry --> ListOp
    GlobalRegistry --> StatusOp
```

**Sources:** [pkg/minikube/registry/registry.go:1-134](), [pkg/minikube/registry/drvs/docker/docker.go:49-60]()

### Driver Definition

Each driver provides a `DriverDef` structure that contains:

| Field | Type | Purpose |
|-------|------|---------|
| `Name` | string | Unique driver identifier (e.g., "docker", "kvm2") |
| `Config` | func | Generates driver-specific configuration |
| `Init` | func | Creates a driver instance |
| `Status` | func | Checks driver availability and health |
| `Default` | bool | Whether driver is available by default |
| `Priority` | registry.Priority | Driver selection priority |

Priority levels determine auto-selection order:
- `registry.HighlyPreferred` - First choice (e.g., Docker on Linux)
- `registry.Preferred` - Good default choice
- `registry.Default` - Available but not preferred
- `registry.Discouraged` - Use only if specified
- `registry.Obsolete` - Deprecated

**Sources:** [pkg/minikube/registry/registry.go:35-77]()

## Driver Selection Logic

Driver selection occurs in three stages: explicit selection, existing profile detection, or automatic detection.

```mermaid
graph TD
    Start["minikube start"] --> CheckExisting{"Existing<br/>Cluster?"}
    CheckExisting -->|Yes| UseExisting["Use existing driver<br/>hostDriver()"]
    CheckExisting -->|No| CheckFlag{"--driver<br/>flag set?"}
    
    CheckFlag -->|Yes| ValidateDriver["Validate specified driver<br/>driver.Status()"]
    CheckFlag -->|No| AutoSelect["Auto-select driver<br/>driver.Suggest()"]
    
    ValidateDriver --> CheckHealth{"Driver<br/>healthy?"}
    CheckHealth -->|Yes| UseDriver["Use specified driver"]
    CheckHealth -->|No| ExitError["Exit with error<br/>(unless --force)"]
    
    AutoSelect --> GetChoices["Get available drivers<br/>driver.Choices()"]
    GetChoices --> Suggest["Rank by priority and health<br/>driver.Suggest()"]
    Suggest --> CheckPick{"Valid<br/>driver found?"}
    CheckPick -->|Yes| UsePick["Use auto-selected driver"]
    CheckPick -->|No| ShowRejects["Show rejection reasons<br/>and suggestions"]
    
    ShowRejects --> ExitNoDriver["Exit: no driver detected"]
    
    UseExisting --> Provision["Provision machine"]
    UseDriver --> Provision
    UsePick --> Provision
```

**Sources:** [cmd/minikube/cmd/start.go:710-816](), [cmd/minikube/cmd/start.go:867-921]()

### Driver Selection Algorithm

The `selectDriver` function implements the selection logic:

1. **Check existing profile**: If cluster exists, use its driver
2. **Check explicit flags**: Use `--driver` or deprecated `--vm-driver` flag
3. **Auto-detect**: Evaluate all registered drivers

The auto-detection process ([cmd/minikube/cmd/start.go:753-815]()):
- Calls `driver.Choices()` to get all drivers for the current OS
- Invokes `driver.Suggest()` to rank drivers by:
  - Priority level
  - Installation status
  - Health/availability
  - User preferences (e.g., `--vm` flag)
- Returns the highest-ranked healthy driver

**Sources:** [cmd/minikube/cmd/start.go:710-816]()

### Driver Validation

Before using a driver, minikube validates it through the `validateDriver` function ([cmd/minikube/cmd/start.go:923-993]()):

| Validation Check | Purpose |
|------------------|---------|
| Platform support | Verify driver works on current OS/arch |
| Installation | Check if driver binary is installed |
| Health | Ensure driver daemon is running |
| Version | Validate minimum version requirements |
| Compatibility | Check for known issues |

**Sources:** [cmd/minikube/cmd/start.go:923-993](), [pkg/minikube/registry/drvs/docker/docker.go:99-149]()

## KIC (Kubernetes in Container) Drivers

KIC drivers run Kubernetes inside containers using Docker or Podman. This approach provides fast startup times and doesn't require VM overhead.

### KIC Driver Architecture

```mermaid
graph TB
    subgraph "KIC Driver Layer"
        Driver["Driver struct<br/>pkg/drivers/kic/kic.go"]
        Config["Config struct<br/>- MachineName<br/>- ImageDigest<br/>- CPU/Memory<br/>- Mounts<br/>- OCIBinary"]
    end
    
    subgraph "OCI Abstraction Layer"
        OCIModule["oci package<br/>pkg/drivers/kic/oci"]
        CreateParams["CreateParams"]
        NetworkOps["Network operations"]
        VolumeOps["Volume operations"]
        ContainerOps["Container operations"]
    end
    
    subgraph "OCI Binary Execution"
        DockerCLI["docker CLI"]
        PodmanCLI["podman CLI"]
    end
    
    subgraph "Container Infrastructure"
        Network["Docker/Podman network"]
        Volume["Persistent volume"]
        Container["kicbase container<br/>- Privileged<br/>- systemd<br/>- containerd/docker/crio"]
    end
    
    Driver --> Config
    Driver --> OCIModule
    OCIModule --> CreateParams
    OCIModule --> NetworkOps
    OCIModule --> VolumeOps
    OCIModule --> ContainerOps
    NetworkOps --> DockerCLI
    NetworkOps --> PodmanCLI
    VolumeOps --> DockerCLI
    VolumeOps --> PodmanCLI
    ContainerOps --> DockerCLI
    ContainerOps --> PodmanCLI
    DockerCLI --> Network
    DockerCLI --> Volume
    DockerCLI --> Container
    PodmanCLI --> Network
    PodmanCLI --> Volume
    PodmanCLI --> Container
```

**Sources:** [pkg/drivers/kic/kic.go:52-74](), [pkg/drivers/kic/oci/oci.go:97-109]()

### KIC Container Lifecycle

The KIC driver implements the following lifecycle operations:

#### Create Operation

The `Create()` method ([pkg/drivers/kic/kic.go:77-220]()):

1. **Network Setup**: Creates or joins a dedicated network
2. **IP Assignment**: Calculates static IP for the container
3. **Volume Creation**: Creates persistent volume via `PrepareContainerNode()`
4. **Preload Extraction**: Extracts preloaded Kubernetes images (if available)
5. **Container Creation**: Runs `CreateContainerNode()` with proper parameters
6. **SSH Setup**: Generates and copies SSH keys via `prepareSSH()`

```mermaid
graph TD
    Create["Driver.Create()"] --> Network["CreateNetwork()<br/>oci/network.go"]
    Network --> CalcIP["Calculate static IP<br/>based on node index"]
    CalcIP --> PrepareNode["PrepareContainerNode()<br/>- Create volume<br/>- Setup sidecar"]
    PrepareNode --> ExtractPreload["Extract preload tarball<br/>(if exists)"]
    ExtractPreload --> CreateContainer["CreateContainerNode()<br/>- Set privileges<br/>- Mount volumes<br/>- Configure resources"]
    CreateContainer --> PrepareSSH["prepareSSH()<br/>- Generate keys<br/>- Copy to container"]
```

**Sources:** [pkg/drivers/kic/kic.go:77-220](), [pkg/drivers/kic/oci/oci.go:97-109](), [pkg/drivers/kic/oci/oci.go:150-290]()

#### Container Creation Parameters

The `CreateContainerNode()` function ([pkg/drivers/kic/oci/oci.go:150-290]()) configures containers with:

| Parameter | Purpose |
|-----------|---------|
| `--privileged` | Required for running containers within container |
| `--security-opt seccomp=unconfined` | Disable seccomp for compatibility |
| `--tmpfs /tmp` and `--tmpfs /run` | Writable temp directories |
| `-v /lib/modules:ro` | Kernel modules access |
| `--memory` and `--cpus` | Resource limits |
| `--network` and `--ip` | Network configuration |
| Port mappings | Expose API server, SSH, Docker daemon ports |

**Sources:** [pkg/drivers/kic/oci/oci.go:150-290]()

#### Start Operation

The `Start()` method ([pkg/drivers/kic/kic.go:414-449]()) handles container restart:

1. Calls `oci.StartContainer()` to start stopped container
2. Waits for container to reach running state with retry logic
3. Verifies SSH connectivity
4. Returns container IP and state

**Sources:** [pkg/drivers/kic/kic.go:414-449]()

### OCI Layer Implementation

The OCI package provides a unified interface for Docker and Podman operations:

```mermaid
graph LR
    subgraph "OCI Operations"
        CreateContainer["CreateContainer()"]
        StartContainer["StartContainer()"]
        StopContainer["StopContainer()"]
        DeleteContainer["DeleteContainer()"]
        ContainerStatus["ContainerStatus()"]
        ContainerIPs["ContainerIPs()"]
    end
    
    subgraph "Network Operations"
        CreateNetwork["CreateNetwork()"]
        RemoveNetwork["RemoveNetwork()"]
        NetworkInspect["NetworkInspect()"]
    end
    
    subgraph "Volume Operations"
        CreateVolume["CreateVolume()"]
        RemoveVolume["RemoveVolume()"]
        VolumeInspect["VolumeInspect()"]
    end
    
    subgraph "Command Execution"
        runCmd["runCmd()<br/>Execute CLI commands"]
        PrefixCmd["PrefixCmd()<br/>Add sudo if needed"]
    end
    
    CreateContainer --> runCmd
    StartContainer --> runCmd
    StopContainer --> runCmd
    DeleteContainer --> runCmd
    ContainerStatus --> runCmd
    ContainerIPs --> runCmd
    CreateNetwork --> runCmd
    RemoveNetwork --> runCmd
    NetworkInspect --> runCmd
    CreateVolume --> runCmd
    RemoveVolume --> runCmd
    VolumeInspect --> runCmd
    runCmd --> PrefixCmd
```

**Sources:** [pkg/drivers/kic/oci/oci.go](), [pkg/drivers/kic/oci/network.go](), [pkg/drivers/kic/oci/volumes.go]()

### Docker Driver Status Checks

The Docker driver performs comprehensive health checks ([pkg/minikube/registry/drvs/docker/docker.go:99-149]()):

1. **Installation Check**: Verify `docker` binary exists
2. **Architecture Check**: Prevent amd64 binary on arm64 machines
3. **Version Check**: Run `docker version` with timeout
4. **Engine Version Validation**: Ensure minimum version (18.09.0)
5. **Docker Desktop Version Check**: Detect problematic versions
6. **Daemon Info Check**: Verify daemon is responsive
7. **System Information**: Check for errors and warnings

**Sources:** [pkg/minikube/registry/drvs/docker/docker.go:99-273]()

## VM Drivers

VM drivers provision virtual machines using platform-specific hypervisors. These drivers wrap libmachine functionality to create and manage VMs.

### VM Driver Architecture

```mermaid
graph TB
    subgraph "Minikube VM Driver Layer"
        VMDriver["VM Driver<br/>- KVM2<br/>- VirtualBox<br/>- Hyperkit<br/>- Hyper-V<br/>- etc."]
    end
    
    subgraph "Libmachine Layer"
        API["libmachine.API"]
        HostInterface["host.Host<br/>- Driver<br/>- HostOptions<br/>- State"]
        CreateHost["api.NewHost()"]
        StartHost["host.Start()"]
    end
    
    subgraph "Driver Provisioning"
        ProvisionInterface["provision.Provisioner<br/>- Package()<br/>- Provision()"]
        BuildrootProv["Buildroot Provisioner<br/>For minikube ISO"]
    end
    
    subgraph "VM Infrastructure"
        Hypervisor["Hypervisor<br/>- KVM/QEMU<br/>- VirtualBox<br/>- Hyperkit<br/>- Hyper-V"]
        ISO["minikube.iso<br/>Buildroot-based"]
        VM["Virtual Machine<br/>- systemd<br/>- Docker/containerd<br/>- Kubernetes binaries"]
    end
    
    VMDriver --> API
    API --> CreateHost
    API --> HostInterface
    CreateHost --> ProvisionInterface
    HostInterface --> StartHost
    ProvisionInterface --> BuildrootProv
    StartHost --> Hypervisor
    BuildrootProv --> ISO
    Hypervisor --> VM
    ISO --> VM
```

**Sources:** [pkg/minikube/machine/start.go:72-103](), [pkg/minikube/machine/start.go:124-238]()

### VM Lifecycle

The machine package ([pkg/minikube/machine/start.go]()) orchestrates VM lifecycle:

#### CreateHost Flow

The `createHost()` function ([pkg/minikube/machine/start.go:124-238]()):

1. **Get Driver Definition**: Lookup driver from registry
2. **Generate Driver Config**: Call driver's `Config()` function
3. **Create Host Instance**: `api.NewHost()` with marshalled config
4. **Set Options**: Configure AuthOptions and EngineOptions
5. **Provision VM**: Call libmachine `api.Create()` with timeout
6. **Post-Start Validation**: Verify VM is accessible

```mermaid
sequenceDiagram
    participant Caller
    participant StartHost
    participant createHost
    participant Libmachine
    participant Driver
    participant VM
    
    Caller->>StartHost: StartHost(api, cfg, node)
    StartHost->>StartHost: acquireMachinesLock()
    StartHost->>Libmachine: api.Exists(machineName)
    alt Machine exists
        StartHost->>StartHost: fixHost()
    else New machine
        StartHost->>createHost: createHost(api, cfg, node)
        createHost->>Driver: registry.Driver().Config()
        Driver-->>createHost: driver config
        createHost->>Libmachine: api.NewHost(driver, data)
        Libmachine-->>createHost: host instance
        createHost->>Libmachine: api.Create(host)
        Libmachine->>Driver: driver.Create()
        Driver->>VM: Provision VM
        VM-->>Driver: VM created
        Driver-->>Libmachine: success
        Libmachine-->>createHost: host
        createHost->>createHost: postStartValidations()
    end
    StartHost->>StartHost: ensureSyncedGuestClock()
    StartHost-->>Caller: host, exists, err
```

**Sources:** [pkg/minikube/machine/start.go:72-103](), [pkg/minikube/machine/start.go:124-238]()

#### FixHost Flow

For existing VMs, `fixHost()` ([pkg/minikube/machine/fix.go:52-157]()) handles updates:

1. **Load Existing Host**: Load saved host configuration
2. **Sync Time**: Ensure guest clock is synchronized
3. **Reconfigure**: Apply any configuration changes
4. **Update Engine**: Update Docker daemon configuration
5. **Start VM**: Start if stopped

**Sources:** [pkg/minikube/machine/fix.go:52-157]()

### VM Driver Configuration

VM drivers receive configuration through the `Config()` function pattern. For example, a typical VM driver config includes:

| Field | Purpose |
|-------|---------|
| `MachineName` | Unique VM identifier |
| `CPU` | Number of CPUs |
| `Memory` | RAM allocation in MB |
| `DiskSize` | Disk size in MB |
| `Boot2DockerURL` | ISO image URL (for minikube ISO) |
| Driver-specific fields | E.g., `KVMNetwork`, `HypervVirtualSwitch` |

**Sources:** [cmd/minikube/cmd/start_flags.go:234-281]()

## None Driver (Bare Metal)

The none driver runs Kubernetes directly on the host without VM or container isolation. This is used for CI/CD environments or when running on bare metal servers.

### None Driver Architecture

```mermaid
graph TB
    subgraph "None Driver"
        NoneDriver["Driver struct<br/>pkg/drivers/none/none.go"]
        ExecRunner["command.ExecRunner<br/>Direct host commands"]
        RuntimeMgr["cruntime.Manager<br/>Host container runtime"]
    end
    
    subgraph "Host System"
        SystemD["systemd"]
        ContainerRuntime["Container Runtime<br/>docker/containerd/crio"]
        Kubelet["kubelet binary"]
        Directories["Filesystem<br/>- /var/lib/minikube<br/>- /etc/kubernetes"]
    end
    
    subgraph "Limitations"
        NoIsolation["No VM isolation"]
        NoCleanup["Limited cleanup"]
        RootRequired["Root/sudo required"]
    end
    
    NoneDriver --> ExecRunner
    NoneDriver --> RuntimeMgr
    ExecRunner --> SystemD
    ExecRunner --> ContainerRuntime
    ExecRunner --> Kubelet
    ExecRunner --> Directories
    NoneDriver -.-> NoIsolation
    NoneDriver -.-> NoCleanup
    NoneDriver -.-> RootRequired
```

**Sources:** [pkg/drivers/none/none.go:45-78]()

### None Driver Implementation

The none driver ([pkg/drivers/none/none.go:62-78]()) is minimal:

```go
// Simplified structure
type Driver struct {
    *drivers.BaseDriver
    *common.CommonDriver
    runtime cruntime.Manager
    exec    command.Runner
}

func NewDriver(c Config) *Driver {
    runner := command.NewExecRunner(true)
    runtime, err := cruntime.New(cruntime.Config{
        Type: c.ContainerRuntime, 
        Runner: runner
    })
    return &Driver{
        BaseDriver: &drivers.BaseDriver{...},
        runtime: runtime,
        exec: runner,
    }
}
```

**Sources:** [pkg/drivers/none/none.go:45-78]()

### None Driver Operations

Key methods ([pkg/drivers/none/none.go:80-180]()):

| Method | Implementation |
|--------|----------------|
| `Create()` | No-op (handled by command layer) |
| `GetIP()` | Returns host interface IP |
| `GetState()` | Checks kubelet systemd service status |
| `Start()` | Starts kubelet via systemd |
| `Stop()` | Stops kubelet via systemd |
| `Remove()` | Stops services and removes directories |

**Sources:** [pkg/drivers/none/none.go:80-180]()

### None Driver Constraints

The none driver has several important limitations:

1. **No VM Isolation**: Kubernetes runs directly on host
2. **Root Required**: Most operations need sudo/root access
3. **Host Modification**: Installs binaries and modifies system state
4. **Limited Cleanup**: Cannot fully remove all artifacts
5. **Single Cluster**: Cannot run multiple profiles simultaneously
6. **Security Risk**: Container escape equals host compromise

**Sources:** [pkg/drivers/none/none.go]()

## Driver Lifecycle Operations

All drivers implement a common set of lifecycle operations defined by the `drivers.Driver` interface:

### Core Driver Interface

```mermaid
graph TD
    subgraph "Driver Interface Methods"
        Create["Create()<br/>Provision new machine"]
        Start["Start()<br/>Start stopped machine"]
        Stop["Stop()<br/>Gracefully stop machine"]
        Kill["Kill()<br/>Force stop machine"]
        Remove["Remove()<br/>Delete machine"]
        Restart["Restart()<br/>Stop then start"]
    end
    
    subgraph "State Management"
        GetState["GetState()<br/>Query machine state"]
        GetIP["GetIP()<br/>Get machine IP"]
        GetURL["GetURL()<br/>Get Docker URL"]
    end
    
    subgraph "SSH Operations"
        GetSSHHostname["GetSSHHostname()"]
        GetSSHPort["GetSSHPort()"]
        GetSSHUsername["GetSSHUsername()"]
        GetSSHKeyPath["GetSSHKeyPath()"]
    end
    
    subgraph "Driver Info"
        DriverName["DriverName()<br/>Return driver identifier"]
        GetSSHCommands["GetSSHCommand()"]
    end
```

**Sources:** [pkg/drivers/kic/kic.go:76-449](), [pkg/drivers/none/none.go:80-180]()

### Machine State Flow

Machines transition through states managed by driver operations:

```mermaid
stateDiagram-v2
    [*] --> Creating: Create()
    Creating --> Stopped: Creation complete
    Creating --> Error: Creation failed
    
    Stopped --> Starting: Start()
    Starting --> Running: Start complete
    Starting --> Error: Start failed
    
    Running --> Stopping: Stop()
    Stopping --> Stopped: Stop complete
    Stopping --> Error: Stop failed
    
    Running --> Killing: Kill()
    Killing --> Stopped: Kill complete
    
    Running --> Pausing: Pause operation
    Pausing --> Paused: Pause complete
    Paused --> Resuming: Resume operation
    Resuming --> Running: Resume complete
    
    Stopped --> Removing: Remove()
    Error --> Removing: Remove()
    Removing --> [*]: Removed
    
    Stopped --> Restarting: Restart()
    Restarting --> Running: Restart complete
```

**Sources:** [pkg/drivers/kic/kic.go](), [pkg/minikube/machine/start.go]()

## Driver Integration with Provisioning

Drivers integrate with the broader provisioning system through several touch points:

### Provision Flow

```mermaid
graph TD
    StartCmd["minikube start"] --> SelectDriver["selectDriver()"]
    SelectDriver --> ProvisionDriver["provisionWithDriver()"]
    ProvisionDriver --> NodeProvision["node.Provision()"]
    
    NodeProvision --> StartHost["machine.StartHost()"]
    StartHost --> DriverCreate{"New<br/>machine?"}
    DriverCreate -->|Yes| CreateHost["machine.createHost()"]
    DriverCreate -->|No| FixHost["machine.fixHost()"]
    
    CreateHost --> DriverCreateOp["driver.Create()"]
    FixHost --> DriverStart["driver.Start()"]
    
    DriverCreateOp --> SetupDirs["Setup directories"]
    DriverStart --> SetupDirs
    
    SetupDirs --> ConfigureRuntime["Configure container runtime<br/>node.configureRuntimes()"]
    ConfigureRuntime --> SetupCerts["Setup certificates<br/>bootstrapper.SetupCerts()"]
    SetupCerts --> Bootstrap["Bootstrap Kubernetes<br/>bootstrapper.StartCluster()"]
```

**Sources:** [cmd/minikube/cmd/start.go:307-408](), [pkg/minikube/node/start.go:370-409](), [pkg/minikube/machine/start.go:72-103]()

### Driver-Specific Setup

After driver creation, several driver-specific setup tasks occur:

| Task | KIC Drivers | VM Drivers | None Driver |
|------|-------------|------------|-------------|
| SSH Setup | Generate and copy keys | Configured by libmachine | Not applicable |
| Directory Creation | Create in container | Create in VM | Create on host |
| Certificate Distribution | Copy to container | Copy to VM | Place in local paths |
| Runtime Configuration | Configure within container | Configure in VM | Configure on host |

**Sources:** [pkg/drivers/kic/kic.go:222-284](), [pkg/minikube/machine/start.go](), [pkg/drivers/none/none.go]()

## Driver Configuration Generation

Each driver has a `Config()` function that translates cluster configuration to driver-specific parameters:

### Configuration Flow

```mermaid
graph LR
    subgraph "Input"
        ClusterConfig["config.ClusterConfig<br/>- Name<br/>- Driver<br/>- CPUs<br/>- Memory<br/>- Network settings"]
        NodeConfig["config.Node<br/>- Name<br/>- IP<br/>- Port<br/>- ControlPlane"]
    end
    
    subgraph "Driver Config Function"
        ConfigFunc["driver.Config()<br/>Transform cluster config<br/>to driver config"]
    end
    
    subgraph "Driver-Specific Output"
        KICConfig["kic.Config<br/>- OCIBinary<br/>- ImageDigest<br/>- Mounts<br/>- ExtraArgs"]
        VMConfig["VM Driver Config<br/>- Boot2DockerURL<br/>- DiskSize<br/>- Network settings"]
        NoneConfig["none.Config<br/>- MachineName<br/>- ContainerRuntime"]
    end
    
    ClusterConfig --> ConfigFunc
    NodeConfig --> ConfigFunc
    ConfigFunc --> KICConfig
    ConfigFunc --> VMConfig
    ConfigFunc --> NoneConfig
```

**Sources:** [pkg/minikube/registry/drvs/docker/docker.go:62-97](), [pkg/minikube/registry/registry.go:35-77]()

### Example: Docker Driver Configuration

The Docker driver's config function ([pkg/minikube/registry/drvs/docker/docker.go:62-97]()):

```go
func configure(cc config.ClusterConfig, n config.Node) (interface{}, error) {
    // Parse volume mounts
    mounts := make([]oci.Mount, len(cc.ContainerVolumeMounts))
    
    // Extract exposed ports
    extraArgs := []string{}
    for _, port := range cc.ExposedPorts {
        extraArgs = append(extraArgs, "-p", port)
    }
    
    // Return KIC driver config
    return kic.NewDriver(kic.Config{
        ClusterName:       cc.Name,
        MachineName:       config.MachineName(cc, n),
        ImageDigest:       cc.KicBaseImage,
        Mounts:            mounts,
        CPU:               cc.CPUs,
        Memory:            cc.Memory,
        OCIBinary:         oci.Docker,
        APIServerPort:     cc.Nodes[0].Port,
        Network:           cc.Network,
        StaticIP:          cc.StaticIP,
        // ... more fields
    }), nil
}
```

**Sources:** [pkg/minikube/registry/drvs/docker/docker.go:62-97]()

## Driver Command Execution

Drivers execute commands in their managed environments through the `command.Runner` interface:

### Command Execution Architecture

```mermaid
graph TB
    subgraph "Command Interface"
        RunnerInterface["command.Runner<br/>- RunCmd()<br/>- StartCmd()<br/>- Copy()"]
    end
    
    subgraph "Runner Implementations"
        KICRunner["KICRunner<br/>Exec into container"]
        SSHRunner["SSHRunner<br/>SSH to VM"]
        ExecRunner["ExecRunner<br/>Local execution"]
    end
    
    subgraph "Transport Layer"
        DockerExec["docker exec"]
        PodmanExec["podman exec"]
        SSHClient["SSH client"]
        LocalExec["os/exec"]
    end
    
    subgraph "Target Environment"
        Container["Container filesystem"]
        VMOS["VM operating system"]
        HostOS["Host operating system"]
    end
    
    RunnerInterface --> KICRunner
    RunnerInterface --> SSHRunner
    RunnerInterface --> ExecRunner
    
    KICRunner --> DockerExec
    KICRunner --> PodmanExec
    SSHRunner --> SSHClient
    ExecRunner --> LocalExec
    
    DockerExec --> Container
    PodmanExec --> Container
    SSHClient --> VMOS
    LocalExec --> HostOS
```

**Sources:** [pkg/drivers/kic/oci/cli_runner.go](), [pkg/minikube/command/]()

### KIC Command Execution

For KIC drivers, commands are executed via `docker exec` or `podman exec`:

```go
// From pkg/drivers/kic/oci/cli_runner.go
type Runner struct {
    nameOrID  string
    ociBinary string
}

func (r *Runner) RunCmd(cmd *exec.Cmd) (*command.Result, error) {
    args := append([]string{"exec"}, r.nameOrID)
    args = append(args, cmd.Args...)
    // Execute: docker exec <container> <command>
    return command.Run(exec.Command(r.ociBinary, args...))
}
```

**Sources:** [pkg/drivers/kic/oci/cli_runner.go:1-139]()

## Summary

The driver architecture provides minikube with the flexibility to run on diverse platforms through:

- **Registry system** for dynamic driver discovery and registration
- **Unified interface** (`drivers.Driver`) for platform abstraction
- **Priority-based selection** for optimal user experience
- **Health checking** for reliable driver validation
- **KIC drivers** for fast, container-based deployments
- **VM drivers** for isolated, production-like environments  
- **None driver** for bare metal and CI/CD scenarios

This architecture enables minikube to seamlessly support local development across Linux, macOS, and Windows with minimal user configuration.

**Sources:** [pkg/minikube/registry/registry.go](), [pkg/drivers/kic/kic.go](), [pkg/drivers/kic/oci/oci.go](), [pkg/drivers/none/none.go](), [cmd/minikube/cmd/start.go:710-921](), [pkg/minikube/machine/start.go]()

---

# Page: Driver Registry and Selection

# Driver Registry and Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/minikube/cmd/start.go](cmd/minikube/cmd/start.go)
- [cmd/minikube/cmd/start_flags.go](cmd/minikube/cmd/start_flags.go)
- [pkg/drivers/kic/kic.go](pkg/drivers/kic/kic.go)
- [pkg/drivers/kic/oci/cli_runner.go](pkg/drivers/kic/oci/cli_runner.go)
- [pkg/drivers/kic/oci/info.go](pkg/drivers/kic/oci/info.go)
- [pkg/drivers/kic/oci/info_test.go](pkg/drivers/kic/oci/info_test.go)
- [pkg/drivers/kic/oci/network.go](pkg/drivers/kic/oci/network.go)
- [pkg/drivers/kic/oci/oci.go](pkg/drivers/kic/oci/oci.go)
- [pkg/drivers/kic/oci/types.go](pkg/drivers/kic/oci/types.go)
- [pkg/drivers/kic/oci/volumes.go](pkg/drivers/kic/oci/volumes.go)
- [pkg/drivers/none/none.go](pkg/drivers/none/none.go)
- [pkg/minikube/bootstrapper/bootstrapper.go](pkg/minikube/bootstrapper/bootstrapper.go)
- [pkg/minikube/bootstrapper/certs.go](pkg/minikube/bootstrapper/certs.go)
- [pkg/minikube/bootstrapper/certs_test.go](pkg/minikube/bootstrapper/certs_test.go)
- [pkg/minikube/bootstrapper/kubeadm/kubeadm.go](pkg/minikube/bootstrapper/kubeadm/kubeadm.go)
- [pkg/minikube/cluster/cluster.go](pkg/minikube/cluster/cluster.go)
- [pkg/minikube/config/types.go](pkg/minikube/config/types.go)
- [pkg/minikube/constants/constants.go](pkg/minikube/constants/constants.go)
- [pkg/minikube/machine/cluster_test.go](pkg/minikube/machine/cluster_test.go)
- [pkg/minikube/machine/delete.go](pkg/minikube/machine/delete.go)
- [pkg/minikube/machine/fix.go](pkg/minikube/machine/fix.go)
- [pkg/minikube/machine/info.go](pkg/minikube/machine/info.go)
- [pkg/minikube/machine/start.go](pkg/minikube/machine/start.go)
- [pkg/minikube/machine/stop.go](pkg/minikube/machine/stop.go)
- [pkg/minikube/node/config.go](pkg/minikube/node/config.go)
- [pkg/minikube/node/start.go](pkg/minikube/node/start.go)
- [pkg/minikube/registry/drvs/docker/docker.go](pkg/minikube/registry/drvs/docker/docker.go)
- [pkg/minikube/registry/drvs/docker/docker_test.go](pkg/minikube/registry/drvs/docker/docker_test.go)
- [pkg/minikube/registry/registry.go](pkg/minikube/registry/registry.go)
- [pkg/minikube/registry/registry_test.go](pkg/minikube/registry/registry_test.go)
- [pkg/util/constants.go](pkg/util/constants.go)

</details>



## Purpose and Scope

This document describes the driver registry and selection system in minikube. It covers how drivers register themselves with the system, how minikube automatically selects the most appropriate driver for a user's environment, and how drivers are validated before use. For implementation details of specific drivers, see [KIC (Kubernetes in Container) Driver](#3.2) and [VM Drivers and ISO Management](#3.3).

## Overview

The driver registry system provides a centralized mechanism for driver discovery, registration, health checking, and selection. When a user runs `minikube start` without specifying a driver, minikube interrogates all registered drivers to determine which one is most suitable for the current platform and environment.

## Driver Registry Architecture

### Core Components

The registry system consists of several key structures defined in [pkg/minikube/registry/registry.go:1-150]():

**DriverDef Structure**

```go
type DriverDef struct {
    Name     string                                    // Driver name (e.g., "docker", "kvm2")
    Config   func(ClusterConfig, Node) (interface{}, error)  // Creates driver configuration
    Init     func(*run.CommandOptions) drivers.Driver       // Instantiates the driver
    Status   func(*run.CommandOptions) State               // Checks driver health/availability
    Default  bool                                          // Whether driver is enabled by default
    Priority Priority                                      // Selection priority level
}
```

**State Structure**

The `State` structure represents a driver's current health and availability:

```go
type State struct {
    Installed        bool    // Driver binary is installed
    Healthy          bool    // Driver is functioning properly
    Running          bool    // For daemon-based drivers (docker/podman)
    NeedsImprovement bool    // Driver works but could be better
    Error            error   // Any error encountered
    Fix              string  // Suggested fix for issues
    Doc              string  // Documentation URL
}
```

**Priority Levels**

[pkg/minikube/registry/registry.go:30-40]():

| Priority | Value | Description |
|----------|-------|-------------|
| `Obsolete` | -1 | Driver is deprecated and should not be used |
| `Discouraged` | 3 | Driver works but is not recommended |
| `Experimental` | 5 | Driver is experimental/unstable |
| `Default` | 7 | Standard priority for most drivers |
| `Preferred` | 9 | Recommended driver for the platform |
| `HighlyPreferred` | 10 | Highest priority, used for docker/podman |

Sources: [pkg/minikube/registry/registry.go:1-150]()

### Driver Registration Process

```mermaid
graph TD
    DriverInit["Driver Package init()"]
    Register["registry.Register()"]
    DefineDriverDef["Define DriverDef Structure"]
    GlobalRegistry["Global drivers map<br/>registry.go:drivers"]
    
    DriverInit --> DefineDriverDef
    DefineDriverDef --> Register
    Register --> ValidateDef["Validate DriverDef"]
    ValidateDef --> GlobalRegistry
    
    DefineDriverDef --> Name["Name: 'docker'"]
    DefineDriverDef --> Config["Config: configure()"]
    DefineDriverDef --> Init["Init: NewDriver()"]
    DefineDriverDef --> Status["Status: status()"]
    DefineDriverDef --> Priority["Priority: HighlyPreferred"]
    DefineDriverDef --> Default["Default: true"]
    
    style GlobalRegistry fill:#f9f9f9
```

**Example: Docker Driver Registration**

The docker driver registers itself in its `init()` function [pkg/minikube/registry/drvs/docker/docker.go:49-60]():

```go
func init() {
    registry.Register(registry.DriverDef{
        Name:     driver.Docker,
        Config:   configure,
        Init:     func() drivers.Driver { return kic.NewDriver(kic.Config{OCIBinary: oci.Docker}) },
        Status:   status,
        Default:  true,
        Priority: registry.HighlyPreferred,
    })
}
```

Each driver package is imported in the main package, triggering its `init()` function and automatically registering the driver with the global registry.

Sources: [pkg/minikube/registry/registry.go:1-150](), [pkg/minikube/registry/drvs/docker/docker.go:49-60]()

## Driver Selection Flow

### Selection Decision Tree

```mermaid
graph TD
    Start["minikube start"]
    CheckExisting{"Existing<br/>Cluster?"}
    CheckUserFlag{"--driver<br/>flag set?"}
    
    Start --> CheckExisting
    
    CheckExisting -->|Yes| UseExisting["Use existing driver<br/>selectDriver:716-721"]
    CheckExisting -->|No| CheckUserFlag
    
    CheckUserFlag -->|Yes| UserSpecified["driver.Status(userDriver)<br/>selectDriver:735-740"]
    CheckUserFlag -->|No| AutoSelect["Auto-select driver<br/>driver.Suggest()"]
    
    UserSpecified --> Validate["validateDriver()"]
    UseExisting --> Validate
    AutoSelect --> GetChoices["driver.Choices(vm, options)<br/>selectDriver:753"]
    
    GetChoices --> SuggestBest["driver.Suggest(choices)<br/>Returns pick, alts, rejects"]
    
    SuggestBest --> HasPick{"pick.Name != ''"}
    
    HasPick -->|Yes| ShowSelection["Display selected driver<br/>selectDriver:806-814"]
    HasPick -->|No| ShowRejects["Display rejection reasons<br/>selectDriver:756-785"]
    
    ShowRejects --> ExitError["exit.Message(reason.DrvNotDetected)"]
    ShowSelection --> Validate
    
    Validate --> Return["Return DriverState"]
    
    style AutoSelect fill:#f9f9f9
    style SuggestBest fill:#f9f9f9
    style Validate fill:#f9f9f9
```

### Auto-Selection Algorithm

The auto-selection logic is implemented in [cmd/minikube/cmd/start.go:710-816]():

**Step 1: Get Available Choices**

```go
choices := driver.Choices(viper.GetBool("vm"), options)
```

This queries all registered drivers and filters them based on:
- Current OS/architecture compatibility
- Whether the user wants VM-based drivers (`--vm` flag)
- Driver installation status
- Driver health

**Step 2: Suggest Best Driver**

```go
pick, alts, rejects := driver.Suggest(choices)
```

The `Suggest` function [pkg/minikube/driver/driver.go]() evaluates each driver based on:
- **Priority**: Higher priority drivers are preferred
- **Default status**: Only default drivers are auto-selected
- **Installation**: Installed drivers preferred over uninstalled
- **Health**: Healthy and running drivers preferred
- **Platform specifics**: OS-specific preferences (e.g., Hyper-V on Windows)

**Rejection Handling**

If no suitable driver is found [cmd/minikube/cmd/start.go:756-803]():

1. Display rejection reasons for installed drivers
2. Suggest alternative drivers that could be installed
3. Provide specific error messages for common issues:
   - Docker not running: `reason.DrvDockerNotRunning`
   - Drivers unhealthy: `reason.DrvNotHealthy`
   - No drivers detected: `reason.DrvNotDetected`

Sources: [cmd/minikube/cmd/start.go:710-816](), [pkg/minikube/driver/driver.go]()

### User-Specified Driver Handling

When a user explicitly specifies a driver via `--driver=<name>` [cmd/minikube/cmd/start.go:724-741]():

```mermaid
graph TD
    UserFlag["--driver flag specified"]
    GetStatus["driver.Status(driverName, options)"]
    CheckExists{"ds.Name == ''"}
    
    UserFlag --> GetStatus
    GetStatus --> CheckExists
    
    CheckExists -->|Yes| ExitUnsupported["exit.Message:<br/>PROVIDER_UNSUPPORTED_OS"]
    CheckExists -->|No| CheckExisting{"Existing<br/>cluster?"}
    
    CheckExisting -->|Yes| ValidateMatch["validateSpecifiedDriver()"]
    CheckExisting -->|No| Return["Return DriverState"]
    
    ValidateMatch --> CheckMatch{"Driver<br/>matches?"}
    CheckMatch -->|No| CheckAlias{"Is driver<br/>alias?"}
    CheckMatch -->|Yes| Return
    
    CheckAlias -->|No| ExitMismatch["exit.Advice:<br/>GUEST_DRIVER_MISMATCH"]
    CheckAlias -->|Yes| Return
    
    style ValidateMatch fill:#f9f9f9
```

**Driver Alias Handling**

Minikube supports driver aliases to improve user experience. For example [cmd/minikube/cmd/start.go:889-893]():
- If a user specifies an alias that maps to the actual driver, it's accepted
- The `driver.IsAlias()` check prevents false mismatches

**Conflict Resolution**

If the user specifies a different driver than what's in an existing cluster [cmd/minikube/cmd/start.go:909-920]():
- With `--delete-on-failure`: Automatically delete old cluster
- Without flag: Exit with advice to either delete the cluster or use the original driver

Sources: [cmd/minikube/cmd/start.go:867-921]()

## Driver Status and Health Checks

### Status Function Implementation

Each driver implements a `status` function that returns its current state. Example from Docker driver [pkg/minikube/registry/drvs/docker/docker.go:99-149]():

```mermaid
graph TD
    StatusCheck["status() function called"]
    CheckBinary{"Docker binary<br/>exists?"}
    CheckVersion["Execute: docker version"]
    
    StatusCheck --> CheckBinary
    CheckBinary -->|No| ReturnNotInstalled["State{<br/>Installed: false,<br/>Fix: 'Install Docker'<br/>}"]
    CheckBinary -->|Yes| CheckArch{"Running amd64<br/>on arm64?"}
    
    CheckArch -->|Yes| ReturnArchError["State{<br/>Error: arch mismatch,<br/>Fix: 'Use arm64 binary'<br/>}"]
    CheckArch -->|No| CheckVersion
    
    CheckVersion --> CheckTimeout{"Timeout<br/>exceeded?"}
    CheckTimeout -->|Yes| ReturnTimeout["State{<br/>Error: timeout,<br/>Fix: 'Restart Docker'<br/>}"]
    CheckTimeout -->|No| ParseVersion["Parse version string"]
    
    ParseVersion --> CheckWindows{"OS Type =<br/>'windows'?"}
    CheckWindows -->|Yes| ReturnWinContainers["State{<br/>Error: Windows containers,<br/>Fix: 'Use Linux containers'<br/>}"]
    CheckWindows -->|No| CheckMinVersion{"Version >=<br/>18.09.0?"}
    
    CheckMinVersion -->|No| ReturnLowVersion["State{<br/>Error: version too low,<br/>Fix: 'Upgrade Docker'<br/>}"]
    CheckMinVersion -->|Yes| CheckInfo["docker info"]
    
    CheckInfo --> CheckErrors{"Info.Errors<br/>present?"}
    CheckErrors -->|Yes| SuggestFix["suggestFix()"]
    CheckErrors -->|No| ReturnHealthy["State{<br/>Installed: true,<br/>Healthy: true<br/>}"]
    
    style ReturnHealthy fill:#d4edda
    style ReturnNotInstalled fill:#f8d7da
    style ReturnArchError fill:#f8d7da
```

### Health Check Components

**Binary Availability** [pkg/minikube/registry/drvs/docker/docker.go:152-154]():
```go
if _, err := exec.LookPath(oci.Docker); err != nil {
    return registry.State{Error: err, Installed: false, Healthy: false}
}
```

**Version Validation** [pkg/minikube/registry/drvs/docker/docker.go:194-273]():
- Minimum version: 18.09.0
- Recommended version: 20.10.0
- Handles version parsing for official and custom builds

**Daemon Info Check** [pkg/minikube/registry/drvs/docker/docker.go:136-145]():
```go
si, err := oci.CachedDaemonInfo("docker")
if err != nil {
    return registry.State{
        Reason: "PROVIDER_DOCKER_INFO_FAILED",
        Error: errors.Wrap(err, "docker info"),
        Installed: true,
        Healthy: false,
    }
}
```

**Error Suggestion System**

The `suggestFix` function [pkg/minikube/registry/drvs/docker/docker.go]() provides contextual error messages:

| Error Pattern | Suggested Fix |
|--------------|---------------|
| "permission denied" | "Add user to 'docker' group" |
| "Cannot connect to the Docker daemon" | "Start Docker Desktop or docker daemon" |
| "docker.sock: no such file" | "Verify Docker installation" |
| Storage driver issues | "Configure Docker storage driver" |

Sources: [pkg/minikube/registry/drvs/docker/docker.go:99-273]()

## Driver Validation

### Pre-Start Validation

The `validateDriver` function [cmd/minikube/cmd/start.go:923-993]() performs comprehensive validation before starting the cluster:

```mermaid
graph TD
    Validate["validateDriver(ds, existing)"]
    CheckSupported{"driver.Supported()?"}
    CheckDownload{"--download-only<br/>mode?"}
    
    Validate --> Log["Log: validating driver"]
    Log --> CheckSupported
    
    CheckSupported -->|No| ExitUnsupported["exit.Message:<br/>PROVIDER_UNSUPPORTED_OS"]
    CheckSupported -->|Yes| CheckDownload
    
    CheckDownload -->|Yes| Return["Return (skip runtime checks)"]
    CheckDownload -->|No| GetState["Get ds.State"]
    
    GetState --> CheckImprovement{"NeedsImprovement?"}
    CheckImprovement -->|Yes| WarnImprovement["out.Styled:<br/>Display improvement suggestion"]
    CheckImprovement -->|No| CheckObsolete{"Priority ==<br/>Obsolete?"}
    
    WarnImprovement --> CheckObsolete
    
    CheckObsolete -->|Yes| ExitObsolete["exit.Message:<br/>PROVIDER_OBSOLETE"]
    CheckObsolete -->|No| CheckError{"State.Error?"}
    
    CheckError -->|No| Return
    CheckError -->|Yes| MatchKnownIssue["reason.MatchKnownIssue()"]
    
    MatchKnownIssue --> CheckInstalled{"State.Installed?"}
    
    CheckInstalled -->|No| ExitNotFound["exit.Message:<br/>PROVIDER_NOT_FOUND"]
    CheckInstalled -->|Yes| CheckRunning{"State.Running?"}
    
    CheckRunning -->|No| ExitNotRunning["exit.Message:<br/>PROVIDER_NOT_RUNNING"]
    CheckRunning -->|Yes| ExitUnavailable["exit.Message:<br/>PROVIDER_UNAVAILABLE"]
    
    style Return fill:#d4edda
```

**Key Validation Checks**

1. **Platform Support** [cmd/minikube/cmd/start.go:929-931]():
   - Verifies driver supports current OS/architecture
   - Example: VirtualBox not supported on ARM

2. **Obsolescence Check** [cmd/minikube/cmd/start.go:945-953]():
   - Prevents use of deprecated drivers
   - Provides migration path to newer alternatives

3. **Installation Status** [cmd/minikube/cmd/start.go:964-972]():
   - Checks if driver binary is installed
   - Provides installation instructions via `Fix` field

4. **Runtime Health** [cmd/minikube/cmd/start.go:982-984]():
   - Ensures daemon-based drivers (docker/podman) are running
   - Distinguishes between "not running" and "unhealthy"

5. **Known Issue Matching** [cmd/minikube/cmd/start.go:959-962]():
   - Matches errors against database of known issues
   - Provides specific exit codes and remediation steps

Sources: [cmd/minikube/cmd/start.go:923-993]()

### Fallback Mechanism

When a driver fails during provisioning [cmd/minikube/cmd/start.go:234-271]():

```mermaid
graph TD
    ProvisionFail["provisionWithDriver() fails"]
    CheckSpecified{"Driver explicitly<br/>specified?"}
    
    ProvisionFail --> CheckSpecified
    
    CheckSpecified -->|Yes| ExitFatal["exitGuestProvision()"]
    CheckSpecified -->|No| IterateAlts["Iterate alternative drivers"]
    
    IterateAlts --> CheckDefault{"alt.Default<br/>== true?"}
    CheckDefault -->|No| NextAlt["Next alternative"]
    CheckDefault -->|Yes| WarnRetry["out.WarningT:<br/>'Trying alternate driver'"]
    
    WarnRetry --> DeleteCluster["deleteProfile()"]
    DeleteCluster --> RetryProvision["provisionWithDriver(alt)"]
    
    RetryProvision --> CheckSuccess{"Success?"}
    CheckSuccess -->|Yes| Continue["Continue startup"]
    CheckSuccess -->|No| NextAlt
    
    NextAlt --> MoreAlts{"More<br/>alternatives?"}
    MoreAlts -->|Yes| CheckDefault
    MoreAlts -->|No| ExitFatal
    
    style Continue fill:#d4edda
```

**Fallback Rules**:
- Only default drivers are considered for automatic fallback
- Alternatives are tried in priority order
- Old cluster is deleted before retry to avoid state conflicts
- User is notified of each fallback attempt

Sources: [cmd/minikube/cmd/start.go:234-271]()

## Driver Configuration

### Configuration Generation

Each driver provides a `Config` function that translates cluster configuration into driver-specific settings. Example from Docker driver [pkg/minikube/registry/drvs/docker/docker.go:62-97]():

```go
func configure(cc config.ClusterConfig, n config.Node) (interface{}, error) {
    // Parse volume mounts
    mounts := make([]oci.Mount, len(cc.ContainerVolumeMounts))
    for i, spec := range cc.ContainerVolumeMounts {
        mounts[i], err = oci.ParseMountString(spec)
    }
    
    // Handle exposed ports
    extraArgs := []string{}
    for _, port := range cc.ExposedPorts {
        extraArgs = append(extraArgs, "-p", port)
    }
    
    // Return driver-specific config
    return kic.NewDriver(kic.Config{
        ClusterName:       cc.Name,
        MachineName:       config.MachineName(cc, n),
        ImageDigest:       cc.KicBaseImage,
        Mounts:            mounts,
        CPU:               cc.CPUs,
        Memory:            cc.Memory,
        OCIBinary:         oci.Docker,
        APIServerPort:     cc.Nodes[0].Port,
        Network:           cc.Network,
        Subnet:            cc.Subnet,
        StaticIP:          cc.StaticIP,
        GPUs:              cc.GPUs,
    }), nil
}
```

**Configuration Flow**:

| Step | Function | Purpose |
|------|----------|---------|
| 1 | `configure()` | Convert ClusterConfig to driver config |
| 2 | `Init()` | Instantiate driver with config |
| 3 | `driver.Create()` | Provision the actual VM/container |

Sources: [pkg/minikube/registry/drvs/docker/docker.go:62-97]()

## Registry Query Operations

### Available Drivers Query

```go
// Get all registered drivers
drivers := registry.Available()

// Get specific driver
driver := registry.Driver("docker")

// Check if driver exists
if driver.Empty() {
    // Driver not registered
}
```

### List All Drivers

The registry provides functions to list drivers by various criteria:

```go
// List all default drivers
defaults := registry.Defaults()

// Check if a name is a valid driver
isValid := registry.IsRegistered("docker")
```

Sources: [pkg/minikube/registry/registry.go:1-150]()

## Integration Points

### Start Command Integration

The driver registry integrates with the start command at multiple points [cmd/minikube/cmd/start.go]():

1. **Line 214**: Driver selection via `selectDriver()`
2. **Line 233**: Driver provisioning via `provisionWithDriver()`
3. **Line 310**: Driver validation via `validateDriver()`
4. **Line 337**: Driver auto-update via `updateDriver()`

### Machine API Integration

The selected driver is used to create the machine API client [pkg/minikube/machine/start.go:73-103]():

```go
func StartHost(api libmachine.API, cfg *config.ClusterConfig, n *config.Node) (*host.Host, bool, error) {
    // Driver definition used to configure host
    def := registry.Driver(cfg.Driver)
    dd, err := def.Config(*cfg, *n)
    
    // Create host with driver-specific config
    h, err := api.NewHost(cfg.Driver, data)
}
```

Sources: [cmd/minikube/cmd/start.go:214-337](), [pkg/minikube/machine/start.go:73-103]()

---

# Page: KIC (Kubernetes in Container) Driver

# KIC (Kubernetes in Container) Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/drivers/kic/kic.go](pkg/drivers/kic/kic.go)
- [pkg/drivers/kic/oci/cli_runner.go](pkg/drivers/kic/oci/cli_runner.go)
- [pkg/drivers/kic/oci/info.go](pkg/drivers/kic/oci/info.go)
- [pkg/drivers/kic/oci/info_test.go](pkg/drivers/kic/oci/info_test.go)
- [pkg/drivers/kic/oci/network.go](pkg/drivers/kic/oci/network.go)
- [pkg/drivers/kic/oci/oci.go](pkg/drivers/kic/oci/oci.go)
- [pkg/drivers/kic/oci/types.go](pkg/drivers/kic/oci/types.go)
- [pkg/drivers/kic/oci/volumes.go](pkg/drivers/kic/oci/volumes.go)
- [pkg/minikube/machine/cluster_test.go](pkg/minikube/machine/cluster_test.go)
- [pkg/minikube/machine/delete.go](pkg/minikube/machine/delete.go)
- [pkg/minikube/machine/fix.go](pkg/minikube/machine/fix.go)
- [pkg/minikube/machine/info.go](pkg/minikube/machine/info.go)
- [pkg/minikube/machine/start.go](pkg/minikube/machine/start.go)
- [pkg/minikube/machine/stop.go](pkg/minikube/machine/stop.go)
- [pkg/minikube/registry/drvs/docker/docker.go](pkg/minikube/registry/drvs/docker/docker.go)
- [pkg/minikube/registry/drvs/docker/docker_test.go](pkg/minikube/registry/drvs/docker/docker_test.go)
- [pkg/minikube/registry/registry.go](pkg/minikube/registry/registry.go)
- [pkg/minikube/registry/registry_test.go](pkg/minikube/registry/registry_test.go)

</details>



## Purpose

The KIC (Kubernetes in Container) driver enables minikube to run Kubernetes clusters inside containers (Docker or Podman) rather than virtual machines. This approach provides faster startup times, lower resource overhead, and cross-platform consistency compared to VM-based drivers. This document covers the driver implementation, OCI runtime integration, container lifecycle management, and networking architecture.

For information about the driver registry and selection mechanism, see [Driver Registry and Selection](#3.1). For container runtime management within the cluster, see [Container Runtime Management](#4).

## Architecture Overview

The KIC driver consists of three primary layers:

```mermaid
graph TB
    subgraph "Driver Layer"
        Driver["kic.Driver<br/>(pkg/drivers/kic/kic.go)"]
        Config["kic.Config<br/>NodeConfig"]
    end
    
    subgraph "OCI Operations Layer"
        OCIPkg["oci Package<br/>(pkg/drivers/kic/oci/)"]
        CreateContainer["CreateContainerNode()"]
        PrepareContainer["PrepareContainerNode()"]
        NetworkOps["Network Operations"]
        VolumeOps["Volume Operations"]
        ContainerStatus["ContainerStatus()"]
    end
    
    subgraph "Container Runtime"
        Docker["Docker Binary"]
        Podman["Podman Binary"]
    end
    
    Driver --> OCIPkg
    Config --> Driver
    OCIPkg --> CreateContainer
    OCIPkg --> PrepareContainer
    OCIPkg --> NetworkOps
    OCIPkg --> VolumeOps
    OCIPkg --> ContainerStatus
    
    CreateContainer --> Docker
    CreateContainer --> Podman
    PrepareContainer --> Docker
    PrepareContainer --> Podman
    NetworkOps --> Docker
    NetworkOps --> Podman
    VolumeOps --> Docker
    VolumeOps --> Podman
```

**Sources:** [pkg/drivers/kic/kic.go:17-74](), [pkg/drivers/kic/oci/oci.go:1-42]()

### Driver Structure

The `Driver` struct implements the libmachine `drivers.Driver` interface:

| Field | Type | Purpose |
|-------|------|---------|
| `BaseDriver` | `*drivers.BaseDriver` | Provides base machine driver functionality |
| `CommonDriver` | `*common.CommonDriver` | Common driver utilities |
| `URL` | `string` | Docker daemon URL |
| `exec` | `command.Runner` | Command execution interface |
| `NodeConfig` | `Config` | Node-specific configuration |
| `OCIBinary` | `string` | "docker" or "podman" |

**Sources:** [pkg/drivers/kic/kic.go:52-60]()

### Configuration Parameters

The `kic.Config` structure defines container creation parameters:

| Parameter | Description |
|-----------|-------------|
| `MachineName` | Container name |
| `ImageDigest` | kicbase container image |
| `Mounts` | Volume mount specifications |
| `CPU` | CPU limit (count) |
| `Memory` | Memory limit (MB) |
| `APIServerPort` | Kubernetes API server port |
| `OCIBinary` | "docker" or "podman" |
| `Network` | Network name |
| `StaticIP` | Static IP assignment |
| `GPUs` | GPU device access configuration |

**Sources:** [pkg/minikube/registry/drvs/docker/docker.go:62-97]()

## Container Creation Flow

```mermaid
sequenceDiagram
    participant API as "libmachine API"
    participant Driver as "kic.Driver"
    participant OCI as "oci Package"
    participant Runtime as "Docker/Podman"
    
    API->>Driver: Create()
    Driver->>OCI: CreateNetwork()
    OCI->>Runtime: network create
    Runtime-->>OCI: gateway IP
    
    Driver->>OCI: PrepareContainerNode()
    OCI->>Runtime: volume create
    OCI->>Runtime: run sidecar container
    Runtime-->>OCI: volume ready
    
    Driver->>OCI: ExtractTarballToVolume()
    Note over OCI,Runtime: Extract preloaded images if available
    
    Driver->>OCI: CreateContainerNode()
    OCI->>Runtime: run --privileged
    Runtime-->>OCI: container ID
    
    Driver->>Driver: prepareSSH()
    Driver->>Runtime: copy SSH public key
    Driver->>Runtime: chown authorized_keys
    
    Driver-->>API: Host created
```

**Sources:** [pkg/drivers/kic/kic.go:76-220](), [pkg/drivers/kic/oci/oci.go:97-290]()

### Create Method Implementation

The `Driver.Create()` method orchestrates container creation:

1. **Network Setup** [pkg/drivers/kic/kic.go:97-123]()
   - Creates dedicated network with `CreateNetwork()`
   - Calculates static IP based on machine index
   - Falls back to default network if creation fails

2. **Port Mappings** [pkg/drivers/kic/kic.go:138-160]()
   - API server port (configurable)
   - SSH port (`constants.SSHPort`)
   - Docker daemon port (`constants.DockerDaemonPort`)
   - Registry addon port (`constants.RegistryAddonPort`)
   - Auto-pause proxy port (`constants.AutoPauseProxyPort`)

3. **Volume Preparation** [pkg/drivers/kic/kic.go:180-209]()
   - Creates named volume for `/var` directory
   - Extracts preloaded images if available
   - Handles insufficient storage errors

4. **Container Creation** [pkg/drivers/kic/kic.go:211-213]()
   - Runs privileged container with kicbase image
   - Mounts volumes and configures networking

5. **SSH Configuration** [pkg/drivers/kic/kic.go:215-217]()
   - Generates SSH keypair
   - Copies public key to container
   - Sets proper ownership and permissions

**Sources:** [pkg/drivers/kic/kic.go:76-220]()

## OCI Runtime Integration

### Command Execution

The `oci` package provides a unified interface for Docker and Podman commands:

```mermaid
graph LR
    Cmd["exec.Command"]
    Prefix["PrefixCmd()"]
    Run["runCmd()"]
    Docker["docker"]
    Podman["sudo -n podman"]
    
    Cmd --> Prefix
    Prefix --> Run
    Prefix --> Docker
    Prefix --> Podman
    
    Note1["For Podman on Linux<br/>adds sudo prefix"]
    Note1 -.-> Prefix
```

**Sources:** [pkg/drivers/kic/oci/cli_runner.go:102-118](), [pkg/drivers/kic/oci/cli_runner.go:136-224]()

Key characteristics:
- Adds `sudo -n` prefix for Podman on Linux (unless rootless mode)
- Implements command timeout and slow operation warnings
- Captures stdout/stderr for error reporting
- Uses `MINIKUBE_ROOTLESS` environment variable to control sudo behavior

### Container Creation Parameters

The `CreateContainerNode()` function builds container run arguments:

| Run Argument | Purpose |
|--------------|---------|
| `-d -t` | Detached with TTY |
| `--privileged` | Required for nested containers |
| `--security-opt seccomp=unconfined` | Disable seccomp |
| `--tmpfs /tmp --tmpfs /run` | Writable temporary directories |
| `-v /lib/modules:/lib/modules:ro` | Kernel modules access |
| `--hostname <name>` | Set container hostname |
| `--label created_by.minikube.sigs.k8s.io=true` | Minikube ownership label |
| `--memory=<size>mb` | Memory limit (if cgroup supports it) |
| `--cpus=<count>` | CPU limit (if cgroup supports it) |

**Sources:** [pkg/drivers/kic/oci/oci.go:163-260]()

Special considerations:
- **Podman**: Uses `--volume <name>:/var:exec` to allow execution in `/var` [pkg/drivers/kic/oci/oci.go:211-213]()
- **Docker**: Uses `--volume <name>:/var` and `--security-opt apparmor=unconfined` [pkg/drivers/kic/oci/oci.go:226-228]()
- **GPU Support**: Adds `--gpus all` (NVIDIA), `--device` (AMD), or CDI device specs [pkg/drivers/kic/oci/oci.go:194-204]()

### Container State Management

Container states are mapped to libmachine states:

| OCI Status | libmachine State |
|------------|------------------|
| `configured` | `state.Stopped` |
| `running` | `state.Running` |
| `exited` | `state.Stopped` |
| `paused` | `state.Paused` |
| `restarting` | `state.Starting` |
| `dead` | `state.Error` |

**Sources:** [pkg/drivers/kic/oci/oci.go:632-652]()

## Networking Architecture

```mermaid
graph TB
    subgraph "Host Network"
        Host["Host Machine<br/>127.0.0.1 or 0.0.0.0"]
    end
    
    subgraph "Container Network"
        Bridge["Bridge Network<br/><cluster-name>"]
        Gateway["Gateway IP<br/>Calculated from subnet"]
        Container["minikube Container<br/>Static IP"]
    end
    
    subgraph "Port Mappings"
        APIPort["API Server<br/>--expose <port>"]
        SSHPort["SSH<br/>constants.SSHPort"]
        DockerPort["Docker Daemon<br/>constants.DockerDaemonPort"]
    end
    
    Host --> APIPort
    Host --> SSHPort
    Host --> DockerPort
    
    APIPort --> Container
    SSHPort --> Container
    DockerPort --> Container
    
    Container --> Bridge
    Gateway --> Bridge
```

**Sources:** [pkg/drivers/kic/kic.go:97-123](), [pkg/drivers/kic/oci/network.go:1-245]()

### Network Creation

The `CreateNetwork()` function establishes dedicated container networking:

1. **Network Name**: Uses cluster name or custom network name [pkg/drivers/kic/kic.go:97-100]()
2. **Subnet**: Optional subnet specification for IP address control
3. **Static IP**: Calculated based on machine index within cluster [pkg/drivers/kic/kic.go:115-122]()
   - Formula: `gateway.To4()[3] + byte(index)`
   - Reserves last IP for multi-control-plane load balancer VIP
4. **Gateway Discovery**: Returns gateway IP for routing configuration

**Sources:** [pkg/drivers/kic/kic.go:97-123]()

### IP Address Resolution

The `ContainerIPs()` function retrieves container addresses:

- **Docker**: Inspects `NetworkSettings.Networks` to get IPv4 and IPv6 [pkg/drivers/kic/oci/network.go:228-244]()
- **Podman**: Reads `NetworkSettings.IPAddress` (returns 127.0.0.1 if empty) [pkg/drivers/kic/oci/network.go:208-224]()

### Routable Host IP

The `RoutableHostIPFromInside()` function determines how containers reach the host:

| Scenario | Method | IP Source |
|----------|--------|-----------|
| Docker on Linux | Network gateway | `containerNetworkInspect()` |
| Docker on macOS/Windows | DNS resolution | `host.docker.internal` |
| Podman on Linux | Container gateway | `gatewayIP()` |
| Rootless mode | Interface enumeration | First non-loopback IP |

**Sources:** [pkg/drivers/kic/oci/network.go:34-86]()

### Port Forwarding

The `ForwardedPort()` function queries the host port mapped to a container port:

- Uses `docker/podman container inspect` with format templates
- Handles Podman version differences (pre/post 2.0.1) [pkg/drivers/kic/oci/network.go:155-197]()
- Returns `ErrGetSSHPortContainerNotRunning` if container is not running

**Sources:** [pkg/drivers/kic/oci/network.go:150-197]()

## Volume Management

```mermaid
graph TB
    subgraph "Volume Lifecycle"
        Create["createVolume()<br/>docker volume create"]
        Prepare["prepareVolumeSideCar()<br/>Test mount accessibility"]
        Extract["ExtractTarballToVolume()<br/>Extract preloaded images"]
        Mount["Mount to Container<br/>--volume <name>:/var"]
    end
    
    Create --> Prepare
    Prepare --> Extract
    Extract --> Mount
    
    subgraph "Labels"
        ProfileLabel["name.minikube.sigs.k8s.io=<profile>"]
        CreatedLabel["created_by.minikube.sigs.k8s.io=true"]
    end
    
    Create --> ProfileLabel
    Create --> CreatedLabel
```

**Sources:** [pkg/drivers/kic/oci/volumes.go:1-170]()

### Volume Creation

The `PrepareContainerNode()` function initializes volumes:

1. **Volume Creation** [pkg/drivers/kic/oci/volumes.go:150-158]()
   - Creates named volume matching container name
   - Applies `ProfileLabelKey` and `CreatedByLabelKey` labels
   - Note: Does not re-apply labels if volume already exists (see issue #6530)

2. **Sidecar Validation** [pkg/drivers/kic/oci/volumes.go:160-169]()
   - Runs temporary container to test volume mount
   - Verifies `/var/lib` directory exists
   - Ensures volume is properly initialized

**Sources:** [pkg/drivers/kic/oci/oci.go:97-109]()

### Preloaded Image Extraction

The `ExtractTarballToVolume()` function accelerates cluster startup:

- Mounts preload tarball as read-only volume [pkg/drivers/kic/oci/volumes.go:133-148]()
- Runs container with tar command to extract to volume
- Uses lz4 compression: `tar -I lz4 -xf /preloaded.tar -C /extractDir`
- On Podman with SELinux: Uses `--security-opt label=disable` to avoid permission issues

**Sources:** [pkg/drivers/kic/kic.go:184-205](), [pkg/drivers/kic/oci/volumes.go:133-148]()

### Volume Cleanup

Volume deletion functions for cluster cleanup:

| Function | Behavior |
|----------|----------|
| `RemoveVolume()` | Removes single volume by name |
| `DeleteAllVolumesByLabel()` | Iterates and removes volumes with label |
| `PruneAllVolumesByLabel()` | Uses `volume prune --filter` for efficiency |

**Sources:** [pkg/drivers/kic/oci/volumes.go:34-108]()

## Container Lifecycle Operations

### Start Operation

The `Driver.Start()` method restarts stopped containers:

1. **Start Container** [pkg/drivers/kic/kic.go:414-421]()
   - Executes `oci.StartContainer()`
   - Logs container debug info on failure

2. **Status Verification** [pkg/drivers/kic/kic.go:422-442]()
   - Polls container status with exponential backoff
   - Checks for `state.Running` and iptables file existence
   - Timeout: 30 seconds

**Sources:** [pkg/drivers/kic/kic.go:413-444]()

### Stop Operation

The `Driver.Stop()` method gracefully shuts down containers:

1. **Stop Kubelet** [pkg/drivers/kic/kic.go:448-457]()
   - Uses `sysinit.New(exec).Stop("kubelet")`
   - Falls back to `ForceStop()` if needed
   - Prevents bind address conflicts on restart

2. **Stop Containers** [pkg/drivers/kic/kic.go:459-478]()
   - Enumerates containers in `DefaultNamespaces`
   - Calls `StopContainers()` and `KillContainers()`

3. **Kill API Server Process** [pkg/drivers/kic/kic.go:480-482]()
   - Uses `pgrep` and `pkill` to ensure process termination
   - Prevents issue #7521

4. **Stop Container** [pkg/drivers/kic/kic.go:484-488]()
   - Executes `docker/podman stop <name>`

**Sources:** [pkg/drivers/kic/kic.go:446-489]()

### Kill Operation

The `Driver.Kill()` method forcibly terminates containers:

- Attempts graceful kubelet stop [pkg/drivers/kic/kic.go:353-355]()
- Attempts container shutdown [pkg/drivers/kic/kic.go:357-359]()
- Executes `docker/podman kill <name>` [pkg/drivers/kic/kic.go:362-364]()

**Sources:** [pkg/drivers/kic/kic.go:349-366]()

### Remove Operation

The `Driver.Remove()` method deletes containers:

1. **Delete Container** [pkg/drivers/kic/kic.go:374-382]()
   - Calls `oci.DeleteContainer()` which attempts shutdown first
   - Executes `docker/podman rm -f -v <name>`
   - Handles "already in progress" and "no such container" errors

2. **Remove Network** [pkg/drivers/kic/kic.go:389-391]()
   - Removes dedicated cluster network
   - Logs warning if fails (multiple nodes may share network)

**Sources:** [pkg/drivers/kic/kic.go:368-393]()

### Shutdown Process

The `ShutDown()` function ensures clean container termination:

1. **Execute Init 0** [pkg/drivers/kic/oci/oci.go:657-660]()
   - Runs `docker/podman exec --privileged -t <name> /bin/bash -c "sudo init 0"`
   - Allows systemd to perform graceful shutdown

2. **Wait for Stopped State** [pkg/drivers/kic/oci/oci.go:664-678]()
   - Polls container status with exponential backoff
   - Timeout: 20 seconds
   - Prevents stuck containers (issue #7657)

**Sources:** [pkg/drivers/kic/oci/oci.go:654-681]()

## SSH Access Configuration

```mermaid
sequenceDiagram
    participant Driver
    participant SSH as "ssh Package"
    participant Runner as "KICRunner"
    participant Container
    
    Driver->>SSH: GenerateSSHKey(keyPath)
    SSH-->>Driver: Private/public key pair
    
    Driver->>Runner: NewFileAsset(publicKey)
    Driver->>Runner: Copy(fileAsset)
    Runner->>Container: Copy to /home/docker/.ssh/
    
    Driver->>Runner: RunCmd("chown docker:docker ...")
    Runner->>Container: Set ownership
    
    alt Windows Host
        Driver->>Driver: Get current user SID
        Driver->>Driver: icacls to restrict permissions
    end
```

**Sources:** [pkg/drivers/kic/kic.go:222-284]()

### SSH Key Generation

The `prepareSSH()` method configures SSH access:

1. **Generate Keys** [pkg/drivers/kic/kic.go:224-228]()
   - Uses `ssh.GenerateSSHKey()` from libmachine
   - Stores in `StorePath/id_rsa` and `StorePath/id_rsa.pub`

2. **Copy Public Key** [pkg/drivers/kic/kic.go:230-243]()
   - Creates `FileAsset` from public key
   - Copies to `/home/docker/.ssh/authorized_keys`
   - Uses `KICRunner` which executes `docker/podman cp`

3. **Set Permissions** [pkg/drivers/kic/kic.go:256-258]()
   - Changes ownership to `docker:docker`
   - Ensures SSH can read the authorized_keys file

4. **Windows-Specific Handling** [pkg/drivers/kic/kic.go:260-281]()
   - Uses PowerShell to get current user SID
   - Applies ACLs with `icacls` to restrict key file access
   - Required for SSH tunnel security

**Sources:** [pkg/drivers/kic/kic.go:222-284]()

### SSH Connection Details

The driver provides SSH connection information:

| Method | Returns | Notes |
|--------|---------|-------|
| `GetSSHHostname()` | `DaemonHost(driver)` | Host where OCI daemon runs |
| `GetSSHPort()` | `ForwardedPort(SSHPort)` | Dynamically assigned host port |
| `GetSSHUsername()` | `"docker"` | Fixed username |
| `GetSSHKeyPath()` | `StorePath/id_rsa` | Private key location |

**Sources:** [pkg/drivers/kic/kic.go:305-330]()

## System Information Retrieval

The `oci.DaemonInfo()` function queries OCI runtime capabilities:

### Docker Info Structure

```mermaid
graph LR
    Info["SysInfo Struct"]
    DockerCmd["docker system info"]
    PodmanCmd["podman system info"]
    
    DockerCmd --> Parse["Parse JSON"]
    PodmanCmd --> Parse
    Parse --> Info
    
    Info --> CPUs["CPUs: int"]
    Info --> Memory["TotalMemory: int64"]
    Info --> OSType["OSType: string"]
    Info --> Swarm["Swarm: bool"]
    Info --> Rootless["Rootless: bool"]
    Info --> Storage["StorageDriver: string"]
```

**Sources:** [pkg/drivers/kic/oci/info.go:29-76]()

### Cached System Info

The `CachedDaemonInfo()` function memoizes daemon information:

- Executes `docker system info --format '{{json .}}'` or `podman system info --format json`
- Caches result for subsequent calls to avoid repeated execution
- Returns `SysInfo` struct with normalized fields across Docker and Podman

**Sources:** [pkg/drivers/kic/oci/info.go:46-57]()

### Daemon Availability Checks

Used by driver registry for status checking:

| Check | Purpose | Error Handling |
|-------|---------|----------------|
| Version check | Verify daemon running | Maps to reason codes |
| Info check | Validate configuration | Checks for swarm mode, Windows containers |
| Security options | Detect rootless mode | Parses SecurityOptions array |

**Sources:** [pkg/minikube/registry/drvs/docker/docker.go:99-149]()

## Driver Registration

The Docker driver is registered at package init:

```go
registry.Register(registry.DriverDef{
    Name:     driver.Docker,
    Config:   configure,
    Init:     func() drivers.Driver { return kic.NewDriver(kic.Config{OCIBinary: oci.Docker}) },
    Status:   status,
    Default:  true,
    Priority: registry.HighlyPreferred,
})
```

**Sources:** [pkg/minikube/registry/drvs/docker/docker.go:49-60]()

### Configuration Function

The `configure()` function translates `ClusterConfig` to `kic.Config`:

1. **Parse Volume Mounts** [pkg/minikube/registry/drvs/docker/docker.go:63-70]()
   - Converts `ContainerVolumeMounts` strings to `oci.Mount` structs
   - Format: `[host-path:]container-path[:<options>]`

2. **Port Mappings** [pkg/minikube/registry/drvs/docker/docker.go:74-76]()
   - Adds `-p` flags for each `ExposedPorts`

3. **Create Driver** [pkg/minikube/registry/drvs/docker/docker.go:78-96]()
   - Sets `OCIBinary` to `oci.Docker`
   - Passes cluster and node configuration

**Sources:** [pkg/minikube/registry/drvs/docker/docker.go:62-97]()

### Status Checking

The `status()` function validates Docker availability:

1. **Version Check** [pkg/minikube/registry/drvs/docker/docker.go:100-103]()
   - Executes `docker version --format "{{.Server.Os}}-{{.Server.Version}}:{{.Server.Platform.Name}}"`
   - Parses for minimum version requirements (18.09.0)
   - Detects Windows containers (unsupported)

2. **Daemon Info** [pkg/minikube/registry/drvs/docker/docker.go:136-149]()
   - Calls `CachedDaemonInfo("docker")`
   - Checks for errors and swarm mode

3. **Overlay Module** (Linux only) [pkg/minikube/registry/drvs/docker/docker.go:308-332]()
   - Checks `/sys/module/overlay` or `/sys/module/overlay2`
   - Suggests `modprobe overlay` if missing

**Sources:** [pkg/minikube/registry/drvs/docker/docker.go:99-333]()

## Error Handling

The driver defines specific error types:

| Error | Trigger | Handling |
|-------|---------|----------|
| `ErrWindowsContainers` | Docker running Windows containers | Exit with reason code |
| `ErrCPUCountLimit` | CPUs exceed host limit | Return from `CreateContainer()` |
| `ErrIPinUse` | Static IP already assigned | Return from `CreateContainer()` |
| `ErrInsufficientDockerStorage` | No space for preload extraction | Return from `Create()` |
| `ErrExitedUnexpectedly` | Container fails to start | Return with logs |
| `ErrDaemonInfo` | Cannot query daemon | Return from status check |

**Sources:** [pkg/drivers/kic/oci/oci.go:150-286](), [pkg/drivers/kic/kic.go:197-209]()

## Labels and Metadata

Containers and volumes are labeled for ownership tracking:

| Label Key | Value | Usage |
|-----------|-------|-------|
| `created_by.minikube.sigs.k8s.io` | `"true"` | Identifies minikube-created resources |
| `name.minikube.sigs.k8s.io` | `<profile-name>` | Associates with cluster profile |
| `mode.minikube.sigs.k8s.io` | `<node-name>` | Identifies specific node |
| `role.minikube.sigs.k8s.io` | `<role>` | Distinguishes control-plane vs worker |

These labels enable bulk operations like `ListContainersByLabel()` and `DeleteAllVolumesByLabel()`.

**Sources:** [pkg/drivers/kic/oci/types.go:27-44](), [pkg/drivers/kic/kic.go:83-86]()

---

# Page: VM Drivers and ISO Management

# VM Drivers and ISO Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Makefile](Makefile)
- [cmd/minikube/cmd/start.go](cmd/minikube/cmd/start.go)
- [cmd/minikube/cmd/start_flags.go](cmd/minikube/cmd/start_flags.go)
- [cmd/minikube/cmd/start_test.go](cmd/minikube/cmd/start_test.go)
- [deploy/iso/minikube-iso/package/crun-latest/Config.in](deploy/iso/minikube-iso/package/crun-latest/Config.in)
- [deploy/iso/minikube-iso/package/crun-latest/crun-latest.hash](deploy/iso/minikube-iso/package/crun-latest/crun-latest.hash)
- [deploy/iso/minikube-iso/package/crun-latest/crun-latest.mk](deploy/iso/minikube-iso/package/crun-latest/crun-latest.mk)
- [hack/kicbase_version/os-package-list.txt](hack/kicbase_version/os-package-list.txt)
- [pkg/drivers/kic/types.go](pkg/drivers/kic/types.go)
- [pkg/drivers/none/none.go](pkg/drivers/none/none.go)
- [pkg/minikube/bootstrapper/bootstrapper.go](pkg/minikube/bootstrapper/bootstrapper.go)
- [pkg/minikube/bootstrapper/certs.go](pkg/minikube/bootstrapper/certs.go)
- [pkg/minikube/bootstrapper/certs_test.go](pkg/minikube/bootstrapper/certs_test.go)
- [pkg/minikube/bootstrapper/kubeadm/kubeadm.go](pkg/minikube/bootstrapper/kubeadm/kubeadm.go)
- [pkg/minikube/cluster/cluster.go](pkg/minikube/cluster/cluster.go)
- [pkg/minikube/config/types.go](pkg/minikube/config/types.go)
- [pkg/minikube/constants/constants.go](pkg/minikube/constants/constants.go)
- [pkg/minikube/download/iso.go](pkg/minikube/download/iso.go)
- [pkg/minikube/node/config.go](pkg/minikube/node/config.go)
- [pkg/minikube/node/start.go](pkg/minikube/node/start.go)
- [pkg/util/constants.go](pkg/util/constants.go)
- [site/content/en/docs/commands/start.md](site/content/en/docs/commands/start.md)
- [site/content/en/docs/tutorials/nvidia.md](site/content/en/docs/tutorials/nvidia.md)

</details>



## Purpose and Scope

This document describes minikube's VM-based driver system and the ISO boot image infrastructure. VM drivers (KVM, VirtualBox, Hyperkit, Hyper-V, QEMU, vfkit) use a custom Linux ISO to create and boot virtual machines that run Kubernetes clusters. This page covers ISO creation, distribution, caching, and how VM drivers consume the ISO during cluster provisioning.

For information about container-based drivers (Docker, Podman), see [KIC (Kubernetes in Container) Driver](#3.2). For driver selection and registration logic, see [Driver Registry and Selection](#3.1).

---

## ISO Boot Image Overview

The minikube ISO is a minimal Linux distribution based on Buildroot that serves as the boot image for VM-based drivers. It contains the kernel, system utilities, container runtimes, and tools necessary to run Kubernetes.

### ISO Purpose and Components

The ISO provides:
- **Linux Kernel**: Optimized for virtualization with VirtioFS support [Makefile:63]()
- **Container Runtimes**: Docker, containerd, CRI-O pre-installed
- **System Services**: systemd, networking, SSH server
- **Kubernetes Prerequisites**: CNI plugins, crun/runc, conntrack
- **Hardware Support**: Architecture-specific builds for amd64 and arm64

The current ISO version is defined in the Makefile and embedded into the minikube binary at compile time:

```
ISO_VERSION ?= v1.37.0-1765965980-22186
```

Sources: [Makefile:27](), [pkg/minikube/constants/constants.go]()

### Architecture Support

Minikube builds separate ISO images for different architectures:

| Architecture | ISO Output File | Boot Type |
|-------------|-----------------|-----------|
| x86_64 (amd64) | minikube-amd64.iso | BIOS (ISO9660) |
| aarch64 (arm64) | minikube-arm64.iso | EFI (boot.iso) |

The x86_64 ISO uses BIOS boot for compatibility with KVM AppArmor and Hyper-V Gen 2 issues [Makefile:296-301]().

Sources: [Makefile:290-301](), [CHANGELOG.md:62]()

---

## ISO Building Process

```mermaid
graph TD
    subgraph "Build Initiation"
        MakeTarget["make minikube-iso-x86_64<br/>or minikube-iso-aarch64"]
        ISOPrepare["iso-prepare-%<br/>Create rootfs overlay<br/>Set version.json"]
    end
    
    subgraph "Buildroot Setup"
        BuildrootClone["Clone Buildroot 2025.02<br/>from GitHub"]
        PatchBuildroot["Apply Patches<br/>- Remove sysdig<br/>- Update go.hash"]
        LoadDefconfig["Load minikube_*_defconfig<br/>from deploy/iso/minikube-iso"]
    end
    
    subgraph "Package Building"
        HostPython["Build host-python3"]
        Packages["Build Packages<br/>- Linux kernel<br/>- Docker/containerd/CRI-O<br/>- crun 1.23.1<br/>- CNI plugins 1.8.0<br/>- systemd"]
        RootFS["Generate Root Filesystem<br/>with overlay files"]
    end
    
    subgraph "ISO Generation"
        X86ISO["x86_64: rootfs.iso9660<br/>BIOS bootable"]
        ARM64ISO["aarch64: boot.iso<br/>EFI bootable"]
        Output["Output to out/<br/>minikube-{amd64|arm64}.iso"]
    end
    
    MakeTarget --> ISOPrepare
    ISOPrepare --> BuildrootClone
    BuildrootClone --> PatchBuildroot
    PatchBuildroot --> LoadDefconfig
    LoadDefconfig --> HostPython
    HostPython --> Packages
    Packages --> RootFS
    RootFS --> X86ISO
    RootFS --> ARM64ISO
    X86ISO --> Output
    ARM64ISO --> Output
```

**Diagram: ISO Build Pipeline using Buildroot**

### Buildroot Infrastructure

Minikube uses Buildroot to create a minimal, reproducible Linux distribution. The build process is orchestrated through Makefile targets:

**Build Targets**:
- `minikube-iso-x86_64`: Build ISO for x86_64/amd64 [Makefile:293]()
- `minikube-iso-aarch64`: Build ISO for aarch64/arm64 [Makefile:293]()
- `iso-menuconfig-%`: Configure Buildroot options [Makefile:323-326]()
- `linux-menuconfig-%`: Configure kernel options [Makefile:329-332]()

The build process:

1. **Clone Buildroot**: Downloads Buildroot 2025.02 if not present [Makefile:310-320]()
2. **Apply Configuration**: Uses `BR2_EXTERNAL` to add minikube-specific packages [Makefile:48]()
3. **Prepare Overlay**: Copies version information and binaries to rootfs overlay [Makefile:304-308]()
4. **Build**: Executes Buildroot with minikube defconfig [Makefile:294-295]()
5. **Generate ISO**: Creates bootable ISO from rootfs [Makefile:296-301]()

### Configuration Structure

```
deploy/iso/minikube-iso/
├── arch/
│   ├── x86_64/
│   │   └── Config.in.tmpl          # x86_64-specific config
│   └── aarch64/
│       └── Config.in.tmpl          # aarch64-specific config
├── board/minikube/
│   ├── x86_64/
│   │   ├── rootfs-overlay/         # Files copied to root filesystem
│   │   │   ├── etc/VERSION         # ISO version marker
│   │   │   ├── version.json        # Build metadata
│   │   │   └── usr/bin/auto-pause  # Auto-pause binary
│   │   └── minikube_x86_64_defconfig
│   └── aarch64/
│       ├── rootfs-overlay/
│       └── minikube_aarch64_defconfig
├── package/                         # Custom packages
│   ├── crun-latest/                # crun 1.23.1 OCI runtime
│   ├── docker/                     # Docker Engine
│   └── ...
└── Config.in                        # Buildroot package list
```

Sources: [Makefile:293-332](), [deploy/iso/minikube-iso/package/crun-latest/crun-latest.mk:7-8]()

### Key Package Versions

The ISO includes specific versions of critical components:

| Component | Version | Purpose |
|-----------|---------|---------|
| Buildroot | 2025.02 | Build system |
| Linux Kernel | 6.6.95 (longterm) | VM kernel with VirtioFS |
| Docker | 28.4.0 | Container runtime |
| containerd | 2.2.0 | Container runtime |
| CRI-O | 1.34.3 | Container runtime |
| crun | 1.23.1 | OCI runtime (lightweight) |
| CNI plugins | 1.8.0 | Networking |
| cri-dockerd | 0.4.0 | Docker CRI adapter |

Sources: [CHANGELOG.md:64-67](), [deploy/iso/minikube-iso/package/crun-latest/crun-latest.mk:7]()

---

## ISO Download and Caching

```mermaid
graph TD
    subgraph "ISO URL Resolution"
        StartCmd["minikube start<br/>--driver=kvm2"]
        CheckDriver{"driver.IsVM()<br/>&&<br/>!driver.IsSSH()"}
        GetURLs["download.DefaultISOURLs()"]
    end
    
    subgraph "Default URL Sources"
        GCS["1. Google Cloud Storage<br/>gs://minikube-builds/iso/22186/<br/>minikube-v1.37.0-...-{amd64|arm64}.iso"]
        GitHub["2. GitHub Releases<br/>github.com/kubernetes/minikube/<br/>releases/download/.../minikube-....iso"]
        Aliyun["3. Aliyun Mirror (China)<br/>kubernetes.oss-cn-hangzhou.aliyuncs.com/<br/>minikube/iso/..."]
    end
    
    subgraph "Download Process"
        IterateURLs["Iterate through URL list"]
        AcquireLock["Acquire file mutex<br/>10 minute timeout"]
        CheckCache{"ISO exists<br/>in cache?"}
        Download["Download ISO<br/>with SHA256 checksum"]
        WriteCache["Write to<br/>~/.minikube/cache/iso/"]
        ReleaseLock["Release mutex"]
    end
    
    subgraph "Driver Integration"
        SetMinikubeISO["cc.MinikubeISO =<br/>file:///path/to/iso"]
        ProvisionVM["Provision VM<br/>with ISO"]
    end
    
    StartCmd --> CheckDriver
    CheckDriver -->|Yes| GetURLs
    CheckDriver -->|No| Skip["Skip ISO<br/>(KIC/SSH driver)"]
    GetURLs --> GCS
    GetURLs --> GitHub
    GetURLs --> Aliyun
    
    GCS --> IterateURLs
    GitHub --> IterateURLs
    Aliyun --> IterateURLs
    
    IterateURLs --> AcquireLock
    AcquireLock --> CheckCache
    CheckCache -->|Yes| ReleaseLock
    CheckCache -->|No| Download
    Download --> WriteCache
    WriteCache --> ReleaseLock
    ReleaseLock --> SetMinikubeISO
    SetMinikubeISO --> ProvisionVM
```

**Diagram: ISO Download and Caching Flow**

### Download URL Strategy

The `download.DefaultISOURLs()` function returns a prioritized list of ISO sources [pkg/minikube/download/iso.go:42-51]():

1. **Google Cloud Storage (Primary)**: Fast, reliable, global CDN
   ```
   https://storage.googleapis.com/minikube-builds/iso/22186/
       minikube-v1.37.0-1765965980-22186-amd64.iso
   ```

2. **GitHub Releases (Fallback)**: Official release artifacts
   ```
   https://github.com/kubernetes/minikube/releases/download/v1.37.0/
       minikube-v1.37.0-1765965980-22186-amd64.iso
   ```

3. **Aliyun Mirror (China)**: For users in China
   ```
   https://kubernetes.oss-cn-hangzhou.aliyuncs.com/minikube/iso/
       minikube-v1.37.0-1765965980-22186-amd64.iso
   ```

The architecture suffix (`amd64` or `arm64`) is automatically selected based on `runtime.GOARCH`.

Sources: [pkg/minikube/download/iso.go:42-51]()

### Caching Mechanism

**Cache Location**: `~/.minikube/cache/iso/` (via `detect.ISOCacheDir()`)

The download process implements several safety mechanisms:

1. **Mutex Locking**: Prevents concurrent downloads of the same ISO [pkg/minikube/download/iso.go:123-130]()
   ```go
   spec := lock.PathMutexSpec(dst)
   spec.Timeout = 10 * time.Minute
   releaser, err := mutex.Acquire(spec)
   ```

2. **Existence Check**: Skips download if ISO already cached [pkg/minikube/download/iso.go:132-134]()

3. **SHA256 Verification**: Downloads checksum file unless `--skip-checksum` used [pkg/minikube/download/iso.go:138-141]()
   ```go
   urlWithChecksum := isoURL + "?checksum=file:" + isoURL + ".sha256"
   ```

4. **Fallback URLs**: Tries next URL if download fails [pkg/minikube/download/iso.go:84-104]()

**Local File URIs**: When the ISO is cached, it's converted to a `file://` URI for use by VM drivers [pkg/minikube/download/iso.go:54-67]().

Sources: [pkg/minikube/download/iso.go:84-144](), [cmd/minikube/cmd/start.go:371-377]()

### Custom ISO URLs

Users can specify custom ISO URLs via the `--iso-url` flag:

```bash
minikube start --driver=kvm2 \
    --iso-url=https://my-mirror.com/custom.iso
```

Multiple URLs can be provided for fallback [site/content/en/docs/commands/start.md:75]():
```bash
--iso-url strings    Locations to fetch the minikube ISO from.
```

Sources: [cmd/minikube/cmd/start_flags.go:171](), [site/content/en/docs/commands/start.md:75]()

---

## VM Driver Architecture

```mermaid
graph TB
    subgraph "VM Driver Types"
        KVM["KVM/KVM2 Driver<br/>Linux hypervisor<br/>libvirt integration"]
        VBox["VirtualBox Driver<br/>Cross-platform<br/>Oracle VirtualBox API"]
        HyperKit["Hyperkit Driver<br/>macOS hypervisor<br/>xhyve-based"]
        HyperV["Hyper-V Driver<br/>Windows hypervisor<br/>PowerShell integration"]
        QEMU["QEMU Driver<br/>Cross-platform<br/>socket_vmnet support"]
        Vfkit["vfkit Driver<br/>macOS Virtualization.framework"]
        Krunkit["krunkit Driver<br/>macOS with GPU support"]
    end
    
    subgraph "Shared ISO Integration"
        ISOPath["ClusterConfig.MinikubeISO<br/>file:///path/to/iso"]
        VMCreate["Driver.Create()<br/>provision VM with ISO"]
        ISOMount["Mount ISO as boot device<br/>or use as boot source"]
        FirstBoot["First boot from ISO<br/>Initialize system"]
    end
    
    subgraph "Driver-Specific Configuration"
        KVMConfig["KVM: --kvm-network, --kvm-gpu<br/>--kvm-qemu-uri, --kvm-numa-count"]
        VBoxConfig["VirtualBox: --host-only-cidr<br/>--nat-nic-type, --no-vtx-check"]
        HyperKitConfig["Hyperkit: --hyperkit-vpnkit-sock<br/>--hyperkit-vsock-ports"]
        HyperVConfig["Hyper-V: --hyperv-virtual-switch<br/>--hyperv-use-external-switch"]
        QEMUConfig["QEMU: --qemu-firmware-path<br/>--socket-vmnet-path"]
    end
    
    subgraph "Post-Boot Configuration"
        SSHConnect["SSH into VM<br/>port 22"]
        ConfigureRuntime["Configure container runtime<br/>Docker/containerd/CRI-O"]
        SetupK8s["Setup Kubernetes<br/>via kubeadm"]
    end
    
    KVM --> ISOPath
    VBox --> ISOPath
    HyperKit --> ISOPath
    HyperV --> ISOPath
    QEMU --> ISOPath
    Vfkit --> ISOPath
    Krunkit --> ISOPath
    
    ISOPath --> VMCreate
    VMCreate --> ISOMount
    ISOMount --> FirstBoot
    
    KVM --> KVMConfig
    VBox --> VBoxConfig
    HyperKit --> HyperKitConfig
    HyperV --> HyperVConfig
    QEMU --> QEMUConfig
    
    FirstBoot --> SSHConnect
    SSHConnect --> ConfigureRuntime
    ConfigureRuntime --> SetupK8s
```

**Diagram: VM Driver ISO Integration**

### ISO Usage in VM Provisioning

When starting a cluster with a VM driver, the process follows this sequence:

1. **Driver Selection**: User specifies `--driver=kvm2` (or auto-selected) [cmd/minikube/cmd/start.go:307-315]()

2. **ISO Download**: If VM driver and not SSH driver [cmd/minikube/cmd/start.go:371-377]()
   ```go
   if driver.IsVM(driverName) && !driver.IsSSH(driverName) {
       urlString, err := download.ISO(viper.GetStringSlice(isoURL), 
                                     cmd.Flags().Changed(isoURL))
       cc.MinikubeISO = urlString
   }
   ```

3. **VM Creation**: Driver creates VM with ISO as boot device
   - Allocates memory, CPU, disk resources
   - Configures networking (NAT, host-only, bridged)
   - Mounts ISO for booting

4. **Boot Process**: VM boots from ISO
   - Linux kernel loads
   - systemd initializes services
   - SSH server starts on port 22

5. **Post-Boot Setup**: minikube connects via SSH [pkg/minikube/node/start.go:393]()
   - Configures container runtime
   - Sets up certificates
   - Bootstraps Kubernetes with kubeadm

Sources: [cmd/minikube/cmd/start.go:307-408](), [pkg/minikube/node/start.go:96-258]()

### Driver-Specific ISO Handling

Different VM drivers handle the ISO differently:

**KVM2 Driver**:
- Uses libvirt to attach ISO as CD-ROM device
- Supports GPU passthrough with `--kvm-gpu` [site/content/en/docs/commands/start.md:78]()
- Network configuration via `--kvm-network` [site/content/en/docs/commands/start.md:80]()
- QEMU URI customization: `--kvm-qemu-uri` [site/content/en/docs/commands/start.md:82]()

**VirtualBox Driver**:
- Attaches ISO to IDE controller
- BIOS boot from ISO
- Host-only networking: `--host-only-cidr` [site/content/en/docs/commands/start.md:63]()
- NIC types: `--host-only-nic-type`, `--nat-nic-type` [site/content/en/docs/commands/start.md:64,96]()
- Deprecated on macOS 13+ [CHANGELOG.md:29]()

**Hyperkit Driver** (macOS):
- Uses ISO as boot image with xhyve
- VPNKit integration: `--hyperkit-vpnkit-sock` [site/content/en/docs/commands/start.md:65]()
- VSock ports: `--hyperkit-vsock-ports` [site/content/en/docs/commands/start.md:66]()
- **Deprecated** - use vfkit instead [cmd/minikube/cmd/start.go:422-433]()

**Hyper-V Driver** (Windows):
- BIOS boot (not Gen 2 EFI due to ISO compatibility)
- Virtual switch management [site/content/en/docs/commands/start.md:67-69]()

**QEMU Driver**:
- Uses QEMU to boot ISO directly
- Firmware path customization: `--qemu-firmware-path` [site/content/en/docs/commands/start.md:107]()
- socket_vmnet support for networking [site/content/en/docs/commands/start.md:110-111]()

**vfkit Driver** (macOS):
- Preferred driver on macOS [CHANGELOG.md:142]()
- Uses macOS Virtualization.framework
- VirtioFS support for fast mounts [CHANGELOG.md:62]()

**krunkit Driver** (macOS):
- GPU acceleration support [CHANGELOG.md:10]()
- Based on vfkit with Metal GPU passthrough

Sources: [site/content/en/docs/commands/start.md:63-119](), [cmd/minikube/cmd/start.go:410-433](), [CHANGELOG.md:10,142]()

### None Driver (Bare Metal)

The "none" driver is a special case that runs Kubernetes directly on the host without a VM or ISO:

```go
// pkg/drivers/none/none.go
type Driver struct {
    *drivers.BaseDriver
    *common.CommonDriver
    URL     string
    runtime cruntime.Manager
    exec    command.Runner
}
```

It does not use the ISO system at all. Instead:
- Uses host's container runtime directly [pkg/drivers/none/none.go:65-66]()
- Runs Kubernetes binaries on host
- Requires root/sudo access
- Primarily for CI/CD and testing

Sources: [pkg/drivers/none/none.go:47-78]()

---

## ISO Versioning and Release Process

### Version Format

ISO versions follow this format:
```
v<MAJOR>.<MINOR>.<PATCH>-<TIMESTAMP>-<BUILD_ID>
```

Example: `v1.37.0-1765965980-22186`

- **v1.37.0**: Minikube release version
- **1765965980**: Unix timestamp of build
- **22186**: Build identifier

The version is embedded in multiple locations:
- **Makefile**: `ISO_VERSION` variable [Makefile:27]()
- **ISO filesystem**: `/etc/VERSION` file [Makefile:306]()
- **version.json**: Metadata in ISO [Makefile:305]()

Sources: [Makefile:27,165,305-306]()

### Version Checking

When starting a cluster, minikube validates the ISO version matches the binary:

```go
// cmd/minikube/cmd/start.go
func validateBuiltImageVersion(r command.Runner, driverName string) {
    res, err := r.RunCmd(exec.Command("cat", "/version.json"))
    var versionDetails versionJSON
    json.Unmarshal(res.Stdout.Bytes(), &versionDetails)
    
    if !imageMatchesBinaryVersion(versionDetails.MinikubeVersion, 
                                  version.GetVersion()) {
        out.WarningT("Image was not built for the current minikube version")
    }
}
```

**Version Mapping**: Some binary versions share the same ISO [cmd/minikube/cmd/start.go:469-476]():
```go
mappedVersions := map[string]string{
    "v1.31.1": "v1.31.0",  // v1.31.1 binary uses v1.31.0 ISO
    "v1.31.2": "v1.31.0",
}
```

Sources: [cmd/minikube/cmd/start.go:435-476]()

### Release Process

ISO images are released alongside minikube binaries:

1. **Build ISOs**: `make release-iso` target [Makefile:772-777]()
   ```makefile
   release-iso: minikube-iso-aarch64 minikube-iso-x86_64 checksum
       gsutil cp out/minikube-amd64.iso gs://$(ISO_BUCKET)/minikube-$(ISO_VERSION)-amd64.iso
       gsutil cp out/minikube-arm64.iso gs://$(ISO_BUCKET)/minikube-$(ISO_VERSION)-arm64.iso
   ```

2. **Upload to GCS**: ISOs uploaded to Google Cloud Storage bucket
   - Bucket: `gs://minikube/iso/`
   - Path includes build ID for organization

3. **GitHub Release**: Attached to GitHub release as artifacts

4. **Mirror Distribution**: Synced to Aliyun for China users

5. **Verify Availability**: `make verify-iso` checks ISO exists in GCS [Makefile:537-540]()

Sources: [Makefile:772-777,537-540]()

---

## Driver-Specific Features

### GPU Support

**KVM2 with NVIDIA GPU**:
```bash
minikube start --driver=kvm2 --kvm-gpu
```

Enables GPU passthrough for ML workloads. Requires host NVIDIA drivers [site/content/en/docs/commands/start.md:78]().

**krunkit with GPU**:
```bash
minikube start --driver=krunkit --gpus=all
```

Supports GPU acceleration on Apple Silicon using Metal [CHANGELOG.md:10]().

Sources: [site/content/en/docs/tutorials/nvidia.md:1-149](), [CHANGELOG.md:10]()

### VirtioFS Mounts

Modern drivers (vfkit, krunkit, QEMU) support VirtioFS for fast filesystem sharing:

- Enabled in ISO kernel [CHANGELOG.md:62]()
- Faster than 9P protocol
- Near-native filesystem performance

Configuration:
```bash
minikube start --driver=vfkit --mount-type=virtiofs
```

Sources: [CHANGELOG.md:15,62](), [pkg/minikube/constants/constants.go:169]()

### Networking Options

**KVM2 Network**:
- `--kvm-network=default`: Use libvirt default network
- Custom network: `--kvm-network=minikube-net`

**VirtualBox CIDR**:
- `--host-only-cidr=192.168.59.1/24`: Host-only network subnet

**Hyper-V Switch**:
- `--hyperv-virtual-switch=External`: Use specific virtual switch
- `--hyperv-use-external-switch`: Prefer external over default switch

Sources: [site/content/en/docs/commands/start.md:63-69,80]()

---

## Troubleshooting and Maintenance

### Common Issues

**ISO Download Failures**:
- Check network connectivity to GCS/GitHub
- Verify firewall/proxy settings
- Use `--iso-url` with custom mirror
- Check cache directory permissions: `~/.minikube/cache/iso/`

**Version Mismatch Warnings**:
```
Image was not built for the current minikube version.
Expected: v1.37.0 -> Actual: v1.36.0
```
Solution: Delete cluster and recreate with `minikube delete && minikube start`

**Outdated ISO**:
- ISO is cached and not automatically updated
- Delete cache: `rm ~/.minikube/cache/iso/*`
- Specify `--force` to ignore version warnings

Sources: [cmd/minikube/cmd/start.go:435-454]()

### Manual ISO Building

For development or custom ISOs:

```bash
# Build for x86_64
make minikube-iso-x86_64

# Build for arm64
make minikube-iso-aarch64

# Configure Buildroot
make iso-menuconfig-x86_64

# Configure kernel
make linux-menuconfig-x86_64
```

Output: `out/minikube-{amd64|arm64}.iso`

**Use custom ISO**:
```bash
minikube start --driver=kvm2 \
    --iso-url=file:///home/user/minikube/out/minikube-amd64.iso
```

Sources: [Makefile:293-332]()

### ISO Container

For building ISO in Docker:
```bash
make iso_in_docker
```

Enters an interactive shell in the ISO build container with Buildroot environment [Makefile:343-346]().

Sources: [Makefile:343-346]()

---

## Summary

VM drivers in minikube rely on a custom Buildroot-based Linux ISO for creating virtual machines. The ISO contains all necessary components to run Kubernetes, including the kernel, container runtimes, and system utilities. The download and caching system ensures efficient cluster creation across multiple profiles, while driver-specific configurations allow fine-tuning of VM parameters. The ISO versioning system ensures compatibility between the minikube binary and the boot image, with warnings when mismatches occur.

Key takeaways:
- **ISO is required only for VM drivers** (KVM, VirtualBox, Hyperkit, etc.)
- **Buildroot-based** with 2025.02 as base
- **Multi-architecture support** (x86_64, aarch64)
- **Cached locally** in `~/.minikube/cache/iso/`
- **Triple-mirror strategy** (GCS, GitHub, Aliyun)
- **Version-locked** to minikube binary with fallback mappings

Sources: [Makefile:27-332](), [pkg/minikube/download/iso.go:1-145](), [cmd/minikube/cmd/start.go:371-377,435-476]()

---

# Page: Container Runtime Management

# Container Runtime Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/minikube/cmd/image.go](cmd/minikube/cmd/image.go)
- [pkg/minikube/cruntime/containerd.go](pkg/minikube/cruntime/containerd.go)
- [pkg/minikube/cruntime/cri.go](pkg/minikube/cruntime/cri.go)
- [pkg/minikube/cruntime/crio.go](pkg/minikube/cruntime/crio.go)
- [pkg/minikube/cruntime/cruntime.go](pkg/minikube/cruntime/cruntime.go)
- [pkg/minikube/cruntime/cruntime_test.go](pkg/minikube/cruntime/cruntime_test.go)
- [pkg/minikube/cruntime/docker.go](pkg/minikube/cruntime/docker.go)
- [pkg/minikube/machine/build_images.go](pkg/minikube/machine/build_images.go)
- [pkg/minikube/machine/cache_images.go](pkg/minikube/machine/cache_images.go)
- [pkg/minikube/reason/reason.go](pkg/minikube/reason/reason.go)
- [site/content/en/docs/commands/image.md](site/content/en/docs/commands/image.md)
- [site/content/en/docs/contrib/errorcodes.en.md](site/content/en/docs/contrib/errorcodes.en.md)

</details>



This page provides an overview of how minikube manages container runtimes (Docker, containerd, and CRI-O) through a unified abstraction layer. Container runtimes are responsible for executing and managing containers within Kubernetes clusters.

**Related Pages:**
- For detailed interface documentation, see [Runtime Abstraction Interface](#4.1)
- For Docker-specific implementation, see [Docker Runtime Implementation](#4.2)
- For containerd and CRI-O details, see [containerd and CRI-O Runtimes](#4.3)
- For image caching and preloading, see [Image and Cache Management](#6)

## Architecture Overview

Minikube's container runtime management is built around the `cruntime.Manager` interface defined in [pkg/minikube/cruntime/cruntime.go:77-140](). This interface provides a unified abstraction over Docker, containerd, and CRI-O, enabling consistent runtime operations regardless of the underlying implementation.

### cruntime.Manager Interface and Implementations

```mermaid
classDiagram
    class Manager {
        <<interface>>
        +Name() string
        +Version() string
        +Enable(disOthers bool, cgroupDriver string, inUserNamespace bool) error
        +Disable() error
        +Active() bool
        +Available() error
        +SocketPath() string
        +CGroupDriver() string
        +KubeletOptions() map[string]string
        +LoadImage(path string) error
        +PullImage(name string) error
        +SaveImage(name string, path string) error
        +BuildImage(...) error
        +RemoveImage(name string) error
        +TagImage(source string, target string) error
        +PushImage(name string) error
        +ImageExists(name string, sha string) bool
        +ListImages(ListImagesOptions) []ListImage
        +ListContainers(ListContainersOptions) []string
        +KillContainers(ids []string) error
        +StopContainers(ids []string) error
        +PauseContainers(ids []string) error
        +UnpauseContainers(ids []string) error
        +Preload(config.ClusterConfig) error
    }
    
    Manager <|.. Docker
    Manager <|.. Containerd
    Manager <|.. CRIO
    
    class Docker {
        -Socket string
        -Runner CommandRunner
        -UseCRI bool
        -CRIService string
    }
    
    class Containerd {
        -Socket string
        -Runner CommandRunner
        -InsecureRegistry []string
    }
    
    class CRIO {
        -Socket string
        -Runner CommandRunner
    }
    
    class CommandRunner {
        <<interface>>
        +RunCmd() RunResult
        +Copy() error
    }
    
    Docker --> CommandRunner
    Containerd --> CommandRunner
    CRIO --> CommandRunner
```

The `cruntime.New()` factory function in [pkg/minikube/cruntime/cruntime.go:210-254]() instantiates the appropriate runtime implementation based on the `Config.Type` field.

Sources: [pkg/minikube/cruntime/cruntime.go:77-140](), [pkg/minikube/cruntime/cruntime.go:210-254](), [pkg/minikube/cruntime/docker.go:69-80](), [pkg/minikube/cruntime/containerd.go:59-67](), [pkg/minikube/cruntime/crio.go:47-54]()

### Runtime Selection and Instantiation

The `cruntime.New()` function selects and instantiates the runtime based on configuration:

```mermaid
flowchart TD
    Start["cruntime.New(Config)"] --> CheckType{"Config.Type"}
    
    CheckType -->|"docker or empty"| CheckK8sVer{"KubernetesVersion<br/>>= 1.24.0?"}
    CheckType -->|"containerd"| CreateContainerd["Create Containerd struct"]
    CheckType -->|"crio or cri-o"| CreateCRIO["Create CRIO struct"]
    
    CheckK8sVer -->|"Yes"| SetExtSocket["Socket = ExternalDockerCRISocket<br/>/var/run/cri-dockerd.sock<br/>CRIService = cri-docker.socket"]
    CheckK8sVer -->|"No"| SetIntSocket["Socket = InternalDockerCRISocket<br/>/var/run/dockershim.sock<br/>CRIService = empty"]
    
    SetExtSocket --> CreateDocker["Create Docker struct<br/>with UseCRI=true"]
    SetIntSocket --> CreateDockerShim["Create Docker struct<br/>with UseCRI=false"]
    
    CreateDocker --> Return["Return Manager"]
    CreateDockerShim --> Return
    CreateContainerd --> Return
    CreateCRIO --> Return
```

For Kubernetes 1.24+, Docker requires the external `cri-dockerd` adapter since dockershim was removed from Kubernetes. The `ExternalDockerCRISocket` constant is defined in [pkg/minikube/cruntime/docker.go:51]().

Sources: [pkg/minikube/cruntime/cruntime.go:210-254](), [pkg/minikube/cruntime/docker.go:50-51]()

## Supported Runtimes

Minikube supports three container runtimes through the `cruntime.Manager` interface:

| Runtime | Type String | Socket Path | Primary Tools | Implementation |
|---------|-------------|-------------|---------------|----------------|
| **Docker** | `"docker"` or `""` | `/var/run/dockershim.sock` (K8s < 1.24)<br>`/var/run/cri-dockerd.sock` (K8s >= 1.24) | `docker`, `crictl` | [docker.go:69-832]() |
| **containerd** | `"containerd"` | `/run/containerd/containerd.sock` | `ctr`, `crictl` | [containerd.go:59-635]() |
| **CRI-O** | `"crio"` or `"cri-o"` | `/var/run/crio/crio.sock` | `podman`, `crictl` | [crio.go:47-521]() |

The `ValidRuntimes()` function in [pkg/minikube/cruntime/cruntime.go:52-54]() returns the list of supported runtime type strings.

### Runtime Implementations

Each runtime struct embeds common fields and implements runtime-specific operations:

- **Docker** ([pkg/minikube/cruntime/docker.go:69-80]()): Default runtime. For K8s >= 1.24, uses `cri-dockerd` external adapter. Configures daemon via `/etc/docker/daemon.json` and supports GPU pass-through.

- **Containerd** ([pkg/minikube/cruntime/containerd.go:59-67]()): Lightweight CRI-native runtime. Configures `/etc/containerd/config.toml` with pause image, cgroup driver, and registry settings.

- **CRI-O** ([pkg/minikube/cruntime/crio.go:47-54]()): Kubernetes-focused runtime. Configures `/etc/crio/crio.conf.d/02-crio.conf` and supports rootless mode with kernel compatibility checks.

See [Docker Runtime Implementation](#4.2) and [containerd and CRI-O Runtimes](#4.3) for detailed documentation.

Sources: [pkg/minikube/cruntime/cruntime.go:52-54](), [pkg/minikube/cruntime/docker.go:69-80](), [pkg/minikube/cruntime/containerd.go:59-67](), [pkg/minikube/cruntime/crio.go:47-54]()

## Runtime Lifecycle Operations

The `cruntime.Manager` interface defines lifecycle methods implemented by each runtime:

| Method | Purpose | Returns |
|--------|---------|---------|
| `Available()` | Check if runtime binaries exist and CNI plugins are available | error if unavailable |
| `Enable(disOthers bool, cgroupDriver string, inUserNamespace bool)` | Configure and start the runtime service | error on failure |
| `Active()` | Check if runtime service is running | bool |
| `Disable()` | Stop the runtime service | error on failure |

### Runtime Enable Flow

```mermaid
sequenceDiagram
    participant Start as "minikube start"
    participant New as "cruntime.New()"
    participant Runtime as "runtime.Enable()"
    participant disableOthers as "disableOthers()"
    participant SysInit as "sysinit.Manager"
    
    Start->>New: Create runtime with Config
    New-->>Start: Return Manager
    
    Start->>Runtime: Enable(disOthers=true, cgroupDriver, inUserNamespace)
    
    Runtime->>disableOthers: Disable conflicting runtimes
    disableOthers->>SysInit: Disable/Mask other services
    
    Runtime->>Runtime: populateCRIConfig()<br/>Configure /etc/crictl.yaml
    Runtime->>Runtime: Generate runtime config<br/>daemon.json / config.toml / crio.conf
    Runtime->>SysInit: Restart service<br/>docker/containerd/crio
    
    Runtime-->>Start: Runtime enabled
```

The `disableOthers()` function in [pkg/minikube/cruntime/cruntime.go:262-299]() ensures only one runtime is active by disabling conflicting services.

Sources: [pkg/minikube/cruntime/cruntime.go:77-140](), [pkg/minikube/cruntime/cruntime.go:262-299](), [pkg/minikube/cruntime/docker.go:134-207](), [pkg/minikube/cruntime/containerd.go:227-258](), [pkg/minikube/cruntime/crio.go:216-247]()

## Image and Container Operations

The `cruntime.Manager` interface provides methods for managing images and containers:

### Image Operations

| Method | Docker | containerd | CRI-O |
|--------|--------|------------|-------|
| `LoadImage(path)` | `docker load` | `ctr images import` | `podman load` |
| `PullImage(name)` | `docker pull` or `crictl pull` | `crictl pull` | `crictl pull` |
| `SaveImage(name, path)` | `docker save` | `ctr images export` | `podman save` |
| `BuildImage(...)` | `docker build` | `buildctl build` | `podman build` |
| `RemoveImage(name)` | `docker rmi` or `crictl rmi` | `crictl rmi` | `crictl rmi` |
| `TagImage(src, tgt)` | `docker tag` | `ctr images tag` | `podman tag` |
| `PushImage(name)` | `docker push` | `ctr images push` | `podman push` |
| `ListImages(opts)` | `docker images` or `crictl images` | `crictl images` | `crictl images` |
| `ImageExists(name, sha)` | `docker image inspect` | `ctr images ls` | `podman image inspect` |

For CRI-enabled runtimes, `crictl` commands are used via helper functions in [pkg/minikube/cruntime/cri.go:204-329](). The `pullCRIImage()` and `removeCRIImage()` functions provide unified image operations across CRI-compatible runtimes.

### Container Operations

| Method | Implementation |
|--------|----------------|
| `ListContainers(opts)` | `crictl ps` for CRI runtimes, `docker ps` for Docker without CRI |
| `KillContainers(ids)` | `crictl rm --force` or `docker rm -f` |
| `StopContainers(ids)` | `crictl stop --timeout=10` or `docker stop` |
| `PauseContainers(ids)` | `runc pause` (CRI) or `docker pause` |
| `UnpauseContainers(ids)` | `runc resume` (CRI) or `docker unpause` |

The `listCRIContainers()` function in [pkg/minikube/cruntime/cri.go:78-141]() handles container listing for CRI-compatible runtimes with namespace filtering support.

Sources: [pkg/minikube/cruntime/docker.go:249-400](), [pkg/minikube/cruntime/containerd.go:265-434](), [pkg/minikube/cruntime/crio.go:254-356](), [pkg/minikube/cruntime/cri.go:78-329]()

## Integration with Image Management

The `minikube image` commands in [cmd/minikube/cmd/image.go]() use the `cruntime.Manager` interface to perform image operations across all running nodes in a cluster.

### Image Command Flow

```mermaid
flowchart TD
    ImageCmd["minikube image <command>"] --> LoadProfile["config.LoadProfile()"]
    LoadProfile --> GetNodes["Iterate cluster nodes"]
    
    GetNodes --> CheckRunning{"Node state<br/>== Running?"}
    CheckRunning -->|"No"| Skip["Skip node"]
    CheckRunning -->|"Yes"| GetRunner["machine.CommandRunner()"]
    
    GetRunner --> NewRuntime["cruntime.New(Config)"]
    NewRuntime --> ExecOp["Execute operation<br/>via Manager methods"]
    
    ExecOp --> LoadOp["LoadImage()"]
    ExecOp --> PullOp["PullImage()"]
    ExecOp --> BuildOp["BuildImage()"]
    ExecOp --> SaveOp["SaveImage()"]
    ExecOp --> RemoveOp["RemoveImage()"]
    ExecOp --> ListOp["ListImages()"]
    
    LoadOp --> Result["Return result"]
    PullOp --> Result
    BuildOp --> Result
    SaveOp --> Result
    RemoveOp --> Result
    ListOp --> Result
```

Key functions in the image management flow:
- `machine.CacheAndLoadImages()` in [pkg/minikube/machine/cache_images.go:190-202]() - Caches images from host and loads to all profiles
- `machine.LoadCachedImages()` in [pkg/minikube/machine/cache_images.go:77-127]() - Loads cached images using `runtime.LoadImage()`
- `machine.BuildImage()` in [pkg/minikube/machine/build_images.go:46-137]() - Builds images on cluster nodes using `runtime.BuildImage()`

Sources: [cmd/minikube/cmd/image.go:78-247](), [pkg/minikube/machine/cache_images.go:77-202](), [pkg/minikube/machine/build_images.go:46-137]()

## Runtime Configuration

### CGroup Driver Configuration

Each runtime must be configured with a cgroup driver during `Enable()`:

| Driver | Description | Configuration Method |
|--------|-------------|---------------------|
| `cgroupfs` | Native Linux cgroup hierarchy | Set in runtime config files |
| `systemd` | systemd cgroup integration | Set in runtime config files |

The `CGroupDriver()` method detects the current driver:
- **Docker**: Calls `docker info --format={{.CgroupDriver}}` ([docker.go:403-411]())
- **containerd**: Parses `crictl info` JSON and extracts `SystemdCgroup` option ([containerd.go:436-477]())
- **CRI-O**: Parses `crio config` output for `cgroup_manager` ([crio.go:358-376]())

### Socket Paths and Kubelet Integration

The `SocketPath()` method returns the CRI socket path for kubelet configuration:

| Runtime | Socket Path | Kubelet Option (K8s >= 1.24) |
|---------|-------------|------------------------------|
| Docker | `/var/run/cri-dockerd.sock` | `--container-runtime-endpoint=unix:///var/run/cri-dockerd.sock` |
| containerd | `/run/containerd/containerd.sock` | `--container-runtime-endpoint=unix:///run/containerd/containerd.sock` |
| CRI-O | `/var/run/crio/crio.sock` | `--container-runtime-endpoint=unix:///var/run/crio/crio.sock` |

The `KubeletOptions()` method returns a map of kubelet flags. The `kubeletCRIOptions()` helper in [pkg/minikube/cruntime/cri.go:362-370]() generates consistent CRI options for all runtimes in Kubernetes 1.24+.

For detailed runtime-specific configuration, see:
- Docker: [Docker Runtime Implementation](#4.2)
- containerd and CRI-O: [containerd and CRI-O Runtimes](#4.3)

Sources: [pkg/minikube/cruntime/docker.go:103-108](), [pkg/minikube/cruntime/docker.go:403-421](), [pkg/minikube/cruntime/containerd.go:109-115](), [pkg/minikube/cruntime/containerd.go:436-482](), [pkg/minikube/cruntime/crio.go:137-143](), [pkg/minikube/cruntime/crio.go:358-381](), [pkg/minikube/cruntime/cri.go:362-370]()

## Troubleshooting

Each runtime provides methods for troubleshooting:

- `Version()`: Get the current runtime version
- `ContainerLogCmd()`: Generate a command to view container logs
- `SystemLogCmd()`: Generate a command to view runtime system logs

Common troubleshooting commands:

```bash
# Check runtime status
minikube ssh -- systemctl status docker/containerd/crio

# View runtime logs
minikube ssh -- sudo journalctl -u docker/containerd/crio

# List containers
minikube ssh -- sudo crictl ps -a

# View container logs
minikube ssh -- sudo crictl logs <container-id>
```

Sources: [pkg/minikube/cruntime/docker.go:92-100](), [pkg/minikube/cruntime/docker.go:526-547](), [pkg/minikube/cruntime/containerd.go:95-107](), [pkg/minikube/cruntime/containerd.go:509-517](), [pkg/minikube/cruntime/crio.go:123-135](), [pkg/minikube/cruntime/crio.go:408-416]()

## Conclusion

Minikube's container runtime management system provides a flexible framework for supporting multiple container runtimes. By implementing a common interface for all runtimes, Minikube offers consistent functionality regardless of the underlying container technology.

The choice of container runtime affects performance, compatibility, and available features:
- Docker provides the most familiar experience and best compatibility with existing workflows
- containerd offers better performance with direct CRI support
- CRI-O provides a Kubernetes-optimized runtime with security benefits

---

# Page: Runtime Abstraction Interface

# Runtime Abstraction Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/minikube/cmd/image.go](cmd/minikube/cmd/image.go)
- [pkg/minikube/cruntime/containerd.go](pkg/minikube/cruntime/containerd.go)
- [pkg/minikube/cruntime/cri.go](pkg/minikube/cruntime/cri.go)
- [pkg/minikube/cruntime/crio.go](pkg/minikube/cruntime/crio.go)
- [pkg/minikube/cruntime/cruntime.go](pkg/minikube/cruntime/cruntime.go)
- [pkg/minikube/cruntime/cruntime_test.go](pkg/minikube/cruntime/cruntime_test.go)
- [pkg/minikube/cruntime/docker.go](pkg/minikube/cruntime/docker.go)
- [pkg/minikube/machine/build_images.go](pkg/minikube/machine/build_images.go)
- [pkg/minikube/machine/cache_images.go](pkg/minikube/machine/cache_images.go)
- [pkg/minikube/reason/reason.go](pkg/minikube/reason/reason.go)
- [site/content/en/docs/commands/image.md](site/content/en/docs/commands/image.md)
- [site/content/en/docs/contrib/errorcodes.en.md](site/content/en/docs/contrib/errorcodes.en.md)

</details>



## Purpose and Scope

This document describes the container runtime abstraction layer in minikube, specifically the `cruntime.Manager` interface and its implementations. This abstraction provides a unified API for managing different container runtimes (Docker, containerd, CRI-O) across minikube's various drivers. The abstraction enables minikube to perform runtime-agnostic operations such as image management, container lifecycle control, and Kubernetes integration.

For details on specific runtime implementations, see [Docker Runtime Implementation](#4.2) and [containerd and CRI-O Runtimes](#4.3). For broader context on how runtimes fit into minikube's architecture, see [Container Runtime Management](#4).

---

## Core Abstraction: The Manager Interface

The `cruntime.Manager` interface defined in [pkg/minikube/cruntime/cruntime.go:77-140]() serves as the central abstraction for all container runtime operations. This interface provides approximately 30 methods covering runtime identification, lifecycle management, image operations, and container control.

### Manager Interface Structure

```mermaid
graph TB
    Manager["cruntime.Manager Interface"]
    
    subgraph "Identity & Lifecycle"
        Name["Name() string"]
        Version["Version() (string, error)"]
        Active["Active() bool"]
        Available["Available() error"]
        Enable["Enable(bool, string, bool) error"]
        Disable["Disable() error"]
    end
    
    subgraph "Configuration & Integration"
        SocketPath["SocketPath() string"]
        CGroupDriver["CGroupDriver() (string, error)"]
        KubeletOptions["KubeletOptions() map[string]string"]
    end
    
    subgraph "Image Operations"
        LoadImage["LoadImage(string) error"]
        PullImage["PullImage(string) error"]
        BuildImage["BuildImage(...) error"]
        SaveImage["SaveImage(string, string) error"]
        TagImage["TagImage(string, string) error"]
        PushImage["PushImage(string) error"]
        RemoveImage["RemoveImage(string) error"]
        ImageExists["ImageExists(string, string) bool"]
        ListImages["ListImages(ListImagesOptions) ([]ListImage, error)"]
        ImagesPreloaded["ImagesPreloaded([]string) bool"]
    end
    
    subgraph "Container Operations"
        ListContainers["ListContainers(ListContainersOptions) ([]string, error)"]
        KillContainers["KillContainers([]string) error"]
        StopContainers["StopContainers([]string) error"]
        PauseContainers["PauseContainers([]string) error"]
        UnpauseContainers["UnpauseContainers([]string) error"]
        ContainerLogCmd["ContainerLogCmd(string, int, bool) string"]
        SystemLogCmd["SystemLogCmd(int) string"]
    end
    
    subgraph "Preloading"
        Preload["Preload(config.ClusterConfig) error"]
    end
    
    Manager --> Name
    Manager --> Version
    Manager --> Active
    Manager --> Available
    Manager --> Enable
    Manager --> Disable
    Manager --> SocketPath
    Manager --> CGroupDriver
    Manager --> KubeletOptions
    Manager --> LoadImage
    Manager --> PullImage
    Manager --> BuildImage
    Manager --> SaveImage
    Manager --> TagImage
    Manager --> PushImage
    Manager --> RemoveImage
    Manager --> ImageExists
    Manager --> ListImages
    Manager --> ImagesPreloaded
    Manager --> ListContainers
    Manager --> KillContainers
    Manager --> StopContainers
    Manager --> PauseContainers
    Manager --> UnpauseContainers
    Manager --> ContainerLogCmd
    Manager --> SystemLogCmd
    Manager --> Preload
```

Sources: [pkg/minikube/cruntime/cruntime.go:77-140]()

### Method Categories

| Category | Methods | Purpose |
|----------|---------|---------|
| **Identity** | `Name()`, `Version()`, `Style()` | Runtime identification and display |
| **Availability** | `Available()`, `Active()` | Check if runtime can be used and is running |
| **Lifecycle** | `Enable()`, `Disable()` | Start/stop and configure the runtime |
| **Configuration** | `SocketPath()`, `CGroupDriver()`, `KubeletOptions()` | Runtime-specific configuration for Kubernetes |
| **Images** | `LoadImage()`, `PullImage()`, `BuildImage()`, `SaveImage()`, `TagImage()`, `PushImage()`, `RemoveImage()`, `ImageExists()`, `ListImages()` | Complete image lifecycle management |
| **Containers** | `ListContainers()`, `KillContainers()`, `StopContainers()`, `PauseContainers()`, `UnpauseContainers()` | Container lifecycle control |
| **Logging** | `ContainerLogCmd()`, `SystemLogCmd()` | Generate commands for log retrieval |
| **Preloading** | `Preload()`, `ImagesPreloaded()` | Optimize cluster startup with cached images |

Sources: [pkg/minikube/cruntime/cruntime.go:77-140]()

---

## Runtime Instantiation and Configuration

### The New() Factory Function

The `New()` function at [pkg/minikube/cruntime/cruntime.go:210-254]() is the primary entry point for creating runtime instances. It takes a `Config` struct and returns an appropriate `Manager` implementation.

```mermaid
graph TB
    Config["cruntime.Config<br/>Type: string<br/>Socket: string<br/>Runner: CommandRunner<br/>NetworkPlugin: string<br/>ImageRepository: string<br/>KubernetesVersion: semver.Version<br/>InsecureRegistry: []string<br/>GPUs: string"]
    
    New["New(Config) (Manager, error)"]
    
    DockerCheck{"Type == 'docker'<br/>or empty?"}
    CRIOCheck{"Type == 'crio'<br/>or 'cri-o'?"}
    ContainerdCheck{"Type == 'containerd'?"}
    
    DockerImpl["Docker struct<br/>Socket: ExternalDockerCRISocket (k8s >= 1.24)<br/>or InternalDockerCRISocket<br/>UseCRI: true for k8s >= 1.24<br/>CRIService: 'cri-docker.socket'"]
    
    CRIOImpl["CRIO struct<br/>Socket: /var/run/crio/crio.sock"]
    
    ContainerdImpl["Containerd struct<br/>Socket: /run/containerd/containerd.sock<br/>InsecureRegistry: []string"]
    
    Error["return error:<br/>'unknown runtime type'"]
    
    Config --> New
    New --> DockerCheck
    DockerCheck -->|Yes| DockerImpl
    DockerCheck -->|No| CRIOCheck
    CRIOCheck -->|Yes| CRIOImpl
    CRIOCheck -->|No| ContainerdCheck
    ContainerdCheck -->|Yes| ContainerdImpl
    ContainerdCheck -->|No| Error
```

Sources: [pkg/minikube/cruntime/cruntime.go:210-254]()

### Config Structure

The `Config` struct at [pkg/minikube/cruntime/cruntime.go:142-160]() contains all parameters needed to initialize a runtime:

| Field | Type | Purpose |
|-------|------|---------|
| `Type` | `string` | Runtime type: "docker", "crio"/"cri-o", or "containerd" |
| `Socket` | `string` | Custom socket path (optional) |
| `Runner` | `CommandRunner` | Command execution interface for the host |
| `NetworkPlugin` | `string` | Network plugin name (e.g., "cni") |
| `ImageRepository` | `string` | Custom image repository for pause images |
| `KubernetesVersion` | `semver.Version` | Kubernetes version for compatibility checks |
| `InsecureRegistry` | `[]string` | List of insecure registries (containerd only) |
| `GPUs` | `string` | GPU configuration (Docker only) |

Sources: [pkg/minikube/cruntime/cruntime.go:142-160]()

### Socket Path Selection for Docker

Docker socket configuration varies by Kubernetes version. For Kubernetes 1.24+, the external `cri-dockerd` socket is used instead of the internal dockershim socket:

- **Kubernetes < 1.24**: `InternalDockerCRISocket = "/var/run/dockershim.sock"` [pkg/minikube/cruntime/docker.go:50]()
- **Kubernetes >= 1.24**: `ExternalDockerCRISocket = "/var/run/cri-dockerd.sock"` [pkg/minikube/cruntime/docker.go:51]()

Sources: [pkg/minikube/cruntime/docker.go:50-51](), [pkg/minikube/cruntime/cruntime.go:218-222]()

---

## Runtime Implementations

### Implementation Structures

Each runtime is implemented as a struct that satisfies the `Manager` interface:

```mermaid
graph LR
    subgraph "Docker Implementation"
        DockerStruct["Docker struct<br/>Socket: string<br/>Runner: CommandRunner<br/>NetworkPlugin: string<br/>ImageRepository: string<br/>KubernetesVersion: semver.Version<br/>Init: sysinit.Manager<br/>UseCRI: bool<br/>CRIService: string<br/>GPUs: string"]
    end
    
    subgraph "Containerd Implementation"
        ContainerdStruct["Containerd struct<br/>Socket: string<br/>Runner: CommandRunner<br/>ImageRepository: string<br/>KubernetesVersion: semver.Version<br/>Init: sysinit.Manager<br/>InsecureRegistry: []string"]
    end
    
    subgraph "CRI-O Implementation"
        CRIOStruct["CRIO struct<br/>Socket: string<br/>Runner: CommandRunner<br/>ImageRepository: string<br/>KubernetesVersion: semver.Version<br/>Init: sysinit.Manager"]
    end
    
    Manager["cruntime.Manager Interface"]
    
    DockerStruct -.implements.-> Manager
    ContainerdStruct -.implements.-> Manager
    CRIOStruct -.implements.-> Manager
```

Sources: [pkg/minikube/cruntime/docker.go:69-80](), [pkg/minikube/cruntime/containerd.go:59-67](), [pkg/minikube/cruntime/crio.go:47-54]()

### Runtime Names and Styles

Each runtime provides human-readable identification:

| Runtime | Name() Return | Style Enum |
|---------|---------------|------------|
| Docker | `"Docker"` | `style.Docker` |
| containerd | `"containerd"` | `style.Containerd` |
| CRI-O | `"CRI-O"` | `style.CRIO` |

Sources: [pkg/minikube/cruntime/docker.go:82-90](), [pkg/minikube/cruntime/containerd.go:69-77](), [pkg/minikube/cruntime/crio.go:113-121]()

### Valid Runtime Types

The `ValidRuntimes()` function at [pkg/minikube/cruntime/cruntime.go:51-54]() returns the list of supported runtime types:

```go
func ValidRuntimes() []string {
    return []string{"docker", "cri-o", "containerd"}
}
```

Sources: [pkg/minikube/cruntime/cruntime.go:51-54]()

---

## Image Management Operations

### Image Operation Flow

```mermaid
graph TB
    subgraph "Common Image Operations"
        ImageExists["ImageExists(name, sha)<br/>Check if image present"]
        ListImages["ListImages(opts)<br/>List all images"]
        LoadImage["LoadImage(path)<br/>Load from tarball"]
        PullImage["PullImage(name)<br/>Pull from registry"]
        SaveImage["SaveImage(name, path)<br/>Save to tarball"]
        RemoveImage["RemoveImage(name)<br/>Delete image"]
        TagImage["TagImage(source, target)<br/>Add image tag"]
        BuildImage["BuildImage(src, file, tag, push, env, opts)<br/>Build from Dockerfile"]
        PushImage["PushImage(name)<br/>Push to registry"]
    end
    
    subgraph "Docker-Specific"
        DockerCLI["docker CLI commands:<br/>docker images<br/>docker load<br/>docker pull<br/>docker save<br/>docker rmi<br/>docker tag<br/>docker build<br/>docker push"]
    end
    
    subgraph "CRI-Specific (containerd/CRI-O)"
        Crictl["crictl CLI:<br/>crictl images<br/>crictl pull<br/>crictl rmi"]
        CtrCLI["ctr (containerd):<br/>ctr images import/export"]
        PodmanCLI["podman (CRI-O):<br/>podman load/save<br/>podman build"]
        Buildctl["buildctl (containerd):<br/>buildctl build"]
    end
    
    ImageExists --> DockerCLI
    ImageExists --> Crictl
    ListImages --> DockerCLI
    ListImages --> Crictl
    LoadImage --> DockerCLI
    LoadImage --> CtrCLI
    LoadImage --> PodmanCLI
    PullImage --> DockerCLI
    PullImage --> Crictl
    SaveImage --> DockerCLI
    SaveImage --> CtrCLI
    SaveImage --> PodmanCLI
    RemoveImage --> DockerCLI
    RemoveImage --> Crictl
    TagImage --> DockerCLI
    TagImage --> CtrCLI
    TagImage --> PodmanCLI
    BuildImage --> DockerCLI
    BuildImage --> Buildctl
    BuildImage --> PodmanCLI
    PushImage --> DockerCLI
    PushImage --> CtrCLI
    PushImage --> PodmanCLI
```

Sources: [pkg/minikube/cruntime/docker.go:249-401](), [pkg/minikube/cruntime/containerd.go:265-434](), [pkg/minikube/cruntime/crio.go:254-356]()

### ListImage Structure

The `ListImage` struct at [pkg/minikube/cruntime/cruntime.go:176-181]() provides a unified representation of images across runtimes:

```go
type ListImage struct {
    ID          string   `json:"id" yaml:"id"`
    RepoDigests []string `json:"repoDigests" yaml:"repoDigests"`
    RepoTags    []string `json:"repoTags" yaml:"repoTags"`
    Size        string   `json:"size" yaml:"size"`
}
```

Sources: [pkg/minikube/cruntime/cruntime.go:176-181]()

### Docker vs CRI Image Operations

Docker uses native Docker commands when `UseCRI` is false, but delegates to `crictl` when `UseCRI` is true (Kubernetes 1.24+):

```mermaid
graph TB
    DockerManager["Docker Manager"]
    
    UseCRICheck{"UseCRI flag<br/>(true for k8s >= 1.24)"}
    
    DockerPath["Docker Native Path<br/>docker pull/rmi/etc"]
    CRIPath["CRI Path<br/>pullCRIImage()<br/>removeCRIImage()"]
    
    DockerManager --> UseCRICheck
    UseCRICheck -->|false| DockerPath
    UseCRICheck -->|true| CRIPath
```

Sources: [pkg/minikube/cruntime/docker.go:313-346]()

---

## Container Lifecycle Operations

### Container State Management

```mermaid
graph TB
    subgraph "Container States"
        All["All<br/>(all containers)"]
        Running["Running<br/>(active containers)"]
        Paused["Paused<br/>(suspended containers)"]
    end
    
    subgraph "State Transitions"
        ListContainers["ListContainers(opts)<br/>Query by state/name/namespace"]
        StopContainers["StopContainers(ids)<br/>Graceful stop"]
        KillContainers["KillContainers(ids)<br/>Forceful removal"]
        PauseContainers["PauseContainers(ids)<br/>Suspend execution"]
        UnpauseContainers["UnpauseContainers(ids)<br/>Resume execution"]
    end
    
    All --> ListContainers
    Running --> ListContainers
    Paused --> ListContainers
    
    Running --> StopContainers
    Running --> KillContainers
    Running --> PauseContainers
    Paused --> UnpauseContainers
```

Sources: [pkg/minikube/cruntime/cruntime.go:36-49](), [pkg/minikube/cruntime/cruntime.go:122-134]()

### ListContainersOptions Structure

The `ListContainersOptions` struct at [pkg/minikube/cruntime/cruntime.go:162-170]() controls container queries:

| Field | Type | Purpose |
|-------|------|---------|
| `State` | `ContainerState` | Filter by state: `All`, `Running`, or `Paused` |
| `Name` | `string` | Filter by container name pattern |
| `Namespaces` | `[]string` | Filter by Kubernetes namespaces |

Sources: [pkg/minikube/cruntime/cruntime.go:162-170]()

### CRI Container Operations

For CRI-based runtimes (containerd, CRI-O), container operations use `crictl` and `runc`:

- **List**: `crictl ps` with filters for name and namespace [pkg/minikube/cruntime/cri.go:52-76]()
- **Stop**: `crictl stop --timeout=10` (10-second grace period) [pkg/minikube/cruntime/cri.go:248-265]()
- **Kill**: `crictl rm --force` [pkg/minikube/cruntime/cri.go:188-201]()
- **Pause**: `runc pause` (direct runc command) [pkg/minikube/cruntime/cri.go:144-158]()
- **Unpause**: `runc resume` [pkg/minikube/cruntime/cri.go:171-185]()

Sources: [pkg/minikube/cruntime/cri.go:52-265]()

---

## Kubernetes Integration

### Kubelet Configuration

Each runtime provides specific kubelet flags via the `KubeletOptions()` method:

```mermaid
graph TB
    subgraph "Docker (k8s < 1.24)"
        DockerOld["container-runtime: docker"]
    end
    
    subgraph "Docker (k8s >= 1.24)"
        DockerNew["container-runtime-endpoint:<br/>unix:///var/run/cri-dockerd.sock"]
    end
    
    subgraph "containerd (k8s < 1.24)"
        ContainerdOld["container-runtime: remote<br/>container-runtime-endpoint:<br/>unix:///run/containerd/containerd.sock"]
    end
    
    subgraph "containerd (k8s >= 1.24)"
        ContainerdNew["container-runtime-endpoint:<br/>unix:///run/containerd/containerd.sock"]
    end
    
    subgraph "CRI-O"
        CRIO["container-runtime-endpoint:<br/>unix:///var/run/crio/crio.sock"]
    end
    
    KubeletOptions["KubeletOptions()<br/>Returns map[string]string"]
    
    K8sVersion{"Kubernetes<br/>Version"}
    
    RuntimeType{"Runtime<br/>Type"}
    
    KubeletOptions --> RuntimeType
    RuntimeType -->|Docker| K8sVersion
    K8sVersion -->|"< 1.24"| DockerOld
    K8sVersion -->|">= 1.24"| DockerNew
    RuntimeType -->|containerd| K8sVersion
    K8sVersion -->|"< 1.24"| ContainerdOld
    K8sVersion -->|">= 1.24"| ContainerdNew
    RuntimeType -->|CRI-O| CRIO
```

Sources: [pkg/minikube/cruntime/docker.go:414-422](), [pkg/minikube/cruntime/containerd.go:479-482](), [pkg/minikube/cruntime/crio.go:378-381]()

### CGroup Driver Detection

The `CGroupDriver()` method returns either `"cgroupfs"` or `"systemd"` to ensure kubelet and the runtime use compatible cgroup management:

| Runtime | Detection Method |
|---------|------------------|
| Docker | `docker info --format "{{.CgroupDriver}}"` |
| containerd | Parse `crictl info` JSON, extract `config.containerd.runtimes.runc.options.SystemdCgroup` |
| CRI-O | Parse `crio config` output for `cgroup_manager` field |

Sources: [pkg/minikube/cruntime/docker.go:403-412](), [pkg/minikube/cruntime/containerd.go:436-477](), [pkg/minikube/cruntime/crio.go:358-376]()

---

## CRI Integration Layer

### CRI Utilities

The [pkg/minikube/cruntime/cri.go]() file provides shared functionality for CRI-compatible runtimes (containerd and CRI-O):

```mermaid
graph TB
    subgraph "CRI Configuration"
        PopulateCRIConfig["populateCRIConfig(runner, socket)<br/>Creates /etc/crictl.yaml<br/>Sets runtime-endpoint"]
    end
    
    subgraph "Image Operations"
        PullCRIImage["pullCRIImage(runner, name)<br/>sudo crictl pull"]
        RemoveCRIImage["removeCRIImage(runner, name)<br/>sudo crictl rmi"]
        ListCRIImages["listCRIImages(runner)<br/>sudo crictl images --output json"]
    end
    
    subgraph "Container Operations"
        CrictlList["crictlList(runner, root, opts)<br/>sudo crictl ps with filters"]
        ListCRIContainers["listCRIContainers(runner, root, opts)<br/>Parse crictl + runc list"]
        KillCRIContainers["killCRIContainers(runner, ids)<br/>sudo crictl rm --force"]
        StopCRIContainers["stopCRIContainers(runner, ids)<br/>sudo crictl stop --timeout=10"]
        PauseCRIContainers["pauseCRIContainers(runner, root, ids)<br/>sudo runc pause"]
        UnpauseCRIContainers["unpauseCRIContainers(runner, root, ids)<br/>sudo runc resume"]
    end
    
    subgraph "Info Retrieval"
        GetCRIInfo["getCRIInfo(runner)<br/>sudo crictl info (JSON)"]
        CriContainerLogCmd["criContainerLogCmd(runner, id, length, follow)<br/>Generate crictl logs command"]
    end
    
    Containerd["Containerd Runtime"]
    CRIO["CRI-O Runtime"]
    
    Containerd --> PopulateCRIConfig
    Containerd --> PullCRIImage
    Containerd --> RemoveCRIImage
    Containerd --> ListCRIImages
    Containerd --> ListCRIContainers
    Containerd --> KillCRIContainers
    Containerd --> StopCRIContainers
    Containerd --> PauseCRIContainers
    Containerd --> UnpauseCRIContainers
    Containerd --> GetCRIInfo
    Containerd --> CriContainerLogCmd
    
    CRIO --> PopulateCRIConfig
    CRIO --> PullCRIImage
    CRIO --> RemoveCRIImage
    CRIO --> ListCRIImages
    CRIO --> ListCRIContainers
    CRIO --> KillCRIContainers
    CRIO --> StopCRIContainers
    CRIO --> PauseCRIContainers
    CRIO --> UnpauseCRIContainers
    CRIO --> CriContainerLogCmd
```

Sources: [pkg/minikube/cruntime/cri.go:52-360]()

### CRI Configuration File

The `populateCRIConfig()` function creates `/etc/crictl.yaml` to configure crictl's runtime endpoint:

```yaml
runtime-endpoint: unix://{{.Socket}}
```

This ensures `crictl` commands target the correct runtime socket without requiring the `--runtime-endpoint` flag on every invocation.

Sources: [pkg/minikube/cruntime/cri.go:267-285]()

### Container State Reconciliation

For paused containers, CRI runtimes require querying both `crictl ps` (for container IDs) and `runc list` (for actual container states), as `crictl` does not understand paused pods:

1. **Get IDs**: Run `crictl ps -a` with filters
2. **Get States**: Run `runc list -f json` 
3. **Filter**: Match IDs from step 1 against states from step 2
4. **Return**: Only containers matching the requested state

Sources: [pkg/minikube/cruntime/cri.go:78-141]()

---

## Runtime Enable and Disable Flow

### Enable Process

```mermaid
graph TB
    Enable["Enable(disOthers, cgroupDriver, inUserNamespace)"]
    
    DisableOthers{"disOthers<br/>flag?"}
    DisableOthersFunc["disableOthers(me, runner)<br/>Stop Docker, containerd, or CRI-O<br/>that are not 'me'"]
    
    PopulateCRI["populateCRIConfig(runner, socket)<br/>Create /etc/crictl.yaml"]
    
    GenerateConfig["Generate runtime config:<br/>- Docker: daemon.json + cri-dockerd config<br/>- containerd: /etc/containerd/config.toml<br/>- CRI-O: /etc/crio/crio.conf.d/02-crio.conf"]
    
    EnableIPForward["enableIPForwarding(runner)<br/>(CRI-O and containerd only)"]
    
    RestartService["Restart systemd service:<br/>- docker.service + cri-docker.socket<br/>- containerd.service<br/>- crio.service"]
    
    Enable --> DisableOthers
    DisableOthers -->|true| DisableOthersFunc
    DisableOthers -->|false| PopulateCRI
    DisableOthersFunc --> PopulateCRI
    PopulateCRI --> GenerateConfig
    GenerateConfig --> EnableIPForward
    EnableIPForward --> RestartService
```

Sources: [pkg/minikube/cruntime/docker.go:134-207](), [pkg/minikube/cruntime/containerd.go:227-258](), [pkg/minikube/cruntime/crio.go:216-246](), [pkg/minikube/cruntime/cruntime.go:262-299]()

### Disable Process

The `Disable()` method stops the runtime service using the system init manager:

- **Docker**: `systemctl force-stop docker.socket && systemctl mask docker.service` [pkg/minikube/cruntime/docker.go:215-246]()
- **containerd**: `systemctl force-stop containerd` [pkg/minikube/cruntime/containerd.go:260-263]()
- **CRI-O**: `systemctl force-stop crio` [pkg/minikube/cruntime/crio.go:249-252]()

Sources: [pkg/minikube/cruntime/docker.go:215-246](), [pkg/minikube/cruntime/containerd.go:260-263](), [pkg/minikube/cruntime/crio.go:249-252]()

---

## CommandRunner Interface

All runtime operations execute through the `CommandRunner` interface defined at [pkg/minikube/cruntime/cruntime.go:56-75](). This abstraction allows runtimes to work across different execution contexts (local, SSH, VM drivers):

| Method | Purpose |
|--------|---------|
| `RunCmd(*exec.Cmd)` | Execute command and wait for completion |
| `StartCmd(*exec.Cmd)` | Start command without waiting |
| `WaitCmd(*command.StartedCmd)` | Wait for started command to complete |
| `Copy(assets.CopyableFile)` | Copy file to runtime host |
| `CopyFrom(assets.CopyableFile)` | Copy file from runtime host |
| `Remove(assets.CopyableFile)` | Remove file from runtime host |
| `ReadableFile(string)` | Get readable file handle |

Sources: [pkg/minikube/cruntime/cruntime.go:56-75]()

---

# Page: Docker Runtime Implementation

# Docker Runtime Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/minikube/cmd/image.go](cmd/minikube/cmd/image.go)
- [pkg/minikube/cruntime/containerd.go](pkg/minikube/cruntime/containerd.go)
- [pkg/minikube/cruntime/cri.go](pkg/minikube/cruntime/cri.go)
- [pkg/minikube/cruntime/crio.go](pkg/minikube/cruntime/crio.go)
- [pkg/minikube/cruntime/cruntime.go](pkg/minikube/cruntime/cruntime.go)
- [pkg/minikube/cruntime/cruntime_test.go](pkg/minikube/cruntime/cruntime_test.go)
- [pkg/minikube/cruntime/docker.go](pkg/minikube/cruntime/docker.go)
- [pkg/minikube/machine/build_images.go](pkg/minikube/machine/build_images.go)
- [pkg/minikube/machine/cache_images.go](pkg/minikube/machine/cache_images.go)
- [pkg/minikube/reason/reason.go](pkg/minikube/reason/reason.go)
- [site/content/en/docs/commands/image.md](site/content/en/docs/commands/image.md)
- [site/content/en/docs/contrib/errorcodes.en.md](site/content/en/docs/contrib/errorcodes.en.md)

</details>



## Purpose and Scope

This document details the Docker container runtime implementation in minikube, specifically the `Docker` struct and its methods defined in [pkg/minikube/cruntime/docker.go](). The Docker runtime is one of three container runtimes supported by minikube (see [4.3](#4.3) for containerd and CRI-O implementations). This implementation provides the primary interface for managing Docker containers, images, and daemon configuration within minikube clusters.

A critical aspect covered here is the **cri-dockerd integration** required for Kubernetes 1.24+, when dockershim was removed from Kubernetes core. For the general runtime abstraction interface that Docker implements, see [4.1](#4.1).

**Sources:** [pkg/minikube/cruntime/docker.go:1-832]()

---

## Docker Runtime Structure

The `Docker` struct implements the `Manager` interface and maintains all state necessary for Docker runtime operations:

```mermaid
classDiagram
    class Docker {
        +string Socket
        +CommandRunner Runner
        +string NetworkPlugin
        +string ImageRepository
        +semver.Version KubernetesVersion
        +sysinit.Manager Init
        +bool UseCRI
        +string CRIService
        +string GPUs
        +Name() string
        +Version() string
        +Enable() error
        +Disable() error
        +LoadImage() error
        +PullImage() error
        +ListContainers() []string
        +KillContainers() error
    }
    
    class Manager {
        <<interface>>
        +Name() string
        +Enable() error
        +Disable() error
        +ImageExists() bool
        +LoadImage() error
    }
    
    Docker ..|> Manager : implements
```

### Field Descriptions

| Field | Type | Purpose |
|-------|------|---------|
| `Socket` | `string` | CRI socket path - either `/var/run/dockershim.sock` or `/var/run/cri-dockerd.sock` |
| `Runner` | `CommandRunner` | Executes commands on the host/VM |
| `NetworkPlugin` | `string` | Network plugin name (typically "cni") |
| `ImageRepository` | `string` | Custom image repository for Kubernetes components |
| `KubernetesVersion` | `semver.Version` | K8s version - determines socket choice |
| `Init` | `sysinit.Manager` | Manages systemd/init services |
| `UseCRI` | `bool` | Whether to use CRI interface (true for K8s 1.24+) |
| `CRIService` | `string` | Name of CRI service ("cri-docker.socket") |
| `GPUs` | `string` | GPU configuration for nvidia/amd runtime |

**Sources:** [pkg/minikube/cruntime/docker.go:69-80](), [pkg/minikube/cruntime/cruntime.go:143-160]()

---

## Socket Path Management

### Dockershim Removal and CRI-Dockerd

Kubernetes 1.24 removed the built-in dockershim CRI implementation. Minikube handles this by conditionally using `cri-dockerd`, an external adapter that provides CRI support for Docker.

```mermaid
graph TD
    Start["Docker Runtime Creation"] --> CheckVersion{"KubernetesVersion >= 1.24?"}
    
    CheckVersion -->|No| UseDockerShim["Socket = InternalDockerCRISocket<br/>/var/run/dockershim.sock<br/>UseCRI = false"]
    CheckVersion -->|Yes| UseCRIDocker["Socket = ExternalDockerCRISocket<br/>/var/run/cri-dockerd.sock<br/>UseCRI = true<br/>CRIService = cri-docker.socket"]
    
    UseDockerShim --> Return["Return Docker struct"]
    UseCRIDocker --> Return
    
    Return --> KubeletConfig["Kubelet uses socket for<br/>container operations"]
```

### Socket Constants

[pkg/minikube/cruntime/docker.go:50-51]() defines:
- `InternalDockerCRISocket = "/var/run/dockershim.sock"` - Used for K8s < 1.24
- `ExternalDockerCRISocket = "/var/run/cri-dockerd.sock"` - Used for K8s >= 1.24

### Implementation Details

The socket determination occurs in [pkg/minikube/cruntime/cruntime.go:214-233]():

```
case "", "docker":
    sp := c.Socket
    cs := ""
    // There is no more dockershim socket, in Kubernetes version 1.24 and beyond
    if sp == "" && c.KubernetesVersion.GTE(semver.MustParse("1.24.0-alpha.0")) {
        sp = ExternalDockerCRISocket
        cs = "cri-docker.socket"
    }
    return &Docker{
        Socket:            sp,
        Runner:            c.Runner,
        NetworkPlugin:     c.NetworkPlugin,
        ImageRepository:   c.ImageRepository,
        KubernetesVersion: c.KubernetesVersion,
        Init:              sm,
        UseCRI:            (sp != ""), // !dockershim
        CRIService:        cs,
        GPUs:              c.GPUs,
    }, nil
```

The `SocketPath()` method returns the configured socket or defaults to `InternalDockerCRISocket`:

[pkg/minikube/cruntime/docker.go:104-109]()

**Sources:** [pkg/minikube/cruntime/docker.go:50-51](), [pkg/minikube/cruntime/cruntime.go:214-233](), [pkg/minikube/cruntime/docker.go:104-109]()

---

## CRI-Dockerd Configuration

For Kubernetes 1.24+, minikube must configure `cri-dockerd` as the CRI implementation. This involves generating a systemd drop-in configuration file.

```mermaid
graph TD
    Enable["Enable(disOthers, cgroupDriver, inUserNamespace)"] --> PopulateCRI["populateCRIConfig(socket)"]
    PopulateCRI --> GenConfig["generateCRIDockerdConfig()"]
    
    GenConfig --> GetPath["getCriDockerdPath()<br/>Locate cri-dockerd binary"]
    GetPath --> GenTemplate["Generate systemd drop-in:<br/>/etc/systemd/system/cri-docker.service.d/10-cni.conf"]
    
    GenTemplate --> Template["Template Contents:<br/>ExecStart={{.ExecPath}}<br/>--container-runtime-endpoint fd://<br/>--pod-infra-container-image={{.PauseImage}}<br/>--network-plugin={{.NetworkPlugin}}<br/>--hairpin-mode=hairpin-veth"]
    
    Template --> WriteFile["Write config file"]
    WriteFile --> RestartService["Restart cri-docker.socket and cri-docker.service"]
```

### Configuration Function

The `generateCRIDockerdConfig()` function [pkg/minikube/cruntime/docker.go:768-814]() performs:

1. **Locates `cri-dockerd` binary** via `getCriDockerdPath()` [pkg/minikube/cruntime/docker.go:760-766]()
2. **Determines pause image** from `images.Pause(kv, imageRepository)`
3. **Sets network plugin** (defaults to "cni" if not specified)
4. **Generates systemd drop-in file** at `/etc/systemd/system/cri-docker.service.d/10-cni.conf`

### Template Structure

[pkg/minikube/cruntime/docker.go:796-798]():
```
[Service]
ExecStart=
ExecStart={{.ExecPath}} --container-runtime-endpoint fd:// --pod-infra-container-image={{.PauseImage}} --network-plugin={{.NetworkPlugin}}{{.ExtraArguments}}
```

The template clears the default `ExecStart` and replaces it with the full cri-dockerd command including:
- `--container-runtime-endpoint fd://` - Uses socket activation
- `--pod-infra-container-image` - Pause container image
- `--network-plugin` - CNI plugin selection
- `--hairpin-mode=hairpin-veth` - Networking configuration

**Sources:** [pkg/minikube/cruntime/docker.go:768-814](), [pkg/minikube/cruntime/docker.go:760-766](), [pkg/minikube/cruntime/docker.go:796-798]()

---

## Docker Daemon Configuration

Minikube configures the Docker daemon through `/etc/docker/daemon.json` to set cgroup driver, logging, and GPU support.

### Configuration Structure

[pkg/minikube/cruntime/docker.go:550-566]() defines:

```
type dockerDaemonConfig struct {
    ExecOpts       []string              `json:"exec-opts"`
    LogDriver      string                `json:"log-driver"`
    LogOpts        dockerDaemonLogOpts   `json:"log-opts"`
    StorageDriver  string                `json:"storage-driver"`
    DefaultRuntime string                `json:"default-runtime,omitempty"`
    Runtimes       *dockerDaemonRuntimes `json:"runtimes,omitempty"`
}
```

### Configuration Flow

```mermaid
graph TD
    ConfigDocker["configureDocker(cgroupDriver)"] --> CheckUnknown{"cgroupDriver == UnknownCgroupDriver?"}
    CheckUnknown -->|Yes| Error["Return error"]
    CheckUnknown -->|No| BuildConfig["Build dockerDaemonConfig"]
    
    BuildConfig --> SetBasic["Set basic config:<br/>ExecOpts: native.cgroupdriver=X<br/>LogDriver: json-file<br/>LogOpts.MaxSize: 100m<br/>StorageDriver: overlay2"]
    
    SetBasic --> CheckGPU{"GPUs == 'all' or<br/>'nvidia' or 'amd'?"}
    
    CheckGPU -->|nvidia| EnableNvidia["DefaultRuntime = nvidia<br/>Runtimes.Nvidia.Path = /usr/bin/nvidia-container-runtime<br/>Enable nvidia-device-plugin addon"]
    CheckGPU -->|amd| EnableAMD["Enable amd-gpu-device-plugin addon"]
    CheckGPU -->|No| Marshal["Marshal config to JSON"]
    
    EnableNvidia --> Marshal
    EnableAMD --> Marshal
    
    Marshal --> WriteFile["Write to /etc/docker/daemon.json"]
```

### GPU Support

When GPUs are configured [pkg/minikube/cruntime/docker.go:585-594]():
- **NVIDIA**: Sets `nvidia` as default runtime and configures nvidia-container-runtime
- **AMD**: Enables the amd-gpu-device-plugin addon

### Cgroup Driver Configuration

The cgroup driver must match kubelet's configuration. [pkg/minikube/cruntime/docker.go:570-583]() sets:
```
ExecOpts: []string{"native.cgroupdriver=" + driver}
```

Valid values are `systemd` or `cgroupfs` (see [pkg/minikube/constants/constants.go]() for constants).

**Sources:** [pkg/minikube/cruntime/docker.go:550-602](), [pkg/minikube/cruntime/docker.go:570-583](), [pkg/minikube/cruntime/docker.go:585-594]()

---

## Enable and Disable Operations

### Enable Flow

The `Enable()` method [pkg/minikube/cruntime/docker.go:134-207]() performs the following sequence:

```mermaid
graph TD
    Enable["Enable(disOthers, cgroupDriver, inUserNamespace)"] --> CheckRootless{"inUserNamespace?"}
    
    CheckRootless -->|Yes| CheckKernel["CheckKernelCompatibility<br/>Require kernel >= 5.11"]
    CheckKernel --> DisableOthers
    CheckRootless -->|No| DisableOthers
    
    DisableOthers["disableOthers()?<br/>Stop containerd, cri-o"] --> PopulateCRI["populateCRIConfig(socket)"]
    
    PopulateCRI --> GenCRIDocker{"KubernetesVersion >= 1.24?"}
    GenCRIDocker -->|Yes| ConfigCRI["generateCRIDockerdConfig()"]
    GenCRIDocker -->|No| ConfigDocker
    
    ConfigCRI --> ConfigDocker["configureDocker(cgroupDriver)"]
    ConfigDocker --> UnmaskService["Init.Unmask(docker.service)"]
    
    UnmaskService --> EnableSocket["Init.Enable(docker.socket)"]
    EnableSocket --> RestartDocker["restartServiceWithExpoRetry(docker)"]
    
    RestartDocker --> CheckCRIService{"CRIService != ''?"}
    CheckCRIService -->|Yes| StopCRI["Stop cri-docker.socket/service<br/>if already active"]
    CheckCRIService -->|No| Done
    
    StopCRI --> UnmaskCRI["Init.Unmask(cri-docker.socket)"]
    UnmaskCRI --> EnableCRI["Init.Enable(cri-docker.socket)"]
    EnableCRI --> RestartCRI["Init.Restart(cri-docker.socket)<br/>restartServiceWithExpoRetry(cri-docker.service)"]
    RestartCRI --> Done["Done"]
```

### Key Operations

1. **Rootless Mode Check** [pkg/minikube/cruntime/docker.go:136-145](): Requires kernel 5.11+ for overlayfs support
2. **Disable Other Runtimes** [pkg/minikube/cruntime/docker.go:146-150](): Stops containerd and crio if they're running
3. **Configure CRI** [pkg/minikube/cruntime/docker.go:152-157](): Sets up CRI socket configuration and cri-dockerd if needed
4. **Configure Docker Daemon** [pkg/minikube/cruntime/docker.go:167-169](): Writes `/etc/docker/daemon.json`
5. **Start Services** [pkg/minikube/cruntime/docker.go:171-204](): Starts docker and optionally cri-docker services

### Exponential Retry

The `restartServiceWithExpoRetry()` method [pkg/minikube/cruntime/docker.go:816-831]() ensures services start successfully:
- Retries with exponential backoff: 1s, 2s, 4s, 8s, 16s
- Maximum wait: 1 minute
- Maximum retries: 5

### Disable Flow

The `Disable()` method [pkg/minikube/cruntime/docker.go:215-247]() reverses the enable process:

1. **Stop cri-docker** (if applicable) [pkg/minikube/cruntime/docker.go:217-232]()
2. **Stop docker.socket** [pkg/minikube/cruntime/docker.go:236-237]()
3. **Stop docker.service** [pkg/minikube/cruntime/docker.go:239-242]()
4. **Mask docker.service** [pkg/minikube/cruntime/docker.go:246]() - Prevents auto-restart

**Sources:** [pkg/minikube/cruntime/docker.go:134-247](), [pkg/minikube/cruntime/docker.go:816-831]()

---

## Image Management Operations

The Docker runtime provides comprehensive image management operations that conditionally delegate to CRI tools when `UseCRI` is true.

### Image Operation Decision Flow

```mermaid
graph TD
    Operation["Image Operation"] --> CheckUseCRI{"UseCRI == true?<br/>(K8s >= 1.24)"}
    
    CheckUseCRI -->|Yes| CRIPath["Use CRI Tools<br/>(crictl)"]
    CheckUseCRI -->|No| DockerPath["Use Docker CLI"]
    
    CRIPath --> PullCRI["pullCRIImage()"]
    CRIPath --> RemoveCRI["removeCRIImage()"]
    CRIPath --> ListCRI["listCRIImages()"]
    
    DockerPath --> PullDocker["docker pull"]
    DockerPath --> RemoveDocker["docker rmi"]
    DockerPath --> ListDocker["docker images"]
```

### Image Operations Table

| Operation | Method | Docker CLI Command | CRI Function |
|-----------|--------|-------------------|--------------|
| Check Exists | `ImageExists()` | `docker image inspect --format "{{.Id}}"` | N/A |
| List Images | `ListImages()` | `docker images --no-trunc --format "{{json .}}"` | `listCRIImages()` |
| Load Image | `LoadImage()` | `sudo cat <path> \| docker load` | N/A |
| Pull Image | `PullImage()` | `docker pull` | `pullCRIImage()` |
| Save Image | `SaveImage()` | `docker save <name> \| sudo tee <path>` | N/A |
| Remove Image | `RemoveImage()` | `docker rmi` | `removeCRIImage()` |
| Tag Image | `TagImage()` | `docker tag <source> <target>` | N/A |
| Build Image | `BuildImage()` | `docker build` | N/A |
| Push Image | `PushImage()` | `docker push` | N/A |

### Image Existence Check

[pkg/minikube/cruntime/docker.go:249-261]() checks image existence with optional SHA validation:
```
c := exec.Command("docker", "image", "inspect", "--format", "{{.Id}}", name)
```
Returns true if image exists and SHA matches (if provided).

### List Images

[pkg/minikube/cruntime/docker.go:263-301]() returns a structured list:
1. Executes `docker images --no-trunc --format "{{json .}}"`
2. Parses JSON output for each image
3. Converts human-readable sizes (e.g., "1.2GB") to bytes
4. Adds `docker.io` prefix to repository tags via `AddDockerIO()`

### Load, Save, and Transfer

- **LoadImage** [pkg/minikube/cruntime/docker.go:303-311](): Loads tar archives into Docker
- **SaveImage** [pkg/minikube/cruntime/docker.go:326-334](): Saves images to tar archives
- **PullImage** [pkg/minikube/cruntime/docker.go:313-324](): Pulls from registry (delegates to `pullCRIImage()` if `UseCRI`)
- **RemoveImage** [pkg/minikube/cruntime/docker.go:336-347](): Removes images (delegates to `removeCRIImage()` if `UseCRI`)

### Build Image

[pkg/minikube/cruntime/docker.go:359-391]() supports advanced build options:
- Custom Dockerfile via `-f` flag
- Tags via `-t` flag
- Build context directory
- Optional push after build
- Environment variables
- Custom build options (`--<opt>`)

**Sources:** [pkg/minikube/cruntime/docker.go:249-401](), [pkg/minikube/cruntime/cri.go:203-245]()

---

## Container Management Operations

Container operations follow a similar pattern to image operations, conditionally using CRI tools for K8s 1.24+.

### Container Operations Flow

```mermaid
graph TD
    ContainerOp["Container Operation"] --> CheckUseCRI{"UseCRI == true?"}
    
    CheckUseCRI -->|Yes| UseCRITools["Use crictl commands"]
    CheckUseCRI -->|No| UseDockerCLI["Use docker commands"]
    
    UseCRITools --> ListCRI["listCRIContainers()<br/>crictl ps"]
    UseCRITools --> KillCRI["killCRIContainers()<br/>crictl rm --force"]
    UseCRITools --> StopCRI["stopCRIContainers()<br/>crictl stop --timeout=10"]
    UseCRITools --> PauseCRI["pauseCRIContainers()<br/>runc pause"]
    
    UseDockerCLI --> ListDocker["docker ps --filter name=k8s_*"]
    UseDockerCLI --> KillDocker["docker rm -f"]
    UseDockerCLI --> StopDocker["docker stop"]
    UseDockerCLI --> PauseDocker["docker pause"]
```

### List Containers

[pkg/minikube/cruntime/docker.go:424-457]() implements container listing with filters:

```
args := []string{"ps"}
switch o.State {
case All:
    args = append(args, "-a")
case Running:
    args = append(args, "--filter", "status=running")
case Paused:
    args = append(args, "--filter", "status=paused")
}
```

The filter uses `KubernetesContainerPrefix = "k8s_"` [pkg/minikube/cruntime/docker.go:48]() to identify Kubernetes containers.

### Container Operations Table

| Operation | Method | Docker CLI | CRI Function |
|-----------|--------|-----------|--------------|
| List | `ListContainers()` | `docker ps --filter name=k8s_*` | `listCRIContainers()` |
| Kill | `KillContainers()` | `docker rm -f <ids>` | `killCRIContainers()` |
| Stop | `StopContainers()` | `docker stop <ids>` | `stopCRIContainers()` |
| Pause | `PauseContainers()` | `docker pause <ids>` | `pauseCRIContainers()` |
| Unpause | `UnpauseContainers()` | `docker unpause <ids>` | `unpauseCRIContainers()` |

### Container Logs

[pkg/minikube/cruntime/docker.go:527-543]() generates log retrieval commands:
```
docker logs [--tail <length>] [--follow] <id>
```

When `UseCRI` is true, delegates to `criContainerLogCmd()` which uses `crictl logs`.

### System Logs

[pkg/minikube/cruntime/docker.go:545-548]() returns journalctl command:
```
sudo journalctl -u docker -u cri-docker -n <length>
```

This captures both docker and cri-docker service logs.

**Sources:** [pkg/minikube/cruntime/docker.go:424-548](), [pkg/minikube/cruntime/cri.go:52-265]()

---

## Preloading System

Minikube supports preloading Kubernetes images to speed up cluster startup. The Docker runtime implements preloading by extracting a compressed tarball.

### Preload Flow

```mermaid
graph TD
    Preload["Preload(ClusterConfig)"] --> CheckExists{"download.PreloadExists()?"}
    CheckExists -->|No| Return["Return nil"]
    CheckExists -->|Yes| CheckPreloaded{"dockerImagesPreloaded()?"}
    
    CheckPreloaded -->|Yes| ReturnEarly["Skip extraction<br/>Return nil"]
    CheckPreloaded -->|No| SaveRefStore["docker.NewStorage().Save()<br/>Save reference store"]
    
    SaveRefStore --> GetTarball["Get tarball path:<br/>download.TarballPath()"]
    GetTarball --> CheckLZ4["Check for lz4:<br/>which lz4"]
    
    CheckLZ4 -->|Not Found| ErrorISO["Return NewErrISOFeature('lz4')"]
    CheckLZ4 -->|Found| CopyTarball["Copy tarball to VM:<br/>/preloaded.tar.lz4"]
    
    CopyTarball --> Extract["Extract to /var:<br/>sudo tar --xattrs -I lz4 -C /var -xf"]
    Extract --> RemoveTarball["Remove tarball from VM"]
    RemoveTarball --> UpdateRefStore["refStore.Update()"]
    UpdateRefStore --> RestartDocker["Restart Docker daemon"]
```

### Implementation Details

[pkg/minikube/cruntime/docker.go:604-676]() implements the preload process:

1. **Check Preload Availability** via `download.PreloadExists()` - checks if tarball exists for the K8s version
2. **Verify Images Not Already Loaded** via `dockerImagesPreloaded()` [pkg/minikube/cruntime/docker.go:678-702]()
3. **Save Docker Reference Store** [pkg/minikube/cruntime/docker.go:625-628]() - preserves metadata
4. **Copy Tarball** [pkg/minikube/cruntime/docker.go:640-655]() - transfers compressed archive to VM
5. **Extract with lz4** [pkg/minikube/cruntime/docker.go:658-660]():
   ```
   sudo tar --xattrs --xattrs-include security.capability -I lz4 -C /var -xf /preloaded.tar.lz4
   ```
6. **Update Reference Store** [pkg/minikube/cruntime/docker.go:671-674]() - rebuilds image database
7. **Restart Docker** [pkg/minikube/cruntime/docker.go:675]() - ensures changes take effect

### Image Verification

The `dockerImagesPreloaded()` function [pkg/minikube/cruntime/docker.go:678-702]():
1. Lists images via `docker images --format "{{.Repository}}:{{.Tag}}"`
2. Strips `docker.io/` prefix from image names
3. Verifies all expected Kubernetes images are present

### Tarball Format

The preload tarball structure (extracted to `/var`):
- `/var/lib/docker/` - Docker image layers and metadata
- `/var/lib/docker/image/` - Image database
- Extended attributes preserved via `--xattrs`

**Sources:** [pkg/minikube/cruntime/docker.go:604-702](), [pkg/minikube/download/preload.go]()

---

## Kubelet Configuration

The `KubeletOptions()` method [pkg/minikube/cruntime/docker.go:414-422]() returns kubelet flags that vary based on `UseCRI`:

### Pre-1.24 (dockershim)

```
map[string]string{
    "container-runtime": "docker",
}
```

### 1.24+ (cri-dockerd)

Delegates to `kubeletCRIOptions()` [pkg/minikube/cruntime/cri.go:344-358]():
```
map[string]string{
    "container-runtime-endpoint": "unix:///var/run/cri-dockerd.sock",
}
```

For K8s < 1.24, also includes:
```
"container-runtime": "remote"
```

These options are passed to kubelet during cluster initialization to configure the container runtime interface.

**Sources:** [pkg/minikube/cruntime/docker.go:414-422](), [pkg/minikube/cruntime/cri.go:344-358]()

---

## Cgroup Driver Detection

The `CGroupDriver()` method [pkg/minikube/cruntime/docker.go:403-412]() queries Docker daemon configuration:

```
docker info --format "{{.CgroupDriver}}"
```

Returns either:
- `cgroupfs` - Traditional cgroup hierarchy
- `systemd` - Systemd-managed cgroups (recommended for systemd-based hosts)

This must match the kubelet cgroup driver for proper pod lifecycle management. The driver is configured via `configureDocker()` as described in the Docker Daemon Configuration section.

**Sources:** [pkg/minikube/cruntime/docker.go:403-412]()

---

## Docker Registry Prefix Handling

Several helper functions handle Docker registry prefixes for image names:

### AddDockerIO Function

[pkg/minikube/cruntime/docker.go:704-733]() adds `docker.io` prefix following Docker's naming convention:

```mermaid
graph TD
    AddDockerIO["AddDockerIO(name)"] --> Split["Split by '/'"]
    Split --> CheckFirst{"First part contains<br/>'.' or ':' or<br/>starts with 'localhost'?"}
    
    CheckFirst -->|Yes| HasRegistry["Has registry:<br/>return name as-is"]
    CheckFirst -->|No| NoRegistry["No registry"]
    
    NoRegistry --> CheckSlash{"Contains '/'?"}
    CheckSlash -->|Yes| HasUser["Has user:<br/>return docker.io/user/image"]
    CheckSlash -->|No| NoUser["No user:<br/>return docker.io/library/image"]
```

Examples:
- `nginx` → `docker.io/library/nginx`
- `myuser/nginx` → `docker.io/myuser/nginx`
- `gcr.io/nginx` → `gcr.io/nginx` (unchanged)
- `localhost:5000/nginx` → `localhost:5000/nginx` (unchanged)

This normalization ensures consistent image naming across Docker and CRI operations.

**Sources:** [pkg/minikube/cruntime/docker.go:704-733]()

---

## Availability Check

The `Available()` method [pkg/minikube/cruntime/docker.go:111-127]() verifies Docker runtime availability:

```mermaid
graph TD
    Available["Available()"] --> CheckK8s{"KubernetesVersion >= 1.24?"}
    
    CheckK8s -->|Yes| CheckCRIDocker["Check cri-dockerd binary:<br/>exec.LookPath('cri-dockerd')"]
    CheckCRIDocker --> CheckDocker["Check dockerd binary:<br/>exec.LookPath('dockerd')"]
    CheckDocker --> CheckCNI
    
    CheckK8s -->|No| CheckCNI["checkCNIPlugins(version)"]
    
    CheckCNI --> CheckDockerCLI["Check docker CLI:<br/>exec.LookPath('docker')"]
    CheckDockerCLI --> Return["Return error or nil"]
```

For K8s 1.24+, both `cri-dockerd` and `dockerd` must be present. For all versions, `docker` CLI and CNI plugins must be available.

The `Active()` method [pkg/minikube/cruntime/docker.go:129-132]() checks if the docker service is running via the init system:
```
return r.Init.Active("docker")
```

**Sources:** [pkg/minikube/cruntime/docker.go:111-132](), [pkg/minikube/cruntime/cruntime.go:301-344]()

---

# Page: containerd and CRI-O Runtimes

# containerd and CRI-O Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/minikube/cmd/image.go](cmd/minikube/cmd/image.go)
- [pkg/minikube/cruntime/containerd.go](pkg/minikube/cruntime/containerd.go)
- [pkg/minikube/cruntime/cri.go](pkg/minikube/cruntime/cri.go)
- [pkg/minikube/cruntime/crio.go](pkg/minikube/cruntime/crio.go)
- [pkg/minikube/cruntime/cruntime.go](pkg/minikube/cruntime/cruntime.go)
- [pkg/minikube/cruntime/cruntime_test.go](pkg/minikube/cruntime/cruntime_test.go)
- [pkg/minikube/cruntime/docker.go](pkg/minikube/cruntime/docker.go)
- [pkg/minikube/machine/build_images.go](pkg/minikube/machine/build_images.go)
- [pkg/minikube/machine/cache_images.go](pkg/minikube/machine/cache_images.go)
- [pkg/minikube/reason/reason.go](pkg/minikube/reason/reason.go)
- [site/content/en/docs/commands/image.md](site/content/en/docs/commands/image.md)
- [site/content/en/docs/contrib/errorcodes.en.md](site/content/en/docs/contrib/errorcodes.en.md)

</details>



## Purpose and Scope

This page documents minikube's implementation of containerd and CRI-O container runtime support. These are CRI-native runtimes that communicate directly with Kubernetes via the Container Runtime Interface (CRI), unlike Docker which requires an additional shim layer (cri-dockerd) for Kubernetes 1.24+.

For information about the common runtime abstraction interface, see [Runtime Abstraction Interface](#4.1). For Docker-specific implementation details, see [Docker Runtime Implementation](#4.2).

## Architecture Overview

Both containerd and CRI-O implement the `Manager` interface and interact with Kubernetes through CRI sockets. They share many common utilities through the `crictl` tool.

### Runtime Selection and Initialization

```mermaid
graph TB
    New["cruntime.New()"]
    Config["Config struct<br/>Type: string<br/>Socket: string<br/>Runner: CommandRunner"]
    
    New --> Config
    Config --> CheckType{"Type?"}
    
    CheckType -->|"containerd"| ContainerdStruct["Containerd struct<br/>pkg/minikube/cruntime/containerd.go:59-67"]
    CheckType -->|"crio" or "cri-o"| CRIOStruct["CRIO struct<br/>pkg/minikube/cruntime/crio.go:47-54"]
    
    ContainerdStruct --> ContainerdManager["Manager interface<br/>SocketPath: /run/containerd/containerd.sock<br/>CRI Socket"]
    CRIOStruct --> CRIOManager["Manager interface<br/>SocketPath: /var/run/crio/crio.sock<br/>CRI Socket"]
    
    ContainerdManager --> Kubelet["Kubelet<br/>--container-runtime-endpoint"]
    CRIOManager --> Kubelet
    
    Kubelet --> CRIOperations["CRI Operations<br/>crictl utility<br/>pkg/minikube/cruntime/cri.go"]
```

Sources: [pkg/minikube/cruntime/cruntime.go:211-254](), [pkg/minikube/cruntime/containerd.go:59-67](), [pkg/minikube/cruntime/crio.go:47-54]()

## Containerd Runtime Implementation

### Containerd Struct and Configuration

The `Containerd` struct encapsulates all runtime state and configuration for containerd operations:

| Field | Type | Purpose |
|-------|------|---------|
| `Socket` | string | Path to containerd CRI socket |
| `Runner` | CommandRunner | Command execution interface |
| `ImageRepository` | string | Custom image repository for Kubernetes images |
| `KubernetesVersion` | semver.Version | Target Kubernetes version |
| `Init` | sysinit.Manager | Service management (systemd) |
| `InsecureRegistry` | []string | List of insecure registries to configure |

Sources: [pkg/minikube/cruntime/containerd.go:59-67]()

### Containerd Socket Path

The default containerd CRI socket path is `/run/containerd/containerd.sock`, but can be overridden:

```mermaid
graph LR
    SocketPath["SocketPath()"]
    Check{"Socket field<br/>set?"}
    
    SocketPath --> Check
    Check -->|Yes| Custom["Return r.Socket"]
    Check -->|No| Default["Return /run/containerd/containerd.sock"]
```

Sources: [pkg/minikube/cruntime/containerd.go:109-115]()

### Containerd Configuration Generation

Containerd configuration is generated in `/etc/containerd/config.toml` with several key settings:

```mermaid
graph TD
    Generate["generateContainerdConfig()"]
    
    Generate --> PauseImage["Set pause image<br/>images.Pause(kv, imageRepository)"]
    Generate --> RestrictOOM["Set restrict_oom_score_adj<br/>for rootless mode"]
    Generate --> CgroupDriver["Configure SystemdCgroup<br/>based on cgroupDriver param"]
    Generate --> RuntimeVersion["Update runtime versions<br/>v1.linux → runc.v2"]
    Generate --> CNIConfDir["Set conf_dir = /etc/cni/net.d"]
    Generate --> UnprivPorts["Enable unprivileged ports<br/>for K8s >= 1.22"]
    Generate --> InsecureReg["Configure insecure registries<br/>in /etc/containerd/certs.d"]
    
    PauseImage --> ConfigFile["/etc/containerd/config.toml"]
    RestrictOOM --> ConfigFile
    CgroupDriver --> ConfigFile
    RuntimeVersion --> ConfigFile
    CNIConfDir --> ConfigFile
    UnprivPorts --> ConfigFile
    InsecureReg --> MirrorFiles["/etc/containerd/certs.d/REGISTRY/hosts.toml"]
```

**Key Configuration Operations:**

1. **Pause Image**: Updated via `sed` to set the sandbox_image to the appropriate pause image for the Kubernetes version
2. **Cgroup Driver**: SystemdCgroup parameter set to `true` for systemd, `false` for cgroupfs
3. **Runtime Versions**: Deprecated `io.containerd.runtime.v1.linux` replaced with `io.containerd.runc.v2`
4. **Unprivileged Ports**: For Kubernetes ≥ 1.22, `enable_unprivileged_ports = true` is added to allow non-root containers to bind to privileged ports
5. **Insecure Registries**: Each registry gets a `hosts.toml` file with `skip_verify = true`

Sources: [pkg/minikube/cruntime/containerd.go:132-225]()

### Containerd Enable Process

```mermaid
sequenceDiagram
    participant E as Enable()
    participant D as disableOthers()
    participant C as populateCRIConfig()
    participant G as generateContainerdConfig()
    participant I as enableIPForwarding()
    participant S as Init.Restart()
    
    E->>D: Disable docker, crio if disOthers=true
    E->>C: Create /etc/crictl.yaml with socket path
    E->>G: Generate /etc/containerd/config.toml
    E->>I: Enable IP forwarding via sysctl
    E->>S: Restart containerd service
```

Sources: [pkg/minikube/cruntime/containerd.go:227-258]()

### Containerd Version Compatibility

Containerd version parsing handles multiple formats:

```
Input: "containerd github.com/containerd/containerd v1.0.0 89623f28b87a6004d4b785663257362d1658a729"
Parse: Extract "v1.0.0" → Remove 'v' → Handle pre-release versions (e.g., "1.2.0~beta")
Output: "1.0.0"
```

Minimum required version: **1.4.0** (enforced in [pkg/minikube/cruntime/cruntime.go:301]())

Sources: [pkg/minikube/cruntime/containerd.go:79-107](), [pkg/minikube/cruntime/cruntime.go:301-315]()

## CRI-O Runtime Implementation

### CRIO Struct and Configuration

The `CRIO` struct is simpler than containerd as it uses podman for some image operations:

| Field | Type | Purpose |
|-------|------|---------|
| `Socket` | string | Path to CRI-O socket |
| `Runner` | CommandRunner | Command execution interface |
| `ImageRepository` | string | Custom image repository |
| `KubernetesVersion` | semver.Version | Target Kubernetes version |
| `Init` | sysinit.Manager | Service management (systemd) |

Sources: [pkg/minikube/cruntime/crio.go:47-54]()

### CRI-O Socket Path

Default CRI-O socket: `/var/run/crio/crio.sock`

Sources: [pkg/minikube/cruntime/crio.go:137-143]()

### CRI-O Configuration Generation

CRI-O configuration is stored in `/etc/crio/crio.conf.d/02-crio.conf`:

```mermaid
graph TD
    Generate["generateCRIOConfig()"]
    
    Generate --> PauseImage["Set pause_image"]
    Generate --> CgroupMgr["Set cgroup_manager<br/>(cgroupfs or systemd)"]
    Generate --> ConmonCgroup["Set conmon_cgroup = 'pod'<br/>avoid validation errors"]
    Generate --> DefaultSysctls["Add default_sysctls list<br/>for K8s >= 1.22"]
    Generate --> UnprivPorts["Add net.ipv4.ip_unprivileged_port_start=0<br/>to default_sysctls"]
    
    PauseImage --> ConfigFile["/etc/crio/crio.conf.d/02-crio.conf"]
    CgroupMgr --> ConfigFile
    ConmonCgroup --> ConfigFile
    DefaultSysctls --> ConfigFile
    UnprivPorts --> ConfigFile
```

**Key Configuration Settings:**

1. **Pause Image**: Set via `sed` command to update `pause_image` parameter
2. **Cgroup Manager**: Explicitly set to avoid default confusion
3. **Conmon Cgroup**: Set to "pod" to avoid validation errors with different cgroup managers
4. **Default Sysctls**: For K8s ≥ 1.22, adds `net.ipv4.ip_unprivileged_port_start=0` to allow non-root containers to bind to privileged ports

Sources: [pkg/minikube/cruntime/crio.go:56-111]()

### CRI-O Enable Process

```mermaid
sequenceDiagram
    participant E as Enable()
    participant D as disableOthers()
    participant C as populateCRIConfig()
    participant G as generateCRIOConfig()
    participant I as enableIPForwarding()
    participant R as enableRootless() [optional]
    participant S as Init.Restart()
    
    E->>D: Disable docker, containerd if disOthers=true
    E->>C: Create /etc/crictl.yaml
    E->>G: Generate /etc/crio/crio.conf.d/02-crio.conf
    E->>I: Enable IP forwarding
    alt inUserNamespace=true
        E->>R: Create /etc/systemd/system/crio.service.d/10-rootless.conf
        E->>R: Set _CRIO_ROOTLESS=1 environment variable
    end
    E->>S: Restart crio service
```

Sources: [pkg/minikube/cruntime/crio.go:216-247]()

### CRI-O Image Operations via Podman

CRI-O uses `podman` command for image operations instead of direct CRI calls:

| Operation | Command |
|-----------|---------|
| Load Image | `sudo podman load -i <path>` |
| Save Image | `sudo podman save <name> -o <path>` |
| Tag Image | `sudo podman tag <source> <target>` |
| Build Image | `sudo podman build -f <file> -t <tag> <src>` |
| Push Image | `sudo podman push <name>` |

Sources: [pkg/minikube/cruntime/crio.go:273-356]()

## Shared CRI Utilities

Both containerd and CRI-O share common utilities through the `crictl` tool for CRI operations.

### CRI Configuration

The `/etc/crictl.yaml` file is populated with the runtime socket path:

```yaml
runtime-endpoint: unix://<socket-path>
```

Sources: [pkg/minikube/cruntime/cri.go:267-285]()

### Container Listing via crictl

```mermaid
graph TD
    List["listCRIContainers()"]
    
    List --> BaseCmd["crictl ps -a --quiet"]
    
    BaseCmd --> NameFilter{"Name filter<br/>specified?"}
    NameFilter -->|Yes| AddName["Add --name=<name>"]
    NameFilter -->|No| CheckNS{"Namespaces<br/>specified?"}
    
    AddName --> CheckNS
    
    CheckNS -->|Yes| LoopNS["For each namespace:<br/>--label io.kubernetes.pod.namespace=<ns>"]
    CheckNS -->|No| RunCmd["Run crictl ps"]
    
    LoopNS --> RunCmd
    RunCmd --> Parse["Parse container IDs"]
    
    Parse --> StateFilter{"State filter<br/>needed?"}
    StateFilter -->|All| Return["Return IDs"]
    StateFilter -->|Paused/Running| RuncList["sudo runc list -f json<br/>in namespace root"]
    
    RuncList --> FilterState["Filter by container status"]
    FilterState --> Return
```

Sources: [pkg/minikube/cruntime/cri.go:52-141]()

### Container Operations via crictl and runc

| Operation | Tool | Command Pattern |
|-----------|------|-----------------|
| List Containers | crictl | `sudo crictl ps -a --quiet [--name=<name>] [--label io.kubernetes.pod.namespace=<ns>]` |
| Pause Containers | runc | `sudo runc [--root <root>] pause <id>` |
| Unpause Containers | runc | `sudo runc [--root <root>] resume <id>` |
| Kill Containers | crictl | `sudo crictl rm --force <ids...>` |
| Stop Containers | crictl | `sudo crictl stop --timeout=10 <ids...>` |
| Pull Image | crictl | `sudo crictl pull <name>` |
| Remove Image | crictl | `sudo crictl rmi <name>` |

**Note**: containerd uses `--root /run/containerd/runc/k8s.io` for runc operations, while CRI-O uses the default root.

Sources: [pkg/minikube/cruntime/cri.go:52-265](), [pkg/minikube/cruntime/containerd.go:484-517](), [pkg/minikube/cruntime/crio.go:383-416]()

### Image Listing via crictl

Images are listed using `crictl images --output json` and parsed into a common structure:

```go
type crictlImages struct {
    Images []struct {
        ID          string
        RepoTags    []string
        RepoDigests []string
        Size        string
    }
}
```

Sources: [pkg/minikube/cruntime/cri.go:41-50](), [pkg/minikube/cruntime/cri.go:304-329]()

## Image Operations

### Containerd Image Operations

```mermaid
graph TD
    subgraph "Native ctr Operations"
        LoadImg["LoadImage()<br/>sudo ctr -n=k8s.io images import"]
        SaveImg["SaveImage()<br/>sudo ctr -n=k8s.io images export"]
        TagImg["TagImage()<br/>sudo ctr -n=k8s.io images tag"]
        PushImg["PushImage()<br/>sudo ctr -n=k8s.io images push"]
    end
    
    subgraph "CRI Operations"
        PullImg["PullImage()<br/>pullCRIImage() via crictl"]
        RemoveImg["RemoveImage()<br/>removeCRIImage() via crictl"]
        ListImg["ListImages()<br/>listCRIImages() via crictl"]
    end
    
    subgraph "Build Operations"
        BuildImg["BuildImage()<br/>sudo buildctl build"]
        DownloadRemote["downloadRemote()<br/>git clone or curl + tar"]
    end
    
    Manager["Manager Interface"]
    Manager --> LoadImg
    Manager --> SaveImg
    Manager --> TagImg
    Manager --> PushImg
    Manager --> PullImg
    Manager --> RemoveImg
    Manager --> ListImg
    Manager --> BuildImg
    
    BuildImg --> DownloadRemote
```

**Containerd uses two tools**:
- **`ctr`**: Native containerd CLI for load/save/tag/push operations with namespace `-n=k8s.io`
- **`crictl`**: CRI tool for pull/remove/list operations
- **`buildctl`**: For building images using BuildKit

Sources: [pkg/minikube/cruntime/containerd.go:283-434]()

### CRI-O Image Operations

CRI-O uses **podman** for most image operations (load, save, tag, build, push) and **crictl** for pull/remove/list:

Sources: [pkg/minikube/cruntime/crio.go:273-356]()

## Preloading System

Both runtimes support preloading Kubernetes images from compressed tarballs for faster cluster startup.

### Preload Flow

```mermaid
sequenceDiagram
    participant P as Preload()
    participant C as Check PreloadExists()
    participant I as Check ImagesPreloaded()
    participant T as Transfer Tarball
    participant E as Extract Tarball
    participant R as Restart Runtime
    
    P->>C: Check if preload tarball exists
    alt Tarball exists
        P->>I: Check if images already loaded
        alt Images not preloaded
            P->>T: Copy preloaded.tar.lz4 to /preloaded.tar.lz4
            P->>E: sudo tar --xattrs -I lz4 -C /var -xf /preloaded.tar.lz4
            P->>T: Remove tarball
            P->>R: Restart runtime to pick up images
        end
    end
```

### Containerd Preload Verification

Containerd checks if images are preloaded by running `crictl images --output json` and verifying all required images exist:

```go
for _, requiredImage := range imgs {
    found := false
    for _, loadedImage := range jsonImages.Images {
        for _, repoTag := range loadedImage.RepoTags {
            if addRepoTagToImageName(requiredImage) == repoTag {
                found = true
            }
        }
    }
    if !found {
        return false  // Not all images preloaded
    }
}
```

Sources: [pkg/minikube/cruntime/containerd.go:520-634]()

### CRI-O Preload Verification

CRI-O uses the same `crictl images` approach as containerd for verification.

Sources: [pkg/minikube/cruntime/crio.go:418-479]()

## Cgroup Driver Detection

Both runtimes support detecting and configuring the cgroup driver.

### Containerd Cgroup Driver Detection

Containerd cgroup driver is determined by querying `crictl info` and extracting the `SystemdCgroup` option from the runc runtime configuration:

```mermaid
graph TD
    GetDriver["CGroupDriver()"]
    
    GetDriver --> CrictlInfo["sudo crictl info<br/>Get JSON info"]
    CrictlInfo --> Parse["Parse JSON:<br/>config.containerd.runtimes.runc.options.SystemdCgroup"]
    
    Parse --> Check{"SystemdCgroup<br/>value?"}
    Check -->|true| Systemd["Return 'systemd'"]
    Check -->|false| Cgroupfs["Return 'cgroupfs'"]
    Check -->|default| Default["Return 'cgroupfs'"]
```

**Note**: The deprecated `systemd_cgroup` top-level config parameter is ignored; only the runc-specific `SystemdCgroup` option matters.

Sources: [pkg/minikube/cruntime/containerd.go:436-477]()

### CRI-O Cgroup Driver Detection

CRI-O cgroup driver is detected by parsing `crio config` output:

```
cgroup_manager = "cgroupfs"  or  cgroup_manager = "systemd"
```

Default is "systemd" if not found.

Sources: [pkg/minikube/cruntime/crio.go:358-376]()

## Rootless Support

### Containerd Rootless Requirements

Containerd rootless mode requires:
- Kernel ≥ 5.11 (for overlayfs support)
- Kernel ≥ 5.13 recommended (for SELinux with overlayfs)
- `restrict_oom_score_adj = true` in configuration

Sources: [pkg/minikube/cruntime/containerd.go:230-238]()

### CRI-O Rootless Configuration

CRI-O rootless mode is enabled by creating systemd drop-in file:

```ini
# /etc/systemd/system/crio.service.d/10-rootless.conf
[Service]
Environment="_CRIO_ROOTLESS=1"
```

This is followed by `systemctl daemon-reload` and service restart.

Sources: [pkg/minikube/cruntime/crio.go:179-214](), [pkg/minikube/cruntime/crio.go:232-244]()

## Kubelet Options

Both runtimes return appropriate kubelet flags for CRI communication:

### Kubernetes < 1.24

```go
// Containerd
{
    "container-runtime": "remote",
    "container-runtime-endpoint": "unix:///run/containerd/containerd.sock"
}

// CRI-O
{
    "container-runtime": "remote",
    "container-runtime-endpoint": "unix:///var/run/crio/crio.sock"
}
```

### Kubernetes ≥ 1.24

```go
// Containerd
{
    "container-runtime-endpoint": "unix:///run/containerd/containerd.sock"
}

// CRI-O
{
    "container-runtime-endpoint": "unix:///var/run/crio/crio.sock"
}
```

The `"container-runtime": "remote"` flag is no longer needed in Kubernetes 1.24+ as it only supports CRI.

Sources: [pkg/minikube/cruntime/containerd.go:479-482](), [pkg/minikube/cruntime/crio.go:378-381](), [pkg/minikube/cruntime/cri.go:342-371]()

## Key Differences: containerd vs CRI-O

| Aspect | containerd | CRI-O |
|--------|-----------|-------|
| **Socket Path** | `/run/containerd/containerd.sock` | `/var/run/crio/crio.sock` |
| **Config File** | `/etc/containerd/config.toml` | `/etc/crio/crio.conf.d/02-crio.conf` |
| **Image Load/Save** | `ctr -n=k8s.io` | `podman` |
| **Image Pull/Remove** | `crictl` | `crictl` |
| **Build Tool** | `buildctl` (BuildKit) | `podman build` |
| **Runc Namespace** | `/run/containerd/runc/k8s.io` | Default root |
| **Insecure Registries** | `/etc/containerd/certs.d/` | N/A |
| **Version Command** | `containerd --version` | `crio --version` |
| **Minimum Version** | 1.4.0 | N/A |

Sources: [pkg/minikube/cruntime/containerd.go](), [pkg/minikube/cruntime/crio.go]()

---

# Page: Addon System

# Addon System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/minikube/cmd/config/disable.go](cmd/minikube/cmd/config/disable.go)
- [cmd/minikube/cmd/config/enable.go](cmd/minikube/cmd/config/enable.go)
- [cmd/minikube/cmd/config/prompt.go](cmd/minikube/cmd/config/prompt.go)
- [deploy/addons/assets.go](deploy/addons/assets.go)
- [deploy/addons/volcano/volcano-development.yaml.tmpl](deploy/addons/volcano/volcano-development.yaml.tmpl)
- [pkg/addons/addons.go](pkg/addons/addons.go)
- [pkg/addons/addons_test.go](pkg/addons/addons_test.go)
- [pkg/addons/config.go](pkg/addons/config.go)
- [pkg/addons/helm.go](pkg/addons/helm.go)
- [pkg/addons/helm_test.go](pkg/addons/helm_test.go)
- [pkg/addons/validations.go](pkg/addons/validations.go)
- [pkg/addons/validations_test.go](pkg/addons/validations_test.go)
- [pkg/minikube/assets/addons.go](pkg/minikube/assets/addons.go)
- [pkg/minikube/config/extra_options.go](pkg/minikube/config/extra_options.go)
- [site/content/en/docs/contrib/addons.en.md](site/content/en/docs/contrib/addons.en.md)
- [site/content/en/docs/contrib/releasing/gvisor.md](site/content/en/docs/contrib/releasing/gvisor.md)
- [test/integration/testdata/vcjob.yaml](test/integration/testdata/vcjob.yaml)

</details>



The minikube Addon System extends cluster functionality through optional components that can be enabled or disabled. Addons are deployed as Kubernetes manifests or Helm charts and include features like dashboards, ingress controllers, storage provisioners, GPU device plugins, and observability tools.

## System Architecture

The addon system consists of three primary layers: the command interface, the addon management layer, and the deployment layer.

**High-Level Addon System Architecture**

```mermaid
graph TB
    subgraph "CLI Layer"
        EnableCmd["addonsEnableCmd<br/>cmd/minikube/cmd/config/enable.go"]
        DisableCmd["addonsDisableCmd<br/>cmd/minikube/cmd/config/disable.go"]
        ListCmd["addonsListCmd<br/>cmd/minikube/cmd/config/addons_list.go"]
    end
    
    subgraph "Addon Management Layer"
        SetAndSave["SetAndSave()<br/>pkg/addons/addons.go:185-204"]
        RunCallbacks["RunCallbacks()<br/>pkg/addons/addons.go:69-97"]
        EnableOrDisable["EnableOrDisableAddon()<br/>pkg/addons/addons.go:238-312"]
    end
    
    subgraph "Registry Layer"
        AssetsAddons["assets.Addons map<br/>pkg/minikube/assets/addons.go:116-797"]
        ConfigAddons["addons.Addons slice<br/>pkg/addons/config.go:44-249"]
        EmbedFS["embed.FS assets<br/>deploy/addons/assets.go:21-181"]
    end
    
    subgraph "Deployment Layer"
        KubectlDeploy["kubectlCommand()<br/>kubectl apply/delete"]
        HelmDeploy["helmUninstallOrInstall()<br/>pkg/addons/helm.go:69-74"]
        Runner["command.Runner<br/>executes in VM/container"]
    end
    
    EnableCmd --> SetAndSave
    DisableCmd --> SetAndSave
    SetAndSave --> RunCallbacks
    RunCallbacks --> EnableOrDisable
    
    EnableOrDisable --> AssetsAddons
    EnableOrDisable --> ConfigAddons
    EnableOrDisable --> EmbedFS
    
    EnableOrDisable --> KubectlDeploy
    EnableOrDisable --> HelmDeploy
    KubectlDeploy --> Runner
    HelmDeploy --> Runner
```

The system uses two parallel addon registries: `assets.Addons` defines addon metadata and embedded assets, while `addons.Addons` specifies validation and callback functions.

Sources: [pkg/minikube/assets/addons.go:116-797](), [pkg/addons/config.go:44-249](), [pkg/addons/addons.go:69-312](), [cmd/minikube/cmd/config/enable.go:36-97]()

## Core Data Structures

The addon system uses two primary structures defined in different packages:

**Addon Definition Structure**

```mermaid
classDiagram
    class AssetsAddon {
        +Assets []*BinAsset
        +enabled bool
        +addonName string
        +Maintainer string
        +VerifiedMaintainer string
        +Docs string
        +Images map[string]string
        +Registries map[string]string
        +HelmChart *HelmChart
        +Name() string
        +IsEnabled(cc) bool
        +IsEnabledOrDefault(cc) bool
    }
    
    class ConfigAddon {
        +name string
        +set setFn
        +validations []setFn
        +callbacks []setFn
    }
    
    class BinAsset {
        +sourcePath string
        +targetDir string
        +targetName string
        +permissions string
        +IsTemplate() bool
        +Evaluate(data) CopyableFile
    }
    
    class HelmChart {
        +Name string
        +Repo string
        +Namespace string
        +Values []string
        +ValueFiles []string
    }
    
    AssetsAddon "1" --> "*" BinAsset : contains
    AssetsAddon "1" --> "0..1" HelmChart : may use
```

The `assets.Addon` structure (defined in [pkg/minikube/assets/addons.go:47-60]()) contains:
- **Assets**: Manifest files and templates (`*BinAsset` references)
- **enabled**: Default enabled state
- **addonName**: Unique identifier
- **Maintainer**: Responsible organization (e.g., "Kubernetes", "minikube", "3rd party")
- **VerifiedMaintainer**: GitHub handle for 3rd party addons
- **Docs**: Documentation URL
- **Images**: Map of image keys to container image references (with digests)
- **Registries**: Default registry for each image
- **HelmChart**: Optional Helm chart configuration

The `addons.Addon` structure (defined in [pkg/addons/config.go:27-32]()) contains:
- **name**: Addon identifier (matches `assets.Addon.addonName`)
- **set**: Function to persist addon state (typically `SetBool`)
- **validations**: Pre-flight checks before enabling
- **callbacks**: Functions to execute during enable/disable

Sources: [pkg/minikube/assets/addons.go:47-80](), [pkg/addons/config.go:27-32](), [pkg/minikube/assets/addons.go:37-44]()

## Command Interface

The addon system exposes three primary CLI commands:

| Command | Implementation | Description |
|---------|---------------|-------------|
| `minikube addons list` | [cmd/minikube/cmd/config/addons_list.go]() | Display available addons and their status |
| `minikube addons enable <name>` | [cmd/minikube/cmd/config/enable.go:36-97]() | Enable an addon with optional custom images/registries |
| `minikube addons disable <name>` | [cmd/minikube/cmd/config/disable.go:31-62]() | Disable an addon and remove its resources |

**Addon Enable Flow**

```mermaid
sequenceDiagram
    participant User
    participant addonsEnableCmd
    participant SetAndSave
    participant RunCallbacks
    participant invoke
    participant EnableOrDisableAddon
    participant Runner
    
    User->>addonsEnableCmd: minikube addons enable dashboard
    addonsEnableCmd->>addonsEnableCmd: isAddonValid("dashboard")
    addonsEnableCmd->>addonsEnableCmd: Check deprecations
    addonsEnableCmd->>SetAndSave: SetAndSave(profile, "dashboard", "true")
    
    SetAndSave->>RunCallbacks: RunCallbacks(cc, "dashboard", "true")
    RunCallbacks->>invoke: invoke validations
    
    alt Validations fail
        invoke-->>User: Return validation error
    end
    
    RunCallbacks->>invoke: invoke callbacks
    invoke->>EnableOrDisableAddon: EnableOrDisableAddon(cc, "dashboard", "true")
    
    EnableOrDisableAddon->>EnableOrDisableAddon: SelectAndPersistImages(addon, cc)
    EnableOrDisableAddon->>EnableOrDisableAddon: GenerateTemplateData(addon, cc)
    EnableOrDisableAddon->>EnableOrDisableAddon: enableOrDisableAddonInternal()
    EnableOrDisableAddon->>Runner: Copy assets to VM/container
    EnableOrDisableAddon->>Runner: kubectl apply -f manifests
    
    EnableOrDisableAddon-->>SetAndSave: Success
    SetAndSave->>SetAndSave: Set(cc, "dashboard", "true")
    SetAndSave->>SetAndSave: config.Write(profile, cc)
    SetAndSave-->>User: "The 'dashboard' addon is enabled"
```

The enable command supports custom image and registry overrides via flags:
```bash
minikube addons enable registry \
  --images=Registry=myregistry:2.8.1 \
  --registries=Registry=myregistry.io
```

Sources: [cmd/minikube/cmd/config/enable.go:36-97](), [pkg/addons/addons.go:185-204](), [pkg/addons/addons.go:69-97](), [pkg/addons/addons.go:238-312]()

## Addon Categories and Examples

Minikube ships with 40+ addons organized by functionality:

| Category | Example Addons | Key Features |
|----------|---------------|--------------|
| **UI & Observability** | dashboard, metrics-server, headlamp, yakd, inspektor-gadget | Cluster visualization, metrics collection, pod inspection |
| **Storage** | default-storageclass, storage-provisioner, storage-provisioner-rancher, volumesnapshots, csi-hostpath-driver | PersistentVolume provisioning, snapshot support |
| **Networking** | ingress, metallb, kong, ingress-dns | Load balancing, ingress controllers, DNS |
| **Registry** | registry, registry-creds, registry-aliases | Local container registry, credential management |
| **Service Mesh** | istio, istio-provisioner | Service mesh control plane |
| **GPU Support** | nvidia-device-plugin, nvidia-driver-installer, amd-gpu-device-plugin | GPU resource scheduling |
| **Security & Auth** | pod-security-policy, gcp-auth | Pod security policies, GCP credential injection |
| **Scheduling** | volcano | Batch job scheduling |
| **Development** | auto-pause, freshpod, gvisor, portainer, cloud-spanner | Auto-pausing, pod restarts, sandboxing, emulators |

### Representative Addon Definitions

**Manifest-based addon (dashboard)**:
```go
"dashboard": NewAddon([]*BinAsset{
    MustBinAsset(addons.DashboardAssets, 
        "dashboard/dashboard-ns.yaml", 
        vmpath.GuestAddonsDir, "dashboard-ns.yaml", "0640"),
    MustBinAsset(addons.DashboardAssets, 
        "dashboard/dashboard-dp.yaml.tmpl", 
        vmpath.GuestAddonsDir, "dashboard-dp.yaml", "0640"),
    // ... more assets
}, false, "dashboard", "Kubernetes", "", "https://...", 
   map[string]string{
       "Dashboard": "kubernetesui/dashboard:v2.7.0@sha256:...",
       "MetricsScraper": "kubernetesui/metrics-scraper:v1.0.8@sha256:...",
   }, 
   map[string]string{
       "Dashboard": "docker.io",
       "MetricsScraper": "docker.io",
   }, nil)
```

**Template-based addon with configuration (ingress)**:
```go
"ingress": NewAddon([]*BinAsset{
    MustBinAsset(addons.IngressAssets,
        "ingress/ingress-deploy.yaml.tmpl",
        vmpath.GuestAddonsDir, "ingress-deploy.yaml", "0640"),
}, false, "ingress", "Kubernetes", "", "https://...",
   map[string]string{
       "IngressController": "ingress-nginx/controller:v1.14.1@sha256:...",
       "KubeWebhookCertgenCreate": "ingress-nginx/kube-webhook-certgen:v1.6.5@sha256:...",
       "KubeWebhookCertgenPatch": "ingress-nginx/kube-webhook-certgen:v1.6.5@sha256:...",
   },
   map[string]string{
       "IngressController": "registry.k8s.io",
       "KubeWebhookCertgenCreate": "registry.k8s.io",
       "KubeWebhookCertgenPatch": "registry.k8s.io",
   }, nil)
```

All addon definitions are stored in the `assets.Addons` map ([pkg/minikube/assets/addons.go:116-797]()) with corresponding callback configurations in `addons.Addons` ([pkg/addons/config.go:44-249]()).

Sources: [pkg/minikube/assets/addons.go:116-797](), [pkg/addons/config.go:44-249]()

## Addon Lifecycle and State Management

Addon state is persisted in the cluster configuration file (`$MINIKUBE_HOME/profiles/<profile>/config.json`) as a boolean map:

```go
type ClusterConfig struct {
    // ...
    Addons map[string]bool `json:"addons"`
    // ...
}
```

**Addon State Checking**

```mermaid
flowchart TD
    Start["IsEnabled(cc)"] --> CheckMap{"Addon in<br/>cc.Addons map?"}
    CheckMap -->|Yes| ReturnValue["Return cc.Addons[name]"]
    CheckMap -->|No| ReturnDefault["Return false"]
    
    Start2["IsEnabledOrDefault(cc)"] --> CheckMap2{"Addon in<br/>cc.Addons map?"}
    CheckMap2 -->|Yes| ReturnValue2["Return cc.Addons[name]"]
    CheckMap2 -->|No| ReturnDefaultState["Return addon.enabled<br/>(default state)"]
```

Two addons are enabled by default:
- **default-storageclass**: Provides default StorageClass for PersistentVolumeClaims
- **storage-provisioner**: Dynamically provisions PersistentVolumes

Sources: [pkg/minikube/assets/addons.go:89-107](), [pkg/minikube/assets/addons.go:174-180](), [pkg/minikube/assets/addons.go:188-198]()

**Enable/Disable Lifecycle**

```mermaid
flowchart TD
    Start([EnableOrDisableAddon]) --> CheckAlreadySet{"isAddonAlreadySet()?"}
    CheckAlreadySet -->|Already Set| ReturnEarly["Return (no-op)"]
    CheckAlreadySet -->|Not Set| SelectImages["SelectAndPersistImages(addon, cc)"]
    
    SelectImages --> CheckCluster{"Cluster running?"}
    CheckCluster -->|No| SaveOnly["Set config only, return"]
    CheckCluster -->|Yes| GetRunner["machine.CommandRunner(host)"]
    
    GetRunner --> AddonChecks["addonSpecificChecks(cc, name, enable)"]
    AddonChecks --> GenerateData["GenerateTemplateData(addon, cc, networkInfo)"]
    GenerateData --> InternalEnable["enableOrDisableAddonInternal()"]
    
    InternalEnable --> ProcessAssets["Process BinAssets"]
    ProcessAssets --> CopyFiles["runner.Copy(f)"]
    CopyFiles --> CheckDeployType{"Helm or<br/>kubectl?"}
    
    CheckDeployType -->|Helm| HelmCheck["HelmChart != nil"]
    HelmCheck --> InstallHelm["helmInstallBinary(addon, runner)"]
    InstallHelm --> HelmCmd["helmUninstallOrInstall(ctx, chart, enable)"]
    HelmCmd --> RunHelm["runner.RunCmd(helm upgrade/uninstall)"]
    
    CheckDeployType -->|kubectl| BuildCmd["kubectlCommand(ctx, cc, files, enable)"]
    BuildCmd --> RunKubectl["runner.RunCmd(kubectl apply/delete)"]
    
    RunHelm --> RetryLogic["retry.Expo(apply, 250ms, 2min)"]
    RunKubectl --> RetryLogic
    RetryLogic --> Success([Success])
```

Sources: [pkg/addons/addons.go:238-312](), [pkg/addons/addons.go:418-484]()

## Image and Registry Customization

Users can override default images and registries when enabling addons. This supports air-gapped environments, private registries, and custom image versions.

**Command-line Flags**:
```bash
minikube addons enable registry \
  --images="KubeRegistryProxy=myregistry/proxy:v1.0,Registry=myregistry/registry:3.0" \
  --registries="KubeRegistryProxy=gcr.io,Registry=docker.io"
```

**Image Selection Process**

```mermaid
flowchart TD
    Start["SelectAndPersistImages(addon, cc)"] --> ParseUserImages["parseMapString(viper.GetString(AddonImages))"]
    ParseUserImages --> ParseUserRegs["parseMapString(viper.GetString(AddonRegistries))"]
    ParseUserRegs --> GetStoredImages["cc.CustomAddonImages[addon.Name()]"]
    GetStoredImages --> GetStoredRegs["cc.CustomAddonRegistries[addon.Name()]"]
    
    GetStoredRegs --> MergeImages["mergeMaps(addonImages, userImages)"]
    MergeImages --> OverrideDefaults["overrideDefaults(addon.Images, merged)"]
    OverrideDefaults --> FilterImages["filterKeySpace(addon.Images, final)"]
    
    FilterImages --> MergeRegs["mergeMaps(addonRegs, userRegs)"]
    MergeRegs --> OverrideRegDefaults["overrideDefaults(addon.Registries, merged)"]
    OverrideRegDefaults --> FilterRegs["filterKeySpace(addon.Registries, final)"]
    
    FilterRegs --> PersistImages["cc.CustomAddonImages[name] = finalImages"]
    PersistImages --> PersistRegs["cc.CustomAddonRegistries[name] = finalRegs"]
    PersistRegs --> Return["Return (images, registries, nil)"]
```

The `SelectAndPersistImages` function ([pkg/minikube/assets/addons.go:844-892]()) performs image resolution with precedence:
1. User-provided images via CLI flags (highest priority)
2. Previously saved custom images in cluster config
3. Default images defined in addon definition (fallback)

Image keys must match those defined in the addon's `Images` map. For example, the registry addon uses keys `KubeRegistryProxy` and `Registry` ([pkg/minikube/assets/addons.go:367-389]()).

**Special Registry Handling for Aliyun Mirror**

When `cc.KubernetesConfig.ImageRepository` is set to `constants.AliyunMirror`, the `FixAddonImagesAndRegistries` function ([pkg/minikube/assets/addons.go:917-1032]()) automatically remaps certain images to Aliyun-hosted mirrors using mappings from [deploy/addons/aliyun_mirror.json]().

Sources: [pkg/minikube/assets/addons.go:844-892](), [pkg/minikube/assets/addons.go:799-826](), [pkg/minikube/assets/addons.go:917-1032](), [cmd/minikube/cmd/config/enable.go:83-88]()

## Validation and Callback System

The addon system uses a validation and callback architecture to ensure prerequisites are met and to perform addon-specific actions.

**Validation Functions**

Defined in the `addons.Addon.validations` field ([pkg/addons/config.go:30]()), validations run before any addon changes. Common validations include:

| Validation Function | Purpose | Example Addons |
|---------------------|---------|----------------|
| `isRuntimeContainerd` | Checks if containerd is the container runtime | gvisor |
| `isVolumesnapshotsEnabled` | Warns if volumesnapshots addon is disabled | csi-hostpath-driver |
| `isKVMDriverForNVIDIA` | Verifies KVM driver for GPU support | nvidia-driver-installer, nvidia-gpu-device-plugin |

```go
// Example from pkg/addons/config.go:73-77
{
    name:        "gvisor",
    set:         SetBool,
    validations: []setFn{isRuntimeContainerd},
    callbacks:   []setFn{EnableOrDisableAddon, verifyAddonStatus},
}
```

**Callback Functions**

Defined in the `addons.Addon.callbacks` field ([pkg/addons/config.go:31]()), callbacks execute during enable/disable operations:

| Callback Function | Purpose | Implementation |
|-------------------|---------|----------------|
| `EnableOrDisableAddon` | Core enable/disable logic, applies manifests | [pkg/addons/addons.go:238-312]() |
| `verifyAddonStatus` | Waits for addon pods to be ready | [pkg/addons/addons.go:486-517]() |
| `enableOrDisableStorageClasses` | Manages storage class addons | [pkg/addons/storage_classes.go]() |
| `enableOrDisableAutoPause` | Configures auto-pause systemd service | [pkg/addons/auto_pause.go]() |
| `enableOrDisableGCPAuth` | Mounts GCP credentials | [pkg/addons/gcp_auth.go]() |

**Validation and Callback Execution Flow**

```mermaid
sequenceDiagram
    participant RunCallbacks
    participant invoke as invoke()
    participant Validation as Validation Functions
    participant Callback as Callback Functions
    
    RunCallbacks->>invoke: invoke(cc, name, value, addon.validations)
    
    loop For each validation function
        invoke->>Validation: validationFn(cc, name, value, options)
        alt Validation fails
            Validation-->>invoke: Return error
            invoke-->>RunCallbacks: Return error (stop)
        else ErrSkipThisAddon
            Validation-->>invoke: Return ErrSkipThisAddon
            invoke-->>RunCallbacks: Return ErrSkipThisAddon (stop)
        else Success
            Validation-->>invoke: Return nil (continue)
        end
    end
    
    invoke-->>RunCallbacks: Validations passed
    
    RunCallbacks->>invoke: invoke(cc, name, value, addon.callbacks)
    
    loop For each callback function
        invoke->>Callback: callbackFn(cc, name, value, options)
        alt Callback fails
            Callback-->>invoke: Return error
            invoke-->>RunCallbacks: Return error (stop)
        else Success
            Callback-->>invoke: Return nil (continue)
        end
    end
    
    invoke-->>RunCallbacks: Callbacks complete
```

Sources: [pkg/addons/addons.go:69-97](), [pkg/addons/addons.go:207-222](), [pkg/addons/validations.go:52-88](), [pkg/addons/config.go:44-249]()

**Addon-Specific Checks**

The `addonSpecificChecks` function ([pkg/addons/addons.go:314-370]()) performs runtime checks:

- **ingress**: Displays tunnel tip for KIC driver on macOS/Windows
- **istio**: Warns if cluster has insufficient memory/CPU
- **registry**: Displays forwarded port for KIC driver
- **auto-pause**: Disables systemd service before manifest deletion
- **gcp-auth**: Verifies GCP credentials are mounted
- **volcano**: Blocks enabling with CRI-O runtime (incompatible)

Sources: [pkg/addons/addons.go:314-370]()

## Template Rendering System

Addons can use Go templates (`.tmpl` files) to inject runtime configuration. Templates are rendered using the `Evaluate` method on `BinAsset` objects.

**Template Data Structure**

```go
// Generated by GenerateTemplateData in pkg/minikube/assets/addons.go
type TemplateData struct {
    ImageRepository        string
    LoadBalancerStartIP    string
    LoadBalancerEndIP      string
    CustomIngressCert      string
    ContainerRuntime       string
    ControlPlaneNodeIP     string
    ControlPlaneNodePort   int
    Arch                   string
    ExoticArch             bool
    Images                 map[string]string
    Registries             map[string]string
    CustomRegistries       map[string]string
    NetworkInfo            NetworkInfo
}
```

**Template Processing Flow**

```mermaid
flowchart TD
    Start["enableOrDisableAddonInternal(addon)"] --> LoopAssets["For each asset in addon.Assets"]
    
    LoopAssets --> IsTemplate{"asset.IsTemplate()?"}
    IsTemplate -->|Yes| Evaluate["asset.Evaluate(data)"]
    IsTemplate -->|No| UseAsset["Use asset as-is"]
    
    Evaluate --> ProcessedFile["CopyableFile with rendered content"]
    UseAsset --> ProcessedFile
    
    ProcessedFile --> GetPath["fPath = f.GetTargetDir() + f.GetTargetName()"]
    GetPath --> CheckEnable{"enable?"}
    
    CheckEnable -->|Yes| CopyToVM["runner.Copy(f)"]
    CheckEnable -->|No| RemoveFromVM["runner.Remove(f)"]
    
    CopyToVM --> CollectYAML{"strings.HasSuffix(fPath, .yaml)?"}
    RemoveFromVM --> CollectYAML
    CollectYAML -->|Yes| AddToList["deployFiles = append(deployFiles, fPath)"]
    CollectYAML -->|No| Continue["Continue"]
    
    AddToList --> Continue
    Continue --> MoreAssets{"More assets?"}
    MoreAssets -->|Yes| LoopAssets
    MoreAssets -->|No| DeployFiles["Deploy collected YAML files"]
```

**Example Template Variables**

From the ingress addon deployment template ([deploy/addons/ingress/ingress-deploy.yaml.tmpl]()):
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ingress-nginx-controller
spec:
  template:
    spec:
      containers:
      - image: {{.CustomRegistries.IngressController | default .ImageRepository | default .Registries.IngressController}}{{.Images.IngressController}}
        args:
        - --controller-class=k8s.io/ingress-nginx
```

The template uses:
- `.Images.IngressController`: Image name with digest
- `.Registries.IngressController`: Default registry (registry.k8s.io)
- `.CustomRegistries.IngressController`: User-provided registry override
- `.ImageRepository`: Global registry override (if set)

Sources: [pkg/addons/addons.go:418-451](), [pkg/minikube/assets/addons.go:893-916](), [pkg/minikube/assets/vm_assets.go]()

## Embedded Asset System

Addon manifests and templates are embedded directly into the minikube binary using Go's `embed` package. This eliminates external dependencies and ensures addons are always available.

**Asset Organization**

```
deploy/addons/
├── assets.go                 # embed.FS declarations
├── dashboard/
│   ├── dashboard-ns.yaml
│   ├── dashboard-dp.yaml.tmpl
│   └── ...
├── ingress/
│   └── ingress-deploy.yaml.tmpl
├── registry/
│   ├── registry-rc.yaml.tmpl
│   ├── registry-svc.yaml
│   └── registry-proxy.yaml.tmpl
└── ...
```

**Embed Declarations**

Each addon's files are embedded into a dedicated `embed.FS` variable ([deploy/addons/assets.go:21-181]()):

```go
// DashboardAssets assets for dashboard addon
//go:embed dashboard/*.yaml dashboard/*.tmpl
DashboardAssets embed.FS

// IngressAssets assets for ingress addon
//go:embed ingress/*.tmpl
IngressAssets embed.FS

// RegistryAssets assets for registry addon
//go:embed registry/*.tmpl registry/*.yaml
RegistryAssets embed.FS
```

**Asset Reference in Addon Definitions**

The `MustBinAsset` function ([pkg/minikube/assets/vm_assets.go]()) creates `BinAsset` objects that reference the embedded files:

```go
"registry": NewAddon([]*BinAsset{
    MustBinAsset(
        addons.RegistryAssets,              // embed.FS reference
        "registry/registry-rc.yaml.tmpl",   // source path in embed.FS
        vmpath.GuestAddonsDir,               // target directory (/etc/kubernetes/addons)
        "registry-rc.yaml",                  // target filename
        "0640"),                             // permissions
    // ... more assets
}, ...)
```

When enabled, assets are:
1. Read from the embedded filesystem
2. Rendered (if templates) with runtime data
3. Copied to the guest VM/container at `/etc/kubernetes/addons`
4. Applied to the cluster via `kubectl apply`

Sources: [deploy/addons/assets.go:21-181](), [pkg/minikube/assets/addons.go:367-389]()

## Helm-Based Addon Deployment

Some addons use Helm charts instead of raw Kubernetes manifests. The system automatically installs Helm in the cluster when needed.

**Helm Chart Structure**

```go
type HelmChart struct {
    Name       string      // Release name
    Repo       string      // Chart repository/path
    Namespace  string      // Target namespace
    Values     []string    // --set key=value pairs
    ValueFiles []string    // --values file paths
}
```

**Helm Deployment Flow**

```mermaid
flowchart TD
    Start["enableOrDisableAddonInternal(addon)"] --> CheckHelm{"addon.HelmChart != nil?"}
    CheckHelm -->|No| UseKubectl["Use kubectl deployment path"]
    CheckHelm -->|Yes| TestHelm["runner.RunCmd(test -f /usr/bin/helm)"]
    
    TestHelm --> HelmExists{"Helm installed?"}
    HelmExists -->|No| DownloadHelm["Download get-helm-3 script"]
    DownloadHelm --> InstallHelm["Execute installation script"]
    InstallHelm --> MoveHelm["Move /usr/local/bin/helm to /usr/bin/helm"]
    MoveHelm --> BuildCmd["helmUninstallOrInstall(ctx, chart, enable)"]
    
    HelmExists -->|Yes| BuildCmd
    
    BuildCmd --> CheckAction{"enable?"}
    CheckAction -->|Yes| InstallCmd["installHelmChart(ctx, chart)"]
    CheckAction -->|No| UninstallCmd["uninstallHelmChart(ctx, chart)"]
    
    InstallCmd --> BuildArgs["KUBECONFIG=... helm upgrade --install"]
    UninstallCmd --> BuildUninstallArgs["KUBECONFIG=... helm uninstall"]
    
    BuildArgs --> AddNamespace["--namespace + --create-namespace"]
    AddNamespace --> AddValues["--set for each Values entry"]
    AddValues --> AddValueFiles["--values for each ValueFiles entry"]
    AddValueFiles --> RunCmd["runner.RunCmd(helm command)"]
    
    BuildUninstallArgs --> AddUninstallNS["--namespace if specified"]
    AddUninstallNS --> RunCmd
    
    RunCmd --> Return["Return error or nil"]
```

**Helm Command Construction**

Install command example ([pkg/addons/helm.go:32-54]()):
```bash
sudo KUBECONFIG=/var/lib/minikube/kubeconfig \
  helm upgrade --install <name> <repo> \
  --create-namespace \
  --namespace <namespace> \
  --set key1=value1 \
  --set key2=value2 \
  --values /path/to/values.yaml
```

Uninstall command example ([pkg/addons/helm.go:57-66]()):
```bash
sudo KUBECONFIG=/var/lib/minikube/kubeconfig \
  helm uninstall <name> \
  --namespace <namespace>
```

No addons currently use Helm charts in the default distribution, but the infrastructure supports third-party Helm-based addons.

Sources: [pkg/addons/helm.go:32-99](), [pkg/minikube/assets/addons.go:37-44](), [pkg/addons/addons.go:453-464]()

## Creating Custom Addons

Developers can add new addons to minikube by following this process:

### 1. Create Addon Manifests

Create a directory under `deploy/addons/<addon-name>/` with YAML manifests and/or templates:

```
deploy/addons/my-addon/
├── deployment.yaml.tmpl
├── service.yaml
└── rbac.yaml
```

### 2. Add Embed Declaration

In [deploy/addons/assets.go](), declare the embedded filesystem:

```go
// MyAddonAssets assets for my-addon addon
//go:embed my-addon/*.yaml my-addon/*.tmpl
MyAddonAssets embed.FS
```

### 3. Register in Addon Registry

Add entry to `assets.Addons` map in [pkg/minikube/assets/addons.go:116-797]():

```go
"my-addon": NewAddon([]*BinAsset{
    MustBinAsset(
        addons.MyAddonAssets,
        "my-addon/deployment.yaml.tmpl",
        vmpath.GuestAddonsDir,
        "my-addon-deployment.yaml",
        "0640"),
    MustBinAsset(
        addons.MyAddonAssets,
        "my-addon/service.yaml",
        vmpath.GuestAddonsDir,
        "my-addon-service.yaml",
        "0640"),
}, false, "my-addon", "MyCompany", "github-handle", "https://docs.url",
   map[string]string{
       "MyImage": "mycompany/myimage:v1.0@sha256:...",
   },
   map[string]string{
       "MyImage": "docker.io",
   }, nil),
```

### 4. Add Callback Configuration

Add entry to `addons.Addons` slice in [pkg/addons/config.go:44-249]():

```go
{
    name:      "my-addon",
    set:       SetBool,
    callbacks: []setFn{EnableOrDisableAddon},
},
```

### 5. Optional: Add Validations

Create validation functions in [pkg/addons/validations.go]() if the addon has prerequisites:

```go
func isMyAddonCompatible(cc *config.ClusterConfig, _, _ string, _ *run.CommandOptions) error {
    // Check prerequisites
    if !someCondition {
        return errors.New("my-addon requires X")
    }
    return nil
}
```

Then reference in the callback configuration:
```go
{
    name:        "my-addon",
    set:         SetBool,
    validations: []setFn{isMyAddonCompatible},
    callbacks:   []setFn{EnableOrDisableAddon},
}
```

### Future Enhancement

A TODO comment ([pkg/minikube/assets/addons.go:115]()) suggests making addons dynamically loadable from YAML files rather than requiring code changes. This would enable addon installation without modifying the minikube source.

Sources: [site/content/en/docs/contrib/addons.en.md:8-129](), [pkg/minikube/assets/addons.go:116-797](), [pkg/addons/config.go:44-249]()

## Summary

The minikube Addon System provides a flexible and extensible way to enhance a minikube cluster with additional functionality. Through a simple command interface, users can enable or disable various components to customize their Kubernetes development environment.

The system's architecture allows for validation of prerequisites, customization of images and registries, and proper integration with the Kubernetes API, ensuring that addons work reliably across different environments and configurations.

---

# Page: Addon Registry and Definitions

# Addon Registry and Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/minikube/cmd/config/disable.go](cmd/minikube/cmd/config/disable.go)
- [cmd/minikube/cmd/config/enable.go](cmd/minikube/cmd/config/enable.go)
- [cmd/minikube/cmd/config/prompt.go](cmd/minikube/cmd/config/prompt.go)
- [deploy/addons/assets.go](deploy/addons/assets.go)
- [deploy/addons/volcano/volcano-development.yaml.tmpl](deploy/addons/volcano/volcano-development.yaml.tmpl)
- [pkg/addons/addons.go](pkg/addons/addons.go)
- [pkg/addons/addons_test.go](pkg/addons/addons_test.go)
- [pkg/addons/config.go](pkg/addons/config.go)
- [pkg/addons/helm.go](pkg/addons/helm.go)
- [pkg/addons/helm_test.go](pkg/addons/helm_test.go)
- [pkg/addons/validations.go](pkg/addons/validations.go)
- [pkg/addons/validations_test.go](pkg/addons/validations_test.go)
- [pkg/minikube/assets/addons.go](pkg/minikube/assets/addons.go)
- [pkg/minikube/config/extra_options.go](pkg/minikube/config/extra_options.go)
- [site/content/en/docs/contrib/addons.en.md](site/content/en/docs/contrib/addons.en.md)
- [site/content/en/docs/contrib/releasing/gvisor.md](site/content/en/docs/contrib/releasing/gvisor.md)
- [test/integration/testdata/vcjob.yaml](test/integration/testdata/vcjob.yaml)

</details>



This document explains how minikube's addons are registered and defined within the codebase. It covers the addon registry structure, addon definitions, embedded assets, and metadata configuration. For information about how addons are deployed and enabled at runtime, see [Addon Deployment Mechanisms](#5.2).

## Overview

Minikube maintains a registry of 40+ addons that extend cluster functionality. The addon system consists of two primary registry structures:

1. **Asset Registry** (`assets.Addons`) - Defines addon manifests, images, and embedded YAML files
2. **Configuration Registry** (`addons.Addons`) - Defines addon behavior, validations, and lifecycle callbacks

These registries work together to provide a complete addon management system.

## Registry Architecture

```mermaid
graph TB
    subgraph "Registry Definitions"
        AssetsAddons["assets.Addons<br/>map[string]*assets.Addon"]
        AddonsSlice["addons.Addons<br/>[]*addons.Addon"]
    end
    
    subgraph "Embedded Assets"
        EmbedFS["embed.FS variables<br/>deploy/addons/assets.go"]
        YAMLFiles["YAML manifests and templates<br/>deploy/addons/*/"]
    end
    
    subgraph "Addon Definition Components"
        BinAssets["[]*BinAsset<br/>file definitions"]
        Images["map[string]string<br/>container images"]
        Registries["map[string]string<br/>image registries"]
        HelmChart["*HelmChart<br/>Helm deployment info"]
        Metadata["Maintainer, Docs, etc."]
    end
    
    subgraph "Configuration Components"
        SetFn["set: setFn<br/>state update function"]
        Validations["validations: []setFn<br/>pre-enable checks"]
        Callbacks["callbacks: []setFn<br/>lifecycle actions"]
    end
    
    AssetsAddons --> BinAssets
    AssetsAddons --> Images
    AssetsAddons --> Registries
    AssetsAddons --> HelmChart
    AssetsAddons --> Metadata
    
    BinAssets --> EmbedFS
    EmbedFS --> YAMLFiles
    
    AddonsSlice --> SetFn
    AddonsSlice --> Validations
    AddonsSlice --> Callbacks
```

**Sources:** [pkg/minikube/assets/addons.go:46-60](), [pkg/addons/config.go:26-32](), [deploy/addons/assets.go:21-181]()

## Asset Registry Structure

The primary addon registry is `assets.Addons`, a map defined in [pkg/minikube/assets/addons.go:116-797](). Each addon is registered with a string key and contains all necessary deployment information.

### Addon Definition Structure

| Field | Type | Purpose |
|-------|------|---------|
| `Assets` | `[]*BinAsset` | List of files to deploy (manifests, configs) |
| `enabled` | `bool` | Default enablement status |
| `addonName` | `string` | Unique identifier for the addon |
| `Maintainer` | `string` | Organization maintaining the addon |
| `VerifiedMaintainer` | `string` | GitHub handle of verified maintainer |
| `Docs` | `string` | URL to addon documentation |
| `Images` | `map[string]string` | Container images with digests |
| `Registries` | `map[string]string` | Default registry for each image |
| `HelmChart` | `*HelmChart` | Helm deployment configuration (optional) |

**Sources:** [pkg/minikube/assets/addons.go:46-60](), [pkg/minikube/assets/addons.go:68-81]()

### Example Addon Definition

```mermaid
graph LR
    subgraph "dashboard Addon Definition"
        AddonKey["Key: 'dashboard'"]
        Assets["Assets: 10 BinAssets<br/>namespace, clusterrole, deployment, etc."]
        Enabled["enabled: false"]
        Maintainer["Maintainer: 'Kubernetes'"]
        Images["Images:<br/>Dashboard: kubernetesui/dashboard:v2.7.0<br/>MetricsScraper: kubernetesui/metrics-scraper:v1.0.8"]
        Registries["Registries:<br/>Dashboard: docker.io<br/>MetricsScraper: docker.io"]
        Docs["Docs: minikube.sigs.k8s.io/docs/handbook/dashboard/"]
    end
    
    AddonKey --> Assets
    AddonKey --> Enabled
    AddonKey --> Maintainer
    AddonKey --> Images
    AddonKey --> Registries
    AddonKey --> Docs
```

**Sources:** [pkg/minikube/assets/addons.go:155-173]()

### BinAsset Structure

Each addon's `Assets` field contains a list of `BinAsset` objects created using the `MustBinAsset` function. Each `BinAsset` specifies:

1. **Source embed.FS** - The embedded filesystem containing the file
2. **Source path** - Path within the embedded filesystem
3. **Target directory** - Destination directory in the cluster (typically `vmpath.GuestAddonsDir`)
4. **Target filename** - Destination filename
5. **Permissions** - File permissions (typically `"0640"`)

**Example from the registry addon:**

```
MustBinAsset(addons.RegistryAssets,
    "registry/registry-rc.yaml.tmpl",
    vmpath.GuestAddonsDir,
    "registry-rc.yaml",
    "0640")
```

**Sources:** [pkg/minikube/assets/addons.go:367-389]()

## Embedded Asset System

Addon manifest files are embedded directly into the minikube binary using Go's `embed` package. This eliminates the need for external asset files during runtime.

### Asset Embedding Architecture

```mermaid
graph TB
    subgraph "Source Files"
        YAMLDir["deploy/addons/dashboard/*.yaml<br/>deploy/addons/dashboard/*.tmpl"]
        IngressDir["deploy/addons/ingress/*.tmpl"]
        MetricsDir["deploy/addons/metrics-server/*.yaml<br/>deploy/addons/metrics-server/*.tmpl"]
    end
    
    subgraph "Embedded FS Declarations"
        DashboardFS["//go:embed dashboard/*.yaml dashboard/*.tmpl<br/>DashboardAssets embed.FS"]
        IngressFS["//go:embed ingress/*.tmpl<br/>IngressAssets embed.FS"]
        MetricsFS["//go:embed metrics-server/*.tmpl metrics-server/*.yaml<br/>MetricsServerAssets embed.FS"]
    end
    
    subgraph "Addon Registry References"
        DashboardAddon["assets.Addons['dashboard']<br/>uses DashboardAssets"]
        IngressAddon["assets.Addons['ingress']<br/>uses IngressAssets"]
        MetricsAddon["assets.Addons['metrics-server']<br/>uses MetricsServerAssets"]
    end
    
    YAMLDir --> DashboardFS
    IngressDir --> IngressFS
    MetricsDir --> MetricsFS
    
    DashboardFS --> DashboardAddon
    IngressFS --> IngressAddon
    MetricsFS --> MetricsAddon
```

**Sources:** [deploy/addons/assets.go:26-76]()

### Complete Embedded FS Listing

The following table shows all embedded filesystems defined in `deploy/addons/assets.go`:

| Variable Name | Addon(s) | File Pattern |
|---------------|----------|--------------|
| `AutoPauseAssets` | auto-pause | `auto-pause/*.tmpl`, `auto-pause/*.yaml`, `auto-pause/unpause.lua` |
| `DashboardAssets` | dashboard | `dashboard/*.yaml`, `dashboard/*.tmpl` |
| `DefaultStorageClassAssets` | default-storageclass | `storageclass/storageclass.yaml` |
| `StorageProvisionerAssets` | storage-provisioner | `storage-provisioner/storage-provisioner.yaml.tmpl` |
| `IngressAssets` | ingress | `ingress/*.tmpl` |
| `MetricsServerAssets` | metrics-server | `metrics-server/*.tmpl`, `metrics-server/*.yaml` |
| `RegistryAssets` | registry | `registry/*.tmpl`, `registry/*.yaml` |
| `CsiHostpathDriverAssets` | csi-hostpath-driver | `csi-hostpath-driver/deploy/*.tmpl`, `csi-hostpath-driver/rbac/*.yaml` |
| `HeadlampAssets` | headlamp | `headlamp/*.yaml`, `headlamp/*.tmpl` |

**Sources:** [deploy/addons/assets.go:21-181]()

## Image and Registry Configuration

Each addon specifies its container images with digests and default registries. This ensures reproducible deployments and allows for custom registry configuration.

### Image Specification Format

Images are specified in the format: `<name>:<tag>@sha256:<digest>`

**Example from the ingress addon:**

```go
map[string]string{
    "IngressController": "ingress-nginx/controller:v1.14.1@sha256:f95a79b85fb93ac3de752c71a5c27d5ceae10a18b61904dec224c1c6a4581e47",
    "KubeWebhookCertgenCreate": "ingress-nginx/kube-webhook-certgen:v1.6.5@sha256:03a00eb0e255e8a25fa49926c24cde0f7e12e8d072c445cdf5136ec78b546285",
}
```

**Sources:** [pkg/minikube/assets/addons.go:260-271]()

### Registry Mapping

The `Registries` field maps each image key to its default registry:

```go
map[string]string{
    "IngressController": "registry.k8s.io",
    "KubeWebhookCertgenCreate": "registry.k8s.io",
}
```

This allows users to override registries using the `--image-repository` flag or per-addon configuration.

**Sources:** [pkg/minikube/assets/addons.go:267-271]()

## Configuration Registry Structure

The `addons.Addons` slice in [pkg/addons/config.go:43-249]() defines addon behavior and lifecycle management. This is separate from the asset definitions and focuses on operational concerns.

### Configuration Addon Structure

```mermaid
graph LR
    subgraph "addons.Addon Structure"
        Name["name: string<br/>addon identifier"]
        SetFunc["set: func<br/>typically SetBool"]
        Validations["validations: []setFn<br/>pre-enable checks"]
        Callbacks["callbacks: []setFn<br/>lifecycle actions"]
    end
    
    Name --> SetFunc
    Name --> Validations
    Name --> Callbacks
```

**Sources:** [pkg/addons/config.go:26-32]()

### Common Callback Functions

| Function | Purpose | Usage |
|----------|---------|-------|
| `SetBool` | Updates addon enabled state in config | Used by all addons |
| `EnableOrDisableAddon` | Deploys or removes addon manifests | Most addons |
| `verifyAddonStatus` | Waits for pods to become ready | Critical addons (ingress, metrics-server) |
| `enableOrDisableStorageClasses` | Manages storage class setup | Storage addons |
| `enableOrDisableAutoPause` | Manages auto-pause service | auto-pause addon |

**Sources:** [pkg/addons/config.go:43-249](), [pkg/addons/addons.go:224-235]()

### Validation Functions

Validations run before enabling an addon to ensure prerequisites are met:

| Function | Purpose | Addon(s) |
|----------|---------|----------|
| `isRuntimeContainerd` | Checks containerd is the runtime | gvisor |
| `isVolumesnapshotsEnabled` | Warns if volumesnapshots is disabled | csi-hostpath-driver |
| `isKVMDriverForNVIDIA` | Validates KVM driver for GPU support | nvidia-driver-installer, nvidia-gpu-device-plugin |

**Sources:** [pkg/addons/validations.go:52-87]()

### Example Configuration Entries

**Simple addon with only enablement:**
```go
{
    name:      "dashboard",
    set:       SetBool,
    callbacks: []setFn{EnableOrDisableAddon},
}
```

**Addon with validation:**
```go
{
    name:        "gvisor",
    set:         SetBool,
    validations: []setFn{isRuntimeContainerd},
    callbacks:   []setFn{EnableOrDisableAddon, verifyAddonStatus},
}
```

**Sources:** [pkg/addons/config.go:51-77]()

## Helm-Based Addons

Some addons are deployed using Helm charts rather than raw manifests. These addons include a `HelmChart` field in their definition.

### HelmChart Structure

| Field | Type | Purpose |
|-------|------|---------|
| `Name` | `string` | Helm release name |
| `Repo` | `string` | Chart repository or path |
| `Namespace` | `string` | Target namespace |
| `Values` | `[]string` | `--set` style values |
| `ValueFiles` | `[]string` | Paths to values files |

**Sources:** [pkg/minikube/assets/addons.go:37-44]()

### Helm Deployment Process

```mermaid
graph TB
    AddonEnable["Addon Enable Triggered"]
    CheckHelm{"HelmChart != nil?"}
    InstallHelm["Install helm binary<br/>helmInstallBinary()"]
    BuildCommand["Build helm command<br/>helmUninstallOrInstall()"]
    ExecuteHelm["Execute helm upgrade --install<br/>or helm uninstall"]
    
    AddonEnable --> CheckHelm
    CheckHelm -->|Yes| InstallHelm
    CheckHelm -->|No| KubectlPath["Use kubectl apply path"]
    InstallHelm --> BuildCommand
    BuildCommand --> ExecuteHelm
```

**Sources:** [pkg/addons/addons.go:453-464](), [pkg/addons/helm.go:32-99]()

## Addon Categorization

Addons are organized into functional categories for user navigation:

| Category | Addons | Purpose |
|----------|--------|---------|
| **Storage** | storage-provisioner, storage-provisioner-rancher, csi-hostpath-driver, volumesnapshots | Persistent volume support |
| **Networking** | ingress, ingress-dns, kong, metallb | Ingress and load balancing |
| **Observability** | dashboard, headlamp, yakd, metrics-server, logviewer, inspektor-gadget | Monitoring and visualization |
| **GPU/ML** | nvidia-driver-installer, nvidia-gpu-device-plugin, nvidia-device-plugin, amd-gpu-device-plugin, gvisor | GPU and ML workload support |
| **Development** | registry, registry-creds, registry-aliases, cloud-spanner | Development tools |
| **Security** | gcp-auth, pod-security-policy, istio-provisioner, istio | Authentication and policy |

**Sources:** [pkg/minikube/assets/addons.go:116-797]()

## Maintainer Information

Each addon specifies maintainer information to help users understand who controls the addon's images and implementation.

### Official Maintainers

Addons maintained by official sources:
- **Kubernetes** - Core K8s components (dashboard, metrics-server, default-storageclass)
- **Google** - Google-developed tools (freshpod, gcp-auth, cloud-spanner)
- **minikube** - Minikube-specific tools (storage-provisioner, gvisor, ingress-dns, registry, auto-pause)

### Third-Party Maintainers

Third-party addons include:
- **3rd party (Istio)** - Istio service mesh
- **3rd party (Kong HQ)** - Kong ingress controller
- **3rd party (NVIDIA)** - NVIDIA GPU device plugins
- **3rd party (MetalLB)** - MetalLB load balancer
- **3rd party (inspektor-gadget.io)** - Inspektor Gadget observability

**Sources:** [pkg/minikube/assets/addons.go:150-797](), [cmd/minikube/cmd/config/enable.go:99-104]()

## Addon Lookup and Validation

The system provides helper functions to validate and retrieve addon information.

### Validation Flow

```mermaid
graph TD
    Input["Addon Name String"]
    ValidateAssets["Check assets.Addons map"]
    ValidateConfig["Check addons.Addons slice<br/>isAddonValid()"]
    ValidAsset{"Exists in<br/>assets.Addons?"}
    ValidConfig{"Exists in<br/>addons.Addons?"}
    
    Input --> ValidateAssets
    Input --> ValidateConfig
    
    ValidateAssets --> ValidAsset
    ValidateConfig --> ValidConfig
    
    ValidAsset -->|Yes| AssetOps["Can access images, manifests"]
    ValidAsset -->|No| NotFound["Addon not found"]
    
    ValidConfig -->|Yes| ConfigOps["Can enable/disable"]
    ValidConfig -->|No| NotFound
```

**Sources:** [pkg/addons/validations.go:89-98](), [pkg/minikube/assets/addons.go:84-112]()

### Pod Label Registry

For addons that require verification of running pods, the system maintains a `addonPodLabels` map:

```go
var addonPodLabels = map[string]string{
    "ingress":             "app.kubernetes.io/name=ingress-nginx",
    "registry":            "kubernetes.io/minikube-addons=registry",
    "gvisor":              "kubernetes.io/minikube-addons=gvisor",
    "gcp-auth":            "kubernetes.io/minikube-addons=gcp-auth",
    "csi-hostpath-driver": "kubernetes.io/minikube-addons=csi-hostpath-driver",
}
```

This enables `verifyAddonStatus` to wait for specific pods to become ready.

**Sources:** [pkg/addons/config.go:35-41](), [pkg/addons/addons.go:486-517]()

## Template Data Generation

Many addon manifests are Go templates that require runtime data injection. The system generates template data from cluster configuration.

### Template Data Structure

```mermaid
graph TB
    ClusterConfig["config.ClusterConfig"]
    NetworkInfo["assets.NetworkInfo<br/>ControlPlaneNodeIP<br/>ControlPlaneNodePort"]
    Images["map[string]string<br/>resolved image references"]
    Registries["map[string]string<br/>resolved registry references"]
    Enable["bool: enable/disable"]
    
    ClusterConfig --> TemplateData["GenerateTemplateData()"]
    NetworkInfo --> TemplateData
    Images --> TemplateData
    Registries --> TemplateData
    Enable --> TemplateData
    
    TemplateData --> Manifests["*.yaml.tmpl files"]
```

**Sources:** [pkg/minikube/assets/addons.go:62-66](), [pkg/addons/addons.go:302-311]()

## Creating New Addons

To add a new addon to minikube:

1. **Create manifest directory**: `mkdir deploy/addons/<addon-name>`
2. **Add embed.FS declaration** in `deploy/addons/assets.go`
3. **Register in assets.Addons** in `pkg/minikube/assets/addons.go`
4. **Register in addons.Addons** in `pkg/addons/config.go`
5. **Specify images with digests** and default registries
6. **Add maintainer information** and documentation URL

**Sources:** [site/content/en/docs/contrib/addons.en.md:8-128]()

---

# Page: Addon Deployment Mechanisms

# Addon Deployment Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/minikube/cmd/config/disable.go](cmd/minikube/cmd/config/disable.go)
- [cmd/minikube/cmd/config/enable.go](cmd/minikube/cmd/config/enable.go)
- [cmd/minikube/cmd/config/prompt.go](cmd/minikube/cmd/config/prompt.go)
- [deploy/addons/assets.go](deploy/addons/assets.go)
- [deploy/addons/volcano/volcano-development.yaml.tmpl](deploy/addons/volcano/volcano-development.yaml.tmpl)
- [pkg/addons/addons.go](pkg/addons/addons.go)
- [pkg/addons/addons_test.go](pkg/addons/addons_test.go)
- [pkg/addons/config.go](pkg/addons/config.go)
- [pkg/addons/helm.go](pkg/addons/helm.go)
- [pkg/addons/helm_test.go](pkg/addons/helm_test.go)
- [pkg/addons/validations.go](pkg/addons/validations.go)
- [pkg/addons/validations_test.go](pkg/addons/validations_test.go)
- [pkg/minikube/assets/addons.go](pkg/minikube/assets/addons.go)
- [pkg/minikube/config/extra_options.go](pkg/minikube/config/extra_options.go)
- [site/content/en/docs/contrib/addons.en.md](site/content/en/docs/contrib/addons.en.md)
- [site/content/en/docs/contrib/releasing/gvisor.md](site/content/en/docs/contrib/releasing/gvisor.md)
- [test/integration/testdata/vcjob.yaml](test/integration/testdata/vcjob.yaml)

</details>



## Purpose and Scope

This document details how minikube addons are deployed into the cluster once they have been enabled. It covers the enablement flow, validation and callback systems, and the two primary deployment mechanisms: kubectl-based manifest deployment and Helm-based chart deployment. For information about how addons are defined and registered, see [Addon Registry and Definitions](#5.1).

## Deployment Overview

Addons are deployed through a multi-stage pipeline that validates prerequisites, processes templates, copies files into the cluster, and executes deployment commands. The system supports two deployment methods:

| Deployment Method | Use Case | Command Used | Configuration |
|------------------|----------|--------------|---------------|
| **Kubectl Apply** | Simple manifest-based addons | `kubectl apply -f` | List of YAML assets in `Assets` field |
| **Helm Install** | Complex chart-based addons | `helm upgrade --install` | `HelmChart` struct with repo and values |

The deployment pipeline ensures addons are properly validated, configured with cluster-specific data, and installed with appropriate error handling and retry logic.

Sources: [pkg/addons/addons.go:418-484](), [pkg/minikube/assets/addons.go:37-60]()

## Enablement Flow

```mermaid
graph TD
    User["User Command<br/>minikube addons enable NAME"]
    Entry["Entry Point<br/>addonsEnableCmd.Run"]
    SetAndSave["SetAndSave<br/>pkg/addons/addons.go:185"]
    RunCallbacks["RunCallbacks<br/>pkg/addons/addons.go:69"]
    Validations["invoke validations<br/>pkg/addons/addons.go:207"]
    Callbacks["invoke callbacks<br/>pkg/addons/addons.go:207"]
    EnableOrDisable["EnableOrDisableAddon<br/>pkg/addons/addons.go:238"]
    Set["Set addon in config<br/>pkg/addons/addons.go:176"]
    WriteConfig["config.Write<br/>Save to disk"]
    
    User --> Entry
    Entry --> SetAndSave
    SetAndSave --> RunCallbacks
    RunCallbacks --> Validations
    Validations --> Callbacks
    Callbacks --> EnableOrDisable
    RunCallbacks --> Set
    Set --> WriteConfig
    
    style EnableOrDisable fill:#f9f9f9
    style Validations fill:#f9f9f9
    style Callbacks fill:#f9f9f9
```

**Addon Enablement Pipeline**

The enablement process follows this sequence:

1. **Command Entry**: User runs `minikube addons enable <addon-name>` which is handled by `addonsEnableCmd` in [cmd/minikube/cmd/config/enable.go:36-97]()

2. **Validation Phase**: The `invoke` function executes all validation functions defined in the addon's `validations` slice. These check prerequisites like runtime requirements or driver compatibility [pkg/addons/addons.go:207-222]()

3. **Callback Execution**: Callbacks perform the actual deployment work. The primary callback `EnableOrDisableAddon` handles the deployment mechanics [pkg/addons/addons.go:238-312]()

4. **Configuration Persistence**: After successful deployment, the addon state is saved to the cluster configuration [pkg/addons/addons.go:176-182]()

Sources: [cmd/minikube/cmd/config/enable.go:41-96](), [pkg/addons/addons.go:185-204](), [pkg/addons/addons.go:69-97]()

## Validation and Callback System

Addons define validation and callback functions that execute during enablement:

```mermaid
graph LR
    subgraph "Addon Definition"
        AddonStruct["Addon struct<br/>pkg/addons/config.go:27"]
        Validations["validations: []setFn"]
        Callbacks["callbacks: []setFn"]
    end
    
    subgraph "Common Validations"
        RuntimeCheck["isRuntimeContainerd<br/>Checks container runtime"]
        DriverCheck["isKVMDriverForNVIDIA<br/>Checks driver type"]
        AddonCheck["isVolumesnapshotsEnabled<br/>Checks dependencies"]
    end
    
    subgraph "Common Callbacks"
        MainCallback["EnableOrDisableAddon<br/>Main deployment"]
        VerifyCallback["verifyAddonStatus<br/>Wait for pods"]
        CustomCallback["Custom callbacks<br/>Addon-specific logic"]
    end
    
    AddonStruct --> Validations
    AddonStruct --> Callbacks
    
    Validations --> RuntimeCheck
    Validations --> DriverCheck
    Validations --> AddonCheck
    
    Callbacks --> MainCallback
    Callbacks --> VerifyCallback
    Callbacks --> CustomCallback
```

**Addon Validation and Callback Architecture**

Each addon in the `Addons` slice defines optional validation and callback functions:

- **Validations** (`[]setFn`): Functions that must pass before deployment begins. Examples include:
  - `isRuntimeContainerd`: Ensures containerd runtime for gvisor addon [pkg/addons/validations.go:52-62]()
  - `isKVMDriverForNVIDIA`: Validates KVM driver for NVIDIA GPU addons [pkg/addons/validations.go:80-87]()
  - `isVolumesnapshotsEnabled`: Warns if dependencies are missing [pkg/addons/validations.go:66-78]()

- **Callbacks** (`[]setFn`): Functions that execute during deployment. Most addons include:
  - `EnableOrDisableAddon`: The primary deployment callback [pkg/addons/config.go:48]()
  - `verifyAddonStatus`: Waits for addon pods to become ready [pkg/addons/addons.go:486-517]()

The signature for both validation and callback functions is:
```go
type setFn func(*config.ClusterConfig, string, string, *run.CommandOptions) error
```

Sources: [pkg/addons/config.go:24-32](), [pkg/addons/validations.go:52-99](), [pkg/addons/addons.go:207-222]()

## Kubectl-Based Deployment

The majority of addons use kubectl to deploy Kubernetes manifests. This process involves template evaluation, file copying, and kubectl command execution.

### Template Data Generation

Before deployment, the system generates template data containing cluster-specific information:

```mermaid
graph TD
    subgraph "Template Data Sources"
        ClusterConfig["ClusterConfig<br/>K8s version, arch, nodes"]
        NetworkInfo["NetworkInfo<br/>Control plane IP/port"]
        Images["Images map<br/>Selected container images"]
        Registries["Registries map<br/>Custom registries"]
    end
    
    Generator["GenerateTemplateData<br/>pkg/minikube/assets/addons.go:1022"]
    
    subgraph "Template Variables"
        ImageRepository["ImageRepository"]
        Arch["Arch (amd64/arm64)"]
        ExtraOptions["ExtraOptions"]
        CustomImages["Images.<key>"]
        CustomRegistries["Registries.<key>"]
    end
    
    ClusterConfig --> Generator
    NetworkInfo --> Generator
    Images --> Generator
    Registries --> Generator
    
    Generator --> ImageRepository
    Generator --> Arch
    Generator --> ExtraOptions
    Generator --> CustomImages
    Generator --> CustomRegistries
```

**Template Data Generation Process**

The `GenerateTemplateData` function creates a map of variables used in addon templates [pkg/minikube/assets/addons.go:1022-1076](). Key template variables include:

| Variable | Source | Purpose |
|----------|--------|---------|
| `ImageRepository` | ClusterConfig | Base registry for K8s images |
| `Arch` | runtime.GOARCH | Target architecture (amd64/arm64) |
| `Images.<key>` | Image selection | Specific container images per addon |
| `Registries.<key>` | Registry mapping | Custom registries per image |
| `ControlPlaneNodeIP` | NetworkInfo | Control plane endpoint |
| `ExtraOptions` | ClusterConfig | Extra configuration options |

Sources: [pkg/minikube/assets/addons.go:1022-1076](), [pkg/minikube/assets/addons.go:62-66]()

### File Processing and Deployment

```mermaid
graph TD
    Assets["Addon Assets<br/>List of BinAsset"]
    
    subgraph "Asset Processing"
        CheckTemplate{"Is Template?<br/>*.tmpl file"}
        Evaluate["Evaluate template<br/>addon.Evaluate(data)"]
        CopyFile["Direct file copy"]
    end
    
    Runner["CommandRunner<br/>SSH or Docker exec"]
    Copy["runner.Copy(file)<br/>Transfer to guest"]
    
    subgraph "Deployment Decision"
        HasHelm{"HelmChart != nil"}
        HelmDeploy["Helm deployment"]
        KubectlDeploy["Kubectl deployment"]
    end
    
    Retry["retry.Expo<br/>With backoff"]
    
    Assets --> CheckTemplate
    CheckTemplate -->|Yes| Evaluate
    CheckTemplate -->|No| CopyFile
    Evaluate --> Copy
    CopyFile --> Copy
    
    Copy --> Runner
    
    Runner --> HasHelm
    HasHelm -->|Yes| HelmDeploy
    HasHelm -->|No| KubectlDeploy
    
    KubectlDeploy --> Retry
```

**Kubectl Deployment Pipeline**

The `enableOrDisableAddonInternal` function orchestrates the deployment [pkg/addons/addons.go:418-484]():

1. **Asset Processing**: For each asset in `addon.Assets`:
   - If the asset has `.tmpl` extension, evaluate it with template data [pkg/addons/addons.go:424-428]()
   - Copy the processed file to the target directory in the cluster [pkg/addons/addons.go:436-439]()
   - Collect all `.yaml` files for deployment [pkg/addons/addons.go:448-450]()

2. **Command Construction**: The `kubectlCommand` function builds the kubectl command:
   ```go
   // For enable (apply)
   kubectl apply -f <file1> -f <file2> ... [--force]
   
   // For disable (delete)
   kubectl delete -f <file1> -f <file2> ... [--force]
   ```
   Sources: [pkg/addons/kubectl.go:31-60]()

3. **Retry Logic**: Deployment uses exponential backoff retry to handle transient failures like apiserver restarts [pkg/addons/addons.go:470-483]()

Sources: [pkg/addons/addons.go:418-484](), [pkg/addons/kubectl.go:31-60]()

### Kubectl Command Details

The kubectl deployment command is constructed with specific options:

| Scenario | Command | Force Flag | Notes |
|----------|---------|------------|-------|
| Initial apply | `kubectl apply -f <files>` | false | First attempt without force |
| Retry apply | `kubectl apply -f <files> --force` | true | Force on retry after failure |
| Disable | `kubectl delete -f <files>` | varies | Uses force on retries |

The system applies a 20-second timeout per attempt and retries with exponential backoff from 250ms up to 2 minutes total [pkg/addons/addons.go:471-483]().

Sources: [pkg/addons/kubectl.go:31-60](), [pkg/addons/addons.go:470-483]()

## Helm-Based Deployment

Some addons use Helm charts for deployment, which provides more sophisticated installation and upgrade capabilities.

### Helm Chart Configuration

Addons that use Helm define a `HelmChart` struct in their definition:

```go
type HelmChart struct {
    Name       string   // Release name
    Repo       string   // Chart repository/path
    Namespace  string   // Target namespace
    Values     []string // --set key=value pairs
    ValueFiles []string // --values file paths
}
```

Sources: [pkg/minikube/assets/addons.go:37-44]()

### Helm Deployment Flow

```mermaid
graph TD
    Start["HelmChart != nil"]
    
    CheckBinary{"Helm binary<br/>exists?"}
    Download["helmInstallBinary<br/>Install helm CLI"]
    
    subgraph "Helm Installation"
        DownloadScript["Download get-helm-3 script"]
        Execute["Execute install script"]
        MoveBinary["Move to /usr/bin/helm"]
    end
    
    BuildCmd["helmUninstallOrInstall<br/>Build helm command"]
    
    subgraph "Enable Command"
        UpgradeCmd["helm upgrade --install<br/>RELEASE REPO"]
        Namespace["--namespace NS"]
        SetValues["--set key=value"]
        ValueFiles["--values file"]
    end
    
    subgraph "Disable Command"
        UninstallCmd["helm uninstall RELEASE<br/>--namespace NS"]
    end
    
    RunCmd["runner.RunCmd<br/>Execute in cluster"]
    
    Start --> CheckBinary
    CheckBinary -->|No| Download
    Download --> DownloadScript
    DownloadScript --> Execute
    Execute --> MoveBinary
    
    CheckBinary -->|Yes| BuildCmd
    MoveBinary --> BuildCmd
    
    BuildCmd --> UpgradeCmd
    BuildCmd --> UninstallCmd
    
    UpgradeCmd --> Namespace
    Namespace --> SetValues
    SetValues --> ValueFiles
    
    ValueFiles --> RunCmd
    UninstallCmd --> RunCmd
```

**Helm-Based Addon Deployment**

The Helm deployment process [pkg/addons/addons.go:453-464]():

1. **Helm Binary Installation**: If helm is not present, download and install it [pkg/addons/helm.go:76-99]():
   - Download `get-helm-3` script from official Helm repository
   - Execute the script to install helm to `/usr/local/bin`
   - Move binary to `/usr/bin/helm` (in PATH for both ISO and kicbase)

2. **Command Construction**: Build the appropriate helm command:
   - **Enable**: `helm upgrade --install <name> <repo> --create-namespace --namespace <ns> --set <values> --values <files>` [pkg/addons/helm.go:32-54]()
   - **Disable**: `helm uninstall <name> --namespace <ns>` [pkg/addons/helm.go:57-66]()

3. **Execution**: Run the command with a 2-minute timeout [pkg/addons/addons.go:459-464]()

Sources: [pkg/addons/helm.go:32-99](), [pkg/addons/addons.go:453-464]()

### Helm Command Examples

The helm commands use `KUBECONFIG` environment variable to target the correct cluster:

```bash
# Enable addon with helm
sudo KUBECONFIG=/var/lib/minikube/kubeconfig \
  helm upgrade --install addon-name repo/chart \
  --create-namespace \
  --namespace addon-namespace \
  --set key1=value1 \
  --set key2=value2 \
  --values /path/to/values.yaml

# Disable addon with helm
sudo KUBECONFIG=/var/lib/minikube/kubeconfig \
  helm uninstall addon-name \
  --namespace addon-namespace
```

Sources: [pkg/addons/helm.go:32-74](), [pkg/addons/helm_test.go:27-79]()

## File Transfer and Permissions

All addon files (manifests, templates, configs) must be copied into the cluster before deployment.

### Asset Types and Transfer

```mermaid
graph LR
    subgraph "Asset Definition"
        BinAsset["BinAsset<br/>pkg/minikube/assets"]
        SourcePath["Source path<br/>In embed.FS"]
        TargetDir["Target directory<br/>e.g., /etc/kubernetes/addons"]
        TargetName["Target filename"]
        Permissions["File permissions<br/>e.g., 0640"]
    end
    
    subgraph "File Transfer"
        Runner["command.Runner"]
        Copy["runner.Copy(file)"]
        Remote["File in cluster<br/>VM or container"]
    end
    
    subgraph "Common Directories"
        GuestAddonsDir["/etc/kubernetes/addons"]
        GuestPersistentDir["/var/lib/minikube"]
        SystemdDir["/etc/systemd/system"]
    end
    
    BinAsset --> Runner
    Runner --> Copy
    Copy --> Remote
    
    Remote --> GuestAddonsDir
    Remote --> GuestPersistentDir
    Remote --> SystemdDir
```

**File Transfer Architecture**

Assets are defined using `MustBinAsset` helper which creates a `BinAsset` [pkg/minikube/assets/addons.go:155-173](). Each asset specifies:

| Field | Purpose | Example |
|-------|---------|---------|
| Source | Path in embedded filesystem | `dashboard/dashboard-dp.yaml.tmpl` |
| TargetDir | Destination directory in cluster | `/etc/kubernetes/addons` |
| TargetName | Destination filename | `dashboard-dp.yaml` |
| Permissions | File mode | `0640` (read-write owner, read group) |

Common target directories defined in `pkg/minikube/vmpath`:
- `GuestAddonsDir = "/etc/kubernetes/addons"` - Standard addon manifests
- `GuestPersistentDir = "/var/lib/minikube"` - Persistent configuration
- `/etc/systemd/system/` - Systemd service files

Sources: [pkg/minikube/assets/addons.go:155-173](), [pkg/addons/addons.go:422-447]()

## Image and Registry Management

Addons specify container images and registries which can be customized by users or automatically selected.

### Image Selection Process

```mermaid
graph TD
    AddonDef["Addon Definition<br/>Images map<br/>Registries map"]
    
    UserOverride["User Overrides<br/>--images flag<br/>--registries flag"]
    
    SelectAndPersist["SelectAndPersistImages<br/>pkg/minikube/assets/addons.go"]
    
    subgraph "Image Resolution"
        DefaultImages["Default images<br/>From addon definition"]
        CustomImages["Custom images<br/>User provided"]
        MergeImages["Merge and validate"]
    end
    
    subgraph "Registry Resolution"
        DefaultRegs["Default registries"]
        CustomRegs["Custom registries"]
        AliyunCheck["Aliyun mirror?<br/>Fix registries"]
        MergeRegs["Merge registries"]
    end
    
    Persist["Persist to<br/>ClusterConfig"]
    TemplateData["Use in<br/>template generation"]
    
    AddonDef --> SelectAndPersist
    UserOverride --> SelectAndPersist
    
    SelectAndPersist --> DefaultImages
    SelectAndPersist --> CustomImages
    DefaultImages --> MergeImages
    CustomImages --> MergeImages
    
    SelectAndPersist --> DefaultRegs
    SelectAndPersist --> CustomRegs
    DefaultRegs --> AliyunCheck
    AliyunCheck --> MergeRegs
    CustomRegs --> MergeRegs
    
    MergeImages --> Persist
    MergeRegs --> Persist
    Persist --> TemplateData
```

**Image and Registry Selection**

The `SelectAndPersistImages` function handles image selection [pkg/minikube/assets/addons.go:844-891]():

1. **Default Images**: Each addon defines default images in its `Images` map [pkg/minikube/assets/addons.go:54]()
   ```go
   Images: map[string]string{
       "Dashboard": "kubernetesui/dashboard:v2.7.0@sha256:...",
       "MetricsScraper": "kubernetesui/metrics-scraper:v1.0.8@sha256:...",
   }
   ```

2. **User Overrides**: Users can override images via `--images` flag:
   ```bash
   minikube addons enable dashboard \
     --images="Dashboard=custom/dashboard:latest"
   ```

3. **Registry Mapping**: Each image has an associated registry in the `Registries` map [pkg/minikube/assets/addons.go:57]()

4. **Aliyun Mirror Support**: When using Aliyun mirror, registries are automatically adjusted [pkg/addons/addons.go:278-280]()

5. **Persistence**: Selected images are saved to cluster config for future starts [pkg/minikube/assets/addons.go:884-891]()

Sources: [pkg/minikube/assets/addons.go:844-891](), [pkg/addons/addons.go:273-280]()

## Addon-Specific Behavior

Some addons require special handling during deployment beyond standard kubectl or Helm operations.

### Storage Class Management

Storage-related addons have special callbacks to manage Kubernetes StorageClass resources:

- `enableOrDisableStorageClasses`: Handles enabling/disabling storage provisioner addons while ensuring only one is active [pkg/addons/storageclass.go]()
- When enabling one storage addon, others are automatically disabled to prevent conflicts

### Auto-Pause Integration

The `auto-pause` addon requires systemd service management:

- When disabling, the service is stopped using `sysinit.New(runner).DisableNow("auto-pause")` [pkg/addons/addons.go:350-353]()
- Service files are copied to `/etc/systemd/system/` [pkg/minikube/assets/addons.go:144-147]()

### GCP Auth Credential Mounting

The `gcp-auth` addon checks for mounted credentials before deployment:

- Verifies credentials exist at `credentialsPath` [pkg/addons/addons.go:358-362]()
- Skips pod creation if credentials are not mounted
- Supports refreshing pods when `--refresh` flag is used

Sources: [pkg/addons/addons.go:314-369](), [pkg/addons/storageclass.go]()

## Verification and Health Checks

After deployment, some addons wait for their pods to become ready.

### Pod Label Verification

Addons can define pod labels for health checking:

```go
var addonPodLabels = map[string]string{
    "ingress":             "app.kubernetes.io/name=ingress-nginx",
    "registry":            "kubernetes.io/minikube-addons=registry",
    "gvisor":              "kubernetes.io/minikube-addons=gvisor",
    "gcp-auth":            "kubernetes.io/minikube-addons=gcp-auth",
    "csi-hostpath-driver": "kubernetes.io/minikube-addons=csi-hostpath-driver",
}
```

The `verifyAddonStatus` callback waits up to 6 minutes for pods matching the label to become ready [pkg/addons/addons.go:486-517]():

```mermaid
graph LR
    Enable["Addon enabled"]
    Check{"Pod label<br/>defined?"}
    GetClient["Get Kubernetes client"]
    WaitPods["kapi.WaitForPods<br/>6 minute timeout"]
    Success["Verification complete"]
    Skip["Skip verification"]
    
    Enable --> Check
    Check -->|Yes| GetClient
    GetClient --> WaitPods
    WaitPods --> Success
    Check -->|No| Skip
```

**Pod Verification Flow**

Sources: [pkg/addons/config.go:34-41](), [pkg/addons/addons.go:486-517]()

## Error Handling and Retry

The deployment system includes robust error handling to deal with transient failures.

### Retry Strategy

Kubectl deployments use exponential backoff retry:

| Attempt | Wait Time | Force Flag | Cumulative Time |
|---------|-----------|------------|-----------------|
| 1 | 0ms | false | 0s |
| 2 | 250ms | true | 0.25s |
| 3 | 500ms | true | 0.75s |
| 4 | 1s | true | 1.75s |
| N | ... | true | Up to 2 minutes |

The retry logic in `enableOrDisableAddonInternal` [pkg/addons/addons.go:470-483]():
- Initial attempt without `--force`
- On failure, subsequent attempts use `--force` flag
- Each attempt has 20-second timeout
- Total retry window is 2 minutes

### Common Failure Scenarios

| Scenario | Cause | Mitigation |
|----------|-------|-----------|
| APIServer restart | Cluster components restarting | Retry with exponential backoff |
| Resource conflicts | Previous version still present | Use `--force` on retry |
| Image pull timeout | Slow network or large image | 6-minute timeout for pod verification |
| Webhook unavailable | Admission controller not ready | Multiple retry attempts |

Sources: [pkg/addons/addons.go:470-483](), [pkg/addons/addons.go:509-513]()

## Complete Deployment Example

Here's a complete trace of enabling the dashboard addon:

```mermaid
sequenceDiagram
    participant User
    participant CLI as addonsEnableCmd
    participant Addon as addons.SetAndSave
    participant Runner as CommandRunner
    participant Cluster as Kubernetes Cluster
    
    User->>CLI: minikube addons enable dashboard
    CLI->>Addon: SetAndSave("dashboard", "true")
    Addon->>Addon: Load ClusterConfig
    Addon->>Addon: RunCallbacks (validations)
    Addon->>Addon: RunCallbacks (EnableOrDisableAddon)
    Addon->>Addon: SelectAndPersistImages
    Addon->>Addon: GenerateTemplateData
    
    loop For each asset
        Addon->>Addon: Evaluate template if .tmpl
        Addon->>Runner: Copy file to guest
        Runner-->>Cluster: Transfer file
    end
    
    Addon->>Runner: kubectl apply -f /etc/kubernetes/addons/dashboard-*.yaml
    Runner-->>Cluster: Apply manifests
    Cluster-->>Runner: Success
    
    Addon->>Addon: verifyAddonStatus
    Addon->>Cluster: Wait for pods (label: app=kubernetes-dashboard)
    Cluster-->>Addon: Pods ready
    
    Addon->>Addon: Set("dashboard", "true")
    Addon->>Addon: config.Write (persist)
    Addon-->>CLI: Success
    CLI-->>User: The 'dashboard' addon is enabled
```

**Dashboard Addon Enablement Sequence**

This example shows all stages of addon deployment for the dashboard addon, which uses kubectl-based deployment with multiple YAML manifests.

Sources: [cmd/minikube/cmd/config/enable.go:41-96](), [pkg/addons/addons.go:185-204](), [pkg/addons/addons.go:238-312](), [pkg/addons/addons.go:418-484]()

---

# Page: Image and Cache Management

# Image and Cache Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Makefile](Makefile)
- [cmd/minikube/cmd/image.go](cmd/minikube/cmd/image.go)
- [cmd/minikube/cmd/start_test.go](cmd/minikube/cmd/start_test.go)
- [deploy/iso/minikube-iso/package/crun-latest/Config.in](deploy/iso/minikube-iso/package/crun-latest/Config.in)
- [deploy/iso/minikube-iso/package/crun-latest/crun-latest.hash](deploy/iso/minikube-iso/package/crun-latest/crun-latest.hash)
- [deploy/iso/minikube-iso/package/crun-latest/crun-latest.mk](deploy/iso/minikube-iso/package/crun-latest/crun-latest.mk)
- [hack/kicbase_version/os-package-list.txt](hack/kicbase_version/os-package-list.txt)
- [pkg/drivers/kic/types.go](pkg/drivers/kic/types.go)
- [pkg/minikube/cruntime/containerd.go](pkg/minikube/cruntime/containerd.go)
- [pkg/minikube/cruntime/cri.go](pkg/minikube/cruntime/cri.go)
- [pkg/minikube/cruntime/crio.go](pkg/minikube/cruntime/crio.go)
- [pkg/minikube/cruntime/cruntime.go](pkg/minikube/cruntime/cruntime.go)
- [pkg/minikube/cruntime/cruntime_test.go](pkg/minikube/cruntime/cruntime_test.go)
- [pkg/minikube/cruntime/docker.go](pkg/minikube/cruntime/docker.go)
- [pkg/minikube/download/iso.go](pkg/minikube/download/iso.go)
- [pkg/minikube/machine/build_images.go](pkg/minikube/machine/build_images.go)
- [pkg/minikube/machine/cache_images.go](pkg/minikube/machine/cache_images.go)
- [pkg/minikube/reason/reason.go](pkg/minikube/reason/reason.go)
- [site/content/en/docs/commands/image.md](site/content/en/docs/commands/image.md)
- [site/content/en/docs/commands/start.md](site/content/en/docs/commands/start.md)
- [site/content/en/docs/contrib/errorcodes.en.md](site/content/en/docs/contrib/errorcodes.en.md)
- [site/content/en/docs/tutorials/nvidia.md](site/content/en/docs/tutorials/nvidia.md)

</details>



This document explains how Minikube manages container images and caches various resources to improve performance and enable offline operation. Minikube's caching system is designed to reduce startup time and network usage by locally storing container images, Kubernetes binaries, and preload tarballs.

For information specifically about preloading and download-only mode, see [Preloading and Download-Only Mode](#6.1).

## Cache Directory Structure

Minikube uses a structured directory hierarchy to organize cached resources by type and architecture.

```mermaid
flowchart TD
    MiniPath["~/.minikube/"] --> Cache["cache/"]
    Cache --> ImageCache["images/\nContainer images"]
    Cache --> KICCache["kic/\nKubernetes-in-Container images"]
    Cache --> BinaryCache["Binary caches\nOS/ARCH/VERSION/"]
    Cache --> PreloadCache["preloaded-tarball/\nK8s image bundles"]
    
    ImageCache --> AMD64Images["amd64/"]
    ImageCache --> ARM64Images["arm64/"]
    
    KICCache --> AMD64KIC["amd64/"]
    KICCache --> ARM64KIC["arm64/"]
    
    AMD64Images --> CachedImage1["registry.k8s.io/kube-apiserver:v1.x.y"]
    AMD64Images --> CachedImage2["registry.k8s.io/coredns/coredns:v1.x.y"]
    
    BinaryCache --> K8sVersionDir["v1.x.y/"]
    K8sVersionDir --> Kubelet["kubelet"]
    K8sVersionDir --> Kubeadm["kubeadm"]
    
    PreloadCache --> PreloadTarball["preloaded-images-k8s-v18-v1.x.y-docker-overlay2-amd64.tar.lz4"]
```

Sources:
- [pkg/minikube/detect/detect.go:114-127]()
- [pkg/minikube/download/preload.go:75-77]()
- [pkg/minikube/image/image.go:198-203]()

## Image Handling System

Minikube's image handling system consists of multiple components that together manage the lifecycle of container images from downloading to loading into container runtimes.

```mermaid
flowchart TD
    subgraph "Image System Architecture"
        Download["Download System\npkg/minikube/download"]
        ImageOps["Image Operations\npkg/minikube/image"]
        NodeCache["Node Cache System\npkg/minikube/node/cache"] 
        KubeImages["Kubernetes Images\npkg/minikube/bootstrapper/images"]
    end

    Download --> |"Downloads images"| ImageOps
    ImageOps --> |"Caches images"| NodeCache
    KubeImages --> |"Provides image names"| Download
    
    Download -->|"Functions"| DownloadFuncs["ImageToCache\nCacheToDaemon\nPreload\nBinary"]
    ImageOps -->|"Functions"| ImageFuncs["SaveToDir\nDeleteFromCacheDir\nUploadCachedImage\nTag"]
    NodeCache -->|"Functions"| CacheFuncs["CacheAndLoadImagesInConfig\nbeginCacheKubernetesImages\nhandleDownloadOnly"]
    KubeImages -->|"Functions"| KubeFuncs["Kubeadm\nessentials\ncoreDNS\netcd"]
```

Sources:
- [pkg/minikube/image/image.go:18-346]()
- [pkg/minikube/download/image.go:18-321]()
- [pkg/minikube/download/preload.go:18-311]()
- [pkg/minikube/bootstrapper/images/images.go:17-211]()
- [pkg/minikube/node/cache.go:18-294]()

## Image Caching Workflow

The image caching process follows a specific workflow to efficiently manage container images.

```mermaid
sequenceDiagram
    participant User
    participant Minikube as "Minikube CLI"
    participant ImageSystem as "Image System"
    participant LocalCache as "Local Cache"
    participant Registry as "Container Registry"
    participant Runtime as "Container Runtime"
    
    User->>Minikube: Start cluster or cache images
    Minikube->>ImageSystem: Request images

    alt Preload exists
        ImageSystem->>LocalCache: Check for preloaded tarball
        LocalCache->>ImageSystem: Return preloaded tarball
        ImageSystem->>Runtime: Load all images at once
    else No preload
        ImageSystem->>LocalCache: Check for cached images
        alt Image in cache
            LocalCache->>ImageSystem: Return cached image
        else Image not in cache
            ImageSystem->>Registry: Pull image
            Registry->>ImageSystem: Return image
            ImageSystem->>LocalCache: Cache image
        end
        ImageSystem->>Runtime: Load individual images
    end
    
    Runtime->>Minikube: Images loaded
    Minikube->>User: Operation complete
```

Sources:
- [pkg/minikube/node/cache.go:52-72]()
- [pkg/minikube/download/image.go:123-227]()
- [pkg/minikube/download/preload.go:158-218]()

## Image Cache Components

### 1. Preloaded Tarballs

Preloaded tarballs are compressed archives containing all required Kubernetes images for a specific version. They significantly speed up cluster startup time by avoiding individual image downloads.

The file naming convention follows this pattern:
```
preloaded-images-k8s-[preload-version]-[k8s-version]-[runtime]-[storage-driver]-[arch].tar.lz4
```

Example:
```
preloaded-images-k8s-v18-v1.25.0-docker-overlay2-amd64.tar.lz4
```

Minikube maintains a version for preloaded tarballs (`PreloadVersion`) which is incremented when there are changes to the included images.

Sources:
- [pkg/minikube/download/preload.go:44-68]()
- [pkg/minikube/download/preload.go:290-311]()

### 2. Image Caching

Individual images are cached as tar files in the image cache directory. The `ImageToCache` function handles downloading images from registries and saving them locally:

```mermaid
flowchart TD
    Start["ImageToCache()"] --> CheckCache["Check if image exists in cache"]
    CheckCache -->|"Yes"| ExistEnd["Return - already cached"]
    CheckCache -->|"No"| CreateDir["Create cache directory"]
    
    CreateDir --> ParseRef["Parse image reference"]
    ParseRef --> PullImage["Pull image from registry"]
    PullImage --> WriteCache["Write image to cache as tarball"]
    
    WriteCache --> End["Return - image cached"]
```

Sources:
- [pkg/minikube/download/image.go:54-227]()
- [pkg/minikube/image/cache.go:61-89]()

### 3. Binary Caching

Kubernetes binaries (kubelet, kubeadm, kubectl) are cached to enable faster startup and offline operation:

```mermaid
flowchart TD
    Start["Binary()"] --> ConstructURL["Construct binary URL with checksum"]
    ConstructURL --> LockFile["Acquire lock on target file"]
    LockFile --> CheckCache["Check if binary exists in cache"]
    
    CheckCache -->|"Yes"| ExistingEnd["Return cached binary path"]
    CheckCache -->|"No"| Download["Download binary from URL"]
    
    Download --> MakeExecutable["Make binary executable"]
    MakeExecutable --> End["Return binary path"]
```

Sources:
- [pkg/minikube/download/binary.go:35-88]()
- [pkg/minikube/machine/cache_binaries.go:32-64]()
- [cmd/minikube/cmd/kubectl.go:154-166]()

## Download-Only Mode

Minikube supports a "download-only" mode that downloads and caches all resources without starting a cluster, useful for preparing an environment for offline operation.

```mermaid
flowchart TD
    Start["handleDownloadOnly()"] --> CheckMode["Check if download-only flag is set"]
    
    CheckMode -->|"No"| Exit["Return - continue normal startup"]
    CheckMode -->|"Yes"| CacheBinaries["Cache Kubernetes binaries"]
    
    CacheBinaries --> CacheKubectl["Cache kubectl binary"]
    CacheKubectl --> WaitImageCache["Wait for image caching to complete"]
    
    WaitImageCache --> CheckKIC["Check if using KIC driver"]
    CheckKIC -->|"Yes"| DownloadKIC["Download KIC base image"]
    DownloadKIC --> SaveImages["Save images to tar files"]
    
    CheckKIC -->|"No"| SaveImages
    SaveImages --> ExitMessage["Print success message and exit"]
```

When running in download-only mode, Minikube:
1. Caches Kubernetes binaries
2. Caches the kubectl binary
3. Caches required container images
4. Downloads the KIC base image if using a KIC driver
5. Exits with a success message

Sources:
- [pkg/minikube/node/cache.go:74-97]()
- [pkg/minikube/node/cache.go:234-242]()
- [pkg/minikube/node/cache.go:243-282]()

## Kubernetes Image Management

Minikube includes functions to determine the correct image names for Kubernetes components based on version and mirror configuration.

### Image Repository Configuration

Minikube allows configuring custom image repositories and supports mirrors like Aliyun for users in China.

Table of Kubernetes component images for various versions:

| Component | k8s v1.25 | k8s v1.26 | k8s v1.27 |
|-----------|-----------|-----------|-----------|
| kube-apiserver | registry.k8s.io/kube-apiserver:v1.25.x | registry.k8s.io/kube-apiserver:v1.26.x | registry.k8s.io/kube-apiserver:v1.27.x |
| kube-controller-manager | registry.k8s.io/kube-controller-manager:v1.25.x | registry.k8s.io/kube-controller-manager:v1.26.x | registry.k8s.io/kube-controller-manager:v1.27.x |
| kube-scheduler | registry.k8s.io/kube-scheduler:v1.25.x | registry.k8s.io/kube-scheduler:v1.26.x | registry.k8s.io/kube-scheduler:v1.27.x |
| kube-proxy | registry.k8s.io/kube-proxy:v1.25.x | registry.k8s.io/kube-proxy:v1.26.x | registry.k8s.io/kube-proxy:v1.27.x |
| coredns | registry.k8s.io/coredns/coredns:v1.9.3 | registry.k8s.io/coredns/coredns:v1.9.3 | registry.k8s.io/coredns/coredns:v1.10.1 |
| etcd | registry.k8s.io/etcd:3.5.4-0 | registry.k8s.io/etcd:3.5.6-0 | registry.k8s.io/etcd:3.5.7-0 |
| pause | registry.k8s.io/pause:3.8 | registry.k8s.io/pause:3.9 | registry.k8s.io/pause:3.9 |

Sources:
- [pkg/minikube/bootstrapper/images/images.go:35-141]()
- [pkg/minikube/bootstrapper/images/repo.go:19-28]()
- [pkg/minikube/constants/constants_kubeadm_images.go:20-1446]()

## Cache Commands and APIs

Minikube provides commands to manage the cache:

```
minikube cache add <image1> [<image2> ...]    # Add images to local cache
minikube cache delete <image1> [<image2> ...] # Delete images from local cache
minikube cache reload                         # Reload cached images
```

The cache add command stores image references in the Minikube config file and caches the images to disk. The reload command loads images from cache into the container runtime.

Sources:
- [cmd/minikube/cmd/cache.go:39-118]()
- [pkg/minikube/node/cache.go:256-282]()

## Container Runtime Integration

Minikube's image management system integrates with various container runtimes to load and manage images.

```mermaid
flowchart TD
    subgraph "Image Management"
        ImageCache["Image Cache"]
        PreloadCache["Preload Cache"]
    end
    
    subgraph "Container Runtimes"
        Docker["Docker"]
        Containerd["Containerd"]
        CRIO["CRI-O"]
    end
    
    ImageCache -->|"CacheToDaemon()"| Docker
    ImageCache -->|"containerd.Import"| Containerd
    ImageCache -->|"crictl.ImagePull"| CRIO
    
    PreloadCache -->|"Load tarball"| Docker
    PreloadCache -->|"ctr images import"| Containerd
    PreloadCache -->|"crictl.ImageLoad"| CRIO
```

The integration varies by runtime:
- Docker: Uses `docker load` command
- containerd: Uses `ctr images import` command
- CRI-O: Uses `crictl image load` command

Sources:
- [pkg/minikube/download/image.go:283-320]()
- [pkg/minikube/download/image.go:78-122]()
- [pkg/minikube/cruntime/containerd_test.go:25-40]()

## Optimization Techniques

Minikube employs several techniques to optimize image management:

1. **Parallel Image Downloading**: Uses error groups to download images in parallel
2. **Locking Mechanisms**: Prevents multiple instances from downloading the same resource simultaneously
3. **Checksum Verification**: Ensures downloaded resources have not been corrupted or tampered with
4. **Image Version Mapping**: Maps Kubernetes versions to specific image versions and tags
5. **Cache Cleanup**: Periodically cleans up outdated cache entries

Sources:
- [pkg/minikube/image/cache.go:35-191]()
- [pkg/minikube/download/download.go:125-155]()
- [pkg/minikube/download/preload.go:234-285]()
- [pkg/minikube/download/preload.go:290-311]()

## Error Handling and Recovery

Minikube implements robust error handling for download failures:

1. **Retry Mechanisms**: Uses exponential backoff for retry attempts
2. **Fallback Images**: Tries alternative images if preferred ones aren't available
3. **Alternative Sources**: Attempts to download from GitHub releases if registry access fails
4. **Helpful Error Messages**: Provides clear diagnostics when image operations fail

Sources:
- [pkg/minikube/node/cache.go:119-206]()
- [pkg/util/retry/retry.go:34-51]()
- [pkg/minikube/download/image.go:170-196]()

---

# Page: Image Operations and Transfer

# Image Operations and Transfer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/minikube/cmd/image.go](cmd/minikube/cmd/image.go)
- [pkg/minikube/cruntime/containerd.go](pkg/minikube/cruntime/containerd.go)
- [pkg/minikube/cruntime/cri.go](pkg/minikube/cruntime/cri.go)
- [pkg/minikube/cruntime/crio.go](pkg/minikube/cruntime/crio.go)
- [pkg/minikube/cruntime/cruntime.go](pkg/minikube/cruntime/cruntime.go)
- [pkg/minikube/cruntime/cruntime_test.go](pkg/minikube/cruntime/cruntime_test.go)
- [pkg/minikube/cruntime/docker.go](pkg/minikube/cruntime/docker.go)
- [pkg/minikube/machine/build_images.go](pkg/minikube/machine/build_images.go)
- [pkg/minikube/machine/cache_images.go](pkg/minikube/machine/cache_images.go)
- [pkg/minikube/reason/reason.go](pkg/minikube/reason/reason.go)
- [site/content/en/docs/commands/image.md](site/content/en/docs/commands/image.md)
- [site/content/en/docs/contrib/errorcodes.en.md](site/content/en/docs/contrib/errorcodes.en.md)

</details>



## Purpose and Scope

This document explains how minikube manages container images, including loading images from the host into the cluster, saving images from the cluster to the host, pulling images from registries, building images, and other image operations. Image operations bridge the host system and the minikube VM/container environment, enabling developers to work with images in various ways regardless of the underlying driver or container runtime.

For information about the preloading system that accelerates cluster startup with pre-cached Kubernetes images, see [Preloading System](#6.2). For general container runtime management, see [Container Runtime Management](#4).

## Architecture Overview

Image operations in minikube consist of three layers:

1. **CLI Layer**: User-facing commands in `minikube image` subcommands
2. **Machine Layer**: Orchestration across profiles and nodes
3. **Runtime Layer**: Container runtime-specific implementations (Docker, containerd, CRI-O)

```mermaid
graph TB
    subgraph "CLI Layer"
        LoadCmd["loadImageCmd<br/>cmd/minikube/cmd/image.go:79-153"]
        SaveCmd["saveImageCmd<br/>cmd/minikube/cmd/image.go:172-226"]
        BuildCmd["buildImageCmd<br/>cmd/minikube/cmd/image.go:278-336"]
        PullCmd["pullImageCmd<br/>cmd/minikube/cmd/image.go:250-267"]
        ListCmd["listImageCmd<br/>cmd/minikube/cmd/image.go:338-347"]
        RmCmd["removeImageCmd<br/>cmd/minikube/cmd/image.go:228-248"]
    end
    
    subgraph "Machine Orchestration Layer"
        CacheAndLoad["CacheAndLoadImages<br/>pkg/minikube/machine/cache_images.go:191-202"]
        LoadCached["LoadCachedImages<br/>pkg/minikube/machine/cache_images.go:78-127"]
        LoadLocal["LoadLocalImages<br/>pkg/minikube/machine/cache_images.go:174-188"]
        SaveCached["SaveCachedImages<br/>pkg/minikube/machine/cache_images.go:348-369"]
        PullImages["PullImages<br/>pkg/minikube/machine/cache_images.go:556-610"]
        BuildImage["BuildImage<br/>pkg/minikube/machine/build_images.go:46-137"]
        ListImages["ListImages<br/>pkg/minikube/machine/cache_images.go:694-785"]
    end
    
    subgraph "Container Runtime Abstraction"
        Manager["cruntime.Manager Interface<br/>pkg/minikube/cruntime/cruntime.go:78-140"]
    end
    
    subgraph "Runtime Implementations"
        DockerRuntime["Docker<br/>LoadImage:304-311<br/>SaveImage:327-334<br/>PullImage:314-324"]
        ContainerdRuntime["Containerd<br/>LoadImage:284-291<br/>SaveImage:299-306<br/>PullImage:294-296"]
        CRIORuntime["CRIO<br/>LoadImage:274-281<br/>SaveImage:289-296<br/>PullImage:284-286"]
    end
    
    LoadCmd --> CacheAndLoad
    LoadCmd --> LoadLocal
    SaveCmd --> SaveCached
    BuildCmd --> BuildImage
    PullCmd --> PullImages
    ListCmd --> ListImages
    RmCmd --> Manager
    
    CacheAndLoad --> LoadCached
    LoadCached --> Manager
    LoadLocal --> Manager
    SaveCached --> Manager
    PullImages --> Manager
    BuildImage --> Manager
    ListImages --> Manager
    
    Manager --> DockerRuntime
    Manager --> ContainerdRuntime
    Manager --> CRIORuntime
```

Sources: [cmd/minikube/cmd/image.go:1-437](), [pkg/minikube/machine/cache_images.go:1-1084](), [pkg/minikube/cruntime/cruntime.go:78-140]()

## Image Loading Flow

Image loading transfers images from the host system into the minikube cluster. There are three main loading modes:

1. **Pull Mode**: Pull directly from a remote registry into the cluster
2. **Daemon Mode**: Load from the host's Docker daemon after caching
3. **Local File Mode**: Load from a tarball or stdin

### Loading Architecture

```mermaid
graph TB
    subgraph "Host System"
        HostDaemon["Docker Daemon<br/>or Image Source"]
        ImageCache["Image Cache Directory<br/>~/.minikube/cache/images"]
        LocalFile["Local Tar File<br/>or stdin"]
    end
    
    subgraph "Transfer Mechanism"
        SaveToDir["image.SaveToDir<br/>Saves to cache"]
        TransferAndLoad["transferAndLoadImage<br/>pkg/minikube/machine/cache_images.go:281-325"]
        NeedsTransfer["needsTransfer<br/>pkg/minikube/machine/cache_images.go:152-172<br/>Checks digest"]
    end
    
    subgraph "Guest VM/Container"
        LoadRoot["/var/lib/minikube/images<br/>loadRoot"]
        RuntimeLoad["Runtime.LoadImage<br/>docker load / ctr images import"]
    end
    
    HostDaemon -->|"--daemon flag"| SaveToDir
    SaveToDir --> ImageCache
    ImageCache --> NeedsTransfer
    LocalFile -->|"--local flag or file path"| TransferAndLoad
    
    NeedsTransfer -->|"if needed"| TransferAndLoad
    TransferAndLoad -->|"Runner.Copy<br/>via assets.FileAsset"| LoadRoot
    LoadRoot --> RuntimeLoad
```

Sources: [pkg/minikube/machine/cache_images.go:78-127](), [pkg/minikube/machine/cache_images.go:281-325]()

### Load Implementation Details

#### Transfer and Load Process

The `transferAndLoadImage` function coordinates the entire loading process:

1. **Image Existence Check**: Calls `removeExistingImage` to optionally remove the existing image
2. **File Asset Creation**: Creates an `assets.FileAsset` pointing to the source image
3. **Transfer**: Uses `CommandRunner.Copy` to transfer the file to `loadRoot` (/var/lib/minikube/images)
4. **Load**: Acquires `loadImageLock` and calls the runtime's `LoadImage` method
5. **Cleanup**: Closes the file asset

The load operation is serialized using `loadImageLock` to prevent overloading the guest VM.

Sources: [pkg/minikube/machine/cache_images.go:281-325]()

#### Runtime-Specific Load Implementations

| Runtime | Command | Implementation |
|---------|---------|----------------|
| **Docker** | `sudo cat <path> \| docker load` | [pkg/minikube/cruntime/docker.go:304-311]() |
| **containerd** | `sudo ctr -n=k8s.io images import <path>` | [pkg/minikube/cruntime/containerd.go:284-291]() |
| **CRI-O** | `sudo podman load -i <path>` | [pkg/minikube/cruntime/crio.go:274-281]() |

#### Digest Verification

The `needsTransfer` function determines if an image needs to be transferred by comparing digests:

```mermaid
graph TD
    Start["needsTransfer()"] --> CheckClient{"imgClient<br/>available?"}
    CheckClient -->|"Yes"| DockerLibDigest["image.DigestByDockerLib<br/>Fast: 4s faster"]
    CheckClient -->|"No"| GoLibDigest["image.DigestByGoLib<br/>Slower fallback"]
    
    DockerLibDigest --> DigestFound{"Digest found?"}
    GoLibDigest --> DigestFound
    
    DigestFound -->|"Yes"| CheckRuntime["cr.ImageExists<br/>imgName, digest"]
    DigestFound -->|"No"| NeedTransfer["Return: needs transfer"]
    
    CheckRuntime -->|"Exists"| NoTransfer["Return: no transfer needed"]
    CheckRuntime -->|"Not exists"| NeedTransfer
```

Sources: [pkg/minikube/machine/cache_images.go:152-172]()

## Image Saving Flow

Image saving transfers images from the minikube cluster back to the host system.

### Saving Architecture

```mermaid
graph TB
    subgraph "Guest VM/Container"
        RuntimeSave["Runtime.SaveImage<br/>docker save / ctr images export"]
        SaveRoot["/var/lib/minikube/images<br/>saveRoot"]
    end
    
    subgraph "Transfer Mechanism"
        TransferAndSave["transferAndSaveImage<br/>pkg/minikube/machine/cache_images.go:472-529"]
        ImageExistCheck["Check image existence<br/>with docker.io and localhost prefixes"]
    end
    
    subgraph "Host System"
        DestFile["Destination File<br/>or stdout"]
        ImageCache["Image Cache Directory<br/>~/.minikube/cache/images"]
    end
    
    ImageExistCheck --> RuntimeSave
    RuntimeSave --> SaveRoot
    SaveRoot --> TransferAndSave
    TransferAndSave -->|"Runner.CopyFrom<br/>via assets.FileAsset"| DestFile
    TransferAndSave -->|"if caching"| ImageCache
```

Sources: [pkg/minikube/machine/cache_images.go:348-369](), [pkg/minikube/machine/cache_images.go:472-529]()

### Save Implementation Details

#### Image Name Resolution

Due to differences in how container runtimes handle image registries (especially Podman assuming `localhost` instead of `docker.io`), the save operation tries multiple name variations:

```
tryImageExist = [imgName, AddDockerIO(imgName), AddLocalhostPrefix(imgName)]
```

Sources: [pkg/minikube/machine/cache_images.go:478-493]()

#### Runtime-Specific Save Implementations

| Runtime | Command | Implementation |
|---------|---------|----------------|
| **Docker** | `docker save '<name>' \| sudo tee <path> >/dev/null` | [pkg/minikube/cruntime/docker.go:327-334]() |
| **containerd** | `sudo ctr -n=k8s.io images export <path> <name>` | [pkg/minikube/cruntime/containerd.go:299-306]() |
| **CRI-O** | `sudo podman save <name> -o <path>` | [pkg/minikube/cruntime/crio.go:289-296]() |

## Image Pull and Push Operations

Pull and push operations interact directly with container registries without caching on the host.

### Pull Flow

```mermaid
graph LR
    Registry["Container Registry<br/>docker.io, gcr.io, etc."] -->|"Pull"| PullImages["machine.PullImages<br/>pkg/minikube/machine/cache_images.go:556-610"]
    PullImages --> pullImages["pullImages helper<br/>cache_images.go:532-553"]
    pullImages --> RuntimePull["Runtime.PullImage"]
    
    RuntimePull --> DockerPull["docker pull<br/>or crictl pull"]
    RuntimePull --> ContainerdPull["crictl pull"]
    RuntimePull --> CRIOPull["crictl pull"]
```

Sources: [pkg/minikube/machine/cache_images.go:532-610]()

### Pull Implementation by Runtime

- **Docker**: Uses `docker pull` directly or `crictl pull` if using CRI ([pkg/minikube/cruntime/docker.go:314-324]())
- **containerd/CRI-O**: Use `pullCRIImage` helper which calls `crictl pull` ([pkg/minikube/cruntime/cri.go:203-214]())

### Push Operations

Push operations send images from the cluster to a registry:

| Runtime | Command | Implementation |
|---------|---------|----------------|
| **Docker** | `docker push <name>` | [pkg/minikube/cruntime/docker.go:394-401]() |
| **containerd** | `sudo ctr -n=k8s.io images push <name>` | [pkg/minikube/cruntime/containerd.go:427-434]() |
| **CRI-O** | `sudo podman push <name>` | [pkg/minikube/cruntime/crio.go:349-356]() |

## Image Build Operations

Image building constructs container images inside the minikube cluster using the configured container runtime.

### Build Flow

```mermaid
graph TB
    subgraph "Build Source Types"
        LocalDir["Local Directory<br/>Tarred and transferred"]
        RemoteURL["Remote URL<br/>Git or HTTP"]
        Stdin["stdin<br/>'-' argument"]
    end
    
    subgraph "Build Process"
        BuildImage["machine.BuildImage<br/>pkg/minikube/machine/build_images.go:46-137"]
        TransferAndBuild["transferAndBuildImage<br/>build_images.go:157-220"]
        DirectBuild["buildImage<br/>build_images.go:140-154"]
    end
    
    subgraph "Guest Build"
        BuildRoot["/var/lib/minikube/build<br/>buildRoot"]
        RuntimeBuild["Runtime.BuildImage"]
    end
    
    subgraph "Runtime Build Commands"
        DockerBuild["docker build<br/>docker.go:360-391"]
        ContainerdBuild["buildctl build<br/>containerd.go:375-424"]
        CRIOBuild["podman build<br/>crio.go:314-346"]
    end
    
    LocalDir --> TransferAndBuild
    Stdin --> TransferAndBuild
    RemoteURL --> DirectBuild
    
    TransferAndBuild -->|"Transfer tar<br/>Extract to context"| BuildRoot
    DirectBuild -->|"Pass URL directly"| RuntimeBuild
    BuildRoot --> RuntimeBuild
    
    RuntimeBuild --> DockerBuild
    RuntimeBuild --> ContainerdBuild
    RuntimeBuild --> CRIOBuild
```

Sources: [pkg/minikube/machine/build_images.go:46-220]()

### Build Implementation Details

#### Transfer and Build for Local Sources

For local directories and stdin:

1. **Create Tar**: Source is tarred if it's a directory
2. **Transfer**: Tar file copied to `/var/lib/minikube/build/<filename>` via `Runner.Copy`
3. **Extract**: `sudo tar -C <context> -xf <tar>` extracts the context
4. **Build**: Runtime builds from the extracted context
5. **Cleanup**: Context directory and tar removed after build

Sources: [pkg/minikube/machine/build_images.go:157-220]()

#### Runtime-Specific Build Commands

**Docker**:
- Command: `docker build -f <file> -t <tag> <src>`
- Supports push after build if `--push` flag provided
- Environment variables passed via `cmd.Env`

**containerd**:
- Uses `buildctl` (buildkit daemon)
- Command: `sudo buildctl build --frontend dockerfile.v0 --local context=<dir> --local dockerfile=<dir> --output type=image,name=<tag>`
- Supports remote sources (git, http) via `downloadRemote` helper

**CRI-O**:
- Uses `podman build`
- Command: `sudo podman build -f <file> -t <tag> <src> --cgroup-manager=cgroupfs`
- Forces cgroupfs cgroup manager for compatibility

Sources: [pkg/minikube/cruntime/docker.go:360-391](), [pkg/minikube/cruntime/containerd.go:375-424](), [pkg/minikube/cruntime/crio.go:314-346]()

## Image Management Operations

### List Images

List operations enumerate all images in the cluster's container runtime.

```mermaid
graph TB
    ListCmd["minikube image ls"] --> ListImages["machine.ListImages<br/>cache_images.go:694-785"]
    ListImages --> RuntimeList["Runtime.ListImages"]
    
    RuntimeList --> DockerList["docker images --no-trunc<br/>--format '{{json .}}'"]
    RuntimeList --> CRIList["crictl images --output json"]
    
    CRIList --> ContainerdList["containerd"]
    CRIList --> CRIOList["CRI-O"]
    
    subgraph "Output Formats"
        ListImages --> TableFormat["Table Format<br/>renderImagesTable"]
        ListImages --> JSONFormat["JSON Format"]
        ListImages --> YAMLFormat["YAML Format"]
        ListImages --> PlainFormat["Plain List"]
    end
```

Sources: [pkg/minikube/machine/cache_images.go:694-785]()

#### Image List Structure

All runtimes return images in a common `ListImage` structure:

```go
type ListImage struct {
    ID          string   // Image ID (SHA)
    RepoDigests []string // Repository digests
    RepoTags    []string // Repository tags
    Size        string   // Size in bytes
}
```

**Docker Implementation**: Parses `docker images` JSON output, converts size with `units.FromHumanSize`, adds `docker.io` prefix to repo tags ([pkg/minikube/cruntime/docker.go:264-301]())

**CRI Implementations**: Use `listCRIImages` helper that calls `crictl images --output json` and parses JSON ([pkg/minikube/cruntime/cri.go:304-329]())

### Tag Images

Tagging creates an alias for an existing image:

```mermaid
graph LR
    TagCmd["minikube image tag SOURCE TARGET"] --> TagImage["machine.TagImage<br/>cache_images.go:864-918"]
    TagImage --> RuntimeTag["Runtime.TagImage"]
    
    RuntimeTag --> DockerTag["docker tag SOURCE TARGET"]
    RuntimeTag --> ContainerdTag["sudo ctr -n=k8s.io images tag SOURCE TARGET"]
    RuntimeTag --> CRIOTag["sudo podman tag SOURCE TARGET"]
```

Sources: [pkg/minikube/machine/cache_images.go:864-918](), [pkg/minikube/cruntime/docker.go:350-357](), [pkg/minikube/cruntime/containerd.go:314-321](), [pkg/minikube/cruntime/crio.go:304-311]()

### Remove Images

Image removal deletes images from the cluster:

```mermaid
graph TB
    RmCmd["minikube image rm IMAGE..."] --> RemoveImages["machine.RemoveImages<br/>cache_images.go:637-692"]
    RemoveImages --> removeImages["removeImages helper<br/>cache_images.go:613-634"]
    removeImages --> RuntimeRemove["Runtime.RemoveImage"]
    
    RuntimeRemove --> DockerRemove["docker rmi<br/>or crictl rmi"]
    RuntimeRemove --> CRIRemove["crictl rmi<br/>with fallbacks"]
```

Sources: [pkg/minikube/machine/cache_images.go:613-692]()

#### CRI Image Removal with Fallbacks

CRI-based runtimes (containerd, CRI-O) handle removal specially due to Podman's localhost registry assumption:

1. Try removing with original name: `crictl rmi <name>`
2. If failed, try with `docker.io` prefix: `crictl rmi docker.io/library/<name>`
3. If failed, try with `localhost` prefix: `crictl rmi localhost/<name>`

Sources: [pkg/minikube/cruntime/cri.go:216-245]()

### Image Existence Check

The `ImageExists` method checks if an image exists, optionally verifying the SHA digest:

| Runtime | Implementation |
|---------|---------------|
| **Docker** | `docker image inspect --format "{{.Id}}" <name>` - checks if SHA matches | [pkg/minikube/cruntime/docker.go:249-261]() |
| **containerd** | `sudo ctr -n=k8s.io images ls name==<name>` - checks name and optionally SHA | [pkg/minikube/cruntime/containerd.go:266-276]() |
| **CRI-O** | `sudo podman image inspect --format "{{.Id}}" <name>` - checks if SHA matches | [pkg/minikube/cruntime/crio.go:255-266]() |

## Multi-Profile and Multi-Node Support

Image operations can target multiple profiles and multiple nodes within a profile.

### Profile Iteration Pattern

All image operation orchestrators follow a similar pattern:

```mermaid
graph TB
    Start["Image Operation<br/>(load, save, build, etc.)"] --> IterateProfiles["Iterate over profiles"]
    IterateProfiles --> LoadConfig["config.Load(profileName)"]
    LoadConfig --> IterateNodes["Iterate over nodes in profile"]
    
    IterateNodes --> CheckStatus["machine.Status(node)"]
    CheckStatus --> RunningCheck{"Status == Running?"}
    
    RunningCheck -->|"Yes"| LoadMachine["api.Load(machineName)"]
    RunningCheck -->|"No"| SkipNode["Skip node"]
    
    LoadMachine --> GetRunner["CommandRunner(host)"]
    GetRunner --> GetRuntime["cruntime.New(runtime type)"]
    GetRuntime --> PerformOp["Perform operation"]
    
    PerformOp --> RecordResult["Record success/failure"]
    RecordResult --> IterateNodes
    
    SkipNode --> IterateNodes
    IterateNodes --> LogResults["Log succeeded and failed nodes"]
```

Sources: [pkg/minikube/machine/cache_images.go:191-271](), [pkg/minikube/machine/build_images.go:46-137]()

### Node Selection

For build operations, nodes can be selected via:
- `--all`: Build on all nodes in profile
- `--node=<name>`: Build on specific node by name or machine name
- Default: Build on control plane node only

Sources: [pkg/minikube/machine/build_images.go:89-99]()

## Container Runtime Manager Interface

All image operations go through the `cruntime.Manager` interface, which provides runtime abstraction:

```mermaid
graph TB
    subgraph "Manager Interface Methods"
        LoadImage["LoadImage(path string)"]
        SaveImage["SaveImage(name, path string)"]
        PullImage["PullImage(name string)"]
        PushImage["PushImage(name string)"]
        BuildImage["BuildImage(src, file, tag string, push bool, env, opts []string)"]
        TagImage["TagImage(source, target string)"]
        RemoveImage["RemoveImage(name string)"]
        ImageExists["ImageExists(name, sha string) bool"]
        ListImages["ListImages(opts ListImagesOptions) []ListImage"]
    end
    
    subgraph "Implementations"
        Docker["Docker Runtime"]
        Containerd["containerd Runtime"]
        CRIO["CRI-O Runtime"]
    end
    
    LoadImage -.-> Docker
    LoadImage -.-> Containerd
    LoadImage -.-> CRIO
    
    SaveImage -.-> Docker
    SaveImage -.-> Containerd
    SaveImage -.-> CRIO
```

The interface ensures consistent behavior across runtimes while allowing runtime-specific implementations.

Sources: [pkg/minikube/cruntime/cruntime.go:101-120]()

### Runtime Selection

The runtime is determined by the `ContainerRuntime` field in `KubernetesConfig` and created via `cruntime.New`:

```go
r, err := cruntime.New(cruntime.Config{
    Type:              k8s.ContainerRuntime,  // "docker", "containerd", "crio"
    Runner:            cr,                     // CommandRunner for SSH/exec
    KubernetesVersion: k8s.KubernetesVersion,
})
```

Sources: [pkg/minikube/cruntime/cruntime.go:211-254]()

## Image Transfer Paths

The following table summarizes the storage locations involved in image operations:

| Location | Path | Description |
|----------|------|-------------|
| **Host Cache** | `~/.minikube/cache/images/` | Cached images on host system |
| **Guest Load Dir** | `/var/lib/minikube/images/` | Staging area for loading images |
| **Guest Save Dir** | `/var/lib/minikube/images/` | Staging area for saving images |
| **Guest Build Dir** | `/var/lib/minikube/build/` | Build context extraction area |

Transfer between host and guest uses the `assets.FileAsset` mechanism with `Runner.Copy()` and `Runner.CopyFrom()` methods.

Sources: [pkg/minikube/machine/cache_images.go:54-61](), [pkg/minikube/machine/build_images.go:43]()

---

# Page: Preloading System

# Preloading System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/minikube/cmd/image.go](cmd/minikube/cmd/image.go)
- [pkg/minikube/cruntime/containerd.go](pkg/minikube/cruntime/containerd.go)
- [pkg/minikube/cruntime/cri.go](pkg/minikube/cruntime/cri.go)
- [pkg/minikube/cruntime/crio.go](pkg/minikube/cruntime/crio.go)
- [pkg/minikube/cruntime/cruntime.go](pkg/minikube/cruntime/cruntime.go)
- [pkg/minikube/cruntime/cruntime_test.go](pkg/minikube/cruntime/cruntime_test.go)
- [pkg/minikube/cruntime/docker.go](pkg/minikube/cruntime/docker.go)
- [pkg/minikube/machine/build_images.go](pkg/minikube/machine/build_images.go)
- [pkg/minikube/machine/cache_images.go](pkg/minikube/machine/cache_images.go)
- [pkg/minikube/reason/reason.go](pkg/minikube/reason/reason.go)
- [site/content/en/docs/commands/image.md](site/content/en/docs/commands/image.md)
- [site/content/en/docs/contrib/errorcodes.en.md](site/content/en/docs/contrib/errorcodes.en.md)

</details>



The preloading system is minikube's mechanism for achieving fast cluster startup by pre-caching Kubernetes images in compressed tarballs. Instead of downloading each Kubernetes component image individually during cluster creation, minikube can extract all required images from a single pre-built tarball, significantly reducing startup time.

## Overview

The preload system works by:

1. **Pre-packaging Kubernetes images** - Required images for a specific Kubernetes version and container runtime are packaged into an lz4-compressed tarball
2. **Distribution via GCS** - Preload tarballs are hosted on Google Cloud Storage for download
3. **Extraction into the VM** - During cluster startup, the tarball is copied to the VM and extracted directly into the container runtime's storage location
4. **Image availability check** - Minikube verifies if images are already preloaded before attempting extraction

This approach is particularly effective for environments with limited bandwidth or for users who frequently create/recreate clusters with the same Kubernetes version.

## Preload Tarball Structure

Preload tarballs follow a specific naming convention that encodes version, runtime, and platform information:

```
preloaded-images-k8s-{preload-version}-{k8s-version}-{runtime}-{storage-driver}-{arch}.tar.lz4
```

Example:
```
preloaded-images-k8s-v19-v1.26.3-docker-overlay2-amd64.tar.lz4
```

Components:
- **preload-version**: Current preload format version (e.g., `v19`)
- **k8s-version**: Kubernetes version (e.g., `v1.26.3`)
- **runtime**: Container runtime (`docker`, `containerd`, or `crio`)
- **storage-driver**: Storage driver used by the runtime (`overlay2` or `overlay`)
- **arch**: CPU architecture (`amd64`, `arm64`, etc.)

The tarball contents are lz4-compressed and include the `/var` directory structure that the container runtime uses to store images. When extracted, images become immediately available to the runtime without requiring individual image loads.

Sources: [pkg/minikube/download/preload.go:56-68]()

## Preload Process Flow

### High-Level Workflow

Preloading occurs during the cluster provisioning phase, invoked by the container runtime manager:

```mermaid
flowchart TD
    Start["Cluster Provisioning"] --> CheckExists["download.PreloadExists()"]
    CheckExists --> |"No tarball"| Skip["Skip preloading"]
    CheckExists --> |"Tarball exists"| GetImages["images.Kubeadm()"]
    
    GetImages --> CheckPreloaded["Runtime.ImagesPreloaded()"]
    CheckPreloaded --> |"Already loaded"| SkipExtract["Skip extraction"]
    CheckPreloaded --> |"Not loaded"| CheckLZ4["Check for lz4 binary"]
    
    CheckLZ4 --> |"Not found"| Error["Return ErrISOFeature"]
    CheckLZ4 --> |"Found"| CopyTarball["Copy tarball to /preloaded.tar.lz4"]
    
    CopyTarball --> Extract["Extract: tar -I lz4 -C /var -xf"]
    Extract --> Remove["Remove tarball"]
    Remove --> Restart["Runtime.Restart()"]
    Restart --> Complete["Images ready"]
    
    Skip --> Complete
    SkipExtract --> Complete
```

**Key Functions:**
- `download.PreloadExists()` - Checks if preload tarball is available
- `images.Kubeadm()` - Returns list of required Kubernetes images
- `Runtime.ImagesPreloaded()` - Verifies if images are already present
- `Runtime.Preload()` - Executes the preload extraction process

Sources: [pkg/minikube/cruntime/docker.go:604-676](), [pkg/minikube/cruntime/containerd.go:519-578](), [pkg/minikube/cruntime/crio.go:418-479]()

### Detailed Preload Execution

The `Preload()` method is implemented in each container runtime manager and follows this sequence:

```mermaid
sequenceDiagram
    participant CC as "ClusterConfig"
    participant RT as "Runtime (Docker/containerd/CRI-O)"
    participant DL as "download.PreloadExists()"
    participant FS as "File System"
    participant Runner as "CommandRunner"
    
    CC->>RT: Preload(config)
    RT->>DL: Check if tarball exists
    DL-->>RT: exists=true/false
    
    alt Tarball not available
        RT-->>CC: Return nil (skip)
    end
    
    RT->>RT: images.Kubeadm()
    RT->>RT: ImagesPreloaded(images)
    
    alt Images already preloaded
        RT-->>CC: Return nil (skip)
    end
    
    RT->>Runner: Check "which lz4"
    Runner-->>RT: lz4 path or error
    
    alt lz4 not found
        RT-->>CC: Return ErrISOFeature
    end
    
    RT->>FS: assets.NewFileAsset(tarballPath)
    RT->>Runner: Copy(fileAsset) to /preloaded.tar.lz4
    Note over Runner: Duration metric logged
    
    RT->>Runner: tar --xattrs -I lz4 -C /var -xf /preloaded.tar.lz4
    Note over Runner: Duration metric logged
    
    RT->>Runner: Remove(/preloaded.tar.lz4)
    
    RT->>RT: Restart()
    RT-->>CC: Complete
```

Sources: [pkg/minikube/cruntime/docker.go:604-676](), [pkg/minikube/cruntime/containerd.go:519-578]()

## Runtime-Specific Implementation

Each container runtime implements the `Preload()` method with runtime-specific considerations:

### Docker Runtime

The Docker runtime's preload implementation includes Docker-specific storage management:

**File:** [pkg/minikube/cruntime/docker.go:604-676]()

**Key steps:**
1. Calls `docker.NewStorage(r.Runner)` to manage Docker's reference store
2. Saves the reference store state before extraction: `refStore.Save()`
3. Extracts tarball with extended attributes preserved
4. Updates the reference store after extraction: `refStore.Update()`
5. Restarts Docker daemon: `r.Restart()`

The Docker reference store tracks image metadata and ensures consistency after bulk image loading.

### containerd Runtime

The containerd implementation is simpler since containerd handles image metadata internally:

**File:** [pkg/minikube/cruntime/containerd.go:519-578]()

**Key steps:**
1. Extracts tarball directly to `/var`
2. Restarts containerd: `r.Init.Restart("containerd")`

containerd automatically discovers images in its storage directories upon restart.

### CRI-O Runtime

CRI-O preloading mirrors the containerd approach:

**File:** [pkg/minikube/cruntime/crio.go:418-479]()

**Key steps:**
1. Extracts tarball to `/var`
2. Restarts CRI-O: `r.Init.Restart("crio")`

CRI-O rebuilds its image database from storage on restart.

### Comparison Table

| Runtime | Reference Store Management | Restart Method | Special Handling |
|---------|---------------------------|----------------|------------------|
| Docker | Yes (`docker.NewStorage`) | `r.Restart()` | Store save/update |
| containerd | No (automatic) | `r.Init.Restart("containerd")` | None |
| CRI-O | No (automatic) | `r.Init.Restart("crio")` | None |

Sources: [pkg/minikube/cruntime/docker.go:604-676](), [pkg/minikube/cruntime/containerd.go:519-578](), [pkg/minikube/cruntime/crio.go:418-479]()

## Preload Verification

Before extracting the tarball, minikube verifies whether images are already preloaded to avoid unnecessary work:

### Verification Logic

Each runtime implements an `ImagesPreloaded()` method that checks if all required Kubernetes images are present:

**Docker:**
```mermaid
flowchart TD
    Start["dockerImagesPreloaded(runner, imgs)"]
    Start --> RunCmd["docker images --format '{{.Repository}}:{{.Tag}}'"]
    RunCmd --> Parse["Parse output into map"]
    Parse --> Loop["For each required image"]
    Loop --> Trim["image.TrimDockerIO(img)"]
    Trim --> Check{"Image in map?"}
    Check --> |"Yes"| NextImg["Next image"]
    Check --> |"No"| ReturnFalse["Return false"]
    NextImg --> Loop
    Loop --> |"All found"| ReturnTrue["Return true"]
```

**File:** [pkg/minikube/cruntime/docker.go:678-702]()

The function lists all images with `docker images`, normalizes image names by trimming the `docker.io` prefix, and verifies each required image exists.

**containerd:**
```mermaid
flowchart TD
    Start["containerdImagesPreloaded(runner, imgs)"]
    Start --> RunCmd["crictl images --output json"]
    RunCmd --> Retry["retry.Expo() with backoff"]
    Retry --> Parse["json.Unmarshal into crictlImages"]
    Parse --> Loop["For each required image"]
    Loop --> AddTag["addRepoTagToImageName(img)"]
    AddTag --> Search["Search in jsonImages.Images"]
    Search --> CheckTags{"Tag match found?"}
    CheckTags --> |"Yes"| NextImg["Next image"]
    CheckTags --> |"No"| ReturnFalse["Return false"]
    NextImg --> Loop
    Loop --> |"All found"| ReturnTrue["Return true"]
```

**File:** [pkg/minikube/cruntime/containerd.go:585-629]()

Uses `crictl images` with JSON output and implements retry logic with exponential backoff to handle transient runtime issues.

**CRI-O:**
The CRI-O implementation mirrors containerd's approach, using `crictl` to query images.

**File:** [pkg/minikube/cruntime/crio.go:481-515]()

### Image Name Normalization

A key challenge in verification is handling different image name formats:

| Registry Prefix | Example | Normalized Form |
|----------------|---------|-----------------|
| None | `kube-apiserver:v1.26.3` | `kube-apiserver:v1.26.3` |
| `docker.io` | `docker.io/library/pause:3.9` | `pause:3.9` |
| `registry.k8s.io` | `registry.k8s.io/kube-apiserver:v1.26.3` | `registry.k8s.io/kube-apiserver:v1.26.3` |

The `image.TrimDockerIO()` function handles normalization to ensure consistent matching.

Sources: [pkg/minikube/cruntime/docker.go:678-702](), [pkg/minikube/cruntime/containerd.go:585-629](), [pkg/minikube/cruntime/crio.go:481-515]()

## Storage and Cache Location

Preload tarballs are stored in the minikube cache directory under a dedicated subdirectory:

```
$MINIKUBE_HOME/.minikube/cache/preloaded-tarball/
```

### Directory Structure

```mermaid
graph TD
    MiniPath["$MINIKUBE_HOME/.minikube"]
    MiniPath --> Cache["cache/"]
    
    Cache --> PreloadTarball["preloaded-tarball/"]
    
    PreloadTarball --> Tarball1["preloaded-images-k8s-v19-v1.26.3-docker-overlay2-amd64.tar.lz4"]
    PreloadTarball --> Tarball2["preloaded-images-k8s-v19-v1.26.3-containerd-overlay2-amd64.tar.lz4"]
    PreloadTarball --> Checksum1["preloaded-images-k8s-v19-v1.26.3-docker-overlay2-amd64.tar.lz4.checksum"]
    PreloadTarball --> Checksum2["preloaded-images-k8s-v19-v1.26.3-containerd-overlay2-amd64.tar.lz4.checksum"]
```

### Checksum Files

Each tarball has an associated `.checksum` file containing the MD5 hash for integrity verification. These checksums are obtained from Google Cloud Storage metadata during download.

**Functions:**
- `download.TarballPath()` - Returns the local path for a tarball
- `download.PreloadExists()` - Checks if a tarball exists for given parameters
- `download.Preload()` - Downloads the tarball if not present

Sources: [pkg/minikube/download/preload.go:76-78](), [pkg/minikube/download/preload.go:86-88]()

## Extraction Details

The extraction process uses specific tar options to preserve filesystem attributes:

```bash
sudo tar --xattrs --xattrs-include security.capability -I lz4 -C /var -xf /preloaded.tar.lz4
```

**Options explained:**
- `--xattrs` - Preserve extended attributes
- `--xattrs-include security.capability` - Specifically preserve security capabilities (required for some Kubernetes binaries)
- `-I lz4` - Use lz4 for decompression
- `-C /var` - Extract to `/var` directory (where container runtimes store images)
- `-xf` - Extract from file

The `/var` directory typically contains:
- `/var/lib/docker/` - Docker storage
- `/var/lib/containerd/` - containerd storage  
- `/var/lib/containers/` - CRI-O/Podman storage

After extraction, the runtime's restart causes it to discover and register the newly available images.

Sources: [pkg/minikube/cruntime/docker.go:658-660](), [pkg/minikube/cruntime/containerd.go:567-569]()

## Performance Metrics

The preload process logs timing information to help diagnose performance issues:

```mermaid
flowchart LR
    Start["Start Timer"] --> CopyTarball["Copy Tarball"]
    CopyTarball --> LogCopy["Log: 'took Xs to copy over tarball'"]
    LogCopy --> StartExtract["Start Timer"]
    StartExtract --> Extract["Extract Tarball"]
    Extract --> LogExtract["Log: 'took Xs to extract the tarball'"]
    LogExtract --> End["Complete"]
```

**Logged metrics:**
1. **Copy duration** - Time to transfer tarball from host to VM
2. **Extraction duration** - Time to decompress and extract tarball

These metrics appear in the minikube logs and help identify bottlenecks:
- Slow copy may indicate network/disk I/O issues
- Slow extraction may indicate CPU constraints or disk performance

Sources: [pkg/minikube/cruntime/docker.go:655-656](), [pkg/minikube/cruntime/containerd.go:563-570]()

## Error Handling

### Missing lz4 Binary

If the `lz4` decompression utility is not available in the VM image, preloading fails with `ErrISOFeature`:

```go
c := exec.Command("which", "lz4")
if _, err := r.Runner.RunCmd(c); err != nil {
    return NewErrISOFeature("lz4")
}
```

This error indicates the base image needs to be updated to include lz4 support.

**File:** [pkg/minikube/cruntime/docker.go:635-638]()

### Tarball Not Available

If `download.PreloadExists()` returns false, the `Preload()` method returns nil and cluster startup continues with standard image pulling. This is not treated as an error since preloading is an optimization, not a requirement.

**File:** [pkg/minikube/cruntime/docker.go:609-611]()

### Images Already Preloaded

If `ImagesPreloaded()` returns true, the preload process skips extraction and returns early. This prevents redundant work on subsequent cluster starts.

**File:** [pkg/minikube/cruntime/docker.go:620-623]()

Sources: [pkg/minikube/cruntime/docker.go:604-676](), [pkg/minikube/cruntime/containerd.go:519-578]()

## Integration with Cluster Startup

The preload system integrates into the cluster provisioning workflow:

```mermaid
flowchart TD
    Start["Cluster Provisioning Begins"]
    Start --> ConfigRuntime["Configure Container Runtime"]
    ConfigRuntime --> EnableRuntime["Runtime.Enable()"]
    EnableRuntime --> CallPreload["Runtime.Preload(ClusterConfig)"]
    
    CallPreload --> PreloadLogic["Execute preload logic"]
    PreloadLogic --> |"Success or Skip"| BootstrapK8s["Bootstrap Kubernetes"]
    PreloadLogic --> |"Error"| HandleError["Handle Error"]
    
    BootstrapK8s --> PullRemaining["Pull any missing images"]
    PullRemaining --> Complete["Cluster Ready"]
    
    HandleError --> |"Continue anyway"| BootstrapK8s
```

The preload happens before Kubernetes bootstrapping begins, ensuring images are available when kubeadm needs them. If preloading fails or is skipped, the standard image pull mechanisms take over.

Sources: [pkg/minikube/cruntime/docker.go:604-676](), [pkg/minikube/machine/cache_images.go:78-127]()

## Disabling Preloading

Preloading can be disabled using the `--preload=false` flag:

```bash
minikube start --preload=false
```

This forces minikube to pull images individually during cluster startup, which is useful for:
- Testing image pull functionality
- Working with custom image repositories
- Debugging image-related issues
- Forcing the latest image versions to be pulled

When disabled, `download.PreloadExists()` returns false and the `Preload()` method returns early without attempting extraction.

## Implementation Components

The following key components implement preloading and download-only mode:

1. **Preload Manager**: Handles downloading and verification of preloaded tarballs
   - `PreloadExists()` - Checks if a preload exists
   - `Preload()` - Downloads and caches the preload

2. **Cache Manager**: Handles caching and loading of images and binaries
   - `beginCacheKubernetesImages()` - Starts background caching of Kubernetes images
   - `CacheBinariesForBootstrapper()` - Caches Kubernetes binaries
   - `CacheKubectlBinary()` - Caches kubectl binary

3. **Download Functions**: Utilities for downloading resources
   - `download()` - Generic download function with locking
   - `Binary()` - Downloads and caches a specific binary
   - `ImageToCache()` - Downloads and caches a container image

4. **Download-Only Handler**: Orchestrates the download-only workflow
   - `handleDownloadOnly()` - Implements the download-only workflow

Sources: [pkg/minikube/node/cache.go:52-72](), [pkg/minikube/node/cache.go:74-97](), [pkg/minikube/download/preload.go:122-154](), [pkg/minikube/download/preload.go:158-219]()

## Summary

Preloading and download-only mode are powerful features that optimize minikube's performance and enable offline usage. Preloading reduces startup time by using cached image tarballs, while download-only mode helps prepare for offline environments by downloading all necessary resources beforehand.

These features use a sophisticated caching system with file locking, checksumming, and architecture-specific organization to ensure reliability and performance across different environments.

---

# Page: Service Access and Networking

# Tunneling and Service Access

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



This document explains how minikube provides access to Kubernetes services running inside the cluster, particularly focusing on the `minikube tunnel` command which enables LoadBalancer services to be accessible from the host machine. For information about general networking in minikube, see the Driver Architecture page [Driver Architecture](#3).

## Overview

In Kubernetes, services of type LoadBalancer typically require cloud provider integration to provision an external IP address. In local development environments like minikube, the `tunnel` command creates a network route to services deployed with type LoadBalancer and sets their Ingress to their ClusterIP, making them accessible as if they were exposed by a cloud provider's load balancer.

```mermaid
graph TD
    subgraph "Host Machine"
        User["User Application"]
        TunnelProcess["minikube tunnel process"]
    end
    
    subgraph "Minikube Cluster"
        LBService["LoadBalancer Service"]
        ClusterIP["ClusterIP Service"]
        Pods["Application Pods"]
    end
    
    User -->|"Access http://127.0.0.1:port"| TunnelProcess
    TunnelProcess -->|"SSH tunnel"| LBService
    LBService -->|"Route to"| ClusterIP
    ClusterIP -->|"Load balance to"| Pods
    
    style User fill:#f9f9f9
    style TunnelProcess fill:#f9f9f9
    style LBService fill:#f9f9f9
    style ClusterIP fill:#f9f9f9
    style Pods fill:#f9f9f9
```

Sources: [cmd/minikube/cmd/tunnel.go:51-55]()

## How Tunneling Works

The tunnel command creates a separate, long-running process that establishes network connectivity between your host and the minikube VM/container. This process must keep running in the terminal for the tunnel to work.

### Tunnel Implementation by Driver

Minikube uses different tunneling approaches depending on the driver:

```mermaid
flowchart TD
    Start["minikube tunnel"] --> DriverCheck{"What driver?"}
    
    DriverCheck -->|"Docker/Podman \nor Port Forward needed"| KIC["KIC SSH Tunnel"]
    DriverCheck -->|"VM Driver"| VMTunnel["Standard VM Tunnel"]
    
    KIC --> SSHPortForward["SSH Port-forwarding to services"]
    VMTunnel --> RouteSetup["Setup network routes"]
    
    SSHPortForward --> PatchService["Patch services with 127.0.0.1"]
    RouteSetup --> PatchService
    
    style Start fill:#f9f9f9
    style DriverCheck fill:#f9f9f9
    style KIC fill:#f9f9f9
    style VMTunnel fill:#f9f9f9
    style SSHPortForward fill:#f9f9f9
    style RouteSetup fill:#f9f9f9
    style PatchService fill:#f9f9f9
```

Sources: [cmd/minikube/cmd/tunnel.go:99-114](), [pkg/minikube/tunnel/kic/ssh_tunnel.go:33-47]()

### Tunnel Command Flow

When you run `minikube tunnel`, the following happens:

1. A lock is acquired to ensure only one tunnel process runs per profile
2. The command establishes a connection to the Kubernetes API server
3. For KIC drivers (Docker/Podman) or environments requiring port forwarding:
   - Creates SSH tunnel connections to forward ports
4. For VM-based drivers (VirtualBox, HyperKit, etc.):
   - Sets up network routes to the VM
5. Continuously monitors for new LoadBalancer services and Ingresses
6. Patches LoadBalancer services to assign them a routable IP address (usually 127.0.0.1)

Sources: [cmd/minikube/cmd/tunnel.go:52-122](), [test/integration/main_test.go:198-202]()

## SSH Tunneling for KIC Drivers

For Docker, Podman, or environments requiring port forwarding, minikube uses SSH tunneling to make services accessible.

```mermaid
classDiagram
    class SSHTunnel {
        ctx context.Context
        sshPort string
        sshKey string
        bindAddress string
        v1Core typed_core.CoreV1Interface
        v1Networking typed_networking.NetworkingV1Interface
        LoadBalancerEmulator tunnel.LoadBalancerEmulator
        conns map[string]*sshConn
        connsToStop map[string]*sshConn
        Start() error
    }
    
    class sshConn {
        name string
        service string
        cmd *exec.Cmd
        ports []int
        activeConn bool
        suppressStdOut bool
        startAndWait() error
        stop() error
    }
    
    SSHTunnel "1" --> "*" sshConn : manages
    
    style SSHTunnel fill:#f9f9f9
    style sshConn fill:#f9f9f9
```

The `SSHTunnel` implementation:

1. Continuously polls for services of type LoadBalancer and Ingress resources
2. For each discovered resource, creates an SSH connection that forwards ports
3. For LoadBalancer services, patches the service to set its external IP to 127.0.0.1
4. For Ingress resources, forwards ports 80 and 443 to enable HTTP/HTTPS access
5. Monitors for changes, creating new tunnels and stopping old ones as needed

Sources: [pkg/minikube/tunnel/kic/ssh_tunnel.go:35-215](), [pkg/minikube/tunnel/kic/ssh_conn.go:35-211]()

## Tunnel Single Instance Enforcement

Minikube ensures only one tunnel process runs per profile using a file lock mechanism:

```mermaid
sequenceDiagram
    participant User as User
    participant Tunnel as "minikube tunnel"
    participant Lock as "File Lock"
    participant K8s as "Kubernetes API"
    
    User->>Tunnel: Start tunnel
    Tunnel->>Lock: Try to acquire lock
    
    alt Lock is free
        Lock-->>Tunnel: Lock acquired
        Tunnel->>K8s: Create tunnels for services
        Tunnel-->>User: Tunnel started successfully
    else Lock already held
        Lock-->>Tunnel: Lock acquisition failed
        Tunnel-->>User: Error: Another tunnel process is already running
    end
    
    style User fill:#f9f9f9
    style Tunnel fill:#f9f9f9
    style Lock fill:#f9f9f9
    style K8s fill:#f9f9f9
```

Sources: [cmd/minikube/cmd/tunnel.go:134-145](), [test/integration/functional_test_tunnel_test.go:146-197]()

## Handling Privileged Ports

When a LoadBalancer service uses ports below 1024 (privileged ports), special handling is required:

- On Linux and macOS, `sudo` permission is requested to bind to these ports
- On Windows with older OpenSSH clients (before v8.1), access to ports below 1024 may fail
- The user is warned about these cases and informed about required permissions

Sources: [pkg/minikube/tunnel/kic/ssh_conn.go:80-104]()

## Bind Address Support

By default, minikube tunnel will bind to all network interfaces. You can use the `--bind-address` flag to specify which interface the tunnel should be accessible from:

```
minikube tunnel --bind-address=192.168.1.5
```

This is useful for:
- Security (limiting exposure)
- Multi-homed hosts (choosing specific network interfaces)
- Special networking environments

Sources: [cmd/minikube/cmd/tunnel.go:156]()

## DNS Resolution (Experimental)

Minikube tunnel can also optionally provide DNS resolution for cluster services from the host machine on supported platforms:

- Currently supported on macOS with the Hyperkit driver
- Enables using Kubernetes DNS names (like `service.namespace.svc.cluster.local`) from the host
- Not supported when using KIC drivers (Docker/Podman)

Sources: [test/integration/functional_test_tunnel_test.go:305-307](), [test/integration/functional_test_tunnel_test.go:367-370]()

## Example Usage Flow

```mermaid
sequenceDiagram
    participant User as User
    participant Terminal as Terminal
    participant Minikube as Minikube
    participant K8s as Kubernetes
    
    User->>Terminal: kubectl apply -f service.yaml (LoadBalancer)
    Terminal->>K8s: Create LoadBalancer service
    K8s-->>Terminal: Service created (but no external IP)
    
    User->>Terminal: minikube tunnel
    Terminal->>Minikube: Start tunnel process
    Minikube->>K8s: Patch service with external IP
    Terminal-->>User: Tunnel started (process keeps running)
    
    User->>Terminal: curl http://localhost:80
    Terminal->>Minikube: Route traffic through tunnel
    Minikube->>K8s: Forward to LoadBalancer service
    K8s-->>User: Service response
    
    style User fill:#f9f9f9
    style Terminal fill:#f9f9f9
    style Minikube fill:#f9f9f9
    style K8s fill:#f9f9f9
```

Sources: [test/integration/functional_test_tunnel_test.go:124-253]()

## Common Use Cases

The tunnel functionality is particularly useful for:

1. **Local Development with LoadBalancer Services**: Test applications that expect LoadBalancer services without needing a cloud provider
2. **Ingress Testing**: Test Ingress resources locally by accessing them via localhost
3. **Application Integration**: Allow other applications on your host to communicate with services in minikube
4. **CI/CD Pipelines**: Automate testing of services that require LoadBalancer functionality

## Tunnel Cleanup

When minikube tunnel exits, it cleans up:

1. Network routes that were created
2. SSH tunnel processes
3. File locks

You can also explicitly run `minikube tunnel --cleanup` to clean up tunnels created by crashed or improperly terminated processes.

Sources: [cmd/minikube/cmd/tunnel.go:72-77]()

## Limitations and Considerations

1. The tunnel command must be kept running in a terminal window while you need to access LoadBalancer services
2. Requires administrator privileges on Windows and may require sudo on Linux/macOS
3. Different drivers have different tunneling implementations with slight behavior differences
4. The QEMU driver with the builtin network doesn't support tunnel functionality yet

Sources: [cmd/minikube/cmd/tunnel.go:64-70](), [cmd/minikube/cmd/tunnel.go:90-97]()

## Architecture Details

This diagram shows the underlying components and their interactions in the tunnel subsystem:

```mermaid
graph TD
    subgraph "User Interface"
        TunnelCmd["tunnelCmd (cmd/minikube/cmd/tunnel.go)"]
    end
    
    subgraph "Tunnel Core"
        Manager["tunnel.Manager"]
        LBEmulator["LoadBalancerEmulator"]
        Registry["tunnel.Registry"]
    end
    
    subgraph "KIC Implementation"
        SSHTunnel["kic.SSHTunnel"]
        ServiceTunnel["kic.ServiceTunnel"]
        SSHConn["kic.sshConn"]
    end
    
    subgraph "Kubernetes API"
        K8sClient["K8s Client"]
        Services["Services API"]
        Ingresses["Ingresses API"]
    end
    
    TunnelCmd -->|"Creates"| Manager
    TunnelCmd -->|"Creates (for KIC)"| SSHTunnel
    Manager -->|"Uses"| LBEmulator
    Manager -->|"Uses"| Registry
    
    SSHTunnel -->|"Creates"| SSHConn
    SSHTunnel -->|"Uses"| LBEmulator
    ServiceTunnel -->|"Creates"| SSHConn
    
    LBEmulator -->|"Patches"| Services
    SSHTunnel -->|"Watches"| Services
    SSHTunnel -->|"Watches"| Ingresses
    
    Manager -->|"Uses"| K8sClient
    SSHTunnel -->|"Uses"| K8sClient
    
    style TunnelCmd fill:#f9f9f9
    style Manager fill:#f9f9f9
    style LBEmulator fill:#f9f9f9
    style Registry fill:#f9f9f9
    style SSHTunnel fill:#f9f9f9
    style ServiceTunnel fill:#f9f9f9
    style SSHConn fill:#f9f9f9
    style K8sClient fill:#f9f9f9
    style Services fill:#f9f9f9
    style Ingresses fill:#f9f9f9
```

Sources: [cmd/minikube/cmd/tunnel.go:60-62](), [pkg/minikube/tunnel/kic/ssh_tunnel.go:48-61](), [pkg/minikube/tunnel/kic/service_tunnel.go:41-47]()

---

# Page: Build and Release System

# Build and Release System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Makefile](Makefile)
- [cmd/minikube/cmd/start_test.go](cmd/minikube/cmd/start_test.go)
- [deploy/iso/minikube-iso/package/crun-latest/Config.in](deploy/iso/minikube-iso/package/crun-latest/Config.in)
- [deploy/iso/minikube-iso/package/crun-latest/crun-latest.hash](deploy/iso/minikube-iso/package/crun-latest/crun-latest.hash)
- [deploy/iso/minikube-iso/package/crun-latest/crun-latest.mk](deploy/iso/minikube-iso/package/crun-latest/crun-latest.mk)
- [hack/kicbase_version/os-package-list.txt](hack/kicbase_version/os-package-list.txt)
- [pkg/drivers/kic/types.go](pkg/drivers/kic/types.go)
- [pkg/minikube/download/iso.go](pkg/minikube/download/iso.go)
- [site/content/en/docs/commands/start.md](site/content/en/docs/commands/start.md)
- [site/content/en/docs/tutorials/nvidia.md](site/content/en/docs/tutorials/nvidia.md)

</details>



This document explains the Minikube build and release system, which is responsible for compiling Minikube binaries, creating ISO images, managing dependencies, and releasing artifacts. It provides an overview of the build architecture, processes, and instructions for building Minikube components from source.

## Overview of the Build and Release System

Minikube's build and release system is primarily based on a Makefile that orchestrates the various build processes. It supports cross-compilation for 16+ platforms, ISO creation with Buildroot, KIC base image building, and automated release workflows.

### Build System Architecture

```mermaid
flowchart TD
    subgraph "Core Build System"
        MakefileOrch["Makefile
        (2391.09 importance)"]
        BuildTargets["Build Targets
        cross, exotic, retro"]
        BuildEnv["Build Environment
        BUILD_IMAGE, BUILD_DIR"]
        VersionMgmt["Version Management
        VERSION, ISO_VERSION, KIC_VERSION"]
    end

    subgraph "Build Outputs"
        MinikubeBinary["Minikube Binary
        out/minikube-{os}-{arch}"]
        ISOImages["ISO Images
        out/minikube-{arch}.iso"]
        KICBase["KIC Base Image
        gcr.io/k8s-minikube/kicbase-builds"]
        Addons["Addon Components
        storage-provisioner, gvisor-addon"]
        Packages["Distribution Packages
        .deb, .rpm, .exe installer"]
    end

    subgraph "Build Infrastructure"
        DockerBuild["Docker Container Builds
        BUILD_IMAGE=kube-cross"]
        CrossCompile["Cross-Compilation
        GOOS, GOARCH, GOARM"]
        BuildRootISO["Buildroot Integration
        BUILDROOT_BRANCH=2025.02"]
    end

    MakefileOrch --> BuildTargets
    MakefileOrch --> BuildEnv
    MakefileOrch --> VersionMgmt
    
    BuildTargets --> MinikubeBinary
    BuildTargets --> ISOImages
    BuildTargets --> KICBase
    BuildTargets --> Addons
    BuildTargets --> Packages
    
    BuildTargets --> DockerBuild
    BuildTargets --> CrossCompile
    BuildTargets --> BuildRootISO
```

Sources: [Makefile:1-203](), [Makefile:428-436]()

## Makefile Structure and Key Variables

The core of the build system is the Makefile at the repository root, which defines build targets, variables, and rules. Key variables include:

| Variable Category | Examples | Purpose | File Reference |
|-------------------|----------|---------|----------------|
| Version Information | `VERSION_MAJOR=1`, `VERSION_MINOR=37`, `VERSION_BUILD=0` | Define Minikube version numbers | [Makefile:16-20]() |
| Component Versions | `KUBERNETES_VERSION`, `KIC_VERSION`, `GO_VERSION=1.25.5` | Track component versions | [Makefile:22-38]() |
| ISO Configuration | `ISO_VERSION`, `BUILDROOT_BRANCH=2025.02` | Configure ISO build process | [Makefile:27-46]() |
| Docker Images | `BUILD_IMAGE=registry.k8s.io/build-image/kube-cross`, `ISO_BUILD_IMAGE` | Define Docker images for builds | [Makefile:61-63]() |
| Architecture Control | `GOOS`, `GOARCH`, `GOARM=7` | Control target platforms | [Makefile:91-93]() |
| Build Directories | `BUILD_DIR=$(PWD)/out` | Define output directories | [Makefile:95-96]() |
| Build Flags | `MINIKUBE_LDFLAGS`, `MINIKUBE_BUILD_TAGS` | Control linker and build options | [Makefile:129-147]() |

### Key Makefile Variables

```mermaid
flowchart TD
    subgraph "Version Management"
        VersionVars["VERSION_MAJOR=1
        VERSION_MINOR=37
        VERSION_BUILD=0
        VERSION=v1.37.0"]
        
        ComponentVersions["ISO_VERSION=v1.37.0-...
        KIC_VERSION (from pkg/drivers/kic/types.go)
        KUBERNETES_VERSION (from constants)"]
        
        GoVersion["GO_VERSION=1.25.5
        GO_K8S_VERSION_PREFIX=v1.35.0
        GOTOOLCHAIN=go1.25.5"]
    end
    
    subgraph "Build Infrastructure"
        BuildImages["BUILD_IMAGE=kube-cross
        ISO_BUILD_IMAGE=buildroot-image
        REGISTRY=gcr.io/k8s-minikube"]
        
        BuildPaths["BUILD_DIR=$(PWD)/out
        MINIKUBEFILES=./cmd/minikube/
        SOURCE_DIRS=cmd pkg deploy..."]
        
        ArchControl["GOOS (linux/darwin/windows)
        GOARCH (amd64/arm64/arm/...)
        GOARM=7"]
    end
    
    subgraph "Build Configuration"
        LDFlags["MINIKUBE_LDFLAGS
        -X k8s.io/minikube/pkg/version.version
        -X ...isoVersion
        -X ...gitCommitID"]
        
        BuildTags["MINIKUBE_BUILD_TAGS=libvirt_dlopen
        MINIKUBE_INTEGRATION_BUILD_TAGS"]
        
        Commit["COMMIT=git-rev-parse-HEAD
        COMMIT_SHORT=short-hash"]
    end
    
    VersionVars --> MakeTargets["Make Targets"]
    ComponentVersions --> MakeTargets
    GoVersion --> MakeTargets
    BuildImages --> MakeTargets
    BuildPaths --> MakeTargets
    ArchControl --> MakeTargets
    LDFlags --> MakeTargets
    BuildTags --> MakeTargets
    Commit --> MakeTargets
```

Sources: [Makefile:16-165]()

## Building Minikube Binaries

The Makefile provides targets for building the Minikube binary for various platforms and architectures.

### Main Binary Build Process

The main target for building the Minikube binary is `out/minikube$(IS_EXE)`, which compiles the Go source code into an executable:

```mermaid
flowchart TD
    SourceFiles["Source Files
    (Go Code + Assets)"]
    
    BuildTarget["out/minikube$(IS_EXE)
    Build Target"]
    
    DockerBuild["Docker-based Build
    (if BUILD_IN_DOCKER=y)"]
    
    NativeBuild["Native Go Build
    (if BUILD_IN_DOCKER=n)"]
    
    MinikubeBinary["Minikube Binary"]
    
    SourceFiles --> BuildTarget
    BuildTarget --> CheckBuildEnv["Check Build Environment"]
    CheckBuildEnv -->|"In Docker"| DockerBuild
    CheckBuildEnv -->|"Native"| NativeBuild
    DockerBuild --> MinikubeBinary
    NativeBuild --> MinikubeBinary
```

Sources: [Makefile:228-234](), [Makefile:277-284]()

### Cross-Compilation for Multiple Platforms

Minikube supports cross-compilation for 16+ platforms and architectures through specific targets. The build system uses Go's native cross-compilation capabilities combined with Docker-based builds for consistency.

#### Main Cross-Compilation Targets

| Target | Purpose | Output File |
|--------|---------|-------------|
| `minikube-linux-amd64` | Build for Linux x86 64-bit | `out/minikube-linux-amd64` |
| `minikube-linux-arm64` | Build for Linux ARM 64-bit | `out/minikube-linux-arm64` |
| `minikube-darwin-amd64` | Build for macOS x86 64-bit | `out/minikube-darwin-amd64` |
| `minikube-darwin-arm64` | Build for macOS ARM 64-bit | `out/minikube-darwin-arm64` |
| `minikube-windows-amd64.exe` | Build for Windows 64-bit | `out/minikube-windows-amd64.exe` |

#### Aggregate Build Targets

```
cross: minikube-linux-amd64 minikube-darwin-amd64 minikube-windows-amd64.exe
exotic: out/minikube-linux-arm out/minikube-linux-arm64 out/minikube-linux-ppc64le out/minikube-linux-s390x
retro: out/minikube-linux-386 out/minikube-linux-armv6
```

The build process uses pattern rules to generate platform-specific binaries from Go source:

```mermaid
flowchart TD
    SourceFiles["Source Files
    cmd/minikube/*.go
    pkg/**/*.go
    ASSET_FILES"]
    
    PatternRule["Pattern Rule
    out/minikube-%: $(SOURCE_FILES)"]
    
    CheckDocker["Check
    MINIKUBE_BUILD_IN_DOCKER"]
    
    DockerBuild["Docker Build
    docker run BUILD_IMAGE
    /usr/bin/make $@"]
    
    NativeBuild["Native Go Build
    GOOS=... GOARCH=... GOARM=...
    go build -tags ... -ldflags ..."]
    
    OutputBinary["Output Binary
    out/minikube-{os}-{arch}"]
    
    SourceFiles --> PatternRule
    PatternRule --> CheckDocker
    CheckDocker -->|"MINIKUBE_BUILD_IN_DOCKER=y"| DockerBuild
    CheckDocker -->|"MINIKUBE_BUILD_IN_DOCKER=n"| NativeBuild
    DockerBuild --> OutputBinary
    NativeBuild --> OutputBinary
```

Sources: [Makefile:251-271](), [Makefile:428-436]()

## ISO Building Process

The ISO building process creates bootable images for Minikube's VM drivers (KVM, VirtualBox, Hyperkit, etc.). It uses Buildroot to create custom Linux distributions with the necessary container runtime components.

### ISO Build Workflow

```mermaid
flowchart TD
    subgraph "ISO Build Targets"
        ISOTargetAMD64["minikube-iso-amd64
        (x86_64)"]
        ISOTargetARM64["minikube-iso-arm64
        (aarch64)"]
    end
    
    subgraph "Build Preparation"
        CloneBuildroot["Clone Buildroot
        git clone buildroot
        BUILDROOT_BRANCH=2025.02"]
        
        PrepareArch["Prepare Architecture
        iso-prepare-{arch}
        Set VERSION_JSON
        Copy Config.in.tmpl"]
        
        ConfigDefconfig["Load defconfig
        minikube_{arch}_defconfig"]
    end
    
    subgraph "Buildroot Compilation"
        HostPython["Build host-python3"]
        
        BuildComponents["Build All Components
        - Linux kernel
        - Container runtimes
        - System utilities"]
        
        CreateISO["Create ISO Image
        - x86_64: rootfs.iso9660
        - aarch64: boot.iso (EFI)"]
    end
    
    subgraph "Output"
        FinalAMD64["out/minikube-amd64.iso"]
        FinalARM64["out/minikube-arm64.iso"]
    end
    
    ISOTargetAMD64 --> CloneBuildroot
    ISOTargetARM64 --> CloneBuildroot
    CloneBuildroot --> PrepareArch
    PrepareArch --> ConfigDefconfig
    ConfigDefconfig --> HostPython
    HostPython --> BuildComponents
    BuildComponents --> CreateISO
    CreateISO --> FinalAMD64
    CreateISO --> FinalARM64
    
    subgraph "Key ISO Components"
        Docker["docker (28.4.0)"]
        Containerd["containerd"]
        CRIO["CRI-O"]
        Crun["crun (1.23.1)"]
        CNIPlugins["CNI plugins (1.8.0)"]
        AutoPause["auto-pause binary"]
    end
    
    BuildComponents -.includes.-> Docker
    BuildComponents -.includes.-> Containerd
    BuildComponents -.includes.-> CRIO
    BuildComponents -.includes.-> Crun
    BuildComponents -.includes.-> CNIPlugins
    BuildComponents -.includes.-> AutoPause
```

Sources: [Makefile:290-328](), [Makefile:334-341]()

### Buildroot Integration

Minikube uses Buildroot 2025.02 to create the ISO images. The process involves:

1. **Clone Buildroot**: Clone the specific Buildroot branch if not already present
   ```make
   buildroot:
       git clone --depth=1 --branch=$(BUILDROOT_BRANCH) https://github.com/buildroot/buildroot $(BUILD_DIR)/buildroot
   ```

2. **Prepare Architecture-Specific Configuration**: The `iso-prepare-%` target creates version files and copies architecture-specific configurations
   - Creates `version.json` with build information
   - Creates `/etc/VERSION` file in the ISO
   - Copies architecture-specific `Config.in` from templates

3. **Configure Buildroot**: Loads the appropriate defconfig file for the architecture

4. **Build Components**: Compiles all components including the Linux kernel, container runtimes (Docker, containerd, CRI-O), and utilities

5. **Create ISO Image**: 
   - For x86_64: Creates `rootfs.iso9660` (BIOS boot)
   - For aarch64: Creates `boot.iso` (EFI boot)

The build can be performed locally or in a Docker container using `ISO_BUILD_IMAGE`:

```make
out/minikube-%.iso:
    docker run --rm --workdir /mnt --volume $(CURDIR):/mnt:Z \
        --user $(shell id -u):$(shell id -g) --env HOME=/tmp --env IN_DOCKER=1 \
        $(ISO_BUILD_IMAGE) /bin/bash -lc '/usr/bin/make minikube-iso-$*'
```

Sources: [Makefile:303-328](), [Makefile:334-341](), [deploy/iso/minikube-iso/package/crun-latest/crun-latest.mk:1-38]()

## Driver Building

Minikube supports multiple drivers, including KVM and Hyperkit. The build system includes targets for building these drivers.

```mermaid
flowchart TD
    DriversTarget["drivers Target"]
    
    HyperkitDriver["docker-machine-driver-hyperkit
    (macOS Hypervisor)"]
    
    KVMDriver["docker-machine-driver-kvm2
    (Linux KVM)"]
    
    DriversTarget --> HyperkitDriver
    DriversTarget --> KVMDriver
    
    subgraph "Hyperkit Driver Build"
        HyperkitSource["Hyperkit Source"]
        HyperkitBuild["Hyperkit Build (CGO)"]
        HyperkitOut["out/docker-machine-driver-hyperkit"]
    end
    
    HyperkitDriver --> HyperkitSource
    HyperkitSource --> HyperkitBuild
    HyperkitBuild --> HyperkitOut
    
    subgraph "KVM Driver Build"
        KVMSource["KVM Source"]
        KVMBuild["KVM Build"]
        KVMOut["out/docker-machine-driver-kvm2"]
    end
    
    KVMDriver --> KVMSource
    KVMSource --> KVMBuild
    KVMBuild --> KVMOut
```

Sources: [Makefile:364-367](), [Makefile:654-665](), [Makefile:840-845]()

## Addon Management

The build system includes targets for building and managing addons, such as storage provisioners and GVisor.

```mermaid
flowchart TD
    AddonTargets["Addon Build Targets"]
    
    StorageProvisioner["storage-provisioner-image"]
    GVisorAddon["gvisor-addon-image"]
    
    AddonTargets --> StorageProvisioner
    AddonTargets --> GVisorAddon
    
    subgraph "Storage Provisioner"
        SPSource["Storage Provisioner Source"]
        SPBuild["Build Binary"]
        SPDocker["Docker Image Build"]
        SPOut["storage-provisioner Image"]
    end
    
    StorageProvisioner --> SPSource
    SPSource --> SPBuild
    SPBuild --> SPDocker
    SPDocker --> SPOut
    
    subgraph "GVisor Addon"
        GVSource["GVisor Source"]
        GVBuild["Build Binary"]
        GVDocker["Docker Image Build"]
        GVOut["gvisor-addon Image"]
    end
    
    GVisorAddon --> GVSource
    GVSource --> GVBuild
    GVBuild --> GVDocker
    GVDocker --> GVOut
```

Sources: [Makefile:713-718](), [Makefile:800-807](), [Makefile:812-814]()

## KIC Base Image Building

The Kubernetes in Container (KIC) base image is a critical component for Docker and Podman drivers. It's based on Ubuntu Jammy and contains all necessary components to run Kubernetes in a container. The base image version is defined in [pkg/drivers/kic/types.go:27]().

### KIC Base Image Architecture

```mermaid
flowchart TD
    subgraph "KIC Image Configuration"
        KICVersion["KIC_VERSION=v0.0.48-...
        (from pkg/drivers/kic/types.go)"]
        
        BaseImage["BaseImage
        gcr.io/k8s-minikube/kicbase-builds:...
        @sha256:1c173489..."]
        
        FallbackImages["FallbackImages
        docker.io/kicbase/build:..."]
    end
    
    subgraph "KIC Build Targets"
        LocalKICBase["local-kicbase
        Build local dev image"]
        
        LocalKICDebug["local-kicbase-debug
        Point code to local image"]
        
        BuildKICBase["build-kic-base-image
        Multi-arch build"]
        
        PushKICBase["push-kic-base-image
        Push to registries"]
    end
    
    subgraph "Local Development Build"
        KICDockerfile["deploy/kicbase/Dockerfile"]
        
        VersionJSON["VERSION_JSON
        with version info"]
        
        DockerBuild["docker build
        -t local/kicbase:$(KIC_VERSION)"]
        
        LocalTags["Tags:
        local/kicbase:latest
        local/kicbase:$(KIC_VERSION)
        local/kicbase:$(KIC_VERSION)-$(COMMIT_SHORT)"]
    end
    
    subgraph "Production Multi-arch Build"
        DockerBuildx["docker buildx build
        --platform $(KICBASE_ARCH)"]
        
        Architectures["KICBASE_ARCH
        linux/amd64,linux/arm64,
        linux/s390x,linux/arm,linux/ppc64le"]
        
        AutoPausePrebuilt["Build auto-pause
        for all architectures"]
        
        RegistryPush["Push to registries:
        gcr.io/k8s-minikube/kicbase-builds
        kicbase/stable"]
    end
    
    KICVersion --> LocalKICBase
    BaseImage --> BuildKICBase
    
    LocalKICBase --> KICDockerfile
    KICDockerfile --> VersionJSON
    VersionJSON --> DockerBuild
    DockerBuild --> LocalTags
    
    BuildKICBase --> DockerBuildx
    DockerBuildx --> Architectures
    
    PushKICBase --> AutoPausePrebuilt
    AutoPausePrebuilt --> DockerBuildx
    DockerBuildx --> RegistryPush
```

Sources: [Makefile:673-713](), [pkg/drivers/kic/types.go:25-35]()

### KIC Base Image Contents

The KIC base image includes:

| Component | Purpose | Reference |
|-----------|---------|-----------|
| Ubuntu Jammy base | Operating system foundation | [hack/kicbase_version/os-package-list.txt]() |
| Docker | Container runtime | [hack/kicbase_version/os-package-list.txt:39-40]() |
| containerd | Alternative container runtime | [hack/kicbase_version/os-package-list.txt:19]() |
| CRI-O | Kubernetes-native container runtime | [hack/kicbase_version/os-package-list.txt:22]() |
| CNI plugins | Networking plugins | [hack/kicbase_version/os-package-list.txt:20]() |
| crun | Lightweight OCI runtime | [hack/kicbase_version/os-package-list.txt:23]() |
| systemd | Init system | Various packages |

### Local Development Workflow

For local development and testing, use `local-kicbase` target:

```make
local-kicbase:
    touch deploy/kicbase/CHANGELOG
    docker build -f ./deploy/kicbase/Dockerfile \
        -t local/kicbase:$(KIC_VERSION) \
        --build-arg VERSION_JSON=$(VERSION_JSON) \
        --build-arg COMMIT_SHA=${VERSION}-$(COMMIT_NOQUOTES) \
        --cache-from $(KICBASE_IMAGE_GCR) .
    docker tag local/kicbase:$(KIC_VERSION) local/kicbase:latest
```

To point minikube code to use the local image, use `local-kicbase-debug` which modifies [pkg/drivers/kic/types.go]() to reference the local image.

Sources: [Makefile:683-693](), [pkg/drivers/kic/types.go:26-49]()

## Packaging and Distribution

The build system creates multiple distribution package formats for different platforms and package managers.

### Package Types and Targets

```mermaid
flowchart TD
    subgraph "Package Build Targets"
        DebsTarget["debs
        amd64 and arm64"]
        
        RpmsTarget["rpms
        x86_64 packages"]
        
        InstallerTarget["out/minikube-installer.exe
        Windows NSIS installer"]
        
        TarsTarget["cross-tars
        Compressed archives"]
    end
    
    subgraph "DEB Package Creation"
        DebBinary["out/minikube-linux-{arch}"]
        
        DebTemplate["installers/linux/deb/
        minikube_deb_template/"]
        
        DebControl["DEBIAN/control
        sed VERSION, REVISION, ARCH"]
        
        DebBuild["fakeroot dpkg-deb --build"]
        
        DebOutput["out/minikube_$(DEB_VERSION)-$(DEB_REVISION)_{arch}.deb
        Examples:
        - minikube_1.37.0-0_amd64.deb
        - minikube_1.37.0-0_arm64.deb"]
    end
    
    subgraph "RPM Package Creation"
        RpmBinary["out/minikube-linux-{arch}"]
        
        RpmTemplate["installers/linux/rpm/
        minikube_rpm_template/"]
        
        RpmSpec["minikube.spec
        sed VERSION, REVISION"]
        
        RpmBuild["rpmbuild -bb
        --target {arch}"]
        
        RpmOutput["out/minikube-$(RPM_VERSION)-$(RPM_REVISION).{arch}.rpm
        Example: minikube-1.37.0-0.x86_64.rpm"]
    end
    
    subgraph "Windows Installer"
        WinBinary["out/minikube-windows-amd64.exe"]
        
        NSISTemplate["installers/windows/
        minikube.nsi"]
        
        MakeNSIS["makensis
        with VERSION_MAJOR/MINOR/BUILD"]
        
        InstallerOutput["out/minikube-installer.exe"]
    end
    
    DebsTarget --> DebBinary
    DebBinary --> DebTemplate
    DebTemplate --> DebControl
    DebControl --> DebBuild
    DebBuild --> DebOutput
    
    RpmsTarget --> RpmBinary
    RpmBinary --> RpmTemplate
    RpmTemplate --> RpmSpec
    RpmSpec --> RpmBuild
    RpmBuild --> RpmOutput
    
    InstallerTarget --> WinBinary
    WinBinary --> NSISTemplate
    NSISTemplate --> MakeNSIS
    MakeNSIS --> InstallerOutput
```

Sources: [Makefile:545-636]()

### Package Version Management

Minikube uses semantic versioning with special handling for Debian and RPM packages:

- **DEB Version**: Uses `~` instead of `-` for alpha/beta delimiters (e.g., `1.37.0~beta.1`)
  - `DEB_VERSION = $(subst -,~,$(RAW_VERSION))`
  - `DEB_REVISION` for package iteration (default: 0)

- **RPM Version**: Uses same version as DEB
  - `RPM_VERSION = $(DEB_VERSION)`
  - `RPM_REVISION` for package iteration (default: 0)

### Tar Archives

The `cross-tars` target creates compressed archives for distribution:

```make
cross-tars: out/minikube-linux-amd64.tar.gz \
           out/minikube-windows-amd64.tar.gz \
           out/minikube-darwin-amd64.tar.gz
```

Each tar.gz includes the platform-specific binary and generates SHA512 checksums.

Sources: [Makefile:29-34](), [Makefile:610-622]()

## Dependency Management and Version Updates

Minikube has a sophisticated system for managing dependencies and version updates. It uses scripts in the `hack/update` directory to automate the process.

```mermaid
flowchart TD
    UpdateSystem["Update System"]
    
    GolangUpdate["update-golang-version"]
    GolintUpdate["update-golint-version"]
    DependencyUpdates["Other Dependency Updates"]
    
    UpdateSystem --> GolangUpdate
    UpdateSystem --> GolintUpdate
    UpdateSystem --> DependencyUpdates
    
    subgraph "Golang Version Update"
        FetchK8sGo["Fetch Kubernetes Go Version"]
        UpdateMakefile["Update Makefile GO_VERSION"]
        UpdateGoHash["Update go.hash for ISO"]
        UpdateWorkflows["Update GitHub Workflows"]
    end
    
    GolangUpdate --> FetchK8sGo
    FetchK8sGo --> UpdateMakefile
    UpdateMakefile --> UpdateGoHash
    UpdateMakefile --> UpdateWorkflows
    
    subgraph "Component Version Updates"
        CNIUpdate["CNI Plugins Update"]
        ContainerdUpdate["Containerd Update"]
        DockerUpdate["Docker Update"]
        AddonUpdates["Addon Image Updates"]
    end
    
    DependencyUpdates --> CNIUpdate
    DependencyUpdates --> ContainerdUpdate
    DependencyUpdates --> DockerUpdate
    DependencyUpdates --> AddonUpdates
```

Sources: [hack/update/golang_version/update_golang_version.go:17-162](), [hack/update/get_version/get_version.go:17-102]()

### Golang Version Updates

The `update-golang-version` target updates the Go version used for building Minikube. It:

1. Fetches the Go version used by Kubernetes
2. Updates the Makefile's `GO_VERSION` variable
3. Updates the Go hash file used for ISO builds
4. Updates GitHub workflow files

Sources: [hack/update/golang_version/update_golang_version.go:81-151]()

### Component Version Updates

Several scripts in the `hack/update` directory handle updates for different components:

- `update_ubuntu_version.go`: Updates the Ubuntu base image version for KIC
- `update_registry_version.go`: Updates the container registry version
- `update_kubectl_version.go`: Updates the kubectl image version
- And many others for various addons and components

Sources: [hack/update/ubuntu_version/update_ubuntu_version.go:17-64](), [hack/update/registry_version/update_registry_version.go:17-67](), [hack/update/kubectl_version/update_kubectl_version.go:17-66](), [hack/update/kindnetd_version/update_kindnetd_version.go:17-47]()

## Building Minikube from Source

This section provides instructions for building Minikube from source.

### Prerequisites

- Go (version as specified in the Makefile)
- Docker (for containerized builds)
- Make
- Git

### Basic Build

To build the Minikube binary for your current platform:

```bash
make
```

This will create the binary in the `out/` directory.

### Common Build Targets

| Target | Description |
|--------|-------------|
| `minikube-$(GOOS)-$(GOARCH)` | Build for specific OS and architecture |
| `cross` | Build for Linux, macOS, and Windows (amd64) |
| `integration` | Run integration tests |
| `test` | Run unit tests |
| `drivers` | Build hyperkit and kvm2 drivers |
| `minikube-iso-amd64` | Build ISO for amd64 architecture |
| `minikube-iso-arm64` | Build ISO for arm64 architecture |
| `debs` | Build Debian packages |

### Building with Docker

To build in a Docker container (useful for consistent build environments):

```bash
make BUILD_IN_DOCKER=y
```

This will use the appropriate build image specified in the Makefile.

Sources: [Makefile:196-205](), [Makefile:229-230]()

### Building the ISO

To build the Minikube ISO:

```bash
make minikube-iso-amd64  # for x86_64
make minikube-iso-arm64  # for ARM64
```

This will create ISO images in the `out/` directory.

Sources: [Makefile:303-328]()

## Testing the Build

The build system includes targets for testing:

```bash
make test            # Run unit tests
make integration     # Run integration tests
make functional      # Run functional tests
```

The integration tests output logs to `./out/testout_$(COMMIT_SHORT).txt` and can generate HTML reports with `make html_report`.

Sources: [Makefile:376-382](), [Makefile:395-408]()

## Conclusion

The Minikube build system is a comprehensive set of tools and scripts for building, testing, and packaging Minikube. It supports multiple platforms, architectures, and components, making it possible to build Minikube for a wide range of use cases.

The system is primarily based on Make, with support for Docker-based builds to ensure consistency. It includes sophisticated version management and dependency update mechanisms to keep Minikube up-to-date with the latest components.

---

# Page: Makefile Build Orchestration

# Makefile Build Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Makefile](Makefile)
- [cmd/minikube/cmd/start_test.go](cmd/minikube/cmd/start_test.go)
- [deploy/iso/minikube-iso/package/crun-latest/Config.in](deploy/iso/minikube-iso/package/crun-latest/Config.in)
- [deploy/iso/minikube-iso/package/crun-latest/crun-latest.hash](deploy/iso/minikube-iso/package/crun-latest/crun-latest.hash)
- [deploy/iso/minikube-iso/package/crun-latest/crun-latest.mk](deploy/iso/minikube-iso/package/crun-latest/crun-latest.mk)
- [hack/kicbase_version/os-package-list.txt](hack/kicbase_version/os-package-list.txt)
- [pkg/drivers/kic/types.go](pkg/drivers/kic/types.go)
- [pkg/minikube/download/iso.go](pkg/minikube/download/iso.go)
- [site/content/en/docs/commands/start.md](site/content/en/docs/commands/start.md)
- [site/content/en/docs/tutorials/nvidia.md](site/content/en/docs/tutorials/nvidia.md)

</details>



## Purpose and Scope

This document describes the Makefile-based build orchestration system in minikube, which coordinates cross-platform compilation, ISO image creation, container image building, and artifact packaging. The Makefile serves as the central orchestration layer for all build operations, from local development builds to production releases.

For information about ISO image creation specifics, see [ISO Image Building](#8.2). For kicbase container image details, see [kicbase Container Image Building](#8.3). For CI/CD pipeline integration, see [CI/CD Pipeline](#10).

Sources: [Makefile:1-1437]()

## Makefile Structure and Organization

The Makefile is organized into several functional sections totaling over 1400 lines. It defines version variables, build configurations, platform-specific settings, and orchestrates the entire build pipeline.

### Core Variables and Configuration

```makefile
VERSION_MAJOR ?= 1
VERSION_MINOR ?= 37
VERSION_BUILD ?= 0
RAW_VERSION=$(VERSION_MAJOR).$(VERSION_MINOR).$(VERSION_BUILD)
VERSION ?= v$(RAW_VERSION)

KUBERNETES_VERSION ?= $(shell grep -E "DefaultKubernetesVersion =" pkg/minikube/constants/constants.go | cut -d \" -f2)
KIC_VERSION ?= $(shell grep -E "Version =" pkg/drivers/kic/types.go | cut -d \" -f2)
ISO_VERSION ?= v1.37.0-1765965980-22186

GO_VERSION ?= 1.25.5
export GOTOOLCHAIN := go$(GO_VERSION)
```

The version system dynamically extracts values from source code to maintain consistency between the Makefile and code constants.

**Key Configuration Variables:**
- `BUILD_DIR`: Output directory for all artifacts (defaults to `out/`)
- `BUILD_IMAGE`: Docker image used for cross-compilation builds
- `REGISTRY`: Container registry for minikube images (gcr.io/k8s-minikube)
- `MINIKUBE_LDFLAGS`: Linker flags injecting version information
- `MINIKUBE_BUILD_TAGS`: Build tags for conditional compilation

Sources: [Makefile:15-62]()

### Build Environment Detection

```makefile
GOOS ?= $(shell go env GOOS)
GOARCH ?= $(shell go env GOARCH)
BUILD_OS := $(shell uname -s)

ifeq ($(GOOS),windows)
	IS_EXE = .exe
	DIRSEP_ = \\
	DIRSEP = $(strip $(DIRSEP_))
	PATHSEP = ;
else
	DIRSEP = /
	PATHSEP = :
endif
```

The Makefile automatically detects the host operating system and adjusts path separators and executable extensions accordingly.

Sources: [Makefile:91-102](), [Makefile:194-202]()

## Primary Build Targets

### Main Minikube Binary

The primary target builds the minikube binary for the current platform:

```mermaid
graph TB
    SourceFiles["SOURCE_FILES<br/>(Go source files)"]
    AssetFiles["ASSET_FILES<br/>(addons, translations)"]
    GoMod["go.mod"]
    
    BuildTarget["out/minikube$(IS_EXE)"]
    
    BuildInDocker{"MINIKUBE_BUILD_IN_DOCKER<br/>==y?"}
    DockerBuild["Docker container build<br/>using BUILD_IMAGE"]
    LocalBuild["Local go build<br/>with MINIKUBE_BUILD_TAGS"]
    
    Output["out/minikube or<br/>out/minikube.exe"]
    
    SourceFiles --> BuildTarget
    AssetFiles --> BuildTarget
    GoMod --> BuildTarget
    
    BuildTarget --> BuildInDocker
    BuildInDocker -->|Yes| DockerBuild
    BuildInDocker -->|No| LocalBuild
    
    DockerBuild --> Output
    LocalBuild --> Output
```

**Build Command:**
```makefile
out/minikube$(IS_EXE): $(SOURCE_FILES) $(ASSET_FILES) go.mod
ifeq ($(MINIKUBE_BUILD_IN_DOCKER),y)
	$(call DOCKER,$(BUILD_IMAGE),GOOS=$(GOOS) GOARCH=$(GOARCH) GOARM=$(GOARM) /usr/bin/make $@)
else
	go build $(MINIKUBE_GOFLAGS) -tags "$(MINIKUBE_BUILD_TAGS)" -ldflags="$(MINIKUBE_LDFLAGS)" -o $@ k8s.io/minikube/cmd/minikube
endif
```

The target automatically tracks dependencies on all source files and asset files through Make's dependency system.

Sources: [Makefile:215-221]()

### Cross-Compilation Targets

The Makefile supports building for 16 different platform combinations:

| Platform | Architectures | Target Example |
|----------|--------------|----------------|
| Linux | amd64, arm, arm64, ppc64le, s390x, 386, armv6 | `out/minikube-linux-amd64` |
| Darwin | amd64, arm64 | `out/minikube-darwin-amd64` |
| Windows | amd64 | `out/minikube-windows-amd64.exe` |

```makefile
out/minikube-%: $(SOURCE_FILES) $(ASSET_FILES)
ifeq ($(MINIKUBE_BUILD_IN_DOCKER),y)
	$(call DOCKER,$(BUILD_IMAGE),/usr/bin/make $@)
else
	GOOS="$(firstword $(subst -, ,$*))" GOARCH="$(lastword $(subst -, ,$(subst $(IS_EXE), ,$*)))" \
	go build -tags "$(MINIKUBE_BUILD_TAGS)" -ldflags="$(MINIKUBE_LDFLAGS)" -a -o $@ k8s.io/minikube/cmd/minikube
endif
```

The target uses Make pattern rules to extract platform and architecture from the target name (e.g., `linux-amd64` → `GOOS=linux GOARCH=amd64`).

**Convenience Targets:**
```makefile
.PHONY: cross
cross: minikube-linux-amd64 minikube-darwin-amd64 minikube-windows-amd64.exe

.PHONY: exotic
exotic: out/minikube-linux-arm out/minikube-linux-arm64 out/minikube-linux-ppc64le out/minikube-linux-s390x

.PHONY: retro
retro: out/minikube-linux-386 out/minikube-linux-armv6
```

Sources: [Makefile:264-276](), [Makefile:428-435]()

## Build Orchestration Flow

```mermaid
graph TB
    Developer["Developer:<br/>make cross"]
    
    subgraph "Build Process"
        ParseTarget["Parse target name<br/>extract GOOS/GOARCH"]
        CheckDocker{"BUILD_IN_DOCKER<br/>enabled?"}
        
        subgraph "Docker Build Path"
            PullBuildImage["Pull BUILD_IMAGE<br/>registry.k8s.io/build-image/kube-cross"]
            DockerRun["Run build in container<br/>with mounted source"]
            ContainerBuild["Execute go build<br/>inside container"]
        end
        
        subgraph "Local Build Path"
            SetEnv["Set GOOS/GOARCH/GOARM<br/>environment variables"]
            LocalGoBuild["Execute go build<br/>with build tags"]
            InjectLDFlags["Inject version info<br/>via MINIKUBE_LDFLAGS"]
        end
    end
    
    OutputBinary["out/minikube-{GOOS}-{GOARCH}"]
    
    Developer --> ParseTarget
    ParseTarget --> CheckDocker
    
    CheckDocker -->|Yes| PullBuildImage
    PullBuildImage --> DockerRun
    DockerRun --> ContainerBuild
    ContainerBuild --> OutputBinary
    
    CheckDocker -->|No| SetEnv
    SetEnv --> LocalGoBuild
    LocalGoBuild --> InjectLDFlags
    InjectLDFlags --> OutputBinary
```

The build orchestration supports both local and containerized builds, enabling consistent cross-platform compilation regardless of the host environment.

Sources: [Makefile:178-192](), [Makefile:264-271]()

## Version Management and LDFLAGS

### Version Information Injection

The Makefile injects version information at compile time through linker flags:

```makefile
COMMIT_NO := $(shell git rev-parse HEAD 2> /dev/null || true)
COMMIT ?= $(if $(shell git status --porcelain --untracked-files=no),"${COMMIT_NO}-dirty","${COMMIT_NO}")
COMMIT_SHORT = $(shell git rev-parse --short HEAD 2> /dev/null || true)

MINIKUBE_LDFLAGS := -X k8s.io/minikube/pkg/version.version=$(VERSION) \
                     -X k8s.io/minikube/pkg/version.isoVersion=$(ISO_VERSION) \
                     -X k8s.io/minikube/pkg/version.gitCommitID=$(COMMIT) \
                     -X k8s.io/minikube/pkg/version.storageProvisionerVersion=$(STORAGE_PROVISIONER_TAG)
```

This embeds version metadata directly into the binary, making it self-describing.

### Version JSON Output

```makefile
VERSION_JSON := "{\"iso_version\": \"$(ISO_VERSION)\", \"kicbase_version\": \"$(KIC_VERSION)\", \"minikube_version\": \"$(VERSION)\", \"commit\": \"$(COMMIT_NOQUOTES)\"}"
```

This JSON structure is used for:
- ISO rootfs overlay version files
- kicbase image build arguments
- Release artifact metadata

Sources: [Makefile:51-56](), [Makefile:128-130](), [Makefile:165]()

## Test Build Targets

### Integration Test Binaries

The Makefile builds test binaries for integration testing across platforms:

```makefile
out/e2e-%: out/minikube-%
	GOOS="$(firstword $(subst -, ,$*))" GOARCH="$(lastword $(subst -, ,$(subst $(IS_EXE), ,$*)))" \
	go test -ldflags="${MINIKUBE_LDFLAGS}" -c k8s.io/minikube/test/integration --tags="$(MINIKUBE_INTEGRATION_BUILD_TAGS)" -o $@
```

Test binary targets:
- `out/e2e-linux-amd64`: Linux integration test binary
- `out/e2e-darwin-amd64`: macOS integration test binary
- `out/e2e-windows-amd64.exe`: Windows integration test binary

**Integration Test Execution:**
```makefile
.PHONY: integration
integration: out/minikube$(IS_EXE)
	go test -ldflags="${MINIKUBE_LDFLAGS}" -v -test.timeout=90m $(INTEGRATION_TESTS_TO_RUN) \
	  --tags="$(MINIKUBE_INTEGRATION_BUILD_TAGS)" $(TEST_ARGS) 2>&1 | tee "./out/testout_$(COMMIT_SHORT).txt"
```

Sources: [Makefile:277-288](), [Makefile:355-366]()

### Test Report Generation

```makefile
.PHONY: html_report
html_report:
	@go tool test2json -t < "./out/testout_$(COMMIT_SHORT).txt" > "./out/testout_$(COMMIT_SHORT).json"
	@gopogh -in "./out/testout_$(COMMIT_SHORT).json" -out ./out/testout_$(COMMIT_SHORT).html \
	  -name "$(shell git rev-parse --abbrev-ref HEAD)" -repo github.com/kubernetes/minikube/
```

The Makefile integrates with `gopogh` for generating HTML test reports from test output.

Sources: [Makefile:374-392]()

## Package Artifact Generation

### Debian Package Building

```mermaid
graph LR
    MinikubeBinary["out/minikube-linux-{arch}"]
    
    Template["installers/linux/deb/<br/>minikube_deb_template/"]
    TempDir["mktemp -d<br/>DEB_PACKAGING_DIRECTORY"]
    
    Control["DEBIAN/control<br/>with VERSION/REVISION"]
    Binary["usr/bin/minikube"]
    
    FakerootDpkg["fakeroot dpkg-deb<br/>--build"]
    
    DebPackage["out/minikube_VERSION-REVISION_ARCH.deb"]
    
    MinikubeBinary --> TempDir
    Template --> TempDir
    
    TempDir --> Control
    TempDir --> Binary
    
    Control --> FakerootDpkg
    Binary --> FakerootDpkg
    
    FakerootDpkg --> DebPackage
```

**Build Process:**
```makefile
out/minikube_$(DEB_VERSION)-$(DEB_REVISION)_%.deb: out/minikube-linux-%
	$(eval DEB_PACKAGING_DIRECTORY_$*=$(shell mktemp -d --suffix ".minikube_$(DEB_VERSION)-$*-deb"))
	cp -r installers/linux/deb/minikube_deb_template/* $(DEB_PACKAGING_DIRECTORY_$*)/
	chmod 0755 $(DEB_PACKAGING_DIRECTORY_$*)/DEBIAN
	sed -E -i 's/--VERSION--/'$(DEB_VERSION)'/g' $(DEB_PACKAGING_DIRECTORY_$*)/DEBIAN/control
	sed -E -i 's/--REVISION--/'$(DEB_REVISION)'/g' $(DEB_PACKAGING_DIRECTORY_$*)/DEBIAN/control
	sed -E -i 's/--ARCH--/'$*'/g' $(DEB_PACKAGING_DIRECTORY_$*)/DEBIAN/control
	mkdir -p $(DEB_PACKAGING_DIRECTORY_$*)/usr/bin
	cp $< $(DEB_PACKAGING_DIRECTORY_$*)/usr/bin/minikube
	fakeroot dpkg-deb --build $(DEB_PACKAGING_DIRECTORY_$*) $@
	rm -rf $(DEB_PACKAGING_DIRECTORY_$*)
```

The package builder creates a temporary directory structure, populates it with the binary and control files, then uses `fakeroot` and `dpkg-deb` to create the final `.deb` file.

Sources: [Makefile:560-577]()

### RPM Package Building

```makefile
out/minikube-$(RPM_VERSION)-0.%.rpm: out/minikube-linux-%
	$(eval RPM_PACKAGING_DIRECTORY_$*=$(shell mktemp -d --suffix ".minikube_$(RPM_VERSION)-$*-rpm"))
	cp -r installers/linux/rpm/minikube_rpm_template/* $(RPM_PACKAGING_DIRECTORY_$*)/
	sed -E -i 's/--VERSION--/'$(RPM_VERSION)'/g' $(RPM_PACKAGING_DIRECTORY_$*)/minikube.spec
	sed -E -i 's/--REVISION--/'$(RPM_REVISION)'/g' $(RPM_PACKAGING_DIRECTORY_$*)/minikube.spec
	sed -E -i 's|--OUT--|'$(PWD)/out'|g' $(RPM_PACKAGING_DIRECTORY_$*)/minikube.spec
	rpmbuild -bb -D "_rpmdir $(PWD)/out" --target $* $(RPM_PACKAGING_DIRECTORY_$*)/minikube.spec
	@mv out/$*/minikube-$(RPM_VERSION)-$(RPM_REVISION).$*.rpm out/ && rmdir out/$*
	rm -rf $(RPM_PACKAGING_DIRECTORY_$*)
```

RPM building follows a similar pattern using `rpmbuild` with a spec file template.

Sources: [Makefile:585-594]()

### Tarball Archives

```makefile
TAR_TARGETS_linux-amd64   := out/minikube-linux-amd64
TAR_TARGETS_linux-arm64   := out/minikube-linux-arm64
TAR_TARGETS_darwin-amd64  := out/minikube-darwin-amd64 
TAR_TARGETS_darwin-arm64  := out/minikube-darwin-arm64
TAR_TARGETS_windows-amd64 := out/minikube-windows-amd64.exe

out/minikube-%.tar.gz: $$(TAR_TARGETS_$$*)
	tar -cvzf $@ $^

.PHONY: cross-tars
cross-tars: out/minikube-linux-amd64.tar.gz out/minikube-windows-amd64.tar.gz out/minikube-darwin-amd64.tar.gz
	-cd out && $(SHA512SUM) *.tar.gz > SHA512SUM
```

The tarball targets use secondary expansion (`$$*`) to dynamically determine dependencies based on the platform.

Sources: [Makefile:610-622]()

## ISO and Container Image Build Integration

### ISO Build Targets

The Makefile orchestrates ISO building through Buildroot:

```makefile
minikube-iso-%: iso-prepare-% deploy/iso/minikube-iso/board/minikube/%/rootfs-overlay/usr/bin/auto-pause
	$(MAKE) -C $(BUILD_DIR)/buildroot $(BUILDROOT_OPTIONS) O=$(BUILD_DIR)/buildroot/output-$* host-python3
	$(MAKE) -C $(BUILD_DIR)/buildroot $(BUILDROOT_OPTIONS) O=$(BUILD_DIR)/buildroot/output-$*
	if [ "$*" = "aarch64" ]; then \
		mv $(BUILD_DIR)/buildroot/output-aarch64/images/boot.iso $(BUILD_DIR)/minikube-arm64.iso; \
	else \
		mv $(BUILD_DIR)/buildroot/output-x86_64/images/rootfs.iso9660 $(BUILD_DIR)/minikube-amd64.iso; \
	fi;
```

The ISO target chains multiple sub-makes to build the Buildroot-based ISO images. See [ISO Image Building](#8.2) for details.

Sources: [Makefile:293-301]()

### kicbase Image Building

```makefile
.PHONY: local-kicbase
local-kicbase:
	touch deploy/kicbase/CHANGELOG
	docker build -f ./deploy/kicbase/Dockerfile -t local/kicbase:$(KIC_VERSION) \
	  --build-arg VERSION_JSON=$(VERSION_JSON) \
	  --build-arg COMMIT_SHA=${VERSION}-$(COMMIT_NOQUOTES) \
	  --cache-from $(KICBASE_IMAGE_GCR) .
	docker tag local/kicbase:$(KIC_VERSION) local/kicbase:latest
	docker tag local/kicbase:$(KIC_VERSION) local/kicbase:$(KIC_VERSION)-$(COMMIT_SHORT)

.PHONY: push-kic-base-image
push-kic-base-image: docker-multi-arch-build
	./deploy/kicbase/build_auto_pause.sh $(KICBASE_ARCH)
	docker buildx build -f ./deploy/kicbase/Dockerfile --platform $(KICBASE_ARCH) \
	  $(addprefix -t ,$(KICBASE_IMAGE_REGISTRIES)) --push \
	  --build-arg VERSION_JSON=$(VERSION_JSON) \
	  --build-arg COMMIT_SHA=${VERSION}-$(COMMIT_NOQUOTES) \
	  --build-arg PREBUILT_AUTO_PAUSE=true .
```

kicbase images support multi-architecture builds through Docker Buildx. See [kicbase Container Image Building](#8.3) for details.

Sources: [Makefile:683-712]()

## Storage Provisioner Building

The storage provisioner is a separate binary compiled with different LDFLAGS:

```makefile
STORAGE_PROVISIONER_TAG ?= v5
PROVISIONER_LDFLAGS := "-X k8s.io/minikube/pkg/storage.version=$(STORAGE_PROVISIONER_TAG) -s -w -extldflags '-static'"

out/storage-provisioner-%: cmd/storage-provisioner/main.go pkg/storage/storage_provisioner.go
ifeq ($(MINIKUBE_BUILD_IN_DOCKER),y)
	$(call DOCKER,$(BUILD_IMAGE),/usr/bin/make $@)
else
	CGO_ENABLED=0 GOOS=linux GOARCH=$* go build -o $@ -ldflags=$(PROVISIONER_LDFLAGS) cmd/storage-provisioner/main.go
endif

storage-provisioner-image-%: out/storage-provisioner-%
	docker build -t $(REGISTRY)/storage-provisioner-$*:$(STORAGE_PROVISIONER_TAG) \
	  -f deploy/storage-provisioner/Dockerfile --build-arg arch=$* .
```

The provisioner requires static linking and is built as a multi-architecture container image.

Sources: [Makefile:123-126](), [Makefile:652-665]()

## Code Quality and Linting

### Linting Infrastructure

```makefile
GOLINT_VERSION ?= v2.7.2
GOLINT_CONFIG ?= .golangci.min.yaml
GOLINT_OPTIONS = --max-issues-per-linter 0 --max-same-issues 0 \
                 --build-tags "${MINIKUBE_INTEGRATION_BUILD_TAGS}" \
                 --config $(GOLINT_CONFIG) $(GOLINT_VERBOSE)

out/linters/golangci-lint-$(GOLINT_VERSION):
	mkdir -p out/linters
	curl -sfL https://raw.githubusercontent.com/golangci/golangci-lint/master/install.sh | sh -s -- -b out/linters $(GOLINT_VERSION)
	mv out/linters/golangci-lint out/linters/golangci-lint-$(GOLINT_VERSION)

.PHONY: lint
lint: out/linters/golangci-lint-$(GOLINT_VERSION)
	./out/linters/golangci-lint-$(GOLINT_VERSION) run ${GOLINT_OPTIONS} ./...
```

The linter is downloaded and cached in the output directory, pinned to a specific version for reproducibility.

Sources: [Makefile:72-88](), [Makefile:501-525]()

## Release Artifact Orchestration

### Release Upload Targets

```makefile
MINIKUBE_BUCKET ?= minikube/releases
MINIKUBE_UPLOAD_LOCATION := gs://${MINIKUBE_BUCKET}

.PHONY: release-minikube
release-minikube: out/minikube checksum
	gsutil cp out/minikube-$(GOOS)-$(GOARCH) $(MINIKUBE_UPLOAD_LOCATION)/$(MINIKUBE_VERSION)/minikube-$(GOOS)-$(GOARCH)
	gsutil cp out/minikube-$(GOOS)-$(GOARCH).sha256 $(MINIKUBE_UPLOAD_LOCATION)/$(MINIKUBE_VERSION)/minikube-$(GOOS)-$(GOARCH).sha256

.PHONY: release-iso
release-iso: minikube-iso-aarch64 minikube-iso-x86_64 checksum
	gsutil cp out/minikube-amd64.iso gs://$(ISO_BUCKET)/minikube-$(ISO_VERSION)-amd64.iso
	gsutil cp out/minikube-amd64.iso.sha256 gs://$(ISO_BUCKET)/minikube-$(ISO_VERSION)-amd64.iso.sha256
	gsutil cp out/minikube-arm64.iso gs://$(ISO_BUCKET)/minikube-$(ISO_VERSION)-arm64.iso
	gsutil cp out/minikube-arm64.iso.sha256 gs://$(ISO_BUCKET)/minikube-$(ISO_VERSION)-arm64.iso.sha256
```

Release targets upload artifacts to Google Cloud Storage with checksums for verification.

Sources: [Makefile:68-70](), [Makefile:772-777]()

### Checksum Generation

```makefile
.PHONY: checksum
checksum:
	for f in out/minikube-amd64.iso out/minikube-arm64.iso out/minikube-linux-amd64 \
	         out/minikube-linux-arm out/minikube-linux-arm64 out/minikube-linux-ppc64le \
	         out/minikube-linux-s390x out/minikube-darwin-amd64 out/minikube-darwin-arm64 \
	         out/minikube-windows-amd64.exe; do \
		if [ -f "$${f}" ]; then \
			openssl sha256 "$${f}" | awk '{print $$2}' > "$${f}.sha256" ; \
		fi ; \
	done
```

The checksum target generates SHA-256 checksums for all release artifacts.

Sources: [Makefile:449-457]()

## Build Environment: Docker-in-Docker Support

### DOCKER Build Macro

```makefile
# $(call DOCKER, image, command)
define DOCKER
	docker run --rm -e GOCACHE=/app/.cache -e GOPATH=/go -e GOMODCACHE=/app/.modcache -e IN_DOCKER=1 \
	  --user $(shell id -u):$(shell id -g) -w /app -v $(PWD):/app:Z -v $(GOPATH):/go:Z --init $(1) /bin/bash -c '$(2)'
endef
```

The `DOCKER` macro provides a consistent interface for running build commands inside containers, mounting the source directory and Go cache directories.

**Recursion Prevention:**
```makefile
ifeq ($(IN_DOCKER),1)
	MINIKUBE_BUILD_IN_DOCKER=n
endif
```

The Makefile detects when it's already running inside Docker to prevent recursive containerization.

Sources: [Makefile:178-181](), [Makefile:187-192]()

## Build Target Dependency Graph

```mermaid
graph TB
    subgraph "Primary Targets"
        All["all"]
        Cross["cross"]
        Exotic["exotic"]
        Retro["retro"]
    end
    
    subgraph "Platform Binaries"
        LinuxAmd64["out/minikube-linux-amd64"]
        LinuxArm64["out/minikube-linux-arm64"]
        DarwinAmd64["out/minikube-darwin-amd64"]
        DarwinArm64["out/minikube-darwin-arm64"]
        WindowsAmd64["out/minikube-windows-amd64.exe"]
        LinuxArm["out/minikube-linux-arm"]
        LinuxPpc64["out/minikube-linux-ppc64le"]
        Linux386["out/minikube-linux-386"]
    end
    
    subgraph "E2E Test Binaries"
        E2ELinux["out/e2e-linux-amd64"]
        E2EDarwin["out/e2e-darwin-amd64"]
        E2EWindows["out/e2e-windows-amd64.exe"]
    end
    
    subgraph "ISO Images"
        ISOAmd64["out/minikube-amd64.iso"]
        ISOArm64["out/minikube-arm64.iso"]
    end
    
    subgraph "Packages"
        DebAmd64["out/minikube_VERSION-REVISION_amd64.deb"]
        RpmAmd64["out/minikube-VERSION-REVISION.x86_64.rpm"]
        TarLinux["out/minikube-linux-amd64.tar.gz"]
    end
    
    All --> Cross
    All --> Exotic
    All --> Retro
    
    Cross --> LinuxAmd64
    Cross --> DarwinAmd64
    Cross --> WindowsAmd64
    
    Exotic --> LinuxArm
    Exotic --> LinuxArm64
    Exotic --> LinuxPpc64
    
    Retro --> Linux386
    
    LinuxAmd64 --> E2ELinux
    DarwinAmd64 --> E2EDarwin
    WindowsAmd64 --> E2EWindows
    
    LinuxAmd64 --> DebAmd64
    LinuxAmd64 --> RpmAmd64
    LinuxAmd64 --> TarLinux
```

This diagram shows the major dependencies between top-level build targets and the artifacts they produce.

Sources: [Makefile:352-447]()

## Addon and Image Management Targets

### Addon Image Building

```makefile
.PHONY: out/gvisor-addon
out/gvisor-addon:
	GOOS=linux GOARCH=amd64 CGO_ENABLED=0 go build -o $@ cmd/gvisor/gvisor.go

.PHONY: gvisor-addon-image
gvisor-addon-image:
	docker build -t $(REGISTRY)/gvisor-addon:$(GVISOR_TAG) -f deploy/gvisor/Dockerfile .

deploy/addons/auto-pause/auto-pause-hook:
	GOOS=linux CGO_ENABLED=0 go build -a --ldflags '-extldflags "-static"' \
	  -tags netgo -installsuffix netgo -o $@ cmd/auto-pause/auto-pause-hook/main.go \
	  cmd/auto-pause/auto-pause-hook/config.go cmd/auto-pause/auto-pause-hook/certs.go

.PHONY: auto-pause-hook-image
auto-pause-hook-image: deploy/addons/auto-pause/auto-pause-hook
	docker build -t $(REGISTRY)/auto-pause-hook:$(AUTOPAUSE_HOOK_TAG) ./deploy/addons/auto-pause
```

Addon images are built separately with specific tags and pushed to the minikube registry.

Sources: [Makefile:756-839]()

## Multi-Architecture Image Support

```mermaid
graph TB
    subgraph "Multi-Arch Setup"
        QEMU["docker-multi-arch-build:<br/>Install QEMU binaries"]
        Buildx["docker buildx create:<br/>Create multiarch builder"]
    end
    
    subgraph "Architecture Matrix"
        AMD64["linux/amd64"]
        ARM64["linux/arm64"]
        S390X["linux/s390x"]
        ARM["linux/arm"]
        PPC64LE["linux/ppc64le"]
    end
    
    subgraph "Image Build"
        Dockerfile["deploy/kicbase/Dockerfile"]
        BuildArgs["--build-arg VERSION_JSON<br/>--build-arg COMMIT_SHA"]
        BuildxBuild["docker buildx build<br/>--platform KICBASE_ARCH"]
    end
    
    subgraph "Registries"
        GCR["gcr.io/k8s-minikube/kicbase"]
        DockerHub["docker.io/kicbase/stable"]
    end
    
    QEMU --> Buildx
    Buildx --> BuildxBuild
    
    Dockerfile --> BuildxBuild
    BuildArgs --> BuildxBuild
    
    AMD64 --> BuildxBuild
    ARM64 --> BuildxBuild
    S390X --> BuildxBuild
    ARM --> BuildxBuild
    PPC64LE --> BuildxBuild
    
    BuildxBuild --> GCR
    BuildxBuild --> DockerHub
```

**Multi-Architecture Configuration:**
```makefile
KICBASE_ARCH ?= linux/amd64,linux/arm64,linux/s390x,linux/arm,linux/ppc64le

.PHONY: docker-multi-arch-build
docker-multi-arch-build:
	docker run --rm --privileged tonistiigi/binfmt:latest --install all

.PHONY: push-kic-base-image
push-kic-base-image: docker-multi-arch-build
	docker buildx build -f ./deploy/kicbase/Dockerfile --platform $(KICBASE_ARCH) \
	  $(addprefix -t ,$(KICBASE_IMAGE_REGISTRIES)) --push \
	  --build-arg VERSION_JSON=$(VERSION_JSON) \
	  --build-arg COMMIT_SHA=${VERSION}-$(COMMIT_NOQUOTES) \
	  --build-arg PREBUILT_AUTO_PAUSE=true .
```

The multi-arch build system uses QEMU and Docker Buildx to build and push images for all supported architectures simultaneously.

Sources: [Makefile:668-712]()

## Documentation Generation

```makefile
.PHONY: generate-docs
generate-docs: extract out/minikube
	out/minikube generate-docs --path ./site/content/en/docs/commands/ \
	  --test-path ./site/content/en/docs/contrib/tests.en.md \
	  --code-path ./site/content/en/docs/contrib/errorcodes.en.md

.PHONY: extract
extract:
	go run cmd/extract/extract.go
```

The Makefile integrates documentation generation, extracting internationalization strings and generating command documentation directly from the binary.

Sources: [Makefile:398-426]()

## Summary

The minikube Makefile provides a comprehensive build orchestration system with:

- **16 platform targets** for cross-compilation
- **Automated version injection** via LDFLAGS
- **Docker-based reproducible builds** using kube-cross images
- **Package generation** for .deb, .rpm, and .tar.gz formats
- **ISO and container image building** integration
- **Multi-architecture image support** via Docker Buildx
- **Release artifact management** with checksums and GCS upload
- **Code quality enforcement** through linting targets
- **Test binary generation** for integration testing

This orchestration layer enables consistent builds across development, CI, and release workflows while maintaining reproducibility and cross-platform compatibility.

---

# Page: ISO Image Building

# ISO Image Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Makefile](Makefile)
- [cmd/minikube/cmd/start_test.go](cmd/minikube/cmd/start_test.go)
- [deploy/iso/minikube-iso/package/crun-latest/Config.in](deploy/iso/minikube-iso/package/crun-latest/Config.in)
- [deploy/iso/minikube-iso/package/crun-latest/crun-latest.hash](deploy/iso/minikube-iso/package/crun-latest/crun-latest.hash)
- [deploy/iso/minikube-iso/package/crun-latest/crun-latest.mk](deploy/iso/minikube-iso/package/crun-latest/crun-latest.mk)
- [hack/kicbase_version/os-package-list.txt](hack/kicbase_version/os-package-list.txt)
- [pkg/drivers/kic/types.go](pkg/drivers/kic/types.go)
- [pkg/minikube/download/iso.go](pkg/minikube/download/iso.go)
- [site/content/en/docs/commands/start.md](site/content/en/docs/commands/start.md)
- [site/content/en/docs/tutorials/nvidia.md](site/content/en/docs/tutorials/nvidia.md)

</details>



## Purpose and Scope

This page details the Buildroot-based ISO image creation system used by minikube for VM-based drivers. The ISO images contain a minimal Linux operating system with necessary components (kernel, container runtimes, networking tools, etc.) that runs inside VMs created by drivers such as KVM, VirtualBox, Hyperkit, and Hyper-V.

For information about the kicbase container images used by the Docker/Podman drivers, see [kicbase Container Image Building](#8.3). For the overall build system orchestration, see [Makefile Build Orchestration](#8.1).

## Architecture Overview

The ISO building system creates bootable Linux images for two architectures (x86_64 and aarch64) using Buildroot, an embedded Linux build system. These ISOs are distributed via Google Cloud Storage and GitHub releases.

```mermaid
graph TB
    subgraph "Build Inputs"
        BuildrootSrc["Buildroot Source<br/>Branch: 2025.02"]
        MKConfig["Minikube ISO Configuration<br/>deploy/iso/minikube-iso/"]
        ArchConfigs["Architecture Configs<br/>x86_64, aarch64"]
        RootfsOverlay["Rootfs Overlay<br/>Custom files and binaries"]
    end
    
    subgraph "Build Process"
        MakefileTarget["Makefile Targets<br/>minikube-iso-x86_64<br/>minikube-iso-aarch64"]
        ISOPrepare["iso-prepare-ARCH<br/>Generate version files<br/>Copy Config.in.tmpl"]
        BuildrootMake["Buildroot Make<br/>BR2_EXTERNAL configuration"]
        HostTools["Build host-python3<br/>and toolchain"]
    end
    
    subgraph "Output Artifacts"
        AMD64ISO["out/minikube-amd64.iso<br/>rootfs.iso9660 format"]
        ARM64ISO["out/minikube-arm64.iso<br/>boot.iso format (EFI)"]
        Checksums["SHA256 checksums"]
    end
    
    subgraph "Distribution"
        GCS["Google Cloud Storage<br/>gs://minikube/iso/"]
        GitHub["GitHub Releases<br/>/releases/download/"]
        MirrorChina["Aliyun Mirror<br/>(China region)"]
    end
    
    BuildrootSrc --> BuildrootMake
    MKConfig --> ISOPrepare
    ArchConfigs --> ISOPrepare
    RootfsOverlay --> ISOPrepare
    
    MakefileTarget --> ISOPrepare
    ISOPrepare --> BuildrootMake
    BuildrootMake --> HostTools
    HostTools --> AMD64ISO
    HostTools --> ARM64ISO
    AMD64ISO --> Checksums
    ARM64ISO --> Checksums
    
    AMD64ISO --> GCS
    ARM64ISO --> GCS
    Checksums --> GCS
    AMD64ISO --> GitHub
    ARM64ISO --> GitHub
    AMD64ISO --> MirrorChina
    ARM64ISO --> MirrorChina
```

Sources: [Makefile:1-861](), [pkg/minikube/download/iso.go:1-145]()

## Buildroot Configuration

### Base Configuration System

Minikube uses Buildroot 2025.02 with a custom external tree structure located in `deploy/iso/minikube-iso/`. The build process uses the `BR2_EXTERNAL` mechanism to extend Buildroot with minikube-specific configurations and packages.

| Configuration Aspect | Value | Location |
|---------------------|-------|----------|
| Buildroot Version | 2025.02 | [Makefile:46]() |
| External Tree | `deploy/iso/minikube-iso` | [Makefile:48]() |
| Output Directory | `out/buildroot/output-ARCH` | [Makefile:294-295]() |
| Go Version Management | `go.hash` file | [Makefile:47]() |

### Architecture-Specific Configurations

Each architecture has its own defconfig and overlay structure:

```mermaid
graph LR
    subgraph "x86_64 Configuration"
        x86Config["arch/x86_64/<br/>Config.in.tmpl"]
        x86Defconfig["configs/<br/>minikube_x86_64_defconfig"]
        x86Overlay["board/minikube/x86_64/<br/>rootfs-overlay/"]
    end
    
    subgraph "aarch64 Configuration"
        arm64Config["arch/aarch64/<br/>Config.in.tmpl"]
        arm64Defconfig["configs/<br/>minikube_aarch64_defconfig"]
        arm64Overlay["board/minikube/aarch64/<br/>rootfs-overlay/"]
    end
    
    subgraph "Common Components"
        GoHash["go.hash<br/>Go version pinning"]
        Packages["package/*/<br/>Custom packages"]
    end
    
    x86Config --> x86Defconfig
    x86Defconfig --> x86Overlay
    arm64Config --> arm64Defconfig
    arm64Defconfig --> arm64Overlay
    
    GoHash --> x86Defconfig
    GoHash --> arm64Defconfig
    Packages --> x86Overlay
    Packages --> arm64Overlay
```

Sources: [Makefile:303-308]()

### Buildroot Options

The build uses specific Buildroot options passed via environment variables:

```
BR2_EXTERNAL=../../deploy/iso/minikube-iso
GOWORK=off
GO_VERSION=<version from Makefile>
GO_HASH_FILE=<PWD>/deploy/iso/minikube-iso/go.hash
```

Sources: [Makefile:47-48]()

## Build Process Flow

### Step-by-Step Build Sequence

The ISO build process follows a precise sequence of preparation, compilation, and packaging steps:

```mermaid
sequenceDiagram
    participant User
    participant Makefile
    participant Prepare as iso-prepare-ARCH
    participant Buildroot
    participant Output as out/minikube-ARCH.iso
    
    User->>Makefile: make minikube-iso-amd64<br/>or minikube-iso-arm64
    Makefile->>Prepare: Execute iso-prepare-ARCH
    
    Note over Prepare: Create version.json<br/>with VERSION_JSON
    Note over Prepare: Write ISO_VERSION<br/>to /etc/VERSION
    Note over Prepare: Copy Config.in.tmpl<br/>to Config.in
    
    Prepare->>Buildroot: make minikube_ARCH_defconfig
    Buildroot-->>Prepare: Configuration loaded
    
    Makefile->>Buildroot: make host-python3
    Note over Buildroot: Build host tools
    
    Makefile->>Buildroot: make with BR2_EXTERNAL
    Note over Buildroot: Compile kernel<br/>Build packages<br/>Create rootfs
    
    Buildroot->>Output: x86_64: output-x86_64/<br/>images/rootfs.iso9660
    Buildroot->>Output: aarch64: output-aarch64/<br/>images/boot.iso
    
    Output-->>Makefile: Move to out/minikube-ARCH.iso
    Makefile-->>User: Build complete
```

Sources: [Makefile:293-308]()

### Preparation Phase

The `iso-prepare-ARCH` target prepares the build environment:

1. **Version File Generation**: Creates `version.json` with build metadata:
   ```json
   {
     "iso_version": "...",
     "kicbase_version": "...",
     "minikube_version": "...",
     "commit": "..."
   }
   ```

2. **Architecture Selection**: Copies the appropriate `Config.in.tmpl` based on target architecture

3. **Defconfig Loading**: Loads the architecture-specific defconfig

Sources: [Makefile:165](), [Makefile:303-308]()

### Build Execution

The actual build is performed by invoking Buildroot's make system:

| Make Target | Purpose | Output Location |
|------------|---------|----------------|
| `host-python3` | Build Python 3 for host tools | Buildroot output/host |
| `minikube_ARCH_defconfig` | Load configuration | Buildroot .config |
| (default target) | Build entire system | output-ARCH/images/ |

Sources: [Makefile:294-295]()

## Custom Packages

### Package Structure

Minikube includes custom packages in the ISO that aren't part of standard Buildroot. These are located in `deploy/iso/minikube-iso/package/`.

Example package structure for `crun-latest`:

```mermaid
graph TD
    subgraph "Package: crun-latest"
        Config["Config.in<br/>Kconfig definition"]
        Makefile["crun-latest.mk<br/>Build instructions"]
        HashFile["crun-latest.hash<br/>SHA256 checksums"]
    end
    
    subgraph "Build Variables"
        Version["CRUN_LATEST_VERSION<br/>= 1.23.1"]
        Site["CRUN_LATEST_SITE<br/>GitHub releases"]
        Deps["CRUN_LATEST_DEPENDENCIES<br/>host-python3, libcap, etc."]
        Opts["CRUN_LATEST_CONF_OPTS<br/>--enable-seccomp, etc."]
    end
    
    Config --> Makefile
    Makefile --> Version
    Makefile --> Site
    Makefile --> Deps
    Makefile --> Opts
    HashFile --> Makefile
```

Sources: [deploy/iso/minikube-iso/package/crun-latest/crun-latest.mk:1-39](), [deploy/iso/minikube-iso/package/crun-latest/crun-latest.hash:1-20](), [deploy/iso/minikube-iso/package/crun-latest/Config.in:1-9]()

### Package Configuration

The `crun-latest` package demonstrates the pattern used for custom packages:

**Build Configuration** ([deploy/iso/minikube-iso/package/crun-latest/crun-latest.mk:7-12]()):
```makefile
CRUN_LATEST_VERSION = 1.23.1
CRUN_LATEST_COMMIT = d20b23dba05e822b93b82f2f34fd5dada433e0c2
CRUN_LATEST_SITE = https://github.com/containers/crun/releases/download/$(CRUN_LATEST_VERSION)
CRUN_LATEST_LICENSE = GPL-2.0
```

**Conditional Dependencies** ([deploy/iso/minikube-iso/package/crun-latest/crun-latest.mk:18-36]()):
- Enables libcap if available
- Enables libseccomp if available  
- Enables systemd integration if available

Sources: [deploy/iso/minikube-iso/package/crun-latest/crun-latest.mk:1-39]()

## Rootfs Overlay System

### Overlay Structure

The rootfs overlay allows minikube to include custom files and binaries in the ISO. Each architecture has its own overlay directory.

```mermaid
graph TB
    subgraph "Rootfs Overlay Contents"
        VersionJSON["/version.json<br/>Build metadata"]
        ETCVersion["/etc/VERSION<br/>ISO version string"]
        UsrBin["/usr/bin/<br/>Custom binaries"]
        AutoPause["/usr/bin/auto-pause<br/>Auto-pause binary"]
        SystemdUnits["/etc/systemd/<br/>Service definitions"]
        NetworkConfig["/etc/network/<br/>Network configuration"]
    end
    
    subgraph "Build Process Integration"
        MakeTarget["make minikube-iso-ARCH"]
        PrepareStep["iso-prepare-ARCH<br/>writes version files"]
        AutoPauseBuild["Build auto-pause<br/>for target ARCH"]
    end
    
    MakeTarget --> PrepareStep
    MakeTarget --> AutoPauseBuild
    PrepareStep --> VersionJSON
    PrepareStep --> ETCVersion
    AutoPauseBuild --> AutoPause
    
    VersionJSON --> UsrBin
    ETCVersion --> SystemdUnits
    AutoPause --> NetworkConfig
```

Sources: [Makefile:305-306](), [Makefile:820-822]()

### Auto-Pause Binary

A special binary included in the overlay is the auto-pause utility, which is built specifically for the target architecture:

**Build Command** ([Makefile:820-822]()):
```makefile
deploy/iso/minikube-iso/board/minikube/%/rootfs-overlay/usr/bin/auto-pause:
    GOOS=linux GOARCH=$(subst x86_64,amd64,$(subst aarch64,arm64,$*)) \
    go build -o $@ cmd/auto-pause/auto-pause.go
```

This demonstrates the cross-compilation pattern where:
- `x86_64` → `GOARCH=amd64`
- `aarch64` → `GOARCH=arm64`

Sources: [Makefile:820-822]()

## Build Modes

### Docker Container Build (Default)

By default, ISO builds run inside a Docker container to ensure reproducible builds:

```mermaid
flowchart LR
    LocalEnv["Local Environment<br/>IN_DOCKER=0"]
    CheckDocker{"IN_DOCKER<br/>== 1?"}
    UseDocker["Docker Build Mode<br/>ISO_BUILD_IMAGE"]
    DirectBuild["Direct Build Mode<br/>(already in container)"]
    
    LocalEnv --> CheckDocker
    CheckDocker -->|No| UseDocker
    CheckDocker -->|Yes| DirectBuild
    
    UseDocker --> Container["docker run<br/>--workdir /mnt<br/>--volume CURDIR:/mnt"]
    Container --> BuildMake["make minikube-iso-ARCH<br/>inside container"]
    DirectBuild --> BuildMake
```

Sources: [Makefile:334-346]()

**Container Build Command** ([Makefile:338-340]()):
```makefile
docker run --rm --workdir /mnt --volume $(CURDIR):/mnt:Z $(ISO_DOCKER_EXTRA_ARGS) \
    --user $(shell id -u):$(shell id -g) --env HOME=/tmp --env IN_DOCKER=1 \
    $(ISO_BUILD_IMAGE) /bin/bash -lc '/usr/bin/make minikube-iso-$*'
```

### Direct Build Mode

When `IN_DOCKER=1`, the build runs directly using the local Buildroot installation:

Sources: [Makefile:335-336]()

## Configuration Management

### Menuconfig Targets

Developers can interactively configure the ISO using menuconfig targets:

| Target | Purpose | Configuration Type |
|--------|---------|-------------------|
| `iso-menuconfig-ARCH` | Configure Buildroot options | Package selection, toolchain options |
| `linux-menuconfig-ARCH` | Configure Linux kernel | Kernel features, drivers, modules |

**ISO Menuconfig Workflow** ([Makefile:323-326]()):
1. Runs `iso-prepare-ARCH` first
2. Invokes Buildroot menuconfig
3. Saves defconfig back to source tree

**Linux Menuconfig Workflow** ([Makefile:329-332]()):
1. Runs `iso-prepare-ARCH` first  
2. Invokes Linux kernel menuconfig
3. Saves and updates defconfig

Sources: [Makefile:323-332]()

## Architecture Differences

### x86_64 vs aarch64

The two architectures have different boot methods and ISO formats:

| Aspect | x86_64 | aarch64 |
|--------|--------|---------|
| Boot Method | BIOS (not EFI) | EFI only |
| Output Format | `rootfs.iso9660` | `boot.iso` |
| Output Location | `output-x86_64/images/` | `output-aarch64/images/` |
| Final ISO Name | `minikube-amd64.iso` | `minikube-arm64.iso` |
| Boot Support | Legacy BIOS boot | UEFI boot |

**Build Output Handling** ([Makefile:296-301]()):
```makefile
if [ "$*" = "aarch64" ]; then
    mv $(BUILD_DIR)/buildroot/output-aarch64/images/boot.iso $(BUILD_DIR)/minikube-arm64.iso;
else
    mv $(BUILD_DIR)/buildroot/output-x86_64/images/rootfs.iso9660 $(BUILD_DIR)/minikube-amd64.iso;
fi;
```

**Note**: x86_64 uses BIOS rather than EFI due to AppArmor issues with KVM and Gen 2 issues with Hyper-V ([Makefile:296]()).

Sources: [Makefile:293-301]()

## ISO Distribution

### Download Locations

When users start minikube with VM drivers, the ISO is downloaded from multiple mirror locations:

```mermaid
graph TB
    subgraph "Primary Locations"
        GCS["Google Cloud Storage<br/>gs://minikube-builds/iso/"]
        GitHubRel["GitHub Releases<br/>/kubernetes/minikube/releases/"]
    end
    
    subgraph "Regional Mirrors"
        Aliyun["Aliyun OSS<br/>(China mainland)"]
    end
    
    subgraph "Download Logic"
        DefaultURLs["DefaultISOURLs()"]
        TryPrimary["Try primary sources"]
        TryMirror["Try mirror sources"]
        LocalCache["Local cache<br/>~/.minikube/cache/iso/"]
    end
    
    DefaultURLs --> TryPrimary
    TryPrimary --> GCS
    TryPrimary --> GitHubRel
    TryPrimary -->|Failure| TryMirror
    TryMirror --> Aliyun
    
    GCS --> LocalCache
    GitHubRel --> LocalCache
    Aliyun --> LocalCache
```

Sources: [pkg/minikube/download/iso.go:42-51]()

### URL Generation

The `DefaultISOURLs()` function generates prioritized download URLs:

**URL Format** ([pkg/minikube/download/iso.go:44-49]()):
1. `https://storage.googleapis.com/minikube-builds/iso/22186/minikube-{version}-{arch}.iso`
2. `https://github.com/kubernetes/minikube/releases/download/{version}/minikube-{version}-{arch}.iso`
3. `https://kubernetes.oss-cn-hangzhou.aliyuncs.com/minikube/iso/minikube-{version}-{arch}.iso`

### Local Caching

Downloaded ISOs are cached locally to avoid repeated downloads:

**Cache Logic** ([pkg/minikube/download/iso.go:106-144]()):
- Cache directory: determined by `detect.ISOCacheDir()`
- File locking prevents concurrent downloads
- Lock timeout: 10 minutes
- SHA256 checksum verification (optional)

Sources: [pkg/minikube/download/iso.go:84-144]()

## Build Image

### Buildroot Build Container

The `ISO_BUILD_IMAGE` is a Docker container with the necessary build environment:

**Image Configuration** ([Makefile:63]()):
```makefile
ISO_BUILD_IMAGE ?= $(REGISTRY)/buildroot-image
```

**Building the Image** ([Makefile:642-646]()):
```makefile
buildroot-image: $(ISO_BUILD_IMAGE)
$(ISO_BUILD_IMAGE): deploy/iso/minikube-iso/Dockerfile
    docker build $(ISO_DOCKER_EXTRA_ARGS) -t $@ -f $< $(dir $<)
```

### Interactive Build Environment

For debugging and development, an interactive shell target is provided:

**Usage** ([Makefile:343-346]()):
```makefile
iso_in_docker:
    docker run -it --rm --workdir /mnt --volume $(CURDIR):/mnt:Z \
        --user $(shell id -u):$(shell id -g) --env HOME=/tmp --env IN_DOCKER=1 \
        $(ISO_BUILD_IMAGE) /bin/bash
```

Sources: [Makefile:642-646](), [Makefile:343-346]()

## Release Process

### Building Release ISOs

The release process builds ISOs for both architectures:

**Release Target** ([Makefile:772-777]()):
```makefile
release-iso: minikube-iso-aarch64 minikube-iso-x86_64 checksum
    gsutil cp out/minikube-amd64.iso gs://$(ISO_BUCKET)/minikube-$(ISO_VERSION)-amd64.iso
    gsutil cp out/minikube-amd64.iso.sha256 gs://$(ISO_BUCKET)/minikube-$(ISO_VERSION)-amd64.iso.sha256
    gsutil cp out/minikube-arm64.iso gs://$(ISO_BUCKET)/minikube-$(ISO_VERSION)-arm64.iso
    gsutil cp out/minikube-arm64.iso.sha256 gs://$(ISO_BUCKET)/minikube-$(ISO_VERSION)-arm64.iso.sha256
```

### Checksum Generation

Checksums are generated using OpenSSL:

**Checksum Target** ([Makefile:449-457]()):
```makefile
checksum:
    for f in out/minikube-amd64.iso out/minikube-arm64.iso ...; do
        if [ -f "$${f}" ]; then
            openssl sha256 "$${f}" | awk '{print $$2}' > "$${f}.sha256" ;
        fi ;
    done
```

Sources: [Makefile:449-457](), [Makefile:772-777]()

## ISO Version Management

### Version String Format

The ISO version follows a specific format:

**Version Definition** ([Makefile:27]()):
```
ISO_VERSION ?= v1.37.0-1765965980-22186
```

Format: `v{MAJOR}.{MINOR}.{PATCH}-{TIMESTAMP}-{BUILD_ID}`

### Version Verification

The `verify-iso` target checks if the current ISO exists in GCS:

**Verification Target** ([Makefile:537-540]()):
```makefile
verify-iso:
    gsutil stat gs://$(ISO_BUCKET)/minikube-$(ISO_VERSION)-amd64.iso
    gsutil stat gs://$(ISO_BUCKET)/minikube-$(ISO_VERSION)-arm64.iso
```

Sources: [Makefile:27](), [Makefile:537-540]()

## Common Build Issues

### Buildroot Clone

The Buildroot source is cloned on first build:

**Clone Logic** ([Makefile:310-320]()):
- Clones from `https://github.com/buildroot/buildroot`
- Uses depth=1 for shallow clone
- Checks out specific branch (`BUILDROOT_BRANCH`)
- Removes sysdig package (conflicts)
- Copies Go hash file
- Configures git user for commits

### Build Directory

All build artifacts are created in `out/buildroot/`:

| Directory | Contents |
|-----------|----------|
| `out/buildroot/` | Buildroot source tree |
| `out/buildroot/output-x86_64/` | x86_64 build artifacts |
| `out/buildroot/output-aarch64/` | aarch64 build artifacts |
| `out/minikube-amd64.iso` | Final x86_64 ISO |
| `out/minikube-arm64.iso` | Final aarch64 ISO |

Sources: [Makefile:310-320](), [Makefile:294-301]()

## Integration with VM Drivers

### ISO Usage in Drivers

VM drivers (KVM, VirtualBox, Hyperkit, Hyper-V) use the ISO as the boot disk:

**Driver Initialization** (referenced in start command):
- Downloads ISO to local cache
- Mounts as CD-ROM/boot disk in VM
- VM boots from ISO
- ISO contains full OS environment

### Boot Process

When a VM driver uses the ISO:

1. VM firmware loads bootloader from ISO
2. Linux kernel boots from ISO
3. Init system starts (systemd)
4. Container runtime starts (Docker/containerd/CRI-O)
5. Network configuration applies
6. Auto-pause service starts (if configured)
7. Ready for Kubernetes bootstrapping

Sources: [site/content/en/docs/commands/start.md:75]()

---

# Page: kicbase Container Image Building

# kicbase Container Image Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Makefile](Makefile)
- [cmd/minikube/cmd/start_test.go](cmd/minikube/cmd/start_test.go)
- [deploy/iso/minikube-iso/package/crun-latest/Config.in](deploy/iso/minikube-iso/package/crun-latest/Config.in)
- [deploy/iso/minikube-iso/package/crun-latest/crun-latest.hash](deploy/iso/minikube-iso/package/crun-latest/crun-latest.hash)
- [deploy/iso/minikube-iso/package/crun-latest/crun-latest.mk](deploy/iso/minikube-iso/package/crun-latest/crun-latest.mk)
- [hack/kicbase_version/os-package-list.txt](hack/kicbase_version/os-package-list.txt)
- [pkg/drivers/kic/types.go](pkg/drivers/kic/types.go)
- [pkg/minikube/download/iso.go](pkg/minikube/download/iso.go)
- [site/content/en/docs/commands/start.md](site/content/en/docs/commands/start.md)
- [site/content/en/docs/tutorials/nvidia.md](site/content/en/docs/tutorials/nvidia.md)

</details>



## Purpose and Scope

This document explains the build system for the **kicbase container image**, which is the foundational base image used by minikube's KIC (Kubernetes in Container) driver. The kicbase image is a specialized container image that contains all necessary components to run Kubernetes within a Docker or Podman container, including container runtimes, systemd, networking tools, and Kubernetes binaries.

For information about the KIC driver itself and how it uses kicbase, see [KIC (Kubernetes in Container) Driver](#3.2). For the broader build system context, see [Build and Release System](#8).

---

## kicbase Overview

The kicbase image serves as the base operating system environment for minikube clusters running with the Docker or Podman driver. Unlike VM-based drivers that use ISO images, the KIC driver creates containers from this pre-built image that can run Kubernetes clusters.

### Key Characteristics

| Aspect | Details |
|--------|---------|
| Base OS | Ubuntu Jammy (22.04 LTS) |
| Architecture Support | amd64, arm64, s390x, arm, ppc64le |
| Primary Registries | `gcr.io/k8s-minikube/kicbase-builds`, `docker.io/kicbase/build` |
| Version Format | `vX.Y.Z-timestamp-buildnumber` (e.g., `v0.0.48-1765966054-22186`) |
| Size | ~1.5-2GB (varies by architecture) |

### Version Definition

The kicbase version is defined in code and used throughout the system:

```go
// pkg/drivers/kic/types.go:26-35
const (
    Version = "v0.0.48-1765966054-22186"
    baseImageSHA = "1c173489767e6632c410d2554f1a2272f032a423dd528157e201daadfe3c43f0"
    gcrRepo = "gcr.io/k8s-minikube/kicbase-builds"
    dockerhubRepo = "docker.io/kicbase/build"
)
```

**Sources:** [pkg/drivers/kic/types.go:26-35]()

---

## Build System Architecture

```mermaid
graph TB
    subgraph "Version Management"
        TypesGo["pkg/drivers/kic/types.go<br/>Version constant"]
        Makefile["Makefile<br/>KIC_VERSION variable"]
    end
    
    subgraph "Build Inputs"
        Dockerfile["deploy/kicbase/Dockerfile"]
        VersionJSON["VERSION_JSON<br/>iso_version, kicbase_version,<br/>minikube_version, commit"]
        AutoPause["deploy/kicbase/build_auto_pause.sh<br/>Multi-arch auto-pause binary"]
    end
    
    subgraph "Build Targets"
        LocalBuild["make local-kicbase<br/>Single-arch local build"]
        LocalDebug["make local-kicbase-debug<br/>Local build + code update"]
        MultiBuild["make build-kic-base-image<br/>Multi-arch build"]
        PushImage["make push-kic-base-image<br/>Multi-arch build + push"]
    end
    
    subgraph "Build Tools"
        Docker["Docker Buildx<br/>Multi-platform builder"]
        QEMU["QEMU static binaries<br/>Cross-arch emulation"]
    end
    
    subgraph "Output Registries"
        GCR["gcr.io/k8s-minikube/kicbase-builds:VERSION"]
        DockerHub["docker.io/kicbase/stable:VERSION"]
    end
    
    TypesGo --> Makefile
    Makefile --> LocalBuild
    Makefile --> LocalDebug
    Makefile --> MultiBuild
    Makefile --> PushImage
    
    Dockerfile --> LocalBuild
    Dockerfile --> MultiBuild
    Dockerfile --> PushImage
    
    VersionJSON --> Dockerfile
    AutoPause --> PushImage
    
    QEMU --> Docker
    Docker --> MultiBuild
    Docker --> PushImage
    
    LocalBuild --> LocalTag["local/kicbase:VERSION<br/>local/kicbase:latest"]
    MultiBuild --> LocalTag
    PushImage --> GCR
    PushImage --> DockerHub
```

**Sources:** [Makefile:673-712](), [pkg/drivers/kic/types.go:26-35]()

---

## Makefile Build Targets

### Configuration Variables

The Makefile defines key configuration for kicbase builds:

```makefile
# Makefile:673-676
KICBASE_ARCH ?= linux/amd64,linux/arm64,linux/s390x,linux/arm,linux/ppc64le
KICBASE_IMAGE_GCR ?= $(REGISTRY)/kicbase:$(KIC_VERSION)
KICBASE_IMAGE_HUB ?= kicbase/stable:$(KIC_VERSION)
KICBASE_IMAGE_REGISTRIES ?= $(KICBASE_IMAGE_GCR) $(KICBASE_IMAGE_HUB)
```

### Target: `local-kicbase`

Builds a single-architecture kicbase image for local testing.

**Command:**
```bash
make local-kicbase
```

**Implementation:**
```makefile
# Makefile:683-688
.PHONY: local-kicbase
local-kicbase: ## Builds the kicbase image and tags it local/kicbase:latest and local/kicbase:$(KIC_VERSION)-$(COMMIT_SHORT)
	touch deploy/kicbase/CHANGELOG
	docker build -f ./deploy/kicbase/Dockerfile -t local/kicbase:$(KIC_VERSION) --build-arg VERSION_JSON=$(VERSION_JSON) --build-arg COMMIT_SHA=${VERSION}-$(COMMIT_NOQUOTES) --cache-from $(KICBASE_IMAGE_GCR) .
	docker tag local/kicbase:$(KIC_VERSION) local/kicbase:latest
	docker tag local/kicbase:$(KIC_VERSION) local/kicbase:$(KIC_VERSION)-$(COMMIT_SHORT)
```

**Output tags:**
- `local/kicbase:latest`
- `local/kicbase:v0.0.48-1765966054-22186`
- `local/kicbase:v0.0.48-1765966054-22186-abc1234`

**Sources:** [Makefile:683-688]()

### Target: `local-kicbase-debug`

Builds kicbase locally and modifies source code to use the local image.

**Command:**
```bash
make local-kicbase-debug
```

**Implementation:**
```makefile
# Makefile:691-693
.PHONY: local-kicbase-debug
local-kicbase-debug: local-kicbase ## Builds a local kicbase image and switches source code to point to it
	$(SED) 's|Version = .*|Version = \"$(KIC_VERSION)-$(COMMIT_SHORT)\"|;s|baseImageSHA = .*|baseImageSHA = \"\"|;s|gcrRepo = .*|gcrRepo = \"local/kicbase\"|;s|dockerhubRepo = .*|dockerhubRepo = \"local/kicbase\"|' pkg/drivers/kic/types.go
```

This target automatically updates `pkg/drivers/kic/types.go` to point to the local image, enabling testing without pushing to remote registries.

**Sources:** [Makefile:691-693]()

### Target: `build-kic-base-image`

Builds multi-architecture kicbase image without pushing.

**Command:**
```bash
make build-kic-base-image
```

**Implementation:**
```makefile
# Makefile:695-697
.PHONY: build-kic-base-image
build-kic-base-image: docker-multi-arch-build ## Build multi-arch local/kicbase:latest
	docker buildx build -f ./deploy/kicbase/Dockerfile --platform $(KICBASE_ARCH) $(addprefix -t ,$(KICBASE_IMAGE_REGISTRIES)) --build-arg VERSION_JSON=$(VERSION_JSON) --build-arg COMMIT_SHA=${VERSION}-$(COMMIT_NOQUOTES) .
```

**Sources:** [Makefile:695-697]()

### Target: `push-kic-base-image`

Builds and pushes multi-architecture kicbase image to all registries.

**Command:**
```bash
make push-kic-base-image
```

**Implementation:**
```makefile
# Makefile:699-712
.PHONY: push-kic-base-image
push-kic-base-image: docker-multi-arch-build ## Push multi-arch local/kicbase:latest to all remote registries
ifdef AUTOPUSH
	docker login gcr.io/k8s-minikube
	docker login docker.pkg.github.com
	docker login
endif
	$(foreach REG,$(KICBASE_IMAGE_REGISTRIES), \
		@docker pull $(REG) && echo "Image already exist in registry" && exit 1 || echo "Image doesn't exist in registry";)
ifndef CIBUILD
	$(call user_confirm, 'Are you sure you want to push $(KICBASE_IMAGE_REGISTRIES) ?')
endif
	./deploy/kicbase/build_auto_pause.sh $(KICBASE_ARCH)
	docker buildx build -f ./deploy/kicbase/Dockerfile --platform $(KICBASE_ARCH) $(addprefix -t ,$(KICBASE_IMAGE_REGISTRIES)) --push --build-arg VERSION_JSON=$(VERSION_JSON) --build-arg COMMIT_SHA=${VERSION}-$(COMMIT_NOQUOTES) --build-arg PREBUILT_AUTO_PAUSE=true .
```

**Key features:**
- Verifies image doesn't already exist in registries
- Requires user confirmation (unless `CIBUILD=1`)
- Builds auto-pause binary for all architectures
- Pushes to both GCR and Docker Hub simultaneously

**Sources:** [Makefile:699-712]()

---

## Multi-Architecture Build Flow

```mermaid
graph LR
    subgraph "Prerequisites"
        QEMU["docker-multi-arch-build target<br/>Install QEMU binaries"]
    end
    
    subgraph "Build Process"
        Buildx["Docker Buildx<br/>Multi-platform builder"]
        BuildArch1["Build linux/amd64"]
        BuildArch2["Build linux/arm64"]
        BuildArch3["Build linux/s390x"]
        BuildArch4["Build linux/arm"]
        BuildArch5["Build linux/ppc64le"]
    end
    
    subgraph "Manifest Creation"
        Manifest["Docker Manifest<br/>Multi-arch image index"]
    end
    
    subgraph "Registries"
        GCR["gcr.io/k8s-minikube/<br/>kicbase-builds:VERSION"]
        Hub["docker.io/kicbase/<br/>stable:VERSION"]
    end
    
    QEMU --> Buildx
    Buildx --> BuildArch1
    Buildx --> BuildArch2
    Buildx --> BuildArch3
    Buildx --> BuildArch4
    Buildx --> BuildArch5
    
    BuildArch1 --> Manifest
    BuildArch2 --> Manifest
    BuildArch3 --> Manifest
    BuildArch4 --> Manifest
    BuildArch5 --> Manifest
    
    Manifest --> GCR
    Manifest --> Hub
```

### QEMU Setup

Multi-architecture builds require QEMU emulation:

```makefile
# Makefile:668-671
.PHONY: docker-multi-arch-build
docker-multi-arch-build:
	# installs QEMU static binaries to allow docker multi-arch build
	docker run --rm --privileged tonistiigi/binfmt:latest --install all
```

This enables building ARM, PowerPC, and s390x images on x86_64 hosts.

**Sources:** [Makefile:668-671](), [Makefile:673]()

---

## Image Contents and Dependencies

The kicbase image contains a complete Ubuntu-based environment with all components needed to run Kubernetes:

### Core System Components

| Component | Purpose | Package List Reference |
|-----------|---------|----------------------|
| systemd | Init system and service management | Required for kubelet, containerd, docker |
| Container Runtimes | docker, containerd, cri-o | Pre-installed and configured |
| Networking | iptables, ebtables, conntrack, CNI plugins | Kubernetes networking requirements |
| Build Tools | gcc, make, pkg-config | For compiling kernel modules if needed |

### Container Runtime Versions

Based on the package list, kicbase includes:

```
docker-ce: 5:29.1.3-1~debian.12~bookworm
containerd.io: 2.2.0-2~debian.12~bookworm
cri-o: 1.34.3-1.1
crun: 1.8.1-1+deb12u1
```

**Sources:** [hack/kicbase_version/os-package-list.txt:39-40](), [hack/kicbase_version/os-package-list.txt:19](), [hack/kicbase_version/os-package-list.txt:22-23]()

### Container Networking Plugins

```
containernetworking-plugins: 1.1.1+ds1-3+b5
```

Includes CNI plugins for pod networking.

**Sources:** [hack/kicbase_version/os-package-list.txt:20]()

### Additional Tools

- **conmon**: OCI container runtime monitor (for CRI-O)
- **catatonit**: Container init process
- **curl, bind9-dnsutils**: Networking utilities
- **ethtool, iproute2**: Network interface management

**Sources:** [hack/kicbase_version/os-package-list.txt:16-17](), [hack/kicbase_version/os-package-list.txt:24](), [hack/kicbase_version/os-package-list.txt:11](), [hack/kicbase_version/os-package-list.txt:44](), [hack/kicbase_version/os-package-list.txt:63]()

---

## Version Management and Tracking

### Version String Format

```
v<major>.<minor>.<patch>-<timestamp>-<buildnumber>
Example: v0.0.48-1765966054-22186
```

### Version Definition Flow

```mermaid
graph TD
    TypesGo["pkg/drivers/kic/types.go<br/>const Version = 'v0.0.48-...'"]
    MakefileExtract["Makefile:23<br/>KIC_VERSION = $(shell grep...)"]
    VersionJSON["VERSION_JSON variable<br/>iso_version, kicbase_version,<br/>minikube_version, commit"]
    DockerBuildArg["Dockerfile build-arg<br/>VERSION_JSON"]
    ImageMetadata["Image metadata<br/>/version.json in container"]
    StartCmd["minikube start --base-image"]
    
    TypesGo --> MakefileExtract
    MakefileExtract --> VersionJSON
    VersionJSON --> DockerBuildArg
    DockerBuildArg --> ImageMetadata
    TypesGo --> StartCmd
```

The `VERSION_JSON` build argument embeds version information into the image:

```makefile
# Makefile:165
VERSION_JSON := "{\"iso_version\": \"$(ISO_VERSION)\", \"kicbase_version\": \"$(KIC_VERSION)\", \"minikube_version\": \"$(VERSION)\", \"commit\": \"$(COMMIT_NOQUOTES)\"}"
```

This JSON is written to `/version.json` inside the kicbase image.

**Sources:** [Makefile:23](), [Makefile:165](), [pkg/drivers/kic/types.go:26-27]()

---

## Image Registry and Distribution

### Primary Registries

kicbase images are distributed through two primary registries:

| Registry | Purpose | Image Path |
|----------|---------|------------|
| Google Container Registry (GCR) | Primary distribution | `gcr.io/k8s-minikube/kicbase-builds:VERSION` |
| Docker Hub | Fallback/mirror | `docker.io/kicbase/stable:VERSION` |

### Image Resolution Strategy

When minikube starts with the KIC driver, it attempts to pull the base image from multiple sources:

```go
// pkg/drivers/kic/types.go:38-49
var (
    BaseImage = fmt.Sprintf("%s:%s@sha256:%s", gcrRepo, Version, baseImageSHA)
    
    FallbackImages = []string{
        fmt.Sprintf("%s:%s@sha256:%s", dockerhubRepo, Version, baseImageSHA),
        fmt.Sprintf("%s:%s", gcrRepo, Version),
        fmt.Sprintf("%s:%s", dockerhubRepo, Version),
    }
)
```

**Resolution order:**
1. GCR with SHA verification
2. Docker Hub with SHA verification
3. GCR with tag only
4. Docker Hub with tag only
5. GitHub releases (as of v1.35.0+)

**Sources:** [pkg/drivers/kic/types.go:38-49]()

### Custom Base Image

Users can override the base image using the `--base-image` flag:

```bash
minikube start --driver=docker --base-image=custom-registry.example.com/kicbase:custom-tag
```

**Sources:** [site/content/en/docs/commands/start.md:30]()

---

## Local Development Workflow

### Typical Development Cycle

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Make as Makefile
    participant Docker as Docker Engine
    participant Code as Source Code
    participant Minikube as minikube binary
    
    Dev->>Make: make local-kicbase-debug
    Make->>Docker: docker build kicbase
    Docker-->>Make: local/kicbase:VERSION-SHA
    Make->>Code: Update pkg/drivers/kic/types.go
    Note over Code: Version = "VERSION-SHA"<br/>gcrRepo = "local/kicbase"
    
    Dev->>Make: make minikube
    Make->>Minikube: Build binary with updated types
    
    Dev->>Minikube: minikube start --driver=docker
    Minikube->>Docker: Pull local/kicbase:VERSION-SHA
    Docker-->>Minikube: Local image (no remote pull)
    
    Minikube->>Docker: Create container from local image
    Note over Docker,Minikube: Test changes in real environment
```

### Step-by-Step Local Development

1. **Make changes to kicbase Dockerfile or dependencies**

2. **Build local kicbase image:**
   ```bash
   make local-kicbase-debug
   ```
   This builds the image and automatically updates source code to use it.

3. **Rebuild minikube binary:**
   ```bash
   make
   ```

4. **Test with local kicbase:**
   ```bash
   minikube delete  # Clean existing cluster
   ./out/minikube start --driver=docker
   ```

5. **Iterate and test:**
   - Make more changes to Dockerfile
   - Re-run `make local-kicbase-debug`
   - Re-run minikube start

6. **Restore for normal use:**
   ```bash
   git checkout pkg/drivers/kic/types.go
   make
   ```

**Sources:** [Makefile:683-693]()

---

## Auto-Pause Integration

The kicbase image includes the auto-pause binary, which is built separately for all architectures before the main image build:

```bash
# deploy/kicbase/build_auto_pause.sh
./deploy/kicbase/build_auto_pause.sh linux/amd64,linux/arm64,linux/s390x,linux/arm,linux/ppc64le
```

This script:
1. Builds the auto-pause binary for each target architecture
2. Places binaries in a location accessible to the Dockerfile
3. Enables the Dockerfile to include the correct binary for each platform

The auto-pause feature allows minikube to pause inactive containers to save resources.

**Sources:** [Makefile:711]()

---

## Release Process

### Pre-Release Steps

1. **Update kicbase version** in `pkg/drivers/kic/types.go`:
   - Increment version
   - Update timestamp
   - Build number increments automatically

2. **Update dependencies** if needed:
   - Docker version
   - containerd version  
   - CRI-O version
   - CNI plugins
   - crun version

### Build and Push

```bash
# With manual confirmation
make push-kic-base-image

# In CI (no confirmation)
CIBUILD=1 make push-kic-base-image
```

### Post-Push Verification

The Makefile includes a safety check to prevent accidental overwrites:

```makefile
# Makefile:706-707
$(foreach REG,$(KICBASE_IMAGE_REGISTRIES), \
    @docker pull $(REG) && echo "Image already exist in registry" && exit 1 || echo "Image doesn't exist in registry";)
```

This fails the build if an image with the same tag already exists in any registry.

**Sources:** [Makefile:699-712]()

---

## Integration with minikube start

When a user runs `minikube start --driver=docker`, the following kicbase-related flow occurs:

```mermaid
graph TD
    StartCmd["minikube start --driver=docker"]
    CheckBase["Check for --base-image flag"]
    DefaultBase["Use BaseImage from types.go"]
    CustomBase["Use custom base image"]
    PullImage["Pull base image<br/>Try BaseImage, then FallbackImages"]
    CacheCheck["Check if image exists locally"]
    CreateContainer["Create container from base image"]
    ConfigureRuntime["Configure container runtime<br/>docker/containerd/cri-o"]
    
    StartCmd --> CheckBase
    CheckBase -->|No flag| DefaultBase
    CheckBase -->|Flag provided| CustomBase
    DefaultBase --> PullImage
    CustomBase --> PullImage
    PullImage --> CacheCheck
    CacheCheck -->|Not cached| PullFromRegistry["Pull from registry"]
    CacheCheck -->|Cached| CreateContainer
    PullFromRegistry --> CreateContainer
    CreateContainer --> ConfigureRuntime
```

The base image is used as the starting point for the minikube container, which then gets additional configuration applied to become a functioning Kubernetes node.

**Sources:** [pkg/drivers/kic/types.go:38-49](), [site/content/en/docs/commands/start.md:30]()

---

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| "Image already exists" error | Attempting to push existing version | Increment version in types.go |
| Multi-arch build fails | QEMU not installed | Run `make docker-multi-arch-build` first |
| Local image not used | Source code not updated | Use `make local-kicbase-debug` instead of `local-kicbase` |
| Pull failures | Network/registry issues | Check FallbackImages are accessible |

### Debug Commands

**Check local kicbase images:**
```bash
docker images | grep kicbase
```

**Inspect image version:**
```bash
docker run --rm local/kicbase:latest cat /version.json
```

**Verify multi-arch manifest:**
```bash
docker manifest inspect gcr.io/k8s-minikube/kicbase-builds:v0.0.48-1765966054-22186
```

**Sources:** [Makefile:683-712](), [pkg/drivers/kic/types.go:26-49]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/content/en/docs/contrib/tests.en.md](site/content/en/docs/contrib/tests.en.md)
- [test/integration/addons_test.go](test/integration/addons_test.go)
- [test/integration/docker_test.go](test/integration/docker_test.go)
- [test/integration/functional_test.go](test/integration/functional_test.go)
- [test/integration/iso_test.go](test/integration/iso_test.go)
- [test/integration/start_stop_delete_test.go](test/integration/start_stop_delete_test.go)
- [test/integration/version_upgrade_test.go](test/integration/version_upgrade_test.go)
- [translations/de.json](translations/de.json)
- [translations/el.json](translations/el.json)
- [translations/es.json](translations/es.json)
- [translations/fr.json](translations/fr.json)
- [translations/id.json](translations/id.json)
- [translations/ja.json](translations/ja.json)
- [translations/ko.json](translations/ko.json)
- [translations/pl.json](translations/pl.json)
- [translations/ru.json](translations/ru.json)
- [translations/strings.txt](translations/strings.txt)
- [translations/zh-CN.json](translations/zh-CN.json)

</details>



This page documents the testing framework used in the Minikube project, covering the test structure, testing utilities, and how integration tests are organized and executed. For information about CI/CD pipelines, see [CI/CD Pipeline](#10).

## Overview of the Testing Framework

Minikube's testing framework is built on Go's standard testing package with additional utilities specifically designed to test Minikube's functionality. The framework enables comprehensive testing of Minikube's features, including cluster lifecycle management, addons, container runtime integration, and various commands.

```mermaid
graph TD
    subgraph "Test Framework Architecture"
        TestSuite["Test Suites"] --> TestHelpers["Test Helpers"]
        TestSuite --> TestTypes["Test Types"]
        TestHelpers --> RunUtilities["Run Utilities"]
        TestHelpers --> WaitUtilities["Wait Utilities"]
        TestHelpers --> CleanupUtilities["Cleanup Utilities"]
        TestTypes --> FunctionalTests["Functional Tests"]
        TestTypes --> AddonTests["Addon Tests"]
        TestTypes --> UpgradeTests["Upgrade Tests"]
        TestTypes --> LifecycleTests["Lifecycle Tests"]
    end
```

Sources: [test/integration/functional_test.go:75-195](), [test/integration/addons_test.go:48-188](), [test/integration/start_stop_delete_test.go:41-179](), [test/integration/version_upgrade_test.go:78-134]()

## Core Test Structure

Minikube tests are organized as integration tests that create real Minikube instances, execute commands, and validate the results. Each test follows a common pattern:

1. Create a unique profile name
2. Set up a test context with timeout
3. Execute Minikube commands
4. Validate the results
5. Clean up resources (delete the profile)

```mermaid
sequenceDiagram
    participant Test as "Test Function"
    participant Profile as "Profile Management"
    participant CMD as "Command Execution"
    participant Validation as "Result Validation"
    participant Cleanup as "Resource Cleanup"
    
    Test->>Profile: Create unique profile
    Test->>Test: Set timeout context
    Test->>CMD: Execute minikube commands
    CMD-->>Test: Return execution results
    Test->>Validation: Validate results
    Validation-->>Test: Validation status
    Test->>Cleanup: Clean up resources
    Note over Test,Cleanup: Defer cleanup to ensure it runs even on test failure
```

Sources: [test/integration/functional_test.go:93-107](), [test/integration/addons_test.go:49-52]()

## Key Testing Utilities

### Run Utilities

The `Run` function is a core component that executes shell commands and captures their output for validation.

```mermaid
classDiagram
    class RunResult {
        +Command() string
        +Output() string
        +Stdout bytes.Buffer
        +Stderr bytes.Buffer
        +ExitCode int
    }
    
    class RunUtilities {
        +Run(t *testing.T, cmd *exec.Cmd) (*RunResult, error)
        +Start(t *testing.T, cmd *exec.Cmd) (*StartSession, error)
        +RunResult
    }
    
    RunUtilities --> RunResult
```

Sources: [test/integration/functional_test.go:207-229](), [test/integration/docker_test.go:51-55]()

### Wait Utilities

Wait functions block test execution until certain conditions are met, such as pods becoming ready or PVCs being bound.

```mermaid
classDiagram
    class WaitUtilities {
        +PodWait(ctx context.Context, t *testing.T, profile string, namespace string, selector string, timeout time.Duration) ([]string, error)
        +PVCWait(ctx context.Context, t *testing.T, profile string, namespace string, name string, timeout time.Duration) error
        +VolumeSnapshotWait(ctx context.Context, t *testing.T, profile string, namespace string, name string, timeout time.Duration) error
    }
```

Sources: [test/integration/functional_test.go:250-256](), [test/integration/addons_test.go:496-497](), [test/integration/addons_test.go:516-518]()

### Cleanup Utilities

Cleanup functions ensure that test resources are properly cleaned up, even if a test fails.

```mermaid
classDiagram
    class CleanupUtilities {
        +Cleanup(t *testing.T, profile string, cancel context.CancelFunc)
        +CleanupWithLogs(t *testing.T, profile string, cancel context.CancelFunc)
        +PostMortemLogs(t *testing.T, profile string)
    }
```

Sources: [test/integration/functional_test.go:106-107](), [test/integration/version_upgrade_test.go:89]()

## Test Categories

### Functional Tests

Functional tests validate individual Minikube commands and features, such as `status`, `dashboard`, `docker-env`, etc.

```
TestFunctional
├── Serial Tests
│   ├── StartWithProxy
│   ├── AuditLog
│   ├── KubeContext
│   └── ...
└── Parallel Tests
    ├── ConfigCmd
    ├── DashboardCmd
    ├── DockerEnv
    └── ...
```

Sources: [test/integration/functional_test.go:75-95](), [test/integration/functional_test.go:109-193]()

### Addon Tests

Addon tests validate that Minikube addons can be enabled, configured, and function as expected.

```
TestAddons
├── PreSetup Tests
│   ├── EnablingAddonOnNonExistingCluster
│   └── DisablingAddonOnNonExistingCluster
├── Serial Tests
│   ├── Volcano
│   └── GCPAuth
└── Parallel Tests
    ├── Registry
    ├── Ingress
    ├── MetricsServer
    └── ...
```

Sources: [test/integration/addons_test.go:48-167]()

### Lifecycle Tests

Lifecycle tests verify Minikube's start, stop, and delete operations with various configurations.

```
TestStartStop
└── Tests for different configurations
    ├── old-k8s-version
    ├── newest-cni
    ├── default-k8s-diff-port
    └── ...
        └── Serial Tests for each configuration
            ├── FirstStart
            ├── DeployApp
            ├── Stop
            ├── SecondStart
            └── ...
```

Sources: [test/integration/start_stop_delete_test.go:41-179]()

### Upgrade Tests

Upgrade tests validate Minikube's version upgrade paths, both for Minikube itself and for Kubernetes.

```
├── TestRunningBinaryUpgrade
├── TestStoppedBinaryUpgrade
├── TestKubernetesUpgrade
└── TestMissingContainerUpgrade
```

Sources: [test/integration/version_upgrade_test.go:78-134](), [test/integration/version_upgrade_test.go:136-207](), [test/integration/version_upgrade_test.go:214-279]()

## Running Tests

### Local Test Execution

Integration tests can be executed locally using Go's testing framework. Tests are controlled through build tags and can be filtered by name.

```
go test -v -tags=integration ./test/integration -run=TestFunctional
```

Each test creates a unique profile to avoid conflicts with other tests. Most tests have built-in timeouts to prevent hanging.

### Common Test Flags

Tests support various flags that control test behavior:

```mermaid
graph LR
    subgraph "Test Flags"
        Cleanup["--cleanup (bool)"]
        StartArgs["--start-args (string)"]
        TestDataDir["--testdata-dir (string)"]
        Parallel["--parallel (bool)"]
    end
```

Sources: [test/integration/functional_test.go:98-100]()

## Test Implementation Patterns

### Validator Functions

Most tests use validator functions that encapsulate specific test logic:

```mermaid
classDiagram
    class validateFunc {
        <<function>>
        +func(context.Context, *testing.T, string)
    }
    
    class Test {
        +Run(name string, fn func(t *testing.T))
    }
    
    Test --> validateFunc: Uses
```

Sources: [test/integration/functional_test.go:65](), [test/integration/functional_test.go:113-126]()

### Test Annotations

Tests use comments prefixed with `docs:` to document the test steps, making it easier to understand test behavior:

```
// docs: Run `minikube status` to get the minikube status
rr, err := Run(t, exec.CommandContext(ctx, Target(), "-p", profile, "status"))
```

Sources: [test/integration/functional_test.go:512-513](), [test/integration/functional_test.go:524-525]()

### Skip Patterns

Tests that are not applicable to certain environments are skipped with descriptive messages:

```
// docs(skip): Skips on `none` driver as image loading is not supported
if NoneDriver() {
    t.Skip("image commands are not available on the none driver")
}
```

Sources: [test/integration/functional_test.go:307-310](), [test/integration/addons_test.go:473-475]()

## Profile Management

Tests create and manage profiles to isolate test environments. Each test gets a unique profile name to avoid conflicts.

```mermaid
graph TD
    subgraph "Profile Management"
        UniqueProfileName["UniqueProfileName(prefix string)"] --> Profile["Test-specific Profile"]
        Profile --> Start["minikube start -p profile"]
        Profile --> Commands["Test Commands"]
        Profile --> Cleanup["Delete Profile"]
    end
```

Sources: [test/integration/functional_test.go:93-94](), [test/integration/addons_test.go:49-52]()

## Practical Examples

### Testing a Minikube Command

```go
func validateStatusCmd(ctx context.Context, t *testing.T, profile string) {
    // Run minikube status
    rr, err := Run(t, exec.CommandContext(ctx, Target(), "-p", profile, "status"))
    if err != nil {
        t.Errorf("failed to run minikube status: %v", err)
    }
    
    // Validate custom format output
    rr, err = Run(t, exec.CommandContext(ctx, Target(), "-p", profile, "status", "-f", "host:{{.Host}},kublet:{{.Kubelet}},apiserver:{{.APIServer}},kubeconfig:{{.Kubeconfig}}"))
    if err != nil {
        t.Errorf("failed with custom format: %v", err)
    }
    
    // Check JSON output format
    rr, err = Run(t, exec.CommandContext(ctx, Target(), "-p", profile, "status", "-o", "json"))
    if err != nil {
        t.Errorf("failed with json output: %v", err)
    }
    
    // Validate JSON structure
    var jsonObject map[string]interface{}
    err = json.Unmarshal(rr.Stdout.Bytes(), &jsonObject)
    if err != nil {
        t.Errorf("failed to decode json: %v", err)
    }
}
```

Sources: [test/integration/functional_test.go:869-911]()

### Testing an Addon

```go
func validateRegistryAddon(ctx context.Context, t *testing.T, profile string) {
    // Wait for registry deployment to stabilize
    client, err := kapi.Client(profile)
    if err != nil {
        t.Fatalf("failed to get Kubernetes client: %v", err)
    }
    
    if err := kapi.WaitForDeploymentToStabilize(client, "kube-system", "registry", Minutes(6)); err != nil {
        t.Errorf("failed waiting for registry deployment: %v", err)
    }
    
    // Wait for registry pods
    if _, err := PodWait(ctx, t, profile, "kube-system", "actual-registry=true", Minutes(6)); err != nil {
        t.Fatalf("failed waiting for registry pod: %v", err)
    }
    
    // Test registry functionality
    rr, err := Run(t, exec.CommandContext(ctx, "kubectl", "--context", profile, "run", "--rm", "registry-test", "--restart=Never", "--image=gcr.io/k8s-minikube/busybox", "-it", "--", "sh", "-c", "wget --spider -S http://registry.kube-system.svc.cluster.local"))
    if err != nil {
        t.Errorf("failed to test registry: %v", err)
    }
}
```

Sources: [test/integration/addons_test.go:308-344]()

## Best Practices

1. **Isolation**: Each test should create and use its own profile to avoid conflicts
2. **Cleanup**: Always clean up resources, even in failure cases, using `defer Cleanup()`
3. **Timeouts**: Set appropriate timeouts to prevent tests from hanging
4. **Validation**: Validate results thoroughly using appropriate assertions
5. **Documentation**: Use `docs:` comments to document test steps
6. **Skip Appropriately**: Skip tests that don't apply to the current environment

Sources: [test/integration/functional_test.go:98-107](), [test/integration/addons_test.go:307-310]()

## Debugging Failed Tests

When tests fail, they generate post-mortem logs to help with diagnosis:

```mermaid
graph TD
    TestFailure["Test Failure"] --> PostMortemLogs["PostMortemLogs(t, profile)"]
    PostMortemLogs --> MinikubeLogs["minikube logs"]
    PostMortemLogs --> KubectlLogs["kubectl logs"]
    PostMortemLogs --> Status["minikube status"]
```

Sources: [test/integration/functional_test.go:233](), [test/integration/addons_test.go:195]()

In most tests, post-mortem logs are automatically captured via `defer PostMortemLogs(t, profile)` statements, ensuring diagnostic information is available even if a test fails.

---

# Page: Integration Test Architecture

# Integration Test Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/integration/addons_test.go](test/integration/addons_test.go)
- [test/integration/docker_test.go](test/integration/docker_test.go)
- [test/integration/functional_test.go](test/integration/functional_test.go)
- [test/integration/iso_test.go](test/integration/iso_test.go)
- [test/integration/start_stop_delete_test.go](test/integration/start_stop_delete_test.go)
- [test/integration/version_upgrade_test.go](test/integration/version_upgrade_test.go)

</details>



## Purpose and Scope

This document describes the architecture and organization of minikube's integration test suite located in `test/integration/`. It covers the test file structure, test matrix dimensions, common patterns, and helper utilities used across all integration tests. For information about how tests are executed and how results are reported, see [Test Execution and Reporting](#9.2). For general testing infrastructure including unit tests, see [Testing Framework](#9).

Integration tests validate minikube's functionality end-to-end by starting real clusters, deploying workloads, and verifying behavior across different driver, runtime, and Kubernetes version combinations.

**Sources:** [test/integration/functional_test.go:1-60](), [test/integration/addons_test.go:1-48]()

---

## Test Organization by Functionality

Integration tests are organized into separate files based on the functionality they test. Each file focuses on a specific domain or feature area, making it easier to maintain and run targeted test suites.

### Test File Categories

| File | Purpose | Key Test Functions |
|------|---------|-------------------|
| `functional_test.go` | Core minikube functionality | `TestFunctional`, `TestFunctionalNewestKubernetes` |
| `addons_test.go` | Addon enablement and configuration | `TestAddons`, validation functions per addon |
| `start_stop_delete_test.go` | Cluster lifecycle operations | `TestStartStop` with multiple K8s versions |
| `version_upgrade_test.go` | Binary and K8s version upgrades | `TestRunningBinaryUpgrade`, `TestKubernetesUpgrade` |
| `docker_test.go` | Docker-specific features | `TestDockerFlags`, `TestDockerEnvContainerd` |
| `iso_test.go` | ISO/base image validation | `TestISOImage` |

```mermaid
graph TB
    IntegrationTests["Integration Test Suite<br/>(test/integration/)"]
    
    IntegrationTests --> Functional["functional_test.go<br/>Core Operations"]
    IntegrationTests --> Addons["addons_test.go<br/>Addon System"]
    IntegrationTests --> Lifecycle["start_stop_delete_test.go<br/>Cluster Lifecycle"]
    IntegrationTests --> Upgrade["version_upgrade_test.go<br/>Version Upgrades"]
    IntegrationTests --> Docker["docker_test.go<br/>Docker Features"]
    IntegrationTests --> ISO["iso_test.go<br/>Guest Image"]
    
    Functional --> FuncValidators["validateKubeContext<br/>validateKubectlGetPods<br/>validateDockerEnv<br/>validateImageCommands"]
    Addons --> AddonValidators["validateIngressAddon<br/>validateRegistryAddon<br/>validateMetricsServerAddon<br/>validateGCPAuthAddon"]
    Lifecycle --> LifecycleValidators["validateFirstStart<br/>validateStop<br/>validateSecondStart<br/>validatePauseAfterStart"]
```

**Sources:** [test/integration/functional_test.go:74-194](), [test/integration/addons_test.go:49-192](), [test/integration/start_stop_delete_test.go:42-179]()

---

## Build Tag System

Integration tests use Go build tags to distinguish them from unit tests and control which tests are compiled and run in different contexts.

### Build Tag Usage

All integration test files include the build tag `//go:build integration` at the top of the file. This allows selective execution:

```
// To run only integration tests
go test -tags integration ./test/integration

// To run all tests including integration
go test -tags integration ./...
```

The build tag pattern appears consistently across all test files:

**Sources:** [test/integration/functional_test.go:1](), [test/integration/addons_test.go:1](), [test/integration/start_stop_delete_test.go:1]()

---

## Test Matrix Architecture

Integration tests execute across a multi-dimensional matrix to ensure minikube works correctly in all supported configurations. The test matrix has four primary dimensions:

### Matrix Dimensions

```mermaid
graph LR
    TestMatrix["Test Matrix"]
    
    TestMatrix --> Drivers["Driver Dimension"]
    TestMatrix --> Runtimes["Runtime Dimension"]
    TestMatrix --> K8sVersions["K8s Version Dimension"]
    TestMatrix --> Platforms["Platform Dimension"]
    
    Drivers --> DriverTypes["docker<br/>kvm<br/>virtualbox<br/>hyperkit<br/>hyperv<br/>none"]
    Runtimes --> RuntimeTypes["docker<br/>containerd<br/>cri-o"]
    K8sVersions --> VersionTypes["OldestKubernetesVersion<br/>DefaultKubernetesVersion<br/>NewestKubernetesVersion"]
    Platforms --> PlatformTypes["Linux (amd64, arm64)<br/>macOS (amd64, arm64)<br/>Windows (amd64)"]
```

### Test Variants in start_stop_delete_test.go

The `TestStartStop` function demonstrates the matrix pattern by defining multiple test variants:

| Test Name | Kubernetes Version | Special Args |
|-----------|-------------------|--------------|
| `old-k8s-version` | `OldestKubernetesVersion` | `--kvm-network=default`, `--disable-driver-mounts` |
| `newest-cni` | `NewestKubernetesVersion` | `--network-plugin=cni` |
| `default-k8s-diff-port` | `DefaultKubernetesVersion` | `--apiserver-port=8444` |
| `no-preload` | `NewestKubernetesVersion` | `--preload=false` |
| `disable-driver-mounts` | `DefaultKubernetesVersion` | `--disable-driver-mounts` |
| `embed-certs` | `DefaultKubernetesVersion` | `--embed-certs` |

**Sources:** [test/integration/start_stop_delete_test.go:46-77](), [test/integration/functional_test.go:78-89]()

---

## Common Test Patterns

### validateFunc Pattern

Integration tests use a consistent pattern where validation logic is extracted into functions of type `validateFunc`:

```go
type validateFunc func(context.Context, *testing.T, string)
```

This pattern allows tests to be organized as a slice of test cases that share common setup:

**Example from functional_test.go:**

```mermaid
graph TD
    TestFunctional["TestFunctional"]
    TestFunctional --> Setup["Setup: Start Cluster"]
    
    Setup --> Serial["Serial Tests"]
    Setup --> Parallel["Parallel Tests"]
    
    Serial --> SerialTests["setupFileSync<br/>validateStartWithProxy<br/>validateSoftStart<br/>validateKubeContext<br/>validateKubectlGetPods<br/>validateCacheCmd"]
    
    Parallel --> ParallelTests["validateConfigCmd<br/>validateDashboardCmd<br/>validateStatusCmd<br/>validateMountCmd<br/>validateServiceCmd<br/>validateAddonsCmd<br/>validateSSHCmd"]
```

**Sources:** [test/integration/functional_test.go:62-64](), [test/integration/functional_test.go:108-140](), [test/integration/functional_test.go:150-192]()

### Serial vs Parallel Test Execution

Tests are organized into two execution modes:

**Serial Tests** - Run sequentially, often because they:
- Modify shared cluster state
- Depend on previous test results
- Test state transitions (start → stop → start)

**Parallel Tests** - Run concurrently using `MaybeParallel(t)`, typically for:
- Read-only validation
- Independent feature testing
- Performance optimization

**Sources:** [test/integration/functional_test.go:107-140](), [test/integration/functional_test.go:150-192](), [test/integration/addons_test.go:126-140]()

---

## Test Helper Utilities

Integration tests rely on a set of common helper functions that abstract away repetitive operations and provide consistent error handling.

### Core Helper Functions

```mermaid
graph TB
    Helpers["Test Helper Utilities"]
    
    Helpers --> Execution["Command Execution"]
    Helpers --> Waiting["Resource Waiting"]
    Helpers --> Lifecycle["Lifecycle Management"]
    Helpers --> Inspection["State Inspection"]
    
    Execution --> Run["Run(t, cmd)"]
    Execution --> Start["Start(t, cmd)"]
    
    Waiting --> PodWait["PodWait(ctx, t, profile, ns, selector, timeout)"]
    Waiting --> PVCWait["PVCWait(ctx, t, profile, ns, name, timeout)"]
    Waiting --> VolumeSnapshotWait["VolumeSnapshotWait(...)"]
    
    Lifecycle --> Cleanup["Cleanup(t, profile, cancel)"]
    Lifecycle --> CleanupWithLogs["CleanupWithLogs(t, profile, cancel)"]
    Lifecycle --> PostMortemLogs["PostMortemLogs(t, profile)"]
    
    Inspection --> Status["Status(ctx, t, binary, profile, key, profile)"]
    Inspection --> UniqueProfileName["UniqueProfileName(name)"]
```

### Helper Function Usage Examples

**PodWait** - Waits for pods matching a selector to be ready:
- Used extensively across tests to ensure pods are running before validation
- Returns pod names for further inspection
- Example: `PodWait(ctx, t, profile, "default", "run=nginx", Minutes(8))`

**Run** - Executes a command and captures output:
- Central function for running minikube commands and kubectl
- Automatically logs command and output on failure
- Returns `RunResult` with stdout, stderr, and exit code

**PostMortemLogs** - Collects diagnostic information on test failure:
- Typically called via `defer` at the start of test functions
- Gathers minikube logs, cluster status, and pod information
- Only executes if test fails

**Sources:** [test/integration/functional_test.go:231-245](), [test/integration/functional_test.go:454-467](), [test/integration/addons_test.go:254-259]()

---

## Profile Management and Isolation

Each integration test creates an isolated minikube cluster using a unique profile name. This prevents tests from interfering with each other and allows parallel execution.

### Profile Naming Pattern

```mermaid
graph LR
    Test["Test Function"] --> UniqueProfileName["UniqueProfileName(baseName)"]
    UniqueProfileName --> Profile["profile = 'functional-12345'"]
    Profile --> StartArgs["minikube start -p profile"]
    Profile --> Cleanup["defer Cleanup(t, profile, cancel)"]
```

**Profile Creation Example:**

```go
profile := UniqueProfileName("functional")
ctx, cancel := context.WithTimeout(context.Background(), Minutes(40))
defer Cleanup(t, profile, cancel)
```

The `UniqueProfileName` function generates a profile name with a unique suffix to ensure no conflicts between concurrent test runs or repeated executions.

### Profile Lifecycle

1. **Creation**: Generate unique profile name at test start
2. **Usage**: Pass profile name to all minikube commands via `-p` flag
3. **Isolation**: Each profile has its own cluster configuration and resources
4. **Cleanup**: Delete profile and associated resources on test completion (if cleanup enabled)

**Sources:** [test/integration/functional_test.go:92-105](), [test/integration/addons_test.go:53-55](), [test/integration/start_stop_delete_test.go:93-95]()

---

## Context and Timeout Management

Integration tests use Go's `context` package to manage timeouts and cancellation, preventing tests from hanging indefinitely.

### Context Pattern

```mermaid
graph TD
    TestStart["Test Function Start"]
    TestStart --> CreateContext["ctx, cancel = context.WithTimeout(context.Background(), Minutes(40))"]
    CreateContext --> DeferCleanup["defer Cleanup(t, profile, cancel)"]
    
    DeferCleanup --> RunTests["Execute Test Logic"]
    RunTests --> CheckDeadline["Check ctx.Err() == context.DeadlineExceeded"]
    
    CheckDeadline -->|Exceeded| Abort["Abort remaining tests"]
    CheckDeadline -->|OK| Continue["Continue to next test"]
    
    Continue --> Finish["Test completes"]
    Finish --> CallDefer["Cleanup executes<br/>(calls cancel())"]
```

### Deadline Checking Pattern

Tests periodically check if the deadline has been exceeded before starting expensive operations:

```go
if ctx.Err() == context.DeadlineExceeded {
    t.Fatalf("Unable to run more tests (deadline exceeded)")
}
```

This prevents tests from starting new subtests when time is running out, ensuring resources are cleaned up properly.

**Timeout Durations by Test Type:**

| Test Type | Typical Timeout |
|-----------|----------------|
| Functional tests | 40 minutes |
| Addon tests | 40 minutes |
| Start/Stop tests | 30 minutes |
| Upgrade tests | 55 minutes |
| ISO tests | 15 minutes |

**Sources:** [test/integration/functional_test.go:94-104](), [test/integration/functional_test.go:129-131](), [test/integration/addons_test.go:54-69]()

---

## Test Setup and Teardown

### Standard Setup Pattern

Most test files follow this structure:

```mermaid
graph TD
    TestFunction["Test Function (e.g., TestFunctional)"]
    
    TestFunction --> Init["1. Create unique profile"]
    Init --> Context["2. Create context with timeout"]
    Context --> DeferCleanup["3. Defer cleanup function"]
    
    DeferCleanup --> Setup["4. Run Setup (if needed)"]
    Setup --> SerialTests["5. Run Serial Tests"]
    SerialTests --> ParallelTests["6. Run Parallel Tests"]
    
    ParallelTests --> TeardownActions["7. Additional teardown actions"]
    TeardownActions --> DeferExec["8. Deferred cleanup executes"]
```

### Setup Phase Example (from addons_test.go)

The addon tests demonstrate a comprehensive setup phase:

1. Set environment variables (`GOOGLE_APPLICATION_CREDENTIALS`, etc.)
2. Start cluster with specific addons enabled
3. Verify setup succeeded before running tests
4. Execute pre-setup tests (for non-existent cluster scenarios)

**Sources:** [test/integration/addons_test.go:77-119](), [test/integration/functional_test.go:107-148]()

---

## Test-Specific Validation Patterns

### Functional Test Validations

Integration tests use specific patterns for validating different types of functionality:

**kubectl Validation Pattern:**
```go
rr, err := Run(t, exec.CommandContext(ctx, "kubectl", "--context", profile, "get", "po", "-A"))
if err != nil {
    t.Errorf("failed to get kubectl pods: %v", err)
}
```

**Component Health Validation:**
Tests query Kubernetes API for pod status and conditions to ensure components are healthy:

```go
rr, err := Run(t, exec.CommandContext(ctx, "kubectl", "--context", profile, "get", "po", 
    "-l", "tier=control-plane", "-n", "kube-system", "-o=json"))
// Parse JSON and verify pod phases and ready conditions
```

**Service Access Validation:**
Tests verify services are accessible both from inside and outside the cluster using different methods (ssh, curl, port-forward).

**Sources:** [test/integration/functional_test.go:707-722](), [test/integration/functional_test.go:813-864]()

---

## Addon Test Architecture

Addon tests follow a specialized pattern to validate addon lifecycle and functionality.

### Addon Test Structure

```mermaid
graph TB
    TestAddons["TestAddons"]
    
    TestAddons --> PreSetup["PreSetup Tests<br/>(non-existent cluster)"]
    TestAddons --> Setup["Setup: Start with addons<br/>--addons=registry,metrics-server,etc."]
    TestAddons --> Serial["Serial Addon Tests"]
    TestAddons --> Parallel["Parallel Addon Tests"]
    TestAddons --> StoppedTests["StoppedEnableDisable Tests"]
    
    PreSetup --> PreValidators["validateEnablingAddonOnNonExistingCluster<br/>validateDisablingAddonOnNonExistingCluster"]
    
    Serial --> SerialValidators["validateVolcanoAddon<br/>validateGCPAuthAddon"]
    
    Parallel --> ParallelValidators["validateRegistryAddon<br/>validateIngressAddon<br/>validateMetricsServerAddon<br/>validateCSIDriverAndSnapshots"]
```

### Addon Validation Pattern

Each addon validator typically:
1. Waits for addon pods to be ready
2. Deploys test workloads (if applicable)
3. Verifies addon functionality
4. Cleans up test resources
5. Disables addon via `defer disableAddon(t, "addon-name", profile)`

**Sources:** [test/integration/addons_test.go:126-171](), [test/integration/addons_test.go:194-309]()

---

## Version Upgrade Test Architecture

Version upgrade tests validate minikube's ability to upgrade both the minikube binary and Kubernetes versions while preserving cluster state.

### Upgrade Test Types

```mermaid
graph LR
    UpgradeTests["Version Upgrade Tests"]
    
    UpgradeTests --> BinaryUpgrade["Binary Upgrade Tests"]
    UpgradeTests --> K8sUpgrade["K8s Version Upgrade"]
    UpgradeTests --> MissingContainer["Missing Container Upgrade"]
    
    BinaryUpgrade --> RunningUpgrade["TestRunningBinaryUpgrade<br/>(upgrade while running)"]
    BinaryUpgrade --> StoppedUpgrade["TestStoppedBinaryUpgrade<br/>(upgrade while stopped)"]
    
    K8sUpgrade --> K8sVersionTest["TestKubernetesUpgrade<br/>(OldestKubernetesVersion → NewestKubernetesVersion)"]
    
    MissingContainer --> ContainerTest["TestMissingContainerUpgrade<br/>(container deleted, then upgrade)"]
```

### Legacy Binary Pattern

Upgrade tests use the `installRelease` helper to download and test older minikube versions:

1. Download legacy minikube binary (e.g., v1.35.0)
2. Start cluster with legacy binary
3. Stop cluster (if testing stopped upgrade)
4. Start with HEAD binary to perform upgrade
5. Verify cluster works with new binary

**Sources:** [test/integration/version_upgrade_test.go:38-63](), [test/integration/version_upgrade_test.go:78-134](), [test/integration/version_upgrade_test.go:214-279]()

---

## Driver-Specific Test Patterns

### Docker Driver Tests

Docker-specific tests validate functionality unique to the Docker/Podman driver:

**Test Categories:**
- Docker daemon flags (`--docker-env`, `--docker-opt`)
- Systemd configuration (`--force-systemd`)
- docker-env command with containerd runtime
- SSH-based Docker access

**Special Handling:**
```go
if NoneDriver() {
    t.Skip("skipping: none driver does not support ssh or bundle docker")
}
if ContainerRuntime() != "docker" {
    t.Skipf("only runs with docker container runtime, currently testing %s", ContainerRuntime())
}
```

**Sources:** [test/integration/docker_test.go:35-76](), [test/integration/docker_test.go:169-257]()

### ISO/Guest Image Tests

ISO tests validate the minikube base image used by VM drivers:

**Validation Areas:**
- Binary availability (crictl, docker, git, podman, etc.)
- Persistent mount points (/data, /var/lib/docker, etc.)
- Version metadata (/version.json)
- eBPF support (BTF type information)

**VM Driver Check:**
```go
if !VMDriver() {
    t.Skip("This test requires a VM driver")
}
```

**Sources:** [test/integration/iso_test.go:33-134]()

---

# Page: Test Execution and Reporting

# Test Execution and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hack/jenkins/common.ps1](hack/jenkins/common.ps1)
- [hack/jenkins/common.sh](hack/jenkins/common.sh)
- [hack/jenkins/installers/check_install_docker.sh](hack/jenkins/installers/check_install_docker.sh)
- [hack/jenkins/installers/check_install_gopogh.sh](hack/jenkins/installers/check_install_gopogh.sh)
- [hack/jenkins/installers/check_install_gotestsum.sh](hack/jenkins/installers/check_install_gotestsum.sh)
- [hack/jenkins/linux_integration_tests_docker_arm64.sh](hack/jenkins/linux_integration_tests_docker_arm64.sh)
- [hack/jenkins/linux_integration_tests_docker_containerd_arm64.sh](hack/jenkins/linux_integration_tests_docker_containerd_arm64.sh)
- [hack/jenkins/linux_integration_tests_docker_crio_arm64.sh](hack/jenkins/linux_integration_tests_docker_crio_arm64.sh)
- [hack/jenkins/linux_integration_tests_kvm.sh](hack/jenkins/linux_integration_tests_kvm.sh)
- [hack/jenkins/linux_integration_tests_none.sh](hack/jenkins/linux_integration_tests_none.sh)
- [hack/jenkins/linux_integration_tests_virtualbox.sh](hack/jenkins/linux_integration_tests_virtualbox.sh)
- [hack/jenkins/minikube_cross_build_and_upload.sh](hack/jenkins/minikube_cross_build_and_upload.sh)
- [hack/jenkins/minikube_set_pending.sh](hack/jenkins/minikube_set_pending.sh)
- [hack/jenkins/osx_integration_tests_docker.sh](hack/jenkins/osx_integration_tests_docker.sh)
- [hack/jenkins/osx_integration_tests_hyperkit.sh](hack/jenkins/osx_integration_tests_hyperkit.sh)
- [hack/jenkins/osx_integration_tests_virtualbox.sh](hack/jenkins/osx_integration_tests_virtualbox.sh)
- [hack/jenkins/release_build_and_upload.sh](hack/jenkins/release_build_and_upload.sh)
- [hack/jenkins/release_github_page.sh](hack/jenkins/release_github_page.sh)
- [hack/jenkins/setup_docker_desktop_windows.ps1](hack/jenkins/setup_docker_desktop_windows.ps1)
- [hack/jenkins/upload_integration_report.sh](hack/jenkins/upload_integration_report.sh)
- [hack/jenkins/windows_integration_test_docker.ps1](hack/jenkins/windows_integration_test_docker.ps1)
- [hack/jenkins/windows_integration_test_hyperv.ps1](hack/jenkins/windows_integration_test_hyperv.ps1)
- [hack/jenkins/windows_integration_test_virtualbox.ps1](hack/jenkins/windows_integration_test_virtualbox.ps1)
- [test/integration/addons_test.go](test/integration/addons_test.go)
- [test/integration/docker_test.go](test/integration/docker_test.go)
- [test/integration/functional_test.go](test/integration/functional_test.go)
- [test/integration/iso_test.go](test/integration/iso_test.go)
- [test/integration/start_stop_delete_test.go](test/integration/start_stop_delete_test.go)
- [test/integration/version_upgrade_test.go](test/integration/version_upgrade_test.go)

</details>



This document describes how minikube's integration tests are executed and how test results are processed, reported, and stored. It covers the orchestration scripts, result processing tools, report generation, GitHub status updates, and artifact storage mechanisms.

For information about the structure and organization of integration tests themselves, see [Integration Test Architecture](#9.1). For information about the overall CI/CD infrastructure, see [GitHub Actions Workflows](#10.1) and [Jenkins Integration Testing](#10.2).

## Overview

The test execution and reporting system consists of several components that work together to run integration tests across multiple platforms and configurations, process results, generate human-readable reports, update GitHub commit statuses, and store artifacts for later analysis. The primary orchestration happens through Jenkins CI, which executes tests on Linux, macOS, and Windows machines using various drivers and container runtimes.

## Test Execution Flow

The following diagram illustrates the complete flow from test invocation to result storage and GitHub status updates:

```mermaid
graph TD
    Start["Jenkins Job Triggered"] --> Download["Download Binaries & Test Data<br/>from GCS"]
    Download --> Setup["Setup Environment<br/>- Install tools<br/>- Clean previous runs<br/>- Configure test home"]
    Setup --> Execute["Execute E2E Tests"]
    
    Execute --> GotestsumRun["gotestsum Execution"]
    GotestsumRun --> Test2json["go tool test2json"]
    Test2json --> E2EBinary["e2e-{OS}-{ARCH} Binary<br/>--driver --binary --test.timeout"]
    
    E2EBinary --> TestOutput["Test Output"]
    TestOutput --> TestJSON["testout.json<br/>(JSON events)"]
    TestOutput --> TestTXT["testout.txt<br/>(Raw output)"]
    
    TestJSON --> Gopogh["gopogh Processing"]
    Gopogh --> HTMLReport["testout.html<br/>(HTML report)"]
    Gopogh --> SummaryJSON["testout_summary.json<br/>(Summary stats)"]
    Gopogh --> Database["Database<br/>(master builds only)"]
    
    HTMLReport --> Upload["Upload to GCS"]
    TestTXT --> Upload
    TestJSON --> Upload
    SummaryJSON --> Upload
    
    Upload --> GCSBucket["gs://minikube-builds/logs/<br/>{LOCATION}/{JOB_ID}/{JOB_NAME}.*"]
    
    GCSBucket --> GitHubStatus["Update GitHub Status"]
    SummaryJSON --> GitHubStatus
    GitHubStatus --> StatusAPI["GitHub API<br/>repos/.../statuses/{commit}"]
    
    StatusAPI --> PRDisplay["Display on PR"]
```

Sources: [hack/jenkins/common.sh:1-534](), [hack/jenkins/common.ps1:1-141]()

## Platform-Specific Orchestration Scripts

### Linux and macOS: common.sh

The `common.sh` script serves as the primary orchestration script for Linux and macOS test execution. It performs the following key functions:

**Environment Setup:**
- Sets environment variables: `OS_ARCH`, `TEST_ROOT`, `TEST_HOME`, `GOPATH`, `KUBECONFIG`, `PATH`
- Installs required tools: `golang`, `docker`, `kubectl`, `gotestsum`, `gopogh`
- Configures system parameters (e.g., `fs.inotify` limits on Linux)
- Sets up cron jobs for periodic cleanup and restarts

**Cleanup Operations:**
```mermaid
graph LR
    CleanupStart["cleanup_procs()"] --> StopProcs["Kill stale processes<br/>minikube, kubectl"]
    CleanupStart --> VMCleanup["VM Cleanup<br/>virsh, vboxmanage"]
    CleanupStart --> K8sCleanup["Kubernetes Cleanup<br/>kubeadm reset"]
    CleanupStart --> RouteCleanup["cleanup_stale_routes()<br/>Remove tunnel routes"]
    
    StopProcs --> TestHome["Prepare TEST_HOME"]
    VMCleanup --> TestHome
    K8sCleanup --> TestHome
    RouteCleanup --> TestHome
```

**Test Execution Command:**
The script executes tests using this pipeline:
```bash
gotestsum --jsonfile "${JSON_OUT}" -f standard-verbose --raw-command -- \
  go tool test2json -t \
  ${E2E_BIN} \
    -minikube-start-args="--driver=${DRIVER} ${EXTRA_START_ARGS}" \
    -test.timeout=${TIMEOUT} -test.v \
    ${EXTRA_TEST_ARGS} \
    -binary="${MINIKUBE_BIN}" 2>&1 \
  | tee "${TEST_OUT}"
```

This command:
1. Uses `gotestsum` to capture structured JSON output
2. Pipes through `go tool test2json` to convert Go test output to JSON events
3. Executes the e2e binary with driver-specific arguments
4. Captures both JSON and text output

Sources: [hack/jenkins/common.sh:36-413](), [hack/jenkins/common.sh:234-330](), [hack/jenkins/common.sh:406-413]()

### Windows: common.ps1

The `common.ps1` PowerShell script provides equivalent functionality for Windows:

**Key Differences:**
- Uses PowerShell commands and syntax
- Handles Windows-specific Docker Desktop setup via `setup_docker_desktop_windows.ps1`
- Uses `gsutil.cmd` instead of `gsutil` for GCS operations
- Manages Windows-specific cleanup and reboot cron jobs

**Test Execution:**
```powershell
gotestsum --jsonfile testout.json -f standard-verbose --raw-command -- `
  go tool test2json -t `
  out/e2e-windows-amd64.exe --minikube-start-args="--driver=$driver" --binary=out/minikube-windows-amd64.exe --test.v --test.timeout=$timeout |
  Tee-Object -FilePath testout.txt
```

Sources: [hack/jenkins/common.ps1:1-141](), [hack/jenkins/common.ps1:83-86]()

## Test Result Processing Tools

### gotestsum

`gotestsum` is a Go test runner that enhances the default `go test` command with additional features:

**Capabilities:**
- Captures test output in JSON format (`--jsonfile`)
- Provides formatted console output (`-f standard-verbose`)
- Works with `--raw-command` to execute custom test binaries
- Integrates with `go tool test2json` for JSON event streaming

**Installation:**
The tool is installed via:
```bash
GOBIN="$GOROOT/bin" go install gotest.tools/gotestsum@v1.13.0
```

Sources: [hack/jenkins/common.sh:406-413](), [hack/jenkins/installers/check_install_gotestsum.sh:1-25]()

### gopogh

`gopogh` is a specialized tool for processing Go test JSON output and generating reports:

```mermaid
graph LR
    Input["testout.json<br/>(go test JSON events)"] --> Gopogh["gopogh CLI"]
    
    Gopogh --> HTMLOut["--out_html<br/>testout.html"]
    Gopogh --> SummaryOut["--out_summary<br/>testout_summary.json"]
    Gopogh --> DB["Database Storage<br/>(conditional)"]
    
    Params["Parameters"] --> Gopogh
    Params --> Name["--name JOB_NAME"]
    Params --> PR["--pr MINIKUBE_LOCATION"]
    Params --> Repo["--repo github.com/kubernetes/minikube"]
    Params --> Details["--details COMMIT:DATE:JOB_ID"]
```

**Command Line Arguments:**

For external builds (PRs):
```bash
gopogh -in "${JSON_OUT}" \
       -out_html "${HTML_OUT}" \
       -out_summary "${SUMMARY_OUT}" \
       -name "${JOB_NAME}" \
       -pr "${MINIKUBE_LOCATION}" \
       -repo github.com/kubernetes/minikube/ \
       -details "${COMMIT}:$(date +%Y-%m-%d):${ROOT_JOB_ID}"
```

For master builds (with database storage):
```bash
gopogh -in "${JSON_OUT}" \
       -out_html "${HTML_OUT}" \
       -out_summary "${SUMMARY_OUT}" \
       -name "${JOB_NAME}" \
       -pr "${MINIKUBE_LOCATION}" \
       -repo github.com/kubernetes/minikube/ \
       -details "${COMMIT}:$(date +%Y-%m-%d):${ROOT_JOB_ID}" \
       -db_backend "${GOPOGH_DB_BACKEND}" \
       -db_host "${GOPOGH_DB_HOST}" \
       -db_path "${GOPOGH_DB_PATH}" \
       -use_cloudsql \
       -use_iam_auth
```

**Installation:**
```bash
go install github.com/medyagh/gopogh/cmd/gopogh@v0.29.0
```

Sources: [hack/jenkins/common.sh:452-469](), [hack/jenkins/common.ps1:103-104](), [hack/jenkins/installers/check_install_gopogh.sh:1-26]()

## Report Formats and Artifacts

The test execution pipeline generates multiple output formats for different consumption purposes:

| Artifact | Format | Purpose | Location |
|----------|--------|---------|----------|
| `testout.txt` | Plain Text | Raw test output with timestamps | `${TEST_HOME}/testout.txt` |
| `testout.json` | JSON | Structured test events (pass/fail/skip) | `${TEST_HOME}/test.json` |
| `testout.html` | HTML | Human-readable test report | `${TEST_HOME}/test.html` |
| `testout_summary.json` | JSON | Aggregated statistics | `${TEST_HOME}/test_summary.json` |

### JSON Output Structure

The JSON file contains a stream of test events following the Go test2json format. Each line is a separate JSON object representing a test event (run, output, pass, fail, skip).

### Summary JSON Structure

The summary JSON contains aggregated statistics used for GitHub status updates:
```json
{
  "NumberOfTests": <total_count>,
  "NumberOfFail": <failure_count>,
  "NumberOfPass": <pass_count>,
  "NumberOfSkip": <skip_count>
}
```

This summary is parsed to generate descriptive GitHub status messages:
```bash
fail_num=$(echo $gopogh_status | jq '.NumberOfFail')
test_num=$(echo $gopogh_status | jq '.NumberOfTests')
pessimistic_status="${fail_num} / ${test_num} failures"
```

Sources: [hack/jenkins/common.sh:380-383](), [hack/jenkins/common.sh:470-477](), [hack/jenkins/common.ps1:105-112]()

## GitHub Status Integration

The test execution pipeline integrates with GitHub's commit status API to provide real-time feedback on pull requests:

```mermaid
graph TD
    TestComplete["Test Execution Complete"] --> ParseResults["Parse Summary JSON"]
    ParseResults --> CalcStatus["Calculate Status<br/>success/failure"]
    ParseResults --> CalcDesc["Generate Description"]
    
    CalcDesc --> Success["Success:<br/>completed in X minutes"]
    CalcDesc --> Failure["Failure:<br/>N / M failures in X minutes"]
    
    CalcStatus --> RetryLoop["retry_github_status()"]
    CalcDesc --> RetryLoop
    GCSUrl["GCS URL<br/>gs://.../{JOB_NAME}.html"] --> RetryLoop
    
    RetryLoop --> APICall["GitHub API Call"]
    APICall --> Retry{HTTP<br/>2xx?}
    
    Retry -->|Yes| Done["Status Updated"]
    Retry -->|No| Wait["Wait & Retry<br/>exponential backoff<br/>max 8 attempts"]
    Wait --> APICall
    
    Done --> PRBadge["Status Badge on PR"]
```

### retry_github_status Function

The `retry_github_status` function provides reliable GitHub status updates with exponential backoff:

**Function Signature:**
```bash
retry_github_status() {
  local commit=$1      # GitHub commit hash
  local context=$2     # Status context (job name)
  local state=$3       # State: pending/success/failure
  local token=$4       # GitHub API token
  local target=$5      # Target URL for "Details" link
  local desc=$6        # Description text (optional in common.sh)
}
```

**Retry Logic:**
- Maximum 8 retry attempts
- Exponential backoff: starts at 2 seconds, multiplies by 5 each retry (2s, 10s, 50s, 250s, ...)
- Retries on any non-2xx HTTP response
- Uses `curl` with GitHub API authentication

**API Request:**
```bash
curl -o "${out}" -s --write-out "%{http_code}" -L -u minikube-bot:${token} \
  "https://api.github.com/repos/kubernetes/minikube/statuses/${commit}" \
  -H "Content-Type: application/json" \
  -X POST \
  -d "{\"state\": \"${state}\", \"description\": \"Jenkins: ${desc}\", \"target_url\": \"${target}\", \"context\": \"${context}\"}"
```

**Status Contexts:**
Each test job has its own context (e.g., `KVM_Linux`, `Docker_Windows`). The context names are defined in various job-specific scripts:

Sources: [hack/jenkins/common.sh:44-79](), [hack/jenkins/minikube_set_pending.sh:56-88](), [hack/jenkins/common.sh:531-531]()

## Setting Pending Status

Before tests execute, the `minikube_set_pending.sh` script sets all job statuses to "pending":

```mermaid
graph LR
    Trigger["Jenkins Build Triggered"] --> Jobs["Job List Definition"]
    Jobs --> Loop["For Each Job"]
    Loop --> SetPending["retry_github_status<br/>state=pending"]
    SetPending --> GHStatus["GitHub Status: pending"]
    GHStatus --> PRDisplay["Yellow Badge on PR"]
```

**Job List:**
```bash
jobs=(
    'Hyper-V_Windows'
    'KVM_Linux'
    'KVM_Linux_containerd'
    'KVM_Linux_crio'
    'none_Linux'
    'Docker_Linux'
    'Docker_Linux_docker_arm64'
    'Docker_Linux_containerd_arm64'
    'Docker_Linux_crio_arm64'
    'Docker_Linux_containerd'
    'Docker_Linux_crio'
    'Docker_Windows'
    'Docker_Cloud_Shell'
)
```

The script also creates a `started_environments.txt` file in GCS to track which jobs were started.

Sources: [hack/jenkins/minikube_set_pending.sh:1-94]()

## Artifact Storage and Access

All test artifacts are uploaded to Google Cloud Storage (GCS) for persistent storage and public access:

### Storage Structure

```
gs://minikube-builds/logs/
└── {MINIKUBE_LOCATION}/          # "master" or PR number
    └── {ROOT_JOB_ID}/             # Jenkins build number
        ├── {JOB_NAME}.txt         # Raw test output
        ├── {JOB_NAME}.json        # JSON test events
        ├── {JOB_NAME}.html        # HTML report
        └── {JOB_NAME}_summary.json # Summary statistics
```

### Upload Process

**Linux/macOS (`common.sh`):**
```bash
JOB_GCS_BUCKET="minikube-builds/logs/${MINIKUBE_LOCATION}/${ROOT_JOB_ID}/${JOB_NAME}"

gsutil -qm cp "${TEST_OUT}" "gs://${JOB_GCS_BUCKET}.out.txt"
gsutil -qm cp "${JSON_OUT}" "gs://${JOB_GCS_BUCKET}.json"
gsutil -qm cp "${HTML_OUT}" "gs://${JOB_GCS_BUCKET}.html"
gsutil -qm cp "${SUMMARY_OUT}" "gs://${JOB_GCS_BUCKET}_summary.json"
```

**Windows (`common.ps1`):**
```powershell
gsutil.cmd -qm cp testout.txt gs://$gcs_bucket/${env:JOB_NAME}out.txt
gsutil.cmd -qm cp testout.json gs://$gcs_bucket/${env:JOB_NAME}.json
gsutil.cmd -qm cp testout.html gs://$gcs_bucket/${env:JOB_NAME}.html
gsutil.cmd -qm cp testout_summary.json gs://$gcs_bucket/${env:JOB_NAME}_summary.json
```

### External Builds

For external Jenkins workers (without GCS access), artifacts are copied to a local `test_reports/` directory:
```bash
REPORTS_PATH=test_reports
mkdir -p "$REPORTS_PATH"
cp "${TEST_OUT}" "$REPORTS_PATH/out.txt"
cp "${JSON_OUT}" "$REPORTS_PATH/out.json"
cp "${HTML_OUT}" "$REPORTS_PATH/out.html"
cp "${SUMMARY_OUT}" "$REPORTS_PATH/summary.json"
```

These are then uploaded by a separate Jenkins job using `upload_integration_report.sh`.

Sources: [hack/jenkins/common.sh:485-510](), [hack/jenkins/common.ps1:116-130](), [hack/jenkins/upload_integration_report.sh:1-56]()

## Public Access URLs

All uploaded artifacts are publicly accessible via HTTPS:

**URL Pattern:**
```
https://storage.googleapis.com/minikube-builds/logs/{LOCATION}/{JOB_ID}/{JOB_NAME}.html
```

**Example:**
```
https://storage.googleapis.com/minikube-builds/logs/12345/54321/Docker_Linux.html
```

These URLs are:
- Embedded in GitHub status "Details" links
- Used for manual inspection and debugging
- Permanent for the lifetime of the GCS bucket

Sources: [hack/jenkins/common.sh:42-42](), [hack/jenkins/common.sh:488-496]()

## Platform-Specific Test Execution Scripts

Each driver and platform combination has a dedicated shell script that sets environment variables and sources the common orchestration script:

### Linux Scripts

| Script | Driver | Runtime | Arch | Notes |
|--------|--------|---------|------|-------|
| `linux_integration_tests_kvm.sh` | kvm2 | (default) | amd64 | Includes gvisor tests |
| `linux_integration_tests_none.sh` | none | docker | amd64 | Requires kubeadm, conntrack, cri-dockerd |
| `linux_integration_tests_docker.sh` | docker | docker | amd64 | - |
| `linux_integration_tests_docker_arm64.sh` | docker | docker | arm64 | - |
| `linux_integration_tests_docker_containerd_arm64.sh` | docker | containerd | arm64 | - |
| `linux_integration_tests_docker_crio_arm64.sh` | docker | crio | arm64 | - |

**Example: KVM Driver Script**
```bash
OS="linux"
ARCH="amd64"
DRIVER="kvm2"
JOB_NAME="KVM_Linux"
EXTRA_TEST_ARGS="-gvisor"  # KVM is the gvisor testbed

sudo apt-get update
sudo apt-get -y install qemu-system libvirt-clients libvirt-daemon-system ebtables iptables dnsmasq
sudo adduser jenkins libvirt || true

source ./common.sh
```

### macOS Scripts

| Script | Driver | Arch |
|--------|--------|------|
| `osx_integration_tests_hyperkit.sh` | hyperkit | amd64 |
| `osx_integration_tests_docker.sh` | docker | amd64 |

### Windows Scripts

| Script | Driver | Timeout |
|--------|--------|---------|
| `windows_integration_test_hyperv.ps1` | hyperv | 180m |
| `windows_integration_test_docker.ps1` | docker | 180m |

**Example: Windows Docker Script**
```powershell
gsutil.cmd -m cp -r gs://minikube-builds/$env:MINIKUBE_LOCATION/common.ps1 out/

$driver="docker"
$timeout="180m"
$env:JOB_NAME="Docker_Windows"
$env:EXTERNAL="yes"

. ./out/common.ps1
```

Sources: [hack/jenkins/linux_integration_tests_kvm.sh:1-41](), [hack/jenkins/linux_integration_tests_none.sh:1-104](), [hack/jenkins/osx_integration_tests_hyperkit.sh:1-37](), [hack/jenkins/windows_integration_test_docker.ps1:1-25]()

## Cleanup and Post-Test Operations

After test execution completes (regardless of success or failure), cleanup operations ensure the environment is ready for the next run:

### Common Cleanup Operations

**On All Platforms:**
1. Run `minikube tunnel --cleanup` to remove stale tunnel routes
2. Execute `minikube delete --all --purge` to remove all clusters
3. Clean up test home directory and temporary files
4. Remove kubeconfig file

**Linux/macOS Specific:**
```bash
timeout 3m ${MINIKUBE_BIN} tunnel --cleanup || true
timeout 5m ${MINIKUBE_BIN} delete --all --purge >/dev/null 2>/dev/null || true
cleanup_stale_routes || true

rm -Rf "${MINIKUBE_HOME}" || true
rm -f "${KUBECONFIG}" || true
rm -f "${TEST_OUT}" || true
rm -f "${JSON_OUT}" || true
rm -f "${HTML_OUT}" || true
rm -f "${SUMMARY_OUT}" || true
```

**Windows Specific:**
```powershell
./out/windows_integration_teardown.ps1
```

Sources: [hack/jenkins/common.sh:512-525](), [hack/jenkins/common.ps1:138-138]()

## Test Execution Timeline

The following diagram shows the typical timing and sequence of operations:

```mermaid
graph TD
    Start["T+0: Job Start"] --> DownloadArtifacts["T+1-2min: Download Binaries"]
    DownloadArtifacts --> SetupEnv["T+3-5min: Environment Setup<br/>- Install tools<br/>- Cleanup old runs"]
    SetupEnv --> StartTests["T+5min: Start Test Execution"]
    
    StartTests --> TestsRun["T+5-125min: Tests Running<br/>(timeout: 120m default)"]
    TestsRun --> ProcessResults["T+125min: Process Results"]
    
    ProcessResults --> Gopogh["T+126min: gopogh Processing<br/>(<1min)"]
    Gopogh --> Upload["T+127min: Upload Artifacts<br/>(1-2min)"]
    Upload --> UpdateStatus["T+128min: Update GitHub Status"]
    UpdateStatus --> Cleanup["T+128-133min: Cleanup<br/>(max 5min)"]
    
    Cleanup --> End["T+133min: Job Complete"]
```

The `TIMEOUT` variable (default: `120m`) controls the maximum test execution time. Different test jobs may use different timeouts based on their complexity.

Sources: [hack/jenkins/common.sh:40-40](), [hack/jenkins/common.sh:385-433]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/leaderboard.yml](.github/workflows/leaderboard.yml)
- [.github/workflows/time-to-k8s-public-chart.yml](.github/workflows/time-to-k8s-public-chart.yml)
- [.github/workflows/time-to-k8s.yml](.github/workflows/time-to-k8s.yml)
- [.github/workflows/translations.yml](.github/workflows/translations.yml)
- [.github/workflows/update-gh-version.yml](.github/workflows/update-gh-version.yml)
- [.github/workflows/update-golang-version.yml](.github/workflows/update-golang-version.yml)
- [.github/workflows/update-golint-version.yml](.github/workflows/update-golint-version.yml)
- [.github/workflows/update-gopogh-version.yml](.github/workflows/update-gopogh-version.yml)
- [.github/workflows/update-gotestsum-version.yml](.github/workflows/update-gotestsum-version.yml)
- [.github/workflows/update-k8s-versions.yml](.github/workflows/update-k8s-versions.yml)
- [.github/workflows/update-kubeadm-constants.yml](.github/workflows/update-kubeadm-constants.yml)
- [.github/workflows/yearly-leaderboard.yml](.github/workflows/yearly-leaderboard.yml)
- [hack/jenkins/common.ps1](hack/jenkins/common.ps1)
- [hack/jenkins/common.sh](hack/jenkins/common.sh)
- [hack/jenkins/installers/check_install_docker.sh](hack/jenkins/installers/check_install_docker.sh)
- [hack/jenkins/installers/check_install_gopogh.sh](hack/jenkins/installers/check_install_gopogh.sh)
- [hack/jenkins/installers/check_install_gotestsum.sh](hack/jenkins/installers/check_install_gotestsum.sh)
- [hack/jenkins/linux_integration_tests_docker_arm64.sh](hack/jenkins/linux_integration_tests_docker_arm64.sh)
- [hack/jenkins/linux_integration_tests_docker_containerd_arm64.sh](hack/jenkins/linux_integration_tests_docker_containerd_arm64.sh)
- [hack/jenkins/linux_integration_tests_docker_crio_arm64.sh](hack/jenkins/linux_integration_tests_docker_crio_arm64.sh)
- [hack/jenkins/linux_integration_tests_kvm.sh](hack/jenkins/linux_integration_tests_kvm.sh)
- [hack/jenkins/linux_integration_tests_none.sh](hack/jenkins/linux_integration_tests_none.sh)
- [hack/jenkins/linux_integration_tests_virtualbox.sh](hack/jenkins/linux_integration_tests_virtualbox.sh)
- [hack/jenkins/minikube_cross_build_and_upload.sh](hack/jenkins/minikube_cross_build_and_upload.sh)
- [hack/jenkins/minikube_set_pending.sh](hack/jenkins/minikube_set_pending.sh)
- [hack/jenkins/osx_integration_tests_docker.sh](hack/jenkins/osx_integration_tests_docker.sh)
- [hack/jenkins/osx_integration_tests_hyperkit.sh](hack/jenkins/osx_integration_tests_hyperkit.sh)
- [hack/jenkins/osx_integration_tests_virtualbox.sh](hack/jenkins/osx_integration_tests_virtualbox.sh)
- [hack/jenkins/release_build_and_upload.sh](hack/jenkins/release_build_and_upload.sh)
- [hack/jenkins/release_github_page.sh](hack/jenkins/release_github_page.sh)
- [hack/jenkins/setup_docker_desktop_windows.ps1](hack/jenkins/setup_docker_desktop_windows.ps1)
- [hack/jenkins/upload_integration_report.sh](hack/jenkins/upload_integration_report.sh)
- [hack/jenkins/windows_integration_test_docker.ps1](hack/jenkins/windows_integration_test_docker.ps1)
- [hack/jenkins/windows_integration_test_hyperv.ps1](hack/jenkins/windows_integration_test_hyperv.ps1)
- [hack/jenkins/windows_integration_test_virtualbox.ps1](hack/jenkins/windows_integration_test_virtualbox.ps1)

</details>



This document provides a comprehensive overview of the Continuous Integration and Continuous Deployment (CI/CD) pipeline for the minikube project. The CI/CD pipeline ensures code quality, comprehensive test coverage across different environments, and automates routine maintenance tasks.

## Overview

The minikube project employs a dual-system CI/CD approach using GitHub Actions and Jenkins:

1. **GitHub Actions**: Handles pull request validation, master branch integration, and automated maintenance tasks
2. **Jenkins**: Manages extensive platform-specific integration testing across various operating systems and drivers

Together, these systems provide a robust infrastructure for testing minikube across a comprehensive matrix of environments and configurations.

## GitHub Actions Workflows

GitHub Actions serves as the primary CI/CD platform for minikube, with several specialized workflows handling different aspects of the pipeline.

### Primary Workflows Structure

```mermaid
graph TD
    code[Code Changes] --> pr_push["Trigger Event (PR/Push)"]
    pr_push --> build_bins["Build Test Binaries"]
    pr_push --> build_minikube["Build Minikube"]
    pr_push --> lint["Lint Code"]
    pr_push --> unit_test["Unit Tests"]
    
    build_bins --> upload["Upload Artifacts"]
    upload --> functional["Functional Tests"]
    
    functional --> docker_ubuntu["Docker on Ubuntu"]
    functional --> containerd["Docker+Containerd"]
    functional --> rootless["Docker Rootless"]
    functional --> podman["Podman on Ubuntu"]
    functional --> baremetal["Baremetal Ubuntu"]
    
    docker_ubuntu --> generate["Generate Reports"]
    containerd --> generate
    rootless --> generate
    podman --> generate
    baremetal --> generate
    
    generate --> collect["Collect All Reports"]
```

Sources: [.github/workflows/pr.yml](), [.github/workflows/master.yml]()

### Main Workflow Types

#### PR Workflow

The PR workflow is triggered by pull requests that modify Go code, YAML files, or the Makefile. It consists of several jobs:

1. **Build Jobs**:
   - `build_minikube_test_binaries`: Builds the test binaries needed for integration testing
   - `build_minikube`: Performs a cross-platform build of minikube
   
2. **Code Quality Jobs**:
   - `lint`: Runs code linters to ensure code quality
   - `unit_test`: Executes unit tests

3. **Functional Test Jobs**:
   - `functional_docker_ubuntu`: Tests on Ubuntu using Docker driver
   - `functional_docker_containerd_ubuntu`: Tests with Docker driver and containerd runtime
   - `functional_docker_rootless_containerd_ubuntu`: Tests Docker in rootless mode
   - `functional_podman_ubuntu`: Tests with Podman driver
   - `functional_baremetal_ubuntu22_04`: Tests the "none" driver (baremetal)

4. **Report Collection**:
   - `upload_all_reports`: Collects and aggregates all test reports

Sources: [.github/workflows/pr.yml:19-675]()

#### Master Workflow

The Master workflow has identical structure to the PR workflow but is triggered on pushes to the master branch. It ensures that the master branch remains in a stable state.

Sources: [.github/workflows/master.yml:19-675]()

#### Functional Verified Workflow

This workflow runs only on PRs with the `ok-to-test` label and performs additional validation on ARM64 architectures using self-hosted runners.

Sources: [.github/workflows/functional_verified.yml:31-215]()

### Automated Maintenance Workflows

```mermaid
graph TD
    schedule["Scheduled Trigger"] --> updates["Update Tasks"]
    manual["Manual Trigger"] --> updates
    
    updates --> deps["Dependency Updates"]
    updates --> k8s["Kubernetes Updates"]
    updates --> docs["Documentation Updates"]
    updates --> benchmarks["Benchmark Updates"]
    
    deps --> golang["Update Go Version"]
    deps --> golint["Update Golint"]
    deps --> other["Other Tools"]
    
    k8s --> versions["K8s Versions"]
    k8s --> kubeadm["Kubeadm Constants"]
    
    docs --> gen_docs["Generate Docs"]
    docs --> translations["Validate Translations"]
    
    benchmarks --> time_k8s["Time-to-K8s"]
    benchmarks --> leaderboard["Update Leaderboard"]
    
    golang --> create_pr["Create PR"]
    golint --> create_pr
    other --> create_pr
    versions --> create_pr
    kubeadm --> create_pr
    gen_docs --> create_pr
    time_k8s --> create_pr
    leaderboard --> create_pr
```

Sources: [.github/workflows/update-golang-version.yml](), [.github/workflows/update-k8s-versions.yml](), [.github/workflows/docs.yml](), [.github/workflows/time-to-k8s.yml]()

Several maintenance workflows run on a schedule:

1. **Dependency Updates**:
   - Update Go version ([.github/workflows/update-golang-version.yml]())
   - Update golint ([.github/workflows/update-golint-version.yml]())
   - Update gopogh ([.github/workflows/update-gopogh-version.yml]())
   - Update gotestsum ([.github/workflows/update-gotestsum-version.yml]())
   - Update GitHub CLI ([.github/workflows/update-gh-version.yml]())

2. **Kubernetes Updates**:
   - Update K8s versions ([.github/workflows/update-k8s-versions.yml]())
   - Update kubeadm constants ([.github/workflows/update-kubeadm-constants.yml]())

3. **Documentation**:
   - Generate docs ([.github/workflows/docs.yml]())
   - Validate translations ([.github/workflows/translations.yml]())

4. **Benchmarks and Statistics**:
   - Time-to-K8s benchmarks ([.github/workflows/time-to-k8s.yml](), [.github/workflows/time-to-k8s-public-chart.yml]())
   - Contributor leaderboards ([.github/workflows/leaderboard.yml](), [.github/workflows/yearly-leaderboard.yml]())

These workflows automatically create pull requests when updates are detected, using the minikube-bot account.

## Jenkins Integration

Jenkins provides platform-specific integration testing across various operating systems, hypervisors, and container runtimes.

### Jenkins Architecture

```mermaid
graph TD
    trigger["Test Trigger"] --> set_pending["Set Pending Status"]
    set_pending --> os_testing["OS-Specific Testing"]
    
    os_testing --> linux["Linux Tests"]
    os_testing --> macos["macOS Tests"]
    os_testing --> windows["Windows Tests"]
    
    linux --> linux_kvm["KVM Driver"]
    linux --> linux_none["None Driver"]
    linux --> linux_docker["Docker Driver"]
    linux --> linux_vbox["VirtualBox Driver"]
    
    macos --> mac_hyperkit["HyperKit Driver"]
    macos --> mac_docker["Docker Driver"]
    macos --> mac_vbox["VirtualBox Driver"]
    
    windows --> win_hyperv["Hyper-V Driver"]
    windows --> win_docker["Docker Driver"]
    windows --> win_vbox["VirtualBox Driver"]
    
    linux_kvm --> common["Common Test Script"]
    linux_none --> common
    linux_docker --> common
    linux_vbox --> common
    mac_hyperkit --> common
    mac_docker --> common
    mac_vbox --> common
    win_hyperv --> win_common["Windows Common Script"]
    win_docker --> win_common
    win_vbox --> win_common
    
    common --> collect_reports["Collect Reports"]
    win_common --> collect_reports
    
    collect_reports --> upload_reports["Upload Reports"]
    upload_reports --> update_status["Update GitHub Status"]
```

Sources: [hack/jenkins/common.sh](), [hack/jenkins/common.ps1](), [hack/jenkins/minikube_set_pending.sh]()

### Jenkins Job Execution Flow

1. **Initialization**:
   - First, the `minikube_set_pending.sh` script sets GitHub status to "pending" for all test environments
   - Platform-specific scripts initialize the testing environment

2. **Test Execution**:
   - The `common.sh` (Linux/macOS) or `common.ps1` (Windows) handles:
     - Downloading test binaries from Google Cloud Storage
     - Cleaning up stale test environments
     - Running integration tests with the appropriate driver
     - Generating test reports

3. **Reporting**:
   - The `common.sh`/`common.ps1` scripts:
     - Generate HTML test reports using gopogh
     - Upload results to Google Cloud Storage
     - Update GitHub commit status with test results

Sources: [hack/jenkins/common.sh:19-522](), [hack/jenkins/common.ps1:15-139]()

### Platform-Specific Test Scripts

Each platform and driver combination has a dedicated script:

1. **Linux**:
   - KVM: [hack/jenkins/linux_integration_tests_kvm.sh]()
   - None driver: [hack/jenkins/linux_integration_tests_none.sh]()
   - VirtualBox: [hack/jenkins/linux_integration_tests_virtualbox.sh]()

2. **macOS**:
   - HyperKit: [hack/jenkins/osx_integration_tests_hyperkit.sh]()
   - VirtualBox: [hack/jenkins/osx_integration_tests_virtualbox.sh]()
   - Docker: [hack/jenkins/osx_integration_tests_docker.sh]()

3. **Windows**:
   - Docker: [hack/jenkins/windows_integration_test_docker.ps1]()
   - Hyper-V: [hack/jenkins/windows_integration_test_hyperv.ps1]()
   - VirtualBox: [hack/jenkins/windows_integration_test_virtualbox.ps1]()

### Common Script Features

The `common.sh` script (and its Windows equivalent `common.ps1`) provides core functionality:

1. **Environment Setup**: Sets environment variables and paths
   ```bash
   readonly OS_ARCH="${OS}-${ARCH}"
   readonly TEST_ROOT="${HOME}/minikube-integration"
   readonly TEST_HOME="${TEST_ROOT}/${MINIKUBE_LOCATION}-$$"
   ```

2. **GitHub Status Management**: Updates PR status
   ```bash
   function retry_github_status() {
     local commit=$1
     local context=$2
     local state=$3
     local token=$4
     local target=$5
     local desc=$6
     # ... logic to update GitHub status
   }
   ```

3. **Test Execution**: Runs tests with appropriate parameters
   ```bash
   gotestsum --jsonfile "${JSON_OUT}" -f standard-verbose --raw-command -- \
     go tool test2json -t \
     ${E2E_BIN} \
       -minikube-start-args="--driver=${DRIVER} ${EXTRA_START_ARGS}" \
       -test.timeout=${TIMEOUT} -test.v \
       ${EXTRA_TEST_ARGS} \
       -binary="${MINIKUBE_BIN}" 2>&1 \
     | tee "${TEST_OUT}"
   ```

4. **Result Processing**: Generates and uploads test reports
   ```bash
   gopogh -in "${JSON_OUT}" -out_html "${HTML_OUT}" -out_summary "${SUMMARY_OUT}" -name "${JOB_NAME}" -pr "${MINIKUBE_LOCATION}" -repo github.com/kubernetes/minikube/  -details "${COMMIT}:$(date +%Y-%m-%d):${ROOT_JOB_ID}"
   ```

Sources: [hack/jenkins/common.sh:45-521](), [hack/jenkins/common.ps1:16-135]()

## Testing Matrix

Minikube employs a comprehensive testing matrix covering different operating systems, drivers, and container runtimes:

```mermaid
graph TD
    subgraph "Operating Systems"
        linux["Linux"]
        macos["macOS"]
        windows["Windows"]
    end
    
    subgraph "Drivers"
        docker["Docker"]
        kvm["KVM"]
        hyperv["Hyper-V"]
        vbox["VirtualBox"]
        hyperkit["HyperKit"]
        none["None (Baremetal)"]
        podman["Podman"]
    end
    
    subgraph "Container Runtimes"
        docker_rt["Docker"]
        containerd["containerd"]
        crio["CRI-O"]
    end
    
    linux --- docker
    linux --- kvm
    linux --- vbox
    linux --- none
    linux --- podman
    
    macos --- hyperkit
    macos --- docker
    macos --- vbox
    
    windows --- docker
    windows --- hyperv
    windows --- vbox
    
    docker --- docker_rt
    docker --- containerd
    docker --- crio
```

Sources: [.github/workflows/pr.yml:98-642](), [hack/jenkins/minikube_set_pending.sh:29-46]()

### Specific Test Configurations

The CI/CD pipeline tests the following key configurations:

| Operating System | Driver | Container Runtime | Script/Workflow |
|-----------------|--------|-------------------|----------------|
| Linux | Docker | Docker | functional_docker_ubuntu |
| Linux | Docker | containerd | functional_docker_containerd_ubuntu |
| Linux | Docker (rootless) | containerd | functional_docker_rootless_containerd_ubuntu |
| Linux | Podman | - | functional_podman_ubuntu |
| Linux | None | - | functional_baremetal_ubuntu22_04 |
| Linux | KVM | - | linux_integration_tests_kvm.sh |
| Linux | VirtualBox | - | linux_integration_tests_virtualbox.sh |
| macOS | Docker | - | osx_integration_tests_docker.sh |
| macOS | HyperKit | - | osx_integration_tests_hyperkit.sh |
| macOS | VirtualBox | - | osx_integration_tests_virtualbox.sh |
| Windows | Docker | - | windows_integration_test_docker.ps1 |
| Windows | Hyper-V | - | windows_integration_test_hyperv.ps1 |
| Windows | VirtualBox | - | windows_integration_test_virtualbox.ps1 |

Sources: [.github/workflows/pr.yml:98-642](), [hack/jenkins/minikube_set_pending.sh:29-46]()

## Automated Maintenance

The minikube project uses several scheduled workflows for automated maintenance:

### Dependency Updates

Weekly workflows check for updates to various dependencies:

1. **Go Version**: Updates Go in all workflow files and build scripts
   ```yaml
   - name: Bump Golang Versions
     id: bumpGolang
     run: |
       echo "OLD_VERSION=$(DEP=go make get-dependency-version)" >> "$GITHUB_OUTPUT"
       make update-golang-version
       echo "NEW_VERSION=$(DEP=go make get-dependency-version)" >> "$GITHUB_OUTPUT"
   ```

2. **Tool Versions**: Updates linters, test runners, and other development tools
   - golint: [.github/workflows/update-golint-version.yml]()
   - gotestsum: [.github/workflows/update-gotestsum-version.yml]()
   - gopogh: [.github/workflows/update-gopogh-version.yml]()
   - gh (GitHub CLI): [.github/workflows/update-gh-version.yml]()

3. **Kubernetes Components**:
   - K8s versions: [.github/workflows/update-k8s-versions.yml]()
   - kubeadm constants: [.github/workflows/update-kubeadm-constants.yml]()

Sources: [.github/workflows/update-golang-version.yml:14-60](), [.github/workflows/update-k8s-versions.yml:14-51]()

### Documentation and Metrics

Several workflows maintain documentation and project metrics:

1. **Documentation**:
   - Generate documentation: [.github/workflows/docs.yml]()
   - Validate translations: [.github/workflows/translations.yml]()

2. **Performance Benchmarks**:
   - Time-to-K8s benchmarks: [.github/workflows/time-to-k8s.yml](), [.github/workflows/time-to-k8s-public-chart.yml]()

3. **Contributor Metrics**:
   - Release leaderboard: [.github/workflows/leaderboard.yml]()
   - Yearly leaderboard: [.github/workflows/yearly-leaderboard.yml]()

When updates are detected, these workflows automatically create pull requests using the minikube-bot account.

## File Organization

The CI/CD pipeline files are organized as follows:

```mermaid
graph TD
    subgraph ".github/workflows/"
        pr["pr.yml"]
        master["master.yml"]
        func_verified["functional_verified.yml"]
        build["build.yml"]
        docs["docs.yml"]
        update_files["update-*.yml files"]
        benchmark["time-to-k8s.yml"]
        leaderboard["leaderboard.yml"]
    end
    
    subgraph "hack/jenkins/"
        subgraph "Platform Scripts"
            linux_scripts["linux_integration_tests_*.sh"]
            osx_scripts["osx_integration_tests_*.sh"]
            win_scripts["windows_integration_test_*.ps1"]
        end
        
        subgraph "Common Scripts"
            common_sh["common.sh"]
            common_ps1["common.ps1"]
            set_pending["minikube_set_pending.sh"]
        end
        
        subgraph "installers/"
            docker_install["check_install_docker.sh"]
            gopogh_install["check_install_gopogh.sh"]
            golang_install["check_install_golang.sh"]
            gotestsum_install["check_install_gotestsum.sh"]
        end
    end
    
    Platform Scripts --> Common Scripts
    Common Scripts --> installers/
```

Sources: [.github/workflows/](), [hack/jenkins/]()

## Conclusion

The minikube CI/CD pipeline combines GitHub Actions and Jenkins to provide a comprehensive testing and automation infrastructure. This dual-system approach enables:

1. **Complete Environment Coverage**: Testing across all supported operating systems, drivers, and container runtimes
2. **Automated Quality Assurance**: Linting, unit testing, and functional testing for every PR
3. **Dependency Management**: Automated updates of project dependencies
4. **Documentation Maintenance**: Keeping documentation and translations up-to-date
5. **Performance Tracking**: Monitoring benchmark metrics over time

This robust CI/CD infrastructure helps maintain the quality and stability of minikube while reducing manual maintenance overhead.

---

# Page: GitHub Actions Workflows

# GitHub Actions Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/leaderboard.yml](.github/workflows/leaderboard.yml)
- [.github/workflows/time-to-k8s-public-chart.yml](.github/workflows/time-to-k8s-public-chart.yml)
- [.github/workflows/time-to-k8s.yml](.github/workflows/time-to-k8s.yml)
- [.github/workflows/translations.yml](.github/workflows/translations.yml)
- [.github/workflows/update-gh-version.yml](.github/workflows/update-gh-version.yml)
- [.github/workflows/update-golang-version.yml](.github/workflows/update-golang-version.yml)
- [.github/workflows/update-golint-version.yml](.github/workflows/update-golint-version.yml)
- [.github/workflows/update-gopogh-version.yml](.github/workflows/update-gopogh-version.yml)
- [.github/workflows/update-gotestsum-version.yml](.github/workflows/update-gotestsum-version.yml)
- [.github/workflows/update-k8s-versions.yml](.github/workflows/update-k8s-versions.yml)
- [.github/workflows/update-kubeadm-constants.yml](.github/workflows/update-kubeadm-constants.yml)
- [.github/workflows/yearly-leaderboard.yml](.github/workflows/yearly-leaderboard.yml)

</details>



This document describes the GitHub Actions workflows that provide continuous integration, automated dependency management, and release automation for the minikube project. For information about Jenkins-based integration testing that consumes the artifacts produced by these workflows, see [Jenkins Integration Testing](#10.2).

## Overview

The minikube project uses GitHub Actions for lightweight CI tasks including builds, linting, unit tests, automated dependency updates, documentation generation, and benchmarking. The workflows are defined in YAML files under [.github/workflows/]() and collectively handle:

- **Build and Validation**: Cross-platform compilation, linting, and unit testing
- **Dependency Updates**: Automated tracking and updating of Kubernetes versions, Go toolchain, and CI tools
- **Documentation**: Auto-generation of CLI documentation and translations
- **Benchmarking**: Performance tracking for time-to-k8s metrics
- **Site Maintenance**: Leaderboard updates and contributor statistics

All workflows use a consistent Go version defined in the environment variable `GO_VERSION` (currently `1.25.5`) and the Go proxy `GOPROXY: https://proxy.golang.org`.

## Workflow Categories and Trigger Patterns

```mermaid
graph TB
    subgraph "Trigger Types"
        Push["Push to master"]
        PR["Pull Request"]
        Schedule["Scheduled (cron)"]
        Release["Release Tag"]
        Manual["workflow_dispatch"]
    end
    
    subgraph "Build & Validation"
        BuildWorkflow["build.yml"]
        TranslationsWorkflow["translations.yml"]
    end
    
    subgraph "Automated Updates"
        K8sUpdate["update-k8s-versions.yml"]
        GoUpdate["update-golang-version.yml"]
        GolintUpdate["update-golint-version.yml"]
        GotestsumUpdate["update-gotestsum-version.yml"]
        GopughUpdate["update-gopogh-version.yml"]
        GhUpdate["update-gh-version.yml"]
        KubeadmUpdate["update-kubeadm-constants.yml"]
    end
    
    subgraph "Documentation"
        DocsWorkflow["docs.yml"]
        LeaderboardWorkflow["leaderboard.yml"]
        YearlyLeaderboard["yearly-leaderboard.yml"]
    end
    
    subgraph "Benchmarking"
        TimeToK8s["time-to-k8s.yml"]
        TimeToK8sPublic["time-to-k8s-public-chart.yml"]
    end
    
    Push --> BuildWorkflow
    Push --> DocsWorkflow
    Push --> LeaderboardWorkflow
    
    PR --> TranslationsWorkflow
    
    Schedule --> K8sUpdate
    Schedule --> GoUpdate
    Schedule --> GolintUpdate
    Schedule --> GotestsumUpdate
    Schedule --> GopughUpdate
    Schedule --> GhUpdate
    Schedule --> KubeadmUpdate
    Schedule --> YearlyLeaderboard
    Schedule --> TimeToK8sPublic
    
    Release --> TimeToK8s
    Release --> LeaderboardWorkflow
    
    Manual --> BuildWorkflow
    Manual --> DocsWorkflow
    Manual --> K8sUpdate
    Manual --> GoUpdate
    Manual --> GolintUpdate
    Manual --> GotestsumUpdate
    Manual --> GopughUpdate
    Manual --> GhUpdate
    Manual --> KubeadmUpdate
    Manual --> TimeToK8s
    Manual --> LeaderboardWorkflow
    Manual --> YearlyLeaderboard
    Manual --> TimeToK8sPublic
```

**Sources:** [.github/workflows/build.yml:2-12](), [.github/workflows/update-k8s-versions.yml:2-6](), [.github/workflows/time-to-k8s.yml:2-5](), [.github/workflows/leaderboard.yml:2-6]()

### Scheduled Workflow Timing

| Workflow | Schedule | Frequency | Purpose |
|----------|----------|-----------|---------|
| `update-k8s-versions.yml` | Mon 8:00 UTC | Weekly | Update Kubernetes versions |
| `update-golang-version.yml` | Mon 9:00 UTC | Weekly | Update Go toolchain |
| `update-gopogh-version.yml` | Mon 9:00 UTC | Weekly | Update gopogh test reporter |
| `update-kubeadm-constants.yml` | Mon 6:00 UTC | Weekly | Update kubeadm image constants |
| `update-golint-version.yml` | Sat 8:00 UTC | Weekly | Update golangci-lint |
| `update-gotestsum-version.yml` | Sat 8:00 UTC | Weekly | Update gotestsum |
| `update-gh-version.yml` | Sat 8:00 UTC | Weekly | Update GitHub CLI |
| `time-to-k8s-public-chart.yml` | Daily 2:00, 14:00 UTC | Twice daily | Benchmark time-to-k8s |
| `yearly-leaderboard.yml` | 2nd of month 0:00 UTC | Monthly | Update yearly contributor stats |

**Sources:** [.github/workflows/update-k8s-versions.yml:4-6](), [.github/workflows/update-golang-version.yml:4-6](), [.github/workflows/update-golint-version.yml:4-6](), [.github/workflows/time-to-k8s-public-chart.yml:4-6]()

## Build and Validation Workflows

### build.yml - Main Build Workflow

The primary build workflow runs on every push to `master` and produces cross-compiled binaries for consumption by Jenkins integration tests.

```mermaid
graph LR
    subgraph "Trigger Events"
        PushMaster["push to master<br/>(go files, Makefile)"]
        WorkflowDispatch["workflow_dispatch"]
    end
    
    subgraph "Job: build_minikube"
        Checkout["actions/checkout"]
        SetupGo["actions/setup-go<br/>GO_VERSION: 1.25.5"]
        DownloadDeps["go mod download"]
        MakeCross["make cross<br/>make e2e-cross"]
        CopyTestdata["cp test/integration/testdata"]
        UploadArtifact["actions/upload-artifact<br/>name: minikube_binaries<br/>path: out/"]
    end
    
    subgraph "Job: lint"
        LintCheckout["actions/checkout"]
        LintSetup["actions/setup-go<br/>Install libvirt-dev"]
        LintRun["make test<br/>TESTSUITE=lintall"]
    end
    
    subgraph "Job: unit_test"
        UnitCheckout["actions/checkout"]
        UnitSetup["actions/setup-go<br/>Install libvirt-dev"]
        UnitRun["make test<br/>TESTSUITE=unittest"]
    end
    
    PushMaster --> Checkout
    WorkflowDispatch --> Checkout
    
    Checkout --> SetupGo
    SetupGo --> DownloadDeps
    DownloadDeps --> MakeCross
    MakeCross --> CopyTestdata
    CopyTestdata --> UploadArtifact
    
    PushMaster --> LintCheckout
    LintCheckout --> LintSetup
    LintSetup --> LintRun
    
    PushMaster --> UnitCheckout
    UnitCheckout --> UnitSetup
    UnitSetup --> UnitRun
```

**Sources:** [.github/workflows/build.yml:1-82]()

#### Key Components

**build_minikube Job**
- Runs on `ubuntu-22.04` [.github/workflows/build.yml:21]()
- Executes `make cross` to build minikube binaries for all supported platforms (16 platform/architecture combinations) [.github/workflows/build.yml:31]()
- Executes `make e2e-cross` to build end-to-end test binaries [.github/workflows/build.yml:32]()
- Copies test data from [test/integration/testdata/]() [.github/workflows/build.yml:33]()
- Uploads artifacts to the `minikube_binaries` artifact store [.github/workflows/build.yml:42-45]()
- These artifacts are later downloaded by Jenkins for integration testing

**lint Job**
- Installs `libvirt-dev` system dependency required for KVM driver compilation [.github/workflows/build.yml:54-56]()
- Runs `make test` with `TESTSUITE=lintall` [.github/workflows/build.yml:60-62]()
- Configured with `continue-on-error: false` to fail the workflow on lint errors [.github/workflows/build.yml:63]()

**unit_test Job**
- Similar setup to lint job with libvirt installation [.github/workflows/build.yml:71-74]()
- Runs `make test` with `TESTSUITE=unittest` [.github/workflows/build.yml:78-80]()

**Sources:** [.github/workflows/build.yml:20-82]()

### translations.yml - Translation Validation

Validates translation files when pull requests modify [translations/]() directory.

```mermaid
graph LR
    PRTranslations["PR with changes<br/>to translations/**"]
    Checkout["actions/checkout"]
    Setup["actions/setup-go<br/>Install libvirt-dev"]
    UnitTest["make test<br/>TESTSUITE=unittest"]
    
    PRTranslations --> Checkout
    Checkout --> Setup
    Setup --> UnitTest
```

**Sources:** [.github/workflows/translations.yml:1-32]()

This workflow ensures that translation files don't break unit tests by running the full unit test suite when translations are modified [.github/workflows/translations.yml:4-6]().

## Automated Dependency Update Workflows

All dependency update workflows follow a common pattern: check for new versions, update files if necessary, and create an automated pull request via `minikube-bot`.

### Common Update Workflow Pattern

```mermaid
graph TB
    Trigger["Cron Schedule<br/>or workflow_dispatch"]
    Checkout["actions/checkout"]
    SetupGo["actions/setup-go"]
    GetOldVersion["Get current version<br/>DEP=<tool> make get-dependency-version"]
    RunUpdate["Run update script<br/>make update-<tool>-version"]
    GetNewVersion["Get updated version<br/>DEP=<tool> make get-dependency-version"]
    CheckChanges{"Git changes<br/>detected?"}
    CreatePR["peter-evans/create-pull-request<br/>Token: MINIKUBE_BOT_PAT<br/>Branch: auto_bump_<tool>_version<br/>Push to: minikube-bot/minikube"]
    End["End"]
    
    Trigger --> Checkout
    Checkout --> SetupGo
    SetupGo --> GetOldVersion
    GetOldVersion --> RunUpdate
    RunUpdate --> GetNewVersion
    GetNewVersion --> CheckChanges
    CheckChanges -->|Yes| CreatePR
    CheckChanges -->|No| End
    CreatePR --> End
```

**Sources:** [.github/workflows/update-golang-version.yml:13-60](), [.github/workflows/update-golint-version.yml:13-48](), [.github/workflows/update-gotestsum-version.yml:13-48]()

### update-k8s-versions.yml - Kubernetes Version Updates

Scheduled every Monday at 8:00 UTC to track new Kubernetes releases.

**Process:**
1. Runs `make update-kubernetes-version` which queries the Kubernetes GitHub API for new releases [.github/workflows/update-k8s-versions.yml:24]()
2. Updates constants in minikube source code defining supported Kubernetes versions
3. Extracts PR title from the make command output [.github/workflows/update-k8s-versions.yml:25-26]()
4. Creates PR with labels `ok-to-test,kind/feature` [.github/workflows/update-k8s-versions.yml:44]()
5. PR body references the workflow file and includes git diff [.github/workflows/update-k8s-versions.yml:45-51]()

**Sources:** [.github/workflows/update-k8s-versions.yml:1-52]()

### update-golang-version.yml - Go Toolchain Updates

Updates Go version to match Kubernetes project's toolchain, scheduled Monday at 9:00 UTC.

**Special Features:**
- Captures both old and new versions for PR title [.github/workflows/update-golang-version.yml:24-30]()
- After PR creation, adds comment `ok-to-build-image` to trigger image rebuilds [.github/workflows/update-golang-version.yml:50-60]()
- Uses `actions/github-script` to add the comment programmatically [.github/workflows/update-golang-version.yml:50]()

**Sources:** [.github/workflows/update-golang-version.yml:1-61]()

### Tool Version Update Workflows

Four workflows update development tools used in CI, all scheduled for Saturday at 8:00 UTC:

| Workflow | Tool | Repository | Purpose |
|----------|------|------------|---------|
| `update-golint-version.yml` | golangci-lint | golangci/golangci-lint | Static analysis linter |
| `update-gotestsum-version.yml` | gotestsum | gotestyourself/gotestsum | Test output summarizer |
| `update-gopogh-version.yml` | gopogh | medyagh/gopogh | Test report generator |
| `update-gh-version.yml` | gh | cli/cli | GitHub CLI tool |

All follow the identical pattern shown in the common workflow diagram above.

**Sources:** [.github/workflows/update-golint-version.yml:1-48](), [.github/workflows/update-gotestsum-version.yml:1-48](), [.github/workflows/update-gopogh-version.yml:1-48](), [.github/workflows/update-gh-version.yml:1-48]()

### update-kubeadm-constants.yml - Image Constants

Updates image references for kubeadm-managed Kubernetes components, scheduled Monday at 6:00 UTC.

Runs `make update-kubeadm-constants` which updates hard-coded image references for components like:
- kube-apiserver
- kube-controller-manager
- kube-scheduler
- kube-proxy
- etcd
- CoreDNS

**Sources:** [.github/workflows/update-kubeadm-constants.yml:1-49]()

## Documentation and Site Maintenance Workflows

### docs.yml - Documentation Generation

Automatically regenerates CLI documentation and translations when pushed to master.

```mermaid
graph LR
    PushMaster["push to master<br/>or workflow_dispatch"]
    Checkout["actions/checkout"]
    SetupGo["actions/setup-go"]
    MakeGenDocs["make generate-docs"]
    CaptureChanges["Capture git status"]
    CheckChanges{"Changes<br/>detected?"}
    CreatePR["create-pull-request<br/>branch: gendocs<br/>title: docs: Update auto-generated docs"]
    End["End"]
    
    PushMaster --> Checkout
    Checkout --> SetupGo
    SetupGo --> MakeGenDocs
    MakeGenDocs --> CaptureChanges
    CaptureChanges --> CheckChanges
    CheckChanges -->|Yes| CreatePR
    CheckChanges -->|No| End
```

**Sources:** [.github/workflows/docs.yml:1-51]()

This workflow ensures documentation stays in sync with code changes. It only runs if `github.repository == 'kubernetes/minikube'` to prevent forks from triggering it [.github/workflows/docs.yml:15]().

### leaderboard.yml - Post-Release Contributor Stats

Triggered on tag push (excluding beta releases) to update contributor leaderboard.

**Key Features:**
- Filters out beta tags using `tags-ignore: 'v*-beta.*'` [.github/workflows/leaderboard.yml:5-6]()
- Runs `make update-leaderboard` which queries GitHub API [.github/workflows/leaderboard.yml:24]()
- Requires `GITHUB_TOKEN: ${{ secrets.MINIKUBE_BOT_PAT }}` for API access [.github/workflows/leaderboard.yml:31]()
- Creates PR titled `site: Add leaderboard for ${{ github.ref_name }} (Post-release)` [.github/workflows/leaderboard.yml:44]()

**Sources:** [.github/workflows/leaderboard.yml:1-52]()

### yearly-leaderboard.yml - Annual Statistics

Scheduled monthly on the 2nd to update yearly contributor statistics.

**Special Requirements:**
- Runs only on main repository: `if: github.repository == 'kubernetes/minikube'` [.github/workflows/yearly-leaderboard.yml:15]()
- Requires AWS credentials for data storage [.github/workflows/yearly-leaderboard.yml:18-20]()
- Installs `ncal` utility before running [.github/workflows/yearly-leaderboard.yml:29]()
- Runs `make update-yearly-leaderboard` [.github/workflows/yearly-leaderboard.yml:30]()

**Sources:** [.github/workflows/yearly-leaderboard.yml:1-54]()

## Benchmarking Workflows

### time-to-k8s.yml - Release Benchmarking

Triggered on release publication to benchmark cluster startup time for the new version.

```mermaid
graph LR
    Release["release event<br/>types: released"]
    Checkout["actions/checkout"]
    CheckoutSubmodules["git submodule update --init"]
    SetupGo["actions/setup-go"]
    RunBenchmark["./hack/benchmark/time-to-k8s/<br/>time-to-k8s.sh"]
    CaptureVersion["minikube version --short"]
    CreatePR["create-pull-request<br/>branch: addTimeToK8s<version><br/>title: site: Add time-to-k8s benchmark"]
    
    Release --> Checkout
    Checkout --> CheckoutSubmodules
    CheckoutSubmodules --> SetupGo
    SetupGo --> RunBenchmark
    RunBenchmark --> CaptureVersion
    CaptureVersion --> CreatePR
```

**Sources:** [.github/workflows/time-to-k8s.yml:1-41]()

The benchmark script [./hack/benchmark/time-to-k8s/time-to-k8s.sh]() measures the time from `minikube start` command to a fully functional Kubernetes cluster.

### time-to-k8s-public-chart.yml - Continuous Performance Tracking

Scheduled twice daily (2:00 and 14:00 UTC) to track time-to-k8s metrics across driver and runtime combinations.

**Job Matrix:**

| Job Name | Runner | Driver | Runtimes | AWS Access |
|----------|--------|--------|----------|------------|
| `time-to-k8s-public-chart-docker` | ubuntu-22.04 | docker | docker, containerd | Yes |
| `time-to-k8s-public-chart-virtualbox` | macos-12 | virtualbox | docker, containerd | Yes |

**Ubuntu Docker Job:**
- Benchmarks Docker driver with Docker runtime [.github/workflows/time-to-k8s-public-chart.yml:27-28]()
- Benchmarks Docker driver with containerd runtime [.github/workflows/time-to-k8s-public-chart.yml:30-31]()

**macOS VirtualBox Job:**
- Installs kubectl manually [.github/workflows/time-to-k8s-public-chart.yml:41-46]()
- Disables macOS firewall to avoid networking issues [.github/workflows/time-to-k8s-public-chart.yml:50-53]()
- Benchmarks VirtualBox driver with Docker runtime [.github/workflows/time-to-k8s-public-chart.yml:55-56]()
- Benchmarks VirtualBox driver with containerd runtime [.github/workflows/time-to-k8s-public-chart.yml:58-59]()

All jobs execute [./hack/benchmark/time-to-k8s/public-chart/public-chart.sh]() with driver and runtime parameters, uploading results to AWS S3.

**Sources:** [.github/workflows/time-to-k8s-public-chart.yml:1-60]()

## Common Patterns and Infrastructure

### GitHub Actions Reusable Components

**Checkout Action:**
All workflows use `actions/checkout@8e8c483db84b4bee98b60c0593521ed34d9990e8` pinned to specific SHA for security [.github/workflows/build.yml:23]().

**Go Setup Action:**
All workflows use `actions/setup-go@4dc6199c7b1a012772edbd06daecab0f50c9053c` with `go-version: ${{env.GO_VERSION}}` [.github/workflows/build.yml:24-26]().

**PR Creation Action:**
Automated PRs use `peter-evans/create-pull-request@98357b18bf14b5342f975ff684046ec3b2a07725` [.github/workflows/docs.yml:33]().

### Authentication and Secrets

**MINIKUBE_BOT_PAT:**
Personal access token for `minikube-bot` user, used to:
- Create pull requests from fork [.github/workflows/update-k8s-versions.yml:35]()
- Push to `minikube-bot/minikube` fork [.github/workflows/update-k8s-versions.yml:40]()
- Access GitHub API for release queries [.github/workflows/leaderboard.yml:31]()

**AWS Credentials:**
Used by benchmarking workflows to store results:
- `AWS_ACCESS_KEY_ID` [.github/workflows/time-to-k8s-public-chart.yml:18]()
- `AWS_SECRET_ACCESS_KEY` [.github/workflows/time-to-k8s-public-chart.yml:19]()
- `AWS_DEFAULT_REGION: 'us-west-1'` [.github/workflows/time-to-k8s-public-chart.yml:20]()

### Pull Request Configuration Pattern

Automated PRs follow a consistent pattern:

```yaml
token: ${{ secrets.MINIKUBE_BOT_PAT }}
commit-message: <descriptive message>
committer: minikube-bot <minikube-bot@google.com>
author: minikube-bot <minikube-bot@google.com>
branch: <unique-branch-name>
push-to-fork: minikube-bot/minikube
base: master
delete-branch: true
title: <descriptive-title>
body: |
  <explanation and git diff>
```

This pattern ensures:
- All automated PRs are attributed to `minikube-bot` [.github/workflows/update-k8s-versions.yml:37-38]()
- Changes are pushed to the bot's fork rather than the main repository [.github/workflows/update-k8s-versions.yml:40]()
- Branches are automatically cleaned up after merge [.github/workflows/update-k8s-versions.yml:42]()
- PR bodies include detailed change information [.github/workflows/update-k8s-versions.yml:45-51]()

**Sources:** [.github/workflows/update-k8s-versions.yml:33-51]()

### Workflow Permissions

All workflows define minimal permissions using the `permissions` key:

```yaml
permissions:
  contents: read
```

This follows the principle of least privilege, granting only read access to repository contents [.github/workflows/build.yml:16-17](). Write access is handled via the `MINIKUBE_BOT_PAT` token when creating PRs.

## Integration with Build System

GitHub Actions workflows integrate with the Makefile-based build system (documented in [Makefile Build Orchestration](#8.1)) through specific make targets:

| Workflow | Make Target | Purpose |
|----------|-------------|---------|
| `build.yml` | `make cross` | Cross-compile minikube binaries |
| `build.yml` | `make e2e-cross` | Cross-compile e2e test binaries |
| `build.yml` | `make test` | Run linting and unit tests |
| `docs.yml` | `make generate-docs` | Generate CLI documentation |
| `update-k8s-versions.yml` | `make update-kubernetes-version` | Update K8s versions |
| `update-golang-version.yml` | `make update-golang-version` | Update Go toolchain |
| `leaderboard.yml` | `make update-leaderboard` | Generate contributor stats |
| `*-version.yml` | `make get-dependency-version` | Query current tool version |

**Sources:** [.github/workflows/build.yml:31-32](), [.github/workflows/docs.yml:25](), [.github/workflows/update-k8s-versions.yml:24](), [.github/workflows/update-golang-version.yml:25]()

### Artifact Flow to Jenkins

The `build_minikube` job produces artifacts consumed by Jenkins integration tests:

```mermaid
graph LR
    BuildJob["build.yml:<br/>build_minikube job"]
    MakeCross["make cross<br/>make e2e-cross"]
    ArtifactUpload["Upload artifact:<br/>minikube_binaries"]
    Jenkins["Jenkins Pipeline"]
    DownloadArtifact["Download artifacts<br/>from GitHub Actions"]
    IntegrationTests["Run integration tests<br/>across driver matrix"]
    
    BuildJob --> MakeCross
    MakeCross --> ArtifactUpload
    ArtifactUpload --> Jenkins
    Jenkins --> DownloadArtifact
    DownloadArtifact --> IntegrationTests
```

**Sources:** [.github/workflows/build.yml:42-45]()

The uploaded artifact includes:
- Cross-compiled minikube binaries for all platforms in [out/]() directory
- E2E test binaries
- Test data from [test/integration/testdata/]()

These artifacts are downloaded by Jenkins jobs which run comprehensive integration tests across multiple driver, runtime, and platform combinations, as documented in [Jenkins Integration Testing](#10.2).

---

# Page: Jenkins Integration Testing

# Jenkins Integration Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hack/jenkins/common.ps1](hack/jenkins/common.ps1)
- [hack/jenkins/common.sh](hack/jenkins/common.sh)
- [hack/jenkins/installers/check_install_docker.sh](hack/jenkins/installers/check_install_docker.sh)
- [hack/jenkins/installers/check_install_gopogh.sh](hack/jenkins/installers/check_install_gopogh.sh)
- [hack/jenkins/installers/check_install_gotestsum.sh](hack/jenkins/installers/check_install_gotestsum.sh)
- [hack/jenkins/linux_integration_tests_docker_arm64.sh](hack/jenkins/linux_integration_tests_docker_arm64.sh)
- [hack/jenkins/linux_integration_tests_docker_containerd_arm64.sh](hack/jenkins/linux_integration_tests_docker_containerd_arm64.sh)
- [hack/jenkins/linux_integration_tests_docker_crio_arm64.sh](hack/jenkins/linux_integration_tests_docker_crio_arm64.sh)
- [hack/jenkins/linux_integration_tests_kvm.sh](hack/jenkins/linux_integration_tests_kvm.sh)
- [hack/jenkins/linux_integration_tests_none.sh](hack/jenkins/linux_integration_tests_none.sh)
- [hack/jenkins/linux_integration_tests_virtualbox.sh](hack/jenkins/linux_integration_tests_virtualbox.sh)
- [hack/jenkins/minikube_cross_build_and_upload.sh](hack/jenkins/minikube_cross_build_and_upload.sh)
- [hack/jenkins/minikube_set_pending.sh](hack/jenkins/minikube_set_pending.sh)
- [hack/jenkins/osx_integration_tests_docker.sh](hack/jenkins/osx_integration_tests_docker.sh)
- [hack/jenkins/osx_integration_tests_hyperkit.sh](hack/jenkins/osx_integration_tests_hyperkit.sh)
- [hack/jenkins/osx_integration_tests_virtualbox.sh](hack/jenkins/osx_integration_tests_virtualbox.sh)
- [hack/jenkins/release_build_and_upload.sh](hack/jenkins/release_build_and_upload.sh)
- [hack/jenkins/release_github_page.sh](hack/jenkins/release_github_page.sh)
- [hack/jenkins/setup_docker_desktop_windows.ps1](hack/jenkins/setup_docker_desktop_windows.ps1)
- [hack/jenkins/upload_integration_report.sh](hack/jenkins/upload_integration_report.sh)
- [hack/jenkins/windows_integration_test_docker.ps1](hack/jenkins/windows_integration_test_docker.ps1)
- [hack/jenkins/windows_integration_test_hyperv.ps1](hack/jenkins/windows_integration_test_hyperv.ps1)
- [hack/jenkins/windows_integration_test_virtualbox.ps1](hack/jenkins/windows_integration_test_virtualbox.ps1)

</details>



## Purpose and Scope

This document describes the Jenkins-based integration testing infrastructure that validates minikube functionality across multiple platforms, drivers, and container runtimes. The Jenkins pipeline downloads pre-built artifacts from GitHub Actions (see [GitHub Actions Workflows](#10.1)), executes comprehensive integration tests, generates reports, and updates GitHub PR statuses.

For information about the integration test architecture and test structure itself, see [Integration Test Architecture](#9.1). For build artifact creation, see [Makefile Build Orchestration](#8.1).

## System Architecture

The Jenkins integration testing system consists of three main components: artifact distribution via Google Cloud Storage (GCS), parallel test execution across multiple platforms, and centralized result aggregation.

```mermaid
graph TB
    subgraph "Artifact Creation"
        GHA["GitHub Actions Build<br/>minikube_cross_build_and_upload.sh"]
        Binaries["minikube-{OS}-{ARCH}<br/>e2e-{OS}-{ARCH}"]
        Testdata["testdata/<br/>test fixtures"]
    end
    
    subgraph "GCS Artifact Storage"
        GCSBucket["gs://minikube-builds/<br/>{PR_ID}/"]
        GCSLogs["gs://minikube-builds/logs/<br/>{PR_ID}/{BUILD_ID}/"]
    end
    
    subgraph "Jenkins Test Matrix"
        SetPending["minikube_set_pending.sh<br/>Sets GitHub status to 'pending'"]
        
        LinuxKVM["linux_integration_tests_kvm.sh<br/>JOB_NAME: KVM_Linux"]
        LinuxDocker["linux_integration_tests_docker.sh<br/>JOB_NAME: Docker_Linux"]
        LinuxNone["linux_integration_tests_none.sh<br/>JOB_NAME: none_Linux"]
        WinDocker["windows_integration_test_docker.ps1<br/>JOB_NAME: Docker_Windows"]
        WinHyperV["windows_integration_test_hyperv.ps1<br/>JOB_NAME: Hyper-V_Windows"]
    end
    
    subgraph "Test Execution on Each Node"
        CommonScript["common.sh / common.ps1<br/>Main test orchestration"]
        E2EBinary["e2e-{OS}-{ARCH}<br/>Integration test binary"]
        Gotestsum["gotestsum<br/>Test runner with JSON output"]
    end
    
    subgraph "Result Processing"
        Gopogh["gopogh<br/>Report generator"]
        Reports["HTML + JSON reports"]
        GCSUpload["Upload to GCS<br/>gs://.../logs/{JOB_NAME}.html"]
        GitHubStatus["GitHub Status API<br/>retry_github_status()"]
    end
    
    GHA --> Binaries
    GHA --> Testdata
    Binaries --> GCSBucket
    Testdata --> GCSBucket
    
    SetPending --> GCSLogs
    SetPending -.-> GitHubStatus
    
    GCSBucket --> LinuxKVM
    GCSBucket --> LinuxDocker
    GCSBucket --> LinuxNone
    GCSBucket --> WinDocker
    GCSBucket --> WinHyperV
    
    LinuxKVM --> CommonScript
    LinuxDocker --> CommonScript
    LinuxNone --> CommonScript
    WinDocker --> CommonScript
    WinHyperV --> CommonScript
    
    CommonScript --> E2EBinary
    E2EBinary --> Gotestsum
    Gotestsum --> Gopogh
    Gopogh --> Reports
    Reports --> GCSUpload
    GCSUpload -.-> GitHubStatus
```

**Sources:** [hack/jenkins/common.sh:1-534](), [hack/jenkins/common.ps1:1-141](), [hack/jenkins/minikube_set_pending.sh:1-94](), [hack/jenkins/minikube_cross_build_and_upload.sh:1-91]()

## Test Job Configuration

Jenkins maintains a matrix of test jobs covering different platform, driver, and runtime combinations. Each job is identified by a unique `JOB_NAME` that corresponds to a GitHub status check.

### Supported Test Configurations

| Platform | Driver | Runtime | Job Name | Script |
|----------|--------|---------|----------|--------|
| Linux (amd64) | KVM2 | docker | `KVM_Linux` | `linux_integration_tests_kvm.sh` |
| Linux (amd64) | KVM2 | containerd | `KVM_Linux_containerd` | `linux_integration_tests_kvm_containerd.sh` |
| Linux (amd64) | KVM2 | cri-o | `KVM_Linux_crio` | `linux_integration_tests_kvm_crio.sh` |
| Linux (amd64) | None | docker | `none_Linux` | `linux_integration_tests_none.sh` |
| Linux (amd64) | Docker | docker | `Docker_Linux` | `linux_integration_tests_docker.sh` |
| Linux (amd64) | Docker | containerd | `Docker_Linux_containerd` | `linux_integration_tests_docker_containerd.sh` |
| Linux (amd64) | Docker | cri-o | `Docker_Linux_crio` | `linux_integration_tests_docker_crio.sh` |
| Linux (arm64) | Docker | docker | `Docker_Linux_docker_arm64` | `linux_integration_tests_docker_arm64.sh` |
| Linux (arm64) | Docker | containerd | `Docker_Linux_containerd_arm64` | `linux_integration_tests_docker_containerd_arm64.sh` |
| Linux (arm64) | Docker | cri-o | `Docker_Linux_crio_arm64` | `linux_integration_tests_docker_crio_arm64.sh` |
| Windows | Docker | docker | `Docker_Windows` | `windows_integration_test_docker.ps1` |
| Windows | Hyper-V | docker | `Hyper-V_Windows` | `windows_integration_test_hyperv.ps1` |
| macOS | Hyperkit | docker | `Hyperkit_macOS` | `osx_integration_tests_hyperkit.sh` |
| macOS | Docker | docker | `Docker_macOS` | `osx_integration_tests_docker.sh` |

**Sources:** [hack/jenkins/minikube_set_pending.sh:29-46](), [hack/jenkins/linux_integration_tests_kvm.sh:1-41](), [hack/jenkins/linux_integration_tests_none.sh:1-104](), [hack/jenkins/windows_integration_test_docker.ps1:1-25]()

## Test Execution Flow

### Environment Variables

Each test job requires specific environment variables that configure the test execution:

| Variable | Description | Example |
|----------|-------------|---------|
| `OS` | Operating system | `linux`, `darwin`, `windows` |
| `ARCH` | Architecture | `amd64`, `arm64` |
| `DRIVER` | minikube driver | `docker`, `kvm2`, `hyperkit`, `hyperv`, `none` |
| `CONTAINER_RUNTIME` | Container runtime | `docker`, `containerd`, `crio` |
| `JOB_NAME` | Unique job identifier | `Docker_Linux`, `KVM_Linux_containerd` |
| `MINIKUBE_LOCATION` | GCS path prefix | `${ghprbPullId}` or `master` |
| `COMMIT` | Git commit hash | `${ghprbActualCommit}` |
| `ROOT_JOB_ID` | Jenkins build number | `${BUILD_NUMBER}` |
| `EXTRA_START_ARGS` | Additional minikube flags | `--bootstrapper=kubeadm` |
| `EXTRA_TEST_ARGS` | Additional test flags | `-gvisor` |
| `access_token` | GitHub API token | Injected by Jenkins |

**Sources:** [hack/jenkins/common.sh:20-27](), [hack/jenkins/common.ps1:34-37]()

### Detailed Execution Sequence

```mermaid
sequenceDiagram
    participant Jenkins
    participant TestNode as "Test Node<br/>(Linux/Windows/macOS)"
    participant GCS as "GCS Bucket"
    participant TestScript as "common.sh/common.ps1"
    participant E2E as "e2e Binary"
    participant Gotestsum
    participant Gopogh
    participant GitHub as "GitHub API"
    
    Jenkins->>TestNode: Trigger job with env vars
    TestNode->>TestNode: Install dependencies<br/>golang, docker, gotestsum, gopogh
    TestNode->>TestNode: cleanup_procs()<br/>Kill stale processes
    TestNode->>GCS: Download artifacts<br/>gsutil cp gs://minikube-builds/{PR_ID}/*
    TestNode->>TestNode: chmod +x minikube e2e binaries
    TestNode->>TestScript: Execute test script
    
    TestScript->>E2E: Run integration tests<br/>--driver={DRIVER}<br/>--container-runtime={RUNTIME}
    E2E->>Gotestsum: Execute via gotestsum
    Gotestsum->>Gotestsum: Stream JSON output to testout.json
    Gotestsum->>Gotestsum: Write text output to testout.txt
    
    Gotestsum-->>TestScript: Return exit code
    TestScript->>Gopogh: Process results<br/>gopogh -in testout.json
    Gopogh->>Gopogh: Generate HTML report
    Gopogh->>Gopogh: Generate summary JSON
    Gopogh->>Gopogh: Save to database (if master)
    
    TestScript->>GCS: Upload reports<br/>testout.txt, testout.json, testout.html
    TestScript->>GitHub: Update status<br/>retry_github_status()
    GitHub-->>TestScript: HTTP 200 OK
    
    TestScript->>TestNode: Cleanup<br/>minikube delete --all --purge
    TestNode->>Jenkins: Exit with test result code
```

**Sources:** [hack/jenkins/common.sh:175-533](), [hack/jenkins/common.ps1:79-140]()

## Core Script Implementation: common.sh

The `common.sh` script is the heart of Jenkins test execution on Unix-like systems. It handles artifact download, environment setup, test execution, and result reporting.

### Key Functions and Operations

#### Artifact Download

[hack/jenkins/common.sh:176-190]() downloads test binaries and testdata from GCS:

```bash
gsutil -qm cp \
  "gs://minikube-builds/${MINIKUBE_LOCATION}/minikube-${OS_ARCH}" \
  "gs://minikube-builds/${MINIKUBE_LOCATION}/e2e-${OS_ARCH}" \
  out

gsutil -qm cp -r "gs://minikube-builds/${MINIKUBE_LOCATION}/testdata"/* testdata/
```

#### Cleanup Operations

[hack/jenkins/common.sh:234-330]() defines `cleanup_procs()` which removes stale resources:

- Kills zombie defunct processes
- Destroys all VMs if using `virsh` (KVM)
- Removes VirtualBox VMs and network interfaces
- Kills stale `hyperkit` processes
- Cleans up processes listening on port 8443 (for none driver)

[hack/jenkins/common.sh:332-346]() defines `cleanup_stale_routes()` which removes tunnel routes on 10.96.0.0/12.

#### Test Execution

[hack/jenkins/common.sh:406-414]() runs the integration tests using `gotestsum`:

```bash
gotestsum --jsonfile "${JSON_OUT}" -f standard-verbose --raw-command -- \
  go tool test2json -t \
  ${E2E_BIN} \
    -minikube-start-args="--driver=${DRIVER} ${EXTRA_START_ARGS}" \
    -test.timeout=${TIMEOUT} -test.v \
    ${EXTRA_TEST_ARGS} \
    -binary="${MINIKUBE_BIN}" 2>&1 \
  | tee "${TEST_OUT}"
```

This command:
1. Uses `gotestsum` to wrap test execution and generate JSON output
2. Uses `go tool test2json` to convert test output to JSON format
3. Runs the `e2e` binary with driver-specific flags
4. Streams output to both JSON file and console via `tee`

#### Result Processing

[hack/jenkins/common.sh:449-478]() processes test results with `gopogh`:

```bash
gopogh -in "${JSON_OUT}" -out_html "${HTML_OUT}" -out_summary "${SUMMARY_OUT}" \
  -name "${JOB_NAME}" -pr "${MINIKUBE_LOCATION}" -repo github.com/kubernetes/minikube/ \
  -details "${COMMIT}:$(date +%Y-%m-%d):${ROOT_JOB_ID}" \
  -db_backend "${GOPOGH_DB_BACKEND}" -db_host "${GOPOGH_DB_HOST}" -db_path "${GOPOGH_DB_PATH}" \
  -use_cloudsql -use_iam_auth
```

When `MINIKUBE_LOCATION=master`, results are saved to a Cloud SQL database for trend analysis.

#### GCS Upload

[hack/jenkins/common.sh:482-510]() uploads results to GCS:

- `testout.txt` → `gs://{bucket}/logs/{PR}/{BUILD}/{JOB}.out.txt`
- `testout.json` → `gs://{bucket}/logs/{PR}/{BUILD}/{JOB}.json`
- `testout.html` → `gs://{bucket}/logs/{PR}/{BUILD}/{JOB}.html`
- `test_summary.json` → `gs://{bucket}/logs/{PR}/{BUILD}/{JOB}_summary.json`

For external Jenkins nodes (not running in GCP), files are copied to a local `test_reports/` directory for later upload.

#### GitHub Status Updates

[hack/jenkins/common.sh:44-79]() defines `retry_github_status()` which posts status updates to GitHub with exponential backoff:

```bash
curl -u minikube-bot:${token} \
  "https://api.github.com/repos/kubernetes/minikube/statuses/${commit}" \
  -H "Content-Type: application/json" \
  -X POST \
  -d "{\"state\": \"${state}\", \"description\": \"Jenkins: ${desc}\", \
       \"target_url\": \"${target}\", \"context\": \"${context}\"}"
```

The function retries up to 8 times with exponential backoff (2s, 10s, 50s, ...) to handle rate limiting.

**Sources:** [hack/jenkins/common.sh:1-534]()

## Windows Test Execution: common.ps1

The Windows equivalent [hack/jenkins/common.ps1:1-141]() follows a similar pattern but uses PowerShell cmdlets:

### Key Differences

1. **Docker Desktop Setup**: [hack/jenkins/common.ps1:55-64]() starts Docker Desktop and validates it's running before tests
2. **GitHub Status Updates**: [hack/jenkins/common.ps1:16-28]() implements `Write-GithubStatus` with manual Basic Auth header construction
3. **Tool Installation**: [hack/jenkins/common.ps1:68-77]() uses `go install` for `gopogh` and `gotestsum`
4. **Test Execution**: [hack/jenkins/common.ps1:83-86]() uses PowerShell pipeline with `Tee-Object`

```powershell
gotestsum --jsonfile testout.json -f standard-verbose --raw-command -- `
  go tool test2json -t `
  out/e2e-windows-amd64.exe --minikube-start-args="--driver=$driver" `
  --binary=out/minikube-windows-amd64.exe --test.v --test.timeout=$timeout |
  Tee-Object -FilePath testout.txt
```

**Sources:** [hack/jenkins/common.ps1:1-141](), [hack/jenkins/setup_docker_desktop_windows.ps1:1-39]()

## Platform-Specific Setup Scripts

### Linux KVM Setup

[hack/jenkins/linux_integration_tests_kvm.sh:36-38]() installs KVM dependencies:

```bash
sudo apt-get update
sudo apt-get -y install qemu-system libvirt-clients libvirt-daemon-system ebtables iptables dnsmasq
sudo adduser jenkins libvirt || true
```

The KVM driver is also used for `gvisor` testing due to its speed and reliability: [hack/jenkins/linux_integration_tests_kvm.sh:33-34]()

### Linux None Driver Setup

The none driver requires extensive setup [hack/jenkins/linux_integration_tests_none.sh:42-102]():

1. **kubeadm reset**: Cleans up previous runs with `kubeadm reset -f --cri-socket unix:///var/run/cri-dockerd.sock`
2. **Data cleanup**: Removes `/data/*`, `/etc/kubernetes/*`, `/var/lib/minikube/*`
3. **kubelet stop**: Stops any leftover kubelet systemd service
4. **conntrack**: Required for Kubernetes 1.18+ (installs via apt)
5. **socat**: Required for `kubectl port-forward`
6. **cri-dockerd**: Required for Kubernetes 1.24+ (downloads from GCS artifacts)
7. **crictl**: Required for CRI operations (downloads from GitHub releases)
8. **CNI plugins**: Required for networking (calls `check_install_cni_plugins.sh`)
9. **sysctl**: Sets `fs.protected_regular=0`

### Windows Docker Setup

[hack/jenkins/setup_docker_desktop_windows.ps1:1-39]() handles Docker Desktop startup:

- Attempts to start Docker Desktop up to 10 times
- Waits 3 minutes per attempt
- Validates Docker is running via `docker info`
- Kills and restarts Docker Desktop if it fails to start

### macOS Docker Validation

[hack/jenkins/osx_integration_tests_docker.sh:36-47]() waits up to 2 minutes for Docker to become available before proceeding with tests.

**Sources:** [hack/jenkins/linux_integration_tests_kvm.sh:1-41](), [hack/jenkins/linux_integration_tests_none.sh:1-104](), [hack/jenkins/setup_docker_desktop_windows.ps1:1-39](), [hack/jenkins/osx_integration_tests_docker.sh:1-50]()

## Pre-Test GitHub Status Initialization

Before integration tests run, [hack/jenkins/minikube_set_pending.sh:1-94]() sets all job statuses to "pending" so they appear on the GitHub PR:

### Job List Configuration

[hack/jenkins/minikube_set_pending.sh:29-46]() defines the complete test matrix:

```bash
jobs=(
    'Hyper-V_Windows'
    'KVM_Linux'
    'KVM_Linux_containerd'
    'KVM_Linux_crio'
    'none_Linux'
    'Docker_Linux'
    'Docker_Linux_docker_arm64'
    'Docker_Linux_containerd_arm64'
    'Docker_Linux_crio_arm64'
    'Docker_Linux_containerd'
    'Docker_Linux_crio'
    'Docker_Windows'
    'Docker_Cloud_Shell'
)
```

### Status Update

For each job, the script calls `retry_github_status()` [hack/jenkins/minikube_set_pending.sh:90-93]():

```bash
retry_github_status "${ghprbActualCommit}" "${j}" "pending" "${access_token}" \
  "https://storage.googleapis.com/minikube-builds/logs/${ghprbPullId}/${BUILD_NUMBER}/${j}.pending"
```

This creates GitHub status checks that link to pending log files, which are later updated with actual test results.

**Sources:** [hack/jenkins/minikube_set_pending.sh:1-94]()

## Build and Upload Process

### Cross-Platform Build

[hack/jenkins/minikube_cross_build_and_upload.sh:1-91]() builds minikube binaries for GitHub PRs:

1. **Environment Setup**: [hack/jenkins/minikube_cross_build_and_upload.sh:33-37]() configures build variables
2. **Docker Cleanup**: [hack/jenkins/minikube_cross_build_and_upload.sh:41-43]() removes old containers
3. **Build**: [hack/jenkins/minikube_cross_build_and_upload.sh:46-52]() runs `make` with 16 parallel jobs
4. **Validation**: [hack/jenkins/minikube_cross_build_and_upload.sh:54-61]() ensures the commit is not dirty
5. **GCS Upload**: [hack/jenkins/minikube_cross_build_and_upload.sh:83]() syncs `out/` to GCS with `-dJR` flags (delete, gzip, recursive)

The build produces:
- `minikube-{OS}-{ARCH}` binaries for all platforms
- `e2e-{OS}-{ARCH}` test binaries
- `.deb` packages for amd64 and arm64
- `testdata/` directory with test fixtures

### Release Build

[hack/jenkins/release_build_and_upload.sh:1-148]() creates release artifacts:

1. Builds minikube for all platforms and architectures
2. Creates installer executables for Windows
3. Builds `.deb` packages for multiple architectures
4. Builds `.rpm` packages
5. Generates license files
6. Creates checksum files
7. Generates `kicbase` Docker image tarballs [hack/jenkins/release_build_and_upload.sh:117-131]()
8. Uploads everything to `gs://{BUCKET}/releases/{VERSION}/`

**Sources:** [hack/jenkins/minikube_cross_build_and_upload.sh:1-91](), [hack/jenkins/release_build_and_upload.sh:1-148]()

## Result Upload for External Nodes

For Jenkins nodes running outside GCP (marked with `EXTERNAL=yes`), test results are staged locally rather than uploaded directly to GCS. A separate job handles the upload.

[hack/jenkins/upload_integration_report.sh:1-56]() uploads reports from external test nodes:

1. **GCS Path Construction**: [hack/jenkins/upload_integration_report.sh:27-29]()
   ```bash
   UPSTREAM_JOB=${UPSTREAM_JOB%"_integration"}
   JOB_GCS_BUCKET="minikube-builds/logs/${MINIKUBE_LOCATION}/${ROOT_JOB_ID}/${UPSTREAM_JOB}"
   ```

2. **File Upload**: [hack/jenkins/upload_integration_report.sh:35-49]() uploads four files:
   - `out.txt` → `{JOB_NAME}.txt`
   - `out.json` → `{JOB_NAME}.json`
   - `out.html` → `{JOB_NAME}.html`
   - `summary.json` → `{JOB_NAME}_summary.json`

3. **Database Update**: [hack/jenkins/upload_integration_report.sh:51-55]() runs `gopogh` again for master branch to save results to Cloud SQL

**Sources:** [hack/jenkins/upload_integration_report.sh:1-56]()

## Tool Installation Scripts

### gotestsum Installation

[hack/jenkins/installers/check_install_gotestsum.sh:1-25]() ensures `gotestsum` is installed:

```bash
function install_gotestsum() {
  rm -f $(which gotestsum)
  GOBIN="$GOROOT/bin" go install gotest.tools/gotestsum@v1.13.0
}

which gotestsum || install_gotestsum
```

### gopogh Installation

[hack/jenkins/installers/check_install_gopogh.sh:1-26]() installs the report generator:

```bash
./installers/check_install_golang.sh "/usr/local" || true
sudo rm -f /usr/local/bin/gopogh
go install github.com/medyagh/gopogh/cmd/gopogh@v0.29.0
```

### Docker Installation

[hack/jenkins/installers/check_install_docker.sh:1-35]() installs Docker and kubectl on Linux:

```bash
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo adduser jenkins docker || true

curl -LO "https://dl.k8s.io/release/$(curl -sL https://dl.k8s.io/release/stable.txt)/bin/linux/${ARCH}/kubectl"
sudo install ./kubectl /usr/local/bin/kubectl
```

**Sources:** [hack/jenkins/installers/check_install_gotestsum.sh:1-25](), [hack/jenkins/installers/check_install_gopogh.sh:1-26](), [hack/jenkins/installers/check_install_docker.sh:1-35]()

## GitHub Release Publishing

[hack/jenkins/release_github_page.sh:1-109]() creates the GitHub release page:

1. **Release Notes Extraction**: [hack/jenkins/release_github_page.sh:49-52]() extracts changelog entries using Perl
2. **Description Template**: [hack/jenkins/release_github_page.sh:54-71]() includes survey link, release notes, installation instructions, and checksums
3. **Release Creation**: [hack/jenkins/release_github_page.sh:82-87]() uses `github-release` CLI to create the release
4. **Artifact Upload**: [hack/jenkins/release_github_page.sh:95-108]() uploads binaries, installers, and kicbase tarballs with retry logic (up to 5 attempts)

ISO files are downloaded from a separate bucket since they're built independently: [hack/jenkins/release_github_page.sh:90-92]()

**Sources:** [hack/jenkins/release_github_page.sh:1-109]()

## Key File Paths and GCS Structure

### Local Test Execution Paths

| Path | Description |
|------|-------------|
| `${TEST_ROOT}` | `/home/jenkins/minikube-integration` - root for all test runs |
| `${TEST_HOME}` | `${TEST_ROOT}/${MINIKUBE_LOCATION}-$$` - per-job isolated directory |
| `${MINIKUBE_HOME}` | `${TEST_HOME}/.minikube` - minikube home directory |
| `${KUBECONFIG}` | `${TEST_HOME}/kubeconfig` - kubeconfig file |
| `${MINIKUBE_BIN}` | `out/minikube-${OS_ARCH}` - minikube binary |
| `${E2E_BIN}` | `out/e2e-${OS_ARCH}` - test binary |
| `${TEST_OUT}` | `${TEST_HOME}/testout.txt` - test output |
| `${JSON_OUT}` | `${TEST_HOME}/test.json` - JSON test results |
| `${HTML_OUT}` | `${TEST_HOME}/test.html` - HTML report |
| `${SUMMARY_OUT}` | `${TEST_HOME}/test_summary.json` - summary JSON |

### GCS Bucket Structure

| Path | Description |
|------|-------------|
| `gs://minikube-builds/{PR_ID}/` | Build artifacts (binaries, testdata) |
| `gs://minikube-builds/logs/{PR_ID}/` | PR-level logs index |
| `gs://minikube-builds/logs/{PR_ID}/{BUILD_ID}/` | Build-level logs directory |
| `gs://minikube-builds/logs/{PR_ID}/{BUILD_ID}/{JOB}.out.txt` | Test output text |
| `gs://minikube-builds/logs/{PR_ID}/{BUILD_ID}/{JOB}.json` | Test output JSON |
| `gs://minikube-builds/logs/{PR_ID}/{BUILD_ID}/{JOB}.html` | Test report HTML |
| `gs://minikube-builds/logs/{PR_ID}/{BUILD_ID}/{JOB}_summary.json` | Test summary |
| `gs://minikube-builds/releases/{VERSION}/` | Release artifacts |
| `gs://minikube/iso/` | ISO images for VM drivers |

**Sources:** [hack/jenkins/common.sh:31-36](), [hack/jenkins/common.sh:380-383](), [hack/jenkins/common.sh:485-501]()

## Test Execution Parameters

### Default Timeouts

- Standard tests: `120m` (2 hours) [hack/jenkins/common.sh:40]()
- VirtualBox tests: `2h` [hack/jenkins/linux_integration_tests_virtualbox.sh:34]()
- Windows Docker tests: `180m` (3 hours) [hack/jenkins/windows_integration_test_docker.ps1:20]()
- Windows Hyper-V tests: `180m` [hack/jenkins/windows_integration_test_hyperv.ps1:20]()
- Windows VirtualBox tests: `30m` [hack/jenkins/windows_integration_test_virtualbox.ps1:18]()

### Special Test Flags

- KVM with gvisor: `EXTRA_TEST_ARGS="-gvisor"` [hack/jenkins/linux_integration_tests_kvm.sh:34]()
- None driver: `EXTRA_START_ARGS="--bootstrapper=kubeadm"` [hack/jenkins/linux_integration_tests_none.sh:32]()

**Sources:** [hack/jenkins/common.sh:40](), [hack/jenkins/linux_integration_tests_kvm.sh:33-34](), [hack/jenkins/linux_integration_tests_none.sh:32]()

---

# Page: Dependency Management and Automation

# Dependency Management and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/minikube/cmd/config/kubernetes_version.go](cmd/minikube/cmd/config/kubernetes_version.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [hack/go.mod](hack/go.mod)
- [hack/go.sum](hack/go.sum)
- [hack/preload-images/kubernetes.go](hack/preload-images/kubernetes.go)
- [hack/update/github.go](hack/update/github.go)
- [hack/update/ingress_version/ingress_version.go](hack/update/ingress_version/ingress_version.go)
- [hack/update/kubeadm_constants/kubeadm_constants.go](hack/update/kubeadm_constants/kubeadm_constants.go)
- [hack/update/kubernetes_versions_list/kubernetes_versions_list.go](hack/update/kubernetes_versions_list/kubernetes_versions_list.go)
- [hack/update/site_node_version/site_node_version.go](hack/update/site_node_version/site_node_version.go)
- [pkg/perf/monitor/github.go](pkg/perf/monitor/github.go)

</details>



## Purpose and Scope

This document describes minikube's dependency management infrastructure and automated update system. It covers the dual Go module structure, GitHub API integration for tracking upstream releases, automated version update scripts, and the workflow for creating automated pull requests to keep dependencies current.

For information about the build system that uses these dependencies, see [Build and Release System](#8). For information about CI/CD infrastructure that validates dependency updates, see [CI/CD Pipeline](#10).

---

## Go Module Structure

Minikube uses a dual-module approach to separate production dependencies from development tool dependencies.

### Module Organization

```mermaid
graph TB
    subgraph "Main Module"
        MainGoMod["go.mod<br/>k8s.io/minikube"]
        MainDeps["~100 Production Dependencies<br/>- k8s.io/client-go<br/>- github.com/docker/docker<br/>- cloud.google.com/go"]
    end
    
    subgraph "Hack Module"
        HackGoMod["hack/go.mod<br/>k8s.io/minikube/hack"]
        HackDeps["Development Tools<br/>- github.com/GoogleCloudPlatform/cloudsql-proxy<br/>- gonum.org/v1/plot"]
        HackReplace["replace k8s.io/minikube => ../"]
    end
    
    MainGoMod --> MainDeps
    HackGoMod --> HackDeps
    HackGoMod --> HackReplace
    HackReplace -.-> MainGoMod
    
    BuildTools["Build/Update Scripts<br/>hack/update/*"] --> HackGoMod
    CoreApp["minikube Binary"] --> MainGoMod
```

**Sources:** [go.mod:1-3](), [hack/go.mod:1-3](), [hack/go.mod:248]()

### Main Module Dependencies

The main module at [go.mod:1-87]() defines production dependencies required by the minikube binary:

| Category | Key Dependencies | Purpose |
|----------|------------------|---------|
| **Kubernetes** | `k8s.io/client-go`, `k8s.io/apimachinery`, `k8s.io/kubectl` | Kubernetes API interaction |
| **Container Runtimes** | `github.com/docker/docker`, `github.com/containerd/errdefs` | Docker and containerd integration |
| **Cloud/Storage** | `cloud.google.com/go/storage`, `google.golang.org/api` | GCP integration and storage |
| **Driver Support** | `github.com/docker/machine`, `libvirt.org/go/libvirt` | VM and container drivers |
| **GitHub Integration** | `github.com/google/go-github/v74`, `github.com/google/go-github/v80` | Release tracking |

The module uses Go 1.25.0 as specified in [go.mod:3]() and includes custom `replace` directives at [go.mod:259-263]() for minikube-specific forks of machine drivers.

**Sources:** [go.mod:1-87](), [go.mod:259-263]()

### Hack Module for Development Tools

The hack module at [hack/go.mod:1-27]() isolates development and maintenance tools to avoid polluting the main binary with unused dependencies:

```mermaid
graph LR
    HackModule["hack/go.mod"]
    
    CloudSQLProxy["cloudsql-proxy<br/>Database testing"]
    GoPlot["gonum.org/v1/plot<br/>Performance graphs"]
    GHClient["go-github<br/>Update automation"]
    UpdateScripts["Update Scripts<br/>hack/update/*"]
    
    HackModule --> CloudSQLProxy
    HackModule --> GoPlot
    HackModule --> GHClient
    
    UpdateScripts --> HackModule
```

The hack module maintains a reference to the main module via `replace k8s.io/minikube => ../` at [hack/go.mod:248](), allowing update scripts to import main module packages while keeping tool dependencies separate.

**Sources:** [hack/go.mod:1-27](), [hack/go.mod:248]()

---

## GitHub API Integration

Minikube uses the GitHub API to track upstream releases and determine when updates are needed. The integration handles authentication, rate limiting, and release information extraction.

### GitHub Client Initialization

The `GHClient` function provides a centralized GitHub client with optional authentication:

```mermaid
graph TB
    GHClientFunc["GHClient()<br/>hack/update/github.go:113-119"]
    CheckToken{"GITHUB_TOKEN<br/>environment variable?"}
    UnauthClient["github.NewClient(nil)<br/>60 requests/hour"]
    AuthClient["github.NewClient(nil).WithAuthToken()<br/>5000 requests/hour"]
    
    GHClientFunc --> CheckToken
    CheckToken -->|Not Set| UnauthClient
    CheckToken -->|Set| AuthClient
```

**Sources:** [hack/update/github.go:112-119]()

### Release Fetching Functions

#### GHReleases Function

The `GHReleases` function at [hack/update/github.go:46-102]() retrieves stable, latest, and edge releases from a GitHub repository:

```mermaid
graph TD
    GHReleases["GHReleases(ctx, owner, repo)<br/>Returns: stable, latest, edge"]
    ListTags["ghc.Repositories.ListTags()<br/>100 items per page"]
    ParseVersion["semver.IsValid(ver)<br/>semver.Prerelease(ver)"]
    ClassifyRelease{"Version Type?"}
    
    StableRelease["No prerelease<br/>stable.Tag = ver"]
    RCBetaRelease["-rc or -beta prefix<br/>latest.Tag = ver"]
    AlphaRelease["-alpha prefix<br/>edge.Tag = ver"]
    
    CompareVersions["Ensure:<br/>latest >= stable<br/>edge >= latest"]
    
    GHReleases --> ListTags
    ListTags --> ParseVersion
    ParseVersion --> ClassifyRelease
    
    ClassifyRelease -->|"stable"| StableRelease
    ClassifyRelease -->|"prerelease"| RCBetaRelease
    ClassifyRelease -->|"alpha"| AlphaRelease
    
    StableRelease --> CompareVersions
    RCBetaRelease --> CompareVersions
    AlphaRelease --> CompareVersions
```

The function implements pagination with limits defined by constants:
- `ghListPerPage = 100` - Maximum items per page [hack/update/github.go:33]()
- `ghSearchLimit = 300` - Total items to search (3 pages) [hack/update/github.go:36]()

**Sources:** [hack/update/github.go:30-37](), [hack/update/github.go:46-102]()

#### StableVersion Function

The `StableVersion` function at [hack/update/github.go:104-110]() provides a simplified interface for obtaining only the stable release version:

```go
func StableVersion(ctx context.Context, owner, repo string) (string, error) {
    stable, _, _, err := GHReleases(ctx, owner, repo)
    if err != nil || !semver.IsValid(stable.Tag) {
        return "", err
    }
    return stable.Tag, nil
}
```

**Sources:** [hack/update/github.go:104-110]()

### Rate Limiting Strategy

The implementation uses several strategies to avoid GitHub API rate limits:

1. **Pagination Configuration**: Using `PerPage: 100` at [hack/update/github.go:33]() maximizes data retrieved per request
2. **Search Limits**: Limiting total searches to 300 items at [hack/update/github.go:36]() prevents excessive API calls
3. **Token Authentication**: When `GITHUB_TOKEN` is set, rate limit increases from 60 to 5000 requests/hour [hack/update/github.go:114-117]()

**Sources:** [hack/update/github.go:30-37](), [hack/update/github.go:112-119]()

---

## Version Tracking System

Minikube maintains several version tracking mechanisms to ensure compatibility and up-to-date dependencies.

### Kubernetes Version Tracking

The system tracks Kubernetes versions in multiple locations and formats:

```mermaid
graph TB
    subgraph "Constants Package"
        OldestK8s["OldestKubernetesVersion<br/>constants package"]
        NewestK8s["NewestKubernetesVersion<br/>constants package"]
        ValidK8s["ValidKubernetesVersions[]<br/>List of all supported versions"]
    end
    
    subgraph "Update Scripts"
        K8sListUpdater["kubernetes_versions_list.go<br/>Updates ValidKubernetesVersions"]
        KubeadmUpdater["kubeadm_constants.go<br/>Updates KubeadmImages map"]
    end
    
    subgraph "GitHub Sources"
        K8sReleases["kubernetes/kubernetes<br/>Releases API"]
    end
    
    K8sReleases --> K8sListUpdater
    K8sReleases --> KubeadmUpdater
    K8sListUpdater --> ValidK8s
    KubeadmUpdater -.-> OldestK8s
```

#### Kubernetes Versions List Updater

The script at [hack/update/kubernetes_versions_list/kubernetes_versions_list.go:52-86]() maintains the comprehensive list of valid Kubernetes versions:

1. **Fetch all releases** from kubernetes/kubernetes repository [kubernetes_versions_list.go:58-74]()
2. **Validate semantic versioning** using `semver.IsValid()` [kubernetes_versions_list.go:64-67]()
3. **Sort in descending order** [kubernetes_versions_list.go:76]()
4. **Update constants file** using template at [kubernetes_versions_list.go:34-36]()

**Sources:** [hack/update/kubernetes_versions_list/kubernetes_versions_list.go:52-86]()

#### Kubeadm Constants Updater

The kubeadm constants updater at [hack/update/kubeadm_constants/kubeadm_constants.go:60-114]() maintains a mapping of Kubernetes versions to their required container images:

```mermaid
graph LR
    FetchRelease["Fetch K8s release tags<br/>lines 66-88"]
    DownloadKubeadm["Download kubeadm binary<br/>kubeadmReleaseURL<br/>lines 116-123"]
    ExtractImages["Execute kubeadm config images list<br/>lines 125-131"]
    FormatMap["Format image map<br/>KubeadmImages[version][image]<br/>lines 140-170"]
    UpdateFile["Update constants_kubeadm_images.go<br/>lines 100-113"]
    
    FetchRelease --> DownloadKubeadm
    DownloadKubeadm --> ExtractImages
    ExtractImages --> FormatMap
    FormatMap --> UpdateFile
```

**Sources:** [hack/update/kubeadm_constants/kubeadm_constants.go:60-114](), [hack/update/kubeadm_constants/kubeadm_constants.go:116-170]()

### Configuration Validation

The `supportedKubernetesVersions` function at [cmd/minikube/cmd/config/kubernetes_version.go:29-40]() filters versions based on the supported range:

```go
func supportedKubernetesVersions() (releases []string) {
    minver := constants.OldestKubernetesVersion
    maxver := constants.NewestKubernetesVersion
    
    for _, ver := range constants.ValidKubernetesVersions {
        if (minver != "" && semver.Compare(minver, ver) == 1) || 
           (maxver != "" && semver.Compare(ver, maxver) == 1) {
            continue
        }
        releases = append(releases, ver)
    }
    return releases
}
```

The `IsInGitHubKubernetesVersions` function at [kubernetes_version.go:43-54]() validates whether a specific version exists in GitHub releases.

**Sources:** [cmd/minikube/cmd/config/kubernetes_version.go:29-54]()

### Component Version Tracking

Additional version tracking is implemented for various components:

| Component | Updater Script | Update Target |
|-----------|---------------|---------------|
| **Ingress NGINX** | [hack/update/ingress_version/ingress_version.go]() | Controller and webhook certgen images |
| **Node.js** | [hack/update/site_node_version/site_node_version.go]() | Documentation site build version |

**Sources:** [hack/update/ingress_version/ingress_version.go:1-124](), [hack/update/site_node_version/site_node_version.go:1-96]()

---

## Automated Update Scripts

Minikube uses a collection of automated scripts to keep dependencies and versions current. All update scripts share a common pattern using the `update.Apply()` function.

### Update Mechanism Architecture

```mermaid
graph TB
    subgraph "Update Script Pattern"
        Script["Individual Update Script<br/>e.g., ingress_version.go"]
        Schema["Schema Definition<br/>map[string]update.Item"]
        FetchData["Fetch Current Version<br/>GitHub API / HTTP"]
        Data["Template Data<br/>struct with version info"]
        Apply["update.Apply(schema, data)"]
        FileUpdate["File Update via Regex Replace"]
    end
    
    Script --> Schema
    Script --> FetchData
    FetchData --> Data
    Schema --> Apply
    Data --> Apply
    Apply --> FileUpdate
    
    subgraph "Common Utilities"
        GHClient["GHClient()<br/>hack/update/github.go"]
        GHReleases["GHReleases()<br/>hack/update/github.go"]
    end
    
    FetchData --> GHClient
    FetchData --> GHReleases
```

**Sources:** [hack/update/ingress_version/ingress_version.go:46-53](), [hack/update/site_node_version/site_node_version.go:41-47]()

### Schema-Based File Updates

Each update script defines a schema mapping file paths to replacement patterns. Example from ingress version updater at [hack/update/ingress_version/ingress_version.go:46-53]():

```go
var schema = map[string]update.Item{
    "pkg/minikube/assets/addons.go": {
        Replace: map[string]string{
            `ingress-nginx/controller:.*`:          `{{.Controller}}",`,
            `ingress-nginx/kube-webhook-certgen.*`: `{{.Webhook}}",`,
        },
    },
}
```

The schema uses Go template syntax in the replacement values, which gets populated with data from the `Data` struct.

**Sources:** [hack/update/ingress_version/ingress_version.go:46-53]()

### Ingress NGINX Version Updater

The ingress version updater at [hack/update/ingress_version/ingress_version.go:60-87]() performs the following steps:

```mermaid
graph TD
    Start["main()"]
    FetchTag["LatestControllerTag(ctx)<br/>Fetch latest controller-X.Y.Z tag"]
    FetchManifest["HTTP GET deploy.yaml<br/>from kubernetes/ingress-nginx"]
    ExtractImages["Regex extraction:<br/>ingress-nginx/controller.*<br/>ingress-nginx/kube-webhook-certgen.*"]
    BuildData["Data struct:<br/>Controller, Webhook"]
    ApplyUpdate["update.Apply(schema, data)"]
    
    Start --> FetchTag
    FetchTag --> FetchManifest
    FetchManifest --> ExtractImages
    ExtractImages --> BuildData
    BuildData --> ApplyUpdate
```

The `LatestControllerTag` function at [ingress_version.go:89-124]() searches through releases using pagination and filters for valid `controller-*` tags using regex and semver comparison.

**Sources:** [hack/update/ingress_version/ingress_version.go:60-124]()

### Node.js Version Updater

The site Node.js version updater at [hack/update/site_node_version/site_node_version.go:53-68]() updates the Node.js version used for building documentation:

```mermaid
graph TD
    Main["main()"]
    GetLatest["latestNodeVersionByMajor(ctx, 'v20')"]
    SearchTags["Search nodejs/node tags<br/>Filter by major version"]
    StripPrefix["strings.TrimPrefix(version, 'v')"]
    UpdateNetlify["Update netlify.toml<br/>NODE_VERSION = X.Y.Z"]
    
    Main --> GetLatest
    GetLatest --> SearchTags
    SearchTags --> StripPrefix
    StripPrefix --> UpdateNetlify
```

**Sources:** [hack/update/site_node_version/site_node_version.go:53-96]()

### Kubernetes Version List Updater

The Kubernetes versions list updater at [hack/update/kubernetes_versions_list/kubernetes_versions_list.go]() maintains the comprehensive list of all Kubernetes releases:

1. **Fetch all releases** from kubernetes/kubernetes via ListReleases API [kubernetes_versions_list.go:56-74]()
2. **Validate semver** for each release tag [kubernetes_versions_list.go:64-67]()
3. **Sort in descending order** using `semver.Compare` [kubernetes_versions_list.go:76]()
4. **Format as Go slice** using template [kubernetes_versions_list.go:88-101]()
5. **Update constants file** at `pkg/minikube/constants/constants_kubernetes_versions.go` [kubernetes_versions_list.go:40-45]()

**Sources:** [hack/update/kubernetes_versions_list/kubernetes_versions_list.go:52-102]()

---

## GitHub Workflows for Automation

The automated update system integrates with GitHub Actions to create pull requests when dependency updates are available. Based on the high-level architecture diagram, these workflows run on scheduled intervals.

### Update Workflow Schedule

From the architecture diagrams, the update workflows run on the following schedule:

| Workflow | Schedule | Purpose |
|----------|----------|---------|
| **Kubernetes Version** | Weekly Monday 8am | Update K8s versions and kubeadm constants |
| **Go Version** | Weekly Monday 9am | Update Go compiler version |
| **Tool Versions** | Weekly Saturday 8am | Update development tools and dependencies |
| **Kubeadm Constants** | Weekly Monday 6am | Update kubeadm image references |

### Automated PR Creation Process

```mermaid
sequenceDiagram
    participant GHA as GitHub Actions Workflow
    participant Script as Update Script
    participant GHAPI as GitHub API
    participant Bot as minikube-bot
    participant Repo as minikube Repository
    
    GHA->>Script: Execute update script (e.g., update-kubernetes-version)
    Script->>GHAPI: Fetch latest release information
    GHAPI-->>Script: Return version data
    Script->>Script: update.Apply(schema, data)
    Script->>Repo: Modify local files
    Script->>Bot: Create branch and commit
    Bot->>Repo: Push branch
    Bot->>Repo: Create Pull Request
    Repo->>GHA: Trigger CI workflows
    GHA->>GHA: Build validation
    GHA->>GHA: Integration tests
```

The automated PRs are created by the `minikube-bot` account and include:
- Branch with updated dependency versions
- Descriptive commit message indicating what was updated
- Pull request with update details
- Automatic triggering of CI/CD pipelines for validation

**Sources:** Based on high-level architecture diagrams showing GitHub Actions workflows and PR creation flow

---

## Validation and Testing

When automated updates create pull requests, the CI/CD system validates the changes before merging.

### Validation Pipeline

```mermaid
graph TD
    PR["Automated PR Created"]
    GHABuild["GitHub Actions Build<br/>Cross-compile for all platforms"]
    GHALint["Linting Checks"]
    GHAUnit["Unit Tests"]
    JenkinsInt["Jenkins Integration Tests<br/>Multiple driver/runtime combinations"]
    CompatCheck["Compatibility Checks<br/>Verify version ranges"]
    
    PR --> GHABuild
    PR --> GHALint
    PR --> GHAUnit
    GHABuild --> JenkinsInt
    GHAUnit --> JenkinsInt
    JenkinsInt --> CompatCheck
```

The validation process includes:

1. **Build Validation**: Cross-compilation for all supported platforms [high-level diagram reference]
2. **Linting**: Code quality and style checks
3. **Unit Tests**: Fast-running tests for individual components
4. **Integration Tests**: Full cluster startup tests across driver/runtime matrix
5. **Compatibility Verification**: Ensuring new versions work within supported ranges

For detailed information on the testing infrastructure, see [Testing Framework](#9) and [CI/CD Pipeline](#10).

**Sources:** Based on high-level architecture Diagram 3 (Build, Test, and Release Pipeline)

---

## Summary

Minikube's dependency management and automation system provides:

- **Dual Module Structure**: Separation of production dependencies ([go.mod]()) from development tools ([hack/go.mod]())
- **GitHub API Integration**: Centralized client ([hack/update/github.go:112-119]()) for tracking upstream releases
- **Automated Version Tracking**: Scripts for Kubernetes versions, ingress controllers, Node.js, and other components
- **Schema-Based Updates**: Template-driven file updates with regex replacement
- **Scheduled Automation**: Weekly GitHub Actions workflows creating automated PRs
- **Comprehensive Validation**: Multi-stage testing before dependency updates are merged

This infrastructure ensures minikube stays current with upstream dependencies while maintaining stability through automated testing.

---

# Page: Go Module Structure

# Go Module Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/minikube/cmd/config/kubernetes_version.go](cmd/minikube/cmd/config/kubernetes_version.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [hack/go.mod](hack/go.mod)
- [hack/go.sum](hack/go.sum)
- [hack/preload-images/kubernetes.go](hack/preload-images/kubernetes.go)
- [hack/update/github.go](hack/update/github.go)
- [hack/update/ingress_version/ingress_version.go](hack/update/ingress_version/ingress_version.go)
- [hack/update/kubeadm_constants/kubeadm_constants.go](hack/update/kubeadm_constants/kubeadm_constants.go)
- [hack/update/kubernetes_versions_list/kubernetes_versions_list.go](hack/update/kubernetes_versions_list/kubernetes_versions_list.go)
- [hack/update/site_node_version/site_node_version.go](hack/update/site_node_version/site_node_version.go)
- [pkg/perf/monitor/github.go](pkg/perf/monitor/github.go)

</details>



This page explains minikube's dual Go module architecture, consisting of the main application module at the repository root and a separate automation/tooling module in the `hack/` directory. This structure separates runtime dependencies from development and automation tool dependencies.

For information about automated dependency updates, see [Automated Version Updates](#11.2).

## Overview

Minikube uses a **dual-module structure** to isolate development and automation tool dependencies from the main application. This design provides several benefits:

- Smaller main binary size by excluding development tools
- Cleaner dependency graphs for end users
- Prevention of dependency conflicts between runtime and tooling
- Easier maintenance of automation scripts

### Dual Module Architecture

```mermaid
graph TB
    subgraph "Repository Root"
        RootMod["go.mod<br/>k8s.io/minikube"]
        RootSum["go.sum"]
        MainCode["Main Application Code<br/>cmd/, pkg/, deploy/"]
    end
    
    subgraph "hack/ Directory"
        HackMod["hack/go.mod<br/>k8s.io/minikube/hack"]
        HackSum["hack/go.sum"]
        HackCode["Automation Scripts<br/>update/, preload-images/"]
    end
    
    subgraph "Replace Directive"
        Replace["replace k8s.io/minikube => ../"]
    end
    
    RootMod --> MainCode
    HackMod --> HackCode
    HackMod --> Replace
    Replace -.->|"References"| RootMod
    
    MainCode -.->|"Runtime Dependencies"| RootMod
    HackCode -.->|"Dev/Tooling Dependencies"| HackMod
```

**Sources:** [go.mod:1-264](), [hack/go.mod:1-249]()

## Main Module: k8s.io/minikube

The root module defines the core application and its runtime dependencies.

### Module Declaration

```
module k8s.io/minikube
go 1.25.0
```

**Sources:** [go.mod:1-3]()

### Key Dependency Categories

```mermaid
graph LR
    MainModule["k8s.io/minikube<br/>Main Module"]
    
    subgraph "Runtime Dependencies"
        K8s["Kubernetes Libraries<br/>k8s.io/api<br/>k8s.io/client-go<br/>k8s.io/kubectl"]
        Container["Container/Driver<br/>docker/docker<br/>docker/machine<br/>containerd/errdefs"]
        Cloud["Cloud Integration<br/>cloud.google.com/go/storage<br/>OpenTelemetry"]
        Network["Networking<br/>docker/go-connections<br/>moby/patternmatcher"]
        UI["UI/CLI<br/>spf13/cobra<br/>spf13/viper<br/>olekukonko/tablewriter"]
    end
    
    MainModule --> K8s
    MainModule --> Container
    MainModule --> Cloud
    MainModule --> Network
    MainModule --> UI
```

**Sources:** [go.mod:5-87]()

| Category | Key Dependencies | Purpose |
|----------|-----------------|---------|
| **Kubernetes** | `k8s.io/client-go`, `k8s.io/api`, `k8s.io/kubectl` | Kubernetes API interaction and cluster management |
| **Container Runtime** | `github.com/docker/docker`, `github.com/containerd/errdefs` | Docker and containerd integration |
| **Driver Management** | `github.com/docker/machine`, `github.com/machine-drivers/*` | VM and container driver implementations |
| **Cloud Services** | `cloud.google.com/go/storage`, OpenTelemetry exporters | Cloud storage and telemetry |
| **CLI Framework** | `github.com/spf13/cobra`, `github.com/spf13/viper` | Command-line interface and configuration |
| **Image Management** | `github.com/google/go-containerregistry` | Container image operations |

**Sources:** [go.mod:6-86]()

### Replace Directives

The main module uses `replace` directives to substitute specific dependencies with custom forks:

```
replace (
    github.com/Parallels/docker-machine-parallels/v2 => github.com/minikube-machine/machine-driver-parallels/v2 v2.0.2-0.20240730142131-ada9375ea417
    github.com/docker/machine => github.com/minikube-machine/machine v0.0.0-20251109100456-3b479dcea7a3
    github.com/machine-drivers/docker-machine-driver-vmware => github.com/minikube-machine/machine-driver-vmware v0.1.6-0.20230701123042-a391c48b14d5
)
```

These replacements point to minikube-specific forks that include necessary patches and customizations for driver compatibility.

**Sources:** [go.mod:259-263]()

## Hack Module: k8s.io/minikube/hack

The hack module isolates development, testing, and automation tool dependencies from the main application.

### Module Declaration and Main Reference

```
module k8s.io/minikube/hack
go 1.25.0

replace k8s.io/minikube => ../
```

The `replace` directive allows hack module code to import and use the main module while maintaining separate dependency trees.

**Sources:** [hack/go.mod:1-5](), [hack/go.mod:248]()

### Hack Module Dependencies

```mermaid
graph LR
    HackModule["k8s.io/minikube/hack<br/>Hack Module"]
    
    subgraph "Automation Dependencies"
        GitHub["GitHub API<br/>github.com/google/go-github/v74<br/>github.com/google/go-github/v80"]
        Cloud["Cloud Services<br/>cloud.google.com/go/storage<br/>GoogleCloudPlatform/cloudsql-proxy"]
        Observability["Observability<br/>OpenTelemetry exporters<br/>Prometheus clients"]
        DataViz["Data Visualization<br/>gonum.org/v1/plot<br/>olekukonko/tablewriter"]
        Database["Database<br/>github.com/jmoiron/sqlx<br/>lib/pq, go-sql-driver/mysql"]
    end
    
    HackModule --> GitHub
    HackModule --> Cloud
    HackModule --> Observability
    HackModule --> DataViz
    HackModule --> Database
```

**Sources:** [hack/go.mod:7-27]()

| Category | Key Dependencies | Purpose |
|----------|-----------------|---------|
| **GitHub API** | `github.com/google/go-github/v74`, `v80` | Automated version checks and release queries |
| **Cloud Services** | `cloud.google.com/go/storage`, `GoogleCloudPlatform/cloudsql-proxy` | Storage operations and database proxying |
| **Telemetry** | `go.opentelemetry.io/*`, OpenTelemetry exporters | Performance monitoring and metrics |
| **Data Visualization** | `gonum.org/v1/plot` | Performance charting and analysis |
| **Database** | `github.com/jmoiron/sqlx` | Performance data storage |
| **CLI Tools** | `github.com/spf13/cobra`, `github.com/spf13/viper` | Tool command-line interfaces |

**Sources:** [hack/go.mod:8-26]()

## Module Interaction Patterns

### Hack Module Importing Main Module

The hack module can import packages from the main module through the `replace` directive:

```mermaid
graph TB
    subgraph "hack/ Scripts"
        UpdateScript["hack/update/kubeadm_constants.go"]
        PreloadScript["hack/preload-images/kubernetes.go"]
        MonitorScript["hack/perf/monitor/github.go"]
    end
    
    subgraph "Main Module Packages"
        Constants["pkg/minikube/constants"]
        UpdatePkg["hack/update package"]
    end
    
    UpdateScript -->|"imports"| Constants
    UpdateScript -->|"imports"| UpdatePkg
    PreloadScript -->|"uses"| UpdatePkg
    
    subgraph "External Dependencies"
        GitHubAPI["github.com/google/go-github"]
    end
    
    UpdateScript --> GitHubAPI
    PreloadScript --> GitHubAPI
    MonitorScript --> GitHubAPI
```

**Sources:** [hack/update/kubeadm_constants/kubeadm_constants.go:32-37](), [hack/preload-images/kubernetes.go:24](), [pkg/perf/monitor/github.go:25]()

### Common Usage Pattern: Version Update Scripts

The automation scripts in `hack/update/` follow a consistent pattern:

1. **Import GitHub client** from hack module dependencies
2. **Query GitHub API** for latest releases
3. **Import constants** from main module
4. **Update source files** in main module

```mermaid
sequenceDiagram
    participant Script as Update Script<br/>(hack/update/*)
    participant GHClient as GitHub API Client<br/>(go-github)
    participant Constants as Main Module<br/>(pkg/minikube/constants)
    participant Files as Source Files<br/>(*.go)
    
    Script->>GHClient: Initialize with GITHUB_TOKEN
    Script->>GHClient: ListReleases(owner, repo)
    GHClient-->>Script: Release list
    Script->>Script: Filter and process versions
    Script->>Constants: Read current constants
    Script->>Files: Update with new versions
```

**Example:** [hack/update/kubeadm_constants/kubeadm_constants.go:60-114]()

### GitHub API Client Pattern

Multiple scripts use a shared GitHub client initialization pattern:

```go
// Pattern used across update scripts
func GHClient() *github.Client {
    if os.Getenv("GITHUB_TOKEN") == "" {
        return github.NewClient(nil)
    }
    return github.NewClient(nil).WithAuthToken(os.Getenv("GITHUB_TOKEN"))
}
```

This pattern appears in:
- `hack/update/github.go` - Shared utility
- `hack/preload-images/kubernetes.go` - Image preloading
- `pkg/perf/monitor/github.go` - Performance monitoring

**Sources:** [hack/update/github.go:112-119](), [hack/preload-images/kubernetes.go:49-57](), [pkg/perf/monitor/github.go:40-56]()

## Dependency Management Workflows

### Version Update Automation

The hack module enables automated dependency updates through dedicated scripts:

```mermaid
graph TB
    subgraph "GitHub API Queries"
        GHReleases["GHReleases()<br/>hack/update/github.go"]
        StableVersion["StableVersion()"]
        ListTags["ListTags()"]
    end
    
    subgraph "Update Scripts"
        K8sVersions["kubernetes_versions_list.go<br/>Updates ValidKubernetesVersions"]
        KubeadmConst["kubeadm_constants.go<br/>Updates KubeadmImages map"]
        IngressVer["ingress_version.go<br/>Updates ingress-nginx versions"]
        NodeVer["site_node_version.go<br/>Updates Node.js version"]
    end
    
    subgraph "Target Files"
        ConstantsK8s["constants_kubernetes_versions.go"]
        ConstantsKubeadm["constants_kubeadm_images.go"]
        Addons["assets/addons.go"]
        Netlify["netlify.toml"]
    end
    
    GHReleases --> K8sVersions
    GHReleases --> KubeadmConst
    ListTags --> IngressVer
    ListTags --> NodeVer
    
    K8sVersions --> ConstantsK8s
    KubeadmConst --> ConstantsKubeadm
    IngressVer --> Addons
    NodeVer --> Netlify
```

**Sources:** [hack/update/github.go:44-102](), [hack/update/kubernetes_versions_list/kubernetes_versions_list.go:1-103](), [hack/update/kubeadm_constants/kubeadm_constants.go:1-213](), [hack/update/ingress_version/ingress_version.go:1-125](), [hack/update/site_node_version/site_node_version.go:1-97]()

### GitHub API Usage Patterns

The update scripts implement rate-limit-aware pagination:

| Constant | Value | Purpose |
|----------|-------|---------|
| `ghListPerPage` | 100 | Maximum results per API request |
| `ghSearchLimit` | 300 | Total items to search (3 pages) |

**Pagination Pattern:**
```go
opts := &github.ListOptions{PerPage: ghListPerPage}
for (opts.Page+1)*ghListPerPage <= ghSearchLimit {
    rls, resp, err := ghc.Repositories.ListTags(ctx, owner, repo, opts)
    // Process releases...
    if resp.NextPage == 0 {
        break
    }
    opts.Page = resp.NextPage
}
```

**Sources:** [hack/update/github.go:30-36](), [hack/update/site_node_version/site_node_version.go:33-38]()

## Module File Organization

### Main Module Structure

```
k8s.io/minikube/
├── go.mod              # Module definition, ~100 direct dependencies
├── go.sum              # Dependency checksums, ~1342 entries
├── cmd/                # Command implementations (imports from pkg/)
├── pkg/                # Core libraries
│   ├── minikube/       # Main functionality
│   │   ├── constants/  # Version constants
│   │   ├── assets/     # Embedded addons
│   │   └── ...
│   └── perf/           # Performance monitoring
└── deploy/             # Deployment configurations
```

**Sources:** [go.mod:1](), File structure observation

### Hack Module Structure

```
k8s.io/minikube/hack/
├── go.mod              # Hack module definition, dev tools
├── go.sum              # Dev tool checksums
├── update/             # Version update automation
│   ├── github.go       # Shared GitHub utilities
│   ├── kubeadm_constants/
│   ├── ingress_version/
│   ├── kubernetes_versions_list/
│   └── site_node_version/
└── preload-images/     # Image preloading tools
    └── kubernetes.go
```

**Sources:** [hack/go.mod:1](), File structure observation

## Version Synchronization

Both modules must maintain compatible Go versions:

```
# Main module
go 1.25.0

# Hack module  
go 1.25.0
```

This ensures tooling built from the hack module can properly process and build the main module code.

**Sources:** [go.mod:3](), [hack/go.mod:3]()

## Benefits of Dual Module Architecture

| Benefit | Description | Impact |
|---------|-------------|--------|
| **Binary Size** | Main binary excludes GitHub API clients, plotting libraries, and database drivers | Smaller distribution artifacts |
| **Dependency Isolation** | Update tools don't pollute main module's dependency graph | Cleaner `go.mod` for users |
| **Build Performance** | CI/CD can cache hack module separately | Faster builds when only main code changes |
| **Version Flexibility** | Hack module can use different dependency versions if needed | Avoid version conflicts |
| **Tool Development** | Developers can iterate on automation without affecting main module | Independent development cycles |

## Common Module Operations

### Building from Main Module
```bash
# Build minikube binary (uses main go.mod)
go build -o out/minikube ./cmd/minikube
```

### Building from Hack Module
```bash
# Build update tool (uses hack/go.mod)
cd hack/update/kubeadm_constants
go build .
```

### Updating Dependencies
```bash
# Update main module dependencies
go get -u ./...
go mod tidy

# Update hack module dependencies
cd hack
go get -u ./...
go mod tidy
```

**Sources:** Common Go module commands

## Integration with CI/CD

The dual module structure integrates with the continuous integration pipeline as described in [GitHub Actions Workflows](#10.1). Automation scripts from the hack module run on scheduled workflows to:

1. Query GitHub APIs for new releases
2. Update version constants in the main module
3. Create automated pull requests with changes
4. Trigger validation builds

**Sources:** [hack/update/github.go:44-102](), Related to automated update system

---

# Page: Automated Version Updates

# Automated Version Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/leaderboard.yml](.github/workflows/leaderboard.yml)
- [.github/workflows/time-to-k8s-public-chart.yml](.github/workflows/time-to-k8s-public-chart.yml)
- [.github/workflows/time-to-k8s.yml](.github/workflows/time-to-k8s.yml)
- [.github/workflows/translations.yml](.github/workflows/translations.yml)
- [.github/workflows/update-gh-version.yml](.github/workflows/update-gh-version.yml)
- [.github/workflows/update-golang-version.yml](.github/workflows/update-golang-version.yml)
- [.github/workflows/update-golint-version.yml](.github/workflows/update-golint-version.yml)
- [.github/workflows/update-gopogh-version.yml](.github/workflows/update-gopogh-version.yml)
- [.github/workflows/update-gotestsum-version.yml](.github/workflows/update-gotestsum-version.yml)
- [.github/workflows/update-k8s-versions.yml](.github/workflows/update-k8s-versions.yml)
- [.github/workflows/update-kubeadm-constants.yml](.github/workflows/update-kubeadm-constants.yml)
- [.github/workflows/yearly-leaderboard.yml](.github/workflows/yearly-leaderboard.yml)
- [cmd/minikube/cmd/config/kubernetes_version.go](cmd/minikube/cmd/config/kubernetes_version.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [hack/go.mod](hack/go.mod)
- [hack/go.sum](hack/go.sum)
- [hack/preload-images/kubernetes.go](hack/preload-images/kubernetes.go)
- [hack/update/github.go](hack/update/github.go)
- [hack/update/ingress_version/ingress_version.go](hack/update/ingress_version/ingress_version.go)
- [hack/update/kubeadm_constants/kubeadm_constants.go](hack/update/kubeadm_constants/kubeadm_constants.go)
- [hack/update/kubernetes_versions_list/kubernetes_versions_list.go](hack/update/kubernetes_versions_list/kubernetes_versions_list.go)
- [hack/update/site_node_version/site_node_version.go](hack/update/site_node_version/site_node_version.go)
- [pkg/perf/monitor/github.go](pkg/perf/monitor/github.go)

</details>



## Purpose and Scope

This document describes the automated version update system in minikube, which maintains up-to-date dependencies for Kubernetes versions, Go language versions, development tools, and container images. The system uses scheduled GitHub Actions workflows to check for new versions, update relevant files, and automatically create pull requests.

For information about Go module structure and dependency organization, see [Go Module Structure](#11.1). For information about CI/CD pipeline execution, see [GitHub Actions Workflows](#10.1).

## System Overview

The automated version update system consists of scheduled GitHub Actions workflows that:
1. Query upstream repositories (primarily via GitHub API) for new releases
2. Compare versions using semantic versioning
3. Update configuration files and source code constants
4. Create pull requests via `minikube-bot` with the changes

```mermaid
graph TB
    subgraph "Scheduled Triggers"
        CronK8s["Cron: Monday 8am UTC<br/>update-k8s-versions.yml"]
        CronGo["Cron: Monday 9am UTC<br/>update-golang-version.yml"]
        CronTools["Cron: Saturday 8am UTC<br/>Tool version workflows"]
        CronKubeadm["Cron: Monday 6am UTC<br/>update-kubeadm-constants.yml"]
    end
    
    subgraph "Update Scripts"
        K8sScript["hack/update/kubernetes_version/"]
        GoScript["hack/update/golang_version/"]
        ToolScripts["hack/update/golint_version/<br/>hack/update/gotestsum_version/<br/>hack/update/gopogh_version/<br/>hack/update/gh_version/"]
        KubeadmScript["hack/update/kubeadm_constants/"]
    end
    
    subgraph "GitHub API Layer"
        GHClient["update.GHClient()<br/>hack/update/github.go"]
        GHReleases["GHReleases()<br/>ListTags(), ListReleases()"]
        StableVersion["StableVersion()"]
    end
    
    subgraph "Version Comparison"
        SemverCompare["semver.Compare()<br/>semver.IsValid()"]
        ReleaseFiltering["Filter prereleases:<br/>-rc, -beta, -alpha"]
    end
    
    subgraph "File Updates"
        ConstantsGo["pkg/minikube/constants/<br/>constants.go"]
        GoMod["go.mod, hack/go.mod"]
        Makefile["Makefile:<br/>GO_VERSION, GOLINT_VERSION"]
        Addons["pkg/minikube/assets/addons.go"]
    end
    
    subgraph "PR Creation"
        CreatePR["peter-evans/create-pull-request"]
        MinikubeBot["minikube-bot<br/>MINIKUBE_BOT_PAT"]
    end
    
    CronK8s --> K8sScript
    CronGo --> GoScript
    CronTools --> ToolScripts
    CronKubeadm --> KubeadmScript
    
    K8sScript --> GHClient
    GoScript --> GHClient
    ToolScripts --> GHClient
    KubeadmScript --> GHClient
    
    GHClient --> GHReleases
    GHClient --> StableVersion
    
    GHReleases --> SemverCompare
    StableVersion --> ReleaseFiltering
    
    SemverCompare --> ConstantsGo
    SemverCompare --> GoMod
    SemverCompare --> Makefile
    SemverCompare --> Addons
    
    ConstantsGo --> CreatePR
    GoMod --> CreatePR
    Makefile --> CreatePR
    Addons --> CreatePR
    
    CreatePR --> MinikubeBot
```

**Sources:** [.github/workflows/update-k8s-versions.yml](), [.github/workflows/update-golang-version.yml](), [hack/update/github.go]()

## GitHub Actions Workflows

### Workflow Schedule Configuration

The update workflows run on fixed schedules using cron expressions. Each workflow targets a specific component:

| Workflow File | Schedule | Component Updated | Target Files |
|--------------|----------|-------------------|--------------|
| `update-k8s-versions.yml` | Monday 8am UTC | Kubernetes versions | `constants.go`, `constants_kubernetes_versions.go` |
| `update-golang-version.yml` | Monday 9am UTC | Go version | `Makefile`, `go.mod`, workflows |
| `update-golint-version.yml` | Saturday 8am UTC | golangci-lint | `Makefile` |
| `update-gotestsum-version.yml` | Saturday 8am UTC | gotestsum | `Makefile` |
| `update-gopogh-version.yml` | Monday 9am UTC | gopogh | `Makefile` |
| `update-gh-version.yml` | Saturday 8am UTC | gh CLI | `Makefile` |
| `update-kubeadm-constants.yml` | Monday 6am UTC | kubeadm images | `constants_kubeadm_images.go` |

**Sources:** [.github/workflows/update-k8s-versions.yml:4-6](), [.github/workflows/update-golang-version.yml:4-6](), [.github/workflows/update-golint-version.yml:4-6]()

### Common Workflow Pattern

All update workflows follow a consistent structure:

```mermaid
graph LR
    Checkout["actions/checkout"]
    SetupGo["actions/setup-go<br/>GO_VERSION: 1.25.5"]
    RunUpdate["make update-*-version"]
    CaptureChanges["git status --porcelain<br/>Save to GITHUB_OUTPUT"]
    CreatePR["peter-evans/create-pull-request"]
    
    Checkout --> SetupGo
    SetupGo --> RunUpdate
    RunUpdate --> CaptureChanges
    CaptureChanges --> CreatePR
    
    CreatePR -.token.-> MinikubeBot["MINIKUBE_BOT_PAT"]
    CreatePR -.branch.-> Fork["minikube-bot/minikube"]
```

**Sources:** [.github/workflows/update-k8s-versions.yml:15-51](), [.github/workflows/update-golang-version.yml:14-60]()

### Environment Variables

```yaml
env:
  GOPROXY: https://proxy.golang.org
  GO_VERSION: '1.25.5'
  GITHUB_TOKEN: ${{ secrets.MINIKUBE_BOT_PAT }}
```

The `GITHUB_TOKEN` environment variable enables authenticated GitHub API access, increasing rate limits from 60 to 5000 requests/hour.

**Sources:** [.github/workflows/update-k8s-versions.yml:7-9]()

## GitHub API Integration

### GHClient Initialization

The `GHClient()` function in [`hack/update/github.go:113-119`]() creates a GitHub API client with optional authentication:

```go
func GHClient() *github.Client {
    if os.Getenv("GITHUB_TOKEN") == "" {
        return github.NewClient(nil)
    }
    return github.NewClient(nil).WithAuthToken(os.Getenv("GITHUB_TOKEN"))
}
```

**Sources:** [hack/update/github.go:112-119]()

### Release Fetching and Version Comparison

The `GHReleases()` function retrieves stable, latest, and edge releases:

```mermaid
graph TD
    Start["GHReleases(ctx, owner, repo)"]
    Init["Initialize:<br/>stable, latest, edge Release"]
    Paginate["ListTags(owner, repo)<br/>PerPage: 100, MaxItems: 300"]
    
    CheckValid{"semver.IsValid(ver)?"}
    CheckPrerelease{"semver.Prerelease(ver)"}
    
    IsRelease["Empty prerelease:<br/>Update stable if newer"]
    IsRC["Starts with -rc or -beta:<br/>Update latest if newer"]
    IsAlpha["Contains -alpha:<br/>Update edge if newer"]
    
    EnsureOrder["Ensure:<br/>edge >= latest >= stable"]
    Return["Return stable, latest, edge"]
    
    Start --> Init
    Init --> Paginate
    Paginate --> CheckValid
    CheckValid -->|Yes| CheckPrerelease
    CheckValid -->|No| Paginate
    
    CheckPrerelease -->|""| IsRelease
    CheckPrerelease -->|"-rc*"/"-beta*"| IsRC
    CheckPrerelease -->|"-alpha*"| IsAlpha
    
    IsRelease --> Paginate
    IsRC --> Paginate
    IsAlpha --> Paginate
    
    Paginate -->|NextPage == 0| EnsureOrder
    EnsureOrder --> Return
```

**Sources:** [hack/update/github.go:46-102]()

### Version Filtering Logic

The system categorizes versions based on semantic versioning prerelease tags:

| Version Pattern | Category | Example | Usage |
|----------------|----------|---------|-------|
| `v1.29.0` | Stable | `v1.29.0` | `OldestKubernetesVersion`, `NewestKubernetesVersion` |
| `v1.29.1-rc.0` | Latest (RC) | `v1.29.1-rc.0` | Testing pre-release features |
| `v1.29.1-beta.0` | Latest (Beta) | `v1.29.1-beta.0` | Testing pre-release features |
| `v1.30.0-alpha.1` | Edge (Alpha) | `v1.30.0-alpha.1` | Experimental versions |

**Sources:** [hack/update/github.go:59-82]()

### Rate Limiting Configuration

```go
const (
    // ghListPerPage uses max value (100) for PerPage to avoid hitting rate limits
    ghListPerPage = 100
    
    // ghSearchLimit limits number of searched items to <= N * ghListPerPage
    ghSearchLimit = 300
)
```

This configuration limits searches to 300 items (3 pages × 100 items/page), balancing thoroughness with API rate limit preservation.

**Sources:** [hack/update/github.go:30-37]()

## Kubernetes Version Updates

### Update Process Flow

```mermaid
graph TD
    Trigger["make update-kubernetes-version"]
    FetchReleases["GHReleases()<br/>kubernetes/kubernetes"]
    
    GetVersions["Get stable, latest, edge"]
    CompareOldest["Compare with<br/>constants.OldestKubernetesVersion"]
    CompareNewest["Compare with<br/>constants.NewestKubernetesVersion"]
    
    UpdateConstants["Update constants.go:<br/>OldestKubernetesVersion<br/>NewestKubernetesVersion<br/>DefaultKubernetesVersion"]
    
    FetchAllReleases["Fetch all K8s releases"]
    UpdateValidList["Update constants_kubernetes_versions.go:<br/>ValidKubernetesVersions"]
    
    UpdateKubeadm["Update kubeadm constants"]
    CommitChanges["git status --porcelain"]
    CreatePR["Create PR via minikube-bot"]
    
    Trigger --> FetchReleases
    FetchReleases --> GetVersions
    GetVersions --> CompareOldest
    GetVersions --> CompareNewest
    
    CompareOldest --> UpdateConstants
    CompareNewest --> UpdateConstants
    
    UpdateConstants --> FetchAllReleases
    FetchAllReleases --> UpdateValidList
    
    UpdateValidList --> UpdateKubeadm
    UpdateKubeadm --> CommitChanges
    CommitChanges --> CreatePR
```

**Sources:** [.github/workflows/update-k8s-versions.yml:21-51]()

### Constants Updated

The Kubernetes version update modifies multiple constants in [`pkg/minikube/constants/constants.go`]():

| Constant | Purpose | Update Logic |
|----------|---------|--------------|
| `OldestKubernetesVersion` | Minimum supported K8s | Updated if new stable is older than current oldest |
| `NewestKubernetesVersion` | Maximum supported K8s | Updated to latest stable release |
| `DefaultKubernetesVersion` | Default for `minikube start` | Updated to latest stable release |

**Sources:** [pkg/minikube/constants/constants.go]()

### ValidKubernetesVersions List

The script in [`hack/update/kubernetes_versions_list/kubernetes_versions_list.go`]() fetches all Kubernetes releases and updates the complete list:

```go
// Template for formatting versions
const kubernetesVersionsTemplate = `{{range .}}{{"\t"}}"{{.}}",
{{end}}`

// Updates ValidKubernetesVersions array
var schema = map[string]update.Item{
    "pkg/minikube/constants/constants_kubernetes_versions.go": {
        Replace: map[string]string{
            `ValidKubernetesVersions = \[]string{((.|\n)*)}`: `ValidKubernetesVersions = []string{
{{.VersionsList}}}`,
        },
    },
}
```

**Sources:** [hack/update/kubernetes_versions_list/kubernetes_versions_list.go:35-46]()

## Kubeadm Constants Updates

### Image Version Management

The kubeadm constants updater downloads kubeadm binaries to extract image version information:

```mermaid
graph TD
    Start["Update Kubeadm Constants"]
    FetchReleases["Fetch K8s releases<br/>ListReleases()"]
    
    CheckExists{"Version in<br/>constants.KubeadmImages?"}
    Skip["Skip"]
    
    DownloadBinary["Download kubeadm binary<br/>https://dl.k8s.io/release/{version}/bin/linux/{arch}/kubeadm"]
    
    ExecuteCmd["Execute:<br/>kubeadm config images list<br/>--kubernetes-version {version}"]
    
    ParseOutput["Parse image list:<br/>registry.k8s.io/coredns/coredns:v1.11.1<br/>registry.k8s.io/etcd:3.5.12-0"]
    
    FilterKube["Filter out kube-* images:<br/>kube-apiserver<br/>kube-controller-manager<br/>kube-proxy<br/>kube-scheduler"]
    
    UpdateMap["Update constants_kubeadm_images.go:<br/>KubeadmImages[version][image] = tag"]
    
    Cleanup["Remove binary"]
    
    Start --> FetchReleases
    FetchReleases --> CheckExists
    CheckExists -->|Yes| Skip
    CheckExists -->|No| DownloadBinary
    
    DownloadBinary --> ExecuteCmd
    ExecuteCmd --> ParseOutput
    ParseOutput --> FilterKube
    FilterKube --> UpdateMap
    UpdateMap --> Cleanup
```

**Sources:** [hack/update/kubeadm_constants/kubeadm_constants.go:60-114]()

### Binary Download and Execution

The system downloads platform-specific kubeadm binaries:

```go
const (
    kubeadmReleaseURL = "https://dl.k8s.io/release/%s/bin/linux/%s/kubeadm"
    kubeadmBinaryName = "kubeadm-linux-%s-%s"
)

func getKubeadmImagesMapString(version string) (string, error) {
    arch := runtime.GOARCH
    url := fmt.Sprintf(kubeadmReleaseURL, version, arch)
    fileName := fmt.Sprintf(kubeadmBinaryName, arch, version)
    
    // Download and execute
    downloadFile(url, fileName)
    executeCommand(fileName, "config", "images", "list", "--kubernetes-version", version)
}
```

**Sources:** [hack/update/kubeadm_constants/kubeadm_constants.go:40-138]()

### KubeadmImages Map Structure

The resulting data structure in [`pkg/minikube/constants/constants_kubeadm_images.go`]():

```go
var KubeadmImages = map[string]map[string]string{
    "v1.29.0": {
        "coredns/coredns": "v1.11.1",
        "etcd": "3.5.12-0",
        "pause": "3.9",
    },
    "v1.28.0": {
        "coredns/coredns": "v1.10.1",
        "etcd": "3.5.9-0",
        "pause": "3.9",
    },
}
```

**Sources:** [hack/update/kubeadm_constants/kubeadm_constants.go:46-52]()

## Go Version Updates

### Update Mechanism

The Go version updater queries the Kubernetes build image version:

```mermaid
graph TD
    Trigger["make update-golang-version"]
    
    GetOld["DEP=golang make get-dependency-version"]
    FetchK8s["Fetch kubernetes/kubernetes<br/>build/build-image/cross/VERSION"]
    ParseVersion["Extract Go version<br/>from VERSION file"]
    
    UpdateMakefile["Update Makefile:<br/>GO_VERSION variable"]
    UpdateWorkflows["Update .github/workflows/*.yml:<br/>GO_VERSION in env"]
    UpdateGoMod["Update go.mod:<br/>go directive"]
    UpdateHackGoMod["Update hack/go.mod:<br/>go directive"]
    
    GetNew["DEP=golang make get-dependency-version"]
    CommitChanges["git status --porcelain"]
    CreatePR["Create PR:<br/>title: Update go from OLD to NEW"]
    
    Trigger --> GetOld
    GetOld --> FetchK8s
    FetchK8s --> ParseVersion
    
    ParseVersion --> UpdateMakefile
    ParseVersion --> UpdateWorkflows
    ParseVersion --> UpdateGoMod
    ParseVersion --> UpdateHackGoMod
    
    UpdateMakefile --> GetNew
    UpdateWorkflows --> GetNew
    UpdateGoMod --> GetNew
    UpdateHackGoMod --> GetNew
    
    GetNew --> CommitChanges
    CommitChanges --> CreatePR
```

**Sources:** [.github/workflows/update-golang-version.yml:21-60]()

### Files Modified

| File | Line/Pattern | Update |
|------|--------------|--------|
| `Makefile` | `GO_VERSION ?= ...` | Latest Go version from K8s |
| `go.mod` | `go 1.xx.x` | Go version directive |
| `hack/go.mod` | `go 1.xx.x` | Go version directive |
| `.github/workflows/*.yml` | `GO_VERSION: '1.xx.x'` | Workflow environment variable |

**Sources:** [.github/workflows/update-golang-version.yml:24-26](), [go.mod:3](), [hack/go.mod:3]()

### Rationale for K8s Version Alignment

The PR body template explains the reasoning:

```markdown
Kubernetes Project just updated the [golang version]
(https://github.com/kubernetes/kubernetes/blob/master/build/build-image/cross/VERSION),
updating minikube golang to match Kubernetes.
```

This ensures compatibility between minikube and the Kubernetes versions it supports.

**Sources:** [.github/workflows/update-golang-version.yml:47]()

## Tool Version Updates

### Tool Update Pattern

All tool updates follow an identical pattern using the `get-dependency-version` and `update-*-version` Makefile targets:

```mermaid
graph LR
    GetOld["DEP={tool}<br/>make get-dependency-version"]
    Update["make update-{tool}-version"]
    GetNew["DEP={tool}<br/>make get-dependency-version"]
    CheckChanges{"Changes<br/>detected?"}
    CreatePR["Create PR"]
    
    GetOld --> Update
    Update --> GetNew
    GetNew --> CheckChanges
    CheckChanges -->|Yes| CreatePR
    CheckChanges -->|No| End["Skip"]
```

**Sources:** [.github/workflows/update-golint-version.yml:21-33](), [.github/workflows/update-gotestsum-version.yml:21-33]()

### Supported Tools

| Tool | Purpose | Repository | Makefile Variable |
|------|---------|------------|-------------------|
| `golangci-lint` | Go linting | `golangci/golangci-lint` | `GOLINT_VERSION` |
| `gotestsum` | Test runner | `gotestyourself/gotestsum` | `GOTESTSUM_VERSION` |
| `gopogh` | Test reporter | `medyagh/gopogh` | `GOPOGH_VERSION` |
| `gh` | GitHub CLI | `cli/cli` | `GH_VERSION` |

**Sources:** [.github/workflows/update-golint-version.yml](), [.github/workflows/update-gotestsum-version.yml](), [.github/workflows/update-gopogh-version.yml](), [.github/workflows/update-gh-version.yml]()

## Update Schema System

### Schema-Based File Updates

The `update.Apply()` function uses a schema to define file replacements:

```go
type Item struct {
    Replace map[string]string  // regex pattern -> template replacement
}

var schema = map[string]update.Item{
    "path/to/file.go": {
        Replace: map[string]string{
            `pattern1.*`: `replacement {{.Variable}}`,
            `pattern2.*`: `replacement {{.OtherVariable}}`,
        },
    },
}

// Apply updates using template data
update.Apply(schema, data)
```

**Sources:** [hack/update/kubernetes_versions_list/kubernetes_versions_list.go:39-46]()

### Example: Ingress Version Updates

The ingress version updater demonstrates the schema system:

```go
var schema = map[string]update.Item{
    "pkg/minikube/assets/addons.go": {
        Replace: map[string]string{
            `ingress-nginx/controller:.*`:          `{{.Controller}}",`,
            `ingress-nginx/kube-webhook-certgen.*`: `{{.Webhook}}",`,
        },
    },
}

type Data struct {
    Controller string
    Webhook    string
}
```

**Sources:** [hack/update/ingress_version/ingress_version.go:46-58]()

## Pull Request Creation

### PR Creation Configuration

All update workflows use `peter-evans/create-pull-request` with consistent settings:

```yaml
- name: Create PR
  uses: peter-evans/create-pull-request@98357b18bf14b5342f975ff684046ec3b2a07725
  with:
    token: ${{ secrets.MINIKUBE_BOT_PAT }}
    commit-message: 'Update X from Y to Z'
    committer: minikube-bot <minikube-bot@google.com>
    author: minikube-bot <minikube-bot@google.com>
    branch: auto_bump_X_version
    push-to-fork: minikube-bot/minikube
    base: master
    delete-branch: true
    title: 'CI: Update X from Y to Z'
    body: |
      Description and justification
      Changes:
      ${{ steps.stepid.outputs.changes }}
```

**Sources:** [.github/workflows/update-k8s-versions.yml:31-51]()

### PR Metadata

| Field | Purpose | Example Value |
|-------|---------|---------------|
| `token` | Authentication | `MINIKUBE_BOT_PAT` secret |
| `branch` | Feature branch name | `auto_bump_k8s_versions` |
| `push-to-fork` | Target repository | `minikube-bot/minikube` |
| `base` | Target branch | `master` |
| `delete-branch` | Cleanup after merge | `true` |
| `labels` | PR labels | `ok-to-test,kind/feature` (K8s updates) |

**Sources:** [.github/workflows/update-k8s-versions.yml:35-44]()

### Special Case: Go Version PR Comment

The Go version workflow adds a comment to trigger image rebuilds:

```yaml
- uses: actions/github-script@ed597411d8f924073f98dfc5c65a23a2325f34cd
  with:
    github-token: ${{ secrets.MINIKUBE_BOT_PAT }}
    script: |
      github.rest.issues.createComment({
        issue_number: ${{ steps.createPR.outputs.pull-request-number }},
        body: 'ok-to-build-image'
      })
```

This triggers the rebuild of Docker images with the new Go version.

**Sources:** [.github/workflows/update-golang-version.yml:50-60]()

## Version Validation

### supportedKubernetesVersions Function

The [`cmd/minikube/cmd/config/kubernetes_version.go`]() file provides version validation:

```go
func supportedKubernetesVersions() (releases []string) {
    minver := constants.OldestKubernetesVersion
    maxver := constants.NewestKubernetesVersion
    
    for _, ver := range constants.ValidKubernetesVersions {
        if (minver != "" && semver.Compare(minver, ver) == 1) || 
           (maxver != "" && semver.Compare(ver, maxver) == 1) {
            continue
        }
        releases = append(releases, ver)
    }
    return releases
}
```

**Sources:** [cmd/minikube/cmd/config/kubernetes_version.go:29-40]()

### GitHub Version Validation

The `IsInGitHubKubernetesVersions()` function validates versions against GitHub releases:

```go
func IsInGitHubKubernetesVersions(ver string) (bool, error) {
    ghc := github.NewClient(nil)
    
    _, resp, err := ghc.Repositories.GetReleaseByTag(
        context.Background(), 
        "kubernetes", 
        "kubernetes", 
        ver,
    )
    if err != nil {
        if resp != nil && resp.StatusCode == http.StatusNotFound {
            return false, nil
        }
        return false, err
    }
    return true, nil
}
```

**Sources:** [cmd/minikube/cmd/config/kubernetes_version.go:43-54]()

## Error Handling and Retry Logic

### Context Timeouts

Update scripts use context timeouts to prevent hanging:

```go
const cxTimeout = 5 * time.Minute

ctx, cancel := context.WithTimeout(context.Background(), cxTimeout)
defer cancel()
```

**Sources:** [hack/update/kubeadm_constants/kubeadm_constants.go:41-42]()

### GitHub API Rate Limiting

The system respects GitHub API rate limits by:

1. Using `PerPage: 100` (maximum) to minimize requests
2. Limiting searches to 300 items (3 pages)
3. Supporting both authenticated and unauthenticated access
4. Breaking pagination loops when `resp.NextPage == 0`

**Sources:** [hack/update/github.go:30-37](), [hack/update/github.go:50-99]()

## Security Considerations

### Secret Management

The `MINIKUBE_BOT_PAT` secret provides:
- GitHub API authentication (higher rate limits)
- Permission to create PRs in the fork
- Permission to comment on PRs
- Permission to push to `minikube-bot/minikube` fork

**Sources:** [.github/workflows/update-k8s-versions.yml:35]()

### Fork-Based PR Strategy

All PRs are created from the `minikube-bot/minikube` fork to:
- Avoid direct pushes to the main repository
- Follow standard PR review workflow
- Enable automated testing before merge
- Maintain audit trail of automated changes

**Sources:** [.github/workflows/update-k8s-versions.yml:40]()

---

# Page: Internationalization and Error Handling

# Internationalization and Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/content/en/docs/contrib/tests.en.md](site/content/en/docs/contrib/tests.en.md)
- [translations/de.json](translations/de.json)
- [translations/el.json](translations/el.json)
- [translations/es.json](translations/es.json)
- [translations/fr.json](translations/fr.json)
- [translations/id.json](translations/id.json)
- [translations/ja.json](translations/ja.json)
- [translations/ko.json](translations/ko.json)
- [translations/pl.json](translations/pl.json)
- [translations/ru.json](translations/ru.json)
- [translations/strings.txt](translations/strings.txt)
- [translations/zh-CN.json](translations/zh-CN.json)

</details>



This document describes the internationalization (i18n) system and structured error handling in minikube. The i18n system allows users worldwide to interact with minikube in their preferred language, while the error handling system provides consistent, helpful error messages with actionable troubleshooting information. Both systems work together to deliver translated error messages with context-specific guidance.

## Translation System Overview

Minikube implements internationalization through a JSON-based translation system managed in the `translations/` directory. English is the source language, and translations for multiple languages are stored in separate JSON files with mappings from original English strings to their translated equivalents.

### Translation Lookup Flow

Title: Message Translation and Rendering Pipeline

```mermaid
flowchart TD
    A["User Input"] --> B["Command Processing"]
    B --> C["Message Generation"]
    C --> D{"Detect User Locale\nLANG env var"}
    D -- "Locale Found" --> E["Load Translation File\ntranslations/XX.json"]
    D -- "No Locale / en" --> H["Use English String"]
    E --> F{"Translation Exists\nin JSON?"}
    F -- "Yes" --> G["Apply Template Variables\nReplace {{.var}}"]
    F -- "No / Empty" --> H
    G --> I["Display Translated Message"]
    H --> J["User Output"]
    I --> J
```

The translation system reads the user's locale from environment variables (typically `LANG` or `LC_MESSAGES`) and loads the corresponding translation file from `translations/`. If no translation exists for a string, the original English text is displayed.

Sources: [translations/zh-CN.json:1-100](), [translations/fr.json:1-50]()

## Translation Files Structure

Translations are stored in JSON files in the `translations` directory. Each language has its own file with a language code as the filename (e.g., `zh-CN.json` for Chinese, `fr.json` for French).

```mermaid
graph TD
    A["translations/\nDirectory"] --> B["zh-CN.json\n(Chinese)"]
    A --> C["fr.json\n(French)"]
    A --> D["ja.json\n(Japanese)"]
    A --> E["de.json\n(German)"]
    A --> F["ko.json\n(Korean)"]
    A --> G["es.json\n(Spanish)"]
    A --> H["pl.json\n(Polish)"]
    A --> I["ru.json\n(Russian)"]
    
    subgraph "JSON Structure"
    J["English String → Translated String"]
    K["Template Variables Preserved"]
    end
```

Sources: [translations/zh-CN.json:1-10](), [translations/fr.json:1-10](), [translations/ja.json:1-10](), [translations/de.json:1-10](), [translations/ko.json:1-10](), [translations/es.json:1-10](), [translations/pl.json:1-10](), [translations/ru.json:1-10]()

## Translation Format

Each language file contains key-value pairs where:
- The key is the original English string
- The value is the translated string in the target language

### Template Variables

The translation system supports template variables using Go's text templating syntax with `{{.variable_name}}` format. These variables are preserved in translations to ensure proper substitution of dynamic content.

```json
"Creating {{.driver_name}} VM (CPUs={{.number_of_cpus}}, Memory={{.memory_size}}MB, Disk={{.disk_size}}MB) ..."
```

Becomes in Chinese:
```json
"正在创建 {{.driver_name}} 虚拟机（CPUs={{.number_of_cpus}}，Memory={{.memory_size}}MB, Disk={{.disk_size}}MB）..."
```

Sources: [translations/zh-CN.json:170-172](), [translations/fr.json:147-149]()

## Supported Languages

Minikube currently supports the following languages:

| Language | File |
|----------|------|
| Chinese (Simplified) | zh-CN.json |
| French | fr.json |
| Japanese | ja.json |
| German | de.json |
| Korean | ko.json |
| Spanish | es.json |
| Polish | pl.json |
| Russian | ru.json |

Sources: [translations/zh-CN.json:1-2](), [translations/fr.json:1-2](), [translations/ja.json:1-2](), [translations/de.json:1-2](), [translations/ko.json:1-2](), [translations/es.json:1-2](), [translations/pl.json:1-2](), [translations/ru.json:1-2]()

## Translation Coverage by Language

The translation coverage varies by language. Below is a table showing approximate translation completion percentages based on the number of translated strings:

| Language | Approximate Coverage |
|----------|---------------------|
| Chinese (Simplified) | High |
| French | High |
| Japanese | Medium-High |
| German | Medium |
| Korean | Medium |
| Spanish | Medium-Low |
| Polish | Medium-Low |
| Russian | Low |

Sources: [translations/zh-CN.json:1-300](), [translations/fr.json:1-154](), [translations/ja.json:1-141](), [translations/de.json:1-90](), [translations/ko.json:1-100](), [translations/es.json:1-75](), [translations/pl.json:1-80](), [translations/ru.json:1-40]()

## Structured Error Handling System

Minikube implements a structured error handling system that provides users with actionable error messages, troubleshooting advice, and relevant documentation links. This system integrates with the internationalization layer to deliver localized error messages.

### Error Message Structure

Error messages in minikube follow a consistent structure with multiple components:

Title: Error Message Components and Flow

```mermaid
flowchart LR
    A["Error Occurrence"] --> B["Error Context\nDriver, Operation, etc"]
    B --> C["Error Message Key\nEnglish string"]
    C --> D["Translation Lookup\ntranslations/*.json"]
    D --> E["Template Variable\nSubstitution"]
    E --> F["Advice/Steps\nTroubleshooting info"]
    F --> G["Documentation URL\nminikube.sigs.k8s.io"]
    G --> H["Formatted Error\nOutput to User"]
```

Each error typically includes:
1. **Error Description**: What went wrong
2. **Context Variables**: Dynamic information like driver names, file paths, resource values
3. **Troubleshooting Steps**: Specific actions to resolve the issue
4. **Documentation Links**: URLs for further reading

Sources: [translations/zh-CN.json:40-50](), [translations/fr.json:40-50]()

### Error Categories

Minikube errors are categorized by their context and severity. Common error categories include:

| Category | Examples | Translation Keys |
|----------|----------|------------------|
| **Driver Issues** | VPN/firewall interference, driver conflicts, driver not found | `"A VPN or firewall is interfering..."`, `"Another hypervisor...is conflicting with KVM"` |
| **Resource Constraints** | Insufficient CPU/memory, disk space issues | `"Docker Desktop has less than 2 CPUs configured"`, `"Docker Desktop only has {{.size}}MiB available"` |
| **Network Issues** | Image repository access, proxy configuration | `"A firewall is blocking Docker..."`, `"A firewall is likely blocking minikube from reaching the internet"` |
| **Configuration Errors** | Invalid flags, incompatible settings | `"--network flag is only valid with..."`, `"Cannot use both --output and --format options"` |
| **State Issues** | Cluster doesn't exist, profile not found | `"\"{{.name}}\" profile does not exist"`, `"\"{{.machineName}}\" does not exist"` |

Sources: [translations/zh-CN.json:47-52](), [translations/zh-CN.json:214-220](), [translations/zh-CN.json:91-95]()

### Multi-Step Error Messages

Many errors include detailed, step-by-step instructions for resolution. These instructions are fully translated and maintain formatting across languages:

Title: Multi-Step Error Resolution Flow

```mermaid
sequenceDiagram
    participant User
    participant minikube as "minikube CLI"
    participant ErrorSystem as "Error Handler"
    participant TranslationFiles as "translations/*.json"
    
    User->>minikube: Execute command
    minikube->>minikube: Operation fails
    minikube->>ErrorSystem: Generate error with steps
    ErrorSystem->>TranslationFiles: Lookup error message key
    TranslationFiles-->>ErrorSystem: Return translated template
    ErrorSystem->>ErrorSystem: Insert context variables
    ErrorSystem-->>minikube: Formatted error with steps
    minikube-->>User: Display numbered steps
    Note over User: Step 1: Action<br/>Step 2: Action<br/>Step 3: Action
```

Example error with steps (Docker resource configuration):

```
1. Click on "Docker for Desktop" menu icon
2. Click "Preferences"
3. Click "Resources"
4. Increase "CPUs" slider bar to 2 or higher
5. Click "Apply & Restart"
```

This exact structure is maintained in all translations, preserving numbered lists and formatting.

Sources: [translations/zh-CN.json:41-44](), [translations/fr.json:37-40](), [translations/ja.json:35-38]()

## Types of Translated Content

The minikube internationalization system handles various types of user-facing content:

1. **Command Help Text**: Descriptions and explanations for minikube commands
   ```
   "Access the Kubernetes dashboard running within the minikube cluster"
   ```

2. **Error Messages**: Descriptive errors to help troubleshoot issues
   ```
   "A firewall is blocking Docker the minikube VM from reaching the image repository."
   ```

3. **Status Messages**: Information about ongoing operations
   ```
   "Creating {{.driver_name}} VM (CPUs={{.number_of_cpus}}, Memory={{.memory_size}}MB, Disk={{.disk_size}}MB) ..."
   ```

4. **User Instructions**: Step-by-step guidance for users
   ```
   "1. Click on \"Docker for Desktop\" menu icon\n\t\t\t2. Click \"Preferences\"\n\t\t\t3. Click \"Resources\"..."
   ```

5. **Progress Indicators**: Real-time status updates
   ```
   "Booting up control plane ..."
   "Configuring RBAC rules ..."
   ```

6. **Validation Messages**: Success confirmations and warnings
   ```
   "Done! kubectl is now configured to use \"{{.name}}\""
   "'{{.minikube_addon}}' was successfully disabled"
   ```

Sources: [translations/zh-CN.json:42-48](), [translations/fr.json:42-48](), [translations/zh-CN.json:175-177](), [translations/zh-CN.json:41-44](), [translations/zh-CN.json:108-150](), [translations/zh-CN.json:223-227]()

## Error Message Internationalization

### Template Variables in Error Messages

Error messages use Go template syntax to include dynamic information. These template variables are preserved across all translations to ensure proper substitution:

| Variable Pattern | Purpose | Example |
|-----------------|---------|---------|
| `{{.driver_name}}` | Driver being used | `"Ensure your {{.driver_name}} daemon has access..."` |
| `{{.name}}`, `{{.profile}}` | Cluster/profile name | `"\"{{.name}}\" profile does not exist"` |
| `{{.old}}`, `{{.new}}` | Version numbers | `"Kubernetes {{.old}}...upgrade to {{.new}}"` |
| `{{.size}}`, `{{.recommend}}` | Resource amounts | `"Docker Desktop only has {{.size}}MiB available"` |
| `{{.error}}` | Nested error details | `"'{{.driver}}' driver reported an issue: {{.error}}"` |

All translations must preserve these exact variable names and syntax.

Sources: [translations/zh-CN.json:27-28](), [translations/zh-CN.json:10-11](), [translations/zh-CN.json:39-40](), [translations/zh-CN.json:216-217]()

### Error Context Integration

Title: Error Context and Translation Integration

```mermaid
flowchart TD
    A["Error Event\ne.g., driver failure"] --> B["Collect Context\ndriver_name, error details"]
    B --> C["Select Error Template\nEnglish key string"]
    C --> D["Load Translation\nfrom translations/XX.json"]
    D --> E{"Translation\nExists?"}
    E -- "Yes" --> F["Get Translated Template"]
    E -- "No" --> G["Use English Template"]
    F --> H["Substitute Variables\nReplace {{.var}} with values"]
    G --> H
    H --> I["Append Advice\nTroubleshooting steps"]
    I --> J["Add Documentation URL\nif available"]
    J --> K["Format Output\nwith newlines, tabs"]
    K --> L["Display to User"]
```

The error handling system collects contextual information (driver name, resource values, file paths) and passes them as template variables to the translation system. This ensures that error messages are both localized and specific to the user's situation.

Sources: [translations/zh-CN.json:20-28](), [translations/fr.json:17-23]()

## Error Message Best Practices

Minikube error messages follow specific design principles:

1. **Actionable**: Always include specific steps to resolve the issue
2. **Contextual**: Include relevant information (driver, resources, versions)
3. **Progressive**: Start with the most likely solution
4. **Link to Documentation**: Provide URLs for complex issues
5. **Multi-Language Support**: Ensure all error text is translatable

### Common Error Patterns

Title: Error Message Pattern Hierarchy

```mermaid
flowchart TD
    A["Error Detection"] --> B{"Error Type"}
    B -- "Resource Issue" --> C["Check Resources\nCPU, Memory, Disk"]
    B -- "Network Issue" --> D["Check Connectivity\nFirewall, Proxy, VPN"]
    B -- "Driver Issue" --> E["Check Driver\nVersion, Conflicts"]
    B -- "Config Issue" --> F["Check Configuration\nFlags, Settings"]
    
    C --> G["Provide Specific Limits\n'Need X MB, have Y MB'"]
    D --> H["Suggest Network Fixes\n'Try proxy', 'Check firewall'"]
    E --> I["Suggest Driver Actions\n'Install', 'Update', 'Switch'"]
    F --> J["Show Valid Options\n'Use --flag=value'"]
    
    G --> K["Add Detailed Steps"]
    H --> K
    I --> K
    J --> K
    K --> L["Translate Full Message"]
    L --> M["Display with Formatting"]
```

Sources: [translations/zh-CN.json:20-28](), [translations/zh-CN.json:47-52]()

## Translation Challenges and Limitations

1. **Technical Terms**: Some technical terms remain untranslated for clarity (e.g., "Docker", "Kubernetes", "VM")
2. **Command Names**: Command names and flags typically remain in English (e.g., `minikube start`, `--driver`)
3. **Variable Coverage**: Translation coverage varies by language (see table in Supported Languages section)
4. **Template Variables**: All template variables (`{{.variable_name}}`) must be preserved exactly in translations
5. **Special Characters**: Special characters and formatting (newlines `\n`, tabs `\t`) must be handled correctly
6. **Formatting Consistency**: Multi-line instructions must maintain consistent indentation across languages
7. **URL Preservation**: Documentation URLs remain in English: `https://minikube.sigs.k8s.io/docs/...`

Sources: [translations/zh-CN.json:1-50](), [translations/fr.json:1-50](), [translations/ja.json:1-50]()

## Contributing to Translations

To improve existing translations or add new ones:

1. **Locate the Language File**: Find the appropriate language file in the `translations/` directory (e.g., `zh-CN.json` for Chinese)
2. **Preserve JSON Structure**: Add or update translations while maintaining valid JSON format with proper escaping
3. **Maintain Template Variables**: Ensure all template variables (`{{.variable_name}}`) are preserved exactly as in English
4. **Preserve Formatting**: Keep newlines (`\n`), tabs (`\t`), and indentation consistent with the English version
5. **Test Translation**: Set your locale (`export LANG=zh_CN.UTF-8`) and verify messages display correctly
6. **Verify Special Cases**: Check error messages with multi-step instructions maintain proper formatting
7. **Submit Pull Request**: Submit your changes with a description of what was translated or improved

### Translation File Maintenance

The `translations/strings.txt` file serves as a template containing all translatable strings in English. Translators can use this as a reference for which strings need translation.

Sources: [translations/zh-CN.json:1-10](), [translations/fr.json:1-10](), [translations/strings.txt:1-50]()

## Integration Testing

Minikube includes integration tests that verify error handling and messaging work correctly across different scenarios. These tests ensure that:

1. Error messages are properly formatted and displayed
2. Multi-step instructions maintain correct formatting
3. Template variable substitution works correctly
4. Error context is properly captured and reported

The test suite validates error scenarios across different drivers, configurations, and failure modes to ensure users receive helpful, actionable error messages.

Sources: [site/content/en/docs/contrib/tests.en.md:111-113]()

## Example Translation Comparisons

Below are example messages in English and their translated versions in different languages:

| English | Chinese (zh-CN) | French (fr) | Japanese (ja) |
|---------|----------------|-------------|---------------|
| "Access the Kubernetes dashboard running within the minikube cluster" | "访问在 minikube 集群中运行的 kubernetes dashboard" | "Accéder au tableau de bord Kubernetes exécuté dans le cluster de minikube" | "minikube クラスター内で動いている Kubernetes のダッシュボードにアクセスします" |
| "Automatically selected the {{.driver}} driver" | "自动选择 {{.driver}} 驱动" | "Choix automatique du pilote {{.driver}}" | "{{.driver}} ドライバーが自動的に選択されました" |

Sources: [translations/zh-CN.json:47-47](), [translations/fr.json:47-47](), [translations/ja.json:47-47](), [translations/zh-CN.json:84-84](), [translations/fr.json:84-84](), [translations/ja.json:84-84]()