<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes/minikube · page 4 Container Runtime Management · fetched 2026-11-19 -->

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

