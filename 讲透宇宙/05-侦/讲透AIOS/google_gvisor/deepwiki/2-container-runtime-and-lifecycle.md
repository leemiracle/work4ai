<!-- source: DeepWiki mcp.deepwiki.com · repo google/gvisor · page 2 Container Runtime and Lifecycle · fetched 2026-11-16 -->

# Container Runtime and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [debian/description](debian/description)
- [debian/postinst.sh](debian/postinst.sh)
- [pkg/shim/v1/BUILD](pkg/shim/v1/BUILD)
- [pkg/shim/v1/extension/BUILD](pkg/shim/v1/extension/BUILD)
- [pkg/shim/v1/extension/extension.go](pkg/shim/v1/extension/extension.go)
- [pkg/shim/v1/manager.go](pkg/shim/v1/manager.go)
- [pkg/shim/v1/proc/deleted_state.go](pkg/shim/v1/proc/deleted_state.go)
- [pkg/shim/v1/proc/exec.go](pkg/shim/v1/proc/exec.go)
- [pkg/shim/v1/proc/exec_state.go](pkg/shim/v1/proc/exec_state.go)
- [pkg/shim/v1/proc/init.go](pkg/shim/v1/proc/init.go)
- [pkg/shim/v1/proc/init_state.go](pkg/shim/v1/proc/init_state.go)
- [pkg/shim/v1/proc/io.go](pkg/shim/v1/proc/io.go)
- [pkg/shim/v1/proc/types.go](pkg/shim/v1/proc/types.go)
- [pkg/shim/v1/proc/utils.go](pkg/shim/v1/proc/utils.go)
- [pkg/shim/v1/runsc/BUILD](pkg/shim/v1/runsc/BUILD)
- [pkg/shim/v1/runsc/container.go](pkg/shim/v1/runsc/container.go)
- [pkg/shim/v1/runsc/options.go](pkg/shim/v1/runsc/options.go)
- [pkg/shim/v1/runsc/sandbox.go](pkg/shim/v1/runsc/sandbox.go)
- [pkg/shim/v1/runsc/service.go](pkg/shim/v1/runsc/service.go)
- [pkg/shim/v1/runsccmd/runsc.go](pkg/shim/v1/runsccmd/runsc.go)
- [pkg/shim/v1/runsccmd/runsc_test.go](pkg/shim/v1/runsccmd/runsc_test.go)
- [pkg/shim/v1/service.go](pkg/shim/v1/service.go)
- [pkg/test/criutil/criutil.go](pkg/test/criutil/criutil.go)
- [pkg/test/testutil/BUILD](pkg/test/testutil/BUILD)
- [pkg/test/testutil/sh.go](pkg/test/testutil/sh.go)
- [pkg/test/testutil/tree.go](pkg/test/testutil/tree.go)
- [runsc/BUILD](runsc/BUILD)
- [runsc/boot/BUILD](runsc/boot/BUILD)
- [runsc/boot/controller.go](runsc/boot/controller.go)
- [runsc/boot/loader.go](runsc/boot/loader.go)
- [runsc/boot/loader_test.go](runsc/boot/loader_test.go)
- [runsc/boot/restore.go](runsc/boot/restore.go)
- [runsc/boot/vfs.go](runsc/boot/vfs.go)
- [runsc/cmd/BUILD](runsc/cmd/BUILD)
- [runsc/cmd/boot.go](runsc/cmd/boot.go)
- [runsc/cmd/capability_test.go](runsc/cmd/capability_test.go)
- [runsc/cmd/gofer.go](runsc/cmd/gofer.go)
- [runsc/cmd/install.go](runsc/cmd/install.go)
- [runsc/cmd/install_test.go](runsc/cmd/install_test.go)
- [runsc/config/BUILD](runsc/config/BUILD)
- [runsc/config/config.go](runsc/config/config.go)
- [runsc/config/config_test.go](runsc/config/config_test.go)
- [runsc/config/flags.go](runsc/config/flags.go)
- [runsc/config/flags_graveyard.go](runsc/config/flags_graveyard.go)
- [runsc/console/BUILD](runsc/console/BUILD)
- [runsc/console/console.go](runsc/console/console.go)
- [runsc/container/BUILD](runsc/container/BUILD)
- [runsc/container/console_test.go](runsc/container/console_test.go)
- [runsc/container/container.go](runsc/container/container.go)
- [runsc/container/container_test.go](runsc/container/container_test.go)
- [runsc/container/multi_container_test.go](runsc/container/multi_container_test.go)
- [runsc/container/shared_volume_test.go](runsc/container/shared_volume_test.go)
- [runsc/main.go](runsc/main.go)
- [runsc/sandbox/BUILD](runsc/sandbox/BUILD)
- [runsc/sandbox/sandbox.go](runsc/sandbox/sandbox.go)
- [runsc/specutils/BUILD](runsc/specutils/BUILD)
- [runsc/specutils/specutils.go](runsc/specutils/specutils.go)
- [runsc/specutils/specutils_test.go](runsc/specutils/specutils_test.go)
- [runsc/version/BUILD](runsc/version/BUILD)
- [runsc/version/version.go](runsc/version/version.go)
- [runsc/version_test.sh](runsc/version_test.sh)
- [shim/BUILD](shim/BUILD)
- [test/cmd/test_app/BUILD](test/cmd/test_app/BUILD)
- [test/root/crictl_sandbox_test.go](test/root/crictl_sandbox_test.go)
- [test/root/crictl_test.go](test/root/crictl_test.go)
- [test/root/oom_score_adj_test.go](test/root/oom_score_adj_test.go)
- [tools/tag_release.sh](tools/tag_release.sh)
- [tools/workspace_status.sh](tools/workspace_status.sh)

