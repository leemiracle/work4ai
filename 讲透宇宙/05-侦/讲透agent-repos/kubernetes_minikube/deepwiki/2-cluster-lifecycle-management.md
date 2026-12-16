<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes/minikube · page 2 Cluster Lifecycle Management · fetched 2026-11-19 -->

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

