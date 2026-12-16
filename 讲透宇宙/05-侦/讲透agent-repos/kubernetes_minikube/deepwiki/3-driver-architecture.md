<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes/minikube · page 3 Driver Architecture · fetched 2026-11-19 -->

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