</details>



This document explains how gVisor implements the OCI runtime specification through the `runsc` binary, and how containers are created, managed, and destroyed. It covers the container lifecycle, the relationship between containers and sandboxes, and how gVisor integrates with container orchestrators like containerd and Kubernetes.

## Overview

gVisor provides an OCI-compliant container runtime called `runsc` (Run Sandboxed Container). The runtime manages the complete lifecycle of containers, from creation through execution to termination. Unlike traditional runtimes that directly share the host kernel, `runsc` creates an isolated sandbox process containing a kernel emulator that mediates all application interactions with the host.

The runtime architecture consists of three main process types:

1.  **runsc CLI**: The OCI runtime binary that handles lifecycle commands.
2.  **Sandbox Process (Sentry)**: The isolated process containing the kernel emulator and application tasks.
3.  **Gofer Process**: A separate process that provides secure filesystem access to the host.

## OCI Runtime Compliance

gVisor implements the OCI Runtime Specification through the `runsc` binary. The binary supports all standard OCI lifecycle operations and can be used as a drop-in replacement for other OCI runtimes like runc.

### Supported OCI Commands

| Command | Description | Implementation |
| :--- | :--- | :--- |
| `create` | Create a container but don't start it | [runsc/container/container.go:199-412]() |
| `start` | Start a previously created container | [runsc/container/container.go:414-520]() |
| `run` | Create and start a container in one operation | [runsc/container/container.go:522-553]() |
| `exec` | Execute a new process inside a running container | [runsc/container/container.go:555-564]() |
| `kill` | Send a signal to the container's init process | [runsc/container/container.go:676-723]() |
| `delete` | Delete a stopped container | [runsc/container/container.go:725-871]() |
| `state` | Query the state of a container | [runsc/container/container.go:964-1014]() |
| `list` | List all containers | [runsc/container/container.go:964-1014]() |
| `checkpoint` | Checkpoint a running container | [runsc/boot/controller.go:56-57]() |
| `restore` | Restore a container from a checkpoint | [runsc/boot/controller.go:85-86]() |

Sources: [runsc/container/container.go](), [runsc/boot/controller.go]()

## Container Lifecycle States

A container in gVisor progresses through well-defined states during its lifecycle. These states are tracked by the `Status` type in the `Container` struct [runsc/container/container.go:118]().

### Container State Machine

**Container State Transitions**

```mermaid
stateDiagram-v2
    [*] --> Creating: "New()"
    Creating --> Created: "creation complete"
    Created --> Running: "Start()"
    Running --> Stopped: "exit/kill"
    Created --> Stopped: "delete before start"
    Stopped --> [*]: "Destroy()"
```

Sources: [runsc/container/container.go:118](), [runsc/boot/loader.go:102-112]()

### State Definitions

| State | Description | Code Entity |
| :--- | :--- | :--- |
| `RuntimeStateCreating` | Container is being created but not yet ready | [runsc/boot/loader.go:105-107]() |
| `RuntimeStateRunning` | Container is running | [runsc/boot/loader.go:108-109]() |
| `RuntimeStateStopped` | Container has stopped | [runsc/boot/loader.go:110-111]() |

Sources: [runsc/boot/loader.go:99-112]()

## Container and Sandbox Architecture

In gVisor, the `Sandbox` provides the isolation boundary and can contain one or more `Container` instances. This design supports Kubernetes pods, where multiple containers share the same network and IPC namespaces.

### Process Architecture

**Multi-Process Container Architecture**

```mermaid
graph TB
    subgraph Host["Host Machine"]
        subgraph RunscProc["runsc Process"]
            CLI["runsc CLI"]
            ContainerObj["container.Container"]
        end
        
        subgraph SandboxProc["Sandbox Process (Sentry)"]
            BootLoader["boot.Loader"]
            Controller["boot.controller"]
            KernelObj["kernel.Kernel"]
            
            subgraph RootCont["Root Container"]
                TG1["kernel.ThreadGroup (Init)"]
            end
            
            subgraph SubCont["Sub-Container"]
                TG2["kernel.ThreadGroup (Init)"]
            end
        end
        
        subgraph GoferProc["Gofer Process"]
            GoferCmd["runsc gofer"]
            Lisafs["fsgofer.LisafsServer"]
        end
    end
    
    CLI -->|"URPC"| Controller
    Controller --> BootLoader
    BootLoader --> KernelObj
    KernelObj --> TG1
    KernelObj --> TG2
    TG1 -.->|"9P/Lisafs"| GoferCmd
    TG2 -.->|"9P/Lisafs"| GoferCmd
```

Sources: [runsc/boot/loader.go:209-220](), [runsc/sandbox/sandbox.go:146-203](), [runsc/container/container.go:97-157]()

### Container Struct

The `Container` struct tracks all metadata for a single container:

```go
type Container struct {
	ID            string                `json:"id"`
	Spec          *specs.Spec           `json:"spec"`
	BundleDir     string                `json:"bundleDir"`
	Status        Status                `json:"status"`
	GoferPid      sandbox.Pid           `json:"goferPid"`
	Sandbox       *sandbox.Sandbox      `json:"sandbox"`
	CompatCgroup  cgroup.CgroupJSON     `json:"compatCgroup"`
}
```

Sources: [runsc/container/container.go:97-157]()

### Sandbox Struct

The `Sandbox` struct represents the isolated sandbox process:

```go
type Sandbox struct {
	ID                  string            `json:"id"`
	Pid                 Pid               `json:"pid"`
	CgroupJSON          cgroup.CgroupJSON `json:"cgroup"`
	ControlSocketPath   string            `json:"controlSocketPath"`
	MountHints          MountHints        `json:"mountHints"`
}
```

Sources: [runsc/sandbox/sandbox.go:146-203]()

## Container Creation Flow

### Root Container Creation

Creating a root container involves starting the sandbox process and its associated "boot loader" which initializes the kernel.

**Root Container Creation Sequence**

```mermaid
sequenceDiagram
    participant CLI as runsc CLI
    participant Container as container.Container
    participant Sandbox as sandbox.Sandbox
    participant Loader as boot.Loader
    
    CLI->>Container: New(conf, args)
    Container->>Container: validateID()
    Container->>Sandbox: New(conf, args)
    Sandbox->>Sandbox: createControlSocket()
    Sandbox->>CLI: Fork/Exec "runsc boot"
    CLI->>Loader: boot.New(args)
    Loader->>Loader: setupVFS()
    Loader->>Loader: setupNetwork()
    Container->>Container: saveLocked()
```

Sources: [runsc/container/container.go:199-412](), [runsc/sandbox/sandbox.go:85-105](), [runsc/boot/loader.go:461-773]()

### Sub-Container Creation

For multi-container pods, subsequent containers are created within an existing sandbox via RPC calls to the `containerManager`. The `containerManager.CreateSubcontainer` RPC is used for this purpose [runsc/boot/controller.go:60-61](). This allows multiple containers to share the same sandbox, which is essential for Kubernetes Pods.

Sources: [runsc/boot/controller.go:60-61](), [runsc/container/multi_container_test.go:75-112]()

## Communication Architecture

The `runsc` CLI process communicates with the sandbox process via URPC over a Unix domain socket.

### URPC Controller Architecture

**URPC Communication Architecture**

```mermaid
graph TB
    subgraph CLIProc["runsc CLI"]
        Client["urpc.Client"]
    end
    
    subgraph SandboxProc["Sandbox (Sentry)"]
        Server["urpc.Server"]
        Controller["boot.controller"]
        Mgr["boot.containerManager"]
    end
    
    Socket["Control Socket (.sock)"]
    
    Client --> Socket
    Socket --> Server
    Server --> Controller
    Controller --> Mgr
```

Sources: [runsc/boot/controller.go:197-206](), [runsc/sandbox/sandbox.go:85-105](), [runsc/boot/controller.go:251-268]()

## Detailed Subsystems

The following child pages provide deep dives into specific areas of the runtime and lifecycle:

*   **[RunSC CLI and Commands](#2.1)**: Details on the `runsc` command-line interface and OCI compliance.
*   **[Sandbox and Container Lifecycle](#2.2)**: Details on `boot.Loader`, `sandbox.Sandbox`, and the container state machine.
*   **[Checkpoint and Restore](#2.3)**: Details on the state serialization framework and live migration.
*   **[Platform Abstraction Layer](#2.4)**: Details on the `platform.Platform` interface (KVM, ptrace, systrap).

## Key Components Summary

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Runtime CLI** | `runsc/main.go` | Entrypoint for OCI commands. |
| **Boot Loader** | `boot.Loader` | Initializes the Sentry kernel and VFS [runsc/boot/loader.go:209](). |
| **Sandbox Wrapper** | `sandbox.Sandbox` | Manages the sandbox process and its control socket [runsc/sandbox/sandbox.go:146](). |
| **Container Wrapper** | `container.Container` | Manages container-specific metadata and OCI state [runsc/container/container.go:97](). |
| **Control Server** | `boot.controller` | Handles URPC requests for lifecycle operations [runsc/boot/controller.go:197]().

Sources: [runsc/boot/loader.go](), [runsc/sandbox/sandbox.go](), [runsc/container/container.go](), [runsc/boot/controller.go]()

---

