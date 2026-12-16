# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/labeler.yml](.github/labeler.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/go.yml](.github/workflows/go.yml)
- [.github/workflows/issue_reviver.yml](.github/workflows/issue_reviver.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [BUILD](BUILD)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [MODULE.bazel](MODULE.bazel)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [g3doc/BUILD](g3doc/BUILD)
- [g3doc/architecture_guide/BUILD](g3doc/architecture_guide/BUILD)
- [g3doc/architecture_guide/intro_to_gvisor.md](g3doc/architecture_guide/intro_to_gvisor.md)
- [g3doc/architecture_guide/isolation_with_gvisor.svg](g3doc/architecture_guide/isolation_with_gvisor.svg)
- [g3doc/architecture_guide/isolation_with_linux_security_primitives.svg](g3doc/architecture_guide/isolation_with_linux_security_primitives.svg)
- [g3doc/architecture_guide/isolation_with_virtualization.svg](g3doc/architecture_guide/isolation_with_virtualization.svg)
- [g3doc/architecture_guide/packetflow.svg](g3doc/architecture_guide/packetflow.svg)
- [g3doc/architecture_guide/performance.md](g3doc/architecture_guide/performance.md)
- [g3doc/architecture_guide/platforms.md](g3doc/architecture_guide/platforms.md)
- [g3doc/architecture_guide/resources.md](g3doc/architecture_guide/resources.md)
- [g3doc/architecture_guide/security.md](g3doc/architecture_guide/security.md)
- [g3doc/style.md](g3doc/style.md)
- [g3doc/user_guide/debugging.md](g3doc/user_guide/debugging.md)
- [g3doc/user_guide/platforms.md](g3doc/user_guide/platforms.md)
- [g3doc/user_guide/production.md](g3doc/user_guide/production.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [nogo.yaml](nogo.yaml)
- [pkg/sentry/platform/systrap/README.md](pkg/sentry/platform/systrap/README.md)
- [runsc/boot/BUILD](runsc/boot/BUILD)
- [runsc/boot/controller.go](runsc/boot/controller.go)
- [runsc/boot/loader.go](runsc/boot/loader.go)
- [runsc/boot/loader_test.go](runsc/boot/loader_test.go)
- [runsc/boot/restore.go](runsc/boot/restore.go)
- [runsc/boot/vfs.go](runsc/boot/vfs.go)
- [runsc/cmd/BUILD](runsc/cmd/BUILD)
- [runsc/cmd/boot.go](runsc/cmd/boot.go)
- [runsc/cmd/gofer.go](runsc/cmd/gofer.go)
- [runsc/config/config.go](runsc/config/config.go)
- [runsc/config/config_test.go](runsc/config/config_test.go)
- [runsc/config/flags.go](runsc/config/flags.go)
- [runsc/container/BUILD](runsc/container/BUILD)
- [runsc/container/console_test.go](runsc/container/console_test.go)
- [runsc/container/container.go](runsc/container/container.go)
- [runsc/container/container_test.go](runsc/container/container_test.go)
- [runsc/container/multi_container_test.go](runsc/container/multi_container_test.go)
- [runsc/container/shared_volume_test.go](runsc/container/shared_volume_test.go)
- [runsc/sandbox/BUILD](runsc/sandbox/BUILD)
- [runsc/sandbox/sandbox.go](runsc/sandbox/sandbox.go)
- [runsc/specutils/BUILD](runsc/specutils/BUILD)
- [runsc/specutils/specutils.go](runsc/specutils/specutils.go)
- [runsc/specutils/specutils_test.go](runsc/specutils/specutils_test.go)
- [test/README.md](test/README.md)
- [test/syscalls/README.md](test/syscalls/README.md)
- [tools/BUILD](tools/BUILD)
- [tools/build_cover.sh](tools/build_cover.sh)
- [tools/com_github_cloudflare_circl.patch](tools/com_github_cloudflare_circl.patch)
- [tools/deps.bzl](tools/deps.bzl)
- [tools/github/BUILD](tools/github/BUILD)
- [tools/github/main.go](tools/github/main.go)
- [tools/github/reviver/BUILD](tools/github/reviver/BUILD)
- [tools/github/reviver/reviver.go](tools/github/reviver/reviver.go)
- [tools/go-allow-internal.patch](tools/go-allow-internal.patch)
- [tools/go_branch.sh](tools/go_branch.sh)
- [tools/go_marshal/BUILD](tools/go_marshal/BUILD)
- [tools/yamltest/BUILD](tools/yamltest/BUILD)

</details>



gVisor is an application kernel that provides a strong layer of isolation between running applications and the host operating system. Written in Go, it implements a [Linux-like interface](https://en.wikipedia.org/wiki/Linux_kernel_interfaces) in userspace [README.md:11-14](). Unlike traditional containers that share the host kernel, gVisor intercepts application system calls and handles them in its own userspace kernel, significantly reducing the host kernel surface area exposed to untrusted code [README.md:34-46]().

## System Design Philosophy

gVisor takes a "third approach" to virtualization, sitting between traditional containers and full virtual machines. It maintains the low resource footprint and fast startup of containers while providing the security boundaries of a VM [README.md:28-30]().

### Core Components and Relationships

The system is composed of several distinct processes and packages that work together to provide the sandbox environment:

*   **runsc**: The entrypoint and OCI runtime [README.md:16-19]().
*   **Sentry**: The "application kernel" that implements the Linux syscall interface, process management, and memory management [README.md:11-14]().
*   **Gofer**: A file filesystem proxy that mediates access to host resources [runsc/boot/vfs.go:150-152]().
*   **Netstack**: A userspace TCP/IP stack implemented in Go [pkg/tcpip/stack/stack.go]().

```mermaid
graph TD
    subgraph "Host OS (Ring 3)"
        RunSC["runsc (OCI Runtime)"]
        Shim["containerd-shim-runsc-v1"]
        Gofer["Gofer (File Proxy)"]
        
        subgraph "Sandbox (Sentry Process)"
            Kernel["kernel.Kernel (Sentry)"]
            VFS["vfs.VirtualFilesystem"]
            Net["stack.Stack (Netstack)"]
            App["User Application Processes"]
        end
    end

    subgraph "Host OS (Ring 0)"
        HostKernel["Linux Host Kernel"]
    end

    RunSC -->|creates| Sandbox
    Shim -->|manages| RunSC
    App -->|Syscalls| Kernel
    Kernel -->|9P/Lisafs| Gofer
    Gofer -->|Syscalls| HostKernel
    Kernel -->|Platform Interface| HostKernel
```
Sources: [README.md:11-19](), [runsc/boot/loader.go:42-96](), [runsc/boot/vfs.go:150-152]().

## Component Details

### runsc OCI Runtime
`runsc` is the command-line interface for gVisor. It implements the OCI runtime specification, allowing it to integrate seamlessly with Docker and Kubernetes [README.md:16-19](). It manages the lifecycle of the sandbox, including creation, execution, and state management [runsc/container/container.go:146-157]().

### Sentry Kernel
The Sentry is the heart of gVisor. It is a multi-threaded userspace kernel that emulates Linux. It contains:
*   **Task Management**: Emulates Linux processes and threads using Go goroutines [pkg/sentry/kernel/task.go]().
*   **VFS**: A virtual filesystem layer that provides a unified interface for various filesystems like `tmpfs`, `procfs`, and the remote `gofer` [runsc/boot/vfs.go:124-173]().
*   **Memory Management**: Manages application address spaces and page allocation [pkg/sentry/mm/mm.go]().

### Gofer (File Proxy)
To maintain isolation, the Sentry does not have direct access to host files. Instead, it communicates with a separate **Gofer** process via a secure protocol (9P or Lisafs) [runsc/cmd/gofer.go](). The Gofer process runs in a restricted seccomp sandbox and mediates all filesystem operations [runsc/boot/vfs.go:150-152]().

## Integrations and APIs

### containerd Shim
For Kubernetes and containerd environments, gVisor provides a shim binary (`containerd-shim-runsc-v1`). This shim translates containerd's TTRPC requests into `runsc` commands, managing the sandbox lifecycle within a pod [pkg/shim/v1/service.go]().

### Kubernetes Mutating Admission Webhook
gVisor includes a webhook component that can automatically inject the necessary `runtimeClassName` into Kubernetes Pod specifications. This allows administrators to transparently sandbox specific workloads based on labels or namespaces [webhook/pkg/cli/main.go]().

### sandboxexec Go API
For developers who want to use gVisor as a library rather than a standalone runtime, the `sandboxexec` API provides a way to launch sandboxed processes directly from Go code, bypassing the OCI requirement for specific use cases [runsc/cmd/boot.go]().

## Architecture Mapping

The following diagram maps high-level concepts to the specific Go entities and file paths that implement them.

```mermaid
classDiagram
    class RuntimeCLI {
        <<runsc/cmd/boot.go>>
        +Main()
    }
    class Sandbox {
        <<runsc/sandbox/sandbox.go>>
        +ID string
        +Pid Pid
        +CreateSubcontainer()
    }
    class Loader {
        <<runsc/boot/loader.go>>
        +k kernel.Kernel
        +Run()
    }
    class SentryKernel {
        <<pkg/sentry/kernel/kernel.go>>
        +tasks TaskSet
        +vfs vfs.VirtualFilesystem
    }
    class ShimService {
        <<pkg/shim/v1/runsc/service.go>>
        +Create()
        +Start()
    }

    RuntimeCLI --> Sandbox : "manages"
    Sandbox --> Loader : "starts"
    Loader --> SentryKernel : "initializes"
    ShimService --> RuntimeCLI : "invokes"
```
Sources: [runsc/sandbox/sandbox.go:146-175](), [runsc/boot/loader.go:170-188](), [pkg/shim/v1/runsc/service.go](), [runsc/container/container.go:98-157]().

## Platform Abstraction Layer
gVisor supports multiple "platforms" to intercept syscalls from the application and context switch into the Sentry:
1.  **ptrace**: Uses the standard Linux `ptrace` mechanism to trap syscalls.
2.  **KVM**: Uses `/dev/kvm` to run the application in a guest virtual machine mode (ring 3) while the Sentry acts as the guest kernel (ring 0).
3.  **systrap**: A high-performance platform that uses a stub process and shared memory to handle transitions.

Sources: [runsc/config/flags.go:101](), [g3doc/user_guide/platforms.md]().

## Build and Installation
gVisor is built using Bazel [README.md:63-65](). It can be installed as a Docker runtime using `runsc install` [runsc/cmd/install.go](). A synthetic "Go branch" is also maintained for users who prefer standard `go get` workflows [README.md:136-140]().

Sources: [README.md:76-88](), [tools/go_branch.sh:1-50](), [images/default/Dockerfile:1-49]().

---

# Page: Container Runtime and Lifecycle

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

# Page: RunSC CLI and Commands

# RunSC CLI and Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [debian/description](debian/description)
- [debian/postinst.sh](debian/postinst.sh)
- [g3doc/user_guide/quick_start/oci.md](g3doc/user_guide/quick_start/oci.md)
- [g3doc/user_guide/tutorials/cni.md](g3doc/user_guide/tutorials/cni.md)
- [pkg/eventchannel/BUILD](pkg/eventchannel/BUILD)
- [pkg/eventchannel/event.go](pkg/eventchannel/event.go)
- [pkg/eventchannel/event_test.go](pkg/eventchannel/event_test.go)
- [pkg/eventchannel/processor.go](pkg/eventchannel/processor.go)
- [pkg/eventchannel/rate.go](pkg/eventchannel/rate.go)
- [pkg/sentry/control/BUILD](pkg/sentry/control/BUILD)
- [pkg/sentry/control/control.proto](pkg/sentry/control/control.proto)
- [pkg/sentry/control/events.go](pkg/sentry/control/events.go)
- [pkg/sentry/control/lifecycle.go](pkg/sentry/control/lifecycle.go)
- [pkg/sentry/control/pprof.go](pkg/sentry/control/pprof.go)
- [pkg/sentry/control/proc.go](pkg/sentry/control/proc.go)
- [pkg/sentry/control/state.go](pkg/sentry/control/state.go)
- [pkg/test/testutil/BUILD](pkg/test/testutil/BUILD)
- [pkg/test/testutil/sh.go](pkg/test/testutil/sh.go)
- [pkg/test/testutil/tree.go](pkg/test/testutil/tree.go)
- [runsc/BUILD](runsc/BUILD)
- [runsc/cmd/checkpoint.go](runsc/cmd/checkpoint.go)
- [runsc/cmd/create.go](runsc/cmd/create.go)
- [runsc/cmd/debug.go](runsc/cmd/debug.go)
- [runsc/cmd/delete.go](runsc/cmd/delete.go)
- [runsc/cmd/do.go](runsc/cmd/do.go)
- [runsc/cmd/events.go](runsc/cmd/events.go)
- [runsc/cmd/exec.go](runsc/cmd/exec.go)
- [runsc/cmd/exec_test.go](runsc/cmd/exec_test.go)
- [runsc/cmd/install.go](runsc/cmd/install.go)
- [runsc/cmd/install_test.go](runsc/cmd/install_test.go)
- [runsc/cmd/kill.go](runsc/cmd/kill.go)
- [runsc/cmd/list.go](runsc/cmd/list.go)
- [runsc/cmd/pause.go](runsc/cmd/pause.go)
- [runsc/cmd/ps.go](runsc/cmd/ps.go)
- [runsc/cmd/restore.go](runsc/cmd/restore.go)
- [runsc/cmd/resume.go](runsc/cmd/resume.go)
- [runsc/cmd/run.go](runsc/cmd/run.go)
- [runsc/cmd/spec.go](runsc/cmd/spec.go)
- [runsc/cmd/spec_test.go](runsc/cmd/spec_test.go)
- [runsc/cmd/start.go](runsc/cmd/start.go)
- [runsc/cmd/state.go](runsc/cmd/state.go)
- [runsc/config/BUILD](runsc/config/BUILD)
- [runsc/config/flags_graveyard.go](runsc/config/flags_graveyard.go)
- [runsc/console/BUILD](runsc/console/BUILD)
- [runsc/console/console.go](runsc/console/console.go)
- [runsc/container/state_file.go](runsc/container/state_file.go)
- [runsc/main.go](runsc/main.go)
- [runsc/version/BUILD](runsc/version/BUILD)
- [runsc/version/version.go](runsc/version/version.go)
- [runsc/version_test.sh](runsc/version_test.sh)
- [shim/BUILD](shim/BUILD)
- [test/cmd/test_app/BUILD](test/cmd/test_app/BUILD)
- [tools/tag_release.sh](tools/tag_release.sh)
- [tools/workspace_status.sh](tools/workspace_status.sh)

</details>



## Purpose and Scope

This document describes the `runsc` command-line interface (CLI), which serves as gVisor's OCI-compliant container runtime. The CLI provides commands for managing container lifecycles, executing processes within containers, and controlling sandbox behavior. For information about the sandbox initialization process and internal architecture, see [Sandbox and Container Lifecycle](#2.2). For details on checkpoint/restore functionality, see [Checkpoint and Restore](#2.3).

The `runsc` binary acts as a drop-in replacement for other OCI runtimes like `runc`, implementing the full OCI Runtime Specification. Container orchestrators like Docker, containerd, and Kubernetes interact with `runsc` through these standardized commands to create, start, stop, and manage containerized applications within gVisor sandboxes.

## OCI Runtime Compliance

`runsc` implements the [OCI Runtime Specification](https://github.com/opencontainers/runtime-spec), making it compatible with any OCI-compliant container orchestration system. The runtime reads container configuration from an OCI runtime specification file (`config.json`) and manages containers according to the specification's lifecycle model.

### Container States

The OCI specification defines the following container states, which `runsc` implements:

| State | Description | Transitions To |
|-------|-------------|----------------|
| `Creating` | Container is being created but not yet started | `Created`, or destroyed on error |
| `Created` | Container initialization complete, ready to start | `Running` (via start), `Stopped` (via delete) |
| `Running` | Container process is executing | `Stopped` (on exit or kill) |
| `Stopped` | Container has exited | N/A (terminal state) |

Additional internal states include `Paused` (checkpoint in progress) for save/restore operations.

Sources: [runsc/container/container.go:118](), [runsc/container/status.go:1-50]()

## Runtime Entry Point and Command Dispatch

### Main Entry Point

The `runsc` binary starts execution in the `main.go` file, which calls the `maincli.Main()` function to initialize the command-line interface [runsc/main.go:30-32](). The binary is built as a static Go binary [runsc/BUILD:8-22]().

```go
func main() {
	maincli.Main()
}
```

The CLI uses the `subcommands` package to implement a command dispatch pattern where each OCI runtime command (create, start, run, etc.) is implemented as a separate subcommand.

Sources: [runsc/main.go:30-32](), [runsc/BUILD:8-22]()

### Command Structure

```mermaid
graph TB
    Main["main.go<br/>Entry Point"]
    CLI["maincli.Main()<br/>CLI Framework"]
    
    subgraph "Command Dispatch"
        CmdCreate["cmd.Create"]
        CmdStart["cmd.Start"]
        CmdRun["cmd.Run"]
        CmdExec["cmd.Exec"]
        CmdDelete["cmd.Delete"]
        CmdKill["cmd.Kill"]
        CmdState["cmd.State"]
        CmdList["cmd.List"]
        CmdCheckpoint["cmd.Checkpoint"]
        CmdRestore["cmd.Restore"]
        CmdBoot["cmd.Boot"]
        CmdOther["cmd.Events<br/>cmd.PS<br/>cmd.Wait<br/>..."]
    end
    
    subgraph "Container Operations"
        ContNew["container.New()"]
        ContStart["container.Start()"]
        ContRun["container.Run()"]
        ContExec["container.Execute()"]
        ContDestroy["container.Destroy()"]
    end
    
    subgraph "Sandbox Management"
        SBNew["sandbox.New()"]
        SBStart["sandbox.StartRoot()"]
        SBExec["sandbox.Execute()"]
        SBWait["sandbox.Wait()"]
    end
    
    Main --> CLI
    CLI --> CmdCreate
    CLI --> CmdStart
    CLI --> CmdRun
    CLI --> CmdExec
    CLI --> CmdDelete
    CLI --> CmdKill
    CLI --> CmdState
    CLI --> CmdList
    CLI --> CmdCheckpoint
    CLI --> CmdRestore
    CLI --> CmdBoot
    CLI --> CmdOther
    
    CmdCreate --> ContNew
    CmdStart --> ContStart
    CmdRun --> ContRun
    CmdExec --> ContExec
    CmdDelete --> ContDestroy
    
    ContNew --> SBNew
    ContStart --> SBStart
    ContRun --> SBStart
    ContExec --> SBExec
    
    style CmdBoot fill:#f9f9f9
```

Each command is implemented as a struct that satisfies the `subcommands.Command` interface with `Name()`, `Synopsis()`, `Usage()`, and `Execute()` methods. For example, the `run` command is defined in [runsc/cmd/run.go:34-50]().

Sources: [runsc/cmd/run.go:34-50](), [runsc/cmd/checkpoint.go:35-52](), [runsc/cmd/debug.go:39-56]()

## Core Runtime Commands

### run

Combines `create` and `start` into a single operation, then optionally waits for the container to exit. This is the most commonly used command for simple container execution [runsc/cmd/run.go:58-65]().

The `run` command handles file descriptor passing via the `--pass-fd` flag [runsc/cmd/run.go:70](). It also supports execution from a host file descriptor via `--exec-fd` [runsc/cmd/run.go:71]().

**Key Function:** `container.Run()` [runsc/cmd/run.go:172]()

Sources: [runsc/cmd/run.go:34-179]()

### exec

Executes a new process inside an existing, running container. It supports standard OCI process specifications via flags or a process JSON file. The `Exec` command's `Execute` method [runsc/cmd/exec.go:125-187]() parses arguments, creates a file descriptor map for the new process, and then calls `c.Execute()` [runsc/cmd/exec.go:191]() on the container object to start the process within the sandbox.

The `control.ExecArgs` struct [pkg/sentry/control/proc.go:96-160]() defines the arguments passed to the Sentry for process execution, including filename, arguments, environment variables, working directory, user/group IDs, capabilities, and file descriptors. The `control.NewFilePayload` function [pkg/sentry/control/proc.go:65-93]() is used to construct the `FilePayload` for passing file descriptors to the new process.

Sources: [runsc/cmd/exec.go:1-300](), [pkg/sentry/control/proc.go:96-160](), [pkg/sentry/control/proc.go:65-93]()

### checkpoint

Creates a checkpoint of a running container for later restoration [runsc/cmd/checkpoint.go:60-62](). It supports various options such as:
- `--image-path`: Directory to save the image [runsc/cmd/checkpoint.go:71]().
- `--compression`: Compression level for the state file [runsc/cmd/checkpoint.go:73]().
- `--direct`: Use `O_DIRECT` to bypass the host page cache [runsc/cmd/checkpoint.go:75]().
- `--exclude-committed-zero-pages`: Optimization to reduce image size [runsc/cmd/checkpoint.go:74]().

The `Checkpoint` command's `Execute` method [runsc/cmd/checkpoint.go:96-134]() loads the container and then calls `cont.Checkpoint()` [runsc/cmd/checkpoint.go:129]() with `sandbox.CheckpointOpts` [runsc/cmd/checkpoint.go:117-127]() to initiate the checkpoint process. The `control.SaveOpts` struct [pkg/sentry/control/state.go:69-110]() defines the options passed to the Sentry for saving the sandbox state.

Sources: [runsc/cmd/checkpoint.go:34-170](), [pkg/sentry/control/state.go:69-110]()

### restore

Restores a container from a previously created checkpoint [runsc/cmd/restore.go:68-70](). It can restore into a new container or an existing one if it is not yet running [runsc/cmd/restore.go:156-182](). It supports `--background` restoration for large images to shorten the initial command latency [runsc/cmd/restore.go:83]().

The `Restore` command's `Execute` method [runsc/cmd/restore.go:120-211]() loads or creates a container and then calls `c.Restore()` [runsc/cmd/restore.go:187]() to initiate the restoration process.

Sources: [runsc/cmd/restore.go:35-211]()

### debug

Provides a variety of debug information and control over a running sandbox [runsc/cmd/debug.go:64-66]().
- **Profiling**: Can trigger CPU, Heap, Mutex, and Block profiles [runsc/cmd/debug.go:77-80]().
- **Logging**: Dynamically change the log level or toggle packet logging [runsc/cmd/debug.go:86-87]().
- **Strace**: Dynamically enable or disable strace for specific syscalls [runsc/cmd/debug.go:85]().
- **Stack Dumps**: Dumps all sandbox goroutine stacks to the log [runsc/cmd/debug.go:76]().

The `Debug` command's `Execute` method [runsc/cmd/debug.go:138-206]() interacts with the sandbox via RPC calls to retrieve information or send control commands. For example, `c.Sandbox.Stacks()` [runsc/cmd/debug.go:168]() retrieves stack traces, and `c.Sandbox.SetLogging()` [runsc/cmd/debug.go:208]() modifies logging settings.

Sources: [runsc/cmd/debug.go:39-206]()

### do

A simplistic way to execute a command inside a sandbox for testing purposes without needing a full OCI bundle [runsc/cmd/do.go:68-70](). It automatically mounts the host filesystem as read-only with a writable tmpfs overlay [runsc/cmd/do.go:73-82]().

Sources: [runsc/cmd/do.go:46-228]()

### create

The `create` command creates a container but does not start it. It takes a container ID and an OCI bundle path as arguments. The `Create` command's `Execute` method [runsc/cmd/create.go:100-140]() reads the OCI specification, performs validation, and then calls `container.New()` [runsc/cmd/create.go:130]() to instantiate the container object and its associated sandbox.

Sources: [runsc/cmd/create.go:1-140]()

### start

The `start` command starts a previously created container. The `Start` command's `Execute` method [runsc/cmd/start.go:58-80]() loads the container and then calls `c.Start()` [runsc/cmd/start.go:70]() to begin execution of the container's init process.

Sources: [runsc/cmd/start.go:1-80]()

### events

The `events` command retrieves container events. The `Events` command's `Execute` method [runsc/cmd/events.go:48-70]() connects to the sandbox and retrieves events using `c.Sandbox.Events()` [runsc/cmd/events.go:60](). Events are typically sent via an `eventchannel.Channel` [pkg/eventchannel/event.go:24-26]().

Sources: [runsc/cmd/events.go:1-70](), [pkg/eventchannel/event.go:24-26]()

### ps

The `ps` command lists processes running inside a container. The `PS` command's `Execute` method [runsc/cmd/ps.go:50-70]() loads the container and then calls `c.Sandbox.PS()` [runsc/cmd/ps.go:60]() to get the process list from the sandbox. The Sentry's `control.Proc.PS()` method [pkg/sentry/control/proc.go:230-270]() handles the actual process listing.

Sources: [runsc/cmd/ps.go:1-70](), [pkg/sentry/control/proc.go:230-270]()

### kill

The `kill` command sends a signal to the container's init process. The `Kill` command's `Execute` method [runsc/cmd/kill.go:50-70]() loads the container and then calls `c.Signal()` [runsc/cmd/kill.go:60]() to send the specified signal to the sandbox.

Sources: [runsc/cmd/kill.go:1-70]()

### delete

The `delete` command deletes a container. The `Delete` command's `Execute` method [runsc/cmd/delete.go:50-70]() loads the container and then calls `c.Destroy()` [runsc/cmd/delete.go:60]() to clean up the container's resources.

Sources: [runsc/cmd/delete.go:1-70]()

### list

The `list` command lists all containers managed by `runsc`. The `List` command's `Execute` method [runsc/cmd/list.go:48-70]() calls `container.ListSandboxes()` [runsc/cmd/list.go:58]() to discover all sandboxes in the configured root directory.

Sources: [runsc/cmd/list.go:1-70]()

## Sandbox Setup and Chroot

Before starting the Sentry, `runsc` sets up a restricted environment (chroot) to isolate the sandbox process itself from the host [runsc/cmd/chroot.go:118-156]().

```mermaid
graph TD
    SetUpChroot["setUpChroot()"]
    TempDir["os.TempDir()"]
    MountTmpfs["Mount tmpfs as /"]
    ProcFS["setupMinimalProcfs()"]
    TPU["tpuProxyUpdateChroot()"]
    Pivot["sandboxsetup.PivotRoot()"]

    SetUpChroot --> TempDir
    TempDir --> MountTmpfs
    MountTmpfs --> ProcFS
    ProcFS --> TPU
    TPU --> Pivot
```

The `setupMinimalProcfs` function creates a restricted `/proc` inside the chroot containing only essential files like `/proc/self`, `/proc/sys/kernel/cap_last_cap`, and `/proc/sys/vm/mmap_min_addr` [runsc/cmd/chroot.go:47-114]().

Sources: [runsc/cmd/chroot.go:47-156]()

## GPU and Hardware Support

`runsc` includes logic to detect if GPU functionality is requested via environment variables like `NVIDIA_VISIBLE_DEVICES` or OCI annotations like `dev.gvisor.internal.nvproxy` [specutils/nvidia.go:28-43]().

### Hardware Detection Logic
1. **NVProxy**: Enabled via configuration or `AnnotationNVProxy` [specutils/nvidia.go:46-51]().
2. **NVIDIA Devices**: Checked via `spec.Linux.Devices` or the `nvidia-container-runtime-hook` [specutils/nvidia.go:55-70]().
3. **TPU Support**: Detected via `TPUProxyIsEnabled` and configured in the chroot via `tpuProxyUpdateChroot` [runsc/cmd/chroot.go:158-169]().

Sources: [runsc/specutils/nvidia.go:1-206](), [runsc/cmd/chroot.go:158-169]()

## Container State and Persistence

Container metadata and lifecycle state are persisted in a `StateFile` on the host [runsc/container/state_file.go:15-31]().

```mermaid
graph LR
    Load["container.Load()"]
    FindID["findContainerID()"]
    StatePath["StateFile.statePath()"]
    Metadata["meta.json / .state"]

    Load --> FindID
    FindID --> StatePath
    StatePath --> Metadata
```

The `Load` function allows retrieving a container by its full ID or a unique prefix [runsc/container/state_file.go:75-121](). It uses file locking (`flock`) to ensure exclusive access to the state file during updates [runsc/container/state_file.go:33-46]().

Sources: [runsc/container/state_file.go:31-224](), [runsc/cmd/cmd.go:29-51]()

## Installation and Deployment

The `runsc install` command automates the registration of gVisor as a Docker runtime by modifying the `daemon.json` file [runsc/cmd/install.go:1-100](). It also supports updating the `systemd` configuration if necessary. The `install` command's `Execute` method [runsc/cmd/install.go:102-199]() handles the logic for modifying Docker and systemd configurations.

Sources: [runsc/cmd/install.go:1-200]()

---

# Page: Sandbox and Container Lifecycle

# Sandbox and Container Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [runsc/boot/BUILD](runsc/boot/BUILD)
- [runsc/boot/controller.go](runsc/boot/controller.go)
- [runsc/boot/loader.go](runsc/boot/loader.go)
- [runsc/boot/loader_test.go](runsc/boot/loader_test.go)
- [runsc/boot/mount_hints.go](runsc/boot/mount_hints.go)
- [runsc/boot/mount_hints_test.go](runsc/boot/mount_hints_test.go)
- [runsc/boot/restore.go](runsc/boot/restore.go)
- [runsc/boot/vfs.go](runsc/boot/vfs.go)
- [runsc/boot/vfs_test.go](runsc/boot/vfs_test.go)
- [runsc/cmd/BUILD](runsc/cmd/BUILD)
- [runsc/cmd/boot.go](runsc/cmd/boot.go)
- [runsc/cmd/capability_test.go](runsc/cmd/capability_test.go)
- [runsc/cmd/gofer.go](runsc/cmd/gofer.go)
- [runsc/config/config.go](runsc/config/config.go)
- [runsc/config/config_test.go](runsc/config/config_test.go)
- [runsc/config/flags.go](runsc/config/flags.go)
- [runsc/container/BUILD](runsc/container/BUILD)
- [runsc/container/console_test.go](runsc/container/console_test.go)
- [runsc/container/container.go](runsc/container/container.go)
- [runsc/container/container_test.go](runsc/container/container_test.go)
- [runsc/container/multi_container_test.go](runsc/container/multi_container_test.go)
- [runsc/container/shared_volume_test.go](runsc/container/shared_volume_test.go)
- [runsc/sandbox/BUILD](runsc/sandbox/BUILD)
- [runsc/sandbox/sandbox.go](runsc/sandbox/sandbox.go)
- [runsc/specutils/BUILD](runsc/specutils/BUILD)
- [runsc/specutils/fs.go](runsc/specutils/fs.go)
- [runsc/specutils/namespace.go](runsc/specutils/namespace.go)
- [runsc/specutils/specutils.go](runsc/specutils/specutils.go)
- [runsc/specutils/specutils_test.go](runsc/specutils/specutils_test.go)
- [test/root/crictl_sandbox_test.go](test/root/crictl_sandbox_test.go)
- [test/root/crictl_test.go](test/root/crictl_test.go)
- [test/root/oom_score_adj_test.go](test/root/oom_score_adj_test.go)

</details>



This page explains the boot loader, sandbox initialization, container state machine, and multi-container pod support in gVisor. It describes how containers transition through lifecycle states and how the boot loader orchestrates sandbox setup.

For information about checkpoint and restore, see [Checkpoint and Restore](#2.3). For details about platform abstraction, see [Platform Abstraction Layer](#2.4).

## Overview

In gVisor, the **boot loader** (`boot.Loader`) initializes the sandbox and manages container lifecycle. Each **sandbox** is a process running the Sentry kernel that hosts one or more **containers**. Containers progress through well-defined states managed by a state machine, and the loader tracks all container processes via `execID` and `execProcess` structures.

```mermaid
graph TD
    subgraph "Host Process Space"
        RunscCLI["runsc CLI"]
        
        subgraph "Sandbox Process"
            Loader["boot.Loader"]
            Controller["boot.controller"]
            Kernel["kernel.Kernel"]
            
            subgraph "Container Processes"
                ExecProc1["execProcess<br/>cid: root<br/>pid: 0"]
                ExecProc2["execProcess<br/>cid: sub1<br/>pid: 0"]
                ExecProc3["execProcess<br/>cid: root<br/>pid: 100"]
            end
            
            Loader -->|"manages"| Kernel
            Loader -->|"tracks via<br/>processes map"| ExecProc1
            Loader -->|"tracks via<br/>processes map"| ExecProc2
            Loader -->|"tracks via<br/>processes map"| ExecProc3
            Controller -->|"uRPC methods"| Loader
        end
        
        GoferProc["Gofer Process"]
        
        RunscCLI -->|"Control Socket<br/>(uRPC)"| Controller
        Kernel -.->|"9P/Lisafs"| GoferProc
    end
```

Sources:
- [runsc/boot/loader.go:209-302]()
- [runsc/boot/loader.go:304-333]()
- [runsc/boot/controller.go:197-206]()
- [runsc/container/container.go:97-157]()

## Boot Loader

The `boot.Loader` is the central orchestrator of sandbox initialization and container lifecycle. It is created by `boot.New()` and initializes the Sentry kernel, sets up the control server, and manages all container processes.

### Loader Structure

The `boot.Loader` maintains the following key state:

| Field | Type | Purpose |
|-------|------|---------|
| `k` | `*kernel.Kernel` | The Sentry kernel instance |
| `ctrl` | `*controller` | Control server for uRPC commands |
| `root` | `containerInfo` | Root container configuration |
| `sandboxID` | `string` | Sandbox identifier |
| `state` | `loaderState` | Current loader state (created, started, etc.) |
| `processes` | `map[execID]*execProcess` | All container processes keyed by `execID{cid, pid}` |
| `containerIDs` | `map[string]string` | Container name to ID mapping |
| `containerSpecs` | `map[string]*specs.Spec` | Container specifications |
| `sharedMounts` | `map[string]*vfs.Mount` | Shared VFS mounts across containers |

Sources: [runsc/boot/loader.go:209-302]()

### Loader State Machine

The `loaderState` enum tracks the loader's lifecycle:

```mermaid
stateDiagram-v2
    [*] --> created: boot.New()
    created --> started: Loader.Run()
    created --> restoringUnstarted: Restore begin
    restoringUnstarted --> restoringStarted: Background restore
    restoringUnstarted --> restored: Foreground restore
    restoringStarted --> restored: Async restore complete
    restoringUnstarted --> restoreFailed: Error
    restoringStarted --> restoreFailed: Error
    started --> [*]: Loader.Destroy()
    restored --> [*]: Loader.Destroy()
```

Sources: [runsc/boot/loader.go:171-207]()

### Loader Initialization (boot.New)

The `boot.New()` function performs sandbox initialization:

1. Initialize security (`seccheck.Initialize()`) [runsc/boot/loader.go:461-465]()
2. Initialize random number generator (`rand.Init()`) [runsc/boot/loader.go:467-471]()
3. Create the `boot.Loader` with container ID and process tracking maps [runsc/boot/loader.go:473-500]()
4. Set up CPU count via `gomaxprocs.SetBase()` [runsc/boot/loader.go:502-510]()
5. Initialize file descriptors (stdio, gofer FDs, pass FDs) [runsc/boot/loader.go:512-550]()
6. Create platform via `createPlatform()` [runsc/boot/loader.go:552-565]()
7. Initialize `kernel.Kernel` with platform, memory file, VDSO, timekeeper [runsc/boot/loader.go:567-620]()
8. Register filesystems via `registerFilesystems()` [runsc/boot/loader.go:622-635]()
9. Create root network namespace via `newRootNetworkNamespace()` [runsc/boot/loader.go:637-650]()
10. Create process arguments via `createProcessArgs()` [runsc/boot/loader.go:652-670]()
11. Set up host mount for imported FDs [runsc/boot/loader.go:672-690]()
12. Create control server via `newController()` [runsc/boot/loader.go:692-710]()

Sources: [runsc/boot/loader.go:461-774]()

### Container Process Tracking

The loader tracks all container processes using `execID` and `execProcess`:

```mermaid
graph LR
    subgraph "Loader.processes map"
        Key1["execID{cid:'root', pid:0}"]
        Key2["execID{cid:'sub1', pid:0}"]
        Key3["execID{cid:'root', pid:100}"]
        
        Val1["execProcess{tg, tty, pidnsPath}"]
        Val2["execProcess{tg, tty, pidnsPath}"]
        Val3["execProcess{tg, tty, pidnsPath}"]
        
        Key1 --> Val1
        Key2 --> Val2
        Key3 --> Val3
    end
```

The `execID` struct uniquely identifies a process:
- `cid`: Container ID
- `pid`: Thread ID within the container (0 for init process)

The `execProcess` struct stores process state:
- `tg`: `*kernel.ThreadGroup` (nil if not started)
- `tty`: `*host.TTYFileDescription` (nil if no terminal)
- `pidnsPath`: PID namespace path from spec
- `hostTTY`: `*fd.FD` for terminal during subcontainer creation

Sources: [runsc/boot/loader.go:304-333]()

## Sandbox Initialization

The sandbox process is created via `sandbox.createSandboxProcess()` and initialized through the `boot` subcommand.

### Sandbox Creation Flow

```mermaid
sequenceDiagram
    participant Runtime as "runsc CLI"
    participant SandboxProc as "Sandbox Process<br/>(runsc boot)"
    participant Loader as "boot.Loader"
    participant Controller as "boot.controller"
    
    Runtime->>Runtime: sandbox.New()
    Runtime->>SandboxProc: Fork/exec runsc boot
    SandboxProc->>Loader: boot.New(args)
    Loader->>Loader: Initialize kernel
    Loader->>Controller: newController()
    Controller->>Controller: StartServing()
    SandboxProc->>Runtime: Write to startSyncFD
    Runtime->>Runtime: Wait for sandbox ready
    Runtime->>Controller: RPC: StartRoot
    Controller->>Loader: Run()
    Loader->>Loader: Install seccomp filters
    Loader->>Loader: Create init process
    Loader->>Loader: Start kernel
```

Sources:
- [runsc/sandbox/sandbox.go:825-1066]()
- [runsc/boot/loader.go:461-774]()
- [runsc/boot/loader.go:996-1127]()

### Loader Run Lifecycle

The `Loader.Run()` method transitions the loader from `created` to `started` state:

1. Configure host network stack (if `config.NetworkHost`) [runsc/boot/loader.go:1000-1010]()
2. Install seccomp filters via `installSeccompFilters()` [runsc/boot/loader.go:1012-1025]()
3. Create root container init process via `createContainerProcess()` [runsc/boot/loader.go:1027-1045]()
4. Emit `seccheck.PointContainerStart` event [runsc/boot/loader.go:1047-1060]()
5. Set `ep.tg` to `k.GlobalInit()` [runsc/boot/loader.go:1062-1070]()
6. Start signal forwarding via `sighandling.StartSignalForwarding()` [runsc/boot/loader.go:1072-1085]()
7. Change state to `started` [runsc/boot/loader.go:1087-1095]()
8. Start the kernel via `k.Start()` [runsc/boot/loader.go:1097-1110]()

Sources: [runsc/boot/loader.go:996-1127]()

### Container Runtime States

The `ContainerRuntimeState` enum tracks container lifecycle within the loader:

| State | Value | Description |
|-------|-------|-------------|
| `RuntimeStateInvalid` | 0 | Error state |
| `RuntimeStateCreating` | 1 | Container is being created |
| `RuntimeStateRunning` | 2 | Container is running |
| `RuntimeStateStopped` | 3 | Container has stopped |

Sources: [runsc/boot/loader.go:100-112]()

## Container State Machine

The `container.Container` structure manages container lifecycle through a well-defined state machine tracked by the `Status` field.

### Container Status States

The `Status` enum defines container states:

| State | Description |
|-------|-------------|
| `Creating` | Container is being created (during `New()`) |
| `Created` | Container created but not started |
| `Running` | Container init process is running |
| `Paused` | Container is paused (all tasks stopped) |
| `Stopped` | Container has exited |

Sources: [runsc/container/status.go:1-30]()

### Container Lifecycle State Transitions

```mermaid
stateDiagram-v2
    [*] --> Creating: container.New() begins
    Creating --> Created: New() completes,<br/>sandbox created
    Created --> Running: Start() or<br/>Run()
    Running --> Paused: Pause()
    Paused --> Running: Resume()
    Running --> Stopped: Signal(SIGKILL) or<br/>Wait() returns
    Created --> Stopped: Never started,<br/>destroyed
    Stopped --> [*]: Destroy()
    Creating --> [*]: Error in New()
    
    note right of Created
        Container created,
        sandbox ready,
        process not started
    end note
    
    note right of Running
        Init process running,
        can execute commands
    end note
```

Sources: [runsc/container/status.go:1-30](), [runsc/container/container.go:414-520]()

### Container Structure

The `container.Container` structure tracks container state and metadata:

| Field | Type | Purpose |
|-------|------|---------|
| `ID` | `string` | Unique container ID |
| `Spec` | `*specs.Spec` | OCI runtime specification |
| `BundleDir` | `string` | Bundle directory path |
| `Status` | `Status` | Current container state |
| `CreatedAt` | `time.Time` | Creation timestamp |
| `Sandbox` | `*sandbox.Sandbox` | Reference to sandbox |
| `GoferPid` | `sandbox.Pid` | Gofer process PID |
| `CompatCgroup` | `cgroup.CgroupJSON` | Cgroup configuration |
| `Saver` | `StateFile` | Persistent state management |
| `GoferMountConfs` | `specutils.GoferMountConfFlags` | Mount overlay configuration |

Sources: [runsc/container/container.go:97-157]()

### Container Lifecycle Methods

The container implements the following lifecycle methods:

#### Creating a Container: `container.New()`

1. Validate container ID via `validateID()` [runsc/container/container.go:60-67]()
2. Create root directory and acquire lock via `Saver.LockForNew()` [runsc/container/container.go:200-215]()
3. Determine if root container (from annotations) or subcontainer [runsc/container/container.go:217-230]()
4. For root container:
   - Set up cgroups via `setupCgroupForRoot()` [runsc/container/container.go:232-245]()
   - Start gofer process via `createGoferProcess()` [runsc/container/container.go:247-260]()
   - Create sandbox via `sandbox.New()` [runsc/container/container.go:262-275]()
5. For subcontainer:
   - Load existing sandbox via `Load()` [runsc/container/container.go:347-360]()
   - Set up cgroup via `setupCgroupForSubcontainer()` [runsc/container/container.go:362-375]()
   - Create subcontainer in sandbox via `Sandbox.CreateSubcontainer()` [runsc/container/container.go:377-390]()
6. Change status to `Created` via `changeStatus()` [runsc/container/container.go:392-400]()
7. Save metadata via `saveLocked()` [runsc/container/container.go:402-410]()
8. Execute OCI hooks (`Prestart`, `CreateRuntime`) [runsc/container/container.go:412-425]()

Sources: [runsc/container/container.go:200-412]()

#### Starting a Container: `container.Start()`

1. Acquire state file lock via `Saver.lock()` [runsc/container/container.go:414-420]()
2. Require status is `Created` via `requireStatus()` [runsc/container/container.go:422-430]()
3. For root container: call `Sandbox.StartRoot()` [runsc/container/container.go:432-445]()
4. For subcontainer:
   - Create gofer process via `createGoferProcess()` [runsc/container/container.go:447-460]()
   - Call `Sandbox.StartSubcontainer()` [runsc/container/container.go:462-475]()
5. Execute OCI hooks (`Poststart`) [runsc/container/container.go:477-490]()
6. Change status to `Running` via `changeStatus()` [runsc/container/container.go:492-500]()
7. Save metadata via `saveLocked()` [runsc/container/container.go:502-510]()
8. Adjust OOM score via `adjustSandboxOOMScoreAdj()` and `adjustGoferOOMScoreAdj()` [runsc/container/container.go:512-520]()

Sources: [runsc/container/container.go:414-520]()

#### Waiting for Container: `container.Wait()`

1. Start goroutine to reap gofer process (if `goferIsChild`) [runsc/container/container.go:604-615]()
2. Call `Sandbox.Wait(cid)` which blocks until container exits [runsc/container/container.go:617-625]()
3. Change status to `Stopped` via `changeStatus()` [runsc/container/container.go:627-630]()
4. Return wait status [runsc/container/container.go:632-636]()

Sources: [runsc/container/container.go:604-636]()

#### Destroying a Container: `container.Destroy()`

1. Acquire state file lock via `Saver.lock()` [runsc/container/container.go:522-530]()
2. Stop container if still running via `stop()` [runsc/container/container.go:532-545]()
3. Destroy sandbox if root container via `Sandbox.destroy()` [runsc/container/container.go:547-560]()
4. Destroy cgroups via `CompatCgroup.Cgroup.Uninstall()` [runsc/container/container.go:562-575]()
5. Delete state file via `Saver.destroy()` [runsc/container/container.go:577-585]()

Sources: [runsc/container/container.go:522-585]()

## Multi-Container Pod Support

gVisor supports multiple containers sharing a single sandbox, which is essential for Kubernetes pod semantics. The first container (root container) creates the sandbox, and subsequent containers (subcontainers) join the existing sandbox.

### Root Container vs Subcontainer

The container type is determined by OCI spec annotations:

| Annotation | Value | Container Type |
|------------|-------|----------------|
| `io.kubernetes.cri.container-type` | `sandbox` or absent | Root container |
| `io.kubernetes.cri.container-type` | `container` | Subcontainer |
| `io.kubernetes.cri.sandbox-id` | `<sandbox-id>` | Required for subcontainers |

Sources: [runsc/specutils/specutils.go:179-190]()

### Multi-Container Architecture

```mermaid
graph TB
    subgraph "Host OS"
        subgraph "Sandbox Process (PID 1000)"
            Loader["boot.Loader<br/>sandboxID: 'abc123'"]
            Kernel["kernel.Kernel"]
            
            subgraph "Process Map"
                EP1["execProcess<br/>cid: 'abc123'<br/>pid: 0<br/>tg: ThreadGroup1"]
                EP2["execProcess<br/>cid: 'def456'<br/>pid: 0<br/>tg: ThreadGroup2"]
                EP3["execProcess<br/>cid: 'ghi789'<br/>pid: 0<br/>tg: ThreadGroup3"]
            end
            
            Loader --> Kernel
            Loader --> EP1
            Loader --> EP2
            Loader --> EP3
        end
        
        subgraph "Container Metadata"
            C1["Container<br/>ID: 'abc123'<br/>Status: Running<br/>Sandbox: *Sandbox"]
            C2["Container<br/>ID: 'def456'<br/>Status: Running<br/>Sandbox: *Sandbox"]
            C3["Container<br/>ID: 'ghi789'<br/>Status: Running<br/>Sandbox: *Sandbox"]
        end
        
        Gofer1["Gofer Process<br/>PID 1001"]
        Gofer2["Gofer Process<br/>PID 1002"]
        Gofer3["Gofer Process<br/>PID 1003"]
        
        C1 -.-> Loader
        C2 -.-> Loader
        C3 -.-> Loader
        
        Kernel -.->|"9P"| Gofer1
        Kernel -.->|"9P"| Gofer2
        Kernel -.->|"9P"| Gofer3
    end
```

Sources:
- [runsc/boot/loader.go:209-302]()
- [runsc/container/container.go:97-157]()
- [runsc/container/multi_container_test.go:47-69]()

### Container Creation Sequence

**Root Container Creation:**

```mermaid
sequenceDiagram
    participant CLI as "runsc create"
    participant C as "container.Container"
    participant S as "sandbox.Sandbox"
    participant SP as "Sandbox Process"
    participant L as "boot.Loader"
    
    CLI->>C: New(rootArgs)
    C->>C: isRoot(spec) = true
    C->>C: setupCgroupForRoot()
    C->>C: createGoferProcess()
    C->>S: New(sandboxArgs)
    S->>SP: Fork/exec 'runsc boot'
    SP->>L: boot.New(args)
    L->>L: Initialize kernel, controller
    SP-->>S: Ready (via startSyncFD)
    S-->>C: sandbox reference
    C->>C: changeStatus(Created)
    C->>C: saveLocked()
    C-->>CLI: Container created
```

**Subcontainer Creation:**

```mermaid
sequenceDiagram
    participant CLI as "runsc create"
    participant C as "container.Container"
    participant L as "container.Load()"
    participant S as "sandbox.Sandbox"
    participant CM as "boot.containerManager"
    participant Loader as "boot.Loader"
    
    CLI->>C: New(subArgs)
    C->>C: isRoot(spec) = false
    C->>C: Get sandboxID from annotation
    C->>L: Load(sandboxID)
    L-->>C: Existing container with sandbox
    C->>C: setupCgroupForSubcontainer()
    C->>S: CreateSubcontainer(cid, tty)
    S->>CM: RPC: ContMgrCreateSubcontainer
    CM->>Loader: createSubcontainer(cid, tty)
    Loader->>Loader: Track in processes map
    Loader-->>CM: Success
    CM-->>S: Success
    S-->>C: Success
    C->>C: changeStatus(Created)
    C->>C: saveLocked()
    C-->>CLI: Container created
```

Sources:
- [runsc/container/container.go:200-412]()
- [runsc/boot/controller.go:56-57]()
- [runsc/boot/loader.go:209-302]()

### Loader Container Management Methods

The `boot.Loader` provides methods for managing containers:

| Method | Purpose |
|--------|---------|
| `createSubcontainer(cid, tty)` | Creates a new subcontainer entry in the loader |
| `startSubcontainer(spec, conf, cid, ...)` | Starts a subcontainer's init process |
| `destroySubcontainer(cid)` | Stops and removes a subcontainer |
| `executeAsync(args)` | Executes a command in any container |
| `waitContainer(cid)` | Waits for a container to exit |
| `signalContainer(cid, signo, mode, all)` | Signals container processes |

Sources: [runsc/boot/loader.go:209-302]()

### Shared Resources in Multi-Container Sandbox

Containers in the same sandbox share:

1. **Kernel Instance**: Single `kernel.Kernel` for all containers [runsc/boot/loader.go:210-215]()
2. **Network Stack**: Localhost communication between containers [runsc/boot/loader.go:637-650]()
3. **IPC Namespace**: Shared across tasks in the same kernel [runsc/boot/loader.go:209-302]()
4. **Shared Mounts**: Mounts marked with `share=pod` annotation [runsc/boot/mount_hints.go:1-50]()
5. **PID Namespace**: Optional - can be shared or isolated per container [runsc/boot/loader.go:304-333]()

Containers maintain separate:

1. **Filesystem Roots**: Each container has its own rootfs [runsc/boot/vfs.go:191-202]()
2. **Process Namespace**: Can have isolated PID namespaces [runsc/boot/loader.go:304-333]()
3. **Cgroups**: Subcontainers can have separate resource limits [runsc/container/container.go:362-375]()
4. **Environment Variables**: Each container has its own environment [runsc/boot/loader.go:652-670]()

Sources:
- [runsc/container/multi_container_test.go:114-170]()
- [runsc/boot/loader.go:209-302]()

## Implementation Details

### Creating a Sandbox and Root Container

When creating the first container (root container), a new sandbox is created to host it:

1. The `Container.New()` method determines whether this is a root container [runsc/container/container.go:217-230]()
2. For a root container, it creates a new sandbox using `sandbox.New()` [runsc/container/container.go:262-275]()
3. The sandbox starts a new process with the `runsc boot` command [runsc/sandbox/sandbox.go:825-850]()
4. The sandbox initializes the Sentry kernel and control server [runsc/boot/loader.go:461-774]()
5. The container starts its application inside the sandbox [runsc/container/container.go:432-445]()

Sources:
- [runsc/container/container.go:200-412]()
- [runsc/sandbox/sandbox.go:825-1066]()

### Creating Subcontainers

When creating additional containers in an existing sandbox:

1. The `Container.New()` method detects this is not a root container (from annotations) [runsc/container/container.go:217-230]()
2. It loads the existing sandbox where this container should run [runsc/container/container.go:347-360]()
3. It creates a new container within the existing sandbox [runsc/container/container.go:377-390]()
4. When started, the container runs its application inside the existing sandbox [runsc/container/container.go:462-475]()

Sources:
- [runsc/container/container.go:200-412]()
- [runsc/sandbox/sandbox.go:389-407]()

### Control Flow and Communication

The sandbox exposes a control socket that containers use to communicate with the Sentry kernel:

1. The control socket is created during sandbox initialization [runsc/sandbox/sandbox.go:90-105]()
2. A `boot.controller` with uRPC server handles requests to the sandbox [runsc/boot/controller.go:197-206]()
3. The container sends commands (start, execute, signal, etc.) through this socket [runsc/sandbox/sandbox.go:194-197]()
4. The controller processes these commands and forwards them to the Sentry [runsc/boot/controller.go:241-258]()

Sources:
- [runsc/boot/controller.go:197-206]()
- [runsc/sandbox/sandbox.go:90-105]()

## Sandbox Components

### Loader

The `Loader` is a key component in the sandbox that:

1. Loads and initializes the Sentry kernel [runsc/boot/loader.go:567-620]()
2. Sets up the container's environment (mounts, network, etc.) [runsc/boot/vfs.go:191-202]()
3. Creates and manages container processes [runsc/boot/loader.go:1027-1045]()
4. Handles checkpointing and restoration [runsc/boot/restore.go:182-200]()

Sources:
- [runsc/boot/loader.go:209-302]()
- [runsc/boot/loader.go:461-774]()

### Gofer Process

The gofer process mediates access to the host filesystem:

1. It runs alongside the sandbox with access to the host filesystem [runsc/cmd/gofer.go:95-115]()
2. It serves file access requests from the Sentry via a socket connection [runsc/cmd/gofer.go:139-144]()
3. It implements access control and isolation for container filesystems [runsc/cmd/gofer.go:196-207]()
4. In DirectFS mode, the Sentry may access files directly with elevated privileges [runsc/config/flags.go:101-102]()

Sources:
- [runsc/cmd/gofer.go:95-115]()
- [runsc/container/container.go:120-123]()
- [runsc/config/flags.go:101-102]()

## Advanced Features

### Checkpoint and Restore

gVisor supports checkpointing a running sandbox and restoring it later:

1. Checkpoint captures the entire state of the sandbox and its containers [runsc/boot/controller.go:53-54]()
2. The state is written to disk, including memory pages and kernel state [runsc/boot/restore.go:79-83]()
3. Restore recreates the sandbox and containers from the saved state [runsc/boot/restore.go:182-200]()
4. This enables migration, snapshots, and fast startup from cached images [runsc/boot/restore.go:15-52]()

Sources:
- [runsc/boot/restore.go:68-112]()
- [runsc/boot/controller.go:53-148]()

### Multi-Container Management

When running multiple containers in a sandbox (like in Kubernetes pods):

1. Containers share the same Sentry kernel instance [runsc/boot/loader.go:210-215]()
2. They can communicate via localhost networking [runsc/boot/loader.go:637-650]()
3. Resource isolation is handled through cgroups [runsc/container/container.go:362-375]()
4. Mount namespaces can be shared or isolated [runsc/boot/vfs.go:191-202]()
5. PID namespaces can be shared or isolated [runsc/boot/loader.go:304-333]()

Sources:
- [runsc/container/multi_container_test.go:47-112]()
- [runsc/boot/loader.go:209-302]()

## Conclusion

The sandbox and container architecture in gVisor provides a strong isolation boundary between containerized applications and the host system. The sandbox runs a userspace kernel (Sentry) that intercepts and handles system calls, while containers provide the familiar abstraction for running applications. This model enables strong security, compatibility, and resource isolation while allowing flexible deployment scenarios like multi-container pods.

---

# Page: Checkpoint and Restore

# Checkpoint and Restore

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g3doc/user_guide/checkpoint_restore.md](g3doc/user_guide/checkpoint_restore.md)
- [pkg/compressio/BUILD](pkg/compressio/BUILD)
- [pkg/compressio/compressio.go](pkg/compressio/compressio.go)
- [pkg/compressio/compressio_test.go](pkg/compressio/compressio_test.go)
- [pkg/compressio/nocompressio.go](pkg/compressio/nocompressio.go)
- [pkg/compressio/nocompressio_test.go](pkg/compressio/nocompressio_test.go)
- [pkg/eventchannel/BUILD](pkg/eventchannel/BUILD)
- [pkg/eventchannel/event.go](pkg/eventchannel/event.go)
- [pkg/eventchannel/event_test.go](pkg/eventchannel/event_test.go)
- [pkg/eventchannel/processor.go](pkg/eventchannel/processor.go)
- [pkg/eventchannel/rate.go](pkg/eventchannel/rate.go)
- [pkg/safemem/seq_test.go](pkg/safemem/seq_test.go)
- [pkg/safemem/seq_unsafe.go](pkg/safemem/seq_unsafe.go)
- [pkg/sentry/control/BUILD](pkg/sentry/control/BUILD)
- [pkg/sentry/control/control.proto](pkg/sentry/control/control.proto)
- [pkg/sentry/control/events.go](pkg/sentry/control/events.go)
- [pkg/sentry/control/lifecycle.go](pkg/sentry/control/lifecycle.go)
- [pkg/sentry/control/state.go](pkg/sentry/control/state.go)
- [pkg/sentry/control/state_cuda.go](pkg/sentry/control/state_cuda.go)
- [pkg/sentry/fdcollector/fdcollector.go](pkg/sentry/fdcollector/fdcollector.go)
- [pkg/sentry/kernel/pipe/pipe_test.go](pkg/sentry/kernel/pipe/pipe_test.go)
- [pkg/sentry/mm/debug.go](pkg/sentry/mm/debug.go)
- [pkg/sentry/mm/procfs.go](pkg/sentry/mm/procfs.go)
- [pkg/sentry/state/BUILD](pkg/sentry/state/BUILD)
- [pkg/sentry/state/state.go](pkg/sentry/state/state.go)
- [pkg/sentry/state/state_metadata.go](pkg/sentry/state/state_metadata.go)
- [pkg/sentry/state/state_unsafe.go](pkg/sentry/state/state_unsafe.go)
- [pkg/shim/v1/runtimeoptions/runtimeoptions_test.go](pkg/shim/v1/runtimeoptions/runtimeoptions_test.go)
- [pkg/state/BUILD](pkg/state/BUILD)
- [pkg/state/decode.go](pkg/state/decode.go)
- [pkg/state/encode.go](pkg/state/encode.go)
- [pkg/state/pretty/pretty.go](pkg/state/pretty/pretty.go)
- [pkg/state/state.go](pkg/state/state.go)
- [pkg/state/statefile/BUILD](pkg/state/statefile/BUILD)
- [pkg/state/statefile/statefile.go](pkg/state/statefile/statefile.go)
- [pkg/state/statefile/statefile_test.go](pkg/state/statefile/statefile_test.go)
- [pkg/state/stats.go](pkg/state/stats.go)
- [pkg/state/tests/bench_test.go](pkg/state/tests/bench_test.go)
- [pkg/state/tests/load_test.go](pkg/state/tests/load_test.go)
- [pkg/state/tests/tests.go](pkg/state/tests/tests.go)
- [pkg/state/wire/BUILD](pkg/state/wire/BUILD)
- [pkg/state/wire/wire_test.go](pkg/state/wire/wire_test.go)
- [runsc/cmd/checkpoint.go](runsc/cmd/checkpoint.go)
- [runsc/cmd/create.go](runsc/cmd/create.go)
- [runsc/cmd/do.go](runsc/cmd/do.go)
- [runsc/cmd/restore.go](runsc/cmd/restore.go)
- [runsc/cmd/run.go](runsc/cmd/run.go)
- [runsc/cmd/statefile.go](runsc/cmd/statefile.go)
- [tools/go_generics/imports.go](tools/go_generics/imports.go)

</details>



## Purpose and Scope

This document describes gVisor's checkpoint and restore mechanism, which enables saving the complete state of a running sandbox to disk and later resuming execution from that saved state. This functionality supports live migration, state preservation across updates, and disaster recovery scenarios.

For information about sandbox lifecycle management (creation, startup, destruction), see [Sandbox and Container Lifecycle](2.2).

## Overview

Checkpoint and restore in gVisor operates at the sandbox level, capturing the state of all containers, the kernel, network stack, file systems, and process memory. The mechanism uses a multi-file format where application state is serialized separately from memory pages, enabling efficient incremental checkpoints and flexible restore strategies.

The checkpoint operation can be performed while containers continue running (`--leave-running` mode) or with the sandbox paused. Restore creates a new sandbox process and reconstructs the entire execution environment from saved state files.

**Key Characteristics:**
- **Multi-container support**: All containers in a sandbox are checkpointed/restored atomically.
- **Background restore**: Memory pages can be loaded asynchronously while containers resume execution.
- **Network stack preservation**: TCP connections and network state can be preserved.
- **State Serialization**: Uses a custom Go code generation tool, `go_stateify`, to generate serialization logic for complex kernel structures.

## Checkpoint Process Flow

```mermaid
graph TB
    CLI["runsc checkpoint<br/>cmd.Checkpoint.Execute"]
    Container["container.Container.Checkpoint"]
    Sandbox["sandbox.Sandbox.Checkpoint"]
    Controller["control.State.Save<br/>(RPC Server)"]
    Kernel["kernel.Kernel.SaveTo"]
    StateWriter["state.SaveOpts.Save"]
    
    subgraph "Checkpoint Files"
        StateFile["state file<br/>kernel + metadata"]
        PagesMetadata["pages.meta<br/>page mappings"]
        PagesFile["pages<br/>memory contents"]
    end
    
    CLI -->|"calls"| Container
    Container -->|"calls"| Sandbox
    Sandbox -->|"urpc.Call(State.Save)"| Controller
    Controller -->|"calls"| StateWriter
    StateWriter -->|"calls"| Kernel
    StateWriter -->|"writes"| StateFile
    StateWriter -->|"writes"| PagesMetadata
    StateWriter -->|"writes"| PagesFile
    
    Controller -->|"pause tasks"| Kernel
    Controller -->|"resume tasks"| Kernel
```

**Sources:** [runsc/cmd/checkpoint.go:95-132](), [pkg/sentry/control/state.go:168-176](), [pkg/sentry/state/state.go:94-174](), [pkg/sentry/state/state.go:111-118]()

### Checkpoint Command and Options

The `runsc checkpoint` command initiates the operation via the `Checkpoint` struct [runsc/cmd/checkpoint.go:35-52](). Key configuration options include:

| Option | Flag | Description |
|--------|------|-------------|
| `imagePath` | `--image-path` | Directory to save checkpoint files [runsc/cmd/checkpoint.go:71](). |
| `leaveRunning` | `--leave-running` | Restart the container after checkpointing [runsc/cmd/checkpoint.go:72](). |
| `compression` | `--compression` | Compress checkpoint image (none\|flate-best-speed) [runsc/cmd/checkpoint.go:73](). |
| `excludeCommittedZeroPages` | `--exclude-committed-zero-pages` | Skip zero-filled memory pages [runsc/cmd/checkpoint.go:74](). |
| `direct` | `--direct` | Use `O_DIRECT` for writing checkpoint pages file [runsc/cmd/checkpoint.go:75](). |
| `cudaCheckpointPath` | `--cuda-checkpoint-path` | Path to the `cuda-checkpoint` binary in the container [runsc/cmd/checkpoint.go:76](). |
| `cudaCheckpointSequential` | `--cuda-checkpoint-sequential` | Run `cuda-checkpoint` sequentially [runsc/cmd/checkpoint.go:77](). |
| `saveRestoreExecArgv` | `--save-restore-exec-argv` | Argv for a save/restore binary executed in the sandbox [runsc/cmd/checkpoint.go:78](). |
| `saveRestoreExecTimeout` | `--save-restore-exec-timeout` | Timeout for the save/restore binary [runsc/cmd/checkpoint.go:79](). |

**Sources:** [runsc/cmd/checkpoint.go:70-79](), [g3doc/user_guide/checkpoint_restore.md:63-118]()

### State Serialization Framework (go_stateify)

gVisor utilizes a custom tool called `go_stateify` [tools/go_generics/imports.go:17]() to automate the generation of `Load` and `Save` methods for Go types. This tool parses struct tags to determine how fields should be handled:

- **`nosave` / `ignore`**: Field is skipped during serialization [tools/go_generics/imports.go:157]().
- **`wait`**: Field requires a callback to be executed after it is loaded [tools/go_generics/imports.go:152]().
- **`zerovalue`**: Field is reset to its zero value on restore [tools/go_generics/imports.go:142]().
- **`manual`**: Field serialization is handled by custom logic in the type [tools/go_generics/imports.go:157]().

**Sources:** [tools/go_generics/imports.go:131-167]()

## State File Format

The state file created by `statefile.NewWriter` [pkg/state/statefile/statefile.go:151]() follows a specific layout to ensure metadata and data integrity:

| Component | Format | Description |
|-----------|--------|-------------|
| **Magic Header** | 8 bytes | `\x67\x56\x69\x73\x6f\x72\x53\x46` [pkg/state/statefile/statefile.go:72](). |
| **Metadata Length** | 8 bytes | Big-endian length of the JSON metadata [pkg/state/statefile/statefile.go:35](). |
| **Metadata** | JSON | Map of string keys/values (e.g., version, timestamp) [pkg/state/statefile/statefile.go:36](). |
| **Data Stream** | Binary | Serialized kernel objects, potentially compressed [pkg/state/statefile/statefile.go:43](). |

**Sources:** [pkg/state/statefile/statefile.go:20-44](), [pkg/state/statefile/statefile.go:71-82]()

### Compression and Integrity

Compression is handled by the `compressio` package [pkg/compressio/compressio.go:15-17]().
- **Flate**: Parallel compression using `compress/flate` [pkg/compressio/compressio.go:150-171]().
- **No Compression**: `nocompressio.go` provides a `SimpleWriter` that bypasses compression but maintains SHA-256 integrity checks [pkg/compressio/nocompressio.go:26-27]().
- **Hashing**: Optional SHA-256 hashing ensures that the state stream has not been corrupted or tampered with [pkg/compressio/compressio.go:173-180]().

**Sources:** [pkg/state/statefile/statefile.go:95-104](), [pkg/compressio/nocompressio.go:26-48](), [pkg/compressio/compressio.go:21-44]()

## Restore Process Flow

Restoring a container involves creating a new sandbox process and initializing it with the saved state.

```mermaid
graph TB
    CLI["runsc restore<br/>cmd.Restore.Execute"]
    Container["container.Container.Restore"]
    Sandbox["sandbox.Sandbox.Restore"]
    Controller["control.State.Restore<br/>(RPC)"]
    Decoder["state.decodeState.lookup"]
    Kernel["kernel.Kernel.LoadFrom"]
    
    CLI -->|"calls"| Container
    Container -->|"calls"| Sandbox
    Sandbox -->|"urpc.Call(State.Restore)"| Controller
    Controller -->|"initializes"| Decoder
    Decoder -->|"reconstructs"| Kernel
    
    subgraph "State Decoding"
        Objects["Object IDs"]
        Callbacks["internalCallback"]
        Pending["pending odsList"]
    end
    
    Decoder --> Objects
    Objects --> Callbacks
    Callbacks -->|"triggers"| Pending
```

**Sources:** [runsc/cmd/restore.go:119-211](), [pkg/state/decode.go:151-177](), [pkg/sentry/control/state.go:178-192]()

### Restore Sequence

1. **Initialization**: The `runsc restore` command loads the container metadata and opens the image path [runsc/cmd/restore.go:156-187]().
2. **RPC Call**: The sandbox process receives a `Restore` RPC containing file descriptors for the state and pages files [pkg/sentry/control/state.go:67-97]().
3. **Graph Decoding**: The `state.decodeState` [pkg/state/decode.go:151]() reads the serialized object graph. It uses a `blockedBy` counter [pkg/state/decode.go:79]() to manage dependencies between objects, ensuring that an object is only "complete" once all its referenced objects are loaded.
4. **Callbacks**: Post-load callbacks (registered via `go_stateify`) are executed to re-initialize non-serializable state (e.g., host-specific pointers) [pkg/state/decode.go:202-205]().

**Sources:** [pkg/state/decode.go:189-211](), [runsc/cmd/restore.go:119-211]()

### Background Restore Optimization

If the `--background` flag is provided during restore [runsc/cmd/restore.go:83](), gVisor allows the application to start execution as soon as the kernel metadata is loaded [g3doc/user_guide/checkpoint_restore.md:96-98]().
- **On-demand Loading**: If the application accesses a memory page that hasn't been restored yet, the Sentry prioritizes loading that page from the `pages` file [g3doc/user_guide/checkpoint_restore.md:102-104]().
- **Async Loader**: An internal `AsyncMFLoader` handles the background transfer of remaining memory regions [g3doc/user_guide/checkpoint_restore.md:98-99]().

**Sources:** [g3doc/user_guide/checkpoint_restore.md:94-118](), [runsc/cmd/restore.go:83-84]()

## Summary of Key Entities

| Code Entity | File Path | Role |
|-------------|-----------|------|
| `Checkpoint` | `runsc/cmd/checkpoint.go` | CLI command implementation for saving state. |
| `Restore` | `runsc/cmd/restore.go` | CLI command implementation for resuming state. |
| `SaveOpts` | `pkg/sentry/state/state.go` | High-level options for the kernel save operation. |
| `decodeState` | `pkg/state/decode.go` | Manages the object graph reconstruction during restore. |
| `statefile.Writer` | `pkg/state/statefile/statefile.go` | Implements the gVisor state file format (magic, metadata, data). |
| `SimpleWriter` | `pkg/compressio/nocompressio.go` | Handles non-compressed data streams with SHA-256 integrity. |
| `Lifecycle` | `pkg/sentry/control/lifecycle.go` | Manages container lifecycle, including state transitions. |
| `ContainerNamespaces` | `pkg/sentry/control/lifecycle.go` | Holds mount and PID namespaces for a container. |
| `Container` | `pkg/sentry/control/lifecycle.go` | Represents a container within the sandbox. |
| `StartContainerArgs` | `pkg/sentry/control/lifecycle.go` | Arguments for starting a container. |
| `State` | `pkg/sentry/control/state.go` | RPC handler for state-related operations (Save, Restore). |
| `SaveRestoreExecOpts` | `pkg/sentry/control/state.go` | Options for executing a binary during save/restore. |
| `CompressionLevel` | `pkg/state/statefile/statefile.go` | Defines supported compression levels for state files. |
| `worker` | `pkg/compressio/compressio.go` | Handles parallel compression/decompression of data chunks. |

**Sources:** [runsc/cmd/checkpoint.go:35](), [runsc/cmd/restore.go:35](), [pkg/sentry/state/state.go:45](), [pkg/state/decode.go:151](), [pkg/state/statefile/statefile.go:151](), [pkg/compressio/nocompressio.go:173](), [pkg/sentry/control/lifecycle.go:42](), [pkg/sentry/control/lifecycle.go:62](), [pkg/sentry/control/lifecycle.go:83](), [pkg/sentry/control/lifecycle.go:95](), [pkg/sentry/control/state.go:66](), [pkg/sentry/control/state.go:113](), [pkg/state/statefile/statefile.go:95](), [pkg/compressio/compressio.go:131]()

---

# Page: Platform Abstraction Layer

# Platform Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/cpuid/BUILD](pkg/cpuid/BUILD)
- [pkg/cpuid/cpuid.go](pkg/cpuid/cpuid.go)
- [pkg/cpuid/cpuid_amd64.go](pkg/cpuid/cpuid_amd64.go)
- [pkg/cpuid/cpuid_amd64_test.go](pkg/cpuid/cpuid_amd64_test.go)
- [pkg/cpuid/cpuid_arm64.go](pkg/cpuid/cpuid_arm64.go)
- [pkg/cpuid/cpuid_parse_test.go](pkg/cpuid/cpuid_parse_test.go)
- [pkg/cpuid/cpuid_test.go](pkg/cpuid/cpuid_test.go)
- [pkg/cpuid/features_amd64.go](pkg/cpuid/features_amd64.go)
- [pkg/cpuid/native_amd64.go](pkg/cpuid/native_amd64.go)
- [pkg/cpuid/native_amd64.s](pkg/cpuid/native_amd64.s)
- [pkg/cpuid/native_arm64.go](pkg/cpuid/native_arm64.go)
- [pkg/cpuid/static_amd64.go](pkg/cpuid/static_amd64.go)
- [pkg/ring0/aarch64.go](pkg/ring0/aarch64.go)
- [pkg/ring0/defs.go](pkg/ring0/defs.go)
- [pkg/ring0/defs_amd64.go](pkg/ring0/defs_amd64.go)
- [pkg/ring0/entry_amd64.go](pkg/ring0/entry_amd64.go)
- [pkg/ring0/entry_amd64.s](pkg/ring0/entry_amd64.s)
- [pkg/ring0/kernel.go](pkg/ring0/kernel.go)
- [pkg/ring0/kernel_amd64.go](pkg/ring0/kernel_amd64.go)
- [pkg/ring0/kernel_arm64.go](pkg/ring0/kernel_arm64.go)
- [pkg/ring0/lib_amd64.go](pkg/ring0/lib_amd64.go)
- [pkg/ring0/lib_amd64.s](pkg/ring0/lib_amd64.s)
- [pkg/ring0/lib_arm64.go](pkg/ring0/lib_arm64.go)
- [pkg/ring0/lib_arm64.s](pkg/ring0/lib_arm64.s)
- [pkg/ring0/pagetables/BUILD](pkg/ring0/pagetables/BUILD)
- [pkg/ring0/pagetables/pagetables_aarch64.go](pkg/ring0/pagetables/pagetables_aarch64.go)
- [pkg/ring0/pagetables/pagetables_amd64.go](pkg/ring0/pagetables/pagetables_amd64.go)
- [pkg/ring0/pagetables/pagetables_amd64_test.go](pkg/ring0/pagetables/pagetables_amd64_test.go)
- [pkg/ring0/pagetables/pagetables_arm64.go](pkg/ring0/pagetables/pagetables_arm64.go)
- [pkg/ring0/pagetables/pagetables_arm64_test.go](pkg/ring0/pagetables/pagetables_arm64_test.go)
- [pkg/ring0/pagetables/pagetables_test.go](pkg/ring0/pagetables/pagetables_test.go)
- [pkg/ring0/pagetables/pagetables_x86.go](pkg/ring0/pagetables/pagetables_x86.go)
- [pkg/ring0/pagetables/walker_amd64.go](pkg/ring0/pagetables/walker_amd64.go)
- [pkg/ring0/pagetables/walker_arm64.go](pkg/ring0/pagetables/walker_arm64.go)
- [pkg/ring0/x86.go](pkg/ring0/x86.go)
- [pkg/seccomp/seccomp_unsafe.go](pkg/seccomp/seccomp_unsafe.go)
- [pkg/sentry/arch/fpu/fpu_arm64.go](pkg/sentry/arch/fpu/fpu_arm64.go)
- [pkg/sentry/hostcpu/getcpu_amd64.s](pkg/sentry/hostcpu/getcpu_amd64.s)
- [pkg/sentry/platform/kvm/BUILD](pkg/sentry/platform/kvm/BUILD)
- [pkg/sentry/platform/kvm/address_space.go](pkg/sentry/platform/kvm/address_space.go)
- [pkg/sentry/platform/kvm/bluepill.go](pkg/sentry/platform/kvm/bluepill.go)
- [pkg/sentry/platform/kvm/bluepill_amd64.go](pkg/sentry/platform/kvm/bluepill_amd64.go)
- [pkg/sentry/platform/kvm/bluepill_amd64.s](pkg/sentry/platform/kvm/bluepill_amd64.s)
- [pkg/sentry/platform/kvm/bluepill_amd64_unsafe.go](pkg/sentry/platform/kvm/bluepill_amd64_unsafe.go)
- [pkg/sentry/platform/kvm/bluepill_arm64.go](pkg/sentry/platform/kvm/bluepill_arm64.go)
- [pkg/sentry/platform/kvm/bluepill_arm64.s](pkg/sentry/platform/kvm/bluepill_arm64.s)
- [pkg/sentry/platform/kvm/bluepill_arm64_unsafe.go](pkg/sentry/platform/kvm/bluepill_arm64_unsafe.go)
- [pkg/sentry/platform/kvm/bluepill_fault.go](pkg/sentry/platform/kvm/bluepill_fault.go)
- [pkg/sentry/platform/kvm/bluepill_unsafe.go](pkg/sentry/platform/kvm/bluepill_unsafe.go)
- [pkg/sentry/platform/kvm/context.go](pkg/sentry/platform/kvm/context.go)
- [pkg/sentry/platform/kvm/kvm.go](pkg/sentry/platform/kvm/kvm.go)
- [pkg/sentry/platform/kvm/kvm_amd64.go](pkg/sentry/platform/kvm/kvm_amd64.go)
- [pkg/sentry/platform/kvm/kvm_amd64_unsafe.go](pkg/sentry/platform/kvm/kvm_amd64_unsafe.go)
- [pkg/sentry/platform/kvm/kvm_arm64.go](pkg/sentry/platform/kvm/kvm_arm64.go)
- [pkg/sentry/platform/kvm/kvm_arm64_unsafe.go](pkg/sentry/platform/kvm/kvm_arm64_unsafe.go)
- [pkg/sentry/platform/kvm/kvm_const.go](pkg/sentry/platform/kvm/kvm_const.go)
- [pkg/sentry/platform/kvm/kvm_const_arm64.go](pkg/sentry/platform/kvm/kvm_const_arm64.go)
- [pkg/sentry/platform/kvm/kvm_test.go](pkg/sentry/platform/kvm/kvm_test.go)
- [pkg/sentry/platform/kvm/machine.go](pkg/sentry/platform/kvm/machine.go)
- [pkg/sentry/platform/kvm/machine_amd64.go](pkg/sentry/platform/kvm/machine_amd64.go)
- [pkg/sentry/platform/kvm/machine_amd64_unsafe.go](pkg/sentry/platform/kvm/machine_amd64_unsafe.go)
- [pkg/sentry/platform/kvm/machine_arm64.go](pkg/sentry/platform/kvm/machine_arm64.go)
- [pkg/sentry/platform/kvm/machine_arm64_unsafe.go](pkg/sentry/platform/kvm/machine_arm64_unsafe.go)
- [pkg/sentry/platform/kvm/machine_unsafe.go](pkg/sentry/platform/kvm/machine_unsafe.go)
- [pkg/sentry/platform/kvm/physical_map.go](pkg/sentry/platform/kvm/physical_map.go)
- [pkg/sentry/platform/kvm/physical_map_amd64.go](pkg/sentry/platform/kvm/physical_map_amd64.go)
- [pkg/sentry/platform/kvm/physical_map_arm64.go](pkg/sentry/platform/kvm/physical_map_arm64.go)
- [pkg/sentry/platform/kvm/testutil/testutil_amd64.s](pkg/sentry/platform/kvm/testutil/testutil_amd64.s)
- [pkg/sentry/platform/platform.go](pkg/sentry/platform/platform.go)
- [pkg/sentry/platform/ptrace/BUILD](pkg/sentry/platform/ptrace/BUILD)
- [pkg/sentry/platform/ptrace/ptrace.go](pkg/sentry/platform/ptrace/ptrace.go)
- [pkg/sentry/platform/ptrace/ptrace_unsafe.go](pkg/sentry/platform/ptrace/ptrace_unsafe.go)
- [pkg/sentry/platform/ptrace/subprocess.go](pkg/sentry/platform/ptrace/subprocess.go)
- [pkg/sentry/platform/ptrace/subprocess_amd64.go](pkg/sentry/platform/ptrace/subprocess_amd64.go)
- [pkg/sentry/platform/ptrace/subprocess_arm64.go](pkg/sentry/platform/ptrace/subprocess_arm64.go)
- [pkg/sentry/platform/ptrace/subprocess_linux.go](pkg/sentry/platform/ptrace/subprocess_linux.go)
- [pkg/sentry/platform/ptrace/subprocess_linux_unsafe.go](pkg/sentry/platform/ptrace/subprocess_linux_unsafe.go)
- [pkg/sentry/platform/systrap/BUILD](pkg/sentry/platform/systrap/BUILD)
- [pkg/sentry/platform/systrap/context_queue.go](pkg/sentry/platform/systrap/context_queue.go)
- [pkg/sentry/platform/systrap/metrics.go](pkg/sentry/platform/systrap/metrics.go)
- [pkg/sentry/platform/systrap/shared_context.go](pkg/sentry/platform/systrap/shared_context.go)
- [pkg/sentry/platform/systrap/stub_unsafe.go](pkg/sentry/platform/systrap/stub_unsafe.go)
- [pkg/sentry/platform/systrap/subprocess.go](pkg/sentry/platform/systrap/subprocess.go)
- [pkg/sentry/platform/systrap/subprocess_amd64.go](pkg/sentry/platform/systrap/subprocess_amd64.go)
- [pkg/sentry/platform/systrap/subprocess_arm64.go](pkg/sentry/platform/systrap/subprocess_arm64.go)
- [pkg/sentry/platform/systrap/subprocess_unsafe.go](pkg/sentry/platform/systrap/subprocess_unsafe.go)
- [pkg/sentry/platform/systrap/sysmsg/BUILD](pkg/sentry/platform/systrap/sysmsg/BUILD)
- [pkg/sentry/platform/systrap/sysmsg/sighandler_amd64.c](pkg/sentry/platform/systrap/sysmsg/sighandler_amd64.c)
- [pkg/sentry/platform/systrap/sysmsg/sighandler_arm64.c](pkg/sentry/platform/systrap/sysmsg/sighandler_arm64.c)
- [pkg/sentry/platform/systrap/sysmsg/syshandler_amd64.S](pkg/sentry/platform/systrap/sysmsg/syshandler_amd64.S)
- [pkg/sentry/platform/systrap/sysmsg/sysmsg.go](pkg/sentry/platform/systrap/sysmsg/sysmsg.go)
- [pkg/sentry/platform/systrap/sysmsg/sysmsg.h](pkg/sentry/platform/systrap/sysmsg/sysmsg.h)
- [pkg/sentry/platform/systrap/sysmsg/sysmsg_amd64.go](pkg/sentry/platform/systrap/sysmsg/sysmsg_amd64.go)
- [pkg/sentry/platform/systrap/sysmsg/sysmsg_arm64.go](pkg/sentry/platform/systrap/sysmsg/sysmsg_arm64.go)
- [pkg/sentry/platform/systrap/sysmsg/sysmsg_lib.c](pkg/sentry/platform/systrap/sysmsg/sysmsg_lib.c)
- [pkg/sentry/platform/systrap/sysmsg/sysmsg_offsets.h](pkg/sentry/platform/systrap/sysmsg/sysmsg_offsets.h)
- [pkg/sentry/platform/systrap/sysmsg/sysmsg_offsets_amd64.h](pkg/sentry/platform/systrap/sysmsg/sysmsg_offsets_amd64.h)
- [pkg/sentry/platform/systrap/sysmsg/sysmsg_unsafe.go](pkg/sentry/platform/systrap/sysmsg/sysmsg_unsafe.go)
- [pkg/sentry/platform/systrap/sysmsg_thread.go](pkg/sentry/platform/systrap/sysmsg_thread.go)
- [pkg/sentry/platform/systrap/sysmsg_thread_unsafe.go](pkg/sentry/platform/systrap/sysmsg_thread_unsafe.go)
- [pkg/sentry/platform/systrap/systrap.go](pkg/sentry/platform/systrap/systrap.go)
- [pkg/sentry/time/muldiv_amd64.s](pkg/sentry/time/muldiv_amd64.s)

</details>



## Introduction

The Platform Abstraction Layer is the foundational component that enables gVisor to execute sandboxed application code. It provides an abstraction over different execution mechanisms, allowing the Sentry kernel to run guest application code while intercepting system calls and maintaining strong isolation from the host.

The platform interface decouples the Sentry kernel from the underlying execution mechanism, allowing gVisor to support multiple implementations (KVM, ptrace, systrap) with different performance and security characteristics. The platform is responsible for:

- Creating and managing address spaces for guest applications.
- Executing guest code with system call interception.
- Managing context switching between guest and Sentry.
- Providing isolation boundaries between sandboxed code and the host.
- CPU feature detection and emulation (e.g., CPUID).

Sources:
- [pkg/sentry/platform/platform.go:1-100]()
- [pkg/sentry/platform/kvm/kvm.go:15-29]()
- [pkg/sentry/platform/systrap/systrap.go:15-41]()

## Platform Architecture Overview

```mermaid
graph TD
    subgraph "Sentry Process"
        Kernel["kernel.Kernel"]
        Kernel -->|"platform.Platform"| PlatformInterface["Platform Interface"]
        
        Task["Task (Application Thread)"]
        Task -->|"Uses"| PlatformInterface
        
        AddressSpace["AddressSpace"]
        Context["Context"]
        
        PlatformInterface -->|"Creates"| AddressSpace
        PlatformInterface -->|"Creates"| Context
    end
    
    subgraph "Platform Implementations"
        PlatformInterface -.->|"KVM"| KVMPlatform["kvm.KVM"]
        PlatformInterface -.->|"ptrace"| PtracePlatform["ptrace.PTrace"]
        PlatformInterface -.->|"systrap"| SystrapPlatform["systrap.Systrap"]
    end
    
    subgraph "Execution Layer"
        KVMPlatform -->|"/dev/kvm"| KVMDevice["KVM Device"]
        KVMDevice -->|"Hardware Virt"| GuestCode["Guest Application Code"]
        
        PtracePlatform -->|"ptrace(2)"| Subprocess["Stub Process"]
        Subprocess -->|"Executes"| GuestCode
        
        SystrapPlatform -->|"seccomp + signals"| SystrapStub["Systrap Stub"]
        SystrapStub -->|"Executes"| GuestCode
    end
    
    GuestCode -->|"System Call"| PlatformInterface
```

The platform abstraction consists of several key interfaces and types that the Sentry uses to execute guest code. The `kernel.Kernel` holds a reference to a `platform.Platform` instance, which is selected at sandbox startup.

Sources:
- [pkg/sentry/platform/platform.go:1-50]()
- [pkg/sentry/platform/kvm/kvm.go:64-71]()
- [pkg/sentry/platform/systrap/systrap.go:127-149]()

## Platform Implementations

gVisor supports three primary platform implementations, each with distinct execution models:

### KVM Platform

The KVM platform leverages hardware virtualization extensions (Intel VT-x or AMD-V) to provide high performance. It uses the Linux KVM API through `/dev/kvm` to create a virtual machine environment where the Sentry acts as the hypervisor.

#### The Machine and vCPU Model
The KVM implementation organizes state into a `machine` struct, representing the VM, and multiple `vCPU` structs representing virtual processors.

- **`machine`**: Contains global VM state, including the VM file descriptor (`fd`), memory slot management, and shared upper page tables [pkg/sentry/platform/kvm/machine.go:40-94]().
- **`vCPU`**: Manages the execution of a single virtual CPU. It embeds `ring0.CPU` and tracks state such as `vCPUGuest` or `vCPUUser` [pkg/sentry/platform/kvm/machine.go:176-224]().

#### Bluepill Mechanism
The "bluepill" is the mechanism used to transition a host thread into guest mode. It involves a signal handler (`bluepillHandler`) that executes a `KVM_RUN` ioctl [pkg/sentry/platform/kvm/bluepill_unsafe.go:142-157]().

```mermaid
sequenceDiagram
    participant S as Sentry Thread
    participant K as KVM Kernel Module
    participant G as Guest Application
    
    S->>S: bluepillHandler()
    loop KVM_RUN Loop
        S->>K: ioctl(vCPU_fd, KVM_RUN)
        K->>G: VM Entry (Hardware Switch)
        G->>G: Execute Application Code
        G->>K: VM Exit (Syscall/Fault)
        K-->>S: ioctl returns
        S->>S: Handle ExitReason (e.g., _KVM_EXIT_IO)
    end
```

Sources:
- [pkg/sentry/platform/kvm/machine.go:40-224]()
- [pkg/sentry/platform/kvm/bluepill_unsafe.go:142-210]()
- [pkg/sentry/platform/kvm/kvm.go:47-62]()

### Systrap Platform

The `systrap` platform uses seccomp-bpf and signal handling to intercept system calls. It is designed to be faster than `ptrace` by using shared memory for communication between the Sentry and "stub" threads.

- **Stub Process**: A child process (`subprocess`) created for each address space [pkg/sentry/platform/systrap/subprocess.go:127-181]().
- **Sysmsg**: A shared memory structure used to synchronize the Sentry and stub threads without expensive syscalls [pkg/sentry/platform/systrap/systrap.go:27-33]().
- **Context Queue**: A queue used to manage which platform contexts are ready to be executed by available stub threads [pkg/sentry/platform/systrap/subprocess.go:175-177]().

```mermaid
graph TD
    subgraph "Sentry Process"
        Sentry["Sentry (Go)"]
        Sentry -- "syscall.Syscall" --> HostKernel["Host Kernel"]
    end

    subgraph "Systrap Subprocess"
        StubProcess["Stub Process (C/Assembly)"]
        StubProcess -- "ptrace(2)" --> HostKernel
        StubProcess -- "seccomp(2)" --> HostKernel
        StubProcess -- "Signals (SIGSYS, SIGSEGV)" --> HostKernel
    end

    subgraph "Shared Memory"
        SysmsgSharedMem["sysmsg.Sysmsg (Shared Memory)"]
        ContextQueueSharedMem["contextQueue (Shared Memory)"]
    end

    Sentry -- "Writes to" --> SysmsgSharedMem
    SysmsgSharedMem -- "Read by" --> StubProcess
    StubProcess -- "Writes to" --> SysmsgSharedMem
    SysmsgSharedMem -- "Read by" --> Sentry

    Sentry -- "Manages" --> ContextQueueSharedMem
    StubProcess -- "Updates" --> ContextQueueSharedMem

    StubProcess -- "Executes Guest Code" --> GuestApp["Guest Application Code"]
    GuestApp -- "Intercepted Syscall" --> StubProcess
    GuestApp -- "Memory Fault" --> StubProcess

    HostKernel -- "Delivers Signal" --> StubProcess
    HostKernel -- "ptrace events" --> StubProcess
```

Sources:
- [pkg/sentry/platform/systrap/systrap.go:15-41]()
- [pkg/sentry/platform/systrap/subprocess.go:127-181]()
- [pkg/sentry/platform/systrap/subprocess.go:175-177]()
- [pkg/sentry/platform/systrap/sysmsg/sysmsg.go]()

### Ptrace Platform

The `ptrace` platform is the most compatible but slowest implementation. It uses `PTRACE_SYSEMU` to intercept system calls in a stub process.

- **Subprocess**: Manages a pool of threads in a traced process [pkg/sentry/platform/ptrace/subprocess.go:138-157]().
- **Thread Pool**: Tracks threads by their host TID and manages ptrace attachment [pkg/sentry/platform/ptrace/subprocess.go:80-90]().

```mermaid
graph TD
    subgraph "Sentry Process"
        Sentry["Sentry (Go)"]
        Sentry -- "ptrace(PTRACE_ATTACH)" --> HostKernel["Host Kernel"]
        Sentry -- "ptrace(PTRACE_SYSCALL)" --> HostKernel
        Sentry -- "ptrace(PTRACE_GETREGS)" --> HostKernel
        Sentry -- "ptrace(PTRACE_SETREGS)" --> HostKernel
    end

    subgraph "Ptrace Subprocess"
        StubProcess["Stub Process (Traced)"]
        StubProcess -- "syscall(2)" --> HostKernel
        StubProcess -- "Memory Access" --> HostKernel
    end

    HostKernel -- "ptrace events (SIGTRAP)" --> Sentry
    HostKernel -- "Signals" --> StubProcess

    StubProcess -- "Executes Guest Code" --> GuestApp["Guest Application Code"]
    GuestApp -- "Syscall" --> StubProcess
    GuestApp -- "Memory Fault" --> StubProcess
```

Sources:
- [pkg/sentry/platform/ptrace/subprocess.go:138-157]()
- [pkg/sentry/platform/ptrace/subprocess.go:80-135]()

## Address Space Management

Address spaces define the memory mappings for the sandboxed application. 

- **KVM**: Uses `pagetables.PageTables` which are mapped into KVM memory slots via `KVM_SET_USER_MEMORY_REGION` [pkg/sentry/platform/kvm/machine_unsafe.go:49-65](). The `addressSpace` struct in KVM holds the `pagetables.PageTables` and a `dirtySet` for tracking modified pages [pkg/sentry/platform/kvm/kvm.go:163-173]().
- **Systrap/Ptrace**: Use host process address spaces, where the Sentry manipulates mappings in the stub process using `mmap` and `munmap` inside the stub.

Sources:
- [pkg/sentry/platform/kvm/machine_unsafe.go:49-65]()
- [pkg/sentry/platform/kvm/kvm.go:163-173]()

## CPU Feature Detection (CPUID)

gVisor must present a consistent CPU model to the guest application.

- **`FeatureSet`**: Encapsulates the set of CPU features (e.g., AVX, HT) available to the guest [pkg/cpuid/cpuid.go:60-66]().
- **CPUID Faulting**: On KVM, the platform attempts to enable CPUID faulting so that the Sentry can intercept and emulate the `CPUID` instruction, providing a synthetic feature set [pkg/sentry/platform/kvm/machine_amd64.go:159-168]().
- **Host Compatibility**: The platform checks if the requested feature set is a subset of the host's physical capabilities [pkg/cpuid/cpuid.go:172-184]().

Sources:
- [pkg/cpuid/cpuid.go:15-184]()
- [pkg/sentry/platform/kvm/machine_amd64.go:159-171]()

## Implementation Details: KVM Initialization

Initialization of the KVM platform involves setting up architecture-specific registers and page tables.

| Component | Responsibility | Code Reference |
|-----------|----------------|----------------|
| `initArchState` (Machine) | Sets legacy TSS address and creates initial vCPUs | [pkg/sentry/platform/kvm/machine_amd64.go:40-61]() |
| `initArchState` (vCPU) | Sets CR0, CR3 (Page Tables), CR4, EFER, and IDT/GDT | [pkg/sentry/platform/kvm/machine_amd64.go:90-152]() |
| `setCPUID` | Configures the CPUID leaves visible to the guest | [pkg/sentry/platform/kvm/machine_amd64.go:129-131]() |
| `setSystemTime` | Synchronizes the guest TSC offset with host time | [pkg/sentry/platform/kvm/machine_amd64.go:154-157]()

For ARM64, `initArchState` for `machine` initializes all vCPUs, which is crucial for KVM timer mechanisms [pkg/sentry/platform/kvm/machine_arm64_unsafe.go:43-66](). The `vCPU`'s `initArchState` sets various ARM64-specific registers like `TCR_EL1`, `MAIR_EL1`, `TTBR0_EL1`, `TTBR1_EL1`, `CNTKCTL_EL1`, `CPACR_EL1`, `SCTLR_EL1`, `TPIDR_EL1`, `SP_EL1`, `PC`, and `VBAR_EL1` [pkg/sentry/platform/kvm/machine_arm64_unsafe.go:69-191]().

Sources:
- [pkg/sentry/platform/kvm/machine_amd64.go:40-171]()
- [pkg/sentry/platform/kvm/machine_arm64_unsafe.go:43-66]()
- [pkg/sentry/platform/kvm/machine_arm64_unsafe.go:69-191]()

---

# Page: Sentry Kernel Emulation

# Sentry Kernel Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/abi/linux/BUILD](pkg/abi/linux/BUILD)
- [pkg/abi/linux/ptrace_amd64.go](pkg/abi/linux/ptrace_amd64.go)
- [pkg/abi/linux/ptrace_arm64.go](pkg/abi/linux/ptrace_arm64.go)
- [pkg/abi/linux/signal.go](pkg/abi/linux/signal.go)
- [pkg/sentry/arch/BUILD](pkg/sentry/arch/BUILD)
- [pkg/sentry/arch/arch.go](pkg/sentry/arch/arch.go)
- [pkg/sentry/arch/arch_aarch64.go](pkg/sentry/arch/arch_aarch64.go)
- [pkg/sentry/arch/arch_amd64.go](pkg/sentry/arch/arch_amd64.go)
- [pkg/sentry/arch/arch_arm64.go](pkg/sentry/arch/arch_arm64.go)
- [pkg/sentry/arch/arch_state_x86.go](pkg/sentry/arch/arch_state_x86.go)
- [pkg/sentry/arch/arch_x86.go](pkg/sentry/arch/arch_x86.go)
- [pkg/sentry/arch/arch_x86_impl.go](pkg/sentry/arch/arch_x86_impl.go)
- [pkg/sentry/arch/registers.proto](pkg/sentry/arch/registers.proto)
- [pkg/sentry/arch/signal_amd64.go](pkg/sentry/arch/signal_amd64.go)
- [pkg/sentry/arch/signal_arm64.go](pkg/sentry/arch/signal_arm64.go)
- [pkg/sentry/arch/syscalls_amd64.go](pkg/sentry/arch/syscalls_amd64.go)
- [pkg/sentry/arch/syscalls_arm64.go](pkg/sentry/arch/syscalls_arm64.go)
- [pkg/sentry/fsimpl/testutil/BUILD](pkg/sentry/fsimpl/testutil/BUILD)
- [pkg/sentry/fsimpl/testutil/kernel.go](pkg/sentry/fsimpl/testutil/kernel.go)
- [pkg/sentry/kernel/BUILD](pkg/sentry/kernel/BUILD)
- [pkg/sentry/kernel/kernel.go](pkg/sentry/kernel/kernel.go)
- [pkg/sentry/kernel/task.go](pkg/sentry/kernel/task.go)
- [pkg/sentry/kernel/task_clone.go](pkg/sentry/kernel/task_clone.go)
- [pkg/sentry/kernel/task_exec.go](pkg/sentry/kernel/task_exec.go)
- [pkg/sentry/kernel/task_exit.go](pkg/sentry/kernel/task_exit.go)
- [pkg/sentry/kernel/task_run.go](pkg/sentry/kernel/task_run.go)
- [pkg/sentry/kernel/task_signals.go](pkg/sentry/kernel/task_signals.go)
- [pkg/sentry/kernel/task_start.go](pkg/sentry/kernel/task_start.go)
- [pkg/sentry/kernel/thread_group.go](pkg/sentry/kernel/thread_group.go)
- [pkg/sentry/kernel/threads.go](pkg/sentry/kernel/threads.go)
- [pkg/sentry/platform/systrap/lib_amd64.s](pkg/sentry/platform/systrap/lib_amd64.s)
- [pkg/sentry/platform/systrap/lib_arm64.s](pkg/sentry/platform/systrap/lib_arm64.s)
- [pkg/sentry/platform/systrap/systrap_amd64.go](pkg/sentry/platform/systrap/systrap_amd64.go)
- [pkg/sentry/platform/systrap/systrap_arm64.go](pkg/sentry/platform/systrap/systrap_arm64.go)
- [pkg/sentry/syscalls/linux/BUILD](pkg/sentry/syscalls/linux/BUILD)
- [pkg/sentry/syscalls/linux/linux64.go](pkg/sentry/syscalls/linux/linux64.go)
- [pkg/sentry/syscalls/linux/sys_signal.go](pkg/sentry/syscalls/linux/sys_signal.go)
- [test/runner/BUILD](test/runner/BUILD)
- [test/runner/defs.bzl](test/runner/defs.bzl)
- [test/runner/main.go](test/runner/main.go)
- [test/syscalls/BUILD](test/syscalls/BUILD)
- [test/syscalls/linux/BUILD](test/syscalls/linux/BUILD)
- [test/syscalls/linux/fpsig_mut_amd64.cc](test/syscalls/linux/fpsig_mut_amd64.cc)

</details>



The Sentry is gVisor's Linux kernel emulation layer that runs in userspace within the sandbox process. It intercepts and handles system calls from untrusted applications, emulating Linux kernel behavior including process management, signal handling, thread synchronization, and resource management. The Sentry provides a complete Linux ABI implementation without requiring actual kernel privileges.

For information about the syscall handling infrastructure and specific syscall implementations, see [System Call Interface](#3.2). For details on the virtual filesystem layer, see [Virtual File System](#4). For networking stack implementation, see [Networking Stack](#5).

## Architecture Overview

The Sentry kernel emulation runs as a single Go process that can host multiple containers (in Kubernetes pod scenarios) and multiple tasks (threads/processes) within each container. It sits between the untrusted application code and the platform layer that provides the actual execution mechanism.

```mermaid
graph TB
    subgraph "Sandbox Process - Sentry"
        Kernel["kernel.Kernel<br/>Root kernel object"]
        TaskSet["kernel.TaskSet<br/>All tasks in system"]
        
        subgraph "Container 1"
            TG1["ThreadGroup<br/>Process leader"]
            Task1A["Task<br/>Thread 1"]
            Task1B["Task<br/>Thread 2"]
        end
        
        subgraph "Container 2"
            TG2["ThreadGroup<br/>Process leader"]
            Task2A["Task<br/>Thread 1"]
        end
        
        Platform["platform.Context<br/>Execution backend"]
        MemoryFile["pgalloc.MemoryFile<br/>Application memory"]
    end
    
    Kernel --> TaskSet
    TaskSet --> TG1
    TaskSet --> TG2
    TG1 --> Task1A
    TG1 --> Task1B
    TG2 --> Task2A
    
    Task1A --> Platform
    Task1B --> Platform
    Task2A --> Platform
    
    Task1A --> MemoryFile
    Task1B --> MemoryFile
    Task2A --> MemoryFile
```

**Sources:** [pkg/sentry/kernel/kernel.go:147-404](), [pkg/sentry/kernel/task.go:50-651](), [pkg/sentry/kernel/thread_group.go:31-294]()

## The Kernel Object

The `kernel.Kernel` struct is the root of the kernel emulation system. There is exactly one Kernel instance per sandbox process, and it owns all global kernel state including all tasks, filesystem state, network namespace, and time management. [pkg/sentry/kernel/kernel.go:149-149]()

### Kernel Structure

| Field | Type | Purpose |
|-------|------|---------|
| `Platform` | `platform.Platform` | Executes application code (KVM, ptrace, systrap) |
| `mf` | `*pgalloc.MemoryFile` | Provides application memory allocation |
| `tasks` | `*TaskSet` | Manages all tasks in the system |
| `rootUserNamespace` | `*auth.UserNamespace` | Root user namespace for credentials |
| `rootNetworkNamespace` | `*inet.Namespace` | Root network namespace |
| `rootUTSNamespace` | `*UTSNamespace` | Root UTS namespace |
| `rootIPCNamespace` | `*IPCNamespace` | Root IPC namespace |
| `futexes` | `*futex.Manager` | Futex implementation |

**Sources:** [pkg/sentry/kernel/kernel.go:149-404]()

### Kernel Initialization

The Kernel is initialized through `Kernel.Init()` which sets up all global kernel state. It establishes the base namespaces and the virtual filesystem mounts required for standard Linux operation. [pkg/sentry/kernel/kernel.go:461-461]()

```mermaid
graph TB
    Init["Kernel.Init()"]
    Platform["Platform Setup<br/>KVM/ptrace/systrap"]
    MemFile["MemoryFile Setup<br/>Application memory"]
    TaskSet["TaskSet Creation<br/>newTaskSet()"]
    VFS["VFS Initialization<br/>vfs.Init()"]
    Namespaces["Namespace Setup<br/>UTS, IPC, PID, Network"]
    Mounts["Special Mounts<br/>pipes, sockets, shm, nsfs"]
    
    Init --> Platform
    Init --> MemFile
    Init --> TaskSet
    Init --> VFS
    Init --> Namespaces
    Init --> Mounts
```

**Key initialization steps:**

1.  **Platform and Memory:** Associates the kernel with a platform implementation and memory file for application memory management. [pkg/sentry/kernel/kernel.go:166-171]()
2.  **Task Management:** Creates the root TaskSet and PID namespace. [pkg/sentry/kernel/kernel.go:176-176]()
3.  **VFS Setup:** Initializes the virtual filesystem and creates special mounts (pipefs, sockfs, shmfs, nsfs). [pkg/sentry/kernel/kernel.go:500-512]()
4.  **Namespaces:** Initializes root namespaces for users, networks, IPC, UTS, and PIDs. [pkg/sentry/kernel/kernel.go:177-186]()
5.  **System Resources:** Sets up futex manager, netlink ports, and unique ID generator. [pkg/sentry/kernel/kernel.go:190-198]()

**Sources:** [pkg/sentry/kernel/kernel.go:461-585]()

## Task and Process Model

The Sentry emulates Linux's task model where each thread of execution is represented by a `Task` and related tasks are grouped into a `ThreadGroup` (equivalent to a Linux process). [pkg/sentry/kernel/task.go:50-50](), [pkg/sentry/kernel/thread_group.go:31-31]()

### Task Structure

A `Task` represents a single thread of execution in the untrusted application. Each task is associated with a specific goroutine, known as the task goroutine. [pkg/sentry/kernel/task.go:54-56]()

```mermaid
graph TB
    Task["kernel.Task"]
    
    subgraph "Execution State"
        RunState["runState<br/>taskRunState<br/>Current execution state"]
        Platform["p<br/>platform.Context<br/>Execution context"]
        Goid["goid<br/>Task goroutine ID"]
    end
    
    subgraph "Memory and Image"
        TaskImage["image<br/>TaskImage<br/>Memory, arch, syscalls"]
        MemMgr["MemoryManager<br/>Address space"]
        Arch["Arch<br/>Registers, FPU state"]
    end
    
    subgraph "Thread Group"
        TG["tg<br/>ThreadGroup<br/>Parent process"]
        Parent["parent<br/>Parent task"]
        Children["children<br/>Child tasks"]
    end
    
    subgraph "File System"
        FSContext["fsContext<br/>FSContext<br/>cwd, root"]
        FDTable["fdTable<br/>FDTable<br/>File descriptors"]
        MountNS["mountNamespace<br/>MountNamespace"]
    end
    
    subgraph "Signals"
        SignalMask["signalMask<br/>Blocked signals"]
        PendingSignals["pendingSignals<br/>Pending task signals"]
    end
    
    Task --> RunState
    Task --> Platform
    Task --> TaskImage
    Task --> TG
    Task --> FSContext
    Task --> SignalMask
    TaskImage --> MemMgr
    TaskImage --> Arch
```

**Sources:** [pkg/sentry/kernel/task.go:68-651]()

### ThreadGroup Structure

A `ThreadGroup` represents a Linux process (a group of threads sharing signal handlers, limits, and other process-level state). It is a superset of Linux's `struct signal_struct`. [pkg/sentry/kernel/thread_group.go:31-38]()

```mermaid
graph TB
    ThreadGroup["kernel.ThreadGroup"]
    
    subgraph "Tasks"
        Leader["leader<br/>Thread group leader"]
        Tasks["tasks<br/>taskList<br/>All threads"]
        ActiveTasks["activeTasks<br/>Non-exiting count"]
    end
    
    subgraph "Signal Handling"
        SignalHandlers["signalHandlers<br/>SignalHandlers<br/>Shared handlers"]
        PendingSignals["pendingSignals<br/>Process-wide signals"]
        ExitStatus["exitStatus<br/>linux.WaitStatus"]
    end
    
    subgraph "Process Control"
        PIDNamespace["pidns<br/>PIDNamespace"]
        ProcessGroup["processGroup<br/>ProcessGroup<br/>Job control"]
        Session["session<br/>Session"]
    end
    
    subgraph "Resource Management"
        Limits["limits<br/>LimitSet<br/>RLIMIT_*"]
        CPUStats["childCPUStats<br/>Child CPU usage"]
        MaxRSS["maxRSS<br/>Max memory usage"]
    end
    
    subgraph "Timers"
        ITimers["ITIMER_* timers"]
        POSIXTimers["timers<br/>POSIX timers"]
    end
    
    ThreadGroup --> Leader
    ThreadGroup --> Tasks
    ThreadGroup --> SignalHandlers
    ThreadGroup --> PIDNamespace
    ThreadGroup --> Limits
    ThreadGroup --> ITimers
```

**Sources:** [pkg/sentry/kernel/thread_group.go:38-294]()

### Task-ThreadGroup Relationship

```mermaid
graph TB
    subgraph "Process (ThreadGroup)"
        TG["ThreadGroup<br/>PID 100"]
        SH["SignalHandlers<br/>Shared signal actions"]
        
        subgraph "Threads"
            T1["Task<br/>TID 100 (leader)"]
            T2["Task<br/>TID 101"]
            T3["Task<br/>TID 102"]
        end
    end
    
    subgraph "Child Process"
        TG2["ThreadGroup<br/>PID 200"]
        T4["Task<br/>TID 200 (leader)"]
    end
    
    TG --> SH
    T1 --> TG
    T2 --> TG
    T3 --> TG
    T1 --> SH
    T2 --> SH
    T3 --> SH
    
    T1 -.parent.-> T4
    TG2 --> T4
```

**Key relationships:**
- All tasks in a ThreadGroup share the same `SignalHandlers` object. [pkg/sentry/kernel/thread_group.go:41-43]()
- The thread group leader's task has a TID equal to the process PID.
- Tasks have parent-child relationships across ThreadGroups. [pkg/sentry/kernel/task.go:153-155]()
- Each task has its own execution state but shares process-level resources like limits and pending signals. [pkg/sentry/kernel/thread_group.go:70-74]()

**Sources:** [pkg/sentry/kernel/task.go:68-286](), [pkg/sentry/kernel/thread_group.go:38-68]()

## Task Execution Model

Each task executes in its own goroutine, cycling through a state machine of execution states. The task goroutine runs `Task.run()` which manages the task's lifetime. [pkg/sentry/kernel/task_run.go:58-58]()

### Task State Machine

```mermaid
graph TB
    Start([Task.Start])
    RunApp["runApp<br/>Execute user code"]
    RunSyscall["runSyscall*<br/>Handle syscall"]
    RunInterrupt["runInterrupt<br/>Handle signals/stops"]
    RunExit["runExit<br/>Begin exit"]
    RunExitMain["runExitMain<br/>Release resources"]
    RunExitNotify["runExitNotify<br/>Notify parent"]
    End([Goroutine exits])
    
    Start --> RunApp
    RunApp --> RunApp
    RunApp --> RunSyscall
    RunApp --> RunInterrupt
    RunApp --> RunExit
    
    RunSyscall --> RunApp
    RunSyscall --> RunInterrupt
    RunSyscall --> RunExit
    
    RunInterrupt --> RunApp
    RunInterrupt --> RunExit
    
    RunExit --> RunExitMain
    RunExitMain --> RunExitNotify
    RunExitNotify --> End
```

**Sources:** [pkg/sentry/kernel/task_run.go:32-51](), [pkg/sentry/kernel/task_run.go:54-113]()

### Task Goroutine Lifecycle

The task goroutine executes `Task.run()` which handles transitions between application execution, system call handling, and signal delivery. [pkg/sentry/kernel/task_run.go:77-112]()

1.  **Initialization:** Sets the goroutine ID and initializes timers. [pkg/sentry/kernel/task_run.go:59-69]()
2.  **Execution Loop:** Repeatedly checks for stops via `doStop()` and executes the current `runState`. [pkg/sentry/kernel/task_run.go:88-89]()
3.  **State Transitions:** Each `taskRunState.execute()` returns the next state to be processed. [pkg/sentry/kernel/task_run.go:42-51]()
4.  **Termination:** When a state returns `nil`, the goroutine cleans up and exits. [pkg/sentry/kernel/task_run.go:90-111]()

**Sources:** [pkg/sentry/kernel/task_run.go:54-132]()

## Task Creation

New tasks are created through the `clone(2)` syscall, which is implemented by `Task.Clone`. This handles complex flag combinations for sharing resources or creating new namespaces. [pkg/sentry/kernel/task_clone.go:58-58]()

### Clone Operation Flow

```mermaid
graph TB
    Clone["Task.Clone()"]
    Validate["Validate flags<br/>Check compatibility"]
    
    subgraph "Create Namespaces"
        CreateUser["Create user NS<br/>CLONE_NEWUSER"]
        CreateUTS["Create UTS NS<br/>CLONE_NEWUTS"]
        CreateIPC["Create IPC NS<br/>CLONE_NEWIPC"]
        CreateNet["Create net NS<br/>CLONE_NEWNET"]
        CreatePID["Create PID NS<br/>CLONE_NEWPID"]
        CreateMount["Create mount NS<br/>CLONE_NEWNS"]
    end
    
    subgraph "Share or Fork Resources"
        ForkImage["Fork TaskImage<br/>Memory/registers"]
        ShareFS["Share/fork FSContext"]
        ShareFD["Share/fork FDTable"]
        ShareSig["Share/fork SignalHandlers"]
    end
    
    NewTask["TaskSet.NewTask()<br/>Create new task struct"]
    Start["Task.Start()<br/>Start goroutine"]
    
    Clone --> Validate
    Validate --> CreateUser
    CreateUser --> CreateUTS
    CreateUser --> CreateIPC
    CreateUser --> CreateNet
    CreateUser --> CreatePID
    CreateUser --> CreateMount
    
    CreateMount --> ForkImage
    ForkImage --> ShareFS
    ShareFS --> ShareFD
    ShareFD --> ShareSig
    ShareSig --> NewTask
    NewTask --> Start
```

**Sources:** [pkg/sentry/kernel/task_clone.go:58-372]()

### Resource Sharing

Clone flags determine what resources are shared vs. copied. For details, see [Process Creation and Execution](#3.3).

| Flag | Resource | Shared | Copied |
|------|----------|--------|--------|
| `CLONE_VM` | Memory manager | ✓ | |
| `CLONE_FILES` | FD table | ✓ | |
| `CLONE_FS` | FS context | ✓ | |
| `CLONE_SIGHAND` | Signal handlers | ✓ | |
| `CLONE_THREAD` | Thread group | ✓ (same TG) | (new TG) |

**Sources:** [pkg/sentry/kernel/task_clone.go:35-85]()

## Task Exit

Task exit is a multi-step process that transitions through various `TaskExitState` values to ensure resources are released and parents are notified. [pkg/sentry/kernel/task_exit.go:17-26]()

### Exit State Transitions

```mermaid
graph LR
    None["TaskExitNone<br/>Running normally"]
    Initiated["TaskExitInitiated<br/>Exit begun (PF_EXITING)"]
    Zombie["TaskExitZombie<br/>Resources released"]
    Dead["TaskExitDead<br/>TIDs released/Reaped"]
    
    None -->|PrepareExit| Initiated
    Initiated -->|runExitMain| Zombie
    Zombie -->|Parent wait| Dead
```

**Exit states:**

1.  **TaskExitNone:** Task is running normally. [pkg/sentry/kernel/task_exit.go:49-50]()
2.  **TaskExitInitiated:** Task goroutine has entered the exit path; no longer participates in group stops. [pkg/sentry/kernel/task_exit.go:52-56]()
3.  **TaskExitZombie:** Task has released its resources; sibling threads can complete execve. [pkg/sentry/kernel/task_exit.go:58-60]()
4.  **TaskExitDead:** Task's thread IDs have been released; the task is reaped. [pkg/sentry/kernel/task_exit.go:62-66]()

**Sources:** [pkg/sentry/kernel/task_exit.go:43-83]()

## Child Pages

For more detailed information on specific subsystems of the Sentry kernel emulation, please refer to the following child pages:

*   **[Task and Thread Group Management](#3.1)**: Detailed documentation on the task execution model, thread groups, signals, ptrace, and IPC.
*   **[System Call Interface](#3.2)**: Infrastructure for syscall interception, dispatching, and the implementation of the syscall table.
*   **[Process Creation and Execution](#3.3)**: Internals of `clone`, `execve`, and the ELF loader subsystem.
*   **[Process Exit and Cleanup](#3.4)**: The task exit state machine, zombie handling, and memory management cleanup.

---

# Page: Task and Thread Group Management

# Task and Thread Group Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/abi/linux/BUILD](pkg/abi/linux/BUILD)
- [pkg/abi/linux/msgqueue.go](pkg/abi/linux/msgqueue.go)
- [pkg/abi/linux/ptrace_amd64.go](pkg/abi/linux/ptrace_amd64.go)
- [pkg/abi/linux/ptrace_arm64.go](pkg/abi/linux/ptrace_arm64.go)
- [pkg/abi/linux/sem.go](pkg/abi/linux/sem.go)
- [pkg/abi/linux/sem_amd64.go](pkg/abi/linux/sem_amd64.go)
- [pkg/abi/linux/sem_arm64.go](pkg/abi/linux/sem_arm64.go)
- [pkg/abi/linux/shm.go](pkg/abi/linux/shm.go)
- [pkg/abi/linux/signal.go](pkg/abi/linux/signal.go)
- [pkg/sentry/arch/BUILD](pkg/sentry/arch/BUILD)
- [pkg/sentry/arch/arch.go](pkg/sentry/arch/arch.go)
- [pkg/sentry/arch/arch_aarch64.go](pkg/sentry/arch/arch_aarch64.go)
- [pkg/sentry/arch/arch_amd64.go](pkg/sentry/arch/arch_amd64.go)
- [pkg/sentry/arch/arch_arm64.go](pkg/sentry/arch/arch_arm64.go)
- [pkg/sentry/arch/arch_state_x86.go](pkg/sentry/arch/arch_state_x86.go)
- [pkg/sentry/arch/arch_x86.go](pkg/sentry/arch/arch_x86.go)
- [pkg/sentry/arch/arch_x86_impl.go](pkg/sentry/arch/arch_x86_impl.go)
- [pkg/sentry/arch/registers.proto](pkg/sentry/arch/registers.proto)
- [pkg/sentry/arch/signal_amd64.go](pkg/sentry/arch/signal_amd64.go)
- [pkg/sentry/arch/signal_arm64.go](pkg/sentry/arch/signal_arm64.go)
- [pkg/sentry/arch/syscalls_amd64.go](pkg/sentry/arch/syscalls_amd64.go)
- [pkg/sentry/arch/syscalls_arm64.go](pkg/sentry/arch/syscalls_arm64.go)
- [pkg/sentry/fsimpl/eventfd/BUILD](pkg/sentry/fsimpl/eventfd/BUILD)
- [pkg/sentry/fsimpl/eventfd/eventfd.go](pkg/sentry/fsimpl/eventfd/eventfd.go)
- [pkg/sentry/fsimpl/eventfd/eventfd_test.go](pkg/sentry/fsimpl/eventfd/eventfd_test.go)
- [pkg/sentry/fsimpl/eventfd/save_restore.go](pkg/sentry/fsimpl/eventfd/save_restore.go)
- [pkg/sentry/fsimpl/testutil/BUILD](pkg/sentry/fsimpl/testutil/BUILD)
- [pkg/sentry/fsimpl/testutil/kernel.go](pkg/sentry/fsimpl/testutil/kernel.go)
- [pkg/sentry/fsimpl/timerfd/BUILD](pkg/sentry/fsimpl/timerfd/BUILD)
- [pkg/sentry/fsimpl/timerfd/timerfd.go](pkg/sentry/fsimpl/timerfd/timerfd.go)
- [pkg/sentry/kernel/BUILD](pkg/sentry/kernel/BUILD)
- [pkg/sentry/kernel/aio.go](pkg/sentry/kernel/aio.go)
- [pkg/sentry/kernel/context.go](pkg/sentry/kernel/context.go)
- [pkg/sentry/kernel/ipc/BUILD](pkg/sentry/kernel/ipc/BUILD)
- [pkg/sentry/kernel/ipc/object.go](pkg/sentry/kernel/ipc/object.go)
- [pkg/sentry/kernel/ipc/registry.go](pkg/sentry/kernel/ipc/registry.go)
- [pkg/sentry/kernel/kernel.go](pkg/sentry/kernel/kernel.go)
- [pkg/sentry/kernel/msgqueue/BUILD](pkg/sentry/kernel/msgqueue/BUILD)
- [pkg/sentry/kernel/msgqueue/msgqueue.go](pkg/sentry/kernel/msgqueue/msgqueue.go)
- [pkg/sentry/kernel/posixtimer.go](pkg/sentry/kernel/posixtimer.go)
- [pkg/sentry/kernel/ptrace.go](pkg/sentry/kernel/ptrace.go)
- [pkg/sentry/kernel/semaphore/BUILD](pkg/sentry/kernel/semaphore/BUILD)
- [pkg/sentry/kernel/semaphore/semaphore.go](pkg/sentry/kernel/semaphore/semaphore.go)
- [pkg/sentry/kernel/semaphore/semaphore_test.go](pkg/sentry/kernel/semaphore/semaphore_test.go)
- [pkg/sentry/kernel/shm/BUILD](pkg/sentry/kernel/shm/BUILD)
- [pkg/sentry/kernel/shm/shm.go](pkg/sentry/kernel/shm/shm.go)
- [pkg/sentry/kernel/task.go](pkg/sentry/kernel/task.go)
- [pkg/sentry/kernel/task_acct.go](pkg/sentry/kernel/task_acct.go)
- [pkg/sentry/kernel/task_clone.go](pkg/sentry/kernel/task_clone.go)
- [pkg/sentry/kernel/task_exec.go](pkg/sentry/kernel/task_exec.go)
- [pkg/sentry/kernel/task_exit.go](pkg/sentry/kernel/task_exit.go)
- [pkg/sentry/kernel/task_run.go](pkg/sentry/kernel/task_run.go)
- [pkg/sentry/kernel/task_sched.go](pkg/sentry/kernel/task_sched.go)
- [pkg/sentry/kernel/task_signals.go](pkg/sentry/kernel/task_signals.go)
- [pkg/sentry/kernel/task_start.go](pkg/sentry/kernel/task_start.go)
- [pkg/sentry/kernel/thread_group.go](pkg/sentry/kernel/thread_group.go)
- [pkg/sentry/kernel/threads.go](pkg/sentry/kernel/threads.go)
- [pkg/sentry/kernel/timekeeper.go](pkg/sentry/kernel/timekeeper.go)
- [pkg/sentry/kernel/timekeeper_state.go](pkg/sentry/kernel/timekeeper_state.go)
- [pkg/sentry/kernel/timekeeper_test.go](pkg/sentry/kernel/timekeeper_test.go)
- [pkg/sentry/ktime/BUILD](pkg/sentry/ktime/BUILD)
- [pkg/sentry/ktime/ktime.go](pkg/sentry/ktime/ktime.go)
- [pkg/sentry/mm/aio_context.go](pkg/sentry/mm/aio_context.go)
- [pkg/sentry/mm/mm_test.go](pkg/sentry/mm/mm_test.go)
- [pkg/sentry/mm/special_mappable.go](pkg/sentry/mm/special_mappable.go)
- [pkg/sentry/platform/systrap/lib_amd64.s](pkg/sentry/platform/systrap/lib_amd64.s)
- [pkg/sentry/platform/systrap/lib_arm64.s](pkg/sentry/platform/systrap/lib_arm64.s)
- [pkg/sentry/platform/systrap/systrap_amd64.go](pkg/sentry/platform/systrap/systrap_amd64.go)
- [pkg/sentry/platform/systrap/systrap_arm64.go](pkg/sentry/platform/systrap/systrap_arm64.go)
- [pkg/sentry/syscalls/linux/BUILD](pkg/sentry/syscalls/linux/BUILD)
- [pkg/sentry/syscalls/linux/linux64.go](pkg/sentry/syscalls/linux/linux64.go)
- [pkg/sentry/syscalls/linux/sys_msgqueue.go](pkg/sentry/syscalls/linux/sys_msgqueue.go)
- [pkg/sentry/syscalls/linux/sys_sem.go](pkg/sentry/syscalls/linux/sys_sem.go)
- [pkg/sentry/syscalls/linux/sys_shm.go](pkg/sentry/syscalls/linux/sys_shm.go)
- [pkg/sentry/syscalls/linux/sys_signal.go](pkg/sentry/syscalls/linux/sys_signal.go)
- [pkg/sentry/watchdog/BUILD](pkg/sentry/watchdog/BUILD)
- [pkg/sentry/watchdog/watchdog.go](pkg/sentry/watchdog/watchdog.go)
- [pkg/sentry/watchdog/watchdog_test.go](pkg/sentry/watchdog/watchdog_test.go)
- [test/runner/BUILD](test/runner/BUILD)
- [test/runner/defs.bzl](test/runner/defs.bzl)
- [test/runner/main.go](test/runner/main.go)
- [test/syscalls/BUILD](test/syscalls/BUILD)
- [test/syscalls/linux/BUILD](test/syscalls/linux/BUILD)
- [test/syscalls/linux/fpsig_mut_amd64.cc](test/syscalls/linux/fpsig_mut_amd64.cc)
- [test/syscalls/linux/mkdir.cc](test/syscalls/linux/mkdir.cc)
- [test/syscalls/linux/msgqueue.cc](test/syscalls/linux/msgqueue.cc)
- [test/syscalls/linux/open.cc](test/syscalls/linux/open.cc)
- [test/syscalls/linux/open_create.cc](test/syscalls/linux/open_create.cc)
- [test/syscalls/linux/ptrace.cc](test/syscalls/linux/ptrace.cc)
- [test/syscalls/linux/semaphore.cc](test/syscalls/linux/semaphore.cc)
- [test/syscalls/linux/socket_bind_to_device_distribution.cc](test/syscalls/linux/socket_bind_to_device_distribution.cc)
- [test/util/BUILD](test/util/BUILD)
- [test/util/temp_umask.h](test/util/temp_umask.h)
- [test/util/test_util.cc](test/util/test_util.cc)
- [test/util/test_util.h](test/util/test_util.h)

</details>



This page explains how gVisor handles task (thread) and thread group (process) management in the sentry's kernel implementation. It covers task creation, lifecycle, state management, and thread group operations.

## Architecture Overview

In gVisor, a `Task` represents a thread of execution in the sandboxed application, while a `ThreadGroup` represents a group of tasks that share resources (analogous to a Linux process). The `TaskSet` manages all tasks in the system and enforces PID namespace isolation.

**Core Task Management Components**

```mermaid
graph TB
    subgraph Kernel["kernel.Kernel"]
        TaskSet["TaskSet<br/>tasks: TaskSet<br/>liveTasks: int"]
    end
    
    subgraph TaskSet_Detail["TaskSet Structure"]
        Root["Root: *PIDNamespace<br/>Root PID namespace"]
        LiveTasks["liveTasks: int<br/>Active task count"]
        TaskSetMu["mu: taskSetMutex<br/>Protects task operations"]
    end
    
    subgraph PIDNSHierarchy["PID Namespace Hierarchy"]
        RootNS["PIDNamespace<br/>owner: *TaskSet<br/>parent: nil"]
        ChildNS1["Child PIDNamespace<br/>parent: *PIDNamespace"]
        ChildNS2["Child PIDNamespace<br/>parent: *PIDNamespace"]
    end
    
    subgraph ThreadGroups["Thread Groups"]
        TG1["ThreadGroup<br/>leader: *Task<br/>signalHandlers: *SignalHandlers<br/>tasks: taskList<br/>exiting: bool<br/>exitStatus: WaitStatus"]
        TG2["ThreadGroup<br/>leader: *Task<br/>activeTasks: int"]
    end
    
    subgraph Tasks["Task Instances"]
        Task1["Task<br/>tg: *ThreadGroup<br/>image: TaskImage<br/>fdTable: *FDTable<br/>runState: taskRunState<br/>goid: atomicbitops.Int64"]
        Task2["Task<br/>parent: *Task<br/>children: map[*Task]struct"]
        Task3["Task<br/>exitState: TaskExitState<br/>stopCount: atomicbitops.Int32"]
    end
    
    Kernel --> TaskSet
    TaskSet --> TaskSet_Detail
    TaskSet --> RootNS
    RootNS --> ChildNS1
    RootNS --> ChildNS2
    RootNS --> TG1
    RootNS --> TG2
    TG1 --> Task1
    TG1 --> Task2
    TG2 --> Task3
```
Sources: [pkg/sentry/kernel/kernel.go:149-196](), [pkg/sentry/kernel/task.go:68-182](), [pkg/sentry/kernel/thread_group.go:38-200]()

**Task and ThreadGroup Relationships**

```mermaid
classDiagram
    class Task {
        tg *ThreadGroup
        parent *Task
        children map[*Task]struct
        image TaskImage
        fdTable *FDTable
        fsContext *FSContext
        runState taskRunState
        goid atomicbitops.Int64
        exitState TaskExitState
        stopCount atomicbitops.Int32
        pendingSignals pendingSignals
        +Clone(args *CloneArgs) ThreadID
        +PrepareExit(ws WaitStatus)
        +Start(tid ThreadID)
    }
    
    class ThreadGroup {
        leader *Task
        tasks taskList
        signalHandlers *SignalHandlers
        pendingSignals pendingSignals
        exiting bool
        exitStatus WaitStatus
        activeTasks int
        liveGoroutines sync.WaitGroup
        limits *limits.LimitSet
        processGroup *ProcessGroup
        +NewThreadGroup() *ThreadGroup
        +SignalLock() *SignalHandlers
    }
    
    class TaskSet {
        Root *PIDNamespace
        liveTasks int
        mu taskSetMutex
        +NewTask(cfg *TaskConfig) *Task
        +assignTIDsLocked(t *Task) error
    }
    
    class PIDNamespace {
        owner *TaskSet
        parent *PIDNamespace
        userns *auth.UserNamespace
        tasks map[ThreadID]*Task
        tids map[*Task]ThreadID
        tgids map[*ThreadGroup]ThreadID
        +NewChild() *PIDNamespace
        +IDOfTask(t *Task) ThreadID
    }
    
    Task --> ThreadGroup : tg
    Task --> Task : parent
    ThreadGroup --> Task : leader
    ThreadGroup --> TaskSet : owned by
    TaskSet --> PIDNamespace : Root
    PIDNamespace --> TaskSet : owner
    PIDNamespace --> PIDNamespace : parent
```
Sources: [pkg/sentry/kernel/task.go:68-182](), [pkg/sentry/kernel/thread_group.go:38-200](), [pkg/sentry/kernel/kernel.go:149-196]()

## Tasks and Thread Groups

### Task Structure

A `Task` represents a thread in the sandboxed application. The `Task` struct is the central data structure for thread execution and management.

**Key Task Fields and Their Roles**

| Field | Type | Purpose |
|-------|------|---------|
| `tg` | `*ThreadGroup` | Thread group this task belongs to [pkg/sentry/kernel/task.go:69]() |
| `parent` | `*Task` | Parent task (for wait operations) [pkg/sentry/kernel/task.go:154]() |
| `image` | `TaskImage` | Memory manager, arch context, syscall table [pkg/sentry/kernel/task.go:210]() |
| `fdTable` | `*FDTable` | File descriptor table (may be shared) [pkg/sentry/kernel/task.go:211]() |
| `runState` | `taskRunState` | Current execution state [pkg/sentry/kernel/task.go:80]() |
| `goid` | `atomicbitops.Int64` | Task goroutine ID [pkg/sentry/kernel/task.go:75]() |
| `interruptChan` | `chan struct{}` | Notified when task is interrupted [pkg/sentry/kernel/task.go:107]() |
| `pendingSignals` | `pendingSignals` | Task-specific pending signals [pkg/sentry/kernel/task.go:148]() |
| `signalMask` | `atomicbitops.Uint64` | Blocked signals [pkg/sentry/kernel/task.go:157]() |

**Task Goroutine Model**
Each task is backed by a Go goroutine that executes on its behalf. The task goroutine runs the `Task.run()` method [pkg/sentry/kernel/task_run.go:58-113](), which:

1. Records the Go routine ID using `goid.Get()` [pkg/sentry/kernel/task_run.go:59]().
2. Continuously executes state transitions via `t.runState.execute(t)` [pkg/sentry/kernel/task_run.go:89]().
3. Checks for stops using `t.doStop()` [pkg/sentry/kernel/task_run.go:88]().
4. Cleans up and decrements live task counters on exit [pkg/sentry/kernel/task_run.go:91-104]().

Sources: [pkg/sentry/kernel/task.go:68-182](), [pkg/sentry/kernel/task_run.go:58-113]()

### Thread Group Structure

A `ThreadGroup` represents a group of tasks that share resources, equivalent to a process in Linux. It's analogous to Linux's `struct signal_struct`.

**Key ThreadGroup Fields**

| Field | Type | Purpose |
|-------|------|---------|
| `signalHandlers` | `*SignalHandlers` | Shared signal handlers and mutex [pkg/sentry/kernel/thread_group.go:68]() |
| `pendingSignals` | `pendingSignals` | Group-wide pending signals [pkg/sentry/kernel/thread_group.go:74]() |
| `exiting` | `bool` | True if group is exiting [pkg/sentry/kernel/thread_group.go:149]() |
| `exitStatus` | `linux.WaitStatus` | Group exit status [pkg/sentry/kernel/thread_group.go:155]() |
| `liveGoroutines` | `sync.WaitGroup` | Tracks running task goroutines [pkg/sentry/kernel/thread_group.go:168]() |
| `timers` | `map[linux.TimerID]*IntervalTimer` | POSIX interval timers [pkg/sentry/kernel/thread_group.go:190]() |

**Signal Handlers and Locking**
The `signalHandlers.mu` (the signal mutex) protects signal-related state for all tasks in the group [pkg/sentry/kernel/thread_group.go:45-49](). The kernel lock order is strictly defined:
`Kernel.extMu` -> `TTY.mu` -> `timekeeperTcpipTimer.mu` -> `ThreadGroup.timerMu` -> `TaskSet.mu` -> `SignalHandlers.mu` -> `Task.mu` -> `FSContext.mu` [pkg/sentry/kernel/kernel.go:19-28]().

Sources: [pkg/sentry/kernel/thread_group.go:38-200](), [pkg/sentry/kernel/kernel.go:19-34]()

## Task Lifecycle

### Task Creation

Tasks are created through `TaskSet.NewTask` [pkg/sentry/kernel/task_start.go:119-143]().

**Task Creation Entry Points**

```mermaid
graph TB
    subgraph EntryPoints["Creation Entry Points"]
        Clone["Task.Clone()<br/>(task_clone.go:64)"]
        NewTask["TaskSet.NewTask(cfg)<br/>(task_start.go:135)"]
    end
    
    subgraph CoreLogic["Core Creation Logic"]
        newTaskHelper["TaskSet.newTask()<br/>(task_start.go:161)"]
    end
    
    Clone --> NewTask
    NewTask --> newTaskHelper
```
Sources: [pkg/sentry/kernel/task_clone.go:64](), [pkg/sentry/kernel/task_start.go:135](), [pkg/sentry/kernel/task_start.go:161]()

**Task Creation Steps**
1. **Resource Limits**: Check `RLIMIT_NPROC` via `incRLimitNProc` [pkg/sentry/kernel/task_start.go:149]().
2. **Initialization**: Initialize `Task` struct with `TaskConfig` [pkg/sentry/kernel/task_start.go:200-232]().
3. **Cgroup Charging**: Charge the PIDs controller if applicable [pkg/sentry/kernel/task_start.go:253]().
4. **TID Assignment**: `assignTIDsLocked` allocates thread IDs in the PID namespace hierarchy [pkg/sentry/kernel/task_start.go:331-397]().

Sources: [pkg/sentry/kernel/task_start.go:135-460](), [pkg/sentry/kernel/kernel.go:103-112]()

### Task Execution and Scheduling

The task execution model uses reified states implementing the `taskRunState` interface [pkg/sentry/kernel/task_run.go:42-51]().

**runApp State**
The `runApp` state executes untrusted application code [pkg/sentry/kernel/task_run.go:138-140](). Before entering user space, it:
1. Checks for interrupts [pkg/sentry/kernel/task_run.go:141]().
2. Executes `taskWork` queue [pkg/sentry/kernel/task_run.go:149-161]().
3. Restores saved signal masks [pkg/sentry/kernel/task_run.go:187-193]().
4. Handles restartable sequences (rseq) [pkg/sentry/kernel/task_run.go:196-213]().

**Task Goroutine States**
Task scheduling state is tracked via `gostate` [pkg/sentry/kernel/task.go:118]().
- `TaskGoroutineRunningSys`: Executing kernel code.
- `TaskGoroutineRunningApp`: Executing application code.
- `TaskGoroutineStopped`: Blocked by ptrace or group stop.

Sources: [pkg/sentry/kernel/task_run.go:42-220](), [pkg/sentry/kernel/task.go:115-140]()

### Signals and Interrupts

Signals are managed via `pendingSignals` at both the `Task` and `ThreadGroup` levels [pkg/sentry/kernel/task.go:148](), [pkg/sentry/kernel/thread_group.go:74]().

- **Delivery**: `deliverSignal` handles signal actions (Term, Core, Stop, Ignore, Handler) [pkg/sentry/kernel/task_signals.go:153-181]().
- **Unblockable**: `SIGKILL` and `SIGSTOP` cannot be blocked [pkg/sentry/kernel/task_signals.go:120]().
- **Default Actions**: Defined in `defaultActions` map [pkg/sentry/kernel/task_signals.go:50-85]().

Sources: [pkg/sentry/kernel/task_signals.go:33-181](), [pkg/sentry/kernel/task.go:148-157]()

### Ptrace Implementation

gVisor emulates Linux `ptrace` for debugging and syscall interception [pkg/sentry/kernel/ptrace.go]().

- **Access Checks**: `CanTrace` enforces ptrace access mode checks (standard and YAMA) [pkg/sentry/kernel/ptrace.go:109-134]().
- **Syscall Modes**: Controls behavior at syscall entry/exit (None, Intercept, Emu) [pkg/sentry/kernel/ptrace.go:73-91]().
- **Options**: Supports `PTRACE_SETOPTIONS` flags like `TraceClone`, `TraceExec`, `ExitKill` [pkg/sentry/kernel/ptrace.go:32-69]().

Sources: [pkg/sentry/kernel/ptrace.go:32-153]()

### IPC and Futexes

- **Semaphores**: System V semaphores are implemented in the `semaphore` package. A `Registry` manages sets of semaphores [pkg/sentry/kernel/semaphore/semaphore.go:48-58]().
- **Shared Memory**: System V shared memory is implemented in the `shm` package. A `Manager` handles shared memory segments [pkg/sentry/kernel/shm/shm.go:40-50]().
- **Message Queues**: System V message queues are implemented in the `msgqueue` package. A `Manager` handles message queue identifiers [pkg/sentry/kernel/msgqueue/msgqueue.go:40-50]().
- **Futexes**: Each task has a `futexWaiter` [pkg/sentry/kernel/task.go:297](). The `futex.Manager` ensures coherence across tasks [pkg/sentry/kernel/kernel.go:192]().

Sources: [pkg/sentry/kernel/semaphore/semaphore.go:48-161](), [pkg/sentry/kernel/shm/shm.go:40-50](), [pkg/sentry/kernel/msgqueue/msgqueue.go:40-50](), [pkg/sentry/kernel/kernel.go:189-192]()

### Task Exit

Task exit follows a state machine: `TaskExitNone` -> `TaskExitInitiated` -> `TaskExitZombie` -> `TaskExitDead` [pkg/sentry/kernel/task_exit.go:48-67]().

1. **Initiation**: `PrepareExit` or `PrepareGroupExit` sets the exit status [pkg/sentry/kernel/task_exit.go:131-158]().
2. **Cleanup**: Resources like `FDTable` and `FSContext` are released [pkg/sentry/kernel/task_exit.go:240-344]().
3. **Notification**: `runExitNotify` notifies the parent or tracer [pkg/sentry/kernel/task_exit.go:547-636]().
4. **Reaping**: Transition to `TaskExitDead` releases thread IDs [pkg/sentry/kernel/task_exit.go:62-66]().

Sources: [pkg/sentry/kernel/task_exit.go:43-636]()

---

# Page: System Call Interface

# System Call Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/abi/flag.go](pkg/abi/flag.go)
- [pkg/abi/linux/BUILD](pkg/abi/linux/BUILD)
- [pkg/abi/linux/fcntl.go](pkg/abi/linux/fcntl.go)
- [pkg/abi/linux/ptrace.go](pkg/abi/linux/ptrace.go)
- [pkg/abi/sentry/BUILD](pkg/abi/sentry/BUILD)
- [pkg/abi/sentry/sentry.go](pkg/abi/sentry/sentry.go)
- [pkg/abi/sentry/syscall.go](pkg/abi/sentry/syscall.go)
- [pkg/buffer/chunk.go](pkg/buffer/chunk.go)
- [pkg/metric/BUILD](pkg/metric/BUILD)
- [pkg/metric/metric.go](pkg/metric/metric.go)
- [pkg/metric/metric.proto](pkg/metric/metric.proto)
- [pkg/metric/metric_custom.go](pkg/metric/metric_custom.go)
- [pkg/metric/metric_test.go](pkg/metric/metric_test.go)
- [pkg/metric/metric_unsafe.go](pkg/metric/metric_unsafe.go)
- [pkg/metric/profiling_metric.go](pkg/metric/profiling_metric.go)
- [pkg/metric/utils_test.go](pkg/metric/utils_test.go)
- [pkg/safemem/BUILD](pkg/safemem/BUILD)
- [pkg/safemem/block_unsafe.go](pkg/safemem/block_unsafe.go)
- [pkg/sentry/arch/stack_unsafe.go](pkg/sentry/arch/stack_unsafe.go)
- [pkg/sentry/control/metrics.go](pkg/sentry/control/metrics.go)
- [pkg/sentry/fsimpl/testutil/BUILD](pkg/sentry/fsimpl/testutil/BUILD)
- [pkg/sentry/fsimpl/testutil/kernel.go](pkg/sentry/fsimpl/testutil/kernel.go)
- [pkg/sentry/kernel/BUILD](pkg/sentry/kernel/BUILD)
- [pkg/sentry/kernel/fasync/BUILD](pkg/sentry/kernel/fasync/BUILD)
- [pkg/sentry/kernel/fasync/fasync.go](pkg/sentry/kernel/fasync/fasync.go)
- [pkg/sentry/kernel/fd_table.go](pkg/sentry/kernel/fd_table.go)
- [pkg/sentry/kernel/fd_table_test.go](pkg/sentry/kernel/fd_table_test.go)
- [pkg/sentry/kernel/fd_table_unsafe.go](pkg/sentry/kernel/fd_table_unsafe.go)
- [pkg/sentry/kernel/kernel.go](pkg/sentry/kernel/kernel.go)
- [pkg/sentry/kernel/seccomp.go](pkg/sentry/kernel/seccomp.go)
- [pkg/sentry/kernel/syscalls.go](pkg/sentry/kernel/syscalls.go)
- [pkg/sentry/kernel/table_test.go](pkg/sentry/kernel/table_test.go)
- [pkg/sentry/kernel/task.go](pkg/sentry/kernel/task.go)
- [pkg/sentry/kernel/task_clone.go](pkg/sentry/kernel/task_clone.go)
- [pkg/sentry/kernel/task_exec.go](pkg/sentry/kernel/task_exec.go)
- [pkg/sentry/kernel/task_exit.go](pkg/sentry/kernel/task_exit.go)
- [pkg/sentry/kernel/task_start.go](pkg/sentry/kernel/task_start.go)
- [pkg/sentry/kernel/task_syscall.go](pkg/sentry/kernel/task_syscall.go)
- [pkg/sentry/kernel/thread_group.go](pkg/sentry/kernel/thread_group.go)
- [pkg/sentry/kernel/threads.go](pkg/sentry/kernel/threads.go)
- [pkg/sentry/seccheck/syscall.go](pkg/sentry/seccheck/syscall.go)
- [pkg/sentry/socket/hostinet/socket_unsafe.go](pkg/sentry/socket/hostinet/socket_unsafe.go)
- [pkg/sentry/socket/hostinet/sockopt.go](pkg/sentry/socket/hostinet/sockopt.go)
- [pkg/sentry/strace/BUILD](pkg/sentry/strace/BUILD)
- [pkg/sentry/strace/clone.go](pkg/sentry/strace/clone.go)
- [pkg/sentry/strace/futex.go](pkg/sentry/strace/futex.go)
- [pkg/sentry/strace/linux64_amd64.go](pkg/sentry/strace/linux64_amd64.go)
- [pkg/sentry/strace/linux64_arm64.go](pkg/sentry/strace/linux64_arm64.go)
- [pkg/sentry/strace/mmap.go](pkg/sentry/strace/mmap.go)
- [pkg/sentry/strace/open.go](pkg/sentry/strace/open.go)
- [pkg/sentry/strace/ptrace.go](pkg/sentry/strace/ptrace.go)
- [pkg/sentry/strace/signal.go](pkg/sentry/strace/signal.go)
- [pkg/sentry/strace/socket.go](pkg/sentry/strace/socket.go)
- [pkg/sentry/strace/strace.go](pkg/sentry/strace/strace.go)
- [pkg/sentry/strace/syscalls.go](pkg/sentry/strace/syscalls.go)
- [pkg/sentry/syscalls/linux/BUILD](pkg/sentry/syscalls/linux/BUILD)
- [pkg/sentry/syscalls/linux/error.go](pkg/sentry/syscalls/linux/error.go)
- [pkg/sentry/syscalls/linux/linux64.go](pkg/sentry/syscalls/linux/linux64.go)
- [pkg/sentry/syscalls/linux/sys_file.go](pkg/sentry/syscalls/linux/sys_file.go)
- [pkg/sentry/syscalls/linux/sys_getdents.go](pkg/sentry/syscalls/linux/sys_getdents.go)
- [pkg/sentry/syscalls/linux/sys_seccomp.go](pkg/sentry/syscalls/linux/sys_seccomp.go)
- [pkg/sentry/syscalls/syscalls.go](pkg/sentry/syscalls/syscalls.go)
- [pkg/sentry/time/calibrated_clock.go](pkg/sentry/time/calibrated_clock.go)
- [pkg/usermem/bytes_io.go](pkg/usermem/bytes_io.go)
- [pkg/waiter/waiter.go](pkg/waiter/waiter.go)
- [test/runner/BUILD](test/runner/BUILD)
- [test/runner/defs.bzl](test/runner/defs.bzl)
- [test/runner/main.go](test/runner/main.go)
- [test/syscalls/BUILD](test/syscalls/BUILD)
- [test/syscalls/linux/BUILD](test/syscalls/linux/BUILD)
- [test/syscalls/linux/bad.cc](test/syscalls/linux/bad.cc)
- [test/syscalls/linux/fcntl.cc](test/syscalls/linux/fcntl.cc)
- [test/syscalls/linux/getdents.cc](test/syscalls/linux/getdents.cc)
- [test/syscalls/linux/getrandom.cc](test/syscalls/linux/getrandom.cc)
- [test/syscalls/linux/ioctl.cc](test/syscalls/linux/ioctl.cc)
- [test/syscalls/linux/mmap.cc](test/syscalls/linux/mmap.cc)
- [test/syscalls/linux/pipe.cc](test/syscalls/linux/pipe.cc)
- [test/syscalls/linux/seccomp.cc](test/syscalls/linux/seccomp.cc)
- [test/syscalls/linux/sigaction.cc](test/syscalls/linux/sigaction.cc)
- [test/syscalls/linux/socket_generic_test_cases.cc](test/syscalls/linux/socket_generic_test_cases.cc)
- [test/syscalls/linux/socket_ipv4_datagram_based_socket_unbound.cc](test/syscalls/linux/socket_ipv4_datagram_based_socket_unbound.cc)
- [test/syscalls/linux/socket_netdevice.cc](test/syscalls/linux/socket_netdevice.cc)
- [test/syscalls/linux/sysret.cc](test/syscalls/linux/sysret.cc)

</details>



## Purpose and Scope

The System Call Interface is the critical mechanism through which applications running inside gVisor interact with the emulated Linux kernel (Sentry). This layer intercepts, validates, dispatches, and handles all system calls made by sandboxed processes, providing Linux ABI compatibility while maintaining isolation.

This page covers:
- How system calls are intercepted from applications.
- The dispatch mechanism and syscall table organization.
- Handler implementation and execution.
- Return paths, error handling, and syscall-specific logic (e.g., semaphores).
- Monitoring infrastructure including strace, metrics, and profiling.

## Syscall Flow Overview

When an application makes a system call inside the gVisor sandbox, the request travels through multiple layers before being handled by the Sentry kernel emulation.

### High-Level Syscall Path

```mermaid
graph TB
    App["Application Process<br/>(sandboxed user code)"]
    
    subgraph "Platform Layer"
        Platform["Platform Interface<br/>KVM / ptrace / systrap"]
        Trap["Syscall Trap<br/>Hardware or OS mechanism"]
    end
    
    subgraph "Sentry - Task Execution"
        TaskRun["Task.run()<br/>task_run.go"]
        SyscallEnter["doSyscallEnter()<br/>syscall entry point"]
        Dispatch["Syscall Dispatch<br/>doSyscall()"]
    end
    
    subgraph "Syscall Handling"
        Table["Syscall Table<br/>pkg/sentry/kernel/syscalls.go"]
        Handler["Handler Function<br/>e.g. linux.Open()"]
        Subsystem["Kernel Subsystems<br/>VFS, NetStack, MM"]
    end
    
    App -->|"syscall instruction"| Trap
    Trap -->|"context switch"| Platform
    Platform -->|"return to Sentry"| TaskRun
    TaskRun --> SyscallEnter
    SyscallEnter --> Dispatch
    Dispatch -->|"lookup syscall number"| Table
    Table -->|"call handler"| Handler
    Handler -->|"interact with"| Subsystem
    Handler -->|"return result"| Dispatch
    Dispatch -->|"set registers"| Platform
    Platform -->|"resume execution"| App
```

Sources: [pkg/sentry/kernel/task_run.go:1-300](), [pkg/sentry/kernel/syscalls.go:69-86]()

The syscall flow consists of these stages:

1.  **Interception**: The platform layer catches the syscall instruction.
2.  **Entry**: Control transfers to the `Task`'s execution loop.
3.  **Dispatch**: Syscall number maps to a `SyscallFn` handler function via the `SyscallTable`.
4.  **Execution**: Handler performs the requested operation, interacting with subsystems like `VFS` or `NetworkStack`.
5.  **Return**: Results (uintptr and error) are written back to application registers.

## Syscall Dispatch Mechanism

### Syscall Tables and Registration

gVisor maintains architecture-specific syscall tables (e.g., `AMD64`, `ARM64`) that define the mapping between Linux syscall numbers and the Sentry's implementation.

```mermaid
classDiagram
    class SyscallTable {
        +OS abi.OS
        +Arch arch.Arch
        +Table map[uintptr]Syscall
        +Word(sysno) uint32
    }
    class Syscall {
        +Name string
        +Fn SyscallFn
        +SupportLevel SyscallSupportLevel
        +PointCallback SyscallToProto
    }
    class SyscallFlagsTable {
        +enable [MaxSyscallNum]Uint32
        +UpdateSecCheck(state)
    }
    SyscallTable "1" *-- "many" Syscall
    SyscallTable "1" -- "1" SyscallFlagsTable
```

Sources: [pkg/sentry/kernel/syscalls.go:70-86](), [pkg/sentry/kernel/syscalls.go:131-146](), [pkg/sentry/syscalls/linux/linux64.go:31-105]()

The `AMD64` table in `pkg/sentry/syscalls/linux/linux64.go` populates these mappings using helpers like `syscalls.Supported()` or `syscalls.PartiallySupported()`. For example, `read` is mapped to index 0, and `write` to index 1 [pkg/sentry/syscalls/linux/linux64.go:45-46]().

### Syscall Flags and Seccheck
The `SyscallFlagsTable` manages bitfields for each syscall to determine if features like `StraceEnableLog`, `StraceEnableEvent`, or `SecCheckEnter` are active [pkg/sentry/kernel/syscalls.go:95-124](). It implements the `seccheck.SyscallFlagListener` interface to dynamically update these flags when security monitoring states change [pkg/sentry/kernel/syscalls.go:163-196]().

## Syscall Handler Implementation

### Argument Parsing
Handlers receive arguments via the `arch.SyscallArguments` type, which abstracts the register-level details of the underlying architecture [pkg/sentry/kernel/syscalls.go:89]().

```go
// Example: Open implementation
func Open(t *kernel.Task, sysno uintptr, args arch.SyscallArguments) (uintptr, *kernel.SyscallControl, error) {
	addr := args[0].Pointer()
	flags := args[1].Uint()
	mode := args[2].ModeT()
	return openat(t, linux.AT_FDCWD, addr, flags, mode)
}
```
Sources: [pkg/sentry/syscalls/linux/sys_file.go:85-90]()

### File and Resource Management
Many syscalls interact with the `FDTable` to manage file descriptions. The `FDTable` tracks `vfs.FileDescription` objects and associated `FDFlags` like `CloseOnExec` [pkg/sentry/kernel/fd_table.go:36-69]().
*   **New FDs**: Allocated using `NewFDs` or `NewFDFrom` [pkg/sentry/kernel/fd_table.go:223-235]().
*   **Lifecycle**: `DecRef` on an `FDTable` removes all contained file descriptors [pkg/sentry/kernel/fd_table.go:148-154]().

### System V IPC: Semaphores
Syscalls like `semget`, `semop`, and `semctl` are handled by the `semaphore` package.
*   **Registry**: `semaphore.Registry` maintains semaphore sets, searchable by key or ID [pkg/sentry/kernel/futex/futex.go:37-44]().
*   **Blocking**: If a `semop` cannot be completed immediately, the task may block on a `waiter` until the semaphore value changes or a timeout occurs [pkg/sentry/kernel/futex/futex.go:97-104]().

Sources: [pkg/sentry/kernel/futex/futex.go:119-161](), [pkg/sentry/syscalls/linux/sys_file.go:108-132]()

## Observability and Infrastructure

### Strace Emulation
The `strace` package provides logic to format and print syscall arguments and return values [pkg/sentry/strace/strace.go:15-17](). It includes specialized formatters for:
*   **Paths**: `path()` copies strings from user memory [pkg/sentry/strace/strace.go:142-151]().
*   **File Descriptors**: `fd()` resolves the numeric FD to a path via the `VFS` [pkg/sentry/strace/strace.go:153-175]().
*   **Complex Structs**: Formatters for `timespec`, `timeval`, and `utsname` [pkg/sentry/strace/strace.go:187-241]().

### Metrics and Profiling
gVisor collects extensive telemetry on syscall execution and internal kernel state.
*   **Uint64 Metrics**: Simple counters like `WeirdnessMetric` (for time fallbacks or watchdog timeouts) [pkg/metric/metric.go:77-92]().
*   **Profiling Metrics**: The `StartProfilingMetrics` infrastructure allows periodic collection of metric snapshots at a defined `Rate` [pkg/metric/profiling_metric.go:165-180]().
*   **Visualization**: The `metricsviz` package can process these snapshots to generate HTML charts and time-series data [test/metricsviz/metricsviz.go:15-43]().

### Error Handling
The Sentry uses the `linuxerr` package to return standard Linux error codes. These are converted back to negative values in the architecture's return register (e.g., `RAX`) during the syscall exit path [pkg/sentry/syscalls/linux/linux64.go:21]().

Sources: [pkg/metric/metric.go:170-195](), [pkg/metric/profiling_metric.go:37-64](), [pkg/sentry/strace/strace.go:40-60]()

## Implementation Summary Table

| Component | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Syscall Table** | `kernel.SyscallTable` | Maps numbers to `Syscall` implementations. |
| **Handler** | `kernel.SyscallFn` | Function signature for all syscall implementations. |
| **Flags** | `kernel.SyscallFlagsTable` | Tracks enablement of strace, seccheck, and events. |
| **Arguments** | `arch.SyscallArguments` | Provides access to raw register values. |
| **IPC Registry** | `futex.Manager` | Manages System V semaphore sets. |
| **Tracing** | `strace.LogMaximumSize` | Limits the amount of data dumped during tracing. |

Sources: [pkg/sentry/kernel/syscalls.go:31-146](), [pkg/sentry/kernel/futex/futex.go:37-44](), [pkg/sentry/strace/strace.go:42-44]()

---

# Page: Process Creation and Execution

# Process Creation and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/abi/linux/BUILD](pkg/abi/linux/BUILD)
- [pkg/abi/linux/clone.go](pkg/abi/linux/clone.go)
- [pkg/sentry/fsimpl/testutil/BUILD](pkg/sentry/fsimpl/testutil/BUILD)
- [pkg/sentry/fsimpl/testutil/kernel.go](pkg/sentry/fsimpl/testutil/kernel.go)
- [pkg/sentry/kernel/BUILD](pkg/sentry/kernel/BUILD)
- [pkg/sentry/kernel/kernel.go](pkg/sentry/kernel/kernel.go)
- [pkg/sentry/kernel/ptrace_amd64.go](pkg/sentry/kernel/ptrace_amd64.go)
- [pkg/sentry/kernel/ptrace_arm64.go](pkg/sentry/kernel/ptrace_arm64.go)
- [pkg/sentry/kernel/signal_handlers.go](pkg/sentry/kernel/signal_handlers.go)
- [pkg/sentry/kernel/task.go](pkg/sentry/kernel/task.go)
- [pkg/sentry/kernel/task_clone.go](pkg/sentry/kernel/task_clone.go)
- [pkg/sentry/kernel/task_context.go](pkg/sentry/kernel/task_context.go)
- [pkg/sentry/kernel/task_exec.go](pkg/sentry/kernel/task_exec.go)
- [pkg/sentry/kernel/task_exit.go](pkg/sentry/kernel/task_exit.go)
- [pkg/sentry/kernel/task_image.go](pkg/sentry/kernel/task_image.go)
- [pkg/sentry/kernel/task_start.go](pkg/sentry/kernel/task_start.go)
- [pkg/sentry/kernel/thread_group.go](pkg/sentry/kernel/thread_group.go)
- [pkg/sentry/kernel/threads.go](pkg/sentry/kernel/threads.go)
- [pkg/sentry/loader/BUILD](pkg/sentry/loader/BUILD)
- [pkg/sentry/loader/elf.go](pkg/sentry/loader/elf.go)
- [pkg/sentry/loader/interpreter.go](pkg/sentry/loader/interpreter.go)
- [pkg/sentry/loader/loader.go](pkg/sentry/loader/loader.go)
- [pkg/sentry/loader/vdso.go](pkg/sentry/loader/vdso.go)
- [pkg/sentry/syscalls/linux/BUILD](pkg/sentry/syscalls/linux/BUILD)
- [pkg/sentry/syscalls/linux/linux64.go](pkg/sentry/syscalls/linux/linux64.go)
- [pkg/sentry/syscalls/linux/sys_thread.go](pkg/sentry/syscalls/linux/sys_thread.go)
- [test/runner/BUILD](test/runner/BUILD)
- [test/runner/defs.bzl](test/runner/defs.bzl)
- [test/runner/main.go](test/runner/main.go)
- [test/syscalls/BUILD](test/syscalls/BUILD)
- [test/syscalls/linux/BUILD](test/syscalls/linux/BUILD)
- [test/syscalls/linux/exec.cc](test/syscalls/linux/exec.cc)
- [test/syscalls/linux/exec_binary.cc](test/syscalls/linux/exec_binary.cc)
- [test/syscalls/linux/exit.cc](test/syscalls/linux/exit.cc)
- [test/syscalls/linux/fork.cc](test/syscalls/linux/fork.cc)
- [test/syscalls/linux/kill.cc](test/syscalls/linux/kill.cc)
- [test/syscalls/linux/preadv.cc](test/syscalls/linux/preadv.cc)
- [test/syscalls/linux/sigaltstack.cc](test/syscalls/linux/sigaltstack.cc)
- [test/syscalls/linux/sync_file_range.cc](test/syscalls/linux/sync_file_range.cc)
- [test/syscalls/linux/time.cc](test/syscalls/linux/time.cc)
- [test/syscalls/linux/vsyscall.cc](test/syscalls/linux/vsyscall.cc)
- [test/syscalls/linux/wait.cc](test/syscalls/linux/wait.cc)
- [test/util/temp_path.cc](test/util/temp_path.cc)

</details>



## Purpose and Scope

This document describes how gVisor creates and executes new processes and threads within the Sentry kernel. It covers the implementation of the `clone(2)`, `fork(2)`, `vfork(2)`, and `execve(2)` system calls, as well as the higher-level `CreateProcess` mechanism used by the container runtime.

For information about task lifecycle and thread group management, see [Task and Thread Group Management](3.1). For information about the system call interface and dispatch mechanism, see [System Call Interface](3.2). For information about process termination, see [Process Exit and Cleanup](3.4).

## Process Creation Model

gVisor emulates the Linux process model where:
- A **Task** represents a thread of execution (analogous to Linux `task_struct`) [pkg/sentry/kernel/task.go:50-68]()
- A **ThreadGroup** represents a process (analogous to Linux thread group) [pkg/sentry/kernel/thread_group.go:31-38]()
- Tasks within the same ThreadGroup share signal handlers, memory space (if `CLONE_VM`), and other resources [pkg/sentry/kernel/thread_group.go:41-68]()

New processes and threads are created through the `clone(2)` system call with various flag combinations:
- **Fork**: `clone()` without `CLONE_VM` creates a new process with copied address space [pkg/sentry/syscalls/linux/linux64.go:101]()
- **Vfork**: `clone()` with `CLONE_VFORK` creates a child that shares address space until `exec` or exit [pkg/sentry/syscalls/linux/linux64.go:103]()
- **Thread**: `clone()` with `CLONE_THREAD` creates a new thread in the same process [pkg/sentry/kernel/task_clone.go:35-41]()

Sources: [pkg/sentry/kernel/task_clone.go:1-50](), [pkg/sentry/kernel/task.go:50-68](), [pkg/sentry/kernel/thread_group.go:31-38](), [pkg/sentry/syscalls/linux/linux64.go:101-103]()

## Clone System Call Implementation

### Supported Clone Flags

The `Clone` method on `Task` implements the `clone(2)` system call. It supports a comprehensive set of clone flags defined in `SupportedCloneFlags`:

| Flag Category | Flags | Purpose |
|--------------|-------|---------|
| Resource Sharing | `CLONE_VM`, `CLONE_FS`, `CLONE_FILES`, `CLONE_SIGHAND` | Control what resources are shared vs copied |
| Thread Management | `CLONE_THREAD` | Create thread in same thread group |
| ID Management | `CLONE_PARENT_SETTID`, `CLONE_CHILD_SETTID`, `CLONE_CHILD_CLEARTID` | TID communication with userspace |
| Namespaces | `CLONE_NEWPID`, `CLONE_NEWUSER`, `CLONE_NEWUTS`, `CLONE_NEWIPC`, `CLONE_NEWNET`, `CLONE_NEWNS` | Create new namespaces |
| Special Behavior | `CLONE_VFORK`, `CLONE_SETTLS`, `CLONE_PARENT`, `CLONE_PTRACE` | Special semantics |

Sources: [pkg/sentry/kernel/task_clone.go:35-41]()

### Clone Execution Flow

```mermaid
graph TB
    CloneStart["Task.Clone()<br/>(task_clone.go:64)"]
    ValidateFlags["Validate clone flags<br/>Check flag combinations<br/>(task_clone.go:65-111)"]
    PullState["Pull full register state<br/>t.p.PullFullState()<br/>(task_clone.go:115-120)"]
    CreateNamespaces["Create new namespaces<br/>if CLONE_NEW* flags set<br/>(task_clone.go:127-200)"]
    ForkImage["Fork TaskImage<br/>image.Fork()<br/>(task_clone.go:202-208)"]
    ConfigureTask["Configure new task<br/>TaskConfig setup<br/>(task_clone.go:280-301)"]
    NewTask["TaskSet.NewTask()<br/>Create and register task<br/>(task_clone.go:307)"]
    InheritSeccomp["Inherit seccomp filters<br/>(task_clone.go:358-364)"]
    HandleVfork["Handle CLONE_VFORK<br/>maybeBeginVforkStop()<br/>(task_clone.go:365-397)"]
    ReturnTID["Return child TID"]

    CloneStart --> ValidateFlags
    ValidateFlags --> PullState
    PullState --> CreateNamespaces
    CreateNamespaces --> ForkImage
    ForkImage --> ConfigureTask
    ConfigureTask --> NewTask
    NewTask --> InheritSeccomp
    InheritSeccomp --> HandleVfork
    HandleVfork --> ReturnTID
```

**Clone System Call Flow Diagram**

Sources: [pkg/sentry/kernel/task_clone.go:64-400]()

### Clone Implementation Details

The `Clone` method performs the following steps:

1.  **Flag Validation** [pkg/sentry/kernel/task_clone.go:65-111]()
    -   Validates flag combinations (e.g., `CLONE_SIGHAND` requires `CLONE_VM`) [pkg/sentry/kernel/task_clone.go:70-72]()
    -   Checks that threads cannot span PID namespaces [pkg/sentry/kernel/task_clone.go:83-85]()
    -   Validates exit signal [pkg/sentry/kernel/task_clone.go:96-98]()

2.  **State Capture** [pkg/sentry/kernel/task_clone.go:115-120]()
    -   Pulls full register and FPU state via `t.p.PullFullState()`
    -   This ensures the child inherits the parent's complete execution state

3.  **Namespace Creation** [pkg/sentry/kernel/task_clone.go:127-200]()
    -   Creates new user namespace first (if `CLONE_NEWUSER`) [pkg/sentry/kernel/task_clone.go:138-141]()
    -   Creates other namespaces (UTS, IPC, Network, PID) with proper privilege checks
    -   Increments reference counts on shared namespaces

4.  **TaskImage Fork** [pkg/sentry/kernel/task_clone.go:202-218]()
    -   Calls `TaskImage.Fork()` to duplicate or share memory manager [pkg/sentry/kernel/task_clone.go:202]()
    -   If `CLONE_VM`: shares address space by incrementing MM reference count
    -   If not `CLONE_VM`: creates copy-on-write duplicate of address space
    -   Configures return value (0 in child, TID in parent) [pkg/sentry/kernel/task_clone.go:210]()
    -   Sets up stack pointer and TLS if specified [pkg/sentry/kernel/task_clone.go:211-218]()

5.  **Resource Configuration** [pkg/sentry/kernel/task_clone.go:220-273]()
    -   Forks or shares `FSContext` (filesystem working directory/root) [pkg/sentry/kernel/task_clone.go:220-232]()
    -   Forks or shares `FDTable` (file descriptor table) [pkg/sentry/kernel/task_clone.go:234-241]()
    -   Creates new `ThreadGroup` or joins existing one [pkg/sentry/kernel/task_clone.go:261-273]()

6.  **Task Creation** [pkg/sentry/kernel/task_clone.go:280-316]()
    -   Builds `TaskConfig` with all necessary parameters [pkg/sentry/kernel/task_clone.go:280-305]()
    -   Calls `TaskSet.NewTask()` to create and register the new task [pkg/sentry/kernel/task_clone.go:307]()

7.  **Post-Creation Setup** [pkg/sentry/kernel/task_clone.go:318-398]()
    -   Inherits signal mask and credentials [pkg/sentry/kernel/task_clone.go:318-330]()
    -   Copies seccomp filters to child [pkg/sentry/kernel/task_clone.go:358-364]()
    -   Handles `CLONE_VFORK` by blocking parent until child execs or exits [pkg/sentry/kernel/task_clone.go:365-397]()

Sources: [pkg/sentry/kernel/task_clone.go:64-400]()

## Fork and Vfork Semantics

### Fork (Traditional Process Creation)

Fork is implemented as `clone()` without `CLONE_VM`, creating a new process with:
-   Independent address space (copy-on-write duplicate) [pkg/sentry/kernel/task_clone.go:202]()
-   Independent file descriptor table (if `CLONE_FILES` not set) [pkg/sentry/kernel/task_clone.go:234]()
-   New thread group [pkg/sentry/kernel/task_clone.go:267]()

```mermaid
graph LR
    subgraph "Before Fork"
        ParentTask1["Parent Task<br/>PID=100"]
        ParentMM1["MemoryManager<br/>users=1"]
        ParentFD1["FDTable<br/>refs=1"]
        ParentTask1 --> ParentMM1
        ParentTask1 --> ParentFD1
    end
    
    subgraph "After Fork"
        ParentTask2["Parent Task<br/>PID=100<br/>returns child TID"]
        ParentMM2["MemoryManager<br/>users=1<br/>(original)"]
        ParentFD2["FDTable<br/>refs=1<br/>(original)"]
        
        ChildTask["Child Task<br/>PID=101<br/>returns 0"]
        ChildMM["MemoryManager<br/>users=1<br/>(COW copy)"]
        ChildFD["FDTable<br/>refs=1<br/>(copy)"]
        
        ParentTask2 --> ParentMM2
        ParentTask2 --> ParentFD2
        ChildTask --> ChildMM
        ChildTask --> ChildFD
        ChildTask -.parent.-> ParentTask2
    end
```

**Fork Process Duplication**

Sources: [pkg/sentry/kernel/task_clone.go:202-208](), [pkg/sentry/syscalls/linux/linux64.go:101]()

### Vfork (Suspended Parent Creation)

Vfork is `clone()` with `CLONE_VFORK`, which:
-   Creates child that shares parent's address space temporarily [pkg/sentry/kernel/task_clone.go:202]()
-   Blocks parent task until child calls `exec` or exits [pkg/sentry/kernel/task_clone.go:370-372]()

```mermaid
stateDiagram-v2
    [*] --> ParentRunning: Parent calls vfork
    ParentRunning --> CheckChild: Clone creates child
    CheckChild --> ParentVforkStop: Child still has vforkParent pointer
    CheckChild --> ParentContinues: Child already released parent
    ParentVforkStop --> WaitingForChild: Parent enters vforkStop
    WaitingForChild --> ParentWakes: Child calls unstopVforkParent
    ParentWakes --> ParentContinues: Parent resumes
    ParentContinues --> [*]
```

**Vfork Parent Blocking State Machine**

The child releases the parent in two scenarios:
1.  **Execve**: During image loading [pkg/sentry/kernel/task_exec.go:100-101]()
2.  **Exit**: During task cleanup [pkg/sentry/kernel/task_exit.go:326]() calls `unstopVforkParent`

Sources: [pkg/sentry/kernel/task_clone.go:365-461](), [pkg/sentry/kernel/task_exit.go:326](), [pkg/sentry/kernel/task_exec.go:100-101]()

## Task Initialization and Startup

### TaskConfig Structure

The `TaskConfig` structure [pkg/sentry/kernel/task_start.go:34-127]() encapsulates all parameters needed to create a new task:

```mermaid
classDiagram
    class TaskConfig {
        +Kernel *Kernel
        +Parent *Task
        +InheritParent *Task
        +ThreadGroup *ThreadGroup
        +SignalMask linux.SignalSet
        +TaskImage *TaskImage
        +FSContext *FSContext
        +FDTable *FDTable
        +Credentials *auth.Credentials
        +NoNewPrivs bool
        +Niceness int
        +NetworkNamespace *inet.Namespace
        +AllowedCPUMask sched.CPUSet
        +UTSNamespace *UTSNamespace
        +IPCNamespace *IPCNamespace
        +MountNamespace *vfs.MountNamespace
        +RSeqAddr hostarch.Addr
        +ContainerID string
        +InitialCgroups map~Cgroup~struct
        +UserCounters *UserCounters
    }
    
    class Task {
        +tg *ThreadGroup
        +parent *Task
        +image TaskImage
        +fdTable *FDTable
        +creds *auth.Credentials
        +fsContext *FSContext
    }
    
    TaskConfig --> Task: "NewTask creates"
```

**TaskConfig and Task Relationship**

Sources: [pkg/sentry/kernel/task_start.go:34-127]()

### NewTask Implementation

The `TaskSet.NewTask` method [pkg/sentry/kernel/task_start.go:134-158]() creates and initializes a task:

1.  **Resource Limit Check** [pkg/sentry/kernel/task_start.go:145-148]()
    -   Checks `RLIMIT_NPROC` via `UserCounters.incRLimitNProc()`

2.  **Task Structure Creation** [pkg/sentry/kernel/task_start.go:164-200]()
    -   Allocates `Task` structure with initial state
    -   Sets up initial signal mask and credentials [pkg/sentry/kernel/task_start.go:206-207]()

3.  **Cgroup Charging** [pkg/sentry/kernel/task_start.go:220-237]()
    -   Charges PIDs cgroup controller if applicable

4.  **Task Registration** [pkg/sentry/kernel/task_start.go:239-323]()
    -   Assigns thread IDs in PID namespaces
    -   Enters initial cgroups

Sources: [pkg/sentry/kernel/task_start.go:134-323]()

### Task Startup

After `NewTask` returns, the task must be started with `Task.Start()` [pkg/sentry/kernel/task_start.go:325-355]():

```mermaid
sequenceDiagram
    participant Caller
    participant Task
    participant Goroutine as "Task Goroutine"
    participant Platform

    Caller->>Task: Task.Start(tid)
    Task->>Task: Increment goroutineStopped WaitGroup
    Task->>Goroutine: Launch go t.run(tid)
    Goroutine->>Platform: t.p = Platform.NewContext()
    Goroutine->>Goroutine: Activate address space
    Goroutine->>Goroutine: Enter task execution loop
    Note over Goroutine: Task now running
    Task->>Caller: Return
```

**Task Start Sequence**

The task goroutine executes `Task.run()` [pkg/sentry/kernel/task_run.go:58-113](), which:
-   Sets up blocking timer for sleep operations [pkg/sentry/kernel/task_run.go:67-68]()
-   Enters the task state machine loop (`doStop()` then `runState.execute()`) [pkg/sentry/kernel/task_run.go:88-89]()

Sources: [pkg/sentry/kernel/task_start.go:325-355](), [pkg/sentry/kernel/task_run.go:58-113]()

## Execve System Call

### Execve Overview

The `execve(2)` system call replaces the current task's process image. In gVisor, `Task.Execve` implements this by:
-   Killing sibling tasks in the thread group [pkg/sentry/kernel/task_exit.go:178-185]()
-   Loading the new executable via the `loader` subsystem [pkg/sentry/loader/loader.go:185-205]()

Sources: [pkg/sentry/syscalls/linux/linux64.go:104](), [pkg/sentry/loader/loader.go:185-205]()

### Execve Implementation Details

The loader subsystem handles the complexities of ELF loading:
-   **openPath**: Opens the executable file and checks permissions [pkg/sentry/loader/loader.go:107-142]()
-   **loadExecutable**: Handles interpreter scripts (`#!`) and ELF binaries [pkg/sentry/loader/loader.go:185-205]()
-   **allocStack**: Allocates and maps the initial process stack [pkg/sentry/loader/loader.go:158-164]()

Sources: [pkg/sentry/loader/loader.go:42-205]()

## Key Data Structures and Functions

### Core Task Creation Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `Task.Clone` | [pkg/sentry/kernel/task_clone.go:64]() | Implements `clone(2)` syscall |
| `TaskSet.NewTask` | [pkg/sentry/kernel/task_start.go:134]() | Creates and registers new task |
| `Task.Start` | [pkg/sentry/kernel/task_start.go:325]() | Starts task goroutine |
| `Task.Execve` | [pkg/sentry/kernel/task_exec.go:42]() | Implements `execve(2)` logic |
| `loader.Load` | [pkg/sentry/loader/loader.go:42]() | Loads ELF/Interpreter into MM |

### Core Data Structures

| Structure | Location | Purpose |
|-----------|----------|---------|
| `TaskConfig` | [pkg/sentry/kernel/task_start.go:34]() | Task creation parameters |
| `Task` | [pkg/sentry/kernel/task.go:68]() | Emulated thread of execution |
| `ThreadGroup` | [pkg/sentry/kernel/thread_group.go:38]() | Emulated process |
| `LoadArgs` | [pkg/sentry/loader/loader.go:43]() | Executable loading parameters |

Sources: [pkg/sentry/kernel/task_start.go](), [pkg/sentry/kernel/task.go](), [pkg/sentry/kernel/thread_group.go](), [pkg/sentry/loader/loader.go](), [pkg/sentry/kernel/task_exec.go:42]()

---

# Page: Process Exit and Cleanup

# Process Exit and Cleanup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/abi/linux/BUILD](pkg/abi/linux/BUILD)
- [pkg/abi/linux/bpf.go](pkg/abi/linux/bpf.go)
- [pkg/abi/linux/capability.go](pkg/abi/linux/capability.go)
- [pkg/abi/linux/ipc.go](pkg/abi/linux/ipc.go)
- [pkg/abi/linux/limits.go](pkg/abi/linux/limits.go)
- [pkg/abi/linux/linux.go](pkg/abi/linux/linux.go)
- [pkg/abi/linux/mm.go](pkg/abi/linux/mm.go)
- [pkg/abi/linux/poll.go](pkg/abi/linux/poll.go)
- [pkg/abi/linux/prctl.go](pkg/abi/linux/prctl.go)
- [pkg/abi/linux/rusage.go](pkg/abi/linux/rusage.go)
- [pkg/sentry/devices/tpuproxy/accel/gasket_ioctl.go](pkg/sentry/devices/tpuproxy/accel/gasket_ioctl.go)
- [pkg/sentry/fsimpl/testutil/BUILD](pkg/sentry/fsimpl/testutil/BUILD)
- [pkg/sentry/fsimpl/testutil/kernel.go](pkg/sentry/fsimpl/testutil/kernel.go)
- [pkg/sentry/fsutil/BUILD](pkg/sentry/fsutil/BUILD)
- [pkg/sentry/fsutil/file_range_set.go](pkg/sentry/fsutil/file_range_set.go)
- [pkg/sentry/kernel/BUILD](pkg/sentry/kernel/BUILD)
- [pkg/sentry/kernel/auth/BUILD](pkg/sentry/kernel/auth/BUILD)
- [pkg/sentry/kernel/auth/capability_set.go](pkg/sentry/kernel/auth/capability_set.go)
- [pkg/sentry/kernel/auth/capability_set_test.go](pkg/sentry/kernel/auth/capability_set_test.go)
- [pkg/sentry/kernel/auth/credentials.go](pkg/sentry/kernel/auth/credentials.go)
- [pkg/sentry/kernel/kernel.go](pkg/sentry/kernel/kernel.go)
- [pkg/sentry/kernel/kernel_restore.go](pkg/sentry/kernel/kernel_restore.go)
- [pkg/sentry/kernel/task.go](pkg/sentry/kernel/task.go)
- [pkg/sentry/kernel/task_clone.go](pkg/sentry/kernel/task_clone.go)
- [pkg/sentry/kernel/task_exec.go](pkg/sentry/kernel/task_exec.go)
- [pkg/sentry/kernel/task_exit.go](pkg/sentry/kernel/task_exit.go)
- [pkg/sentry/kernel/task_identity.go](pkg/sentry/kernel/task_identity.go)
- [pkg/sentry/kernel/task_start.go](pkg/sentry/kernel/task_start.go)
- [pkg/sentry/kernel/thread_group.go](pkg/sentry/kernel/thread_group.go)
- [pkg/sentry/kernel/threads.go](pkg/sentry/kernel/threads.go)
- [pkg/sentry/memmap/memmap.go](pkg/sentry/memmap/memmap.go)
- [pkg/sentry/mm/BUILD](pkg/sentry/mm/BUILD)
- [pkg/sentry/mm/address_space.go](pkg/sentry/mm/address_space.go)
- [pkg/sentry/mm/io.go](pkg/sentry/mm/io.go)
- [pkg/sentry/mm/lifecycle.go](pkg/sentry/mm/lifecycle.go)
- [pkg/sentry/mm/metadata.go](pkg/sentry/mm/metadata.go)
- [pkg/sentry/mm/mm.go](pkg/sentry/mm/mm.go)
- [pkg/sentry/mm/pma.go](pkg/sentry/mm/pma.go)
- [pkg/sentry/mm/save_restore.go](pkg/sentry/mm/save_restore.go)
- [pkg/sentry/mm/syscalls.go](pkg/sentry/mm/syscalls.go)
- [pkg/sentry/mm/vma.go](pkg/sentry/mm/vma.go)
- [pkg/sentry/pgalloc/BUILD](pkg/sentry/pgalloc/BUILD)
- [pkg/sentry/pgalloc/context.go](pkg/sentry/pgalloc/context.go)
- [pkg/sentry/pgalloc/pgalloc.go](pkg/sentry/pgalloc/pgalloc.go)
- [pkg/sentry/pgalloc/pgalloc_test.go](pkg/sentry/pgalloc/pgalloc_test.go)
- [pkg/sentry/pgalloc/save_restore.go](pkg/sentry/pgalloc/save_restore.go)
- [pkg/sentry/syscalls/linux/BUILD](pkg/sentry/syscalls/linux/BUILD)
- [pkg/sentry/syscalls/linux/linux64.go](pkg/sentry/syscalls/linux/linux64.go)
- [pkg/sentry/syscalls/linux/sys_mmap.go](pkg/sentry/syscalls/linux/sys_mmap.go)
- [pkg/sentry/syscalls/linux/sys_prctl.go](pkg/sentry/syscalls/linux/sys_prctl.go)
- [pkg/sentry/syscalls/linux/sys_sysinfo.go](pkg/sentry/syscalls/linux/sys_sysinfo.go)
- [pkg/sentry/usage/BUILD](pkg/sentry/usage/BUILD)
- [pkg/sentry/usage/memory.go](pkg/sentry/usage/memory.go)
- [test/e2e/exec_test.go](test/e2e/exec_test.go)
- [test/runner/BUILD](test/runner/BUILD)
- [test/runner/defs.bzl](test/runner/defs.bzl)
- [test/runner/main.go](test/runner/main.go)
- [test/syscalls/BUILD](test/syscalls/BUILD)
- [test/syscalls/linux/BUILD](test/syscalls/linux/BUILD)
- [test/syscalls/linux/capabilities.cc](test/syscalls/linux/capabilities.cc)
- [test/syscalls/linux/chroot.cc](test/syscalls/linux/chroot.cc)
- [test/syscalls/linux/mlock.cc](test/syscalls/linux/mlock.cc)
- [test/syscalls/linux/msync.cc](test/syscalls/linux/msync.cc)
- [test/syscalls/linux/prctl.cc](test/syscalls/linux/prctl.cc)
- [test/syscalls/linux/rename.cc](test/syscalls/linux/rename.cc)
- [test/syscalls/linux/uidgid.cc](test/syscalls/linux/uidgid.cc)
- [test/util/fs_util.cc](test/util/fs_util.cc)
- [test/util/fs_util.h](test/util/fs_util.h)

</details>



## Overview

This document describes the task exit and cleanup mechanisms in gVisor's Sentry kernel emulation. It covers the complete lifecycle of a task from the moment exit is initiated until all resources are released and the task is reaped by its parent. It also details the memory management cleanup and the `pgalloc` subsystem responsible for backing application memory.

For information about process creation, see [Process Creation and Execution](#3.3). For general task management concepts, see [Task and Thread Group Management](#3.1).

## Scope

This page covers:
- The task exit state machine and transitions.
- Methods of initiating task and thread group exit.
- Resource cleanup during exit (memory, file descriptors, namespaces).
- Parent notification mechanisms and zombie handling.
- Memory management (VMA, page allocation) and the `pgalloc` subsystem.
- Reaping and final cleanup.

## Exit State Machine

Tasks progress through a well-defined state machine during exit, represented by the `TaskExitState` type. Each state represents a milestone in the cleanup process.

### Exit States

| State | Description | Code Reference |
|-------|-------------|----------------|
| `TaskExitNone` | Task has not begun exiting. | [pkg/sentry/kernel/task_exit.go:50-50]() |
| `TaskExitInitiated` | Task goroutine has entered the exit path (analogous to Linux `PF_EXITING`). | [pkg/sentry/kernel/task_exit.go:52-56]() |
| `TaskExitZombie` | Task has released its resources; no longer prevents sibling execve. | [pkg/sentry/kernel/task_exit.go:58-60]() |
| `TaskExitDead` | Thread IDs released; task can be fully reaped. | [pkg/sentry/kernel/task_exit.go:62-66]() |

**Sources:** [pkg/sentry/kernel/task_exit.go:43-83]()

### State Transitions

```mermaid
stateDiagram-v2
    [*] --> TaskExitNone: "Task Created"
    TaskExitNone --> TaskExitInitiated: "Exit Initiated (PrepareExit/PrepareGroupExit)"
    TaskExitInitiated --> TaskExitZombie: "Resources Released (runExitMain)"
    TaskExitZombie --> TaskExitDead: "Parent Reaps (Task.Wait/AcknowledgeExit)"
    TaskExitDead --> [*]: "Task Removed from TaskSet"
    
    note right of TaskExitNone
        Task runs normally
        Can be killed or exit
    end note
    
    note right of TaskExitInitiated
        No group stops
        Signal mask set to block all
        Cleanup begins in runExitMain
    end note
    
    note right of TaskExitZombie
        Parent notified via SIGCHLD
        Waiting for wait() call
        Thread group may be empty
    end note
    
    note right of TaskExitDead
        Thread IDs released
        All references cleaned up
        Can be removed from TaskSet
    end note
```

**Sources:** [pkg/sentry/kernel/task_exit.go:43-84](), [pkg/sentry/kernel/task_exit.go:214-227]()

## Exit Initiation

### Killing Tasks

Tasks can be asynchronously killed by enqueueing a `SIGKILL` signal. The `Task.killLocked()` method performs this action while holding the signal mutex.

```mermaid
graph TB
    KillRequest["Kill Request"]
    CheckStop["Check for Killable Stop"]
    EndStop["End Internal Stop (endInternalStopLocked)"]
    EnqueueSIGKILL["Enqueue SIGKILL (pendingSignals.enqueue)"]
    Interrupt["Call Task.interrupt()"]
    
    KillRequest --> CheckStop
    CheckStop -->|"t.stop != nil && t.stop.Killable()"| EndStop
    CheckStop -->|"No killable stop"| EnqueueSIGKILL
    EndStop --> EnqueueSIGKILL
    EnqueueSIGKILL --> Interrupt
    
    note1["SignalInfo with:
    - Signo: SIGKILL
    - Code: SI_USER"]
    
    EnqueueSIGKILL -.-> note1
```

**Key Functions:**
- `Task.killLocked()`: Enqueues SIGKILL and interrupts the task [pkg/sentry/kernel/task_exit.go:89-102]().
- `Task.killed()`: Checks if task has pending SIGKILL by checking the atomic signal bitmask [pkg/sentry/kernel/task_exit.go:119-121]().
- `Task.Killed()`: Context.Blocker interface implementation; also resets watchdog timer [pkg/sentry/kernel/task_exit.go:105-113]().

**Sources:** [pkg/sentry/kernel/task_exit.go:85-126]()

### Voluntary and Group Exit

Tasks can voluntarily exit via `Task.PrepareExit()` or `Task.PrepareGroupExit()`. The latter initiates a thread group exit, which is analogous to Linux's `do_group_exit()`.

| Function | Scope | Description |
| :--- | :--- | :--- |
| `PrepareExit` | Single Task | Sets exit status; if last task in group, calls `prepareGroupExitLocked` [pkg/sentry/kernel/task_exit.go:131-144](). |
| `PrepareGroupExit` | Thread Group | Sets `tg.exiting = true` and kills all siblings in the group [pkg/sentry/kernel/task_exit.go:154-158](). |
| `ts.Kill` | TaskSet | Requests all tasks in a TaskSet to exit (Save/Restore only) [pkg/sentry/kernel/task_exit.go:192-205](). |

**Sources:** [pkg/sentry/kernel/task_exit.go:128-205]()

## Exit Path Execution

The exit path is implemented as a sequence of task run states. Each state performs specific cleanup operations before transitioning to the next state.

### Exit Run States

```mermaid
graph LR
    runExit["runExit (task_run.go)"]
    runExitMain["runExitMain (task_exit.go)"]
    runExitNotify["runExitNotify (task_exit.go)"]
    
    runExit -->|"ptraceExit()"| runExitMain
    runExitMain -->|"Cleanup resources"| runExitNotify
    runExitNotify -->|"Notify parent"| nil["nil (task goroutine exits)"]
    
    subgraph "runExitMain Operations"
        direction TB
        ExitTG["exitThreadGroup()"]
        ClearTID["Clear TID & wake futex"]
        RobustList["exitRobustList()"]
        ReleaseImage["Release TaskImage"]
        ReleaseFD["Release FDTable"]
        ReleaseFS["Release FSContext"]
        ReleaseNS["Release Namespaces"]
        Reparent["Reparent children"]
    end
    
    runExitMain -.-> ExitTG
    ExitTG -.-> ClearTID
    ClearTID -.-> RobustList
    RobustList -.-> ReleaseImage
    ReleaseImage -.-> ReleaseFD
    ReleaseFD -.-> ReleaseFS
    ReleaseFS -.-> ReleaseNS
    ReleaseNS -.-> Reparent
```

**Sources:** [pkg/sentry/kernel/task_exit.go:229-344](), [pkg/sentry/kernel/task_run.go:43-52]()

## Memory Management and Cleanup

When a task exits, it releases its reference to the `MemoryManager`. If it was the last user of the `MemoryManager`, the underlying resources (VMAs and mappings) are destroyed.

### The pgalloc Subsystem

The `pgalloc` package provides the `MemoryFile` abstraction, which manages the physical-like memory used by the sandbox.

- **MemoryFile**: A `memmap.File` whose pages may be allocated to arbitrary users [pkg/sentry/pgalloc/pgalloc.go:52-52]().
- **Page States**: Pages can be Void, Free, Used, Waste, Releasing, or Sub-release [pkg/sentry/pgalloc/pgalloc.go:67-103]().
- **Waste Recycling**: Waste pages are those with no users but unknown commitment. The releaser goroutine transitions them from waste to releasing and decommits them [pkg/sentry/pgalloc/pgalloc.go:82-92]().

### VMA and Page Allocation

The `MemoryManager` (MM) manages Virtual Memory Areas (VMAs) for the application address space.

- **MMap**: Establishes a new mapping by creating a VMA [pkg/sentry/mm/syscalls.go:75-169]().
- **PopulateVMA**: Obtains physical memory (PMAs) for a VMA range and maps them into the platform's address space [pkg/sentry/mm/syscalls.go:177-207]().
- **HandleUserFault**: Triggered on page faults; finds the VMA, ensures a PMA exists, and maps it [pkg/sentry/mm/syscalls.go:35-72]().

```mermaid
graph TD
    subgraph "Memory Manager (MM)"
        VMA["Virtual Memory Area (VMA)"]
        PMA["Physical Memory Area (PMA)"]
    end
    
    subgraph "pgalloc Subsystem"
        MF["MemoryFile (pgalloc.go)"]
        Alloc["Allocate()"]
        Decommit["Decommit()"]
    end
    
    VMA -->|"getPMAsLocked"| PMA
    PMA -->|"Allocates from"| MF
    MF -->|"Backing File"| Host["Host Memfd / RAM"]
    
    MM -.->|"DecUsers() on Exit"| VMA
    VMA -.->|"DecRef() on cleanup"| PMA
    PMA -.->|"Returns pages to Waste"| MF
```

**Sources:** [pkg/sentry/pgalloc/pgalloc.go:52-172](), [pkg/sentry/mm/syscalls.go:35-207](), [pkg/sentry/kernel/task_exit.go:275-285]()

## Child Reparenting

When a task exits, its children must be reparented. The `Task.exitChildrenLocked()` method handles this process [pkg/sentry/kernel/task_exit.go:380-424]().

### Reparent Target Selection
The Sentry searches for a new parent in the following order:
1.  **Sibling**: A non-exiting sibling in the same thread group [pkg/sentry/kernel/task_exit.go:428-433]().
2.  **Subreaper**: If a subreaper was defined in the hierarchy [pkg/sentry/kernel/task_exit.go:440-472]().
3.  **Init**: The init process of the current PID namespace [pkg/sentry/kernel/task_exit.go:435-438]().

**Sources:** [pkg/sentry/kernel/task_exit.go:426-513]()

## Parent Notification and Zombie State

### Notification System

Tasks must notify their parent and/or tracer when they exit. The notification system ensures that parents can reap their children via `wait()` system calls.

```mermaid
graph TB
    EnterNotify["Enter runExitNotify (task_exit.go)"]
    AdvanceZombie["Advance to TaskExitZombie"]
    ExitNotify["Call Task.exitNotifyLocked()"]
    
    EnterNotify --> AdvanceZombie
    AdvanceZombie --> ExitNotify
    
    ExitNotify --> NotifyTracer["Notify tracer (SIGCHLD/Event)"]
    NotifyTracer --> WaitTracerAck["Wait for tracer acknowledgment"]
    WaitTracerAck --> NotifyParent["Notify parent (SIGCHLD)"]
    NotifyParent --> WaitParentAck["Wait for parent acknowledgment"]
    
    WaitParentAck --> AdvanceDead["Advance to TaskExitDead"]
    AdvanceDead --> Cleanup["Final cleanup and return nil"]
```

**Key Fields for Notification:**
- `Task.exitTracerNotified`: Tracer has been signaled [pkg/sentry/kernel/task.go:316-320]().
- `Task.exitTracerAcked`: Tracer acknowledged (via wait) [pkg/sentry/kernel/task.go:322-326]().
- `Task.exitParentNotified`: Parent has been signaled [pkg/sentry/kernel/task.go:328-332]().
- `Task.exitParentAcked`: Parent acknowledged (via wait) [pkg/sentry/kernel/task.go:334-338]().

**Sources:** [pkg/sentry/kernel/task_exit.go:684-761](), [pkg/sentry/kernel/task.go:316-344]()

### Wait System Call

Parents use the `Task.Wait()` method (implementing `wait4`, `waitpid`, etc.) to reap their children. Reaping involves transitioning a task from `TaskExitZombie` to `TaskExitDead`.

- **WaitOptions**: Defines which children to wait for (e.g., specific PID, PGID, or all) and whether to consume the event [pkg/sentry/kernel/task_exit.go:780-815]().
- **AcknowledgeExit**: Once a child is reaped, it is removed from the parent's `children` map and its `exitAcked` condition is signaled [pkg/sentry/kernel/task_exit.go:967-1014]().

**Sources:** [pkg/sentry/kernel/task_exit.go:780-1014]()

## Summary of Exit Flow

1.  **Initiation**: `SIGKILL` or `exit()` syscall triggers the `runExit` state [pkg/sentry/kernel/task_exit.go:229-231]().
2.  **Main Cleanup**: `runExitMain` releases `TaskImage` (Memory), `FDTable` (Files), and `FSContext` [pkg/sentry/kernel/task_exit.go:242-344]().
3.  **Memory Release**: `MemoryManager` decrements users; `MemoryFile` in `pgalloc` handles decommitment of backing pages [pkg/sentry/mm/syscalls.go:171-173](), [pkg/sentry/pgalloc/pgalloc.go:82-92]().
4.  **Zombie State**: Task enters `TaskExitZombie` and notifies parent via `SIGCHLD` [pkg/sentry/kernel/task_exit.go:684-700]().
5.  **Reaping**: Parent calls `wait()`, acknowledging the exit and allowing the task to transition to `TaskExitDead` and disappear [pkg/sentry/kernel/task_exit.go:985-1014]().

**Sources:** [pkg/sentry/kernel/task_exit.go:1-1014](), [pkg/sentry/pgalloc/pgalloc.go:1-172](), [pkg/sentry/mm/syscalls.go:1-207]()

---

# Page: Virtual File System

# Virtual File System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/abi/linux/file.go](pkg/abi/linux/file.go)
- [pkg/sentry/fsimpl/fsconfigfd/BUILD](pkg/sentry/fsimpl/fsconfigfd/BUILD)
- [pkg/sentry/fsimpl/fsconfigfd/fsconfigfd.go](pkg/sentry/fsimpl/fsconfigfd/fsconfigfd.go)
- [pkg/sentry/fsimpl/gofer/BUILD](pkg/sentry/fsimpl/gofer/BUILD)
- [pkg/sentry/fsimpl/gofer/directory.go](pkg/sentry/fsimpl/gofer/directory.go)
- [pkg/sentry/fsimpl/gofer/filesystem.go](pkg/sentry/fsimpl/gofer/filesystem.go)
- [pkg/sentry/fsimpl/gofer/gofer.go](pkg/sentry/fsimpl/gofer/gofer.go)
- [pkg/sentry/fsimpl/gofer/gofer_test.go](pkg/sentry/fsimpl/gofer/gofer_test.go)
- [pkg/sentry/fsimpl/gofer/handle.go](pkg/sentry/fsimpl/gofer/handle.go)
- [pkg/sentry/fsimpl/gofer/regular_file.go](pkg/sentry/fsimpl/gofer/regular_file.go)
- [pkg/sentry/fsimpl/gofer/revalidate.go](pkg/sentry/fsimpl/gofer/revalidate.go)
- [pkg/sentry/fsimpl/gofer/save_restore.go](pkg/sentry/fsimpl/gofer/save_restore.go)
- [pkg/sentry/fsimpl/gofer/special_file.go](pkg/sentry/fsimpl/gofer/special_file.go)
- [pkg/sentry/fsimpl/gofer/symlink.go](pkg/sentry/fsimpl/gofer/symlink.go)
- [pkg/sentry/fsimpl/kernfs/BUILD](pkg/sentry/fsimpl/kernfs/BUILD)
- [pkg/sentry/fsimpl/mountfd/BUILD](pkg/sentry/fsimpl/mountfd/BUILD)
- [pkg/sentry/fsimpl/mountfd/mountfd.go](pkg/sentry/fsimpl/mountfd/mountfd.go)
- [pkg/sentry/fsimpl/tmpfs/BUILD](pkg/sentry/fsimpl/tmpfs/BUILD)
- [pkg/sentry/fsimpl/tmpfs/device_file.go](pkg/sentry/fsimpl/tmpfs/device_file.go)
- [pkg/sentry/fsimpl/tmpfs/directory.go](pkg/sentry/fsimpl/tmpfs/directory.go)
- [pkg/sentry/fsimpl/tmpfs/filesystem.go](pkg/sentry/fsimpl/tmpfs/filesystem.go)
- [pkg/sentry/fsimpl/tmpfs/named_pipe.go](pkg/sentry/fsimpl/tmpfs/named_pipe.go)
- [pkg/sentry/fsimpl/tmpfs/regular_file.go](pkg/sentry/fsimpl/tmpfs/regular_file.go)
- [pkg/sentry/fsimpl/tmpfs/socket_file.go](pkg/sentry/fsimpl/tmpfs/socket_file.go)
- [pkg/sentry/fsimpl/tmpfs/symlink.go](pkg/sentry/fsimpl/tmpfs/symlink.go)
- [pkg/sentry/fsimpl/tmpfs/tar.go](pkg/sentry/fsimpl/tmpfs/tar.go)
- [pkg/sentry/fsimpl/tmpfs/tar_test.go](pkg/sentry/fsimpl/tmpfs/tar_test.go)
- [pkg/sentry/fsimpl/tmpfs/tmpfs.go](pkg/sentry/fsimpl/tmpfs/tmpfs.go)
- [pkg/sentry/fsimpl/tmpfs/tmpfs_test.go](pkg/sentry/fsimpl/tmpfs/tmpfs_test.go)
- [pkg/sentry/syscalls/linux/sys_inotify.go](pkg/sentry/syscalls/linux/sys_inotify.go)
- [pkg/sentry/syscalls/linux/sys_mount.go](pkg/sentry/syscalls/linux/sys_mount.go)
- [pkg/sentry/syscalls/linux/sys_mount_fd.go](pkg/sentry/syscalls/linux/sys_mount_fd.go)
- [pkg/sentry/vfs/BUILD](pkg/sentry/vfs/BUILD)
- [pkg/sentry/vfs/anonfs.go](pkg/sentry/vfs/anonfs.go)
- [pkg/sentry/vfs/dentry.go](pkg/sentry/vfs/dentry.go)
- [pkg/sentry/vfs/file_description.go](pkg/sentry/vfs/file_description.go)
- [pkg/sentry/vfs/file_description_impl_util.go](pkg/sentry/vfs/file_description_impl_util.go)
- [pkg/sentry/vfs/file_description_impl_util_test.go](pkg/sentry/vfs/file_description_impl_util_test.go)
- [pkg/sentry/vfs/filesystem.go](pkg/sentry/vfs/filesystem.go)
- [pkg/sentry/vfs/filesystem_impl_util.go](pkg/sentry/vfs/filesystem_impl_util.go)
- [pkg/sentry/vfs/mount.go](pkg/sentry/vfs/mount.go)
- [pkg/sentry/vfs/namespace.go](pkg/sentry/vfs/namespace.go)
- [pkg/sentry/vfs/options.go](pkg/sentry/vfs/options.go)
- [pkg/sentry/vfs/pathname.go](pkg/sentry/vfs/pathname.go)
- [pkg/sentry/vfs/propagation.go](pkg/sentry/vfs/propagation.go)
- [pkg/sentry/vfs/resolving_path.go](pkg/sentry/vfs/resolving_path.go)
- [pkg/sentry/vfs/vfs.go](pkg/sentry/vfs/vfs.go)
- [test/syscalls/linux/mount.cc](test/syscalls/linux/mount.cc)
- [test/syscalls/linux/mount_fd.cc](test/syscalls/linux/mount_fd.cc)
- [test/syscalls/linux/unlink.cc](test/syscalls/linux/unlink.cc)

</details>



The Virtual File System (VFS) in gVisor serves as a unified interface for accessing different types of filesystems. It manages mount points, filesystems, file operations, and mount namespaces, providing a consistent API for the rest of the sentry to interact with files regardless of their underlying implementation.

For detailed technical information on specific subsystems, see the following child pages:
- [VFS Core and Mount Management](#4.1) — Details on the `VirtualFilesystem` abstraction, path resolution, and mount propagation.
- [Gofer Filesystem](#4.2) — Documentation on the filesystem implementation backed by a 9P/Lisafs server.
- [Tmpfs and In-Memory Filesystems](#4.3) — Details on `tmpfs`, `pipefs`, and RAM-backed storage.
- [Special Filesystems](#4.4) — Documentation on synthetic filesystems like `procfs`, `sysfs`, and `devfs`.

## Architecture Overview

The VFS implementation follows a layered approach that separates interface from implementation. It is analogous to the Linux kernel's VFS layer but implemented in Go.

### Core Entity Relationship

The following diagram maps the high-level VFS concepts to their specific Go types within the `vfs` package.

```mermaid
classDiagram
    class "VirtualFilesystem" as VFS {
        +mountMu virtualFilesystemMutex
        +mounts mountTable
        +mountpoints map[*Dentry]map[*Mount]struct{}
        +fsTypes map[string]*registeredFilesystemType
        +Init(ctx context.Context)
    }

    class "Mount" as Mnt {
        +ID uint64
        +vfs *VirtualFilesystem
        +fs *Filesystem
        +root *Dentry
        +ns *MountNamespace
        +isShared bool
        +leader *Mount
    }

    class "Filesystem" as FS {
        +vfs *VirtualFilesystem
        +fsType FilesystemType
        +impl FilesystemImpl
    }

    class "Dentry" as Dnt {
        +mu sync.Mutex
        +dead bool
        +impl DentryImpl
    }

    class "FileDescription" as FD {
        +statusFlags atomicbitops.Uint32
        +vd VirtualDentry
        +impl FileDescriptionImpl
    }

    class "MountNamespace" as MNS {
        +root *Mount
        +mountpoints map[*Dentry]uint32
    }

    VFS "1" --> "many" Mnt : manages
    Mnt "1" --> "1" FS : references
    Mnt "1" --> "1" Dnt : root
    Mnt "many" --> "1" MNS : belongs to
    FS "1" --> "1" FilesystemImpl : delegates to
    Dnt "1" --> "1" DentryImpl : delegates to
    FD "1" --> "1" FileDescriptionImpl : delegates to
```

Sources: [pkg/sentry/vfs/vfs.go:62-151](), [pkg/sentry/vfs/mount.go:59-131](), [pkg/sentry/vfs/dentry.go:61-82](), [pkg/sentry/vfs/file_description.go:44-88](), [pkg/sentry/vfs/namespace.go:24-61](), [pkg/sentry/vfs/filesystem.go:34-47]()

## Primary Components

### VirtualFilesystem (VFS)
The `VirtualFilesystem` struct is the central registry. It maintains the `mountTable` which maps (parent mount, mount point) pairs to `Mount` objects, enabling path resolution across mount boundaries [pkg/sentry/vfs/vfs.go:68-80](). It also tracks registered `FilesystemType` implementations [pkg/sentry/vfs/vfs.go:129-132]().

### Mounts and Namespaces
A `Mount` represents an instance of a `Filesystem` attached to a specific `Dentry` in a `MountNamespace` [pkg/sentry/vfs/mount.go:43-53](). gVisor supports Linux-style mount propagation, including shared, private, and follower/leader relationships [pkg/sentry/vfs/mount.go:97-112](). For details on propagation logic, see [VFS Core and Mount Management](#4.1).

### Filesystems and Dentries
- **Filesystem**: Represents a single instance of a filesystem. It holds a `FilesystemImpl` which provides the actual logic for operations like `Sync` [pkg/sentry/vfs/filesystem.go:34-47]().
- **Dentry**: Represents a node in the filesystem tree. Each `Dentry` has an associated `DentryImpl` [pkg/sentry/vfs/dentry.go:61-82](). In memory-backed filesystems like `tmpfs`, dentries often map directly to inodes [pkg/sentry/fsimpl/tmpfs/tmpfs.go:109-110]().

### File Descriptions
A `FileDescription` (analogous to Linux `struct file`) represents an open file handle [pkg/sentry/vfs/file_description.go:34-41](). It tracks credentials, status flags (like `O_NONBLOCK`), and the `VirtualDentry` location [pkg/sentry/vfs/file_description.go:44-88]().

## Filesystem Implementations

gVisor includes several built-in filesystem implementations:

| Implementation | Purpose | Code Entity |
|----------------|---------|-------------|
| **Gofer** | Accesses host files via 9P/Lisafs protocol | `gofer.FilesystemType` [pkg/sentry/fsimpl/gofer/gofer.go:183-183]() |
| **Tmpfs** | In-memory application-mutable filesystem | `tmpfs.FilesystemType` [pkg/sentry/fsimpl/tmpfs/tmpfs.go:74-74]() |
| **Anonfs** | Backs files like pipes/sockets without paths | `vfs.anonFilesystemType` [pkg/sentry/vfs/anonfs.go:78-78]() |

### Gofer vs. Tmpfs Operations
The following diagram illustrates how a `Read` syscall is dispatched differently depending on the backend filesystem implementation.

```mermaid
sequenceDiagram
    participant Sentry as "Sentry Kernel"
    participant VFS as "vfs.FileDescription"
    participant Gofer as "gofer.regularFileFD"
    participant Tmpfs as "tmpfs.regularFileFD"

    Sentry->>VFS: Read(ctx, dst, opts)
    VFS->>VFS: Check statusFlags (O_RDONLY/O_RDWR)
    
    alt is Gofer
        VFS->>Gofer: PRead(ctx, dst, offset, opts)
        Gofer->>Gofer: getDentryReadWriter(ctx, d, offset)
        Gofer-->>Sentry: Return data via Lisafs/Host FD
    else is Tmpfs
        VFS->>Tmpfs: PRead(ctx, dst, offset, opts)
        Tmpfs->>Tmpfs: dataMu.RLock()
        Tmpfs-->>Sentry: Return data from MemoryFile (mf)
    end
```

Sources: [pkg/sentry/fsimpl/gofer/regular_file.go:110-169](), [pkg/sentry/fsimpl/tmpfs/regular_file.go:442-475](), [pkg/sentry/vfs/file_description.go:577-589](), [pkg/sentry/fsimpl/tmpfs/tmpfs.go:79-84]()

## Mount Propagation and Resolution
Path resolution is handled via the `resolvingPath` utility, which traverses components and automatically crosses `Mount` boundaries by consulting the `VirtualFilesystem.mounts` table [pkg/sentry/vfs/vfs.go:74-77]().

For more information on how gVisor handles complex path resolution and mount propagation, see [VFS Core and Mount Management](#4.1).

Sources:
- [pkg/sentry/vfs/vfs.go]()
- [pkg/sentry/vfs/mount.go]()
- [pkg/sentry/vfs/filesystem.go]()
- [pkg/sentry/vfs/file_description.go]()
- [pkg/sentry/fsimpl/gofer/gofer.go]()
- [pkg/sentry/fsimpl/tmpfs/tmpfs.go]()

---

# Page: VFS Core and Mount Management

# VFS Core and Mount Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/basic/filecap/Dockerfile](images/basic/filecap/Dockerfile)
- [pkg/abi/linux/file.go](pkg/abi/linux/file.go)
- [pkg/abi/linux/signalfd.go](pkg/abi/linux/signalfd.go)
- [pkg/abi/linux/time.go](pkg/abi/linux/time.go)
- [pkg/abi/linux/xattr.go](pkg/abi/linux/xattr.go)
- [pkg/sentry/fsimpl/fsconfigfd/BUILD](pkg/sentry/fsimpl/fsconfigfd/BUILD)
- [pkg/sentry/fsimpl/fsconfigfd/fsconfigfd.go](pkg/sentry/fsimpl/fsconfigfd/fsconfigfd.go)
- [pkg/sentry/fsimpl/kernfs/BUILD](pkg/sentry/fsimpl/kernfs/BUILD)
- [pkg/sentry/fsimpl/mountfd/BUILD](pkg/sentry/fsimpl/mountfd/BUILD)
- [pkg/sentry/fsimpl/mountfd/mountfd.go](pkg/sentry/fsimpl/mountfd/mountfd.go)
- [pkg/sentry/fsimpl/overlay/BUILD](pkg/sentry/fsimpl/overlay/BUILD)
- [pkg/sentry/fsimpl/overlay/copy_up.go](pkg/sentry/fsimpl/overlay/copy_up.go)
- [pkg/sentry/fsimpl/overlay/directory.go](pkg/sentry/fsimpl/overlay/directory.go)
- [pkg/sentry/fsimpl/overlay/filesystem.go](pkg/sentry/fsimpl/overlay/filesystem.go)
- [pkg/sentry/fsimpl/overlay/overlay.go](pkg/sentry/fsimpl/overlay/overlay.go)
- [pkg/sentry/fsimpl/overlay/regular_file.go](pkg/sentry/fsimpl/overlay/regular_file.go)
- [pkg/sentry/fsimpl/overlay/save_restore.go](pkg/sentry/fsimpl/overlay/save_restore.go)
- [pkg/sentry/fsimpl/signalfd/BUILD](pkg/sentry/fsimpl/signalfd/BUILD)
- [pkg/sentry/fsimpl/signalfd/signalfd.go](pkg/sentry/fsimpl/signalfd/signalfd.go)
- [pkg/sentry/syscalls/linux/sys_inotify.go](pkg/sentry/syscalls/linux/sys_inotify.go)
- [pkg/sentry/syscalls/linux/sys_mount.go](pkg/sentry/syscalls/linux/sys_mount.go)
- [pkg/sentry/syscalls/linux/sys_mount_fd.go](pkg/sentry/syscalls/linux/sys_mount_fd.go)
- [pkg/sentry/syscalls/linux/sys_timer.go](pkg/sentry/syscalls/linux/sys_timer.go)
- [pkg/sentry/syscalls/linux/sys_timerfd.go](pkg/sentry/syscalls/linux/sys_timerfd.go)
- [pkg/sentry/syscalls/linux/sys_xattr.go](pkg/sentry/syscalls/linux/sys_xattr.go)
- [pkg/sentry/vfs/BUILD](pkg/sentry/vfs/BUILD)
- [pkg/sentry/vfs/anonfs.go](pkg/sentry/vfs/anonfs.go)
- [pkg/sentry/vfs/dentry.go](pkg/sentry/vfs/dentry.go)
- [pkg/sentry/vfs/epoll.go](pkg/sentry/vfs/epoll.go)
- [pkg/sentry/vfs/file_description.go](pkg/sentry/vfs/file_description.go)
- [pkg/sentry/vfs/file_description_impl_util.go](pkg/sentry/vfs/file_description_impl_util.go)
- [pkg/sentry/vfs/file_description_impl_util_test.go](pkg/sentry/vfs/file_description_impl_util_test.go)
- [pkg/sentry/vfs/filesystem.go](pkg/sentry/vfs/filesystem.go)
- [pkg/sentry/vfs/inotify.go](pkg/sentry/vfs/inotify.go)
- [pkg/sentry/vfs/lock.go](pkg/sentry/vfs/lock.go)
- [pkg/sentry/vfs/memxattr/BUILD](pkg/sentry/vfs/memxattr/BUILD)
- [pkg/sentry/vfs/memxattr/xattr.go](pkg/sentry/vfs/memxattr/xattr.go)
- [pkg/sentry/vfs/mount.go](pkg/sentry/vfs/mount.go)
- [pkg/sentry/vfs/namespace.go](pkg/sentry/vfs/namespace.go)
- [pkg/sentry/vfs/options.go](pkg/sentry/vfs/options.go)
- [pkg/sentry/vfs/permissions.go](pkg/sentry/vfs/permissions.go)
- [pkg/sentry/vfs/propagation.go](pkg/sentry/vfs/propagation.go)
- [pkg/sentry/vfs/save_restore.go](pkg/sentry/vfs/save_restore.go)
- [pkg/sentry/vfs/vfs.go](pkg/sentry/vfs/vfs.go)
- [test/syscalls/linux/chmod.cc](test/syscalls/linux/chmod.cc)
- [test/syscalls/linux/chown.cc](test/syscalls/linux/chown.cc)
- [test/syscalls/linux/dup.cc](test/syscalls/linux/dup.cc)
- [test/syscalls/linux/epoll.cc](test/syscalls/linux/epoll.cc)
- [test/syscalls/linux/eventfd.cc](test/syscalls/linux/eventfd.cc)
- [test/syscalls/linux/fallocate.cc](test/syscalls/linux/fallocate.cc)
- [test/syscalls/linux/flock.cc](test/syscalls/linux/flock.cc)
- [test/syscalls/linux/inotify.cc](test/syscalls/linux/inotify.cc)
- [test/syscalls/linux/keys.cc](test/syscalls/linux/keys.cc)
- [test/syscalls/linux/link.cc](test/syscalls/linux/link.cc)
- [test/syscalls/linux/mount.cc](test/syscalls/linux/mount.cc)
- [test/syscalls/linux/mount_fd.cc](test/syscalls/linux/mount_fd.cc)
- [test/syscalls/linux/pause.cc](test/syscalls/linux/pause.cc)
- [test/syscalls/linux/preadv2.cc](test/syscalls/linux/preadv2.cc)
- [test/syscalls/linux/pwritev2.cc](test/syscalls/linux/pwritev2.cc)
- [test/syscalls/linux/setgid.cc](test/syscalls/linux/setgid.cc)
- [test/syscalls/linux/signalfd.cc](test/syscalls/linux/signalfd.cc)
- [test/syscalls/linux/timerfd.cc](test/syscalls/linux/timerfd.cc)
- [test/syscalls/linux/timers.cc](test/syscalls/linux/timers.cc)
- [test/syscalls/linux/truncate.cc](test/syscalls/linux/truncate.cc)
- [test/syscalls/linux/unshare.cc](test/syscalls/linux/unshare.cc)
- [test/syscalls/linux/utimes.cc](test/syscalls/linux/utimes.cc)
- [test/syscalls/linux/xattr.cc](test/syscalls/linux/xattr.cc)

</details>



This document describes the Virtual Filesystem (VFS) layer in gVisor, which provides a unified interface over multiple filesystem implementations. The VFS layer manages mounts, mount namespaces, mount propagation, and path resolution.

## 1. Overview

The VFS layer is analogous to Linux's VFS and serves as an abstraction layer between system calls and specific filesystem implementations. It manages the global filesystem tree and provides operations for mounting, unmounting, and navigating filesystems.

**Key Components:**
- **VirtualFilesystem**: Central VFS object that manages all mounts and filesystems. [pkg/sentry/vfs/vfs.go:62-151]()
- **Mount**: Represents a filesystem mounted at a specific location. [pkg/sentry/vfs/mount.go:59-131]()
- **MountNamespace**: Per-process view of the mount tree. [pkg/sentry/vfs/namespace.go:32-84]()
- **Dentry**: Represents a directory entry (file or directory) in a filesystem. [pkg/sentry/vfs/dentry.go:35-58]()
- **Filesystem**: Backend filesystem implementation instance. [pkg/sentry/vfs/filesystem.go:35-55]()
- **FileDescription**: Represents an open file (analogous to `struct file` in Linux). [pkg/sentry/vfs/file_description.go:44-88]()

**VFS Architecture Diagram**

```mermaid
graph TD
    subgraph "System Calls"
        Open["open(2)"]
        MountSys["mount(2)"]
        Stat["stat(2)"]
    end
    
    subgraph "VFS Layer"
        VFS["vfs.VirtualFilesystem"]
        MountNS["vfs.MountNamespace"]
        Mount1["vfs.Mount"]
        Mount2["vfs.Mount"]
        VD["vfs.VirtualDentry"]
        FD["vfs.FileDescription"]
    end
    
    subgraph "Filesystem Implementations"
        Gofer["gofer.filesystem"]
        Tmpfs["tmpfs.filesystem"]
        Overlay["overlay.filesystem"]
    end
    
    Open --> VFS
    MountSys --> VFS
    Stat --> VFS
    
    VFS --> MountNS
    MountNS --> Mount1
    MountNS --> Mount2
    
    Mount1 --> Gofer
    Mount2 --> Tmpfs
    
    VD --> Mount1
    VD --> Gofer
    FD --> VD
    
    style VFS fill:#f9f9f9
    style MountNS fill:#f9f9f9
```

Sources:
- [pkg/sentry/vfs/vfs.go:56-151]()
- [pkg/sentry/vfs/mount.go:43-131]()
- [pkg/sentry/vfs/namespace.go:25-84]()
- [pkg/sentry/vfs/file_description.go:34-88]()

## 2. VirtualFilesystem Structure

The `VirtualFilesystem` struct is the core of the VFS layer, managing all mounted filesystems and providing operations for file access.

**VirtualFilesystem Class Diagram**

```mermaid
classDiagram
    class VirtualFilesystem {
        +mountMu virtualFilesystemMutex
        +mounts mountTable
        +mountpoints map~Dentry~map~Mount~struct
        +lastMountID atomicbitops.Uint64
        +anonMount *Mount
        +fsTypes map~string~registeredFilesystemType
        +filesystems map~Filesystem~struct
        +Init(ctx)
        +MountAt(ctx, creds, source, target, fsType, opts)
        +ConnectMountAt(ctx, creds, mnt, target)
        +BindAt(ctx, creds, source, target, recursive)
        +UmountAt(ctx, creds, path, opts)
    }
    
    class mountTable {
        +seq SeqCount
        +Lookup(parent, point) *Mount
        +Insert(mnt)
        +Remove(mnt)
    }
    
    class Mount {
        +vfs *VirtualFilesystem
        +fs *Filesystem
        +root *Dentry
        +ID uint64
        +flags MountFlags
        +key mountKey
        +ns *MountNamespace
        +refs atomicbitops.Int64
        +children map~*Mount~struct
    }
    
    class MountNamespace {
        +Refs TryRefCounter
        +Owner *auth.UserNamespace
        +root *Mount
        +mountpoints map~*Dentry~uint32
        +mounts uint32
    }
    
    VirtualFilesystem "1" o-- "*" Mount : manages
    VirtualFilesystem "1" *-- "1" mountTable : uses
    Mount "*" o-- "1" MountNamespace : belongs to
    MountNamespace "1" o-- "1" Mount : root
```

**Key Fields:**

- **mountMu**: Serializes mount mutations (analogous to Linux's `namespace_sem`). [pkg/sentry/vfs/vfs.go:63-66]()
- **mounts**: Hash table mapping (parent mount, mount point) pairs to child mounts. [pkg/sentry/vfs/vfs.go:68-80]()
- **mountpoints**: Maps dentries to the set of mounts at those points across all namespaces. [pkg/sentry/vfs/vfs.go:82-93]()
- **lastMountID**: Counter for assigning unique mount IDs. [pkg/sentry/vfs/vfs.go:95-97]()
- **anonMount**: Special mount for anonymous inodes (pipes, sockets, etc.). [pkg/sentry/vfs/vfs.go:103-109]()
- **fsTypes**: Registry of available filesystem types. [pkg/sentry/vfs/vfs.go:129-132]()
- **filesystems**: Set of all active filesystem instances. [pkg/sentry/vfs/vfs.go:134-137]()

Sources:
- [pkg/sentry/vfs/vfs.go:62-151]()
- [pkg/sentry/vfs/mount.go:59-131]()
- [pkg/sentry/vfs/namespace.go:32-84]()

## 3. Mount and VirtualDentry

A `Mount` represents a filesystem mounted at a specific location. A `VirtualDentry` combines a mount and a dentry to uniquely identify a file or directory.

### 3.1 Mount Structure

**Mount Class Diagram**

```mermaid
classDiagram
    class Mount {
        +vfs *VirtualFilesystem
        +fs *Filesystem
        +root *Dentry
        +ID uint64
        +flags MountFlags
        +key mountKey
        +ns *MountNamespace
        +refs atomicbitops.Int64
        +children map~*Mount~struct
        +isShared bool
        +leader *Mount
        +groupID uint32
        +umounted bool
        +locked bool
        +writers atomicbitops.Int64
        +Options() MountOptions
        +MountFlags() uint64
        +CheckBeginWrite() error
        +EndWrite()
    }
    
    class mountKey {
        +parent *Mount
        +point *Dentry
    }
    
    Mount "1" *-- "1" mountKey : has
    Mount "1" o-- "*" Mount : children
    mountKey "*" --> "1" Mount : parent
    mountKey "*" --> "1" Dentry : point
```

**Key Fields:**

- **root**: Root dentry of the mounted filesystem. [pkg/sentry/vfs/mount.go:66-66]()
- **key**: Identifies where this mount is attached (parent mount + mount point dentry). [pkg/sentry/vfs/mount.go:76-82]()
- **writers**: Tracks active write operations; MSB indicates `MS_RDONLY`. [pkg/sentry/vfs/mount.go:126-130]()
- **isShared/leader/groupID**: Fields supporting mount propagation. [pkg/sentry/vfs/mount.go:97-115]()

Sources:
- [pkg/sentry/vfs/mount.go:59-131]()

### 3.2 File Descriptions and Dentry Lifecycle

A `FileDescription` represents an open file, referencing a `VirtualDentry`.

```mermaid
classDiagram
    class FileDescription {
        +creds *auth.Credentials
        +statusFlags atomicbitops.Uint32
        +fmodeFlags uint32
        +vd VirtualDentry
        +impl FileDescriptionImpl
        +Init(impl, flags, creds, mnt, d, opts)
        +DecRef(ctx)
    }
    
    class VirtualDentry {
        +mount *Mount
        +dentry *Dentry
        +IncRef()
        +DecRef(ctx)
    }
    
    class Dentry {
        +mu sync.Mutex
        +refs atomicbitops.Int64
        +impl DentryImpl
        +IncRef()
        +DecRef(ctx)
    }
    
    FileDescription "1" --> "1" VirtualDentry : refers to
    VirtualDentry "1" --> "1" Mount : references
    VirtualDentry "1" --> "1" Dentry : references
```

- **FileDescription**: Analogous to `struct file`. It holds the credentials and status flags (O_RDONLY, O_NONBLOCK, etc.). [pkg/sentry/vfs/file_description.go:44-88]()
- **Dentry Lifecycle**: Dentries are reference-counted. When a `FileDescription` is closed, it decrements the reference count of its `VirtualDentry`, which in turn decrements the `Dentry` and `Mount`. [pkg/sentry/vfs/file_description.go:181-208]()
- **Inotify**: `DecRef` on a `FileDescription` triggers `IN_CLOSE_WRITE` or `IN_CLOSE_NOWRITE` events. [pkg/sentry/vfs/file_description.go:184-188]()

Sources:
- [pkg/sentry/vfs/file_description.go:44-88]()
- [pkg/sentry/vfs/file_description.go:149-208]()
- [pkg/sentry/vfs/dentry.go:35-58]()

## 4. Mount Operations and Propagation

The VFS layer supports complex mount operations including bind mounts and propagation.

### 4.1 Propagation Types

gVisor implements Linux-style mount propagation controlled by `SetMountPropagation`. [pkg/sentry/vfs/propagation.go:121-138]()

| Type | Flag | Description |
| :--- | :--- | :--- |
| **Shared** | `MS_SHARED` | Events propagate to and from peer mounts. [pkg/sentry/vfs/propagation.go:145-148]() |
| **Slave** | `MS_SLAVE` | Receives events from leader but does not propagate back. [pkg/sentry/vfs/propagation.go:194-196]() |
| **Private** | `MS_PRIVATE` | No propagation of mount/unmount events. [pkg/sentry/vfs/propagation.go:154-161]() |
| **Unbindable**| `MS_UNBINDABLE` | Cannot be used as a source for bind mounts. [pkg/sentry/vfs/propagation.go:37-37]() |

### 4.2 Propagation Implementation

The propagation logic resides in `propagation.go`. When a mount is attached via `attachTreeLocked`, `doPropagation` is called to replicate the mount across peer groups. [pkg/sentry/vfs/propagation.go:224-254]()

**Propagation Logic Flow:**
1. **setPropagation**: Moves a mount between shared, slave, or private states by updating `sharedEntry`, `leader`, and `followerList`. [pkg/sentry/vfs/propagation.go:144-206]()
2. **doPropagation**: Iterates through the propagation tree of the destination mount and creates clones of the source mount to be attached at corresponding points in peers. [pkg/sentry/vfs/propagation.go:224-254]()
3. **commitMount**: Finalizes the attachment of a mount and its propagated children to the VFS. [pkg/sentry/vfs/propagation.go:53-78]()

Sources:
- [pkg/sentry/vfs/propagation.go:15-254]()

## 5. Path Resolution and Epoll/Inotify

Path resolution is handled via `ResolvingPath` which iterates through components and crosses mount boundaries using the `mountTable`.

### 5.1 Epoll and Inotify Integration

The VFS layer provides a unified interface for event notification.

- **Epoll**: `FileDescription` maintains a set of `epollInterests`. When a file is closed, it is automatically unregistered from all epoll instances. [pkg/sentry/vfs/file_description.go:191-205]()
- **Inotify**: Events are generated during file operations (e.g., `IN_OPEN`, `IN_MODIFY`, `IN_CLOSE`). `Dentry.InotifyWithParent` is the primary entry point for triggering these events. [pkg/sentry/vfs/file_description.go:188-188]()

### 5.2 Path Resolution crossing Mounts

When `ResolvingPath` encounters a dentry that is a mount point, it uses `VirtualFilesystem.mounts.Lookup` to find the child mount. [pkg/sentry/vfs/vfs.go:68-80]()

Sources:
- [pkg/sentry/vfs/vfs.go:68-80]()
- [pkg/sentry/vfs/file_description.go:181-205]()
- [pkg/sentry/vfs/epoll.go:33-52]()
- [pkg/sentry/vfs/inotify.go:30-50]()

## 6. Overlay Filesystem

The overlay filesystem (`pkg/sentry/fsimpl/overlay`) synthesizes a filesystem by composing immutable "lower layers" with an optional mutable "upper layer". [pkg/sentry/fsimpl/overlay/overlay.go:15-17]()

**Overlay Structure Diagram**

```mermaid
graph TD
    subgraph "Overlay Filesystem"
        ODentry["overlay.dentry"]
        OFS["overlay.filesystem"]
    end
    
    subgraph "Upper Layer (Mutable)"
        UD["vfs.VirtualDentry (Upper)"]
    end
    
    subgraph "Lower Layers (Immutable)"
        LD1["vfs.VirtualDentry (Lower 1)"]
        LD2["vfs.VirtualDentry (Lower 2)"]
    end
    
    ODentry --> UD
    ODentry --> LD1
    ODentry --> LD2
    OFS --> UD
    OFS --> LD1
```

- **Copy-Up**: When a file in a lower layer is opened for writing, the overlay filesystem performs a "copy-up" to the upper layer. [pkg/sentry/fsimpl/overlay/copy_up.go:30-60]()
- **Whiteouts**: Deleted files in lower layers are represented by "whiteouts" (character devices with major/minor 0) in the upper layer. [pkg/sentry/fsimpl/overlay/filesystem.go:34-36]()
- **Dentry Layers**: An `overlay.dentry` maintains the state of the file across different layers. [pkg/sentry/fsimpl/overlay/filesystem.go:200-230]()

Sources:
- [pkg/sentry/fsimpl/overlay/overlay.go:15-56]()
- [pkg/sentry/fsimpl/overlay/filesystem.go:34-36]()
- [pkg/sentry/fsimpl/overlay/filesystem.go:200-230]()

## 7. Implementation Utilities

gVisor provides `FileDescriptionDefaultImpl` to simplify filesystem implementation by providing default Linux-like behaviors for common syscalls. [pkg/sentry/vfs/file_description_impl_util.go:45-50]()

| Method | Default Behavior |
| :--- | :--- |
| `Readiness` | Returns `ReadableEvents \| WritableEvents`. [pkg/sentry/vfs/file_description_impl_util.go:76-79]() |
| `Seek` | Returns `ESPIPE`. [pkg/sentry/vfs/file_description_impl_util.go:128-132]() |
| `Allocate` | Returns `ENODEV`. [pkg/sentry/vfs/file_description_impl_util.go:70-72]() |
| `IterDirents` | Returns `ENOTDIR`. [pkg/sentry/vfs/file_description_impl_util.go:124-126]() |

Sources:
- [pkg/sentry/vfs/file_description_impl_util.go:50-160]()

---

# Page: Gofer Filesystem

# Gofer Filesystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g3doc/user_guide/filesystem.md](g3doc/user_guide/filesystem.md)
- [pkg/lisafs/BUILD](pkg/lisafs/BUILD)
- [pkg/lisafs/client.go](pkg/lisafs/client.go)
- [pkg/lisafs/client_file.go](pkg/lisafs/client_file.go)
- [pkg/lisafs/connection.go](pkg/lisafs/connection.go)
- [pkg/lisafs/connection_test.go](pkg/lisafs/connection_test.go)
- [pkg/lisafs/fd.go](pkg/lisafs/fd.go)
- [pkg/lisafs/handlers.go](pkg/lisafs/handlers.go)
- [pkg/lisafs/message.go](pkg/lisafs/message.go)
- [pkg/lisafs/server.go](pkg/lisafs/server.go)
- [pkg/lisafs/testsuite/testsuite.go](pkg/lisafs/testsuite/testsuite.go)
- [pkg/sentry/fsimpl/devtmpfs/BUILD](pkg/sentry/fsimpl/devtmpfs/BUILD)
- [pkg/sentry/fsimpl/devtmpfs/devtmpfs.go](pkg/sentry/fsimpl/devtmpfs/devtmpfs.go)
- [pkg/sentry/fsimpl/devtmpfs/save_restore.go](pkg/sentry/fsimpl/devtmpfs/save_restore.go)
- [pkg/sentry/fsimpl/gofer/BUILD](pkg/sentry/fsimpl/gofer/BUILD)
- [pkg/sentry/fsimpl/gofer/directfs_inode.go](pkg/sentry/fsimpl/gofer/directfs_inode.go)
- [pkg/sentry/fsimpl/gofer/directory.go](pkg/sentry/fsimpl/gofer/directory.go)
- [pkg/sentry/fsimpl/gofer/filesystem.go](pkg/sentry/fsimpl/gofer/filesystem.go)
- [pkg/sentry/fsimpl/gofer/gofer.go](pkg/sentry/fsimpl/gofer/gofer.go)
- [pkg/sentry/fsimpl/gofer/gofer_test.go](pkg/sentry/fsimpl/gofer/gofer_test.go)
- [pkg/sentry/fsimpl/gofer/handle.go](pkg/sentry/fsimpl/gofer/handle.go)
- [pkg/sentry/fsimpl/gofer/inode_impl.go](pkg/sentry/fsimpl/gofer/inode_impl.go)
- [pkg/sentry/fsimpl/gofer/lisafs_inode.go](pkg/sentry/fsimpl/gofer/lisafs_inode.go)
- [pkg/sentry/fsimpl/gofer/regular_file.go](pkg/sentry/fsimpl/gofer/regular_file.go)
- [pkg/sentry/fsimpl/gofer/revalidate.go](pkg/sentry/fsimpl/gofer/revalidate.go)
- [pkg/sentry/fsimpl/gofer/save_restore.go](pkg/sentry/fsimpl/gofer/save_restore.go)
- [pkg/sentry/fsimpl/gofer/special_file.go](pkg/sentry/fsimpl/gofer/special_file.go)
- [pkg/sentry/fsimpl/gofer/symlink.go](pkg/sentry/fsimpl/gofer/symlink.go)
- [pkg/sentry/fsimpl/gofer/time.go](pkg/sentry/fsimpl/gofer/time.go)
- [pkg/sentry/fsimpl/tmpfs/BUILD](pkg/sentry/fsimpl/tmpfs/BUILD)
- [pkg/sentry/fsimpl/tmpfs/benchmark_test.go](pkg/sentry/fsimpl/tmpfs/benchmark_test.go)
- [pkg/sentry/fsimpl/tmpfs/device_file.go](pkg/sentry/fsimpl/tmpfs/device_file.go)
- [pkg/sentry/fsimpl/tmpfs/directory.go](pkg/sentry/fsimpl/tmpfs/directory.go)
- [pkg/sentry/fsimpl/tmpfs/filesystem.go](pkg/sentry/fsimpl/tmpfs/filesystem.go)
- [pkg/sentry/fsimpl/tmpfs/named_pipe.go](pkg/sentry/fsimpl/tmpfs/named_pipe.go)
- [pkg/sentry/fsimpl/tmpfs/pipe_test.go](pkg/sentry/fsimpl/tmpfs/pipe_test.go)
- [pkg/sentry/fsimpl/tmpfs/regular_file.go](pkg/sentry/fsimpl/tmpfs/regular_file.go)
- [pkg/sentry/fsimpl/tmpfs/regular_file_test.go](pkg/sentry/fsimpl/tmpfs/regular_file_test.go)
- [pkg/sentry/fsimpl/tmpfs/socket_file.go](pkg/sentry/fsimpl/tmpfs/socket_file.go)
- [pkg/sentry/fsimpl/tmpfs/stat_test.go](pkg/sentry/fsimpl/tmpfs/stat_test.go)
- [pkg/sentry/fsimpl/tmpfs/symlink.go](pkg/sentry/fsimpl/tmpfs/symlink.go)
- [pkg/sentry/fsimpl/tmpfs/tar.go](pkg/sentry/fsimpl/tmpfs/tar.go)
- [pkg/sentry/fsimpl/tmpfs/tar_test.go](pkg/sentry/fsimpl/tmpfs/tar_test.go)
- [pkg/sentry/fsimpl/tmpfs/tmpfs.go](pkg/sentry/fsimpl/tmpfs/tmpfs.go)
- [pkg/sentry/fsimpl/tmpfs/tmpfs_test.go](pkg/sentry/fsimpl/tmpfs/tmpfs_test.go)
- [pkg/sentry/vfs/filesystem_impl_util.go](pkg/sentry/vfs/filesystem_impl_util.go)
- [pkg/sentry/vfs/pathname.go](pkg/sentry/vfs/pathname.go)
- [pkg/sentry/vfs/resolving_path.go](pkg/sentry/vfs/resolving_path.go)
- [runsc/boot/filter/config/config_main.go](runsc/boot/filter/config/config_main.go)
- [runsc/fsgofer/BUILD](runsc/fsgofer/BUILD)
- [runsc/fsgofer/extension/BUILD](runsc/fsgofer/extension/BUILD)
- [runsc/fsgofer/extension/extension.go](runsc/fsgofer/extension/extension.go)
- [runsc/fsgofer/extension/extension_test.go](runsc/fsgofer/extension/extension_test.go)
- [runsc/fsgofer/filter/BUILD](runsc/fsgofer/filter/BUILD)
- [runsc/fsgofer/filter/config.go](runsc/fsgofer/filter/config.go)
- [runsc/fsgofer/filter/filter.go](runsc/fsgofer/filter/filter.go)
- [runsc/fsgofer/filter/filter_test.go](runsc/fsgofer/filter/filter_test.go)
- [runsc/fsgofer/lisafs.go](runsc/fsgofer/lisafs.go)
- [runsc/fsgofer/lisafs_test.go](runsc/fsgofer/lisafs_test.go)
- [test/syscalls/linux/unlink.cc](test/syscalls/linux/unlink.cc)

</details>



The Gofer Filesystem is the primary mechanism that gVisor uses to provide access to host files within the sandboxed environment. It facilitates communication between the sandboxed application and the host filesystem, acting as a mediator that enforces security boundaries while providing file access capabilities.

For information about the overall virtual filesystem architecture, see [Virtual File System](4.1).

## 1. Overview and Purpose

The Gofer Filesystem implements the Virtual Filesystem (VFS) interface in gVisor, allowing sandboxed applications to access files on the host system in a controlled manner. At its core, it works through a client-server architecture:

1.  The Gofer client runs within the sandboxed environment (Sentry).
2.  The Gofer server (often just called "gofer") runs in a separate process with access to the host filesystem.
3.  Communication between them occurs through the **LISAFS** protocol (a high-performance successor to 9P).

This separation provides security by preventing the sandboxed application from directly accessing the host filesystem while still allowing mediated file operations.

Title: Gofer Architecture Overview
```mermaid
graph TD
    subgraph "Container/Sandbox (runsc)"
        App["Application"] --> SyscallI["System Call Interface"]
        SyscallI --> Sentry["Sentry Kernel"]
        Sentry --> VFS["VFS Layer"]
        VFS --> GoferClient["pkg/sentry/fsimpl/gofer"]
    end
    
    subgraph "Gofer Process"
        GoferServer["runsc/fsgofer"] --> HostFS["Host Filesystem"]
    end
    
    GoferClient <-->|"LISAFS Protocol (pkg/lisafs)"| GoferServer
```

Sources:
- [pkg/sentry/fsimpl/gofer/gofer.go:15-17]()
- [pkg/sentry/fsimpl/gofer/gofer.go:199-202]()
- [runsc/fsgofer/lisafs.go:15-17]()

## 2. Implementation Architecture

The Gofer Filesystem supports two primary operating modes:

1.  **LISAFS Mode**: A client-server approach using the LISAFS protocol.
2.  **DirectFS Mode**: A mode where the Sentry is granted direct access to certain host FDs, allowing it to bypass the gofer process for data operations (read/write) while still using the gofer for metadata/control operations.

### 2.1 Client-Server Architecture (LISAFS Mode)

In LISAFS mode, the Gofer client (`pkg/sentry/fsimpl/gofer`) communicates with the server (`runsc/fsgofer`) via RPCs defined in `pkg/lisafs`.

Title: LISAFS Request Flow
```mermaid
sequenceDiagram
    participant App as "Application"
    participant Sentry as "Sentry Kernel"
    participant Client as "gofer.Client (pkg/sentry/fsimpl/gofer)"
    participant Server as "LisafsServer (runsc/fsgofer)"
    participant HostFS as "Host FS"
    
    App->>Sentry: open("/file.txt")
    Sentry->>Client: Walk/Open RPC
    Client->>Server: lisafs.Walk / lisafs.OpenAt
    Server->>HostFS: openat(2)
    HostFS-->>Server: Host FD
    Server-->>Client: LISAFS ControlFD + Host FD (if permitted)
    Client-->>Sentry: dentry/fileDescription
    Sentry-->>App: File descriptor
```

Sources:
- [pkg/sentry/fsimpl/gofer/gofer.go:199-202]()
- [runsc/fsgofer/lisafs.go:96-113]()
- [pkg/lisafs/message.go:67-182]()

### 2.2 DirectFS Mode

DirectFS is an optimization (enabled via `moptDirectfs`) that allows the sandbox to perform more operations directly. This is typically used in conjunction with a more permissive seccomp filter for the Sentry or when the Sentry has been "donated" a directory FD that it can use with `openat(2)`.

Sources:
- [pkg/sentry/fsimpl/gofer/gofer.go:95-96]()

## 3. Core Components

### 3.1 Filesystem Type and Implementation

The `gofer.filesystem` struct manages the state of a mounted gofer instance, including its connection to the server and its internal caches.

Title: Gofer Filesystem Entities
```mermaid
classDiagram
    class FilesystemType {
        +Name() string
        +GetFilesystem(ctx, vfsObj, creds, source, opts)
    }
    
    class filesystem {
        -vfsfs vfs.Filesystem
        -client *lisafs.Client
        -root *dentry
        -iopts InternalFilesystemOptions
        -syncableDentries dentryList
        -specialFileFDs specialFDList
        +Sync(ctx) error
    }
    
    class dentry {
        -vfsd vfs.Dentry
        -inode *inode
        -parent atomic.Pointer[dentry]
        -children map[string]*dentry
        +isDir() bool
    }

    FilesystemType ..> filesystem : creates
    filesystem --> dentry : root
```

Sources:
- [pkg/sentry/fsimpl/gofer/gofer.go:183-255]()
- [pkg/sentry/fsimpl/gofer/filesystem.go:41-87]()

### 3.2 Dentry and Inode Management

Gofer uses a `dentry` to represent a path component and an `inode` to store file metadata. Unlike some other filesystems, the `inode` in gofer is often tightly coupled with the `dentry` because metadata is frequently fetched from the remote server.

Key fields in `dentry` and `inode`:
*   `dentry.children`: A map of cached child dentries [pkg/sentry/fsimpl/gofer/gofer.go:816]().
*   `inode.size`: The file size, managed with atomics for consistency [pkg/sentry/fsimpl/gofer/gofer.go:933]().
*   `inode.readFD / writeFD`: Host file descriptors used for direct I/O [pkg/sentry/fsimpl/gofer/gofer.go:954-956]().

Sources:
- [pkg/sentry/fsimpl/gofer/gofer.go:802-1035]()

### 3.3 Caching Strategy

Gofer employs multiple cache layers to mitigate RPC latency:
1.  **Dentry Cache**: A global cache of unused dentries across all gofer mounts [pkg/sentry/fsimpl/gofer/gofer.go:149-175]().
2.  **Negative Cache**: Stores information about non-existent files to avoid repeated "file not found" RPCs [pkg/sentry/fsimpl/gofer/directory.go:75-108]().
3.  **Metadata Cache**: Controls how long attributes like `stat` results are considered valid, governed by `InteropMode`.

Sources:
- [pkg/sentry/fsimpl/gofer/gofer.go:108-111]()
- [pkg/sentry/fsimpl/gofer/directory.go:75-108]()

## 4. Interoperability Modes

The behavior of the cache and metadata authority is defined by the `interop` mount option:

| Mode | Authority | Description |
| :--- | :--- | :--- |
| `InteropModeExclusive` | Client | The sandbox is the only user of the files. Metadata and data can be cached indefinitely [pkg/sentry/fsimpl/gofer/gofer.go:318-333](). |
| `InteropModeWritethrough` | Client/Server | Writes are immediate, but the client still assumes it is the primary actor for metadata [pkg/sentry/fsimpl/gofer/gofer.go:335-351](). |
| `InteropModeShared` | Server | Other processes on the host might modify files. The client must revalidate metadata frequently [pkg/sentry/fsimpl/gofer/gofer.go:353-372](). |

Sources:
- [pkg/sentry/fsimpl/gofer/gofer.go:318-372]()

## 5. The Gofer Process (fsgofer)

The gofer process (`runsc/fsgofer`) is the server-side implementation. It listens for LISAFS connections and translates them into host system calls.

### 5.1 Seccomp Filtering

To ensure the gofer process itself is sandboxed, it applies strict seccomp filters. The `allowedSyscalls` list includes necessary operations like `SYS_OPENAT`, `SYS_READ`, `SYS_WRITE`, and `SYS_FSTAT`.

Sources:
- [runsc/fsgofer/filter/config.go:26-205]()

### 5.2 LISAFS Server Implementation

The `LisafsServer` handles the RPC dispatch. It maintains a tree of `lisafs.Node` objects representing host files and provides `ControlFD` objects to the client.

Title: fsgofer Internal Components
```mermaid
classDiagram
    class LisafsServer {
        -config Config
        +Mount(c, mountNode)
    }
    
    class controlFDLisa {
        -hostFD int
        -writableHostFD Int32
        +OpenAt(flags)
        +PRead(count, offset)
    }
    
    LisafsServer --> controlFDLisa : manages
```

Sources:
- [runsc/fsgofer/lisafs.go:96-156]()
- [runsc/fsgofer/lisafs.go:201-215]()

## 6. Data Flow: Read and Write

I/O operations in Gofer follow a tiered approach:
1.  **Host FD**: If a host FD is available (donated by the gofer), the Sentry performs a direct `read(2)` or `write(2)` [pkg/sentry/fsimpl/gofer/regular_file.go:114-119]().
2.  **LISAFS RPC**: If no host FD is available, the Sentry sends a `PRead` or `PWrite` RPC to the gofer process [pkg/sentry/fsimpl/gofer/regular_file.go:118-119]().

### 6.1 Page Cache
Gofer can use the Sentry's page cache (managed by `pgalloc.MemoryFile`). When a file is read, data is copied into memory pages. Under `InteropModeExclusive`, these pages can be kept dirty and written back lazily [pkg/sentry/fsimpl/gofer/regular_file.go:82-97]().

Sources:
- [pkg/sentry/fsimpl/gofer/regular_file.go:109-169]()
- [pkg/sentry/fsimpl/gofer/regular_file.go:181-184]()

## 7. Save and Restore

Gofer supports gVisor's checkpoint/restore mechanism. During `PrepareSave`, it:
1.  Evicts non-essential cached dentries [pkg/sentry/fsimpl/gofer/save_restore.go:55-57]().
2.  Saves data for "dead" (unlinked but open) files by reading them into a buffer (`savedDeletedData`) [pkg/sentry/fsimpl/gofer/save_restore.go:116-146]().
3.  Flushes all dirty pages to the remote server [pkg/sentry/fsimpl/gofer/save_restore.go:84-86]().

Sources:
- [pkg/sentry/fsimpl/gofer/save_restore.go:48-89]()
- [pkg/sentry/fsimpl/gofer/save_restore.go:116-146]()

---

# Page: Tmpfs and In-Memory Filesystems

# Tmpfs and In-Memory Filesystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g3doc/user_guide/compatibility.md](g3doc/user_guide/compatibility.md)
- [pkg/abi/linux/splice.go](pkg/abi/linux/splice.go)
- [pkg/log/file.go](pkg/log/file.go)
- [pkg/marshal/BUILD](pkg/marshal/BUILD)
- [pkg/marshal/primitive/BUILD](pkg/marshal/primitive/BUILD)
- [pkg/sentry/devices/tpuproxy/tpuproxy.go](pkg/sentry/devices/tpuproxy/tpuproxy.go)
- [pkg/sentry/fsimpl/devpts/devpts.go](pkg/sentry/fsimpl/devpts/devpts.go)
- [pkg/sentry/fsimpl/gofer/BUILD](pkg/sentry/fsimpl/gofer/BUILD)
- [pkg/sentry/fsimpl/gofer/directory.go](pkg/sentry/fsimpl/gofer/directory.go)
- [pkg/sentry/fsimpl/gofer/filesystem.go](pkg/sentry/fsimpl/gofer/filesystem.go)
- [pkg/sentry/fsimpl/gofer/gofer.go](pkg/sentry/fsimpl/gofer/gofer.go)
- [pkg/sentry/fsimpl/gofer/gofer_test.go](pkg/sentry/fsimpl/gofer/gofer_test.go)
- [pkg/sentry/fsimpl/gofer/handle.go](pkg/sentry/fsimpl/gofer/handle.go)
- [pkg/sentry/fsimpl/gofer/regular_file.go](pkg/sentry/fsimpl/gofer/regular_file.go)
- [pkg/sentry/fsimpl/gofer/revalidate.go](pkg/sentry/fsimpl/gofer/revalidate.go)
- [pkg/sentry/fsimpl/gofer/save_restore.go](pkg/sentry/fsimpl/gofer/save_restore.go)
- [pkg/sentry/fsimpl/gofer/special_file.go](pkg/sentry/fsimpl/gofer/special_file.go)
- [pkg/sentry/fsimpl/gofer/symlink.go](pkg/sentry/fsimpl/gofer/symlink.go)
- [pkg/sentry/fsimpl/host/BUILD](pkg/sentry/fsimpl/host/BUILD)
- [pkg/sentry/fsimpl/host/host.go](pkg/sentry/fsimpl/host/host.go)
- [pkg/sentry/fsimpl/host/util.go](pkg/sentry/fsimpl/host/util.go)
- [pkg/sentry/fsimpl/host/util_unsafe.go](pkg/sentry/fsimpl/host/util_unsafe.go)
- [pkg/sentry/fsimpl/kernfs/kernfs_test.go](pkg/sentry/fsimpl/kernfs/kernfs_test.go)
- [pkg/sentry/fsimpl/pipefs/pipefs.go](pkg/sentry/fsimpl/pipefs/pipefs.go)
- [pkg/sentry/fsimpl/sockfs/sockfs.go](pkg/sentry/fsimpl/sockfs/sockfs.go)
- [pkg/sentry/fsimpl/sys/BUILD](pkg/sentry/fsimpl/sys/BUILD)
- [pkg/sentry/fsimpl/sys/pci.go](pkg/sentry/fsimpl/sys/pci.go)
- [pkg/sentry/fsimpl/sys/save_restore.go](pkg/sentry/fsimpl/sys/save_restore.go)
- [pkg/sentry/fsimpl/sys/sys.go](pkg/sentry/fsimpl/sys/sys.go)
- [pkg/sentry/fsimpl/sys/sys_integration_test.go](pkg/sentry/fsimpl/sys/sys_integration_test.go)
- [pkg/sentry/fsimpl/sys/sys_test.go](pkg/sentry/fsimpl/sys/sys_test.go)
- [pkg/sentry/fsimpl/testutil/testutil.go](pkg/sentry/fsimpl/testutil/testutil.go)
- [pkg/sentry/fsimpl/tmpfs/BUILD](pkg/sentry/fsimpl/tmpfs/BUILD)
- [pkg/sentry/fsimpl/tmpfs/device_file.go](pkg/sentry/fsimpl/tmpfs/device_file.go)
- [pkg/sentry/fsimpl/tmpfs/directory.go](pkg/sentry/fsimpl/tmpfs/directory.go)
- [pkg/sentry/fsimpl/tmpfs/filesystem.go](pkg/sentry/fsimpl/tmpfs/filesystem.go)
- [pkg/sentry/fsimpl/tmpfs/named_pipe.go](pkg/sentry/fsimpl/tmpfs/named_pipe.go)
- [pkg/sentry/fsimpl/tmpfs/regular_file.go](pkg/sentry/fsimpl/tmpfs/regular_file.go)
- [pkg/sentry/fsimpl/tmpfs/socket_file.go](pkg/sentry/fsimpl/tmpfs/socket_file.go)
- [pkg/sentry/fsimpl/tmpfs/symlink.go](pkg/sentry/fsimpl/tmpfs/symlink.go)
- [pkg/sentry/fsimpl/tmpfs/tar.go](pkg/sentry/fsimpl/tmpfs/tar.go)
- [pkg/sentry/fsimpl/tmpfs/tar_test.go](pkg/sentry/fsimpl/tmpfs/tar_test.go)
- [pkg/sentry/fsimpl/tmpfs/tmpfs.go](pkg/sentry/fsimpl/tmpfs/tmpfs.go)
- [pkg/sentry/fsimpl/tmpfs/tmpfs_test.go](pkg/sentry/fsimpl/tmpfs/tmpfs_test.go)
- [pkg/sentry/kernel/pipe/BUILD](pkg/sentry/kernel/pipe/BUILD)
- [pkg/sentry/kernel/pipe/pipe.go](pkg/sentry/kernel/pipe/pipe.go)
- [pkg/sentry/kernel/pipe/pipe_util.go](pkg/sentry/kernel/pipe/pipe_util.go)
- [pkg/sentry/kernel/pipe/vfs.go](pkg/sentry/kernel/pipe/vfs.go)
- [pkg/sentry/syscalls/linux/sys_splice.go](pkg/sentry/syscalls/linux/sys_splice.go)
- [pkg/sentry/vfs/filesystem_impl_util.go](pkg/sentry/vfs/filesystem_impl_util.go)
- [pkg/sentry/vfs/pathname.go](pkg/sentry/vfs/pathname.go)
- [pkg/sentry/vfs/resolving_path.go](pkg/sentry/vfs/resolving_path.go)
- [pkg/shim/v1/runsccmd/utils.go](pkg/shim/v1/runsccmd/utils.go)
- [pkg/usermem/BUILD](pkg/usermem/BUILD)
- [pkg/usermem/marshal.go](pkg/usermem/marshal.go)
- [test/syscalls/linux/sendfile.cc](test/syscalls/linux/sendfile.cc)
- [test/syscalls/linux/splice.cc](test/syscalls/linux/splice.cc)
- [test/syscalls/linux/unlink.cc](test/syscalls/linux/unlink.cc)
- [website/cmd/syscalldocs/main.go](website/cmd/syscalldocs/main.go)

</details>



## Purpose and Scope

This document describes gVisor's tmpfs implementation, a fully in-memory filesystem where all data is stored in RAM. Tmpfs provides fast, volatile storage that persists only for the lifetime of the sandbox. This page covers implementation details for tmpfs, memory management, and related RAM-backed storage mechanisms like pipefs, sockfs, and the host filesystem integration.

For information about remote filesystems that proxy to host storage, see [Gofer Filesystem](#4.2). For the overall VFS abstraction layer, see [VFS Core and Mount Management](#4.1).

## Overview

Tmpfs is gVisor's implementation of a RAM-backed filesystem, analogous to Linux's tmpfs/shmem. Unlike the gofer filesystem which communicates with a remote server over 9P/Lisafs, tmpfs operates entirely within the Sentry's memory space. All file data and metadata are stored in allocated memory pages, making it very fast but volatile.

### System Architecture and Code Entities

```mermaid
graph TB
    subgraph "Application"
        App["Application<br/>syscall interface"]
    end
    
    subgraph "VFS Layer"
        VFS["vfs.VirtualFilesystem<br/>Mount management"]
        Dentry["vfs.Dentry<br/>Path resolution"]
    end
    
    subgraph "Tmpfs Implementation"
        FS["tmpfs.filesystem<br/>Filesystem instance"]
        Inode["tmpfs.inode<br/>File metadata"]
        
        subgraph "File Type Implementations"
            RegFile["tmpfs.regularFile<br/>RAM-backed file data"]
            Dir["tmpfs.directory<br/>Directory entries"]
            Symlink["tmpfs.symlink<br/>Link target"]
            Pipe["tmpfs.namedPipe<br/>FIFO"]
            Socket["tmpfs.socketFile<br/>Unix socket"]
            Device["tmpfs.deviceFile<br/>Device node"]
        end
    end
    
    subgraph "Memory Backend"
        MemFile["pgalloc.MemoryFile<br/>Page allocation"]
        FileRangeSet["fsutil.FileRangeSet<br/>Offset to page mapping"]
    end
    
    App --> VFS
    VFS --> FS
    FS --> Inode
    Inode --> RegFile
    Inode --> Dir
    Inode --> Symlink
    Inode --> Pipe
    Inode --> Socket
    Inode --> Device
    
    RegFile --> FileRangeSet
    FileRangeSet --> MemFile
    
    style FS stroke-width:3px
    style RegFile stroke-width:2px
    style MemFile stroke-width:2px
```

**Sources:** [pkg/sentry/fsimpl/tmpfs/tmpfs.go:15-30](), [pkg/sentry/fsimpl/tmpfs/tmpfs.go:65-115](), [pkg/sentry/fsimpl/tmpfs/regular_file.go:43-102]()

## Core Data Structures

### Filesystem Structure

The `tmpfs.filesystem` struct represents a tmpfs mount instance and manages the entire filesystem state. It maintains atomic counters for resource usage to enforce limits set during mount.

| Field | Type | Purpose |
|-------|------|---------|
| `vfsfs` | `vfs.Filesystem` | VFS integration |
| `mf` | `*pgalloc.MemoryFile` | Memory allocator for file data [pkg/sentry/fsimpl/tmpfs/tmpfs.go:84]() |
| `clock` | `ktime.Clock` | Timestamp source |
| `devMinor` | `uint32` | Filesystem device number |
| `root` | `*dentry` | Root directory dentry |
| `mu` | `filesystemRWMutex` | Serializes dentry tree changes [pkg/sentry/fsimpl/tmpfs/tmpfs.go:101]() |
| `nextInoMinusOne` | `atomicbitops.Uint64` | Inode number allocator |
| `maxSizeInPages` | `uint64` | Size limit in pages |
| `pagesUsed` | `atomicbitops.Uint64` | Current page usage tracking [pkg/sentry/fsimpl/tmpfs/tmpfs.go:123]() |
| `usage` | `usage.MemoryKind` | Memory accounting category |

**Sources:** [pkg/sentry/fsimpl/tmpfs/tmpfs.go:79-134](), [pkg/sentry/fsimpl/tmpfs/filesystem.go:42-45]()

### Inode Structure

The `tmpfs.inode` represents a filesystem object and contains all metadata. It uses an `impl` field to point to type-specific behavior (e.g., `regularFile`, `directory`). The inode lifecycle is managed via reference counting.

```mermaid
graph LR
    subgraph "tmpfs.inode"
        Inode["inode struct"]
        Impl["impl any"]
    end
    
    subgraph "Implementations"
        RF["tmpfs.regularFile"]
        DIR["tmpfs.directory"]
        SYM["tmpfs.symlink"]
        NP["tmpfs.namedPipe"]
    end
    
    Inode --> Impl
    Impl --> RF
    Impl --> DIR
    Impl --> SYM
    Impl --> NP
```

**Sources:** [pkg/sentry/fsimpl/tmpfs/tmpfs.go:484-521](), [pkg/sentry/fsimpl/tmpfs/BUILD:33-42]()

## Memory Management

### Page Accounting and Storage

Tmpfs tracks memory usage to enforce size limits, defaulting to 50% of physical RAM if not specified [pkg/sentry/fsimpl/tmpfs/tmpfs.go:201-205]().

- **Allocation**: When a file grows via `write` or `truncate`, `accountPages` is called to check against `maxSizeInPages` [pkg/sentry/fsimpl/tmpfs/tmpfs.go:789-800]().
- **Deallocation**: When files are truncated or deleted, `unaccountPages` is called to release the quota [pkg/sentry/fsimpl/tmpfs/tmpfs.go:802-804]().
- **Data Mapping**: `tmpfs.regularFile` uses `fsutil.FileRangeSet` to map file offsets to offsets within the `pgalloc.MemoryFile` [pkg/sentry/fsimpl/tmpfs/regular_file.go:72-77]().
- **Truncation**: The `truncate` method on `regularFile` manages growing or shrinking the underlying `FileRangeSet` and handles file seals like `F_SEAL_GROW` or `F_SEAL_SHRINK` [pkg/sentry/fsimpl/tmpfs/regular_file.go:184-216]().

**Sources:** [pkg/sentry/fsimpl/tmpfs/tmpfs.go:102-108](), [pkg/sentry/fsimpl/tmpfs/regular_file.go:43-102](), [pkg/sentry/fsimpl/tmpfs/regular_file.go:184-216]()

## Special Filesystems and File Types

### Pipefs and Pipes

gVisor implements pipes via a dedicated `pipe` package and a `pipefs` filesystem.
- **Pipe Structure**: A `pipe.Pipe` manages a circular buffer and synchronization between readers and writers [pkg/sentry/kernel/pipe/pipe.go:110-160]().
- **Capacity**: Default size is 16 pages [pkg/sentry/kernel/pipe/pipe.go:41](), with a maximum of 1MB [pkg/sentry/kernel/pipe/pipe.go:37]().
- **Splice/Tee**: The `Splice` syscall allows moving data between pipes and other file descriptions without copying to userspace [pkg/sentry/syscalls/linux/sys_splice.go:34-179]().

### Host Filesystem (hostfs)

The `host` filesystem implementation allows the sandbox to use file descriptors donated from the host.
- **Inode**: The `host.inode` wraps a host file descriptor (`hostFD`) [pkg/sentry/fsimpl/host/host.go:118]().
- **Epoll**: It detects if the host FD is epollable to support asynchronous I/O readiness via `fdnotifier` [pkg/sentry/fsimpl/host/host.go:80-94]().
- **Virtual Owner**: It can override host UID/GID/Mode metadata using a `virtualOwner` struct to provide consistent identity within the sandbox [pkg/sentry/fsimpl/host/host.go:54-66]().

### Sockfs and Sysfs

- **Sockfs**: Provides a synthetic filesystem for sockets created via the `socket(2)` syscall [pkg/sentry/fsimpl/sockfs/sockfs.go:1-30]().
- **Sysfs**: Implements `sysfs` using `kernfs` as a base. It mirrors host hardware information like PCI devices and IOMMU groups if enabled [pkg/sentry/fsimpl/sys/sys.go:135-178]().

**Sources:** [pkg/sentry/fsimpl/host/host.go:99-196](), [pkg/sentry/fsimpl/sys/sys.go:88-203](), [pkg/sentry/fsimpl/sockfs/sockfs.go:1-30]()

## Gofer Implementation Details

The Gofer implementation (9P/Lisafs) also handles RAM-backed constructs for performance and compatibility:
- **Dentry Cache**: A global `dentryCache` limits the number of cached dentries across all gofer clients [pkg/sentry/fsimpl/gofer/gofer.go:149-175]().
- **Special Files**: `specialFileFD` handles pipes, sockets, and device files, using per-FD handles instead of shared dentry handles [pkg/sentry/fsimpl/gofer/special_file.go:37-88]().
- **Negative Caching**: To speed up resolution, `dentry.cacheNegativeLookupLocked` caches the absence of files, limited by `maxCachedNegativeChildren` [pkg/sentry/fsimpl/gofer/directory.go:75-108]().

**Sources:** [pkg/sentry/fsimpl/gofer/gofer.go:149-175](), [pkg/sentry/fsimpl/gofer/special_file.go:37-88](), [pkg/sentry/fsimpl/gofer/directory.go:75-108]()

## Data Flow: Splice and Sendfile

The `splice(2)` and `sendfile(2)` system calls are optimized to transfer data between file descriptions.

```mermaid
graph TD
    subgraph "Syscall Layer"
        Splice["Splice Syscall"]
        Tee["Tee Syscall"]
    end
    
    subgraph "Pipe Implementation"
        PipeSplice["pipe.Splice<br/>Moves data between two pipes"]
        NonPipeSplice["pipe.VFSPipeFD.SpliceToNonPipe<br/>Moves data from pipe to file"]
    end
    
    subgraph "VFS File Descriptions"
        InFD["In FileDescription"]
        OutFD["Out FileDescription"]
    end

    Splice --> InFD
    Splice --> OutFD
    InFD --> PipeSplice
    OutFD --> PipeSplice
    InFD --> NonPipeSplice
```

**Sources:** [pkg/sentry/syscalls/linux/sys_splice.go:133-154](), [pkg/sentry/kernel/pipe/vfs.go:1-50]()

## Save and Restore

Tmpfs and Gofer both implement complex save/restore logic:
- **Tmpfs**: Saves the `FileRangeSet` and the contents of the `MemoryFile`. During restore, the `MemoryFile` is re-mapped [pkg/sentry/fsimpl/tmpfs/tmpfs.go:73-84]().
- **Gofer**: Evicts all non-essential cached dentries during `PrepareSave` [pkg/sentry/fsimpl/gofer/save_restore.go:48-57](). It buffers pipe data into `specialFileFD.buf` so it's available after restore [pkg/sentry/fsimpl/gofer/save_restore.go:94-114]().
- **Deleted Files**: Gofer handles "deleted-but-open" files by reading their entire contents into `savedDeletedData` during the save phase [pkg/sentry/fsimpl/gofer/save_restore.go:151-178]().

**Sources:** [pkg/sentry/fsimpl/tmpfs/tmpfs.go:73-84](), [pkg/sentry/fsimpl/gofer/save_restore.go:48-178]()

---

# Page: Special Filesystems

# Special Filesystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/abi/linux/fuse.go](pkg/abi/linux/fuse.go)
- [pkg/abi/linux/ioctl.go](pkg/abi/linux/ioctl.go)
- [pkg/abi/linux/tty.go](pkg/abi/linux/tty.go)
- [pkg/log/file.go](pkg/log/file.go)
- [pkg/sentry/devices/tpuproxy/tpuproxy.go](pkg/sentry/devices/tpuproxy/tpuproxy.go)
- [pkg/sentry/fsimpl/cgroupfs/BUILD](pkg/sentry/fsimpl/cgroupfs/BUILD)
- [pkg/sentry/fsimpl/cgroupfs/base.go](pkg/sentry/fsimpl/cgroupfs/base.go)
- [pkg/sentry/fsimpl/cgroupfs/cgroupfs.go](pkg/sentry/fsimpl/cgroupfs/cgroupfs.go)
- [pkg/sentry/fsimpl/cgroupfs/cpu.go](pkg/sentry/fsimpl/cgroupfs/cpu.go)
- [pkg/sentry/fsimpl/cgroupfs/cpuacct.go](pkg/sentry/fsimpl/cgroupfs/cpuacct.go)
- [pkg/sentry/fsimpl/cgroupfs/cpuset.go](pkg/sentry/fsimpl/cgroupfs/cpuset.go)
- [pkg/sentry/fsimpl/cgroupfs/job.go](pkg/sentry/fsimpl/cgroupfs/job.go)
- [pkg/sentry/fsimpl/cgroupfs/memory.go](pkg/sentry/fsimpl/cgroupfs/memory.go)
- [pkg/sentry/fsimpl/cgroupfs/pids.go](pkg/sentry/fsimpl/cgroupfs/pids.go)
- [pkg/sentry/fsimpl/devpts/BUILD](pkg/sentry/fsimpl/devpts/BUILD)
- [pkg/sentry/fsimpl/devpts/devpts.go](pkg/sentry/fsimpl/devpts/devpts.go)
- [pkg/sentry/fsimpl/devpts/devpts_test.go](pkg/sentry/fsimpl/devpts/devpts_test.go)
- [pkg/sentry/fsimpl/devpts/line_discipline.go](pkg/sentry/fsimpl/devpts/line_discipline.go)
- [pkg/sentry/fsimpl/devpts/master.go](pkg/sentry/fsimpl/devpts/master.go)
- [pkg/sentry/fsimpl/devpts/queue.go](pkg/sentry/fsimpl/devpts/queue.go)
- [pkg/sentry/fsimpl/devpts/replica.go](pkg/sentry/fsimpl/devpts/replica.go)
- [pkg/sentry/fsimpl/devpts/terminal.go](pkg/sentry/fsimpl/devpts/terminal.go)
- [pkg/sentry/fsimpl/fuse/BUILD](pkg/sentry/fsimpl/fuse/BUILD)
- [pkg/sentry/fsimpl/fuse/connection.go](pkg/sentry/fsimpl/fuse/connection.go)
- [pkg/sentry/fsimpl/fuse/connection_control.go](pkg/sentry/fsimpl/fuse/connection_control.go)
- [pkg/sentry/fsimpl/fuse/connection_test.go](pkg/sentry/fsimpl/fuse/connection_test.go)
- [pkg/sentry/fsimpl/fuse/dev.go](pkg/sentry/fsimpl/fuse/dev.go)
- [pkg/sentry/fsimpl/fuse/dev_test.go](pkg/sentry/fsimpl/fuse/dev_test.go)
- [pkg/sentry/fsimpl/fuse/directory.go](pkg/sentry/fsimpl/fuse/directory.go)
- [pkg/sentry/fsimpl/fuse/file.go](pkg/sentry/fsimpl/fuse/file.go)
- [pkg/sentry/fsimpl/fuse/fusefs.go](pkg/sentry/fsimpl/fuse/fusefs.go)
- [pkg/sentry/fsimpl/fuse/inode.go](pkg/sentry/fsimpl/fuse/inode.go)
- [pkg/sentry/fsimpl/fuse/read_write.go](pkg/sentry/fsimpl/fuse/read_write.go)
- [pkg/sentry/fsimpl/fuse/regular_file.go](pkg/sentry/fsimpl/fuse/regular_file.go)
- [pkg/sentry/fsimpl/fuse/request_response.go](pkg/sentry/fsimpl/fuse/request_response.go)
- [pkg/sentry/fsimpl/fuse/utils_test.go](pkg/sentry/fsimpl/fuse/utils_test.go)
- [pkg/sentry/fsimpl/host/BUILD](pkg/sentry/fsimpl/host/BUILD)
- [pkg/sentry/fsimpl/host/host.go](pkg/sentry/fsimpl/host/host.go)
- [pkg/sentry/fsimpl/host/tty.go](pkg/sentry/fsimpl/host/tty.go)
- [pkg/sentry/fsimpl/host/util.go](pkg/sentry/fsimpl/host/util.go)
- [pkg/sentry/fsimpl/host/util_unsafe.go](pkg/sentry/fsimpl/host/util_unsafe.go)
- [pkg/sentry/fsimpl/kernfs/dynamic_bytes_file.go](pkg/sentry/fsimpl/kernfs/dynamic_bytes_file.go)
- [pkg/sentry/fsimpl/kernfs/fd_impl_util.go](pkg/sentry/fsimpl/kernfs/fd_impl_util.go)
- [pkg/sentry/fsimpl/kernfs/filesystem.go](pkg/sentry/fsimpl/kernfs/filesystem.go)
- [pkg/sentry/fsimpl/kernfs/inode_impl_util.go](pkg/sentry/fsimpl/kernfs/inode_impl_util.go)
- [pkg/sentry/fsimpl/kernfs/kernfs.go](pkg/sentry/fsimpl/kernfs/kernfs.go)
- [pkg/sentry/fsimpl/kernfs/kernfs_test.go](pkg/sentry/fsimpl/kernfs/kernfs_test.go)
- [pkg/sentry/fsimpl/kernfs/symlink.go](pkg/sentry/fsimpl/kernfs/symlink.go)
- [pkg/sentry/fsimpl/pipefs/pipefs.go](pkg/sentry/fsimpl/pipefs/pipefs.go)
- [pkg/sentry/fsimpl/proc/BUILD](pkg/sentry/fsimpl/proc/BUILD)
- [pkg/sentry/fsimpl/proc/filesystem.go](pkg/sentry/fsimpl/proc/filesystem.go)
- [pkg/sentry/fsimpl/proc/subtasks.go](pkg/sentry/fsimpl/proc/subtasks.go)
- [pkg/sentry/fsimpl/proc/task.go](pkg/sentry/fsimpl/proc/task.go)
- [pkg/sentry/fsimpl/proc/task_fds.go](pkg/sentry/fsimpl/proc/task_fds.go)
- [pkg/sentry/fsimpl/proc/task_files.go](pkg/sentry/fsimpl/proc/task_files.go)
- [pkg/sentry/fsimpl/proc/tasks.go](pkg/sentry/fsimpl/proc/tasks.go)
- [pkg/sentry/fsimpl/proc/tasks_files.go](pkg/sentry/fsimpl/proc/tasks_files.go)
- [pkg/sentry/fsimpl/proc/tasks_sys.go](pkg/sentry/fsimpl/proc/tasks_sys.go)
- [pkg/sentry/fsimpl/proc/tasks_test.go](pkg/sentry/fsimpl/proc/tasks_test.go)
- [pkg/sentry/fsimpl/sockfs/sockfs.go](pkg/sentry/fsimpl/sockfs/sockfs.go)
- [pkg/sentry/fsimpl/sys/BUILD](pkg/sentry/fsimpl/sys/BUILD)
- [pkg/sentry/fsimpl/sys/pci.go](pkg/sentry/fsimpl/sys/pci.go)
- [pkg/sentry/fsimpl/sys/save_restore.go](pkg/sentry/fsimpl/sys/save_restore.go)
- [pkg/sentry/fsimpl/sys/sys.go](pkg/sentry/fsimpl/sys/sys.go)
- [pkg/sentry/fsimpl/sys/sys_integration_test.go](pkg/sentry/fsimpl/sys/sys_integration_test.go)
- [pkg/sentry/fsimpl/sys/sys_test.go](pkg/sentry/fsimpl/sys/sys_test.go)
- [pkg/sentry/fsimpl/testutil/testutil.go](pkg/sentry/fsimpl/testutil/testutil.go)
- [pkg/sentry/kernel/cgroup.go](pkg/sentry/kernel/cgroup.go)
- [pkg/sentry/kernel/task_cgroup.go](pkg/sentry/kernel/task_cgroup.go)
- [pkg/sentry/kernel/tty.go](pkg/sentry/kernel/tty.go)
- [pkg/shim/v1/runsccmd/utils.go](pkg/shim/v1/runsccmd/utils.go)
- [test/syscalls/linux/cgroup.cc](test/syscalls/linux/cgroup.cc)
- [test/syscalls/linux/host_pty.cc](test/syscalls/linux/host_pty.cc)
- [test/syscalls/linux/proc.cc](test/syscalls/linux/proc.cc)
- [test/syscalls/linux/pty.cc](test/syscalls/linux/pty.cc)
- [test/syscalls/linux/pty_root.cc](test/syscalls/linux/pty_root.cc)
- [test/util/cgroup_util.cc](test/util/cgroup_util.cc)
- [test/util/cgroup_util.h](test/util/cgroup_util.h)
- [test/util/pty_util.cc](test/util/pty_util.cc)
- [test/util/pty_util.h](test/util/pty_util.h)

</details>



## Purpose and Scope

This page documents special filesystem implementations in gVisor, including synthetic files (pipes, sockets), pseudo-filesystems (procfs, sysfs, devfs, cgroupfs), and complex filesystem features like FUSE. These filesystems provide Linux-compatible interfaces for system information, device access, and inter-process communication.

For general filesystem abstractions and mount management, see [VFS Core and Mount Management](#4.1).

## Kernfs: The Foundation for Synthetic Filesystems

`kernfs` provides the tools to implement inode-based filesystems within the Sentry. It serves as the base for many pseudo-filesystems like `procfs` and `sysfs`.

### Core Architecture

Kernfs separates path-based filesystem operations from specific node implementations through an `Inode` interface. It manages a dentry tree where dentries and inodes have independent lifetimes and reference counts [pkg/sentry/fsimpl/kernfs/kernfs.go:30-41]().

```mermaid
graph TD
    subgraph "Kernfs Core Entities"
        FS["Filesystem<br/>(kernfs.Filesystem)"]
        Dentry["Dentry<br/>(kernfs.Dentry)"]
        Inode["Inode<br/>(kernfs.Inode)"]
    end

    subgraph "Synchronization"
        FSMu["Filesystem.mu<br/>(RWMutex)"]
        DirMu["Dentry.dirMu<br/>(Mutex)"]
    end

    FS --> Dentry
    Dentry --> Inode
    Dentry -- "parent" --> Dentry
    
    FSMu -- "Protects dentry tree" --> Dentry
    DirMu -- "Protects children map" --> Dentry
```
**Diagram: Kernfs Entity Relationships**

Sources: [pkg/sentry/fsimpl/kernfs/kernfs.go:15-59](), [pkg/sentry/fsimpl/kernfs/kernfs.go:81-138]()

### Implementation Utilities

Kernfs provides various utility types that concrete filesystems embed to provide standard behavior:
*   **`InodeAttrs`**: Manages standard metadata like UID, GID, mode, and timestamps [pkg/sentry/fsimpl/kernfs/inode_impl_util.go:176-190]().
*   **`InodeNotDirectory` / `InodeNotSymlink`**: Provide no-op or error-returning implementations for types that don't support specific operations [pkg/sentry/fsimpl/kernfs/inode_impl_util.go:93-167]().
*   **`DynamicBytesFile`**: Base for files whose content is generated dynamically on read, common in `procfs` [pkg/sentry/fsimpl/kernfs/dynamic_bytes_file.go:34-45]().

Sources: [pkg/sentry/fsimpl/kernfs/inode_impl_util.go:1-190](), [pkg/sentry/fsimpl/kernfs/kernfs.go:24-28]()

## ProcFS (Process Filesystem)

ProcFS provides Linux-compatible `/proc` emulation. In gVisor, it is heavily integrated with the kernel's `Task` and `MemoryManager` structures to expose live process state.

### Task Inodes

The `/proc/[pid]` directories are represented by `taskInode`. These inodes are dynamic; they remain valid only as long as the underlying `Task` is alive [pkg/sentry/fsimpl/proc/task.go:34-52]().

```mermaid
graph TB
    subgraph "ProcFS Hierarchy"
        PIDDir["taskInode<br/>/proc/[pid]"]
        
        subgraph "Dynamic Files"
            Cmdline["cmdlineData<br/>pkg/sentry/fsimpl/proc/task_files.go"]
            Maps["mmFile (maps)<br/>pkg/sentry/fsimpl/proc/task.go"]
            Status["statusInode<br/>pkg/sentry/fsimpl/proc/task.go"]
        end
    end

    Task["kernel.Task<br/>pkg/sentry/kernel/task.go"]
    MM["mm.MemoryManager<br/>pkg/sentry/mm/mm.go"]

    PIDDir --> Task
    Cmdline -- "Reads Argv" --> MM
    Maps -- "Reads VMAs" --> MM
    Status -- "Reads Task State" --> Task
```
**Diagram: ProcFS Task Data Flow**

Sources: [pkg/sentry/fsimpl/proc/task.go:34-121](), [pkg/sentry/fsimpl/proc/task_files.go:227-231]()

### Dynamic Data Generation

Files like `/proc/[pid]/cmdline` or `/proc/[pid]/environ` are generated by reading directly from the sandboxed process's memory space using the `MemoryManager` [pkg/sentry/fsimpl/proc/task_files.go:145-222]().

Sources: [pkg/sentry/fsimpl/proc/task_files.go:49-71](), [pkg/sentry/fsimpl/proc/task_files.go:145-222]()

## SysFS (System Filesystem)

SysFS exposes kernel and device information. gVisor's implementation focuses on providing enough information for runtimes and hardware accelerators (like GPUs/TPUs) to function.

### Hardware Acceleration Support

If `EnableTPUProxyPaths` is set, SysFS mirrors host device paths for PCI devices, IOMMU groups, and accelerator classes [pkg/sentry/fsimpl/sys/sys.go:138-178]().

| Feature | Implementation Path | Source |
| :--- | :--- | :--- |
| **CPU Info** | `/sys/devices/system/cpu` | [pkg/sentry/fsimpl/sys/sys.go:128]() |
| **PCI Devices** | `/sys/bus/pci/devices` | [pkg/sentry/fsimpl/sys/sys.go:169]() |
| **IOMMU Groups** | `/sys/kernel/iommu_groups` | [pkg/sentry/fsimpl/sys/sys.go:177]() |
| **DMI/Product** | `/sys/class/dmi/id` | [pkg/sentry/fsimpl/sys/sys.go:183]() |

Sources: [pkg/sentry/fsimpl/sys/sys.go:88-205](), [pkg/sentry/fsimpl/sys/sys.go:56-65]()

## DevPts and Pseudo-Terminals (PTY)

gVisor implements Unix98 pseudo-terminals via `devpts`. This involves a master/replica pair where data written to one is available to the other, subject to line discipline processing [test/syscalls/linux/pty.cc:70-75]().

### PTY Components

1.  **Master (`/dev/ptmx`)**: Opening this creates a new terminal and returns a master file description [pkg/sentry/fsimpl/devpts/master.go:42-50]().
2.  **Replica (`/dev/pts/N`)**: Created automatically in the `devpts` filesystem when a master is opened [pkg/sentry/fsimpl/devpts/devpts.go:25-35]().
3.  **Terminal**: The central object holding state, including `termios` settings and the `LineDiscipline` [pkg/sentry/fsimpl/devpts/terminal.go:30-50]().

Sources: [pkg/sentry/fsimpl/devpts/devpts.go:25-35](), [pkg/sentry/fsimpl/devpts/terminal.go:30-50](), [test/syscalls/linux/pty.cc:107-132]()

## Cgroupfs (Control Groups)

gVisor supports both cgroup v1 and v2. The implementation allows mounting different controllers (cpu, memory, pids, etc.) into the sandbox [test/syscalls/linux/cgroup.cc:57-59]().

*   **Registration**: Controllers are registered in a `CgroupRegistry` [pkg/sentry/fsimpl/sys/sys.go:119-121]().
*   **Mounting**: The launcher or the sandbox can mount cgroupfs hierarchies [test/syscalls/linux/cgroup.cc:99-106]().

Sources: [test/syscalls/linux/cgroup.cc:99-152](), [pkg/sentry/fsimpl/sys/sys.go:119-121]()

## FUSE (Filesystem in Userspace)

gVisor provides a FUSE implementation that allows a userspace daemon (inside the sandbox) to provide the backend for a filesystem mount.

### Connection and Device

FUSE communication happens over `/dev/fuse`. A daemon opens this device and reads requests from the Sentry, then writes responses back [pkg/sentry/fsimpl/fuse/dev.go:52-68]().

```mermaid
graph LR
    subgraph "Sentry (Kernel Space)"
        VFS["VFS Layer"]
        FUSEFS["fuse.filesystem"]
        Conn["fuse.connection"]
    end

    subgraph "FUSE Daemon (User Space)"
        DevFuse["/dev/fuse"]
        Daemon["Daemon Process"]
    end

    VFS -- "Path Op" --> FUSEFS
    FUSEFS -- "Request" --> Conn
    Conn -- "Read()" --> DevFuse
    DevFuse -- "syscall" --> Daemon
    Daemon -- "Write()" --> DevFuse
    DevFuse -- "Response" --> Conn
    Conn -- "Complete" --> FUSEFS
```
**Diagram: FUSE Communication Pipeline**

Sources: [pkg/sentry/fsimpl/fuse/dev.go:115-146](), [pkg/sentry/fsimpl/fuse/fusefs.go:86-99](), [pkg/abi/linux/fuse.go:96-141]()

### Key FUSE Structs

*   **`FUSEHeaderIn`**: The header for every request sent to the daemon [pkg/abi/linux/fuse.go:96-120]().
*   **`FUSEHeaderOut`**: The header for every response received from the daemon [pkg/abi/linux/fuse.go:131-141]().
*   **`FUSEInitIn` / `FUSEInitOut`**: Used during the initial handshake to negotiate protocol versions (gVisor targets 7.31) [pkg/abi/linux/fuse.go:171-249]().

Sources: [pkg/abi/linux/fuse.go:1-249](), [pkg/sentry/fsimpl/fuse/fusefs.go:149-156]()

## Host Filesystem

The `host` filesystem implementation allows the Sentry to import host file descriptors directly into the sandboxed VFS. This is used for donating FDs from the Gofer or the launcher [pkg/sentry/fsimpl/host/host.go:15-17]().

*   **`inode`**: Implements `kernfs.Inode` for a donated host FD. It tracks whether the FD is seekable or epollable [pkg/sentry/fsimpl/host/host.go:99-196]().
*   **TTY Support**: If the host FD is a terminal, it integrates with `kernel.TTY` to handle termios and window size changes [pkg/sentry/fsimpl/host/host.go:189-196]().

Sources: [pkg/sentry/fsimpl/host/host.go:99-213]()

---

# Page: Networking Stack

# Networking Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/sentry/socket/netstack/netstack.go](pkg/sentry/socket/netstack/netstack.go)
- [pkg/tcpip/checker/checker.go](pkg/tcpip/checker/checker.go)
- [pkg/tcpip/network/arp/arp.go](pkg/tcpip/network/arp/arp.go)
- [pkg/tcpip/network/arp/arp_test.go](pkg/tcpip/network/arp/arp_test.go)
- [pkg/tcpip/network/ip_test.go](pkg/tcpip/network/ip_test.go)
- [pkg/tcpip/network/ipv4/BUILD](pkg/tcpip/network/ipv4/BUILD)
- [pkg/tcpip/network/ipv4/icmp.go](pkg/tcpip/network/ipv4/icmp.go)
- [pkg/tcpip/network/ipv4/ipv4.go](pkg/tcpip/network/ipv4/ipv4.go)
- [pkg/tcpip/network/ipv4/ipv4_test.go](pkg/tcpip/network/ipv4/ipv4_test.go)
- [pkg/tcpip/network/ipv6/BUILD](pkg/tcpip/network/ipv6/BUILD)
- [pkg/tcpip/network/ipv6/icmp.go](pkg/tcpip/network/ipv6/icmp.go)
- [pkg/tcpip/network/ipv6/icmp_test.go](pkg/tcpip/network/ipv6/icmp_test.go)
- [pkg/tcpip/network/ipv6/ipv6.go](pkg/tcpip/network/ipv6/ipv6.go)
- [pkg/tcpip/network/ipv6/ipv6_test.go](pkg/tcpip/network/ipv6/ipv6_test.go)
- [pkg/tcpip/network/ipv6/ndp.go](pkg/tcpip/network/ipv6/ndp.go)
- [pkg/tcpip/network/ipv6/ndp_test.go](pkg/tcpip/network/ipv6/ndp_test.go)
- [pkg/tcpip/socketops.go](pkg/tcpip/socketops.go)
- [pkg/tcpip/stack/ndp_test.go](pkg/tcpip/stack/ndp_test.go)
- [pkg/tcpip/stack/nic.go](pkg/tcpip/stack/nic.go)
- [pkg/tcpip/stack/registration.go](pkg/tcpip/stack/registration.go)
- [pkg/tcpip/stack/route.go](pkg/tcpip/stack/route.go)
- [pkg/tcpip/stack/stack.go](pkg/tcpip/stack/stack.go)
- [pkg/tcpip/stack/stack_test.go](pkg/tcpip/stack/stack_test.go)
- [pkg/tcpip/stack/transport_test.go](pkg/tcpip/stack/transport_test.go)
- [pkg/tcpip/tcpip.go](pkg/tcpip/tcpip.go)
- [pkg/tcpip/transport/icmp/endpoint.go](pkg/tcpip/transport/icmp/endpoint.go)
- [pkg/tcpip/transport/packet/endpoint.go](pkg/tcpip/transport/packet/endpoint.go)
- [pkg/tcpip/transport/raw/endpoint.go](pkg/tcpip/transport/raw/endpoint.go)
- [pkg/tcpip/transport/tcp/BUILD](pkg/tcpip/transport/tcp/BUILD)
- [pkg/tcpip/transport/tcp/accept.go](pkg/tcpip/transport/tcp/accept.go)
- [pkg/tcpip/transport/tcp/connect.go](pkg/tcpip/transport/tcp/connect.go)
- [pkg/tcpip/transport/tcp/dispatcher.go](pkg/tcpip/transport/tcp/dispatcher.go)
- [pkg/tcpip/transport/tcp/endpoint.go](pkg/tcpip/transport/tcp/endpoint.go)
- [pkg/tcpip/transport/tcp/endpoint_state.go](pkg/tcpip/transport/tcp/endpoint_state.go)
- [pkg/tcpip/transport/tcp/forwarder.go](pkg/tcpip/transport/tcp/forwarder.go)
- [pkg/tcpip/transport/tcp/protocol.go](pkg/tcpip/transport/tcp/protocol.go)
- [pkg/tcpip/transport/tcp/rack.go](pkg/tcpip/transport/tcp/rack.go)
- [pkg/tcpip/transport/tcp/rcv.go](pkg/tcpip/transport/tcp/rcv.go)
- [pkg/tcpip/transport/tcp/segment.go](pkg/tcpip/transport/tcp/segment.go)
- [pkg/tcpip/transport/tcp/snd.go](pkg/tcpip/transport/tcp/snd.go)
- [pkg/tcpip/transport/tcp/test/e2e/tcp_test.go](pkg/tcpip/transport/tcp/test/e2e/tcp_test.go)
- [pkg/tcpip/transport/tcp/testing/context/context.go](pkg/tcpip/transport/tcp/testing/context/context.go)
- [pkg/tcpip/transport/udp/endpoint.go](pkg/tcpip/transport/udp/endpoint.go)
- [pkg/tcpip/transport/udp/udp_test.go](pkg/tcpip/transport/udp/udp_test.go)

</details>



## Purpose and Scope

This document describes gVisor's userspace TCP/IP networking stack implementation (netstack), which provides a complete, isolated network protocol stack for sandboxed applications. The netstack implements the full OSI model from the transport layer (TCP, UDP, ICMP) down to the link layer, allowing applications to perform network operations without direct access to the host's network stack.

For information about how the network stack integrates with the Sentry kernel and socket syscalls, see [Socket Implementation](#5.4). For details on network configuration and setup, see [Packet Filtering and Network Configuration](#5.5).

## Architecture Overview

The netstack is organized in layers mirroring the traditional TCP/IP stack, with each layer handling specific protocol responsibilities.

### Layered Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application<br/>System calls: socket, bind, connect, send, recv"]
    end
    
    subgraph "Socket Layer"
        NetstackSocket["netstack.socketOpsCommon<br/>pkg/sentry/socket/netstack"]
        EndpointInterface["tcpip.Endpoint<br/>Interface"]
    end
    
    subgraph "Transport Layer"
        TCPEndpoint["tcp.Endpoint<br/>pkg/tcpip/transport/tcp/endpoint.go"]
        UDPEndpoint["udp.endpoint<br/>pkg/tcpip/transport/udp/endpoint.go"]
        ICMPEndpoint["icmp.endpoint<br/>pkg/tcpip/transport/icmp"]
        RawEndpoint["raw.endpoint<br/>pkg/tcpip/transport/raw"]
    end
    
    subgraph "Network Layer"
        Stack["stack.Stack<br/>pkg/tcpip/stack/stack.go<br/>Protocol dispatch, routing"]
        IPv4["ipv4.endpoint<br/>pkg/tcpip/network/ipv4"]
        IPv6["ipv6.endpoint<br/>pkg/tcpip/network/ipv6"]
    end
    
    subgraph "Link Layer"
        NIC["nic<br/>pkg/tcpip/stack/nic.go<br/>Network interface abstraction"]
        LinkEndpoint["LinkEndpoint<br/>Interface"]
    end
    
    subgraph "Link Implementations"
        FDBased["fdbased.endpoint<br/>AF_PACKET, TAP"]
        XDP["xdp.endpoint<br/>AF_XDP high-performance"]
        Loopback["loopback.endpoint<br/>Local traffic"]
    end
    
    App --> NetstackSocket
    NetstackSocket --> EndpointInterface
    
    EndpointInterface --> TCPEndpoint
    EndpointInterface --> UDPEndpoint
    EndpointInterface --> ICMPEndpoint
    EndpointInterface --> RawEndpoint
    
    TCPEndpoint --> Stack
    UDPEndpoint --> Stack
    ICMPEndpoint --> Stack
    RawEndpoint --> Stack
    
    Stack --> IPv4
    Stack --> IPv6
    
    IPv4 --> NIC
    IPv6 --> NIC
    
    NIC --> LinkEndpoint
    LinkEndpoint --> FDBased
    LinkEndpoint --> XDP
    LinkEndpoint --> Loopback
```

**Sources:** [pkg/tcpip/stack/stack.go:75-194](), [pkg/tcpip/transport/tcp/endpoint.go:38-65](), [pkg/sentry/socket/netstack/netstack.go:15-69]()

### Core Stack Object

The `stack.Stack` is the central coordinator for all networking operations. It manages transport and network protocols, virtual NICs, and the global routing table [pkg/tcpip/stack/stack.go:75-194]().

**Key fields in stack.Stack:**

| Field | Type | Purpose |
|-------|------|---------|
| `transportProtocols` | `map[tcpip.TransportProtocolNumber]*transportProtocolState` | Registered transport protocols (TCP, UDP, etc.) [pkg/tcpip/stack/stack.go:76-76]() |
| `networkProtocols` | `map[tcpip.NetworkProtocolNumber]NetworkProtocol` | Network layer protocols (IPv4, IPv6) [pkg/tcpip/stack/stack.go:77-77]() |
| `nics` | `map[tcpip.NICID]*nic` | Network interfaces [pkg/tcpip/stack/nic.go:41-98]() |
| `routeTable` | `tcpip.RouteList` | Routing table entries [pkg/tcpip/stack/stack.go:93-93]() |
| `PortManager` | `*ports.PortManager` | Manages port reservations [pkg/tcpip/stack/stack.go:111-111]() |

**Sources:** [pkg/tcpip/stack/stack.go:75-194](), [pkg/tcpip/stack/nic.go:41-98]()

## Network Interface (NIC) Management

Each network interface is represented by a `nic` struct that abstracts physical or virtual network devices. It contains a `NetworkLinkEndpoint` and manages per-protocol `NetworkEndpoint` instances [pkg/tcpip/stack/nic.go:41-98]().

### NIC Structure

```mermaid
graph TB
    subgraph "nic Structure [pkg/tcpip/stack/nic.go]"
        NIC["nic"]
        
        subgraph "Per-Protocol State"
            NetEndpoints["networkEndpoints<br/>map[NetworkProtocolNumber]NetworkEndpoint"]
            LinkResolvers["linkAddrResolvers<br/>map[NetworkProtocolNumber]*linkResolver"]
        end
        
        subgraph "Link Layer"
            LinkEndpoint["NetworkLinkEndpoint<br/>Embedded link interface"]
            QDisc["qDisc QueueingDiscipline<br/>Packet scheduling"]
        end
        
        subgraph "Packet Endpoints"
            PacketEPs["packetEPs<br/>map[NetworkProtocolNumber]*packetEndpointList"]
        end
    end
    
    NIC --> NetEndpoints
    NIC --> LinkResolvers
    NIC --> LinkEndpoint
    NIC --> QDisc
    NIC --> PacketEPs
```

**Sources:** [pkg/tcpip/stack/nic.go:41-98](), [pkg/tcpip/stack/nic.go:169-224]()

For more details on NIC management and routing, see [Network Stack Architecture](#5.1).

## Transport Layer Protocols

### TCP Implementation

TCP is implemented as a full userspace state machine, including congestion control and loss recovery. It uses a `sender` to manage outgoing data and a `receiver` for incoming segments [pkg/tcpip/transport/tcp/snd.go:101-190]().

**TCP Endpoint States:**
The stack tracks standard TCP states such as `StateEstablished`, `StateSynSent`, and `StateTimeWait`, as well as internal states like `StateInitial` and `StateBound` [pkg/tcpip/transport/tcp/endpoint.go:44-65]().

**Sources:** [pkg/tcpip/transport/tcp/endpoint.go:38-65](), [pkg/tcpip/transport/tcp/snd.go:101-185]()

For details on TCP congestion control and the state machine, see [TCP Implementation](#5.2).

### UDP and ICMP

UDP provides a datagram service. The `udp.endpoint` manages a `rcvList` of `udpPacket` structures [pkg/tcpip/transport/udp/endpoint.go:36-106](). ICMP handles control messages for both IPv4 and IPv6 [pkg/tcpip/network/ipv4/ipv4.go:181-182]().

**Sources:** [pkg/tcpip/transport/udp/endpoint.go:36-106](), [pkg/tcpip/network/ipv4/ipv4.go:166-189]()

For more on UDP and ICMP, see [Transport and Network Layer Protocols](#5.3).

## Network Layer Protocols

### IPv4 and IPv6

The network layer handles packet fragmentation, reassembly, and routing. IPv4 reassembly uses a 30-second timeout [pkg/tcpip/network/ipv4/ipv4.go:48-48](), while IPv6 uses 60 seconds [pkg/tcpip/network/ipv6/ipv6.go:47-47]().

**Key Features:**
- **IPv4**: Forwarding, IGMP, and address management [pkg/tcpip/network/ipv4/ipv4.go:75-113]().
- **IPv6**: NDP (Neighbor Discovery), MLD (Multicast Listener Discovery), and DAD (Duplicate Address Detection) [pkg/tcpip/network/ipv6/ipv6.go:171-205]().

**Sources:** [pkg/tcpip/network/ipv4/ipv4.go:15-113](), [pkg/tcpip/network/ipv6/ipv6.go:15-230]()

## Socket Integration

The Sentry integrates with netstack through `pkg/sentry/socket/netstack`. It maps Linux socket system calls to `tcpip.Endpoint` operations [pkg/sentry/socket/netstack/netstack.go:15-69]().

For more details on the socket layer and netlink, see [Socket Implementation](#5.4).

## Configuration and Filtering

The stack supports packet filtering via `IPTables` and `NFTables` [pkg/tcpip/stack/stack.go:119-128](). These are integrated directly into the `stack.Stack` object.

For more details on filtering and network setup, see [Packet Filtering and Network Configuration](#5.5).

## Statistics

The stack maintains global and per-NIC statistics, including packet counts, errors, and protocol-specific metrics [pkg/sentry/socket/netstack/netstack.go:140-162]().

**Sources:** [pkg/sentry/socket/netstack/netstack.go:140-162](), [pkg/tcpip/stack/stack.go:86-86]()

---

# Page: Network Stack Architecture

# Network Stack Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g3doc/architecture_guide/networking.md](g3doc/architecture_guide/networking.md)
- [g3doc/user_guide/networking.md](g3doc/user_guide/networking.md)
- [pkg/tcpip/faketime/BUILD](pkg/tcpip/faketime/BUILD)
- [pkg/tcpip/faketime/faketime.go](pkg/tcpip/faketime/faketime.go)
- [pkg/tcpip/faketime/faketime_test.go](pkg/tcpip/faketime/faketime_test.go)
- [pkg/tcpip/header/BUILD](pkg/tcpip/header/BUILD)
- [pkg/tcpip/header/icmpv4.go](pkg/tcpip/header/icmpv4.go)
- [pkg/tcpip/header/icmpv6.go](pkg/tcpip/header/icmpv6.go)
- [pkg/tcpip/header/ipv4.go](pkg/tcpip/header/ipv4.go)
- [pkg/tcpip/header/ipv6.go](pkg/tcpip/header/ipv6.go)
- [pkg/tcpip/header/ipv6_extension_headers.go](pkg/tcpip/header/ipv6_extension_headers.go)
- [pkg/tcpip/header/ipv6_extension_headers_test.go](pkg/tcpip/header/ipv6_extension_headers_test.go)
- [pkg/tcpip/header/ipv6_test.go](pkg/tcpip/header/ipv6_test.go)
- [pkg/tcpip/header/ndp_neighbor_advert.go](pkg/tcpip/header/ndp_neighbor_advert.go)
- [pkg/tcpip/header/ndp_neighbor_solicit.go](pkg/tcpip/header/ndp_neighbor_solicit.go)
- [pkg/tcpip/header/ndp_options.go](pkg/tcpip/header/ndp_options.go)
- [pkg/tcpip/header/ndp_router_advert.go](pkg/tcpip/header/ndp_router_advert.go)
- [pkg/tcpip/header/ndp_test.go](pkg/tcpip/header/ndp_test.go)
- [pkg/tcpip/header/ndpoptionidentifier_string.go](pkg/tcpip/header/ndpoptionidentifier_string.go)
- [pkg/tcpip/link/channel/channel.go](pkg/tcpip/link/channel/channel.go)
- [pkg/tcpip/link/fdbased/BUILD](pkg/tcpip/link/fdbased/BUILD)
- [pkg/tcpip/link/fdbased/endpoint.go](pkg/tcpip/link/fdbased/endpoint.go)
- [pkg/tcpip/link/fdbased/endpoint_test.go](pkg/tcpip/link/fdbased/endpoint_test.go)
- [pkg/tcpip/link/fdbased/mmap.go](pkg/tcpip/link/fdbased/mmap.go)
- [pkg/tcpip/link/fdbased/mmap_unsafe.go](pkg/tcpip/link/fdbased/mmap_unsafe.go)
- [pkg/tcpip/link/fdbased/packet_dispatchers.go](pkg/tcpip/link/fdbased/packet_dispatchers.go)
- [pkg/tcpip/link/fdbased/processors.go](pkg/tcpip/link/fdbased/processors.go)
- [pkg/tcpip/link/loopback/loopback.go](pkg/tcpip/link/loopback/loopback.go)
- [pkg/tcpip/link/muxed/injectable.go](pkg/tcpip/link/muxed/injectable.go)
- [pkg/tcpip/link/nested/BUILD](pkg/tcpip/link/nested/BUILD)
- [pkg/tcpip/link/nested/nested_test.go](pkg/tcpip/link/nested/nested_test.go)
- [pkg/tcpip/link/packetsocket/packetsocket_test.go](pkg/tcpip/link/packetsocket/packetsocket_test.go)
- [pkg/tcpip/link/pipe/pipe.go](pkg/tcpip/link/pipe/pipe.go)
- [pkg/tcpip/link/qdisc/BUILD](pkg/tcpip/link/qdisc/BUILD)
- [pkg/tcpip/link/qdisc/fifo/BUILD](pkg/tcpip/link/qdisc/fifo/BUILD)
- [pkg/tcpip/link/qdisc/fifo/fifo.go](pkg/tcpip/link/qdisc/fifo/fifo.go)
- [pkg/tcpip/link/qdisc/fifo/qdisc_test.go](pkg/tcpip/link/qdisc/fifo/qdisc_test.go)
- [pkg/tcpip/link/qdisc/packet_buffer_circular_list.go](pkg/tcpip/link/qdisc/packet_buffer_circular_list.go)
- [pkg/tcpip/link/qdisc/tbf/BUILD](pkg/tcpip/link/qdisc/tbf/BUILD)
- [pkg/tcpip/link/qdisc/tbf/tbf.go](pkg/tcpip/link/qdisc/tbf/tbf.go)
- [pkg/tcpip/link/qdisc/tbf/tbf_test.go](pkg/tcpip/link/qdisc/tbf/tbf_test.go)
- [pkg/tcpip/link/sharedmem/sharedmem.go](pkg/tcpip/link/sharedmem/sharedmem.go)
- [pkg/tcpip/link/sharedmem/sharedmem_test.go](pkg/tcpip/link/sharedmem/sharedmem_test.go)
- [pkg/tcpip/link/sniffer/sniffer.go](pkg/tcpip/link/sniffer/sniffer.go)
- [pkg/tcpip/link/waitable/waitable.go](pkg/tcpip/link/waitable/waitable.go)
- [pkg/tcpip/link/waitable/waitable_test.go](pkg/tcpip/link/waitable/waitable_test.go)
- [pkg/tcpip/network/arp/arp.go](pkg/tcpip/network/arp/arp.go)
- [pkg/tcpip/network/arp/arp_test.go](pkg/tcpip/network/arp/arp_test.go)
- [pkg/tcpip/network/hash/hash.go](pkg/tcpip/network/hash/hash.go)
- [pkg/tcpip/network/internal/ip/generic_multicast_protocol.go](pkg/tcpip/network/internal/ip/generic_multicast_protocol.go)
- [pkg/tcpip/network/internal/ip/generic_multicast_protocol_test.go](pkg/tcpip/network/internal/ip/generic_multicast_protocol_test.go)
- [pkg/tcpip/network/ip_test.go](pkg/tcpip/network/ip_test.go)
- [pkg/tcpip/network/ipv4/BUILD](pkg/tcpip/network/ipv4/BUILD)
- [pkg/tcpip/network/ipv4/icmp.go](pkg/tcpip/network/ipv4/icmp.go)
- [pkg/tcpip/network/ipv4/igmp.go](pkg/tcpip/network/ipv4/igmp.go)
- [pkg/tcpip/network/ipv4/igmp_test.go](pkg/tcpip/network/ipv4/igmp_test.go)
- [pkg/tcpip/network/ipv4/ipv4.go](pkg/tcpip/network/ipv4/ipv4.go)
- [pkg/tcpip/network/ipv4/ipv4_test.go](pkg/tcpip/network/ipv4/ipv4_test.go)
- [pkg/tcpip/network/ipv6/BUILD](pkg/tcpip/network/ipv6/BUILD)
- [pkg/tcpip/network/ipv6/icmp.go](pkg/tcpip/network/ipv6/icmp.go)
- [pkg/tcpip/network/ipv6/icmp_test.go](pkg/tcpip/network/ipv6/icmp_test.go)
- [pkg/tcpip/network/ipv6/ipv6.go](pkg/tcpip/network/ipv6/ipv6.go)
- [pkg/tcpip/network/ipv6/ipv6_test.go](pkg/tcpip/network/ipv6/ipv6_test.go)
- [pkg/tcpip/network/ipv6/mld.go](pkg/tcpip/network/ipv6/mld.go)
- [pkg/tcpip/network/ipv6/mld_test.go](pkg/tcpip/network/ipv6/mld_test.go)
- [pkg/tcpip/network/ipv6/ndp.go](pkg/tcpip/network/ipv6/ndp.go)
- [pkg/tcpip/network/ipv6/ndp_test.go](pkg/tcpip/network/ipv6/ndp_test.go)
- [pkg/tcpip/network/multicast_group_test.go](pkg/tcpip/network/multicast_group_test.go)
- [pkg/tcpip/stack/ndp_test.go](pkg/tcpip/stack/ndp_test.go)
- [pkg/tcpip/stack/neighbor_cache.go](pkg/tcpip/stack/neighbor_cache.go)
- [pkg/tcpip/stack/neighbor_cache_test.go](pkg/tcpip/stack/neighbor_cache_test.go)
- [pkg/tcpip/stack/neighbor_entry.go](pkg/tcpip/stack/neighbor_entry.go)
- [pkg/tcpip/stack/neighbor_entry_test.go](pkg/tcpip/stack/neighbor_entry_test.go)
- [pkg/tcpip/stack/nic.go](pkg/tcpip/stack/nic.go)
- [pkg/tcpip/stack/nud.go](pkg/tcpip/stack/nud.go)
- [pkg/tcpip/stack/nud_test.go](pkg/tcpip/stack/nud_test.go)
- [pkg/tcpip/stack/packet_buffer_list.go](pkg/tcpip/stack/packet_buffer_list.go)
- [pkg/tcpip/stack/registration.go](pkg/tcpip/stack/registration.go)
- [pkg/tcpip/stack/route.go](pkg/tcpip/stack/route.go)
- [pkg/tcpip/stack/stack.go](pkg/tcpip/stack/stack.go)
- [pkg/tcpip/stack/stack_test.go](pkg/tcpip/stack/stack_test.go)
- [pkg/tcpip/stdclock.go](pkg/tcpip/stdclock.go)
- [pkg/tcpip/stdclock_state.go](pkg/tcpip/stdclock_state.go)
- [pkg/tcpip/tests/integration/BUILD](pkg/tcpip/tests/integration/BUILD)
- [pkg/tcpip/tests/integration/forward_test.go](pkg/tcpip/tests/integration/forward_test.go)
- [pkg/tcpip/tests/integration/link_resolution_test.go](pkg/tcpip/tests/integration/link_resolution_test.go)
- [pkg/tcpip/tests/integration/loopback_test.go](pkg/tcpip/tests/integration/loopback_test.go)
- [pkg/tcpip/tests/integration/multicast_broadcast_test.go](pkg/tcpip/tests/integration/multicast_broadcast_test.go)
- [pkg/tcpip/tests/integration/route_test.go](pkg/tcpip/tests/integration/route_test.go)
- [pkg/tcpip/timer.go](pkg/tcpip/timer.go)
- [pkg/tcpip/timer_test.go](pkg/tcpip/timer_test.go)
- [runsc/boot/network.go](runsc/boot/network.go)
- [runsc/sandbox/network.go](runsc/sandbox/network.go)

</details>



This document explains gVisor's layered network stack architecture, including protocol registration, NIC management, routing, and packet flow. The network stack (`stack.Stack`) serves as the central coordinator, managing network and transport layer protocols, network interfaces (NICs), and routing tables to provide a complete TCP/IP implementation.

## Stack Layering and Component Architecture

The gVisor network stack implements a complete TCP/IP protocol suite organized into distinct layers. The central `Stack` struct coordinates all components.

### Stack Layers

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application"]
    end
    
    subgraph "Socket Layer"
        Socket["tcpip.Endpoint<br/>(Socket API)"]
    end
    
    subgraph "Transport Layer"
        TCP["TCP<br/>TransportProtocol"]
        UDP["UDP<br/>TransportProtocol"]
        ICMP["ICMP<br/>TransportProtocol"]
        Raw["Raw<br/>TransportProtocol"]
    end
    
    subgraph "Stack Coordination"
        Stack["stack.Stack<br/>Central coordinator"]
        Demux["transportDemuxer<br/>Packet dispatcher"]
    end
    
    subgraph "Network Layer"
        IPv4["ipv4.endpoint<br/>NetworkEndpoint"]
        IPv6["ipv6.endpoint<br/>NetworkEndpoint"]
        ARP["arp.endpoint<br/>NetworkEndpoint"]
    end
    
    subgraph "Link Layer"
        NIC["nic<br/>NetworkInterface"]
        LinkEP["LinkEndpoint<br/>(fdbased, XDP, tun, loopback)"]
    end
    
    App --> Socket
    Socket --> TCP
    Socket --> UDP
    Socket --> ICMP
    Socket --> Raw
    
    TCP --> Stack
    UDP --> Stack
    ICMP --> Stack
    Raw --> Stack
    
    Stack --> Demux
    Stack --> IPv4
    Stack --> IPv6
    Stack --> ARP
    
    IPv4 --> NIC
    IPv6 --> NIC
    ARP --> NIC
    
    NIC --> LinkEP
```

Sources:
- [pkg/tcpip/stack/stack.go:74-202]() - `Stack` struct with protocol maps and demuxer.
- [pkg/tcpip/stack/registration.go:27-51]() - Identifier definitions for network and transport endpoints.
- [pkg/tcpip/stack/nic.go:41-98]() - `nic` struct definition.

### Stack Structure

The `Stack` struct maintains the global state of the networking subsystem:

| Field | Type | Purpose |
|-------|------|---------|
| `transportProtocols` | `map[tcpip.TransportProtocolNumber]*transportProtocolState` | Registered transport protocols (TCP, UDP, etc.). [pkg/tcpip/stack/stack.go:75-75]() |
| `networkProtocols` | `map[tcpip.NetworkProtocolNumber]NetworkProtocol` | Registered network protocols (IPv4, IPv6, ARP). [pkg/tcpip/stack/stack.go:76-76]() |
| `demux` | `*transportDemuxer` | Dispatches incoming packets to transport endpoints. [pkg/tcpip/stack/stack.go:83-83]() |
| `nics` | `map[tcpip.NICID]*nic` | Network interfaces indexed by ID. [pkg/tcpip/stack/stack.go:96-96]() |
| `routeTable` | `tcpip.RouteList` | Sorted list of routes for packet forwarding. [pkg/tcpip/stack/stack.go:92-92]() |
| `PortManager` | `*ports.PortManager` | Manages port allocations. [pkg/tcpip/stack/stack.go:110-110]() |
| `tables` | `*IPTables` | Netfilter rules for packet filtering. [pkg/tcpip/stack/stack.go:120-120]() |

Sources:
- [pkg/tcpip/stack/stack.go:74-202]() - `Stack` struct fields.

## Protocol Registration

Protocols are registered during stack initialization via `stack.New()`. This follows a factory pattern where protocol implementations are instantiated and bound to the stack instance.

### Protocol Factory Pattern

```mermaid
graph LR
    subgraph "Stack Creation"
        Opts["stack.Options"]
        NetFactories["[]NetworkProtocolFactory"]
        TransFactories["[]TransportProtocolFactory"]
    end
    
    subgraph "Protocol Instantiation"
        NewStack["stack.New(opts)"]
        CreateNet["netProtoFactory(s)"]
        CreateTrans["transProtoFactory(s)"]
    end
    
    subgraph "Registered Protocols"
        IPv4Proto["ipv4.protocol"]
        IPv6Proto["ipv6.protocol"]
        TCPProto["tcp.protocol"]
        UDPProto["udp.protocol"]
    end
    
    Opts --> NewStack
    NetFactories --> NewStack
    TransFactories --> NewStack
    
    NewStack --> CreateNet
    NewStack --> CreateTrans
    
    CreateNet --> IPv4Proto
    CreateNet --> IPv6Proto
    CreateTrans --> TCPProto
    CreateTrans --> UDPProto
```

Sources:
- [pkg/tcpip/stack/stack.go:204-208]() - `NetworkProtocolFactory` and `TransportProtocolFactory` type definitions.
- [pkg/tcpip/network/ipv4/ipv4.go:167-190]() - IPv4 `NewEndpoint` implementation.
- [pkg/tcpip/network/ipv6/ipv6.go:205-223]() - IPv6 `endpoint` struct.

## Network Interface (NIC) Management

The `nic` struct represents a logical network interface. It wraps a `LinkEndpoint` (the physical/virtual driver) and hosts multiple `NetworkEndpoint` instances (one for each network protocol like IPv4, IPv6).

### NIC Architecture

```mermaid
classDiagram
    class Stack {
        +map[tcpip.NICID]*nic nics
        +CreateNIC(id, ep)
    }
    
    class nic {
        +tcpip.NICID id
        +NetworkLinkEndpoint ep
        +map[NetworkProtocolNumber]NetworkEndpoint networkEndpoints
        +map[NetworkProtocolNumber]*linkResolver linkAddrResolvers
        +DeliverNetworkPacket(protocol, pkt)
    }
    
    class NetworkEndpoint {
        <<interface>>
        +NetworkProtocolNumber()
        +HandlePacket(pkt)
        +WritePacket(r, params, pkt)
    }
    
    class LinkEndpoint {
        <<interface>>
        +Attach(NetworkDispatcher)
        +WritePackets(pkts)
        +Capabilities()
    }
    
    Stack "1" --* "many" nic
    nic "1" --* "many" NetworkEndpoint
    nic --> LinkEndpoint : wraps
```

Sources:
- [pkg/tcpip/stack/nic.go:41-98]() - `nic` struct definition.
- [pkg/tcpip/stack/nic.go:169-224]() - `newNIC` function showing endpoint initialization.
- [pkg/tcpip/stack/registration.go:164-176]() - `PacketEndpoint` interface.

### Link Endpoints
gVisor supports various link-layer backends:
*   **fdbased**: Uses Linux file descriptors (TAP, Sockets) for packet I/O. [pkg/tcpip/link/fdbased/endpoint.go:117-176]()
*   **XDP**: High-performance AF_XDP socket integration. [runsc/boot/network.go:145-164]()
*   **loopback**: Internal loopback interface. [pkg/tcpip/stack/stack.go:98-98]()
*   **sharedmem**: High-performance shared memory queue for packet transfer. [pkg/tcpip/link/sharedmem/sharedmem.go]()

## Routing System

Routing is handled by the `routeTable` in the `Stack`. It performs longest-prefix matching to select the appropriate NIC and gateway for a destination.

### Route Structs

The `stack.Route` object represents a resolved path to a destination.

| Struct | Purpose |
|--------|---------|
| `tcpip.Route` | Public configuration entry (Subnet, Gateway, NIC ID). [pkg/tcpip/stack/stack.go:92-92]() |
| `stack.Route` | Internal resolved route containing `outgoingNIC`, `localAddressNIC`, and `linkRes`. [pkg/tcpip/stack/route.go:27-62]() |

### Route Resolution Flow
1.  **Lookup**: Search `routeTable` for the most specific `tcpip.Route`. [pkg/tcpip/stack/stack.go:90-92]()
2.  **Validation**: `constructAndValidateRoute` checks address compatibility. [pkg/tcpip/stack/route.go:148-177]()
3.  **Link Resolution**: If the `LinkEndpoint` requires resolution (e.g., Ethernet), the `linkResolver` is engaged. [pkg/tcpip/stack/route.go:214-218]()

Sources:
- [pkg/tcpip/stack/route.go:27-62]() - `Route` struct.
- [pkg/tcpip/stack/route.go:181-240]() - `makeRoute` logic for loopback and multicast detection.

## Neighbor Cache and Address Resolution

Address resolution (ARP for IPv4, NDP for IPv6) is managed via the `neighborCache` hosted within a `linkResolver`.

### Neighbor Cache Components
*   **neighborCache**: Stores mappings from Network Address to Link Address. [pkg/tcpip/stack/nic.go:31-31]()
*   **LinkAddressResolver**: Interface implemented by IPv4/IPv6 to perform the actual protocol-specific resolution. [pkg/tcpip/stack/registration.go:365-405]()
*   **NUD (Neighbor Unreachability Detection)**: Tracks entry states (Stale, Reachable, Delay, etc.) using default configurations. [pkg/tcpip/stack/stack.go:147-152]()

Sources:
- [pkg/tcpip/stack/nic.go:28-32]() - `linkResolver` and `neighborCache` integration.
- [pkg/tcpip/network/ipv6/ipv6.go:172-182]() - IPv6 implementation of `LinkAddressResolver`.

## Packet Flow

### Inbound Data Flow
1.  **Link Layer**: `LinkEndpoint` receives data and calls `NetworkDispatcher.DeliverNetworkPacket`. [pkg/tcpip/stack/nic.go:35-35]()
2.  **NIC Layer**: `nic.DeliverNetworkPacket` identifies the protocol and dispatches to the correct `NetworkEndpoint`. [pkg/tcpip/stack/nic.go:754-782]()
3.  **Network Layer**: `ipv4.endpoint.HandlePacket` (or IPv6) validates headers and checks if the packet is for a local address. [pkg/tcpip/network/ipv4/ipv4.go:1124-1193]()
4.  **Transport Layer**: If local, `transportDemuxer` delivers the packet to the `TransportEndpoint` (e.g., a TCP socket). [pkg/tcpip/stack/stack.go:83-83]()

### Outbound Data Flow
1.  **Socket Layer**: Application writes to a `tcpip.Endpoint`.
2.  **Transport Layer**: Protocol (TCP/UDP) creates a `PacketBuffer`.
3.  **Routing**: A `stack.Route` is used to determine the source address and outgoing NIC. [pkg/tcpip/stack/route.go:27-62]()
4.  **Network Layer**: `NetworkEndpoint.WritePacket` adds IP headers and handles fragmentation. [pkg/tcpip/network/ipv4/ipv4.go:520-527]()
5.  **Link Layer**: `nic.WritePacket` uses the `QueueingDiscipline` (qDisc) to send the packet via the `LinkEndpoint`. [pkg/tcpip/stack/nic.go:161-166]()

Sources:
- [pkg/tcpip/stack/nic.go:161-166]() - `WritePacket` passing through the queueing discipline.
- [pkg/tcpip/network/ipv4/ipv4.go:140-164]() - ICMP error generation on link resolution failure.

## Multicast Support

gVisor implements IGMP (IPv4) and MLD (IPv6) for multicast group management.

*   **IGMP**: Managed by `igmpState` within the IPv4 endpoint. [pkg/tcpip/network/ipv4/ipv4.go:113-113]()
*   **MLD**: Managed by `mldState` within the IPv6 endpoint. [pkg/tcpip/network/ipv6/ipv6.go:189-190]()
*   **Forwarding**: The stack can forward multicast packets based on `MulticastRoute` entries. [pkg/tcpip/stack/stack.go:613-706]()

Sources:
- [pkg/tcpip/network/ipv4/ipv4.go:175-175]() - IGMP initialization in IPv4 endpoint.
- [pkg/tcpip/network/ipv6/ipv6.go:184-190]() - MLD and NDP state in IPv6 endpoint.

---

# Page: TCP Implementation

# TCP Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/sentry/socket/netstack/netstack.go](pkg/sentry/socket/netstack/netstack.go)
- [pkg/tcpip/checker/checker.go](pkg/tcpip/checker/checker.go)
- [pkg/tcpip/checksum/BUILD](pkg/tcpip/checksum/BUILD)
- [pkg/tcpip/checksum/checksum.go](pkg/tcpip/checksum/checksum.go)
- [pkg/tcpip/checksum/checksum_test.go](pkg/tcpip/checksum/checksum_test.go)
- [pkg/tcpip/checksum/checksum_unsafe.go](pkg/tcpip/checksum/checksum_unsafe.go)
- [pkg/tcpip/header/checksum.go](pkg/tcpip/header/checksum.go)
- [pkg/tcpip/header/checksum_test.go](pkg/tcpip/header/checksum_test.go)
- [pkg/tcpip/header/tcp.go](pkg/tcpip/header/tcp.go)
- [pkg/tcpip/header/udp.go](pkg/tcpip/header/udp.go)
- [pkg/tcpip/network/ipv4/ipv4_unit_test.go](pkg/tcpip/network/ipv4/ipv4_unit_test.go)
- [pkg/tcpip/socketops.go](pkg/tcpip/socketops.go)
- [pkg/tcpip/stack/packet_buffer_test.go](pkg/tcpip/stack/packet_buffer_test.go)
- [pkg/tcpip/stack/transport_demuxer.go](pkg/tcpip/stack/transport_demuxer.go)
- [pkg/tcpip/stack/transport_test.go](pkg/tcpip/stack/transport_test.go)
- [pkg/tcpip/tcpip.go](pkg/tcpip/tcpip.go)
- [pkg/tcpip/transport/BUILD](pkg/tcpip/transport/BUILD)
- [pkg/tcpip/transport/datagram_test.go](pkg/tcpip/transport/datagram_test.go)
- [pkg/tcpip/transport/icmp/endpoint.go](pkg/tcpip/transport/icmp/endpoint.go)
- [pkg/tcpip/transport/internal/network/BUILD](pkg/tcpip/transport/internal/network/BUILD)
- [pkg/tcpip/transport/internal/network/endpoint.go](pkg/tcpip/transport/internal/network/endpoint.go)
- [pkg/tcpip/transport/internal/network/endpoint_state.go](pkg/tcpip/transport/internal/network/endpoint_state.go)
- [pkg/tcpip/transport/internal/network/endpoint_test.go](pkg/tcpip/transport/internal/network/endpoint_test.go)
- [pkg/tcpip/transport/packet/endpoint.go](pkg/tcpip/transport/packet/endpoint.go)
- [pkg/tcpip/transport/raw/endpoint.go](pkg/tcpip/transport/raw/endpoint.go)
- [pkg/tcpip/transport/tcp/BUILD](pkg/tcpip/transport/tcp/BUILD)
- [pkg/tcpip/transport/tcp/accept.go](pkg/tcpip/transport/tcp/accept.go)
- [pkg/tcpip/transport/tcp/connect.go](pkg/tcpip/transport/tcp/connect.go)
- [pkg/tcpip/transport/tcp/dispatcher.go](pkg/tcpip/transport/tcp/dispatcher.go)
- [pkg/tcpip/transport/tcp/endpoint.go](pkg/tcpip/transport/tcp/endpoint.go)
- [pkg/tcpip/transport/tcp/endpoint_state.go](pkg/tcpip/transport/tcp/endpoint_state.go)
- [pkg/tcpip/transport/tcp/forwarder.go](pkg/tcpip/transport/tcp/forwarder.go)
- [pkg/tcpip/transport/tcp/protocol.go](pkg/tcpip/transport/tcp/protocol.go)
- [pkg/tcpip/transport/tcp/rack.go](pkg/tcpip/transport/tcp/rack.go)
- [pkg/tcpip/transport/tcp/rcv.go](pkg/tcpip/transport/tcp/rcv.go)
- [pkg/tcpip/transport/tcp/segment.go](pkg/tcpip/transport/tcp/segment.go)
- [pkg/tcpip/transport/tcp/snd.go](pkg/tcpip/transport/tcp/snd.go)
- [pkg/tcpip/transport/tcp/test/e2e/tcp_test.go](pkg/tcpip/transport/tcp/test/e2e/tcp_test.go)
- [pkg/tcpip/transport/tcp/testing/context/context.go](pkg/tcpip/transport/tcp/testing/context/context.go)
- [pkg/tcpip/transport/udp/endpoint.go](pkg/tcpip/transport/udp/endpoint.go)
- [pkg/tcpip/transport/udp/udp_test.go](pkg/tcpip/transport/udp/udp_test.go)
- [test/syscalls/linux/socket_inet_loopback.cc](test/syscalls/linux/socket_inet_loopback.cc)
- [test/syscalls/linux/socket_ip_tcp_generic.cc](test/syscalls/linux/socket_ip_tcp_generic.cc)
- [test/syscalls/linux/socket_ipv4_datagram_based_socket_unbound_loopback.cc](test/syscalls/linux/socket_ipv4_datagram_based_socket_unbound_loopback.cc)
- [test/syscalls/linux/socket_ipv6_udp_unbound_external_networking.h](test/syscalls/linux/socket_ipv6_udp_unbound_external_networking.h)
- [test/syscalls/linux/tcp_socket.cc](test/syscalls/linux/tcp_socket.cc)
- [test/syscalls/linux/udp_socket.cc](test/syscalls/linux/udp_socket.cc)

</details>



## Purpose and Scope

This document describes gVisor's userspace TCP protocol implementation, which provides a complete TCP/IP stack compatible with Linux networking behavior. The TCP implementation handles connection establishment, data transfer, congestion control, loss recovery, and connection termination.

For information about the overall network stack architecture, see [Network Stack Architecture](5.1). For other transport protocols (UDP, ICMP), see [Transport and Network Layer Protocols](5.3). For socket-level integration, see [Socket Implementation](5.4).

## TCP Endpoint Architecture

The TCP implementation centers around the `Endpoint` structure, which represents a single TCP connection or listening socket. Each endpoint maintains state for connection management, send/receive buffers, congestion control, and timers.

### Core Structures

```mermaid
graph TB
    Endpoint["Endpoint<br/>pkg/tcpip/transport/tcp/endpoint.go<br/>Main TCP endpoint structure"]
    
    subgraph "State Management"
        State["EndpointState<br/>Connection state (LISTEN, SYN-SENT, etc)"]
        Handshake["handshake<br/>3-way handshake management"]
    end
    
    subgraph "Send Path"
        Sender["sender<br/>Send queue and transmission logic"]
        SndQueue["sndQueueInfo<br/>Send buffer management"]
        WriteList["protectedWriteList<br/>Unsent and unacked segments"]
    end
    
    subgraph "Receive Path"
        Receiver["receiver<br/>Receive processing"]
        RcvQueue["rcvQueue<br/>Ready-for-delivery segments"]
        PendingSegs["pendingRcvdSegments<br/>Out-of-order segments"]
    end
    
    subgraph "Control"
        CC["congestionControl<br/>Reno or Cubic"]
        LossRecovery["lossRecovery<br/>SACK or RACK"]
        Timers["Timers<br/>RTO, keepalive, etc"]
    end
    
    Endpoint --> State
    Endpoint --> Handshake
    Endpoint --> Sender
    Endpoint --> Receiver
    
    Sender --> SndQueue
    Sender --> WriteList
    Sender --> CC
    Sender --> LossRecovery
    Sender --> Timers
    
    Receiver --> RcvQueue
    Receiver --> PendingSegs
```

**Key Components:**

| Component | Purpose | Location |
|-----------|---------|----------|
| `Endpoint` | Main TCP endpoint structure, handles all TCP operations | [pkg/tcpip/transport/tcp/endpoint.go:345-610]() |
| `sender` | Manages send queue, retransmission, congestion control | [pkg/tcpip/transport/tcp/snd.go:101-190]() |
| `receiver` | Processes incoming segments, manages receive window | [pkg/tcpip/transport/tcp/rcv.go:30-40]() |
| `handshake` | Handles 3-way handshake for connection establishment | [pkg/tcpip/transport/tcp/connect.go:72-123]() |
| `protectedWriteList` | Wraps segment list with state checks to prevent corruption | [pkg/tcpip/transport/tcp/snd.go:198-218]() |

Sources: [pkg/tcpip/transport/tcp/endpoint.go:345-610](), [pkg/tcpip/transport/tcp/snd.go:101-190](), [pkg/tcpip/transport/tcp/connect.go:72-123](), [pkg/tcpip/transport/tcp/snd.go:198-218]()

### Endpoint Locking Strategy

The endpoint uses a sophisticated locking scheme to balance concurrency and latency:

- **`e.mu`**: Primary endpoint mutex protecting most endpoint state.
- **`e.rcvQueueMu`**: Protects receive queue operations independently.
- **`e.sndQueueMu`**: Protects send queue operations independently.
- **`e.acceptMu`**: Protects accept queue for listening sockets.
- **`timerHandler`**: Wraps timer callbacks to ensure `e.mu` is held during execution and handles error cleanup [pkg/tcpip/transport/tcp/connect.go:132-161]().

Sources: [pkg/tcpip/transport/tcp/endpoint.go:308-340](), [pkg/tcpip/transport/tcp/connect.go:132-161]()

## Connection State Machine

TCP connections progress through a series of well-defined states during their lifetime. The implementation closely follows RFC 793.

### TCP States

```mermaid
stateDiagram-v2
    [*] --> StateInitial: newEndpoint()
    StateInitial --> StateBound: Bind()
    StateInitial --> StateConnecting: Connect()
    StateBound --> StateListen: Listen()
    StateBound --> StateConnecting: Connect()
    
    StateConnecting --> StateSynSent: Send SYN
    StateSynSent --> StateSynRecv: Receive SYN
    StateSynSent --> StateEstablished: Receive SYN-ACK
    
    StateListen --> StateSynRecv: Receive SYN
    StateSynRecv --> StateEstablished: Receive ACK
    
    StateEstablished --> StateFinWait1: Close()/Shutdown()
    StateEstablished --> StateCloseWait: Receive FIN
    
    StateFinWait1 --> StateFinWait2: Receive ACK
    StateFinWait1 --> StateClosing: Receive FIN
    StateFinWait1 --> StateTimeWait: Receive FIN+ACK
    
    StateFinWait2 --> StateTimeWait: Receive FIN
    StateClosing --> StateTimeWait: Receive ACK
    StateCloseWait --> StateLastAck: Close()
    StateLastAck --> StateClose: Receive ACK
    StateTimeWait --> StateClose: Timer expires
    
    StateClose --> [*]
    StateError --> [*]
```

**State Definitions:**

| State | Value | Description |
|-------|-------|-------------|
| `StateInitial` | Internal | Endpoint created but not bound [pkg/tcpip/transport/tcp/endpoint.go:61]() |
| `StateBound` | Internal | Local address/port bound [pkg/tcpip/transport/tcp/endpoint.go:62]() |
| `StateConnecting` | Internal | Connect() called, SYN not yet sent [pkg/tcpip/transport/tcp/endpoint.go:63]() |
| `StateSynSent` | Standard | SYN sent, waiting for SYN-ACK [pkg/tcpip/transport/tcp/endpoint.go:49]() |
| `StateSynRecv` | Standard | SYN received, SYN-ACK sent [pkg/tcpip/transport/tcp/endpoint.go:50]() |
| `StateEstablished` | Standard | Connection established, data transfer [pkg/tcpip/transport/tcp/endpoint.go:48]() |
| `StateFinWait1` | Standard | FIN sent, waiting for ACK [pkg/tcpip/transport/tcp/endpoint.go:51]() |
| `StateFinWait2` | Standard | FIN ACKed, waiting for peer FIN [pkg/tcpip/transport/tcp/endpoint.go:52]() |
| `StateTimeWait` | Standard | Both FINs exchanged, waiting for safe close [pkg/tcpip/transport/tcp/endpoint.go:53]() |
| `StateClose` | Standard | Connection closed [pkg/tcpip/transport/tcp/endpoint.go:54]() |
| `StateCloseWait` | Standard | Peer sent FIN, waiting for local close [pkg/tcpip/transport/tcp/endpoint.go:55]() |
| `StateLastAck` | Standard | FIN sent after peer FIN, waiting for ACK [pkg/tcpip/transport/tcp/endpoint.go:56]() |
| `StateClosing` | Standard | Simultaneous close, both FINs sent [pkg/tcpip/transport/tcp/endpoint.go:58]() |
| `StateListen` | Standard | Listening for connections [pkg/tcpip/transport/tcp/endpoint.go:57]() |
| `StateError` | Internal | Error state [pkg/tcpip/transport/tcp/endpoint.go:64]() |

Sources: [pkg/tcpip/transport/tcp/endpoint.go:38-180]()

## Connection Establishment

### Active Connection (Client)

The active connection flow is managed by the `handshake` struct. It generates a secure Initial Sequence Number (ISN) using `generateSecureISN`, which utilizes a SHA-256 hash of the connection ID and a stack-level secret [pkg/tcpip/transport/tcp/connect.go:218-220]().

### Passive Connection (Server)

For listening sockets, `listenContext` manages the incoming connection requests [pkg/tcpip/transport/tcp/accept.go:72-101]().

**SYN Cookies:**
When the listen queue overflows, gVisor uses SYN cookies to remain responsive. The `createCookie` and `isCookieValid` functions implement this mechanism, encoding the MSS and a timestamp into the sequence number [pkg/tcpip/transport/tcp/accept.go:160-179]().

**MSS Encoding:**
The implementation uses a static `mssTable` ([536, 1300, 1440, 1460]) to encode the Maximum Segment Size into the SYN cookie [pkg/tcpip/transport/tcp/accept.go:54-66]().

Sources: [pkg/tcpip/transport/tcp/accept.go:72-101](), [pkg/tcpip/transport/tcp/accept.go:160-179](), [pkg/tcpip/transport/tcp/connect.go:218-220]()

## Data Transfer and Congestion Control

### Sender and Congestion Control

The `sender` struct manages the congestion window (`SndCwnd`) and the slow start threshold (`Ssthresh`) [pkg/tcpip/transport/tcp/snd.go:103](). It implements an interface-based approach for `congestionControl` and `lossRecovery` [pkg/tcpip/transport/tcp/snd.go:65-95]().

**Retransmission Timeouts (RTO):**
- `InitialRTO`: Default 1 second [pkg/tcpip/transport/tcp/connect.go:41]().
- `MinRTO`: 200 milliseconds [pkg/tcpip/transport/tcp/snd.go:32]().
- `MaxRTO`: 120 seconds [pkg/tcpip/transport/tcp/snd.go:35]().

### Loss Recovery Algorithms

1.  **RACK (Recent ACK)**: Uses the `rackControl` struct to detect loss based on time rather than sequence gaps [pkg/tcpip/transport/tcp/snd.go:164]().
2.  **SACK (Selective ACK)**: Tracked via `SACKInfo` which stores up to `MaxSACKBlocks` [pkg/tcpip/transport/tcp/endpoint.go:185-193]().
3.  **Fast Retransmit**: Triggered when `nDupAckThreshold` (3) duplicate ACKs are received [pkg/tcpip/transport/tcp/snd.go:45]().

Sources: [pkg/tcpip/transport/tcp/snd.go:30-61](), [pkg/tcpip/transport/tcp/snd.go:101-190](), [pkg/tcpip/transport/tcp/endpoint.go:185-193]()

## Save and Restore

gVisor provides deep integration for saving and restoring TCP state, allowing containers to be checkpointed without dropping connections (if the platform supports it).

### State Management during Save

The `beforeSave` function prepares the endpoint for serialization:
- Freezes the `segmentQueue` to stop incoming packet processing [pkg/tcpip/transport/tcp/endpoint_state.go:42]().
- If the stack does not allow connected endpoints on save, it may terminate valid connections or mark them for termination at restore [pkg/tcpip/transport/tcp/endpoint_state.go:52-69]().

### Restore Flow

Restore is performed in a specific order to avoid port conflicts and dangling connections:
1.  **Connected Endpoints**: Loaded first [pkg/tcpip/transport/tcp/endpoint_state.go:118-120]().
2.  **Listening Endpoints**: [pkg/tcpip/transport/tcp/endpoint_state.go:122-123]().
3.  **Connecting Endpoints**: [pkg/tcpip/transport/tcp/endpoint_state.go:124-125]().

The `Restore` function re-initializes timers (resend, reorder, probe, cork) and hooks the endpoint back into the network stack [pkg/tcpip/transport/tcp/endpoint_state.go:179-190]().

Sources: [pkg/tcpip/transport/tcp/endpoint_state.go:40-80](), [pkg/tcpip/transport/tcp/endpoint_state.go:113-131](), [pkg/tcpip/transport/tcp/endpoint_state.go:179-210]()

---

# Page: Transport and Network Layer Protocols

# Transport and Network Layer Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/sentry/socket/netstack/netstack.go](pkg/sentry/socket/netstack/netstack.go)
- [pkg/tcpip/checker/checker.go](pkg/tcpip/checker/checker.go)
- [pkg/tcpip/link/ethernet/BUILD](pkg/tcpip/link/ethernet/BUILD)
- [pkg/tcpip/link/ethernet/ethernet.go](pkg/tcpip/link/ethernet/ethernet.go)
- [pkg/tcpip/link/ethernet/ethernet_test.go](pkg/tcpip/link/ethernet/ethernet_test.go)
- [pkg/tcpip/link/muxed/BUILD](pkg/tcpip/link/muxed/BUILD)
- [pkg/tcpip/link/muxed/injectable_test.go](pkg/tcpip/link/muxed/injectable_test.go)
- [pkg/tcpip/network/arp/arp.go](pkg/tcpip/network/arp/arp.go)
- [pkg/tcpip/network/arp/arp_test.go](pkg/tcpip/network/arp/arp_test.go)
- [pkg/tcpip/network/ip_test.go](pkg/tcpip/network/ip_test.go)
- [pkg/tcpip/network/ipv4/BUILD](pkg/tcpip/network/ipv4/BUILD)
- [pkg/tcpip/network/ipv4/icmp.go](pkg/tcpip/network/ipv4/icmp.go)
- [pkg/tcpip/network/ipv4/ipv4.go](pkg/tcpip/network/ipv4/ipv4.go)
- [pkg/tcpip/network/ipv4/ipv4_test.go](pkg/tcpip/network/ipv4/ipv4_test.go)
- [pkg/tcpip/network/ipv6/BUILD](pkg/tcpip/network/ipv6/BUILD)
- [pkg/tcpip/network/ipv6/icmp.go](pkg/tcpip/network/ipv6/icmp.go)
- [pkg/tcpip/network/ipv6/icmp_test.go](pkg/tcpip/network/ipv6/icmp_test.go)
- [pkg/tcpip/network/ipv6/ipv6.go](pkg/tcpip/network/ipv6/ipv6.go)
- [pkg/tcpip/network/ipv6/ipv6_test.go](pkg/tcpip/network/ipv6/ipv6_test.go)
- [pkg/tcpip/network/ipv6/ndp.go](pkg/tcpip/network/ipv6/ndp.go)
- [pkg/tcpip/network/ipv6/ndp_test.go](pkg/tcpip/network/ipv6/ndp_test.go)
- [pkg/tcpip/socketops.go](pkg/tcpip/socketops.go)
- [pkg/tcpip/stack/ndp_test.go](pkg/tcpip/stack/ndp_test.go)
- [pkg/tcpip/stack/nic.go](pkg/tcpip/stack/nic.go)
- [pkg/tcpip/stack/registration.go](pkg/tcpip/stack/registration.go)
- [pkg/tcpip/stack/route.go](pkg/tcpip/stack/route.go)
- [pkg/tcpip/stack/stack.go](pkg/tcpip/stack/stack.go)
- [pkg/tcpip/stack/stack_test.go](pkg/tcpip/stack/stack_test.go)
- [pkg/tcpip/stack/transport_demuxer.go](pkg/tcpip/stack/transport_demuxer.go)
- [pkg/tcpip/stack/transport_test.go](pkg/tcpip/stack/transport_test.go)
- [pkg/tcpip/tcpip.go](pkg/tcpip/tcpip.go)
- [pkg/tcpip/transport/BUILD](pkg/tcpip/transport/BUILD)
- [pkg/tcpip/transport/datagram_test.go](pkg/tcpip/transport/datagram_test.go)
- [pkg/tcpip/transport/icmp/BUILD](pkg/tcpip/transport/icmp/BUILD)
- [pkg/tcpip/transport/icmp/endpoint.go](pkg/tcpip/transport/icmp/endpoint.go)
- [pkg/tcpip/transport/icmp/endpoint_state.go](pkg/tcpip/transport/icmp/endpoint_state.go)
- [pkg/tcpip/transport/icmp/icmp_test.go](pkg/tcpip/transport/icmp/icmp_test.go)
- [pkg/tcpip/transport/internal/network/BUILD](pkg/tcpip/transport/internal/network/BUILD)
- [pkg/tcpip/transport/internal/network/endpoint.go](pkg/tcpip/transport/internal/network/endpoint.go)
- [pkg/tcpip/transport/internal/network/endpoint_state.go](pkg/tcpip/transport/internal/network/endpoint_state.go)
- [pkg/tcpip/transport/internal/network/endpoint_test.go](pkg/tcpip/transport/internal/network/endpoint_test.go)
- [pkg/tcpip/transport/internal/noop/BUILD](pkg/tcpip/transport/internal/noop/BUILD)
- [pkg/tcpip/transport/internal/noop/endpoint.go](pkg/tcpip/transport/internal/noop/endpoint.go)
- [pkg/tcpip/transport/packet/endpoint.go](pkg/tcpip/transport/packet/endpoint.go)
- [pkg/tcpip/transport/packet/endpoint_state.go](pkg/tcpip/transport/packet/endpoint_state.go)
- [pkg/tcpip/transport/raw/BUILD](pkg/tcpip/transport/raw/BUILD)
- [pkg/tcpip/transport/raw/endpoint.go](pkg/tcpip/transport/raw/endpoint.go)
- [pkg/tcpip/transport/raw/endpoint_state.go](pkg/tcpip/transport/raw/endpoint_state.go)
- [pkg/tcpip/transport/raw/protocol.go](pkg/tcpip/transport/raw/protocol.go)
- [pkg/tcpip/transport/raw/raw_test.go](pkg/tcpip/transport/raw/raw_test.go)
- [pkg/tcpip/transport/tcp/BUILD](pkg/tcpip/transport/tcp/BUILD)
- [pkg/tcpip/transport/tcp/accept.go](pkg/tcpip/transport/tcp/accept.go)
- [pkg/tcpip/transport/tcp/connect.go](pkg/tcpip/transport/tcp/connect.go)
- [pkg/tcpip/transport/tcp/dispatcher.go](pkg/tcpip/transport/tcp/dispatcher.go)
- [pkg/tcpip/transport/tcp/endpoint.go](pkg/tcpip/transport/tcp/endpoint.go)
- [pkg/tcpip/transport/tcp/endpoint_state.go](pkg/tcpip/transport/tcp/endpoint_state.go)
- [pkg/tcpip/transport/tcp/forwarder.go](pkg/tcpip/transport/tcp/forwarder.go)
- [pkg/tcpip/transport/tcp/protocol.go](pkg/tcpip/transport/tcp/protocol.go)
- [pkg/tcpip/transport/tcp/rack.go](pkg/tcpip/transport/tcp/rack.go)
- [pkg/tcpip/transport/tcp/rcv.go](pkg/tcpip/transport/tcp/rcv.go)
- [pkg/tcpip/transport/tcp/segment.go](pkg/tcpip/transport/tcp/segment.go)
- [pkg/tcpip/transport/tcp/snd.go](pkg/tcpip/transport/tcp/snd.go)
- [pkg/tcpip/transport/tcp/test/e2e/tcp_test.go](pkg/tcpip/transport/tcp/test/e2e/tcp_test.go)
- [pkg/tcpip/transport/tcp/testing/context/context.go](pkg/tcpip/transport/tcp/testing/context/context.go)
- [pkg/tcpip/transport/udp/BUILD](pkg/tcpip/transport/udp/BUILD)
- [pkg/tcpip/transport/udp/endpoint.go](pkg/tcpip/transport/udp/endpoint.go)
- [pkg/tcpip/transport/udp/endpoint_state.go](pkg/tcpip/transport/udp/endpoint_state.go)
- [pkg/tcpip/transport/udp/udp_test.go](pkg/tcpip/transport/udp/udp_test.go)
- [test/rtnetlink/linux/setlink_test.sh](test/rtnetlink/linux/setlink_test.sh)
- [test/rtnetlink/linux/veth_test.sh](test/rtnetlink/linux/veth_test.sh)
- [test/syscalls/linux/packet_socket.cc](test/syscalls/linux/packet_socket.cc)
- [test/syscalls/linux/packet_socket_dgram.cc](test/syscalls/linux/packet_socket_dgram.cc)
- [test/syscalls/linux/packet_socket_raw.cc](test/syscalls/linux/packet_socket_raw.cc)
- [test/syscalls/linux/raw_socket.cc](test/syscalls/linux/raw_socket.cc)
- [test/syscalls/linux/raw_socket_hdrincl.cc](test/syscalls/linux/raw_socket_hdrincl.cc)
- [test/syscalls/linux/raw_socket_icmp.cc](test/syscalls/linux/raw_socket_icmp.cc)
- [test/syscalls/linux/socket_generic_stress.cc](test/syscalls/linux/socket_generic_stress.cc)
- [test/syscalls/linux/socket_inet_loopback.cc](test/syscalls/linux/socket_inet_loopback.cc)
- [test/syscalls/linux/socket_ipv4_datagram_based_socket_unbound_loopback.cc](test/syscalls/linux/socket_ipv4_datagram_based_socket_unbound_loopback.cc)
- [test/syscalls/linux/socket_ipv6_udp_unbound_external_networking.h](test/syscalls/linux/socket_ipv6_udp_unbound_external_networking.h)
- [test/syscalls/linux/tcp_socket.cc](test/syscalls/linux/tcp_socket.cc)
- [test/syscalls/linux/udp_socket.cc](test/syscalls/linux/udp_socket.cc)
- [test/util/capability_util.h](test/util/capability_util.h)
- [test/util/fuchsia_capability_util.cc](test/util/fuchsia_capability_util.cc)
- [test/util/linux_capability_util.cc](test/util/linux_capability_util.cc)
- [test/util/socket_util.cc](test/util/socket_util.cc)
- [test/util/socket_util.h](test/util/socket_util.h)

</details>



This document describes the implementation of transport layer protocols (UDP, ICMP, Raw sockets) and network layer protocols (IPv4, IPv6, ARP, NDP) in gVisor's userspace network stack. For TCP implementation details, see [TCP Implementation](5.2). For socket-level APIs that wrap these protocols, see [Socket Implementation](5.4). For overall network stack architecture, see [Network Stack Architecture](5.1).

## Protocol Hierarchy

The network stack implements a layered protocol architecture where network layer protocols (IPv4, IPv6) handle IP packet processing and routing, while transport layer protocols (UDP, ICMP, raw sockets) handle port demultiplexing and application-level communication.

Title: gVisor Protocol Layering
```mermaid
graph TB
    subgraph "Application Layer"
        App["Application<br/>Socket API"]
    end
    
    subgraph "Transport Layer"
        UDP["UDP Endpoint<br/>udp.endpoint"]
        ICMP["ICMP Endpoint<br/>icmp.endpoint"]
        Raw["Raw Socket<br/>raw.endpoint"]
        TCP["TCP Endpoint<br/>tcp.Endpoint"]
    end
    
    subgraph "Network Layer"
        IPv4EP["IPv4 Endpoint<br/>ipv4.endpoint"]
        IPv6EP["IPv6 Endpoint<br/>ipv6.endpoint"]
    end
    
    subgraph "Stack Core"
        Demux["Transport Demuxer<br/>stack.transportDemuxer"]
        NIC["Network Interface<br/>stack.nic"]
    end
    
    subgraph "Link Layer"
        LinkEP["Link Endpoint<br/>stack.LinkEndpoint"]
    end
    
    App --> UDP
    App --> ICMP
    App --> Raw
    App --> TCP
    
    UDP --> Demux
    ICMP --> Demux
    Raw --> Demux
    TCP --> Demux
    
    Demux --> IPv4EP
    Demux --> IPv6EP
    
    IPv4EP --> NIC
    IPv6EP --> NIC
    
    NIC --> LinkEP
```

**Sources:** [pkg/tcpip/stack/stack.go:74-202](), [pkg/tcpip/stack/nic.go:37-98]()

## Network Layer Protocols

### IPv4 Protocol

The IPv4 protocol is implemented by the `ipv4.protocol` and `ipv4.endpoint` types. Each NIC has one IPv4 endpoint that handles all IPv4 packet processing for that interface [pkg/tcpip/network/ipv4/ipv4.go:167-190]().

#### IPv4 Endpoint Structure

Title: IPv4 Endpoint Internal State
```mermaid
graph TB
    subgraph "ipv4.endpoint"
        Enabled["enabled: atomicbitops.Uint32<br/>Enable/disable state"]
        Forwarding["forwarding: atomicbitops.Uint32<br/>IP forwarding flag"]
        AddressState["addressableEndpointState<br/>Address management"]
        IGMP["igmp: igmpState<br/>Multicast group management"]
        Stats["stats: sharedStats<br/>Protocol statistics"]
    end
    
    subgraph "Capabilities"
        AddrEP["AddressableEndpoint<br/>Address assignment"]
        GroupEP["GroupAddressableEndpoint<br/>Multicast groups"]
        FwdEP["ForwardingNetworkEndpoint<br/>Packet forwarding"]
        LinkResEP["LinkResolvableNetworkEndpoint<br/>ARP resolution"]
    end
    
    Enabled --> AddrEP
    AddressState --> AddrEP
    IGMP --> GroupEP
    Forwarding --> FwdEP
```

Key components:
- **Address Management**: The `addressableEndpointState` maintains a list of assigned IPv4 addresses and handles address lookups [pkg/tcpip/network/ipv4/ipv4.go:110-110]().
- **IGMP State**: Manages multicast group memberships and sends IGMP messages [pkg/tcpip/network/ipv4/ipv4.go:113-113]().
- **Forwarding**: When enabled, the endpoint forwards packets not destined for local addresses [pkg/tcpip/network/ipv4/ipv4.go:219-221]().
- **Statistics**: Tracks packets sent, received, dropped, and protocol-specific errors [pkg/tcpip/network/ipv4/ipv4.go:180-183]().

**Sources:** [pkg/tcpip/network/ipv4/ipv4.go:88-114](), [pkg/tcpip/network/ipv4/ipv4.go:167-190]()

#### ARP (Address Resolution Protocol)

ARP is used to resolve IPv4 addresses to link-layer (MAC) addresses. It is implemented in the `arp` package and integrated via the `LinkAddressResolver` interface [pkg/tcpip/network/arp/arp.go:1-100]().

### IPv6 Protocol

The IPv6 protocol implementation includes features like extension headers, NDP (Neighbor Discovery Protocol), and MLD (Multicast Listener Discovery).

#### IPv6 Endpoint Structure

Title: IPv6 Endpoint Internal State
```mermaid
graph TB
    subgraph "ipv6.endpoint"
        Enabled6["enabled: atomicbitops.Uint32"]
        Forwarding6["forwarding: atomicbitops.Uint32"]
        MulticastFwd["multicastForwarding: atomicbitops.Uint32"]
        
        MU["mu: endpointMu"]
        AddrState6["addressableEndpointState"]
        NDP["ndp: ndpState<br/>Neighbor Discovery"]
        MLD["mld: mldState<br/>Multicast Listener Discovery"]
        
        DAD["dad: endpointDAD<br/>Duplicate Address Detection"]
    end
    
    subgraph "IPv6 Features"
        ExtHeaders["Extension Headers<br/>Hop-by-hop, Routing, Fragment"]
        SLAAC["SLAAC<br/>Stateless Address Autoconfiguration"]
        TempAddr["Temporary Addresses<br/>Privacy extensions"]
    end
    
    MU --> AddrState6
    MU --> NDP
    MU --> MLD
    
    NDP --> SLAAC
    NDP --> TempAddr
    DAD --> SLAAC
```

IPv6-specific features:
- **NDP State**: Handles router/neighbor solicitation and advertisement [pkg/tcpip/network/ipv6/ipv6.go:188-188]().
- **MLD State**: Manages IPv6 multicast group memberships [pkg/tcpip/network/ipv6/ipv6.go:189-189]().
- **DAD**: Performs duplicate address detection before assigning addresses [pkg/tcpip/network/ipv6/ipv6.go:193-202]().
- **Policy Table**: Implements RFC 6724 default policy table for source address selection [pkg/tcpip/network/ipv6/ipv6.go:69-159]().

**Sources:** [pkg/tcpip/network/ipv6/ipv6.go:184-223](), [pkg/tcpip/network/ipv6/ndp.go:1-200]()

## Transport Layer Protocols

### UDP Protocol

UDP provides connectionless, unreliable datagram delivery. The implementation uses a simple receive queue and integrates with the `network.Endpoint` helper for common datagram logic.

#### UDP Endpoint Structure

Title: UDP Endpoint Components
```mermaid
graph TB
    subgraph "udp.endpoint"
        Stack["stack: *stack.Stack"]
        WaiterQ["waiterQueue: *waiter.Queue"]
        Net["net: network.Endpoint<br/>Network-layer interface"]
        
        RcvMu["rcvMu: sync.Mutex"]
        RcvList["rcvList: udpPacketList<br/>Received packet queue"]
        RcvBufSize["rcvBufSize: int<br/>Receive buffer usage"]
        RcvClosed["rcvClosed: bool"]
        
        Mu["mu: sync.RWMutex"]
        PortFlags["portFlags: ports.Flags"]
        LocalPort["localPort: uint16"]
        RemotePort["remotePort: uint16"]
    end
    
    RcvMu --> RcvList
    RcvMu --> RcvBufSize
```

Key components:
- **Receive Queue**: `rcvList` holds `udpPacket` structures waiting to be read by the application [pkg/tcpip/transport/udp/endpoint.go:74]().
- **Network Endpoint Helper**: `net` (of type `network.Endpoint`) handles routing, addressing, and common socket options like multicast loopback [pkg/tcpip/transport/udp/endpoint.go:66]().
- **Buffer Management**: `rcvBufSize` tracks memory usage to enforce limits set via `SO_RCVBUF` [pkg/tcpip/transport/udp/endpoint.go:75]().

**Sources:** [pkg/tcpip/transport/udp/endpoint.go:59-106]()

#### UDP Send and Receive

- **Read**: Consumes packets from `rcvList`. If the list is empty, it returns `ErrWouldBlock` unless the endpoint is closed [pkg/tcpip/transport/udp/endpoint.go:217-234]().
- **Write**: Uses the `net` helper to find a route and send data. It supports both connected and unconnected writes [pkg/tcpip/transport/udp/endpoint.go:117-118]().

### ICMP Protocol

ICMP endpoints provide access to control messages. Applications can create ICMP sockets to send/receive Echo messages, while the stack handles errors internally.

**Sources:** [pkg/tcpip/transport/icmp/endpoint.go:50-120](), [pkg/tcpip/network/ipv4/icmp.go:1-100]()

### TCP Protocol State

TCP endpoints maintain complex state machines defined in `EndpointState` [pkg/tcpip/transport/tcp/endpoint.go:44-65]().

| State | Description |
| :--- | :--- |
| `StateEstablished` | Connection fully established [pkg/tcpip/transport/tcp/endpoint.go:48](). |
| `StateSynSent` | Initial SYN sent [pkg/tcpip/transport/tcp/endpoint.go:49](). |
| `StateListen` | Endpoint is listening for connections [pkg/tcpip/transport/tcp/endpoint.go:57](). |
| `StateConnecting` | Internal state: Connect() called, SYN not yet sent [pkg/tcpip/transport/tcp/endpoint.go:63](). |

**Sources:** [pkg/tcpip/transport/tcp/endpoint.go:38-65]()

## Transport Endpoint State Save/Restore

gVisor supports transparent save and restore of network endpoints by serializing protocol state.

### TCP S/R Details
- **Handshake State**: The `handshake` struct captures `iss` (initial send sequence), `rcvWnd`, and window scales [pkg/tcpip/transport/tcp/connect.go:72-123]().
- **Sender State**: `TCPSenderState` includes congestion window (`Cwnd`), slow start threshold (`Ssthresh`), and retransmission timers [pkg/tcpip/transport/tcp/snd.go:101-190]().
- **SYN Cookies**: Listening endpoints use `listenContext` to generate and validate cookies, including random nonces [pkg/tcpip/transport/tcp/accept.go:72-101]().

**Sources:** [pkg/tcpip/transport/tcp/connect.go:72-123](), [pkg/tcpip/transport/tcp/snd.go:98-190](), [pkg/tcpip/transport/tcp/accept.go:72-127]()

## Protocol Registration

Protocols are registered with the `Stack` during initialization via `TransportProtocolFactory` and `NetworkProtocolFactory` [pkg/tcpip/stack/stack.go:204-208]().

Title: Stack Protocol Registration Map
```mermaid
graph LR
    S["stack.Stack"]
    TP["transportProtocols<br/>map[TransportProtocolNumber]"]
    NP["networkProtocols<br/>map[NetworkProtocolNumber]"]
    
    S --> TP
    S --> NP
    
    TP --> UDP_P["udp.protocol"]
    TP --> TCP_P["tcp.protocol"]
    
    NP --> IPv4_P["ipv4.protocol"]
    NP --> IPv6_P["ipv6.protocol"]
```

**Sources:** [pkg/tcpip/stack/stack.go:75-76](), [pkg/tcpip/stack/registration.go:1-73]()

---

# Page: Socket Implementation

# Socket Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/abi/linux/fcntl.go](pkg/abi/linux/fcntl.go)
- [pkg/abi/linux/netlink_route.go](pkg/abi/linux/netlink_route.go)
- [pkg/abi/linux/socket.go](pkg/abi/linux/socket.go)
- [pkg/sentry/fsimpl/gofer/socket.go](pkg/sentry/fsimpl/gofer/socket.go)
- [pkg/sentry/inet/inet.go](pkg/sentry/inet/inet.go)
- [pkg/sentry/inet/test_stack.go](pkg/sentry/inet/test_stack.go)
- [pkg/sentry/kernel/fasync/BUILD](pkg/sentry/kernel/fasync/BUILD)
- [pkg/sentry/kernel/fasync/fasync.go](pkg/sentry/kernel/fasync/fasync.go)
- [pkg/sentry/kernel/fd_table.go](pkg/sentry/kernel/fd_table.go)
- [pkg/sentry/kernel/fd_table_test.go](pkg/sentry/kernel/fd_table_test.go)
- [pkg/sentry/kernel/fd_table_unsafe.go](pkg/sentry/kernel/fd_table_unsafe.go)
- [pkg/sentry/socket/control/BUILD](pkg/sentry/socket/control/BUILD)
- [pkg/sentry/socket/control/control.go](pkg/sentry/socket/control/control.go)
- [pkg/sentry/socket/control/control_test.go](pkg/sentry/socket/control/control_test.go)
- [pkg/sentry/socket/hostinet/BUILD](pkg/sentry/socket/hostinet/BUILD)
- [pkg/sentry/socket/hostinet/socket.go](pkg/sentry/socket/hostinet/socket.go)
- [pkg/sentry/socket/hostinet/socket_unsafe.go](pkg/sentry/socket/hostinet/socket_unsafe.go)
- [pkg/sentry/socket/hostinet/sockopt.go](pkg/sentry/socket/hostinet/sockopt.go)
- [pkg/sentry/socket/hostinet/stack.go](pkg/sentry/socket/hostinet/stack.go)
- [pkg/sentry/socket/netlink/BUILD](pkg/sentry/socket/netlink/BUILD)
- [pkg/sentry/socket/netlink/provider.go](pkg/sentry/socket/netlink/provider.go)
- [pkg/sentry/socket/netlink/route/BUILD](pkg/sentry/socket/netlink/route/BUILD)
- [pkg/sentry/socket/netlink/route/protocol.go](pkg/sentry/socket/netlink/route/protocol.go)
- [pkg/sentry/socket/netlink/socket.go](pkg/sentry/socket/netlink/socket.go)
- [pkg/sentry/socket/netlink/uevent/BUILD](pkg/sentry/socket/netlink/uevent/BUILD)
- [pkg/sentry/socket/netlink/uevent/protocol.go](pkg/sentry/socket/netlink/uevent/protocol.go)
- [pkg/sentry/socket/netstack/BUILD](pkg/sentry/socket/netstack/BUILD)
- [pkg/sentry/socket/netstack/packetmmap/BUILD](pkg/sentry/socket/netstack/packetmmap/BUILD)
- [pkg/sentry/socket/netstack/packetmmap/endpoint.go](pkg/sentry/socket/netstack/packetmmap/endpoint.go)
- [pkg/sentry/socket/netstack/packetmmap/endpoint_state.go](pkg/sentry/socket/netstack/packetmmap/endpoint_state.go)
- [pkg/sentry/socket/netstack/packetmmap/ring_buffer.go](pkg/sentry/socket/netstack/packetmmap/ring_buffer.go)
- [pkg/sentry/socket/netstack/stack.go](pkg/sentry/socket/netstack/stack.go)
- [pkg/sentry/socket/socket.go](pkg/sentry/socket/socket.go)
- [pkg/sentry/socket/socket_state.go](pkg/sentry/socket/socket_state.go)
- [pkg/sentry/socket/unix/BUILD](pkg/sentry/socket/unix/BUILD)
- [pkg/sentry/socket/unix/io.go](pkg/sentry/socket/unix/io.go)
- [pkg/sentry/socket/unix/transport/BUILD](pkg/sentry/socket/unix/transport/BUILD)
- [pkg/sentry/socket/unix/transport/connectioned.go](pkg/sentry/socket/unix/transport/connectioned.go)
- [pkg/sentry/socket/unix/transport/connectioned_state.go](pkg/sentry/socket/unix/transport/connectioned_state.go)
- [pkg/sentry/socket/unix/transport/connectionless.go](pkg/sentry/socket/unix/transport/connectionless.go)
- [pkg/sentry/socket/unix/transport/connectionless_state.go](pkg/sentry/socket/unix/transport/connectionless_state.go)
- [pkg/sentry/socket/unix/transport/host.go](pkg/sentry/socket/unix/transport/host.go)
- [pkg/sentry/socket/unix/transport/host_unsafe.go](pkg/sentry/socket/unix/transport/host_unsafe.go)
- [pkg/sentry/socket/unix/transport/queue.go](pkg/sentry/socket/unix/transport/queue.go)
- [pkg/sentry/socket/unix/transport/unix.go](pkg/sentry/socket/unix/transport/unix.go)
- [pkg/sentry/socket/unix/unix.go](pkg/sentry/socket/unix/unix.go)
- [pkg/sentry/syscalls/linux/sys_file.go](pkg/sentry/syscalls/linux/sys_file.go)
- [pkg/sentry/syscalls/linux/sys_socket.go](pkg/sentry/syscalls/linux/sys_socket.go)
- [pkg/tcpip/adapters/gonet/BUILD](pkg/tcpip/adapters/gonet/BUILD)
- [pkg/tcpip/adapters/gonet/gonet.go](pkg/tcpip/adapters/gonet/gonet.go)
- [pkg/tcpip/adapters/gonet/gonet_test.go](pkg/tcpip/adapters/gonet/gonet_test.go)
- [pkg/tcpip/sample/tun_tcp_connect/main.go](pkg/tcpip/sample/tun_tcp_connect/main.go)
- [pkg/tcpip/sample/tun_tcp_echo/main.go](pkg/tcpip/sample/tun_tcp_echo/main.go)
- [pkg/tcpip/stack/icmp_rate_limit.go](pkg/tcpip/stack/icmp_rate_limit.go)
- [pkg/tcpip/tcpip_state.go](pkg/tcpip/tcpip_state.go)
- [pkg/tcpip/transport/udp/forwarder.go](pkg/tcpip/transport/udp/forwarder.go)
- [pkg/waiter/waiter.go](pkg/waiter/waiter.go)
- [test/syscalls/linux/fcntl.cc](test/syscalls/linux/fcntl.cc)
- [test/syscalls/linux/ioctl.cc](test/syscalls/linux/ioctl.cc)
- [test/syscalls/linux/packet_mmap.cc](test/syscalls/linux/packet_mmap.cc)
- [test/syscalls/linux/socket_generic_test_cases.cc](test/syscalls/linux/socket_generic_test_cases.cc)
- [test/syscalls/linux/socket_ip_udp_generic.cc](test/syscalls/linux/socket_ip_udp_generic.cc)
- [test/syscalls/linux/socket_ipv4_datagram_based_socket_unbound.cc](test/syscalls/linux/socket_ipv4_datagram_based_socket_unbound.cc)
- [test/syscalls/linux/socket_ipv4_udp_unbound.cc](test/syscalls/linux/socket_ipv4_udp_unbound.cc)
- [test/syscalls/linux/socket_netdevice.cc](test/syscalls/linux/socket_netdevice.cc)
- [test/syscalls/linux/socket_netlink_route.cc](test/syscalls/linux/socket_netlink_route.cc)
- [test/syscalls/linux/socket_netlink_route_util.cc](test/syscalls/linux/socket_netlink_route_util.cc)
- [test/syscalls/linux/socket_netlink_route_util.h](test/syscalls/linux/socket_netlink_route_util.h)
- [test/syscalls/linux/socket_unix_dgram.cc](test/syscalls/linux/socket_unix_dgram.cc)
- [test/syscalls/linux/socket_unix_seqpacket.cc](test/syscalls/linux/socket_unix_seqpacket.cc)
- [test/syscalls/linux/socket_unix_stream.cc](test/syscalls/linux/socket_unix_stream.cc)

</details>



## Purpose and Scope

This document describes the socket implementation layer in gVisor's networking stack. It explains how sockets provide the interface between userspace applications and the underlying network protocols, covering the socket API, endpoint abstractions, and socket option handling. It details the distinction between netstack-backed sockets and host-passthrough (`hostinet`) sockets, as well as specialized implementations like Unix domain sockets and Netlink sockets.

## Socket Architecture Overview

gVisor implements sockets as the primary interface for applications to perform network operations. The socket layer bridges the syscall interface (in the Sentry) with the userspace network stack (netstack) or host stack, translating high-level socket operations into transport-layer endpoint operations.

### Socket Abstraction Layer

The Sentry provides a common `socket.Socket` interface that extends the Virtual File System (VFS) `vfs.FileDescriptionImpl`. This allows sockets to behave like files for operations like `read(2)`, `write(2)`, and `close(2)`, while supporting socket-specific operations like `bind(2)`, `listen(2)`, and `setsockopt(2)`.

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Syscall Entry** | `Socket` | Implements `socket(2)` syscall logic. [pkg/sentry/syscalls/linux/sys_socket.go:178-207]() |
| **Interface** | `socket.Socket` | Common interface for all socket implementations. [pkg/sentry/socket/socket.go:18-39]() |
| **Unix Socket** | `unix.Socket` | Implements AF_UNIX family using internal transport. [pkg/sentry/socket/unix/unix.go:51-68]() |
| **Host Socket** | `hostinet.Socket` | Forwards operations to host kernel FDs. [pkg/sentry/socket/hostinet/socket.go:104-144]() |
| **Netlink Socket** | `netlink.Socket` | Implements AF_NETLINK for kernel/user communication. [pkg/sentry/socket/netlink/socket.go:78-134]() |

### Code-to-Entity Mapping

The following diagram bridges the system concepts to specific code structures.

**Socket Interface and Implementations**
```mermaid
graph TD
    subgraph "VFS Layer"
        VFSFD["vfs.FileDescription"]
    end

    subgraph "Socket Interface"
        SocketIface["socket.Socket (Interface)"]
    end

    subgraph "Implementations"
        HostSock["hostinet.Socket"]
        UnixSock["unix.Socket"]
        NetlinkSock["netlink.Socket"]
    end

    subgraph "Backends"
        HostFD["Host FD (Raw Syscalls)"]
        UnixTrans["transport.Endpoint (Internal)"]
        NetlinkTrans["transport.Endpoint (Connectionless)"]
    end

    VFSFD --> SocketIface
    SocketIface --> HostSock
    SocketIface --> UnixSock
    SocketIface --> NetlinkSock

    HostSock --> HostFD
    UnixSock --> UnixTrans
    NetlinkSock --> NetlinkTrans
```
**Sources:** [pkg/sentry/socket/socket.go:18-39](), [pkg/sentry/socket/hostinet/socket.go:104-144](), [pkg/sentry/socket/unix/unix.go:51-68](), [pkg/sentry/socket/netlink/socket.go:78-134]()

---

## Netstack vs. Hostinet

gVisor supports two primary modes for Internet protocol (AF_INET/AF_INET6) sockets.

### Netstack Sockets
These are the default. The networking logic resides entirely within the Sentry's userspace stack (`pkg/tcpip`). This provides the highest level of isolation, as the host kernel only sees a single connection (or raw packets) from the sandbox. The `netstack.Stack` wraps the underlying `stack.Stack`. [pkg/sentry/socket/netstack/stack.go:45-57]()

### Hostinet Sockets
When configured, `hostinet` allows the Sentry to open sockets directly on the host. This is often used for performance or when specific host networking features are required.
- **FD Management**: The `hostinet.Socket` holds a real host file descriptor (`fd int`). [pkg/sentry/socket/hostinet/socket.go:139-140]()
- **Non-blocking**: The host FD must have `O_NONBLOCK` so the Sentry can manage blocking behavior independently using its own waiter system. [pkg/sentry/socket/hostinet/socket.go:137-138]()
- **Allowed Types**: Hostinet restricts which socket types can be opened via `AllowedSocketTypes` and `AllowedRawSocketTypes`. [pkg/sentry/socket/hostinet/socket.go:71-98]()

**Sources:** [pkg/sentry/socket/hostinet/socket.go:104-144](), [pkg/sentry/socket/hostinet/stack.go:51-63](), [pkg/sentry/socket/netstack/stack.go:45-57]()

---

## Unix Domain Sockets (AF_UNIX)

Unix domain sockets are implemented using an internal transport layer that does not rely on the network stack's IP logic.

### Transport Endpoints
The implementation is split into two types of endpoints:
1.  **Connectioned**: Used for `SOCK_STREAM` and `SOCK_SEQPACKET`. Managed by `connectionedEndpoint`. [pkg/sentry/socket/unix/transport/connectioned.go:94-129]()
2.  **Connectionless**: Used for `SOCK_DGRAM`. Managed by `connectionlessEndpoint`. [pkg/sentry/socket/unix/transport/connectionless.go:31-33]()

### Abstract Namespace
Unix sockets support "abstract" addresses (starting with a null byte). These are managed in the `inet.Namespace` via `AbstractSockets`. If a socket is bound to an abstract name, it is tracked for removal on release. [pkg/sentry/socket/unix/unix.go:124-126]()

### Socket Pairs
`socketpair(2)` creates two connected `connectionedEndpoint` instances. They share internal queues where one's reader is the other's writer. [pkg/sentry/socket/unix/transport/connectioned.go:156-185]()

**Sources:** [pkg/sentry/socket/unix/unix.go:51-68](), [pkg/sentry/socket/unix/transport/connectioned.go:94-129](), [pkg/sentry/socket/unix/transport/connectionless.go:31-33]()

---

## Netlink Sockets (AF_NETLINK)

Netlink sockets are used for communication between the kernel (Sentry) and userspace. gVisor implements several Netlink protocols, most notably `NETLINK_ROUTE`.

### Implementation Details
- **Buffering**: Netlink uses a connectionless datagram unix endpoint (`transport.Endpoint`) to buffer messages sent from the kernel to userspace. [pkg/sentry/socket/netlink/socket.go:95-97]()
- **Port Management**: The `port.Manager` handles the allocation of Netlink port IDs. [pkg/sentry/socket/netlink/socket.go:119-121]()
- **Multicast**: Sockets can join multicast groups, which are tracked in the `NetlinkMcastTable` within the network namespace. [pkg/sentry/socket/netlink/socket.go:186-190]()

### Netlink Route
The `NETLINK_ROUTE` protocol allows applications to query and modify network interfaces, addresses, and routes.
- **Interface Events**: The `netstack.Stack` publishes interface change and delete events to Netlink subscribers via `eventSubscriber`. [pkg/sentry/socket/netstack/stack.go:86-100]()
- **Socket Creation**: Netlink sockets are initialized with a dummy transport endpoint that is then connected to a kernel connection. [pkg/sentry/socket/netlink/socket.go:142-171]()

**Sources:** [pkg/sentry/socket/netlink/socket.go:78-134](), [pkg/sentry/socket/netstack/stack.go:45-100](), [pkg/sentry/socket/netlink/socket.go:142-171]()

---

## Waiter and Event System

gVisor uses a non-blocking model for host and internal interactions. The `waiter` package provides the infrastructure for blocking syscalls.

### Readiness and Polling
Sockets implement the `waiter.Waitable` interface. When a syscall (like `read`) would block, the task registers a `waiter.Entry` in the socket's `waiter.Queue`. For example, `blockingAccept` registers for `ReadableEvents`. [pkg/sentry/socket/unix/unix.go:151-168]()

### Host Event Integration
For `hostinet` sockets, the Sentry must bridge host FD events to the Sentry's internal queue.
- **fdnotifier**: The `fdnotifier` package adds the host FD to an internal epoll instance. [pkg/sentry/socket/hostinet/socket.go:160-162]()
- **Persistent Events**: To optimize performance, `hostinet` sockets use a `persistentEntry` to avoid frequent registration/unregistration in the host epoll during repeated polls. [pkg/sentry/socket/hostinet/socket.go:120-135]()

**Sources:** [pkg/sentry/socket/hostinet/socket.go:118-144](), [pkg/sentry/socket/unix/unix.go:151-168]()

---

## Control Messages (Ancillary Data)

Control messages (`cmsg`) allow passing metadata alongside data in `sendmsg(2)` and `recvmsg(2)`.

### SCM_RIGHTS (FD Passing)
Unix domain sockets support passing file descriptors. The `RightsControlMessage` interface handles the cloning and releasing of these FDs. [pkg/sentry/socket/unix/transport/unix.go:42-48]()

### SCM_CREDENTIALS
Allows passing process credentials (PID, UID, GID).
- **ControlMessages**: A struct containing both `Rights` and `Credentials`. [pkg/sentry/socket/unix/transport/unix.go:69-75]()
- **Coalescing**: Implementation hints like `Creds` and `NumRights` in `RecvArgs` help determine if control messages can be coalesced. [pkg/sentry/socket/unix/transport/unix.go:102-124]()

**Sources:** [pkg/sentry/socket/unix/transport/unix.go:39-99](), [pkg/sentry/syscalls/linux/sys_socket.go:88-113]()

---

## Socket Option Handling

Socket options are handled at multiple levels: the generic VFS layer, the socket implementation layer, and finally the transport layer.

### Implementation Flow
1.  **Syscall**: `Socket` syscall creates the FD and sets initial flags like `SOCK_NONBLOCK`. [pkg/sentry/syscalls/linux/sys_socket.go:178-207]()
2.  **VFS Dispatch**: The `vfs.FileDescription` calls the implementation's method (e.g., `Socket.GetSockOpt`).
3.  **Netstack Integration**: For Unix sockets, `GetSockOpt` calls into `netstack.GetSockOptSocket` for standard `SOL_SOCKET` options. [pkg/sentry/socket/unix/unix.go:142-147]()

**Socket Option Logic**
```mermaid
sequenceDiagram
    participant App as Application
    participant Sys as Syscall (sys_socket.go)
    participant Sock as Socket Implementation (unix/netstack)
    participant Trans as Transport Endpoint

    App->>Sys: setsockopt(fd, level, name, val)
    Sys->>Sock: SetSockOpt(t, level, name, val)
    alt level == SOL_SOCKET
        Sock->>Sock: Handle generic options via netstack helpers
    else level == Protocol Specific
        Sock->>Trans: SetOption(name, val)
    end
    Trans-->>Sock: Success/Error
    Sock-->>Sys: Success/Error
    Sys-->>App: Return Code
```

**Sources:** [pkg/sentry/socket/unix/unix.go:142-147](), [pkg/sentry/syscalls/linux/sys_socket.go:178-207](), [pkg/sentry/socket/hostinet/socket.go:188-190]()

---

# Page: Packet Filtering and Network Configuration

# Packet Filtering and Network Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/abi/linux/ioctl_tun.go](pkg/abi/linux/ioctl_tun.go)
- [pkg/abi/linux/netfilter.go](pkg/abi/linux/netfilter.go)
- [pkg/abi/linux/netfilter_ipv6.go](pkg/abi/linux/netfilter_ipv6.go)
- [pkg/abi/linux/nf_tables.go](pkg/abi/linux/nf_tables.go)
- [pkg/sentry/devices/memdev/full.go](pkg/sentry/devices/memdev/full.go)
- [pkg/sentry/devices/memdev/null.go](pkg/sentry/devices/memdev/null.go)
- [pkg/sentry/devices/memdev/random.go](pkg/sentry/devices/memdev/random.go)
- [pkg/sentry/devices/memdev/zero.go](pkg/sentry/devices/memdev/zero.go)
- [pkg/sentry/devices/tundev/BUILD](pkg/sentry/devices/tundev/BUILD)
- [pkg/sentry/devices/tundev/tundev.go](pkg/sentry/devices/tundev/tundev.go)
- [pkg/sentry/socket/netfilter/BUILD](pkg/sentry/socket/netfilter/BUILD)
- [pkg/sentry/socket/netfilter/accept_blob](pkg/sentry/socket/netfilter/accept_blob)
- [pkg/sentry/socket/netfilter/extensions.go](pkg/sentry/socket/netfilter/extensions.go)
- [pkg/sentry/socket/netfilter/ipv4.go](pkg/sentry/socket/netfilter/ipv4.go)
- [pkg/sentry/socket/netfilter/ipv6.go](pkg/sentry/socket/netfilter/ipv6.go)
- [pkg/sentry/socket/netfilter/netfilter.go](pkg/sentry/socket/netfilter/netfilter.go)
- [pkg/sentry/socket/netfilter/owner_matcher.go](pkg/sentry/socket/netfilter/owner_matcher.go)
- [pkg/sentry/socket/netfilter/owner_matcher_v1.go](pkg/sentry/socket/netfilter/owner_matcher_v1.go)
- [pkg/sentry/socket/netfilter/targets.go](pkg/sentry/socket/netfilter/targets.go)
- [pkg/sentry/socket/netfilter/tcp_matcher.go](pkg/sentry/socket/netfilter/tcp_matcher.go)
- [pkg/sentry/socket/netfilter/udp_matcher.go](pkg/sentry/socket/netfilter/udp_matcher.go)
- [pkg/sentry/socket/netlink/netfilter/protocol.go](pkg/sentry/socket/netlink/netfilter/protocol.go)
- [pkg/sentry/socket/netlink/nlmsg/message.go](pkg/sentry/socket/netlink/nlmsg/message.go)
- [pkg/sentry/socket/netlink/nlmsg/message_test.go](pkg/sentry/socket/netlink/nlmsg/message_test.go)
- [pkg/sentry/socket/netstack/tun.go](pkg/sentry/socket/netstack/tun.go)
- [pkg/tcpip/link/tun/device.go](pkg/tcpip/link/tun/device.go)
- [pkg/tcpip/nftables/BUILD](pkg/tcpip/nftables/BUILD)
- [pkg/tcpip/nftables/nft_bitwise.go](pkg/tcpip/nftables/nft_bitwise.go)
- [pkg/tcpip/nftables/nft_byteorder.go](pkg/tcpip/nftables/nft_byteorder.go)
- [pkg/tcpip/nftables/nft_comparison.go](pkg/tcpip/nftables/nft_comparison.go)
- [pkg/tcpip/nftables/nft_counter.go](pkg/tcpip/nftables/nft_counter.go)
- [pkg/tcpip/nftables/nft_immediate.go](pkg/tcpip/nftables/nft_immediate.go)
- [pkg/tcpip/nftables/nft_last.go](pkg/tcpip/nftables/nft_last.go)
- [pkg/tcpip/nftables/nft_meta.go](pkg/tcpip/nftables/nft_meta.go)
- [pkg/tcpip/nftables/nft_metaload.go](pkg/tcpip/nftables/nft_metaload.go)
- [pkg/tcpip/nftables/nft_metaset.go](pkg/tcpip/nftables/nft_metaset.go)
- [pkg/tcpip/nftables/nft_nat.go](pkg/tcpip/nftables/nft_nat.go)
- [pkg/tcpip/nftables/nft_payload.go](pkg/tcpip/nftables/nft_payload.go)
- [pkg/tcpip/nftables/nft_payload_load.go](pkg/tcpip/nftables/nft_payload_load.go)
- [pkg/tcpip/nftables/nft_payload_set.go](pkg/tcpip/nftables/nft_payload_set.go)
- [pkg/tcpip/nftables/nft_ranged.go](pkg/tcpip/nftables/nft_ranged.go)
- [pkg/tcpip/nftables/nft_route.go](pkg/tcpip/nftables/nft_route.go)
- [pkg/tcpip/nftables/nftables.go](pkg/tcpip/nftables/nftables.go)
- [pkg/tcpip/nftables/nftables_attrs.go](pkg/tcpip/nftables/nftables_attrs.go)
- [pkg/tcpip/nftables/nftables_set.go](pkg/tcpip/nftables/nftables_set.go)
- [pkg/tcpip/nftables/nftables_test.go](pkg/tcpip/nftables/nftables_test.go)
- [pkg/tcpip/nftables/nftables_types.go](pkg/tcpip/nftables/nftables_types.go)
- [pkg/tcpip/nftables/nftinterp.go](pkg/tcpip/nftables/nftinterp.go)
- [pkg/tcpip/nftables/nftinterp_test.go](pkg/tcpip/nftables/nftinterp_test.go)
- [pkg/tcpip/stack/BUILD](pkg/tcpip/stack/BUILD)
- [pkg/tcpip/stack/conntrack.go](pkg/tcpip/stack/conntrack.go)
- [pkg/tcpip/stack/conntrack_test.go](pkg/tcpip/stack/conntrack_test.go)
- [pkg/tcpip/stack/iptables.go](pkg/tcpip/stack/iptables.go)
- [pkg/tcpip/stack/iptables_targets.go](pkg/tcpip/stack/iptables_targets.go)
- [pkg/tcpip/stack/iptables_test.go](pkg/tcpip/stack/iptables_test.go)
- [pkg/tcpip/stack/iptables_types.go](pkg/tcpip/stack/iptables_types.go)
- [pkg/tcpip/stack/nat.go](pkg/tcpip/stack/nat.go)
- [pkg/tcpip/stack/packet_buffer.go](pkg/tcpip/stack/packet_buffer.go)
- [pkg/tcpip/tests/integration/iptables_test.go](pkg/tcpip/tests/integration/iptables_test.go)
- [pkg/tcpip/tests/utils/BUILD](pkg/tcpip/tests/utils/BUILD)
- [pkg/tcpip/tests/utils/utils.go](pkg/tcpip/tests/utils/utils.go)
- [test/iptables/BUILD](test/iptables/BUILD)
- [test/iptables/filter_input.go](test/iptables/filter_input.go)
- [test/iptables/filter_output.go](test/iptables/filter_output.go)
- [test/iptables/iptables.go](test/iptables/iptables.go)
- [test/iptables/iptables_test.go](test/iptables/iptables_test.go)
- [test/iptables/iptables_util.go](test/iptables/iptables_util.go)
- [test/iptables/nat.go](test/iptables/nat.go)
- [test/iptables/runner/main.go](test/iptables/runner/main.go)
- [test/nftables/nftables_util.go](test/nftables/nftables_util.go)
- [test/nftables/nftables_validation.go](test/nftables/nftables_validation.go)
- [test/syscalls/linux/socket_netlink_netfilter.cc](test/syscalls/linux/socket_netlink_netfilter.cc)
- [test/syscalls/linux/socket_netlink_netfilter_util.cc](test/syscalls/linux/socket_netlink_netfilter_util.cc)
- [test/syscalls/linux/socket_netlink_netfilter_util.h](test/syscalls/linux/socket_netlink_netfilter_util.h)
- [test/syscalls/linux/socket_netlink_util.cc](test/syscalls/linux/socket_netlink_util.cc)
- [test/syscalls/linux/socket_netlink_util.h](test/syscalls/linux/socket_netlink_util.h)
- [test/syscalls/linux/tuntap.cc](test/syscalls/linux/tuntap.cc)

</details>



This page documents gVisor's network configuration flow, packet filtering frameworks (IPTables and NFTables), and connection tracking implementation. These mechanisms allow the sandbox to control packet flow and perform Network Address Translation (NAT).

## Overview

gVisor provides a userspace implementation of Linux network filtering. It supports the legacy `iptables` binary interface and the newer `nftables` architecture. The system is designed to mimic Linux kernel behavior while running entirely within the Sentry.

Key components include:
1.  **Network Configuration RPC**: The mechanism by which `runsc` configures the Sentry's stack during container startup.
2.  **Netfilter Framework**: Hook points (`Prerouting`, `Input`, `Forward`, `Output`, `Postrouting`) where packet evaluation occurs.
3.  **NFTables Interpreter**: A register-based virtual machine that executes NFTables bytecode.
4.  **IPTables Emulation**: A translation layer that converts binary `iptables` structures from the guest into internal netstack rules.
5.  **Connection Tracking (Conntrack)**: A stateful system that tracks the lifecycle of network flows for NAT and stateful filtering.

## Network Configuration Flow

When a sandbox is created, `runsc` scrapes the network configuration from the host network namespace (configured by Docker/Kubernetes) and sends it to the Sentry via RPC. The configuration is handled by the `stack.Stack` entity within the Sentry.

### Configuration Entity Mapping

```mermaid
graph LR
    subgraph "Host (runsc)"
        C["Configurator"]
    end

    subgraph "Sandbox (Sentry)"
        S["stack.Stack"]
        N["stack.NIC"]
        R["stack.Route"]
        IPT["stack.IPTables"]
    end

    C -- "CreateNIC" --> N
    C -- "AddProtocolAddress" --> N
    C -- "SetRouteTable" --> R
    C -- "SetIPTables" --> IPT
```

The stack initialization involves creating network interfaces (`NIC`) and populating them with addresses and routes.

Sources: [pkg/tcpip/stack/stack.go:53-57](), [pkg/tcpip/stack/iptables.go:49-50](), [pkg/tcpip/stack/nic.go:235-236]()

## Netfilter and Packet Traversal

Packets traversing the stack trigger hooks defined in `pkg/tcpip/stack`. Both IPTables and NFTables register callbacks at these points.

### Hook Points and Address Families
gVisor supports the following hooks, corresponding to Linux kernel hook points:
*   `NFPrerouting`: Before routing decisions. [pkg/tcpip/nftables/nftables.go:37-39]()
*   `NFInput`: For packets destined for the local process. [pkg/tcpip/nftables/nftables.go:42-44]()
*   `NFForward`: For packets being routed between interfaces. [pkg/tcpip/nftables/nftables.go:47-49]()
*   `NFOutput`: For locally generated packets. [pkg/tcpip/nftables/nftables.go:52-54]()
*   `NFPostrouting`: After routing, before transmission. [pkg/tcpip/nftables/nftables.go:57-59]()
*   `NFIngress` / `NFEgress`: Link-layer hooks. [pkg/tcpip/nftables/nftables.go:62-69]()

Sources: [pkg/tcpip/nftables/nftables.go:37-74](), [pkg/tcpip/stack/iptables.go:32-38](), [pkg/abi/linux/netfilter.go:30-37]()

## NFTables Architecture

gVisor includes a complete NFTables implementation that operates as a bytecode interpreter. It evaluates expressions against a set of registers.

### NFTables Evaluation VM

```mermaid
graph TD
    subgraph "NFTables Interpreter (nftinterp.go)"
        P["stack.PacketBuffer"] --> E["NFTables.EvaluateHook"]
        E --> BC["BaseChain.evaluate"]
        BC --> R["Rule.evaluate"]
        R --> OP["operation.execute"]
        OP --> REG["nftables.registerSet"]
        REG --> V["verdict.Code"]
    end

    subgraph "Code Entities"
        BC_Entity["nftables.BaseChain"]
        R_Entity["nftables.Rule"]
        REG_Entity["nftables.registerSet"]
        OPS_Entity["nftables.operation"]
    end

    BC -- "calls" --> BC_Entity
    R -- "calls" --> R_Entity
    REG -- "updates" --> REG_Entity
    OP -- "interface" --> OPS_Entity
```

The interpreter handles nested jumps (limited to 16 levels) and maintains a `registerSet` of 64 bytes for temporary data and verdicts. [pkg/tcpip/nftables/nftables_types.go:78-82]()

Sources: [pkg/tcpip/nftables/nftables.go:105-150](), [pkg/tcpip/nftables/nftables_types.go:75-87](), [pkg/tcpip/nftables/nftables.go:182-193]()

## Connection Tracking (Conntrack)

Conntrack is critical for stateful firewalling and NAT. It identifies flows using a `tupleID` (Src/Dst Addr, Src/Dst Port, Protocol). [pkg/tcpip/stack/conntrack.go:69-87]()

### Connection Lifecycle
*   **Tuple Identification**: Unique ID for a connection in one direction. [pkg/tcpip/stack/conntrack.go:69-87]()
*   **State Tracking**: For TCP, it uses a `tcpconntrack.TCB` (Transmission Control Block) to track connection states. [pkg/tcpip/stack/conntrack.go:152-157]()
*   **Timeouts**: Default timeouts are inherited from Linux: 5 days for `establishedTimeout` and 120 seconds for `unestablishedTimeout`. [pkg/tcpip/stack/conntrack.go:42-45]()

### NAT Integration
NAT rules modify the `tuple` in the connection entry. The `PacketBuffer` tracks if NAT has been applied via `snatDone` and `dnatDone` fields. [pkg/tcpip/stack/packet_buffer.go:148-152]()

Sources: [pkg/tcpip/stack/conntrack.go:31-35](), [pkg/tcpip/stack/conntrack.go:128-140](), [pkg/tcpip/stack/conntrack.go:180-206](), [pkg/tcpip/stack/packet_buffer.go:148-152]()

## IPTables Emulation

The `netfilter` package translates between the binary structures expected by the Linux `iptables` tool and the internal `stack.IPTables` representation.

### Binary Translation
Since gVisor emulates the Linux ABI, it must handle `getsockopt` and `setsockopt` calls for netfilter control.

| Linux ABI Struct | Netstack Equivalent | Purpose |
| :--- | :--- | :--- |
| `linux.IPTGetinfo` | `stack.Table` metadata | Returns table size and hook entries [pkg/sentry/socket/netfilter/netfilter.go:91-111]() |
| `linux.IPTReplace` | `stack.IPTables` | Replaces an entire table's rules [pkg/sentry/socket/netfilter/netfilter.go:189-204]() |
| `linux.IPTEntry` | `stack.Rule` | A single filtering rule [pkg/abi/linux/netfilter.go:113-145]() |

Sources: [pkg/sentry/socket/netfilter/netfilter.go:91-111](), [pkg/sentry/socket/netfilter/netfilter.go:189-204](), [pkg/tcpip/stack/iptables.go:50-136]()

### Targets and Extensions
gVisor supports several standard targets via the `stack.Target` interface:
*   `AcceptTarget`: Continues packet traversal. [pkg/tcpip/stack/iptables.go:54-57]()
*   `DropTarget`: Terminates traversal and discards packet. [pkg/sentry/socket/netfilter/netfilter.go:71-72]()
*   `ErrorTarget`: Returns an error verdict. [pkg/tcpip/stack/iptables.go:58-58]()

Sources: [pkg/sentry/socket/netfilter/netfilter.go:65-88](), [pkg/tcpip/stack/iptables.go:50-136]()

## Implementation Detail: PacketBuffer Metadata

The `PacketBuffer` struct is the primary data carrier and contains fields specifically for filtering and tracking:
*   `NetworkProtocolNumber`: Protocol of the network header. [pkg/tcpip/stack/packet_buffer.go:122-126]()
*   `Owner`: UID/GID of the socket that created the packet, used for `owner` match extensions. [pkg/tcpip/stack/packet_buffer.go:139-139]()
*   `Mark`: The firewall mark (nfmark) associated with the packet. [pkg/tcpip/stack/packet_buffer.go:169-169]()
*   `tuple`: A reference to the conntrack entry for this packet. [pkg/tcpip/stack/packet_buffer.go:171-171]()

Sources: [pkg/tcpip/stack/packet_buffer.go:107-176]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g3doc/user_guide/FAQ.md](g3doc/user_guide/FAQ.md)
- [g3doc/user_guide/containerd/configuration.md](g3doc/user_guide/containerd/configuration.md)
- [g3doc/user_guide/containerd/quick_start.md](g3doc/user_guide/containerd/quick_start.md)
- [g3doc/user_guide/install.md](g3doc/user_guide/install.md)
- [g3doc/user_guide/quick_start/docker.md](g3doc/user_guide/quick_start/docker.md)
- [pkg/shim/v1/utils/BUILD](pkg/shim/v1/utils/BUILD)
- [pkg/shim/v1/utils/volumes.go](pkg/shim/v1/utils/volumes.go)
- [pkg/shim/v1/utils/volumes_test.go](pkg/shim/v1/utils/volumes_test.go)
- [runsc/boot/BUILD](runsc/boot/BUILD)
- [runsc/boot/controller.go](runsc/boot/controller.go)
- [runsc/boot/loader.go](runsc/boot/loader.go)
- [runsc/boot/loader_test.go](runsc/boot/loader_test.go)
- [runsc/boot/mount_hints.go](runsc/boot/mount_hints.go)
- [runsc/boot/mount_hints_test.go](runsc/boot/mount_hints_test.go)
- [runsc/boot/restore.go](runsc/boot/restore.go)
- [runsc/boot/vfs.go](runsc/boot/vfs.go)
- [runsc/boot/vfs_test.go](runsc/boot/vfs_test.go)
- [runsc/cmd/BUILD](runsc/cmd/BUILD)
- [runsc/cmd/boot.go](runsc/cmd/boot.go)
- [runsc/cmd/gofer.go](runsc/cmd/gofer.go)
- [runsc/config/config.go](runsc/config/config.go)
- [runsc/config/config_test.go](runsc/config/config_test.go)
- [runsc/config/flags.go](runsc/config/flags.go)
- [runsc/container/BUILD](runsc/container/BUILD)
- [runsc/container/console_test.go](runsc/container/console_test.go)
- [runsc/container/container.go](runsc/container/container.go)
- [runsc/container/container_test.go](runsc/container/container_test.go)
- [runsc/container/multi_container_test.go](runsc/container/multi_container_test.go)
- [runsc/container/shared_volume_test.go](runsc/container/shared_volume_test.go)
- [runsc/hostsettings/BUILD](runsc/hostsettings/BUILD)
- [runsc/hostsettings/hostsettings.go](runsc/hostsettings/hostsettings.go)
- [runsc/sandbox/BUILD](runsc/sandbox/BUILD)
- [runsc/sandbox/sandbox.go](runsc/sandbox/sandbox.go)
- [runsc/specutils/BUILD](runsc/specutils/BUILD)
- [runsc/specutils/fs.go](runsc/specutils/fs.go)
- [runsc/specutils/namespace.go](runsc/specutils/namespace.go)
- [runsc/specutils/specutils.go](runsc/specutils/specutils.go)
- [runsc/specutils/specutils_test.go](runsc/specutils/specutils_test.go)
- [tools/make_apt.sh](tools/make_apt.sh)
- [tools/make_release.sh](tools/make_release.sh)
- [website/archive.key](website/archive.key)

</details>



This page documents the configuration system for gVisor. gVisor provides extensive configuration options that control runtime behavior including networking, filesystem access, security features, performance tuning, and debugging capabilities. The configuration is primarily set through command-line flags to the `runsc` command and can also be overridden through OCI annotations.

## Overview of Configuration System

gVisor's configuration system is built around the `config.Config` struct defined in [runsc/config/config.go:51-413](). Configuration values are sourced from command-line flags, OCI runtime spec annotations, and configuration bundles. The system uses Go's `flag` package abstraction through [runsc/flag/flag.go]() to define and parse flags.

The configuration flow begins with `RegisterFlags()` [runsc/config/flags.go:59-178](), which registers all available flags. The `NewFromFlags()` function [runsc/config/flags.go:239-276]() then creates a `Config` instance from parsed flags, followed by validation via `validate()` [runsc/config/config.go:415-456]().

**Configuration Sources and Processing Flow**

```mermaid
flowchart TD
    subgraph "Input Sources"
        CmdLine["Command Line Flags<br/>flag.FlagSet"]
        OCISpec["OCI Runtime Spec<br/>specs.Spec + Annotations"]
        BundleInput["Configuration Bundles<br/>config.Bundle"]
    end

    subgraph "Configuration Processing"
        Register["RegisterFlags()<br/>flags.go:59"]
        Parse["FlagSet.Parse()"]
        NewConfig["NewFromFlags()<br/>flags.go:239"]
        ConfigStruct["config.Config struct<br/>config.go:51"]
        Override["Config.Override()<br/>flags.go:413"]
        ApplyBundle["Config.ApplyBundles()<br/>flags.go:470"]
        Validate["Config.validate()<br/>config.go:415"]
    end

    subgraph "Runtime Usage"
        Container["container.New()"]
        Loader["boot.Loader"]
        Sandbox["Sandbox processes"]
    end

    CmdLine --> Register
    Register --> Parse
    Parse --> NewConfig
    NewConfig --> ConfigStruct
    OCISpec --> Override
    BundleInput --> ApplyBundle
    Override --> ConfigStruct
    ApplyBundle --> ConfigStruct
    ConfigStruct --> Validate
    Validate --> Container
    Container --> Loader
    Loader --> Sandbox
```

Sources: [runsc/config/config.go:51-413](), [runsc/config/flags.go:59-178](), [runsc/config/flags.go:239-276](), [runsc/config/flags.go:413-447]()

## Configuration Structure

The `config.Config` struct [runsc/config/config.go:51-413]() is the central data structure containing all runtime options. Each field has a `flag` struct tag that maps it to a command-line flag name. Fields use custom types implementing `flag.Value` interface for enum-like values.

**Config Structure and Custom Types**

```mermaid
classDiagram
    class Config {
        +string RootDir
        +bool Debug
        +string LogFilename
        +string Platform
        +FileAccessType FileAccess
        +FileAccessType FileAccessMounts
        +NetworkType Network
        +Overlay2 Overlay2
        +HostUDS HostUDS
        +HostFifo HostFifo
        +bool OCISeccomp
        +bool NVProxy
        +bool DirectFS
        +map[string]struct{} explicitlySet
        +validate() error
        +Log()
        +GetHostUDS() HostUDS
        +GetOverlay2() Overlay2
        +Override() error
        +ToFlags() []string
        +ApplyBundles() error
        +MetricMetadata() map[string]string
    }

    class FileAccessType {
        <<enum int>>
        FileAccessExclusive = 0
        FileAccessShared = 1
        +Set(string) error
        +Get() any
        +String() string
    }

    class NetworkType {
        <<enum int>>
        NetworkSandbox = 0
        NetworkHost = 1
        NetworkNone = 2
        NetworkPlugin = 3
        +Set(string) error
        +Get() any
        +String() string
    }

    class Overlay2 {
        -bool rootMount
        -bool subMounts
        -OverlayMedium medium
        -string size
        +Set(string) error
        +String() string
        +Enabled() bool
        +RootOverlayMedium() OverlayMedium
        +SubMountOverlayMedium() OverlayMedium
    }

    class HostUDS {
        <<bitmask int>>
        HostUDSNone = 0x0
        HostUDSOpen = 0x1
        HostUDSCreate = 0x2
        HostUDSAll = 0x3
        +Set(string) error
        +String() string
        +AllowOpen() bool
        +AllowCreate() bool
    }

    class QueueingDiscipline {
        <<enum int>>
        QDiscNone = 0
        QDiscFIFO = 1
    }

    Config --> FileAccessType
    Config --> NetworkType
    Config --> Overlay2
    Config --> HostUDS
    Config --> QueueingDiscipline
```

The `explicitlySet` field [runsc/config/config.go:373]() tracks which flags were explicitly provided by the user, enabling proper default handling and flag serialization via `ToFlags()` [runsc/config/flags.go:313-326]().

Sources: [runsc/config/config.go:51-413](), [runsc/config/config.go:582-691](), [runsc/config/config.go:742-860]()

## Command-Line Flag System

gVisor uses command-line flags as the primary configuration mechanism. Flags are registered via `RegisterFlags()` [runsc/config/flags.go:59-178]() and parsed using the `flag.FlagSet` abstraction from [runsc/flag/flag.go]().

### Flag Registration and Parsing

The registration process defines all available flags with their types, default values, and descriptions. Each flag corresponds to a struct field in `Config` via the `flag` struct tag.

**Flag Processing Sequence**

```mermaid
sequenceDiagram
    participant CLI as "runsc CLI"
    participant FlagSet as "flag.FlagSet"
    participant Register as "RegisterFlags()"
    participant NewFrom as "NewFromFlags()"
    participant Config as "config.Config"
    participant Validate as "validate()"

    CLI->>FlagSet: Create new FlagSet
    CLI->>Register: RegisterFlags(flagSet)
    Register->>FlagSet: StringVar(), BoolVar(), etc.
    Note over Register,FlagSet: ~100 flags registered<br/>flags.go:59-178
    CLI->>FlagSet: Parse(os.Args)
    CLI->>NewFrom: NewFromFlags(flagSet)
    NewFrom->>Config: Create empty Config{}
    NewFrom->>NewFrom: Use reflection to map flags to fields
    Note over NewFrom: Iterate Config fields<br/>Check flag struct tag<br/>Set value from flagSet
    NewFrom->>Config: Set explicitlySet map
    NewFrom->>Validate: validate()
    Validate->>Validate: Check flag consistency
    Validate-->>NewFrom: error or nil
    NewFrom-->>CLI: *Config, error
```

The `NewFromFlags()` function [runsc/config/flags.go:239-276]() uses reflection to iterate over `Config` struct fields, extract the `flag` struct tag, look up the corresponding flag value from `FlagSet`, and set the field value.

### Deprecated Flag Handling

gVisor manages flag evolution through a graveyard system. When a flag is deprecated, it is removed from `flags.go` and added to `flags_graveyard.go`. Inside the `Config` struct, deprecated fields are prefixed with `DEPRECATED` [runsc/config/config.go:48-50]().

Sources: [runsc/config/flags.go:59-178](), [runsc/config/flags.go:239-276](), [runsc/config/config.go:51-413]()

## Key Configuration Categories

### Network Configuration

Network configuration controls how networking is handled for the container. The `setupNetwork` function [runsc/boot/network.go:55-81]() uses these settings to initialize the stack.

| Flag | Description | Default |
|------|-------------|---------|
| `--network` | Specifies which network to use: sandbox, host, none, plugin [runsc/config/config.go:120]() | sandbox |
| `--net-raw` | Enable raw sockets [runsc/config/config.go:125]() | false |
| `--gso` | Enable host segmentation offload [runsc/config/config.go:134]() | true |
| `--software-gso` | Enable gVisor segmentation offload [runsc/config/config.go:138]() | true |
| `--gvisor-gro` | Enable gVisor generic receive offload [runsc/config/config.go:141]() | false |
| `--qdisc` | Specifies queueing discipline for non-loopback NICs [runsc/config/config.go:151]() | fifo |

Sources: [runsc/config/config.go:120-151](), [runsc/config/flags.go:90-148]()

### Filesystem Configuration

| Flag | Description | Default |
|------|-------------|---------|
| `--file-access` | Root filesystem access type [runsc/config/config.go:93]() | exclusive |
| `--overlay2` | Wrap mounts with overlayfs [runsc/config/config.go:104]() | root:self |
| `--host-uds` | Host Unix domain socket access [runsc/config/config.go:111]() | none |
| `--directfs` | Directly access container filesystems [runsc/config/config.go:231]() | true |

Sources: [runsc/config/config.go:93-111](), [runsc/config/flags.go:114-130]()

## OCI Spec Integration and Annotations

gVisor supports OCI-compliant configuration through `specutils`. Additionally, it allows advanced pod-level configuration via annotations.

### Mount Hints

The `PodMountHints` system [runsc/boot/mount_hints.go:72-75]() parses annotations prefixed with `dev.gvisor.spec.mount.` [runsc/boot/mount_hints.go:32]() to define shared volumes within a pod.

**Mount Hint Annotation Structure**

| Annotation Key | Purpose |
|----------------|---------|
| `dev.gvisor.spec.mount.[NAME].source` | The host source path [runsc/boot/mount_hints.go:135]() |
| `dev.gvisor.spec.mount.[NAME].type` | Mount type (tmpfs or bind) [runsc/boot/mount_hints.go:153]() |
| `dev.gvisor.spec.mount.[NAME].share` | Sharing scope (container, pod, shared) [runsc/boot/mount_hints.go:162]() |

Sources: [runsc/boot/mount_hints.go:30-174](), [runsc/boot/mount_hints.go:78-121]()

### Flag Overrides

The `overrideAllowlist` [runsc/config/flags.go:184-197]() defines flags that can be overridden via OCI annotations `dev.gvisor.flag.[NAME]` without requiring global override permissions.

**Flag Override Decision Flow**

```mermaid
flowchart TD
    Annotation["OCI Annotation:<br/>dev.gvisor.flag.X=value"]
    ExtractFlag["Extract flag name and value"]
    Override["Config.Override(name, value, force=false)"]
    CheckForce{"force == true?"}
    CheckAllowOverride{"AllowFlagOverride<br/>flag set?"}
    CheckAllowlist{"Flag in<br/>overrideAllowlist?"}
    Apply["Apply override using<br/>flag.Value.Set()"]
    Reject["Return error"]
    
    Annotation --> ExtractFlag
    ExtractFlag --> Override
    Override --> CheckForce
    CheckForce -->|"Yes"| Apply
    CheckForce -->|"No"| CheckAllowOverride
    CheckAllowOverride -->|"Yes"| Apply
    CheckAllowOverride -->|"No"| CheckAllowlist
    CheckAllowlist -->|"Yes"| Apply
    CheckAllowlist -->|"No"| Reject
```

Sources: [runsc/config/flags.go:184-224](), [runsc/config/flags.go:413-464]()

## Configuration Bundles

Bundles are pre-defined sets of flags defined in [runsc/config/config_bundles.go](). The `Config.ApplyBundles()` method [runsc/config/flags.go:470-535]() applies these sets while checking for conflicts between multiple bundles.

Sources: [runsc/config/config.go:520-541](), [runsc/config/flags.go:470-535]()

## Checkpoint and Restore Configuration

The configuration system handles checkpoint/restore parameters through both flags and OCI annotations. The `Loader` uses these to manage state persistence.

| Annotation Key | Purpose |
|----------------|---------|
| `dev.gvisor.internal.checkpoint.path` | Directory for checkpoint files [runsc/boot/restore.go:71]() |
| `dev.gvisor.internal.checkpoint.compression` | Compression level for state file [runsc/boot/restore.go:79]() |
| `dev.gvisor.internal.checkpoint.resume` | Continue running after checkpoint [runsc/boot/restore.go:75]() |

The function `saveOptsFromSpec` [runsc/boot/restore.go:172-196]() extracts these options from the OCI spec to configure the checkpoint operation.

Sources: [runsc/boot/restore.go:56-108](), [runsc/boot/restore.go:172-196]()

---

# Page: Security and Isolation

# Security and Isolation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/abi/linux/audit.go](pkg/abi/linux/audit.go)
- [pkg/abi/linux/capability.go](pkg/abi/linux/capability.go)
- [pkg/abi/linux/prctl.go](pkg/abi/linux/prctl.go)
- [pkg/abi/linux/seccomp.go](pkg/abi/linux/seccomp.go)
- [pkg/bpf/input_bytes.go](pkg/bpf/input_bytes.go)
- [pkg/bpf/interpreter.go](pkg/bpf/interpreter.go)
- [pkg/bpf/interpreter_test.go](pkg/bpf/interpreter_test.go)
- [pkg/seccomp/BUILD](pkg/seccomp/BUILD)
- [pkg/seccomp/seccomp.go](pkg/seccomp/seccomp.go)
- [pkg/seccomp/seccomp_fuzz_helpers.go](pkg/seccomp/seccomp_fuzz_helpers.go)
- [pkg/seccomp/seccomp_optimizer.go](pkg/seccomp/seccomp_optimizer.go)
- [pkg/seccomp/seccomp_rules.go](pkg/seccomp/seccomp_rules.go)
- [pkg/seccomp/seccomp_test.go](pkg/seccomp/seccomp_test.go)
- [pkg/sentry/kernel/auth/BUILD](pkg/sentry/kernel/auth/BUILD)
- [pkg/sentry/kernel/auth/capability_set.go](pkg/sentry/kernel/auth/capability_set.go)
- [pkg/sentry/kernel/auth/capability_set_test.go](pkg/sentry/kernel/auth/capability_set_test.go)
- [pkg/sentry/kernel/auth/credentials.go](pkg/sentry/kernel/auth/credentials.go)
- [pkg/sentry/kernel/task_identity.go](pkg/sentry/kernel/task_identity.go)
- [pkg/sentry/syscalls/linux/sys_prctl.go](pkg/sentry/syscalls/linux/sys_prctl.go)
- [runsc/boot/filter/BUILD](runsc/boot/filter/BUILD)
- [runsc/boot/filter/filter.go](runsc/boot/filter/filter.go)
- [runsc/boot/filter/filter_fuzz_test.go](runsc/boot/filter/filter_fuzz_test.go)
- [runsc/cgroup/BUILD](runsc/cgroup/BUILD)
- [runsc/cgroup/cgroup.go](runsc/cgroup/cgroup.go)
- [runsc/cgroup/cgroup_test.go](runsc/cgroup/cgroup_test.go)
- [runsc/cgroup/cgroup_v2.go](runsc/cgroup/cgroup_v2.go)
- [runsc/cgroup/cgroup_v2_test.go](runsc/cgroup/cgroup_v2_test.go)
- [runsc/cgroup/systemd.go](runsc/cgroup/systemd.go)
- [runsc/cgroup/systemd_test.go](runsc/cgroup/systemd_test.go)
- [runsc/specutils/seccomp/BUILD](runsc/specutils/seccomp/BUILD)
- [runsc/specutils/seccomp/seccomp.go](runsc/specutils/seccomp/seccomp.go)
- [runsc/specutils/seccomp/seccomp_test.go](runsc/specutils/seccomp/seccomp_test.go)
- [test/e2e/exec_test.go](test/e2e/exec_test.go)
- [test/root/cgroup_test.go](test/root/cgroup_test.go)
- [test/root/chroot_test.go](test/root/chroot_test.go)
- [test/secbench/BUILD](test/secbench/BUILD)
- [test/secbench/secbench.go](test/secbench/secbench.go)
- [test/secfuzz/BUILD](test/secfuzz/BUILD)
- [test/secfuzz/secfuzz.go](test/secfuzz/secfuzz.go)
- [test/secfuzz/secfuzz_covermeup.tmpl.go](test/secfuzz/secfuzz_covermeup.tmpl.go)
- [test/secfuzz/secfuzz_nocoverageguidance.go](test/secfuzz/secfuzz_nocoverageguidance.go)
- [test/syscalls/linux/capabilities.cc](test/syscalls/linux/capabilities.cc)
- [test/syscalls/linux/chroot.cc](test/syscalls/linux/chroot.cc)
- [test/syscalls/linux/prctl.cc](test/syscalls/linux/prctl.cc)
- [test/syscalls/linux/rename.cc](test/syscalls/linux/rename.cc)
- [test/syscalls/linux/uidgid.cc](test/syscalls/linux/uidgid.cc)
- [test/util/fs_util.cc](test/util/fs_util.cc)
- [test/util/fs_util.h](test/util/fs_util.h)

</details>



## Purpose and Scope

This document describes gVisor's security and isolation mechanisms, which form the foundation of its container sandbox architecture. gVisor implements defense-in-depth through multiple layers: seccomp filters restrict host system calls, cgroups enforce resource limits, namespaces provide process isolation, and capabilities control privileges. This page covers the core security mechanisms and how they work together to isolate containers from the host.

For information about platform-specific isolation mechanisms (KVM, ptrace, systrap), see [Platform Abstraction Layer](#2.4). For GPU isolation via `nvproxy`, see [GPU Support and Hardware Acceleration](#8).

## Security Architecture Overview

gVisor's security model separates the runtime into multiple processes with different privilege levels, each protected by seccomp filters. The `runsc` CLI manages the lifecycle, while the Sentry acts as the guest kernel and the Gofer handles filesystem operations.

### Component Isolation Diagram
This diagram maps the high-level security architecture to the primary code entities responsible for isolation.

```mermaid
graph TB
    subgraph "Sentry Process (Sandbox)"
        SentryKernel["pkg/sentry/kernel.Kernel<br/>System Call Emulation"]
        Filter["runsc/boot/filter.Install()<br/>Seccomp Filter Installation"]
        Loader["runsc/boot.Loader<br/>Sandbox Entry Point"]
    end
    
    subgraph "Gofer Process (File Proxy)"
        GoferMain["runsc/fsgofer.Main()<br/>File Proxy Entry"]
        GoferFilter["runsc/fsgofer/filter.Install()<br/>Strict File I/O Seccomp"]
    end
    
    subgraph "Host Isolation"
        CgroupManager["runsc/cgroup.Cgroup<br/>Resource Enforcement"]
        SeccompBPF["pkg/seccomp.Program<br/>BPF Filter Generation"]
    end

    Loader -->|"9P/Lisafs"| GoferMain
    Filter --> SeccompBPF
    GoferFilter --> SeccompBPF
    CgroupManager -->|"Write /sys/fs/cgroup"| HostKernel["Linux Host Kernel"]
```

**Sources:** [runsc/boot/filter/filter.go:37-80](), [runsc/cgroup/cgroup.go:15-70](), [pkg/seccomp/seccomp.go:58-89]()

## Seccomp Filters

Seccomp-BPF (Berkeley Packet Filter) filters restrict which system calls each gVisor process can make to the host kernel, limiting the attack surface if a process is compromised. The `pkg/seccomp` package provides the BPF compiler and rule generation logic [pkg/seccomp/seccomp.go:15-17]().

### Filter Generation and Installation
The Sentry installs filters during startup via `filter.Install` [runsc/boot/filter/filter.go:37-40](). It uses `Program.Install()` to generate BPF instructions and apply them to the process [pkg/seccomp/seccomp.go:58-89]().

```mermaid
graph LR
    subgraph "Filter Compilation"
        Rules["seccomp.SyscallRules<br/>pkg/seccomp/seccomp_rules.go"]
        Optimizer["seccomp.Optimizer<br/>pkg/seccomp/seccomp_optimizer.go"]
        Compiler["seccomp.Program.Build()<br/>pkg/seccomp/seccomp.go"]
    end

    subgraph "Execution"
        SetFilter["seccomp.SetFilter()<br/>(System Call)"]
        Kernel["Host Kernel<br/>Enforces BPF"]
    end

    Rules --> Optimizer
    Optimizer --> Compiler
    Compiler --> SetFilter
    SetFilter --> Kernel
```

### Sentry vs. Gofer Rules
*   **Sentry Filters**: Restricted to syscalls needed for memory management (`mmap`, `mprotect`), synchronization (`futex`), and platform operations.
*   **Gofer Filters**: Even more restrictive, focusing on file descriptor operations and communication with the Sentry.
*   **Precompiled Filters**: For performance, Bazel macros generate `filter_precompiled.go` to avoid runtime compilation overhead [runsc/boot/filter/BUILD:10-17]().

For details, see [Seccomp Filters](#7.1).

**Sources:** [runsc/boot/filter/filter.go:42-51](), [pkg/seccomp/seccomp.go:97-121](), [runsc/boot/filter/BUILD:10-17]()

## Cgroup Resource Management

Cgroups enforce resource limits (CPU, memory, PIDs) and provide isolation between containers. gVisor supports both cgroup v1 and v2 through a unified `Cgroup` interface [runsc/cgroup/cgroup.go:17-38]().

### Cgroup Management Entities
This diagram maps the internal cgroup management logic to the host filesystem structure.

```mermaid
graph TB
    subgraph "gVisor Cgroup Manager"
        CgroupV1["runsc/cgroup.cgroupV1<br/>Legacy Controller Logic"]
        CgroupV2["runsc/cgroup.cgroupV2<br/>Unified Hierarchy Logic"]
        Systemd["runsc/cgroup.cgroupSystemd<br/>D-Bus Integration"]
    end

    subgraph "Host CgroupFS"
        V1Root["/sys/fs/cgroup/memory/..."]
        V2Root["/sys/fs/cgroup/cgroup.max"]
    end

    CgroupV1 -->|"writeFile()"| V1Root
    CgroupV2 -->|"writeFile()"| V2Root
    Systemd -->|"D-Bus Call"| SystemdService["systemd-cgroupsd"]
```

**Key Features:**
*   **Unified Support**: `IsOnlyV2()` detects if the host is running cgroup v2 [runsc/cgroup/cgroup.go:72-79]().
*   **Resource Limits**: Supports `memory.max`, `cpu.max`, `pids.max`, and `io.max` [runsc/cgroup/cgroup_v2.go:41-51]().
*   **Controllers**: Logic is split into specialized controllers such as `cpu`, `memory`, and `pids` [runsc/cgroup/cgroup.go:51-69]().

For details, see [Cgroup Resource Management](#7.2).

**Sources:** [runsc/cgroup/cgroup.go:40-69](), [runsc/cgroup/cgroup_v2.go:58-65](), [runsc/cgroup/cgroup_v2.go:159-216]()

## Namespaces and Capabilities

gVisor utilizes Linux namespaces to isolate process visibility and capabilities to restrict administrative privileges.

### Namespace Isolation
The sandbox is typically executed in a set of new namespaces (PID, Mount, Network, IPC, UTS) to prevent it from seeing or affecting host resources.
*   **Mount Namespace**: The Gofer and Sentry use distinct mount namespaces.
*   **User Namespace**: Supported for rootless execution, mapping internal IDs to host IDs via `auth.UserNamespace` [pkg/sentry/kernel/task_identity.go:32-34]().

### Capability Management
gVisor processes run with a reduced set of capabilities. Inside the sandbox, the Sentry emulates capabilities for the application using the `auth` package, ensuring that even if an application thinks it is "root," it has no actual privileges on the host [pkg/sentry/kernel/task_identity.go:37-50]().
*   **Credential Management**: `Task.Credentials()` provides an immutable view of process security context [pkg/sentry/kernel/task_identity.go:27-29]().
*   **Syscall Interaction**: `prctl(2)` is emulated to handle `PR_SET_KEEPCAPS`, `PR_SET_SECUREBITS`, and `PR_CAPBSET_DROP` [pkg/sentry/syscalls/linux/sys_prctl.go:33-246]().

For details, see [Namespaces and Capabilities](#7.3).

**Sources:** [pkg/sentry/kernel/task_identity.go:27-125](), [pkg/sentry/syscalls/linux/sys_prctl.go:33-246](), [pkg/sentry/kernel/auth/credentials.go:1-100]()

## Defense in Depth

gVisor's security model implements multiple overlapping layers:
1.  **Sentry Interception**: Every application system call is intercepted and emulated in userspace.
2.  **Seccomp Layer**: The Sentry itself is restricted by a strict seccomp profile [pkg/seccomp/seccomp.go:58-89]().
3.  **Gofer Layer**: Filesystem access is proxied through a separate process with its own seccomp profile.
4.  **Cgroup Layer**: Resource exhaustion is prevented by host-level cgroups [runsc/cgroup/cgroup.go:113-130]().

**Sources:** [runsc/boot/filter/filter.go:31-35](), [pkg/seccomp/seccomp.go:44-57](), [runsc/cgroup/cgroup.go:113-130]()

---

# Page: Seccomp Filters

# Seccomp Filters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g3doc/user_guide/filesystem.md](g3doc/user_guide/filesystem.md)
- [pkg/abi/linux/audit.go](pkg/abi/linux/audit.go)
- [pkg/abi/linux/seccomp.go](pkg/abi/linux/seccomp.go)
- [pkg/abi/linux/vfio.go](pkg/abi/linux/vfio.go)
- [pkg/bpf/input_bytes.go](pkg/bpf/input_bytes.go)
- [pkg/bpf/interpreter.go](pkg/bpf/interpreter.go)
- [pkg/bpf/interpreter_test.go](pkg/bpf/interpreter_test.go)
- [pkg/seccomp/BUILD](pkg/seccomp/BUILD)
- [pkg/seccomp/seccomp.go](pkg/seccomp/seccomp.go)
- [pkg/seccomp/seccomp_fuzz_helpers.go](pkg/seccomp/seccomp_fuzz_helpers.go)
- [pkg/seccomp/seccomp_optimizer.go](pkg/seccomp/seccomp_optimizer.go)
- [pkg/seccomp/seccomp_rules.go](pkg/seccomp/seccomp_rules.go)
- [pkg/seccomp/seccomp_test.go](pkg/seccomp/seccomp_test.go)
- [pkg/sentry/devices/tpuproxy/BUILD](pkg/sentry/devices/tpuproxy/BUILD)
- [pkg/sentry/devices/tpuproxy/seccomp_filter.go](pkg/sentry/devices/tpuproxy/seccomp_filter.go)
- [pkg/sentry/fsimpl/devtmpfs/BUILD](pkg/sentry/fsimpl/devtmpfs/BUILD)
- [pkg/sentry/fsimpl/devtmpfs/devtmpfs.go](pkg/sentry/fsimpl/devtmpfs/devtmpfs.go)
- [pkg/sentry/fsimpl/devtmpfs/save_restore.go](pkg/sentry/fsimpl/devtmpfs/save_restore.go)
- [pkg/sentry/fsimpl/gofer/directfs_inode.go](pkg/sentry/fsimpl/gofer/directfs_inode.go)
- [pkg/sentry/fsimpl/gofer/inode_impl.go](pkg/sentry/fsimpl/gofer/inode_impl.go)
- [pkg/sentry/fsimpl/gofer/lisafs_inode.go](pkg/sentry/fsimpl/gofer/lisafs_inode.go)
- [pkg/sentry/fsimpl/gofer/time.go](pkg/sentry/fsimpl/gofer/time.go)
- [pkg/sentry/fsimpl/tmpfs/benchmark_test.go](pkg/sentry/fsimpl/tmpfs/benchmark_test.go)
- [pkg/sentry/fsimpl/tmpfs/pipe_test.go](pkg/sentry/fsimpl/tmpfs/pipe_test.go)
- [pkg/sentry/fsimpl/tmpfs/regular_file_test.go](pkg/sentry/fsimpl/tmpfs/regular_file_test.go)
- [pkg/sentry/fsimpl/tmpfs/stat_test.go](pkg/sentry/fsimpl/tmpfs/stat_test.go)
- [runsc/boot/filter/BUILD](runsc/boot/filter/BUILD)
- [runsc/boot/filter/config/BUILD](runsc/boot/filter/config/BUILD)
- [runsc/boot/filter/config/config.go](runsc/boot/filter/config/config.go)
- [runsc/boot/filter/config/config_main.go](runsc/boot/filter/config/config_main.go)
- [runsc/boot/filter/config/config_precompiled.go](runsc/boot/filter/config/config_precompiled.go)
- [runsc/boot/filter/config/config_test.go](runsc/boot/filter/config/config_test.go)
- [runsc/boot/filter/dumpfilter/BUILD](runsc/boot/filter/dumpfilter/BUILD)
- [runsc/boot/filter/dumpfilter/dumpfilter.go](runsc/boot/filter/dumpfilter/dumpfilter.go)
- [runsc/boot/filter/dumpfilter/dumpfilter_test.go](runsc/boot/filter/dumpfilter/dumpfilter_test.go)
- [runsc/boot/filter/dumpfilter/dumpfilter_unsafe.go](runsc/boot/filter/dumpfilter/dumpfilter_unsafe.go)
- [runsc/boot/filter/filter.go](runsc/boot/filter/filter.go)
- [runsc/boot/filter/filter_bench_test.go](runsc/boot/filter/filter_bench_test.go)
- [runsc/boot/filter/filter_fuzz_test.go](runsc/boot/filter/filter_fuzz_test.go)
- [runsc/fsgofer/extension/BUILD](runsc/fsgofer/extension/BUILD)
- [runsc/fsgofer/extension/extension.go](runsc/fsgofer/extension/extension.go)
- [runsc/fsgofer/extension/extension_test.go](runsc/fsgofer/extension/extension_test.go)
- [runsc/fsgofer/filter/BUILD](runsc/fsgofer/filter/BUILD)
- [runsc/fsgofer/filter/config.go](runsc/fsgofer/filter/config.go)
- [runsc/fsgofer/filter/filter.go](runsc/fsgofer/filter/filter.go)
- [runsc/fsgofer/filter/filter_test.go](runsc/fsgofer/filter/filter_test.go)
- [runsc/specutils/seccomp/BUILD](runsc/specutils/seccomp/BUILD)
- [runsc/specutils/seccomp/seccomp.go](runsc/specutils/seccomp/seccomp.go)
- [runsc/specutils/seccomp/seccomp_test.go](runsc/specutils/seccomp/seccomp_test.go)
- [test/secbench/BUILD](test/secbench/BUILD)
- [test/secbench/secbench.go](test/secbench/secbench.go)
- [test/secfuzz/BUILD](test/secfuzz/BUILD)
- [test/secfuzz/secfuzz.go](test/secfuzz/secfuzz.go)
- [test/secfuzz/secfuzz_covermeup.tmpl.go](test/secfuzz/secfuzz_covermeup.tmpl.go)
- [test/secfuzz/secfuzz_nocoverageguidance.go](test/secfuzz/secfuzz_nocoverageguidance.go)

</details>



## Purpose and Scope

This document describes gVisor's seccomp-bpf filter system, which restricts the host syscalls that sandboxed processes (Sentry and Gofer) can make. Seccomp filters are a critical defense-in-depth mechanism: even if the Sentry or Gofer is compromised, the attacker's ability to exploit the host kernel is severely limited by the syscall restrictions.

For information about other security mechanisms, see [Namespaces and Capabilities](#7.3). For resource control mechanisms, see [Cgroup Resource Management](#7.2).

## Overview

gVisor uses seccomp-bpf (Berkeley Packet Filter) to allow specific syscalls and syscall argument combinations that each sandboxed process is permitted to make. The filter programs are loaded into the kernel and evaluated on every syscall attempt. If a syscall or its arguments don't match the allowed rules, the process is terminated.

Key characteristics:
- **Defense in depth**: Reduces attack surface even if Sentry/Gofer is compromised.
- **Process-specific**: Different filter sets for Sentry vs. Gofer.
- **Configuration-aware**: Filters adapt based on platform (KVM, ptrace, systrap) and enabled features.
- **Precompiled option**: For common configurations, filters can be precompiled to reduce startup time.
- **Strict enforcement**: Violations result in process termination (`SECCOMP_RET_KILL_PROCESS`) or thread termination (`SECCOMP_RET_KILL_THREAD`) [pkg/seccomp/seccomp.go:107-111]().

```mermaid
graph TB
    subgraph "Container Application"
        App["Application Process"]
    end
    
    subgraph "Sentry Process (Sandbox)"
        Sentry["kernel.Kernel<br/>Emulated kernel"]
        SentryFilter["Seccomp Filter<br/>~100 allowed syscalls"]
    end
    
    subgraph "Gofer Process (File Proxy)"
        Gofer["fsgofer Server<br/>9P/Lisafs file server"]
        GoferFilter["Seccomp Filter<br/>~50 allowed syscalls"]
    end
    
    subgraph "Host Kernel"
        HostKernel["Linux Kernel<br/>~300+ total syscalls"]
    end
    
    App -->|Syscall| Sentry
    Sentry -.->|"Filtered syscalls"| SentryFilter
    SentryFilter -->|"Allowed"| HostKernel
    SentryFilter -.->|"Denied: Kill process"| Sentry
    
    Gofer -.->|"Filtered syscalls"| GoferFilter
    GoferFilter -->|"Allowed"| HostKernel
    GoferFilter -.->|"Denied: Kill process"| Gofer
```

**Diagram: Seccomp Filter Architecture**

Sources: [runsc/boot/filter/filter.go:15-81](), [runsc/fsgofer/filter/filter.go:15-92]()

## Seccomp Rule System

gVisor uses the `pkg/seccomp` package to define syscall rules. Rules specify not just which syscalls are allowed, but also constraints on their arguments.

### Rule Types

The system uses `ValueMatcher` interfaces to verify numerical values (syscall arguments or instruction pointers) [pkg/seccomp/seccomp_rules.go:52-73]().

```mermaid
graph LR
    subgraph "Rule Matchers"
        MatchAll["MatchAll{}<br/>Any arguments OK"]
        PerArg["PerArg{}<br/>Per-argument constraints"]
        Or["Or{}<br/>Multiple rule alternatives"]
    end
    
    subgraph "Argument Matchers"
        AnyValue["AnyValue{}<br/>Any value"]
        EqualTo["EqualTo(val)<br/>Exact match"]
        NonNegativeFD["NonNegativeFD{}<br/>Valid FD"]
        BitsAllowlist["BitsAllowlist(mask)<br/>Allowed bits"]
        MaskedEqual["MaskedEqual(mask, val)<br/>Masked comparison"]
    end
    
    PerArg --> AnyValue
    PerArg --> EqualTo
    PerArg --> NonNegativeFD
    PerArg --> BitsAllowlist
    PerArg --> MaskedEqual
```

**Diagram: Seccomp Rule Matcher Hierarchy**

### Example Rules

**Simple allow-all:**
```go
unix.SYS_CLOSE: seccomp.MatchAll{}
```
Allows `close()` with any arguments [runsc/boot/filter/config/config_main.go:27]().

**Argument constraints:**
```go
unix.SYS_EPOLL_PWAIT: seccomp.PerArg{
    seccomp.AnyValue{},  // epfd
    seccomp.AnyValue{},  // events
    seccomp.AnyValue{},  // maxevents
    seccomp.AnyValue{},  // timeout
    seccomp.EqualTo(0),  // sigmask must be NULL
}
```
Allows `epoll_pwait()` only when the 5th argument (sigmask) is 0 [runsc/boot/filter/config/config_main.go:36-42]().

**Multiple alternatives:**
```go
unix.SYS_FCNTL: seccomp.Or{
    seccomp.PerArg{
        seccomp.AnyValue{},
        seccomp.EqualTo(unix.F_GETFL),
    },
    seccomp.PerArg{
        seccomp.AnyValue{},
        seccomp.EqualTo(unix.F_SETFL),
    },
}
```
Allows `fcntl()` with either `F_GETFL` or `F_SETFL` commands [runsc/boot/filter/config/config_main.go:51-64]().

Sources: [runsc/boot/filter/config/config_main.go:25-318](), [runsc/fsgofer/filter/config.go:26-205](), [pkg/seccomp/seccomp_rules.go:52-73]()

## Sentry Seccomp Filters

The Sentry requires syscalls for memory management, I/O, event notification, and synchronization. The base allowed syscalls are defined in `runsc/boot/filter/config/config_main.go` [runsc/boot/filter/config/config_main.go:25-318]().

### Core Allowed Syscalls

| Category | Syscalls | Purpose |
|----------|----------|---------|
| Memory | `mmap`, `mprotect`, `munmap`, `madvise`, `mincore`, `mlock` | Page allocation and management [runsc/boot/filter/config/config_main.go:186-240]() |
| File I/O | `read`, `write`, `pread64`, `pwrite64`, `preadv`, `pwritev` | Content operations on host FDs [runsc/boot/filter/config/config_main.go:244-255]() |
| Network | `recvmsg`, `sendmsg`, `getsockopt`, `shutdown` | Socket communication [runsc/boot/filter/config/config_main.go:87-113]() |
| Synchronization | `futex` | Go runtime and internal synchronization [runsc/boot/filter/config/config_main.go:68-77]() |
| Eventing | `epoll_create1`, `epoll_ctl`, `epoll_pwait`, `eventfd2` | Async I/O management [runsc/boot/filter/config/config_main.go:34-46]() |

### Platform and Device Extensions

Filters are extended based on the platform (e.g., KVM, systrap) and devices (e.g., TPU, GPU).

*   **TPU Proxy**: The `tpuproxy` package provides rules for VFIO and Gasket ioctls. This includes `VFIO_IOMMU_MAP_DMA` for memory mapping and various `VFIO_DEVICE_GET_INFO` commands [pkg/sentry/devices/tpuproxy/seccomp_filter.go:67-139]().
*   **nvproxy (GPU)**: Seccomp filters are dynamically generated based on the NVIDIA driver ABI version to allow specific ioctls required for GPU workloads.
*   **Systrap**: The `systrap` platform requires specific syscalls for managing stub processes and signal handling [runsc/boot/filter/filter.go:36-81]().

Sources: [runsc/boot/filter/config/config_main.go:25-318](), [pkg/sentry/devices/tpuproxy/seccomp_filter.go:25-141](), [pkg/abi/linux/vfio.go:118-131]()

## Gofer Seccomp Filters

The Gofer process serves as a filesystem proxy. Its filters are defined in `runsc/fsgofer/filter/config.go` [runsc/fsgofer/filter/config.go:26-205]().

### Gofer Filter Options

The `filter.Options` struct determines which rule sets are merged [runsc/fsgofer/filter/filter.go:26-34]():
*   **UDS Support**: `UDSOpenEnabled` / `UDSCreateEnabled` adds rules for Unix Domain Sockets [runsc/fsgofer/filter/filter.go:47-56]().
*   **DirectFS**: When `DirectFS` is enabled, the Sentry accesses files directly via FDs. If disabled, the Gofer uses `lisafsFilters` to serve requests over the LisaFS protocol [runsc/fsgofer/filter/filter.go:67-69]().
*   **LisaFS**: `LisafsNeeded` ensures filters for the LisaFS protocol are installed even if DirectFS is partially suppressed [runsc/fsgofer/filter/filter.go:67-69]().
*   **Profiling**: `ProfileEnabled` adds rules required for Go runtime profiling [runsc/fsgofer/filter/filter.go:40-43]().

Sources: [runsc/fsgofer/filter/filter.go:37-75](), [runsc/fsgofer/filter/config.go:26-262](), [pkg/sentry/fsimpl/gofer/directfs_inode.go:87-111]()

## Filter Installation and Precompilation

gVisor supports both dynamic filter building and loading precompiled filters to reduce startup overhead.

### Installation Flow

```mermaid
sequenceDiagram
    participant Boot as "runsc/boot/filter"
    participant Pre as "Precompiled Map"
    participant Pkg as "pkg/seccomp"
    participant Host as "Host Kernel"
    
    Boot->>Pre: GetPrecompiled(key)
    alt Precompiled found
        Pre-->>Boot: PrecompiledProgram
        Boot->>Boot: RenderInstructions(vars)
    else Not found
        Boot->>Boot: Build from scratch (Program.Build)
    end
    Boot->>Pkg: SetFilter(instrs)
    Pkg->>Host: prctl(PR_SET_SECCOMP)
```

**Diagram: Filter Installation Sequence**

### Precompiled Filters

Precompiled rules are generated using the `precompiled_seccomp_rules` Bazel macro [runsc/boot/filter/BUILD:10-17]().
*   At runtime, `filter.Install` checks if a precompiled program exists for the current `ConfigKey` [runsc/boot/filter/filter.go:41-42]().
*   The `precompiledseccomp` package handles the mapping between configuration keys and the BPF instruction blobs [runsc/boot/filter/filter.go:32]().
*   If not found, it builds the program from scratch using `seccomp.Program.Build()` [pkg/seccomp/seccomp.go:69]().

Sources: [runsc/boot/filter/filter.go:37-80](), [runsc/boot/filter/BUILD:10-17](), [pkg/seccomp/seccomp.go:58-89]()

## Optimization and Debugging

### BPF Optimization

The `pkg/seccomp` compiler performs optimizations to reduce the number of BPF instructions.
*   **Syscall Grouping**: Syscalls are sorted and grouped to allow for binary-search-like branching in the BPF program [pkg/seccomp/seccomp.go:21]().
*   **Argument Verification**: The `splitMatcher` intermediate representation allows independent verification of 32-bit halves of 64-bit arguments [pkg/seccomp/seccomp_rules.go:192-199]().

### Debugging Violations

A `debugFilter` constant can be set to `true` to change the default violation action to `Trap` [runsc/boot/filter/filter.go:31-55](). This allows developers to see a panic stack trace instead of a silent process kill when a seccomp violation occurs [runsc/boot/filter/filter.go:27-31]().

The `dumpfilter` tool can be used to inspect the generated BPF bytecode in human-readable or raw formats [runsc/boot/filter/dumpfilter/dumpfilter.go:16-131]().

Sources: [runsc/boot/filter/filter.go:27-65](), [runsc/boot/filter/dumpfilter/dumpfilter.go:59-131](), [pkg/seccomp/seccomp.go:58-89](), [pkg/seccomp/seccomp_rules.go:187-200]()

---

# Page: Cgroup Resource Management

# Cgroup Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/sentry/fsimpl/cgroupfs/BUILD](pkg/sentry/fsimpl/cgroupfs/BUILD)
- [pkg/sentry/fsimpl/cgroupfs/base.go](pkg/sentry/fsimpl/cgroupfs/base.go)
- [pkg/sentry/fsimpl/cgroupfs/cgroupfs.go](pkg/sentry/fsimpl/cgroupfs/cgroupfs.go)
- [pkg/sentry/fsimpl/cgroupfs/cpu.go](pkg/sentry/fsimpl/cgroupfs/cpu.go)
- [pkg/sentry/fsimpl/cgroupfs/cpuacct.go](pkg/sentry/fsimpl/cgroupfs/cpuacct.go)
- [pkg/sentry/fsimpl/cgroupfs/cpuset.go](pkg/sentry/fsimpl/cgroupfs/cpuset.go)
- [pkg/sentry/fsimpl/cgroupfs/job.go](pkg/sentry/fsimpl/cgroupfs/job.go)
- [pkg/sentry/fsimpl/cgroupfs/memory.go](pkg/sentry/fsimpl/cgroupfs/memory.go)
- [pkg/sentry/fsimpl/cgroupfs/pids.go](pkg/sentry/fsimpl/cgroupfs/pids.go)
- [pkg/sentry/kernel/cgroup.go](pkg/sentry/kernel/cgroup.go)
- [pkg/sentry/kernel/task_cgroup.go](pkg/sentry/kernel/task_cgroup.go)
- [pkg/sentry/limits/limits.go](pkg/sentry/limits/limits.go)
- [pkg/sentry/limits/linux.go](pkg/sentry/limits/linux.go)
- [pkg/sentry/syscalls/linux/sys_rlimit.go](pkg/sentry/syscalls/linux/sys_rlimit.go)
- [runsc/boot/limits.go](runsc/boot/limits.go)
- [runsc/cgroup/BUILD](runsc/cgroup/BUILD)
- [runsc/cgroup/cgroup.go](runsc/cgroup/cgroup.go)
- [runsc/cgroup/cgroup_test.go](runsc/cgroup/cgroup_test.go)
- [runsc/cgroup/cgroup_v2.go](runsc/cgroup/cgroup_v2.go)
- [runsc/cgroup/cgroup_v2_test.go](runsc/cgroup/cgroup_v2_test.go)
- [runsc/cgroup/systemd.go](runsc/cgroup/systemd.go)
- [runsc/cgroup/systemd_test.go](runsc/cgroup/systemd_test.go)
- [test/root/cgroup_test.go](test/root/cgroup_test.go)
- [test/root/chroot_test.go](test/root/chroot_test.go)
- [test/syscalls/linux/cgroup.cc](test/syscalls/linux/cgroup.cc)
- [test/syscalls/linux/itimer.cc](test/syscalls/linux/itimer.cc)
- [test/syscalls/linux/rlimits.cc](test/syscalls/linux/rlimits.cc)
- [test/util/cgroup_util.cc](test/util/cgroup_util.cc)
- [test/util/cgroup_util.h](test/util/cgroup_util.h)
- [test/util/proc_util.cc](test/util/proc_util.cc)
- [test/util/proc_util.h](test/util/proc_util.h)
- [test/util/proc_util_test.cc](test/util/proc_util_test.cc)

</details>



## Purpose and Scope

This document describes gVisor's cgroup (control group) management system, which enforces resource limits on sandboxed containers. Cgroups constrain CPU, memory, I/O, and other resources to prevent resource exhaustion and ensure isolation. For information about other security mechanisms like seccomp filters, see [Seccomp Filters](7.1). For namespace isolation, see [Namespaces and Capabilities](7.3).

gVisor supports both cgroup v1 and v2, with automatic detection and fallback. It integrates with systemd for unified cgroup management in modern Linux distributions and implements an internal `cgroupfs` to expose resource metrics and controls to processes inside the sandbox.

Sources: [runsc/cgroup/cgroup.go:15-50](), [pkg/sentry/fsimpl/cgroupfs/cgroupfs.go:15-57]()

## Cgroup Interface and Architecture

The cgroup system is abstracted through the `Cgroup` interface, which provides a unified API regardless of the underlying cgroup version.

```mermaid
graph TB
    subgraph "runsc/cgroup Package"
        CgroupIface["Cgroup interface<br/>Install(), Uninstall(), Join()<br/>CPUQuota(), MemoryLimit()"]
    end
    
    subgraph "Implementations"
        CgroupV1["cgroupV1 struct<br/>runsc/cgroup/cgroup.go<br/>Maps to controller directories"]
        CgroupV2["cgroupV2 struct<br/>runsc/cgroup/cgroup_v2.go<br/>Unified hierarchy"]
        CgroupSystemd["cgroupSystemd struct<br/>runsc/cgroup/systemd.go<br/>D-Bus integration"]
    end
    
    subgraph "Resource Controllers (Host)"
        CPU["cpu/cpu2<br/>CPU shares, quota, period"]
        Memory["memory/memory2<br/>Limit, reservation, swap"]
        CPUSet["cpuSet/cpuset2<br/>CPU and memory node affinity"]
        BlkIO["blockIO/io2<br/>Block I/O limits"]
        Pids["pids/pid2<br/>Process count limits"]
    end
    
    subgraph "Sentry Internal"
        CgroupFS["pkg/sentry/fsimpl/cgroupfs<br/>Emulated cgroupfs inside sandbox"]
        Registry["kernel.CgroupRegistry<br/>Tracks hierarchies and membership"]
    end
    
    CgroupIface --> CgroupV1
    CgroupIface --> CgroupV2
    CgroupIface --> CgroupSystemd
    
    CgroupV1 --> CPU
    CgroupV2 --> CPU
    
    CgroupV1 --> Memory
    CgroupV2 --> Memory
    
    CgroupSystemd --> CgroupV2
    
    CgroupFS --> Registry
```

**Key Code Entities:**
- `Cgroup` (interface): Defines methods for lifecycle and resource inspection [runsc/cgroup/cgroup.go:316-342]().
- `cgroupV1` (struct): Implementation for legacy cgroup hierarchies [runsc/cgroup/cgroup.go:391-403]().
- `cgroupV2` (struct): Implementation for the unified cgroup v2 hierarchy [runsc/cgroup/cgroup_v2.go:69-78]().
- `controllers`: A map of string names to host controller implementations like `cpu`, `memory`, and `pids` [runsc/cgroup/cgroup.go:51-69]().

Sources: [runsc/cgroup/cgroup.go:316-342](), [runsc/cgroup/cgroup_v2.go:69-78](), [runsc/cgroup/cgroup.go:51-69]()

## Cgroup Detection and Initialization

gVisor automatically detects the host's cgroup version and creates the appropriate implementation.

```mermaid
graph TB
    Start["NewFromPath() or NewFromPid()"]
    
    CheckV2{"IsOnlyV2()?<br/>Check unix.CGROUP2_SUPER_MAGIC"}
    
    LoadPaths["loadPaths()<br/>Parse /proc/[pid]/cgroup"]
    
    CreateV2["newCgroupV2()<br/>Read cgroup.controllers"]
    
    CheckSystemd{"useSystemd flag?"}
    
    CreateSystemd["newCgroupV2Systemd()<br/>D-Bus connection"]
    
    CreateV1["cgroupV1 struct<br/>Per-controller paths"]
    
    Return["Return Cgroup interface"]
    
    Start --> CheckV2
    CheckV2 -->|"Yes"| CreateV2
    CheckV2 -->|"No"| LoadPaths
    
    CreateV2 --> CheckSystemd
    CheckSystemd -->|"Yes"| CreateSystemd
    CheckSystemd -->|"No"| Return
    CreateSystemd --> Return
    
    LoadPaths --> CreateV1
    CreateV1 --> Return
```

**Version Detection:**
The `IsOnlyV2()` function uses `unix.Statfs` on `/sys/fs/cgroup` to check for `CGROUP2_SUPER_MAGIC` [runsc/cgroup/cgroup.go:71-79]().

**Path Resolution:**
The `loadPaths` function parses `/proc/[pid]/cgroup` to determine which controllers the process belongs to [runsc/cgroup/cgroup.go:212-228](). It uses `loadPathsHelper` to map controller names to paths, handling both unified (v2) and legacy (v1) formats [runsc/cgroup/cgroup.go:230-260]().

Sources: [runsc/cgroup/cgroup.go:71-79](), [runsc/cgroup/cgroup.go:212-260]()

## Cgroup v2 and Systemd Integration

### Unified Hierarchy
In cgroup v2, all controllers are managed in a single tree. gVisor enables controllers in the subtree by writing to `cgroup.subtree_control` at each level of the path [runsc/cgroup/cgroup_v2.go:96-127]().

### Systemd Support
If systemd is used, gVisor communicates via D-Bus to create a transient unit (usually a `.scope`).
- **Unit Creation**: Uses `StartTransientUnitContext` to create the unit with specific properties [runsc/cgroup/systemd.go:141-196]().
- **Property Mapping**: OCI resource limits are mapped to systemd properties (e.g., `MemoryMax`, `CPUWeight`) [runsc/cgroup/systemd.go:213-227]().

Sources: [runsc/cgroup/cgroup_v2.go:96-127](), [runsc/cgroup/systemd.go:141-227]()

## Internal Cgroupfs Implementation

The Sentry emulates a `cgroupfs` filesystem inside the sandbox to satisfy applications that read resource metrics or attempt to manage sub-cgroups.

```mermaid
graph TD
    subgraph "Filesystem Space"
        CGInode["cgroupInode struct<br/>pkg/sentry/fsimpl/cgroupfs/base.go"]
        CGDir["dir struct<br/>kernfs-based directory"]
    end

    subgraph "Kernel Logic Space"
        KTask["kernel.Task struct<br/>pkg/sentry/kernel/task_cgroup.go"]
        Registry["kernel.CgroupRegistry<br/>pkg/sentry/kernel/cgroup.go"]
    end

    CGInode -->|Implements| CGImpl["kernel.CgroupImpl interface"]
    KTask -->|Belongs to| CGInode
    Registry -->|Manages| CGInode
    
    CGInode -->|Has| Controllers["map[Type]controller"]
```

### Key Components:
- **`cgroupInode`**: Implements the `kernel.CgroupImpl` interface and represents a directory in the emulated cgroupfs [pkg/sentry/fsimpl/cgroupfs/base.go:152-170]().
- **`CgroupRegistry`**: Tracks all active hierarchies and cgroups within the Sentry [pkg/sentry/kernel/cgroup.go:250-268]().
- **Task Membership**: Tasks maintain a set of cgroups they belong to in `Task.cgroups` [pkg/sentry/kernel/task_cgroup.go:35-56]().

### Task Migration
Tasks can be moved between cgroups using `MigrateCgroup`. This involves a two-phase commit:
1. **`PrepareMigrate`**: Controllers check if the migration is permissible [pkg/sentry/kernel/task_cgroup.go:154-170]().
2. **`CommitMigrate`**: Completes the migration and updates task references [pkg/sentry/kernel/task_cgroup.go:163-173]().

Sources: [pkg/sentry/fsimpl/cgroupfs/base.go:152-170](), [pkg/sentry/kernel/task_cgroup.go:35-56](), [pkg/sentry/kernel/task_cgroup.go:154-173]()

## Resource Limit Enforcement

Host resource limits are enforced by writing to the host's cgroupfs files:
- **Memory**: `memory.limit_in_bytes` (v1) or `memory.max` (v2) [runsc/cgroup/cgroup.go:736-766](), [runsc/cgroup/cgroup_v2.go:318-347]().
- **CPU**: `cpu.cfs_quota_us` (v1) or `cpu.max` (v2) [runsc/cgroup/cgroup.go:646-681](), [runsc/cgroup/cgroup_v2.go:411-445]().

### Internal Resource Charging
Inside the Sentry, controllers can "charge" for resources. For example, the `pids` controller tracks the number of tasks.

```go
// Charge charges a controller for a particular resource.
func (c *cgroupInode) Charge(t *kernel.Task, d *kernfs.Dentry, ctl kernel.CgroupControllerType, res kernel.CgroupResourceType, value int64) error {
    if ctrl, ok := c.controllers[ctl]; ok {
        return ctrl.Charge(t, d, res, value)
    }
    return nil
}
```

This internal charging mechanism allows gVisor to simulate Linux's resource accounting for processes running inside the sandbox, even if the actual physical limits are enforced by the host cgroup.

Sources: [runsc/cgroup/cgroup.go:736-766](), [runsc/cgroup/cgroup_v2.go:411-445](), [pkg/sentry/kernel/cgroup.go:215-226](), [pkg/sentry/fsimpl/cgroupfs/base.go:146-147]()

---

# Page: Namespaces and Capabilities

# Namespaces and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/basic/filecap/Dockerfile](images/basic/filecap/Dockerfile)
- [pkg/abi/linux/capability.go](pkg/abi/linux/capability.go)
- [pkg/abi/linux/prctl.go](pkg/abi/linux/prctl.go)
- [pkg/abi/linux/xattr.go](pkg/abi/linux/xattr.go)
- [pkg/sentry/kernel/auth/BUILD](pkg/sentry/kernel/auth/BUILD)
- [pkg/sentry/kernel/auth/capability_set.go](pkg/sentry/kernel/auth/capability_set.go)
- [pkg/sentry/kernel/auth/capability_set_test.go](pkg/sentry/kernel/auth/capability_set_test.go)
- [pkg/sentry/kernel/auth/credentials.go](pkg/sentry/kernel/auth/credentials.go)
- [pkg/sentry/kernel/ptrace.go](pkg/sentry/kernel/ptrace.go)
- [pkg/sentry/kernel/task_identity.go](pkg/sentry/kernel/task_identity.go)
- [pkg/sentry/syscalls/linux/sys_prctl.go](pkg/sentry/syscalls/linux/sys_prctl.go)
- [pkg/sentry/syscalls/linux/sys_xattr.go](pkg/sentry/syscalls/linux/sys_xattr.go)
- [pkg/sentry/vfs/memxattr/BUILD](pkg/sentry/vfs/memxattr/BUILD)
- [pkg/sentry/vfs/memxattr/xattr.go](pkg/sentry/vfs/memxattr/xattr.go)
- [pkg/sentry/vfs/permissions.go](pkg/sentry/vfs/permissions.go)
- [test/e2e/exec_test.go](test/e2e/exec_test.go)
- [test/syscalls/linux/capabilities.cc](test/syscalls/linux/capabilities.cc)
- [test/syscalls/linux/chown.cc](test/syscalls/linux/chown.cc)
- [test/syscalls/linux/chroot.cc](test/syscalls/linux/chroot.cc)
- [test/syscalls/linux/prctl.cc](test/syscalls/linux/prctl.cc)
- [test/syscalls/linux/ptrace.cc](test/syscalls/linux/ptrace.cc)
- [test/syscalls/linux/rename.cc](test/syscalls/linux/rename.cc)
- [test/syscalls/linux/uidgid.cc](test/syscalls/linux/uidgid.cc)
- [test/syscalls/linux/utimes.cc](test/syscalls/linux/utimes.cc)
- [test/syscalls/linux/xattr.cc](test/syscalls/linux/xattr.cc)
- [test/util/BUILD](test/util/BUILD)
- [test/util/fs_util.cc](test/util/fs_util.cc)
- [test/util/fs_util.h](test/util/fs_util.h)
- [test/util/test_util.cc](test/util/test_util.cc)
- [test/util/test_util.h](test/util/test_util.h)

</details>



## Purpose and Scope

This document describes how gVisor implements Linux namespaces and capabilities to provide isolation and fine-grained privilege control for sandboxed applications. It covers the architecture, lifecycle, and management of namespace objects and capability sets within the Sentry kernel emulation layer.

For information about security mechanisms like seccomp filters, see [Seccomp Filters](#7.1). For cgroup resource management, see [Cgroup Resource Management](#7.2).

---

## Overview

Linux namespaces provide process isolation by virtualizing system resources. Each namespace type isolates a different aspect of the system:

- **User Namespace**: UID/GID mappings and capability isolation.
- **PID Namespace**: Process ID isolation with hierarchical structure.
- **Mount Namespace**: Filesystem view isolation.
- **Network Namespace**: Network stack isolation (interfaces, routing, firewall).
- **IPC Namespace**: System V IPC object isolation.
- **UTS Namespace**: Hostname and domain name isolation.

Linux capabilities divide root privileges into distinct units that can be independently enabled or disabled for processes. gVisor emulates this capability system to provide fine-grained access control, including support for YAMA ptrace scopes and extended attribute (xattr) permissions.

---

## Namespace Architecture in gVisor

### Kernel Namespace Structure

```mermaid
graph TB
    Kernel["kernel.Kernel<br/>Root kernel instance"]
    
    subgraph "Root Namespaces"
        RootUserNS["rootUserNamespace<br/>*auth.UserNamespace<br/>UID/GID mappings"]
        RootNetNS["rootNetworkNamespace<br/>*inet.Namespace<br/>Network stack"]
        RootUTSNS["rootUTSNamespace<br/>*UTSNamespace<br/>Hostname info"]
        RootIPCNS["rootIPCNamespace<br/>*IPCNamespace<br/>IPC objects"]
        RootPIDNS["TaskSet.Root<br/>*PIDNamespace<br/>PID allocations"]
    end
    
    subgraph "Task Namespaces"
        Task["Task<br/>Individual thread"]
        TaskCreds["creds<br/>auth.AtomicPtrCredentials<br/>KUID, KGID, Capabilities"]
        TaskUTS["utsns<br/>*UTSNamespace"]
        TaskIPC["ipcns<br/>*IPCNamespace"]
        TaskNet["netns<br/>*inet.Namespace"]
        TaskMount["mountNamespace<br/>*vfs.MountNamespace"]
        TaskPID["tg.pidns<br/>*PIDNamespace"]
    end
    
    Kernel --> RootUserNS
    Kernel --> RootNetNS
    Kernel --> RootUTSNS
    Kernel --> RootIPCNS
    Kernel --> RootPIDNS
    
    Task --> TaskCreds
    Task --> TaskUTS
    Task --> TaskIPC
    Task --> TaskNet
    Task --> TaskMount
    Task --> TaskPID
    
    TaskCreds -.inherits from.-> RootUserNS
    TaskUTS -.may reference.-> RootUTSNS
    TaskIPC -.may reference.-> RootIPCNS
    TaskNet -.may reference.-> RootNetNS
    TaskPID -.child of.-> RootPIDNS
```

**Sources:**
- [pkg/sentry/kernel/kernel.go:179-187]()
- [pkg/sentry/kernel/task.go:461-481]()

The `kernel.Kernel` structure maintains root namespace instances that serve as the default for all tasks [pkg/sentry/kernel/kernel.go:179-187](). Each `Task` holds references to its own namespace instances, which may be shared with other tasks or may be unique isolated namespaces [pkg/sentry/kernel/task.go:461-481]().

---

## User Namespace and Credentials

### Credential Structure

User namespaces provide UID/GID mapping and capability isolation. In gVisor, credentials are managed through the `auth` package.

```mermaid
graph TB
    Task["Task"]
    Creds["auth.Credentials<br/>Immutable credential set"]
    
    subgraph "Credential Components"
        RealKUID["RealKUID<br/>Real user ID"]
        RealKGID["RealKGID<br/>Real group ID"]
        EffKUID["EffectiveKUID<br/>Effective user ID"]
        EffKGID["EffectiveKGID<br/>Effective group ID"]
        SavedKUID["SavedKUID"]
        SavedKGID["SavedKGID"]
        ExtraKGIDs["ExtraKGIDs<br/>Supplementary groups"]
        Caps["Capabilities<br/>TaskCapabilities"]
    end
    
    subgraph "Capability Sets"
        PermittedCaps["PermittedCaps<br/>CapabilitySet<br/>Max capabilities"]
        InheritableCaps["InheritableCaps<br/>CapabilitySet<br/>Preserved across execve"]
        EffectiveCaps["EffectiveCaps<br/>CapabilitySet<br/>Currently active"]
        BoundingCaps["BoundingCaps<br/>CapabilitySet<br/>Limit on gains"]
        AmbientCaps["AmbientCaps<br/>CapabilitySet<br/>Non-privileged preserved"]
    end
    
    Task -->|"creds.Load()"| Creds
    Creds --> RealKUID
    Creds --> RealKGID
    Creds --> EffKUID
    Creds --> EffKGID
    Creds --> SavedKUID
    Creds --> SavedKGID
    Creds --> ExtraKGIDs
    Creds --> Caps
    
    Caps --> PermittedCaps
    Caps --> InheritableCaps
    Caps --> EffectiveCaps
    Caps --> BoundingCaps
    Caps --> AmbientCaps
```

**Sources:**
- [pkg/sentry/kernel/task.go:456-461]()
- [pkg/sentry/kernel/auth/credentials.go:34-75]()
- [pkg/sentry/kernel/task_identity.go:27-29]()

The `Task.creds` field is an atomic pointer to an immutable `auth.Credentials` object [pkg/sentry/kernel/task.go:184](). When credentials need to change (e.g., via `setuid`), a new `Credentials` object is created and atomically swapped in [pkg/sentry/kernel/task_identity.go:167-170]().

### User Namespace Creation

User namespaces are created during `clone()` with the `CLONE_NEWUSER` flag:

| Step | Action | Code Location |
|------|--------|---------------|
| 1. Check chroot | Verify task is not in chroot environment | [pkg/sentry/kernel/task_clone.go:110-112]() |
| 2. Create namespace | Call `creds.NewChildUserNamespace()` | [pkg/sentry/kernel/task_clone.go:113-116]() |
| 3. Check capabilities | Verify `CAP_SYS_ADMIN` in new namespace for other namespace creation | [pkg/sentry/kernel/task_clone.go:118-120]() |
| 4. Fork credentials | Create new credentials in child namespace | [pkg/sentry/kernel/task_clone.go:300-302]() |

**Sources:**
- [pkg/sentry/kernel/task_clone.go:96-120]()

---

## PID Namespace

PID namespaces provide process ID isolation with a hierarchical structure. Each PID namespace has its own independent set of process IDs.

### PID Namespace Hierarchy

```mermaid
graph TB
    RootPIDNS["Root PID Namespace<br/>kernel.TaskSet.Root<br/>*PIDNamespace"]
    
    Container1PIDNS["Container 1 PID NS<br/>child namespace"]
    Container2PIDNS["Container 2 PID NS<br/>child namespace"]
    
    TG1["ThreadGroup 1<br/>PID 1 in root<br/>PID 1 in container 1"]
    TG2["ThreadGroup 2<br/>PID 2 in root<br/>PID 1 in container 2"]
    TG3["ThreadGroup 3<br/>PID 3 in root<br/>not visible in containers"]
    
    Task1["Task TID=1"]
    Task2["Task TID=2"]
    Task3["Task TID=3"]
    
    RootPIDNS -->|owns| Container1PIDNS
    RootPIDNS -->|owns| Container2PIDNS
    
    Container1PIDNS -->|maps| TG1
    Container2PIDNS -->|maps| TG2
    RootPIDNS -->|maps| TG1
    RootPIDNS -->|maps| TG2
    RootPIDNS -->|maps| TG3
    
    TG1 --> Task1
    TG2 --> Task2
    TG3 --> Task3
```

**Sources:**
- [pkg/sentry/kernel/task_clone.go:226-232]()
- [pkg/sentry/kernel/kernel.go:481]()

### PID Namespace Operations

PID namespaces are created with `CLONE_NEWPID` during `clone()`:

```mermaid
sequenceDiagram
    participant ParentTask as Parent Task
    participant Clone as Task.Clone()
    participant PIDNamespace as PIDNamespace
    participant ChildTask as Child Task
    
    ParentTask->>Clone: clone(CLONE_NEWPID)
    Clone->>Clone: Check t.childPIDNamespace
    alt childPIDNamespace set
        Clone->>Clone: Use existing child namespace
    else CLONE_NEWPID flag set
        Clone->>PIDNamespace: pidns.NewChild(userns)
        PIDNamespace-->>Clone: New PID namespace
    end
    Clone->>ChildTask: Create task in new namespace
    ChildTask-->>Clone: Task with isolated PIDs
```

**Sources:**
- [pkg/sentry/kernel/task_clone.go:226-232]()

Constraints on PID namespaces:
- Thread groups (`CLONE_THREAD`) cannot span PID namespaces [pkg/sentry/kernel/task_clone.go:67-69]().
- The two different ways of specifying a new PID namespace (`CLONE_NEWPID` and `t.childPIDNamespace`) are incompatible [pkg/sentry/kernel/task_clone.go:72-74]().

---

## Mount Namespace

Mount namespaces isolate filesystem mount points. Each mount namespace maintains its own view of the filesystem tree.

### Mount Namespace Creation

Mount namespaces are created with `CLONE_NEWNS`:

| Operation | Behavior |
|-----------|----------|
| **Clone with CLONE_NEWNS** | Creates new mount namespace by cloning parent's mount tree [pkg/sentry/kernel/task_clone.go:204-216](). |
| **FSContext handling** | Must fork `FSContext` when creating new mount namespace [pkg/sentry/kernel/task_clone.go:193-203](). |
| **VFS operation** | Calls `vfs.CloneMountNamespace()` to duplicate mount tree [pkg/sentry/kernel/task_clone.go:204-216](). |
| **Root/CWD update** | Updates `FSContext` root and cwd references in new namespace [pkg/sentry/kernel/task_clone.go:204-216](). |

**Sources:**
- [pkg/sentry/kernel/task_clone.go:204-216]()

Constraints:
- `CLONE_FS | CLONE_NEWNS` is invalid (cannot share `FSContext` with different mount namespace) [pkg/sentry/kernel/task_clone.go:83-85]().

---

## Network Namespace

Network namespaces isolate network stacks, including network interfaces, routing tables, and firewall rules.

### Network Namespace Creation

```mermaid
sequenceDiagram
    participant Task as Parent Task
    participant Clone as Task.Clone()
    participant Inet as inet.Namespace
    participant NSFS as nsfs (namespace filesystem)
    
    Task->>Clone: clone(CLONE_NEWNET)
    Clone->>Clone: Verify CAP_SYS_ADMIN
    Clone->>Inet: inet.NewNamespace(parentNetNS, userns)
    Inet-->>Clone: New network namespace
    Clone->>NSFS: nsfs.NewInode(netns)
    NSFS-->>Clone: Inode for /proc/self/ns/net
    Clone->>Inet: netns.SetInode(inode)
    Clone->>Task: Child task with new netns
```

**Sources:**
- [pkg/sentry/kernel/task_clone.go:150-160]()

Network namespace creation requires `CAP_SYS_ADMIN` in the target user namespace [pkg/sentry/kernel/task_clone.go:118-120]().

---

## Capability Management and Privilege Checks

gVisor implements fine-grained privilege control through the `auth` package and specific kernel-level checks.

### Credential Modification
The Sentry emulates Linux UID/GID management syscalls. For example, `setuid(2)` checks if the task has `CAP_SETUID` to allow setting real and saved UIDs, otherwise it only allows changing the effective UID to the real or saved UID [pkg/sentry/kernel/task_identity.go:69-80]().

### Capability Checks in VFS
Filesystem operations use `GenericCheckPermissions` to validate credentials against file mode, KUID, and KGID [pkg/sentry/vfs/permissions.go:63-92]().

- **CAP_DAC_READ_SEARCH**: Allows reading and searching directories, and reading files [pkg/sentry/vfs/permissions.go:78-82]().
- **CAP_DAC_OVERRIDE**: Allows arbitrary access to directories and read/write access to files [pkg/sentry/vfs/permissions.go:86-90]().
- **CAP_CHOWN**: Required to change file ownership [pkg/sentry/vfs/permissions.go:207-210]().
- **CAP_FSETID**: Required to keep the `S_ISGID` bit when changing file metadata if the group doesn't match the caller [pkg/sentry/vfs/permissions.go:202-205]().

### Extended Attributes (xattrs)
Extended attributes are subject to prefix-based security checks [test/syscalls/linux/xattr.cc:109-118]().
- **Trusted xattrs**: Access to the `trusted.` prefix is restricted.
- **Security xattrs**: gVisor restricts certain security attributes, such as returning `EOPNOTSUPP` for `security.capacity` [test/syscalls/linux/xattr.cc:120-131]().
- **Security Capability**: Writing to a file removes the `security.capability` xattr [test/syscalls/linux/xattr.cc:133-180]().

### YAMA Ptrace Scope
gVisor emulates the YAMA LSM `ptrace_scope` to restrict process tracing [pkg/sentry/kernel/ptrace.go:109-134]().
- **YAMA_SCOPE_RELATIONAL**: A tracer can only attach to a tracee that is a descendant, unless an exception is set via `PR_SET_PTRACER` [pkg/sentry/kernel/ptrace.go:126-132]().
- Relational checks are performed in `CanTrace` [pkg/sentry/kernel/ptrace.go:109-134]().

### Prctl and Securebits
The `prctl(2)` syscall manages task-specific security settings [pkg/sentry/syscalls/linux/sys_prctl.go:33]():
- **PR_SET_KEEPCAPS**: Controls whether permitted capabilities are cleared when UIDs change to non-zero [pkg/sentry/syscalls/linux/sys_prctl.go:83-96]().
- **PR_SET_NO_NEW_PRIVS**: Prevents gaining new privileges [pkg/sentry/syscalls/linux/sys_prctl.go:180-185]().
- **PR_SET_PTRACER**: Configures YAMA ptrace exceptions [pkg/sentry/syscalls/linux/sys_prctl.go:196-212]().

---

## Code Entity Reference

| Code Entity | Role | Source |
| :--- | :--- | :--- |
| `auth.Credentials` | Primary structure holding UIDs, GIDs, and capability sets. | [pkg/sentry/kernel/auth/credentials.go:34]() |
| `Task.CanTrace` | Implements ptrace access mode checks including YAMA. | [pkg/sentry/kernel/ptrace.go:109]() |
| `GenericCheckPermissions` | Core VFS permission logic using credentials and capabilities. | [pkg/sentry/vfs/permissions.go:63]() |
| `Task.SetUID` | Emulates the `setuid` syscall logic and capability updates. | [pkg/sentry/kernel/task_identity.go:54]() |
| `ptraceOptions` | Tracks ptrace settings set via `PTRACE_SETOPTIONS`. | [pkg/sentry/kernel/ptrace.go:32]() |

**Sources:**
- [pkg/sentry/kernel/auth/credentials.go:34-75]()
- [pkg/sentry/kernel/ptrace.go:109-134]()
- [pkg/sentry/vfs/permissions.go:63-92]()
- [pkg/sentry/kernel/task_identity.go:54-81]()
- [pkg/sentry/syscalls/linux/sys_prctl.go:33-212]()

---

# Page: GPU Support and Hardware Acceleration

# GPU Support and Hardware Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/gpu/stable-diffusion-xl/Dockerfile.x86_64](images/gpu/stable-diffusion-xl/Dockerfile.x86_64)
- [images/gpu/stable-diffusion-xl/download_checkpoints.py](images/gpu/stable-diffusion-xl/download_checkpoints.py)
- [images/gpu/stable-diffusion-xl/generate_image](images/gpu/stable-diffusion-xl/generate_image)
- [images/gpu/stable-diffusion-xl/generate_image.py](images/gpu/stable-diffusion-xl/generate_image.py)
- [images/tpu/jax/Dockerfile.x86_64](images/tpu/jax/Dockerfile.x86_64)
- [pkg/abi/nvgpu/classes.go](pkg/abi/nvgpu/classes.go)
- [pkg/abi/nvgpu/ctrl.go](pkg/abi/nvgpu/ctrl.go)
- [pkg/abi/nvgpu/frontend.go](pkg/abi/nvgpu/frontend.go)
- [pkg/abi/nvgpu/nvgpu.go](pkg/abi/nvgpu/nvgpu.go)
- [pkg/abi/nvgpu/uvm.go](pkg/abi/nvgpu/uvm.go)
- [pkg/abi/tpu/tpu.go](pkg/abi/tpu/tpu.go)
- [pkg/sentry/devices/nvproxy/BUILD](pkg/sentry/devices/nvproxy/BUILD)
- [pkg/sentry/devices/nvproxy/frontend.go](pkg/sentry/devices/nvproxy/frontend.go)
- [pkg/sentry/devices/nvproxy/frontend_unsafe.go](pkg/sentry/devices/nvproxy/frontend_unsafe.go)
- [pkg/sentry/devices/nvproxy/nvproxy.go](pkg/sentry/devices/nvproxy/nvproxy.go)
- [pkg/sentry/devices/nvproxy/object.go](pkg/sentry/devices/nvproxy/object.go)
- [pkg/sentry/devices/nvproxy/save_restore.go](pkg/sentry/devices/nvproxy/save_restore.go)
- [pkg/sentry/devices/nvproxy/save_restore_unsafe.go](pkg/sentry/devices/nvproxy/save_restore_unsafe.go)
- [pkg/sentry/devices/nvproxy/seccomp_filters.go](pkg/sentry/devices/nvproxy/seccomp_filters.go)
- [pkg/sentry/devices/nvproxy/uvm.go](pkg/sentry/devices/nvproxy/uvm.go)
- [pkg/sentry/devices/nvproxy/uvm_unsafe.go](pkg/sentry/devices/nvproxy/uvm_unsafe.go)
- [pkg/sentry/devices/nvproxy/version.go](pkg/sentry/devices/nvproxy/version.go)
- [pkg/test/dockerutil/gpu.go](pkg/test/dockerutil/gpu.go)
- [runsc/boot/nvproxy.go](runsc/boot/nvproxy.go)
- [runsc/cmd/chroot.go](runsc/cmd/chroot.go)
- [runsc/cmd/util/BUILD](runsc/cmd/util/BUILD)
- [runsc/cmd/util/tpu.go](runsc/cmd/util/tpu.go)
- [runsc/specutils/nvidia.go](runsc/specutils/nvidia.go)
- [test/gpu/BUILD](test/gpu/BUILD)
- [test/gpu/cuda_test.go](test/gpu/cuda_test.go)
- [test/gpu/gvisor.png](test/gpu/gvisor.png)
- [test/gpu/imagegen_test.go](test/gpu/imagegen_test.go)
- [test/gpu/nccl_test.go](test/gpu/nccl_test.go)
- [test/gpu/ollama/ollama.go](test/gpu/ollama/ollama.go)
- [test/gpu/pytorch_test.go](test/gpu/pytorch_test.go)
- [test/gpu/smoke_test.go](test/gpu/smoke_test.go)
- [test/gpu/sr_test.go](test/gpu/sr_test.go)
- [test/gpu/stablediffusion/BUILD](test/gpu/stablediffusion/BUILD)
- [test/gpu/stablediffusion/stablediffusion.go](test/gpu/stablediffusion/stablediffusion.go)
- [test/gpu/textgen_test.go](test/gpu/textgen_test.go)
- [test/gpu/vllm/vllm_test.go](test/gpu/vllm/vllm_test.go)

</details>



This document explains how gVisor provides hardware acceleration for sandboxed containers, primarily focusing on NVIDIA GPU support via `nvproxy` and TPU support via `tpuproxy`. These mechanisms allow containers to leverage hardware capabilities for compute, machine learning, and graphics operations by proxying driver requests from the sandbox to the host's hardware drivers.

## Overview

gVisor's hardware acceleration strategy is based on **ioctl proxying**. Instead of providing direct hardware access, the Sentry kernel emulates device files (like `/dev/nvidia0` or `/dev/vfio/vfio`) and intercepts device-specific system calls. These calls are validated against a version-specific ABI and then forwarded to the host's actual device drivers.

### Key Components

*   **nvproxy**: Proxies the NVIDIA GPU Linux kernel driver. It manages complex object lifecycles and handles the unstable NVIDIA driver ABI [pkg/sentry/devices/nvproxy/nvproxy.go:15-25]().
*   **tpuproxy**: Provides access to Google TPUs by proxying the Gasket and VFIO driver interfaces [runsc/cmd/chroot.go:158-170]().
*   **ABI Versioning**: A system to track and support specific versions of host drivers, ensuring that the Sentry correctly understands the structure of intercepted ioctls [pkg/sentry/devices/nvproxy/version.go:88-107]().

**Hardware Acceleration Architecture**

```mermaid
graph TB
    subgraph Sandbox["gVisor Sandbox"]
        App["Application Process<br>(CUDA / PyTorch / JAX)"]
        Sentry["Sentry Kernel<br>(pkg/sentry/kernel)"]
        App -->|"ioctl / mmap"| Sentry
    end

    subgraph Proxies["Proxy Subsystem"]
        NVProxy["nvproxy<br>(pkg/sentry/devices/nvproxy)"]
        TPUProxy["tpuproxy<br>(runsc/cmd/util/tpu.go)"]
        Sentry --> NVProxy
        Sentry --> TPUProxy
    end

    subgraph Host["Host OS"]
        NVDriver["NVIDIA Driver<br>(/dev/nvidia*)"]
        TPUDriver["TPU Driver<br>(/dev/vfio/*)"]
        NVProxy -->|"Forwarded ioctl"| NVDriver
        TPUProxy -->|"Forwarded ioctl"| TPUDriver
    end

    subgraph Hardware["Physical Hardware"]
        GPU["NVIDIA GPU"]
        TPU["Google TPU"]
        NVDriver --> GPU
        TPUDriver --> TPU
    end
```

Sources: [pkg/sentry/devices/nvproxy/nvproxy.go:15-25](), [runsc/cmd/chroot.go:158-170]()

## nvproxy: NVIDIA Driver Proxy

The `nvproxy` package implements proxying for the NVIDIA GPU Linux kernel driver. It supports specific GPU architectures including T4, L4, A100, A10G, and H100 [pkg/sentry/devices/nvproxy/nvproxy.go:15-19](). Because the NVIDIA driver interface is unstable and changes between versions, `nvproxy` implements a strict ABI matching system.

### Architecture and Lifecycle
`nvproxy` registers several device implementations in the Sentry's VFS:
*   **Frontend Devices**: `/dev/nvidia#` and `/dev/nvidiactl`, implemented by `frontendDevice` [pkg/sentry/devices/nvproxy/frontend.go:44-47]().
*   **UVM Device**: `/dev/nvidia-uvm`, implemented by `uvmDevice` [pkg/sentry/devices/nvproxy/uvm.go:39-41]().

When an application opens these files, `nvproxy` opens the corresponding file on the host and maintains a mapping between the sandboxed file description (`frontendFD` or `uvmFD`) and the host file descriptor [pkg/sentry/devices/nvproxy/frontend.go:61-87]().

### Driver ABI Management
The Sentry maintains a global map of supported driver versions [pkg/sentry/devices/nvproxy/version.go:133-134](). Each version defines a `driverABI` struct which contains dispatch tables for:
*   **Frontend Ioctls**: Handlers for base NVIDIA driver commands [pkg/sentry/devices/nvproxy/version.go:92]().
*   **UVM Ioctls**: Handlers for Unified Virtual Memory commands [pkg/sentry/devices/nvproxy/version.go:93]().
*   **Control Commands**: Nested commands within `NV_ESC_RM_CONTROL` [pkg/sentry/devices/nvproxy/version.go:94]().
*   **Allocation Classes**: Handlers for resource allocation based on class ID [pkg/sentry/devices/nvproxy/version.go:95]().

For details on the proxying pipeline and object tracking, see [nvproxy: NVIDIA Driver Proxy](#8.1).

Sources: [pkg/sentry/devices/nvproxy/nvproxy.go:15-19](), [pkg/sentry/devices/nvproxy/version.go:88-107](), [pkg/sentry/devices/nvproxy/frontend.go:41-60]()

## TPU Proxy Support

gVisor provides TPU acceleration by proxying the Gasket (Google ASIC Software, Kernel Extensions, and Tools) and VFIO interfaces. This allows sandboxed workloads (like those using JAX or TensorFlow) to communicate with TPU hardware.

### TPU Proxy Components
The `tpuproxy` implementation focuses on proxying the necessary system calls to the host TPU drivers. It handles:
*   **VFIO Ioctls**: Commands for memory management and device control [pkg/abi/tpu/tpu.go:1-50]().
*   **Chroot Integration**: `runsc` sets up a minimal procfs and mounts TPU device files into the sandbox's chroot to allow the Sentry to access host devices [runsc/cmd/chroot.go:158-170]().
*   **Memory Mapping**: Securely forwarding `mmap` requests to the host TPU file descriptors.

### Seccomp Isolation
TPU support includes specific seccomp filter extensions that allow the Sentry to perform necessary host operations while maintaining isolation. These filters permit the `ioctl` commands required by the TPU runtime [pkg/sentry/devices/nvproxy/seccomp_filters.go:129-145]().

Sources: [runsc/cmd/chroot.go:158-170](), [pkg/abi/tpu/tpu.go:1-50]()

## Hardware Acceleration Code Map

This diagram maps the high-level hardware acceleration concepts to the specific code entities that implement them.

```mermaid
graph LR
    subgraph "Sentry Code Space"
        NVP["nvproxy.nvproxy<br>(pkg/sentry/devices/nvproxy/nvproxy.go)"]
        DABI["nvproxy.driverABI<br>(pkg/sentry/devices/nvproxy/version.go)"]
        FFD["nvproxy.frontendFD<br>(pkg/sentry/devices/nvproxy/frontend.go)"]
        UFD["nvproxy.uvmFD<br>(pkg/sentry/devices/nvproxy/uvm.go)"]
        SF["nvproxy.Filters<br>(pkg/sentry/devices/nvproxy/seccomp_filters.go)"]
    end

    subgraph "ABI Definition Space"
        NVGPU["pkg/abi/nvgpu"]
        TPU_ABI["pkg/abi/tpu"]
        NV_ALLOC["nvgpu.NV_ESC_RM_ALLOC<br>(pkg/abi/nvgpu/frontend.go)"]
        UVM_INIT["nvgpu.UVM_INITIALIZE<br>(pkg/abi/nvgpu/uvm.go)"]
    end

    FFD -->|"uses"| DABI
    UFD -->|"uses"| DABI
    NVP -->|"manages"| DABI
    DABI -->|"references"| NV_ALLOC
    DABI -->|"references"| UVM_INIT
    SF -->|"references"| NVGPU
```

Sources: [pkg/sentry/devices/nvproxy/version.go:88-107](), [pkg/sentry/devices/nvproxy/nvproxy.go:83-91](), [pkg/sentry/devices/nvproxy/seccomp_filters.go:129-145]()

## GPU and TPU Testing

Hardware acceleration is validated through a specialized test infrastructure that includes:
*   **CUDA Compatibility Matrix**: Ensuring various CUDA toolkit versions (e.g., 12.8) work correctly with proxied driver versions [test/gpu/cuda_test.go:114-125]().
*   **Workload Integration Tests**: Running real-world applications like PyTorch, Ollama, Stable Diffusion, and vLLM inside the sandbox [test/gpu/BUILD:22-53]().
*   **Ioctl Sniffer**: A tool used to record and analyze driver ioctls to aid in supporting new driver versions [test/gpu/BUILD:155-164]().
*   **Parity Testing**: Tests that ensure `nvproxy`'s internal ABI definitions match the actual NVIDIA driver source code [pkg/sentry/devices/nvproxy/BUILD:116-128]().

For details on the testing framework and benchmark tests, see [GPU and TPU Testing](#8.2).

Sources: [test/gpu/BUILD:8-193](), [pkg/sentry/devices/nvproxy/BUILD:116-128](), [test/gpu/cuda_test.go:114-125]()

## Child Pages

- [nvproxy: NVIDIA Driver Proxy](#8.1): Detailed documentation on the ioctl proxying pipeline, ABI versioning, and object lifecycle tracking.
- [GPU and TPU Testing](#8.2): Overview of the GPU/TPU test infrastructure, compatibility matrices, and integration tests.

---

# Page: nvproxy: NVIDIA Driver Proxy

# nvproxy: NVIDIA Driver Proxy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g3doc/presentations/nvidia_tooling.pdf](g3doc/presentations/nvidia_tooling.pdf)
- [g3doc/proposals/nvidia_driver_differ.md](g3doc/proposals/nvidia_driver_differ.md)
- [pkg/abi/linux/vfio.go](pkg/abi/linux/vfio.go)
- [pkg/abi/nvgpu/classes.go](pkg/abi/nvgpu/classes.go)
- [pkg/abi/nvgpu/ctrl.go](pkg/abi/nvgpu/ctrl.go)
- [pkg/abi/nvgpu/frontend.go](pkg/abi/nvgpu/frontend.go)
- [pkg/abi/nvgpu/nvgpu.go](pkg/abi/nvgpu/nvgpu.go)
- [pkg/abi/nvgpu/uvm.go](pkg/abi/nvgpu/uvm.go)
- [pkg/sentry/devices/nvproxy/BUILD](pkg/sentry/devices/nvproxy/BUILD)
- [pkg/sentry/devices/nvproxy/frontend.go](pkg/sentry/devices/nvproxy/frontend.go)
- [pkg/sentry/devices/nvproxy/frontend_unsafe.go](pkg/sentry/devices/nvproxy/frontend_unsafe.go)
- [pkg/sentry/devices/nvproxy/nvconf/version.go](pkg/sentry/devices/nvproxy/nvconf/version.go)
- [pkg/sentry/devices/nvproxy/nvproxy.go](pkg/sentry/devices/nvproxy/nvproxy.go)
- [pkg/sentry/devices/nvproxy/nvproxy_driver_parity_test.go](pkg/sentry/devices/nvproxy/nvproxy_driver_parity_test.go)
- [pkg/sentry/devices/nvproxy/object.go](pkg/sentry/devices/nvproxy/object.go)
- [pkg/sentry/devices/nvproxy/save_restore.go](pkg/sentry/devices/nvproxy/save_restore.go)
- [pkg/sentry/devices/nvproxy/save_restore_unsafe.go](pkg/sentry/devices/nvproxy/save_restore_unsafe.go)
- [pkg/sentry/devices/nvproxy/seccomp_filters.go](pkg/sentry/devices/nvproxy/seccomp_filters.go)
- [pkg/sentry/devices/nvproxy/uvm.go](pkg/sentry/devices/nvproxy/uvm.go)
- [pkg/sentry/devices/nvproxy/uvm_unsafe.go](pkg/sentry/devices/nvproxy/uvm_unsafe.go)
- [pkg/sentry/devices/nvproxy/version.go](pkg/sentry/devices/nvproxy/version.go)
- [pkg/sentry/devices/tpuproxy/BUILD](pkg/sentry/devices/tpuproxy/BUILD)
- [pkg/sentry/devices/tpuproxy/seccomp_filter.go](pkg/sentry/devices/tpuproxy/seccomp_filter.go)
- [runsc/boot/filter/config/BUILD](runsc/boot/filter/config/BUILD)
- [runsc/boot/filter/config/config.go](runsc/boot/filter/config/config.go)
- [runsc/boot/filter/config/config_precompiled.go](runsc/boot/filter/config/config_precompiled.go)
- [runsc/boot/filter/config/config_test.go](runsc/boot/filter/config/config_test.go)
- [runsc/boot/filter/dumpfilter/BUILD](runsc/boot/filter/dumpfilter/BUILD)
- [runsc/boot/filter/dumpfilter/dumpfilter.go](runsc/boot/filter/dumpfilter/dumpfilter.go)
- [runsc/boot/filter/dumpfilter/dumpfilter_test.go](runsc/boot/filter/dumpfilter/dumpfilter_test.go)
- [runsc/boot/filter/dumpfilter/dumpfilter_unsafe.go](runsc/boot/filter/dumpfilter/dumpfilter_unsafe.go)
- [runsc/boot/filter/filter_bench_test.go](runsc/boot/filter/filter_bench_test.go)
- [runsc/boot/nvproxy.go](runsc/boot/nvproxy.go)
- [tools/nvidia_driver_differ/BUILD](tools/nvidia_driver_differ/BUILD)
- [tools/nvidia_driver_differ/driver_ast_parser.cc](tools/nvidia_driver_differ/driver_ast_parser.cc)
- [tools/nvidia_driver_differ/driver_ast_parser.h](tools/nvidia_driver_differ/driver_ast_parser.h)
- [tools/nvidia_driver_differ/driver_ast_parser_test.go](tools/nvidia_driver_differ/driver_ast_parser_test.go)
- [tools/nvidia_driver_differ/parser/BUILD](tools/nvidia_driver_differ/parser/BUILD)
- [tools/nvidia_driver_differ/parser/auxiliary_files.go](tools/nvidia_driver_differ/parser/auxiliary_files.go)
- [tools/nvidia_driver_differ/parser/clang_config.go](tools/nvidia_driver_differ/parser/clang_config.go)
- [tools/nvidia_driver_differ/parser/json_definitions.go](tools/nvidia_driver_differ/parser/json_definitions.go)
- [tools/nvidia_driver_differ/parser/runner.go](tools/nvidia_driver_differ/parser/runner.go)
- [tools/nvidia_driver_differ/parser/sources.go](tools/nvidia_driver_differ/parser/sources.go)
- [tools/nvidia_driver_differ/run_differ.go](tools/nvidia_driver_differ/run_differ.go)
- [tools/nvidia_driver_differ/test_struct.cc](tools/nvidia_driver_differ/test_struct.cc)

</details>



`nvproxy` is gVisor's solution for providing sandboxed access to NVIDIA GPUs. Instead of exposing the host NVIDIA GPU devices directly to the sandbox—which would expose a massive kernel attack surface—gVisor intercepts and proxies the NVIDIA driver's ioctl interface. This allows the Sentry to validate, translate, and filter requests before they reach the host GPU driver.

## Overview and Architecture

The `nvproxy` subsystem acts as a translation layer between the NVIDIA driver ABI expected by the application (e.g., CUDA) and the NVIDIA driver ABI present on the host. It implements a `vfs.Device` that emulates `/dev/nvidiactl`, `/dev/nvidia#`, and `/dev/nvidia-uvm` [pkg/sentry/devices/nvproxy/frontend.go:41-47]().

### Component Relationship

The following diagram illustrates the data flow from an application in the sandbox to the host NVIDIA driver.

**Diagram: nvproxy Request Pipeline**
```mermaid
graph TD
    subgraph "Sandbox (Sentry)"
        App["Application (CUDA/TensorFlow)"]
        App -- "ioctl(fd, CMD, args)" --> VFS["VFS Layer"]
        VFS -- "Dispatch" --> FEFD["frontendFD / uvmFD"]
        FEFD -- "Lookup Handler" --> ABI["driverABI (Version Specific)"]
        ABI -- "Validate & Translate" --> Handler["Ioctl Handler"]
    end

    subgraph "Host Kernel"
        Handler -- "Safe host ioctl()" --> HostDriver["NVIDIA Kernel Driver"]
        HostDriver -- "Hardware Access" --> GPU["NVIDIA GPU"]
    end

    Handler -- "Pin Memory" --> Pinning["Memory Management"]
    Handler -- "Track Objects" --> Tracker["rootClient Object Tracker"]
```
**Sources:** [pkg/sentry/devices/nvproxy/frontend.go:211-213](), [pkg/sentry/devices/nvproxy/nvproxy.go:44-55](), [pkg/sentry/devices/nvproxy/uvm.go:123-151]()

## ABI Versioning

The NVIDIA driver interface is highly version-dependent. `nvproxy` manages this by maintaining a registry of supported driver versions and their corresponding ABIs.

*   **Version Detection:** The Sentry identifies the host driver version and selects the appropriate `driverABI` [pkg/sentry/devices/nvproxy/version.go:131-133]().
*   **ABI Definition:** Each `driverABI` contains maps of handlers for frontend ioctls, UVM ioctls, control commands, and allocation classes [pkg/sentry/devices/nvproxy/version.go:91-98]().
*   **Checksums:** To ensure compatibility, gVisor tracks the SHA256 checksums of NVIDIA driver installers for different architectures [pkg/sentry/devices/nvproxy/version.go:44-61]().

### Code Entity: driverABI
The `driverABI` struct is the central registry for version-specific logic.

| Field | Description | Code Reference |
| :--- | :--- | :--- |
| `frontendIoctl` | Map of `NV_ESC_*` commands to `frontendIoctlHandler` | [pkg/sentry/devices/nvproxy/version.go:92]() |
| `uvmIoctl` | Map of UVM commands to `uvmIoctlHandler` | [pkg/sentry/devices/nvproxy/version.go:93]() |
| `controlCmd` | Map of `NV_ESC_RM_CONTROL` sub-commands to `controlCmdHandler` | [pkg/sentry/devices/nvproxy/version.go:94]() |
| `allocationClass` | Map of `NV_ESC_RM_ALLOC` class IDs to `allocationClassHandler` | [pkg/sentry/devices/nvproxy/version.go:95]() |

**Sources:** [pkg/sentry/devices/nvproxy/version.go:91-98](), [pkg/abi/nvgpu/classes.go:46-140]()

## Object Lifecycle Tracking

`nvproxy` tracks the lifecycle of Resource Manager (RM) objects (clients, devices, subdevices, etc.) to ensure that resources are properly cleaned up when a file descriptor is closed and to prevent unauthorized cross-resource access.

*   **Root Clients:** Each `frontendFD` can own multiple `rootClient` objects, which represent the root of a resource hierarchy [pkg/sentry/devices/nvproxy/frontend.go:130-132]().
*   **Resource Management:** Objects are tracked via handles. For example, `NV01_ROOT_CLIENT` identifies a root resource client [pkg/abi/nvgpu/classes.go:54]().
*   **Cleanup:** When a `frontendFD` is released, it triggers a cascade of resource releases for all owned clients and associated memory mappings [pkg/sentry/devices/nvproxy/frontend.go:136-152]().

**Sources:** [pkg/sentry/devices/nvproxy/frontend.go:136-152](), [pkg/sentry/devices/nvproxy/object.go:1-50](), [pkg/abi/nvgpu/classes.go:35-43]()

## Memory Management and Pinning

GPU workloads involve heavy interaction between host and device memory. `nvproxy` manages this through specialized handlers:

1.  **Ioctl Parameter Translation:** Translating user-space pointers in ioctl structs (often passed as `P64` types) to addresses that are valid in the Sentry's address space [pkg/sentry/devices/nvproxy/frontend_unsafe.go:46-59]().
2.  **Memory Pinning:** Certain UVM operations require pinning memory to ensure consistency during GPU access.
3.  **Mmap Proxying:** `frontendFD` and `uvmFD` implement `memmap.Mappable` to allow the Sentry to manage memory mappings that are backed by the host NVIDIA device [pkg/sentry/devices/nvproxy/frontend.go:104](), [pkg/sentry/devices/nvproxy/uvm.go:82]().

**Sources:** [pkg/sentry/devices/nvproxy/frontend.go:104](), [pkg/sentry/devices/nvproxy/uvm.go:82](), [pkg/abi/nvgpu/ctrl.go:27-32]()

## Seccomp Filter Generation

To maintain the security boundary, the Sentry's seccomp filters are extended to allow specific ioctls required by the driver while blocking others.

*   **Dynamic Filtering:** Based on the detected NVIDIA driver version and the enabled `DriverCaps` (e.g., `CapCompute`, `CapGraphics`), `nvproxy` generates seccomp rules [pkg/sentry/devices/nvproxy/seccomp_filters.go:129-141]().
*   **Capability-Based Access:** Rules are grouped by driver capability. For instance, `frontendIoctlFilters` only adds rules for ioctls if the corresponding capability is enabled [pkg/sentry/devices/nvproxy/seccomp_filters.go:34-75]().
*   **Restricted Surface:** Only registered ioctls (like `NV_ESC_RM_CONTROL` or `UVM_INITIALIZE`) are allowed, preventing the sandbox from invoking arbitrary driver functions [pkg/sentry/devices/nvproxy/seccomp_filters.go:54-83]().

**Sources:** [pkg/sentry/devices/nvproxy/seccomp_filters.go:1-141](), [pkg/sentry/devices/nvproxy/nvconf/version.go:1-30]()

## Ioctl Proxying Pipeline

The following diagram maps the logical flow of an ioctl call to the specific Go entities and functions that handle the proxying.

**Diagram: Ioctl Execution Flow**
```mermaid
sequenceDiagram
    participant App as "Application Task"
    participant FD as "frontendFD / uvmFD"
    participant NVP as "nvproxy (ABI)"
    participant Handler as "Ioctl Handler"
    participant Host as "Host raw ioctl"

    App->>FD: Ioctl(ctx, cmd, argPtr)
    FD->>NVP: Lookup handler in abi.frontendIoctl/uvmIoctl
    NVP->>Handler: handle(state)
    Note over Handler: CopyIn parameters from App usermem
    Handler->>Handler: Translate pointers/handles
    Handler->>Host: frontendIoctlInvoke / uvmIoctlInvoke
    Host-->>Handler: Return status
    Note over Handler: CopyOut parameters back to App usermem
    Handler-->>FD: Return result
    FD-->>App: Return status
```
**Sources:** [pkg/sentry/devices/nvproxy/frontend.go:212-230](), [pkg/sentry/devices/nvproxy/uvm.go:123-151](), [pkg/sentry/devices/nvproxy/frontend_unsafe.go:28-44]()

### Key Proxying Functions

| Function | Purpose | File |
| :--- | :--- | :--- |
| `frontendIoctlInvoke` | Invokes a frontend ioctl on the host FD with status logging | [pkg/sentry/devices/nvproxy/frontend_unsafe.go:28]() |
| `rmControlInvoke` | Specifically handles `NV_ESC_RM_CONTROL` sub-commands | [pkg/sentry/devices/nvproxy/frontend_unsafe.go:46]() |
| `uvmIoctlInvoke` | Invokes a UVM ioctl on the host UVM FD | [pkg/sentry/devices/nvproxy/uvm_unsafe.go:24]() |
| `uvmInitialize` | Specialized handler for UVM initialization with sharing mode | [pkg/sentry/devices/nvproxy/uvm.go:189]() |

**Sources:** [pkg/sentry/devices/nvproxy/frontend_unsafe.go:28-60](), [pkg/sentry/devices/nvproxy/uvm.go:189-208]()

---

# Page: GPU and TPU Testing

# GPU and TPU Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/gpu/stable-diffusion-xl/Dockerfile.x86_64](images/gpu/stable-diffusion-xl/Dockerfile.x86_64)
- [images/gpu/stable-diffusion-xl/download_checkpoints.py](images/gpu/stable-diffusion-xl/download_checkpoints.py)
- [images/gpu/stable-diffusion-xl/generate_image](images/gpu/stable-diffusion-xl/generate_image)
- [images/gpu/stable-diffusion-xl/generate_image.py](images/gpu/stable-diffusion-xl/generate_image.py)
- [images/tpu/jax/Dockerfile.x86_64](images/tpu/jax/Dockerfile.x86_64)
- [pkg/abi/tpu/tpu.go](pkg/abi/tpu/tpu.go)
- [pkg/test/dockerutil/gpu.go](pkg/test/dockerutil/gpu.go)
- [runsc/cmd/chroot.go](runsc/cmd/chroot.go)
- [runsc/cmd/util/BUILD](runsc/cmd/util/BUILD)
- [runsc/cmd/util/tpu.go](runsc/cmd/util/tpu.go)
- [runsc/specutils/nvidia.go](runsc/specutils/nvidia.go)
- [test/gpu/BUILD](test/gpu/BUILD)
- [test/gpu/cuda_test.go](test/gpu/cuda_test.go)
- [test/gpu/gvisor.png](test/gpu/gvisor.png)
- [test/gpu/imagegen_test.go](test/gpu/imagegen_test.go)
- [test/gpu/nccl_test.go](test/gpu/nccl_test.go)
- [test/gpu/ollama/ollama.go](test/gpu/ollama/ollama.go)
- [test/gpu/pytorch_test.go](test/gpu/pytorch_test.go)
- [test/gpu/smoke_test.go](test/gpu/smoke_test.go)
- [test/gpu/sr_test.go](test/gpu/sr_test.go)
- [test/gpu/stablediffusion/BUILD](test/gpu/stablediffusion/BUILD)
- [test/gpu/stablediffusion/stablediffusion.go](test/gpu/stablediffusion/stablediffusion.go)
- [test/gpu/textgen_test.go](test/gpu/textgen_test.go)
- [test/gpu/vllm/vllm_test.go](test/gpu/vllm/vllm_test.go)
- [test/kubernetes/benchmarks/BUILD](test/kubernetes/benchmarks/BUILD)
- [test/kubernetes/benchmarks/abslbuild.go](test/kubernetes/benchmarks/abslbuild.go)
- [test/kubernetes/benchmarks/ffmpeg.go](test/kubernetes/benchmarks/ffmpeg.go)
- [test/kubernetes/benchmarks/grpc.go](test/kubernetes/benchmarks/grpc.go)
- [test/kubernetes/benchmarks/gsutil.go](test/kubernetes/benchmarks/gsutil.go)
- [test/kubernetes/benchmarks/nginx.go](test/kubernetes/benchmarks/nginx.go)
- [test/kubernetes/benchmarks/ollama.go](test/kubernetes/benchmarks/ollama.go)
- [test/kubernetes/benchmarks/openclaw.go](test/kubernetes/benchmarks/openclaw.go)
- [test/kubernetes/benchmarks/openclaw_test.go](test/kubernetes/benchmarks/openclaw_test.go)
- [test/kubernetes/benchmarks/postgresql.go](test/kubernetes/benchmarks/postgresql.go)
- [test/kubernetes/benchmarks/pytorch.go](test/kubernetes/benchmarks/pytorch.go)
- [test/kubernetes/benchmarks/redis.go](test/kubernetes/benchmarks/redis.go)
- [test/kubernetes/benchmarks/rubydev.go](test/kubernetes/benchmarks/rubydev.go)
- [test/kubernetes/benchmarks/stablediffusion.go](test/kubernetes/benchmarks/stablediffusion.go)
- [test/kubernetes/benchmarks/startup.go](test/kubernetes/benchmarks/startup.go)
- [test/kubernetes/benchmarks/tensorflow.go](test/kubernetes/benchmarks/tensorflow.go)
- [test/kubernetes/benchmarks/utils/BUILD](test/kubernetes/benchmarks/utils/BUILD)
- [test/kubernetes/benchmarks/utils/utils.go](test/kubernetes/benchmarks/utils/utils.go)
- [test/kubernetes/benchmarks/vllm_test.go](test/kubernetes/benchmarks/vllm_test.go)
- [test/kubernetes/benchmarks/wordpress.go](test/kubernetes/benchmarks/wordpress.go)
- [test/kubernetes/testcluster/BUILD](test/kubernetes/testcluster/BUILD)
- [test/kubernetes/testcluster/client.go](test/kubernetes/testcluster/client.go)
- [test/kubernetes/testcluster/objects.go](test/kubernetes/testcluster/objects.go)
- [test/kubernetes/testcluster/objects_test.go](test/kubernetes/testcluster/objects_test.go)
- [test/kubernetes/testcluster/testcluster.go](test/kubernetes/testcluster/testcluster.go)

</details>



gVisor provides extensive testing infrastructure to ensure the security and compatibility of GPU and TPU workloads sandboxed via `nvproxy` and `tpuproxy`. This includes specialized CI pipelines, integration tests for popular AI frameworks (Ollama, PyTorch, vLLM), and a custom ioctl sniffer for driver ABI reverse engineering.

## 1. Test Infrastructure and CI Pipeline

The GPU/TPU testing infrastructure is integrated into the gVisor build and test system. Because GPU tests require specialized hardware, they are often marked as `manual` to prevent execution on standard CI runners that lack accelerators `[test/gpu/BUILD:14-17]()`.

### Test Execution Flow
The following diagram illustrates how the test utilities prepare and execute GPU tests using the `dockerutil` package.

**GPU Test Flow Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["Developer/CI Runner"]
        Workload["CUDA Workload (e.g. vectorAdd)"]
    end

    subgraph "Code Entity Space (pkg/test/dockerutil)"
        DU["dockerutil.Container"]
        GRO["GPURunOpts()"]
        SGO["SniffGPUOpts"]
        RS["run_sniffer binary"]
    end

    subgraph "Sentry Space"
        NV["nvproxy"]
        TPU["tpuproxy"]
    end

    User -- "invokes" --> DU
    DU -- "configures with" --> GRO
    GRO -- "embeds" --> RS
    GRO -- "applies" --> SGO
    DU -- "spawns runsc with" --> NV
    DU -- "or" --> TPU
    Workload -- "runs inside" --> DU
```
Sources: `[pkg/test/dockerutil/gpu.go:58-100]()`, `[pkg/test/dockerutil/gpu.go:162-183]()`, `[test/gpu/smoke_test.go:27-48]()`

## 2. CUDA Compatibility Matrix

gVisor maintains a compatibility matrix to ensure that `nvproxy` correctly handles ioctls across different NVIDIA driver versions and CUDA releases.

*   **CUDA Regression Tests**: The `cuda_test.go` and `cuda_12_8_test.go` files define comprehensive test suites targeting various CUDA samples `[test/gpu/BUILD:91-124]()`.
*   **Feature Requirements**: Compatibility is tracked at a granular level using `cuda.Compatibility` types, such as `RequiresFeatures(cuda.FeatureTensorCores)` or `RequiresP2P` `[test/gpu/cuda_test.go:37-60]()`.
*   **ABI Verification**: The `cos_gpu_compatibility_test.go` uses a proto-defined list of driver versions (`gpu_driver_versions.proto`) to verify that the sentry's `nvproxy` implementation matches expected driver behaviors on Container-Optimized OS (COS) `[test/gpu/BUILD:204-217]()`.

## 3. The ioctl Sniffer Tool

To facilitate the development of `nvproxy`, gVisor utilizes a "sniffer" tool. This tool allows developers to observe the communication between a CUDA application and the NVIDIA driver on a host, which is then used to implement the corresponding proxy logic in the Sentry.

*   **Implementation**: The sniffer binary is embedded into the test package and mounted into the container at `/ioctl_sniffer` `[pkg/test/dockerutil/gpu.go:41-46]()`.
*   **Enforcement**: The sniffer can be configured to fail the test immediately if an incompatible ioctl is detected via the `--enforce_compatibility=INSTANT` flag `[pkg/test/dockerutil/gpu.go:203-205]()`.
*   **Integration**: In `dockerutil`, the `SniffGPUOpts` struct allows a container to be started with sniffing enabled, capturing the ioctl stream for analysis `[pkg/test/dockerutil/gpu.go:195-210]()`.

## 4. AI Framework Integration Tests

gVisor runs high-level integration tests for popular LLM and image generation frameworks to ensure end-to-end functionality.

### Ollama and Text Generation
The `textgen_test.go` validates Ollama integration. It uses a specialized client to send prompts to an Ollama server running inside the sandbox and verifies the response `[test/gpu/textgen_test.go:72-86]()`.
*   **Client Implementation**: `test/gpu/ollama/ollama.go`
*   **GPU Detection**: Ollama tests verify GPU utilization by inspecting server logs for `library=cuda` `[test/gpu/ollama/ollama.go:105-112]()`.

### Stable Diffusion (Image Generation)
The `imagegen_test.go` runs Stable Diffusion XL workloads. It verifies that the GPU can handle heavy compute tasks and memory pinning required for image synthesis `[test/gpu/BUILD:141-152]()`.
*   **Implementation**: `test/gpu/stablediffusion/stablediffusion.go`
*   **Logic**: The test triggers image generation and verifies the output matches expected parameters.

### vLLM, SGLang, and Triton
Tests for `vLLM` (High-throughput LLM serving), `SGLang`, and `Triton` ensure that complex memory management and NCCL (NVIDIA Collective Communications Library) work correctly within the sandbox `[test/gpu/BUILD:56-70]()`, `[test/gpu/BUILD:179-193]()`.

## 5. Kubernetes GPU and TPU Testing

For production-like environments, gVisor includes Kubernetes-based GPU/TPU tests. These tests use the `testcluster` package to deploy pods into a K8s cluster and run performance benchmarks.

**Kubernetes Test Entity Mapping**
```mermaid
graph LR
    subgraph "K8s Test Space"
        KBench["test/kubernetes/benchmarks/startup.go"]
        KTPU["test/kubernetes/testcluster/testcluster.go"]
    end

    subgraph "Code Entity Space"
        TC["testcluster.TestCluster"]
        NP["testcluster.NodePoolType"]
        CRR["testcluster.ContainerResourcesRequest"]
    end

    subgraph "Platform Features"
        NV["nvproxy"]
        TPU["tpuproxy"]
    end

    KBench -- "uses" --> TC
    KTPU -- "defines" --> NP
    KTPU -- "defines" --> CRR
    CRR -- "requests" --> NV
    CRR -- "requests" --> TPU
```
Sources: `[test/kubernetes/testcluster/testcluster.go:68-95]()`, `[test/kubernetes/testcluster/objects.go:189-201]()`, `[runsc/cmd/chroot.go:158-170]()`

### Key Components:
*   **TestCluster**: Orchestrates the lifecycle of the K8s cluster, including managing specific nodepools for GPU (`AcceleratorTypeTeslaT4GPU`) and TPU (`AcceleratorTypeV4PodTPU`) `[test/kubernetes/testcluster/testcluster.go:151-157]()`.
*   **Resource Allocation**: The `SetContainerResources` function in `objects.go` handles the injection of GPU and TPU resource limits into Pod specifications `[test/kubernetes/testcluster/objects.go:201-231]()`.
*   **TPU Proxy Setup**: The `tpuProxyUpdateChroot` function in `runsc` configures the sandbox chroot to include necessary `/dev/vfio` devices for TPU access `[runsc/cmd/chroot.go:158-180]()`.

Sources:
- CI/Docker Integration: `[pkg/test/dockerutil/gpu.go:1-160]()`
- CUDA Compatibility: `[test/gpu/cuda_test.go:27-125]()`
- GPU Smoke Tests: `[test/gpu/smoke_test.go:27-122]()`
- Kubernetes Cluster Management: `[test/kubernetes/testcluster/testcluster.go:15-115]()`, `[test/kubernetes/testcluster/objects.go:189-235]()`
- TPU Support: `[runsc/cmd/chroot.go:158-180]()`

---

# Page: Building and Testing

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.buildkite/hooks/libhook](.buildkite/hooks/libhook)
- [.buildkite/hooks/post-command](.buildkite/hooks/post-command)
- [.buildkite/hooks/pre-command](.buildkite/hooks/pre-command)
- [.buildkite/pipeline.yaml](.buildkite/pipeline.yaml)
- [.buildkite/release.yaml](.buildkite/release.yaml)
- [BUILD](BUILD)
- [MODULE.bazel](MODULE.bazel)
- [Makefile](Makefile)
- [g3doc/architecture_guide/BUILD](g3doc/architecture_guide/BUILD)
- [g3doc/architecture_guide/intro_to_gvisor.md](g3doc/architecture_guide/intro_to_gvisor.md)
- [g3doc/architecture_guide/isolation_with_gvisor.svg](g3doc/architecture_guide/isolation_with_gvisor.svg)
- [g3doc/architecture_guide/isolation_with_linux_security_primitives.svg](g3doc/architecture_guide/isolation_with_linux_security_primitives.svg)
- [g3doc/architecture_guide/isolation_with_virtualization.svg](g3doc/architecture_guide/isolation_with_virtualization.svg)
- [g3doc/architecture_guide/packetflow.svg](g3doc/architecture_guide/packetflow.svg)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [images/README.md](images/README.md)
- [images/default/Dockerfile](images/default/Dockerfile)
- [images/gpu/triton/Dockerfile.x86_64](images/gpu/triton/Dockerfile.x86_64)
- [images/gpu/triton/tensorrt/Dockerfile.llama-2-7b-chat-hf](images/gpu/triton/tensorrt/Dockerfile.llama-2-7b-chat-hf)
- [images/gpu/triton/tensorrt/README.md](images/gpu/triton/tensorrt/README.md)
- [images/tpu/vllm/Dockerfile.x86_64](images/tpu/vllm/Dockerfile.x86_64)
- [nogo.yaml](nogo.yaml)
- [pkg/ring0/BUILD](pkg/ring0/BUILD)
- [pkg/sentry/loader/vdsodata/BUILD](pkg/sentry/loader/vdsodata/BUILD)
- [pkg/sentry/loader/vdsodata/vdsodata_amd64.go](pkg/sentry/loader/vdsodata/vdsodata_amd64.go)
- [pkg/sentry/loader/vdsodata/vdsodata_arm64.go](pkg/sentry/loader/vdsodata/vdsodata_arm64.go)
- [test/gpu/triton_test.go](test/gpu/triton_test.go)
- [test/tpu/BUILD](test/tpu/BUILD)
- [test/tpu/vllm_test.go](test/tpu/vllm_test.go)
- [tools/BUILD](tools/BUILD)
- [tools/bazel.mk](tools/bazel.mk)
- [tools/bazeldefs/BUILD](tools/bazeldefs/BUILD)
- [tools/bazeldefs/cc.bzl](tools/bazeldefs/cc.bzl)
- [tools/bazeldefs/defs.bzl](tools/bazeldefs/defs.bzl)
- [tools/bazeldefs/go.bzl](tools/bazeldefs/go.bzl)
- [tools/build_cover.sh](tools/build_cover.sh)
- [tools/builkite-check-paths.sh](tools/builkite-check-paths.sh)
- [tools/checkescape/BUILD](tools/checkescape/BUILD)
- [tools/checkescape/checkescape.go](tools/checkescape/checkescape.go)
- [tools/checkescape/test1/test1.go](tools/checkescape/test1/test1.go)
- [tools/checkescape/test2/test2.go](tools/checkescape/test2/test2.go)
- [tools/com_github_cloudflare_circl.patch](tools/com_github_cloudflare_circl.patch)
- [tools/defs.bzl](tools/defs.bzl)
- [tools/deps.bzl](tools/deps.bzl)
- [tools/github/BUILD](tools/github/BUILD)
- [tools/github/main.go](tools/github/main.go)
- [tools/github/reviver/BUILD](tools/github/reviver/BUILD)
- [tools/github/reviver/reviver.go](tools/github/reviver/reviver.go)
- [tools/go-allow-internal.patch](tools/go-allow-internal.patch)
- [tools/go_branch.sh](tools/go_branch.sh)
- [tools/go_marshal/BUILD](tools/go_marshal/BUILD)
- [tools/gpu/all_drivers_test.sh](tools/gpu/all_drivers_test.sh)
- [tools/images.mk](tools/images.mk)
- [tools/install_containerd.sh](tools/install_containerd.sh)
- [tools/nogo/BUILD](tools/nogo/BUILD)
- [tools/nogo/check/BUILD](tools/nogo/check/BUILD)
- [tools/nogo/check/analyzers.go](tools/nogo/check/analyzers.go)
- [tools/nogo/check/build.go](tools/nogo/check/build.go)
- [tools/nogo/check/check.go](tools/nogo/check/check.go)
- [tools/nogo/check/findings.go](tools/nogo/check/findings.go)
- [tools/nogo/cli/BUILD](tools/nogo/cli/BUILD)
- [tools/nogo/cli/cli.go](tools/nogo/cli/cli.go)
- [tools/nogo/defs.bzl](tools/nogo/defs.bzl)
- [tools/nogo/flags/flags.go](tools/nogo/flags/flags.go)
- [vdso/BUILD](vdso/BUILD)

</details>



This page provides a high-level overview of how to build gVisor from source and run its test suites. It covers the build system architecture, orchestration via Makefile, and the CI/CD pipeline.

For detailed information on the build system, static analysis, and code generation, see [Build System and CI/CD](#9.1).
For information about the specific testing framework used to validate system call implementation, see [Syscall Testing Framework](#9.2).

## Build System Architecture

gVisor uses Bazel as its primary build system with a Makefile wrapper for convenience. The build can be run locally or within a Docker container for a consistent, hermetic environment.

**Build System Components**

```mermaid
graph TD
    Developer["Developer"] -->|"make target"| Makefile["Makefile"]
    Makefile -->|"includes"| BazelMk["tools/bazel.mk"]
    Makefile -->|"includes"| ImagesMk["tools/images.mk"]
    
    BazelMk -->|"DOCKER_BUILD=true"| DockerCheck{{"Docker Build?"}}
    DockerCheck -->|"Yes"| BuilderImage["gvisor-builder-HASH-ARCH"]
    DockerCheck -->|"No"| LocalBazel["Local Bazel"]
    
    BuilderImage -->|"bazel-server"| BazelServer["Bazel Server<br>in Docker Container"]
    BazelServer -->|"wrapper()"| BazelCmd["bazel build/test"]
    LocalBazel -->|"direct call"| BazelCmd
    
    BazelCmd -->|"builds"| Targets["Build Targets"]
    
    Targets --> RunscBinary["//runsc:runsc"]
    Targets --> TestBinaries["//test/..."]
    
    BazelCmd -->|"caches to"| BazelCache["BAZEL_CACHE<br>~/.cache/bazel"]
```

The system has three layers:

1.  **Makefile Layer**: High-level targets defined in [Makefile:17-186]() that orchestrate builds and provide convenient shortcuts.
2.  **Docker Wrapper Layer**: Implemented in [tools/bazel.mk:19-170]() that manages the builder container (`gvisor-builder-HASH-ARCH`) and executes Bazel inside it.
3.  **Bazel Layer**: The actual build system that compiles code, runs tests, and manages dependencies.

Key build variables in `tools/bazel.mk`:
*   `DOCKER_BUILD`: Controls whether to wrap Bazel in a Docker container [tools/bazel.mk:44]().
*   `BAZEL_CACHE`: Directory for persistent build artifacts [tools/bazel.mk:75]().
*   `BUILDER_NAME`: The name of the Docker container used for building [tools/bazel.mk:69]().

Sources: [Makefile:1-186](), [tools/bazel.mk:1-170]()

## Building gVisor

### Prerequisites

To build gVisor, you need:
*   Go 1.26.3 (version specified in `go.mod` [go.mod:3]()).
*   Bazel (version specified in `images/default/bazelversion` [buildkite/hooks/pre-command:11]()).
*   GNU Make.
*   Docker (recommended).

### Basic Build Commands

Common build commands via the Makefile wrapper:

```bash
# Build the runsc binary
make build TARGETS="//runsc"

# Build with race detection enabled
make RACE_FLAGS="--config=race" build TARGETS="//runsc"

# Run a target with arguments
make run TARGETS="//runsc" ARGS="-version"
```

The Makefile includes various shortcuts for common operations:

| Command | Description | Source |
| :--- | :--- | :--- |
| `make build` | Builds specified `$(TARGETS)` | [Makefile:60-62]() |
| `make test` | Tests specified `$(TARGETS)` | [Makefile:64-66]() |
| `make copy` | Copies targets to `$(DESTINATION)` | [Makefile:68-70]() |
| `make run` | Runs target with `$(ARGS)` | [Makefile:72-74]() |
| `make sudo` | Runs target with `sudo -E` | [Makefile:80-82]() |

Sources: [Makefile:30-82]()

### Building Inside a Docker Container

By default, builds run inside a Docker container to ensure a consistent environment. This is controlled by `DOCKER_BUILD := true` in [tools/bazel.mk:44]().

**Container Build Flow**

```mermaid
graph TD
    MakeTarget["make build"] -->|"uses"| DOCKER_RUN_OPTIONS["DOCKER_RUN_OPTIONS"]
    DOCKER_RUN_OPTIONS -->|"mounts"| Volumes["Volumes"]
    
    Volumes --> CurDir["REPO_DIR:REPO_DIR"]
    Volumes --> BazelCache["BAZEL_CACHE:~/.cache/bazel"]
    Volumes --> DockerSocket["DOCKER_SOCKET"]
    
    DOCKER_RUN_OPTIONS -->|"config"| UID["UID/GID Mapping"]
    UID -->|"exec"| ExecBazel["bazel build //runsc"]
```

Key Docker options configured in [tools/bazel.mk:130-170]():
*   `--user $(UID):$(GID)`: Ensures files created in the container are owned by the host user [tools/bazel.mk:132]().
*   `-v "$(BAZEL_CACHE)"`: Persists Bazel's internal cache across runs [tools/bazel.mk:140]().
*   `--runtime=$(UNSANDBOXED_RUNTIME)`: Uses a standard runtime (default: `runc`) for the builder container itself [tools/bazel.mk:137]().

Sources: [tools/bazel.mk:41-170]()

## Testing gVisor

gVisor utilizes a multi-tiered testing strategy, ranging from unit tests to complex integration tests.

### Types of Tests

```mermaid
graph TD
    Tests["gVisor Tests"]
    Tests --> Unit["Unit Tests<br>pkg/..."]
    Tests --> Syscall["Syscall Tests<br>test/syscalls/..."]
    Tests --> Integration["Integration Tests<br>test/e2e/..."]
    Tests --> GPU["GPU Tests<br>test/gpu/..."]
    
    Unit -->|"cmd"| UnitCmd["make test TARGETS=//pkg/buffer:buffer_test"]
    Syscall -->|"macro"| SyscallMacro["syscall_test rule"]
    GPU -->|"cmd"| GPUCmd["make gpu-smoke-tests"]
```

The codebase uses custom Bazel macros and rules to wrap standard Go and C++ tests, often adding gVisor-specific requirements like `nogo` analysis [tools/defs.bzl:74-111]().

### Test Infrastructure Components

| Component | Purpose | Location |
| :--- | :--- | :--- |
| `nogo` | Static analysis tool integrated into the build [nogo.yaml:1-88](). | [tools/nogo/defs.bzl:1-144]() |
| `syscall_test` | Bazel macro to generate test variants for different platforms. | [tools/defs.bzl:1-200]() |
| `images.mk` | Orchestrates building and loading Docker images for tests. | [tools/images.mk:1-160]() |

Sources: [tools/nogo/defs.bzl:1-144](), [tools/defs.bzl:1-200](), [tools/images.mk:1-160]()

## Continuous Integration

gVisor uses Buildkite for CI/CD, defined in [.buildkite/pipeline.yaml:1-220]().

**CI Pipeline Stages:**
1.  **Smoke Tests**: Quick validation on AMD64 and ARM64 [.buildkite/pipeline.yaml:72-83]().
2.  **Build**: Verifies that all packages and the `runsc` binary compile [.buildkite/pipeline.yaml:98-122]().
3.  **Netstack Cross-Platform**: Ensures netstack builds on Darwin, Windows, FreeBSD, and OpenBSD [.buildkite/pipeline.yaml:135-175]().
4.  **GPU Workflow**: Specialized queue for NVIDIA driver and CUDA compatibility tests [.buildkite/pipeline.yaml:177-214]().

The CI environment is prepared using a `pre-command` hook that installs dependencies and configures the `buildkite_runtime` for integration testing [.buildkite/hooks/pre-command:90-122]().

Sources: [.buildkite/pipeline.yaml:1-220](), [.buildkite/hooks/pre-command:1-180](), [.buildkite/release.yaml:1-98]()

For details on specific build tools and CI analysis, see [Build System and CI/CD](#9.1).
For details on syscall validation, see [Syscall Testing Framework](#9.2).

---

# Page: Build System and CI/CD

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.buildkite/hooks/libhook](.buildkite/hooks/libhook)
- [.buildkite/hooks/post-command](.buildkite/hooks/post-command)
- [.buildkite/hooks/pre-command](.buildkite/hooks/pre-command)
- [.buildkite/pipeline.yaml](.buildkite/pipeline.yaml)
- [.buildkite/release.yaml](.buildkite/release.yaml)
- [BUILD](BUILD)
- [MODULE.bazel](MODULE.bazel)
- [Makefile](Makefile)
- [g3doc/architecture_guide/BUILD](g3doc/architecture_guide/BUILD)
- [g3doc/architecture_guide/intro_to_gvisor.md](g3doc/architecture_guide/intro_to_gvisor.md)
- [g3doc/architecture_guide/isolation_with_gvisor.svg](g3doc/architecture_guide/isolation_with_gvisor.svg)
- [g3doc/architecture_guide/isolation_with_linux_security_primitives.svg](g3doc/architecture_guide/isolation_with_linux_security_primitives.svg)
- [g3doc/architecture_guide/isolation_with_virtualization.svg](g3doc/architecture_guide/isolation_with_virtualization.svg)
- [g3doc/architecture_guide/packetflow.svg](g3doc/architecture_guide/packetflow.svg)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [images/README.md](images/README.md)
- [images/default/Dockerfile](images/default/Dockerfile)
- [images/gpu/triton/Dockerfile.x86_64](images/gpu/triton/Dockerfile.x86_64)
- [images/gpu/triton/tensorrt/Dockerfile.llama-2-7b-chat-hf](images/gpu/triton/tensorrt/Dockerfile.llama-2-7b-chat-hf)
- [images/gpu/triton/tensorrt/README.md](images/gpu/triton/tensorrt/README.md)
- [images/tpu/vllm/Dockerfile.x86_64](images/tpu/vllm/Dockerfile.x86_64)
- [nogo.yaml](nogo.yaml)
- [pkg/marshal/marshal.go](pkg/marshal/marshal.go)
- [pkg/marshal/primitive/primitive.go](pkg/marshal/primitive/primitive.go)
- [pkg/ring0/BUILD](pkg/ring0/BUILD)
- [pkg/sentry/loader/vdsodata/BUILD](pkg/sentry/loader/vdsodata/BUILD)
- [pkg/sentry/loader/vdsodata/vdsodata_amd64.go](pkg/sentry/loader/vdsodata/vdsodata_amd64.go)
- [pkg/sentry/loader/vdsodata/vdsodata_arm64.go](pkg/sentry/loader/vdsodata/vdsodata_arm64.go)
- [test/gpu/triton_test.go](test/gpu/triton_test.go)
- [test/tpu/BUILD](test/tpu/BUILD)
- [test/tpu/vllm_test.go](test/tpu/vllm_test.go)
- [tools/BUILD](tools/BUILD)
- [tools/bazel.mk](tools/bazel.mk)
- [tools/bazeldefs/BUILD](tools/bazeldefs/BUILD)
- [tools/bazeldefs/cc.bzl](tools/bazeldefs/cc.bzl)
- [tools/bazeldefs/defs.bzl](tools/bazeldefs/defs.bzl)
- [tools/bazeldefs/go.bzl](tools/bazeldefs/go.bzl)
- [tools/build_cover.sh](tools/build_cover.sh)
- [tools/builkite-check-paths.sh](tools/builkite-check-paths.sh)
- [tools/checkescape/BUILD](tools/checkescape/BUILD)
- [tools/checkescape/checkescape.go](tools/checkescape/checkescape.go)
- [tools/checkescape/test1/test1.go](tools/checkescape/test1/test1.go)
- [tools/checkescape/test2/test2.go](tools/checkescape/test2/test2.go)
- [tools/checklocks/BUILD](tools/checklocks/BUILD)
- [tools/checklocks/README.md](tools/checklocks/README.md)
- [tools/checklocks/analysis.go](tools/checklocks/analysis.go)
- [tools/checklocks/annotations.go](tools/checklocks/annotations.go)
- [tools/checklocks/checklocks.go](tools/checklocks/checklocks.go)
- [tools/checklocks/facts.go](tools/checklocks/facts.go)
- [tools/checklocks/state.go](tools/checklocks/state.go)
- [tools/checklocks/test/BUILD](tools/checklocks/test/BUILD)
- [tools/checklocks/test/aliases.go](tools/checklocks/test/aliases.go)
- [tools/checklocks/test/atomics.go](tools/checklocks/test/atomics.go)
- [tools/checklocks/test/basics.go](tools/checklocks/test/basics.go)
- [tools/checklocks/test/branches.go](tools/checklocks/test/branches.go)
- [tools/checklocks/test/crosspkg/BUILD](tools/checklocks/test/crosspkg/BUILD)
- [tools/checklocks/test/crosspkg/crosspkg.go](tools/checklocks/test/crosspkg/crosspkg.go)
- [tools/checklocks/test/generics.go](tools/checklocks/test/generics.go)
- [tools/checklocks/test/globals.go](tools/checklocks/test/globals.go)
- [tools/checklocks/test/methods.go](tools/checklocks/test/methods.go)
- [tools/checklocks/test/rwmutex.go](tools/checklocks/test/rwmutex.go)
- [tools/checklocks/test/test.go](tools/checklocks/test/test.go)
- [tools/com_github_cloudflare_circl.patch](tools/com_github_cloudflare_circl.patch)
- [tools/defs.bzl](tools/defs.bzl)
- [tools/deps.bzl](tools/deps.bzl)
- [tools/github/BUILD](tools/github/BUILD)
- [tools/github/main.go](tools/github/main.go)
- [tools/github/reviver/BUILD](tools/github/reviver/BUILD)
- [tools/github/reviver/reviver.go](tools/github/reviver/reviver.go)
- [tools/go-allow-internal.patch](tools/go-allow-internal.patch)
- [tools/go_branch.sh](tools/go_branch.sh)
- [tools/go_generics/globals/globals_visitor.go](tools/go_generics/globals/globals_visitor.go)
- [tools/go_marshal/BUILD](tools/go_marshal/BUILD)
- [tools/go_marshal/README.md](tools/go_marshal/README.md)
- [tools/go_marshal/gomarshal/BUILD](tools/go_marshal/gomarshal/BUILD)
- [tools/go_marshal/gomarshal/generator.go](tools/go_marshal/gomarshal/generator.go)
- [tools/go_marshal/gomarshal/generator_interfaces.go](tools/go_marshal/gomarshal/generator_interfaces.go)
- [tools/go_marshal/gomarshal/generator_interfaces_array_newtype.go](tools/go_marshal/gomarshal/generator_interfaces_array_newtype.go)
- [tools/go_marshal/gomarshal/generator_interfaces_dynamic.go](tools/go_marshal/gomarshal/generator_interfaces_dynamic.go)
- [tools/go_marshal/gomarshal/generator_interfaces_primitive_newtype.go](tools/go_marshal/gomarshal/generator_interfaces_primitive_newtype.go)
- [tools/go_marshal/gomarshal/generator_interfaces_struct.go](tools/go_marshal/gomarshal/generator_interfaces_struct.go)
- [tools/go_marshal/gomarshal/generator_tests.go](tools/go_marshal/gomarshal/generator_tests.go)
- [tools/go_marshal/gomarshal/util.go](tools/go_marshal/gomarshal/util.go)
- [tools/go_marshal/test/BUILD](tools/go_marshal/test/BUILD)
- [tools/go_marshal/test/benchmark_test.go](tools/go_marshal/test/benchmark_test.go)
- [tools/go_marshal/test/dynamic.go](tools/go_marshal/test/dynamic.go)
- [tools/go_marshal/test/escape/escape.go](tools/go_marshal/test/escape/escape.go)
- [tools/go_marshal/test/external/external.go](tools/go_marshal/test/external/external.go)
- [tools/go_marshal/test/marshal_test.go](tools/go_marshal/test/marshal_test.go)
- [tools/go_marshal/test/test.go](tools/go_marshal/test/test.go)
- [tools/gpu/all_drivers_test.sh](tools/gpu/all_drivers_test.sh)
- [tools/images.mk](tools/images.mk)
- [tools/install_containerd.sh](tools/install_containerd.sh)
- [tools/nogo/BUILD](tools/nogo/BUILD)
- [tools/nogo/check/BUILD](tools/nogo/check/BUILD)
- [tools/nogo/check/analyzers.go](tools/nogo/check/analyzers.go)
- [tools/nogo/check/build.go](tools/nogo/check/build.go)
- [tools/nogo/check/check.go](tools/nogo/check/check.go)
- [tools/nogo/check/findings.go](tools/nogo/check/findings.go)
- [tools/nogo/cli/BUILD](tools/nogo/cli/BUILD)
- [tools/nogo/cli/cli.go](tools/nogo/cli/cli.go)
- [tools/nogo/defs.bzl](tools/nogo/defs.bzl)
- [tools/nogo/flags/flags.go](tools/nogo/flags/flags.go)
- [vdso/BUILD](vdso/BUILD)

</details>



This document describes gVisor's build system and continuous integration/continuous deployment (CI/CD) infrastructure. The build system uses Bazel wrapped in Docker containers for hermetic builds, orchestrated via Makefiles. The CI/CD pipeline runs on Buildkite and executes an extensive test matrix across multiple platforms, configurations, and architectures.

For information about the syscall testing framework specifically, see [9.2 Syscall Testing Framework]().

## Build System Architecture

gVisor's build system is designed to provide reproducible, hermetic builds while remaining accessible to developers. The architecture consists of three main layers:

**Build System Component Mapping**
```mermaid
graph TB
    subgraph "User Interface Layer"
        Make["Makefile"]
        CLI["Developer CLI"]
    end
    
    subgraph "Containerization Layer"
        BazelMk["tools/bazel.mk"]
        BuilderImage["gvisor-builder-HASH-ARCH"]
        BazelServer["Bazel Server Container"]
    end
    
    subgraph "Build Engine Layer"
        Bazel["Bazel"]
        BazelRC[".bazelrc"]
        Workspace["MODULE.bazel"]
    end
    
    subgraph "Output Artifacts"
        Runsc["runsc binary"]
        Tests["Test binaries"]
        Packages["pkg_deb / pkg_tar"]
        Images["tools/images.mk"]
    end
    
    CLI --> Make
    Make --> BazelMk
    BazelMk --> BuilderImage
    BuilderImage --> BazelServer
    BazelServer --> Bazel
    Bazel --> BazelRC
    Bazel --> Workspace
    
    Bazel --> Runsc
    Bazel --> Tests
    Bazel --> Packages
    Bazel --> Images
```
**Sources**: [Makefile:1-772](), [tools/bazel.mk:1-332](), [tools/defs.bzl:1-171]()

### Makefile Orchestration

The top-level `Makefile` provides user-friendly targets that wrap Bazel commands. Key targets include:

| Target | Purpose | Example |
|--------|---------|---------|
| `runsc` | Build the runtime binary [Makefile:17]() | `make runsc` |
| `test` | Run unit and syscall tests [Makefile:64-66]() | `make test TARGETS=pkg/buffer:buffer_test` |
| `build` | Build specific targets [Makefile:60-62]() | `make build TARGETS=//runsc` |
| `copy` | Copy targets to a destination [Makefile:68-70]() | `make copy TARGETS=runsc DESTINATION=/tmp` |
| `gpu-all-tests` | GPU workload tests [Makefile:324]() | `make gpu-all-tests` |
| `dev` | Install development runtimes [Makefile:181-189]() | `make dev` |

The Makefile defines runtime installation helpers that configure Docker with multiple gVisor runtime variants. The `configure_noreload` macro handles the installation of `runsc` into the Docker daemon configuration [Makefile:146-149]().

**Sources**: [Makefile:17-95](), [Makefile:146-189](), [Makefile:206-258]()

### Docker-based Hermetic Builds

To ensure reproducibility, Bazel runs inside a Docker container. The wrapper logic in `tools/bazel.mk` manages the build container lifecycle.

**Build Execution Flow**
```mermaid
graph LR
    subgraph "Host Invocation"
        MakeTarget["make build TARGETS=//runsc"]
    end
    
    subgraph "tools/bazel.mk Logic"
        CheckContainer["BUILDER_NAME Check"]
        StartContainer["docker run DOCKER_RUN_OPTIONS"]
        ExecBazel["docker exec BAZEL build"]
    end
    
    subgraph "gvisor-bazel Container"
        BazelBuild["bazel build"]
        BazelCache["BAZEL_CACHE Mount"]
        Artifacts["bazel-bin/"]
    end
    
    MakeTarget --> CheckContainer
    CheckContainer -->|Not Running| StartContainer
    CheckContainer -->|Running| ExecBazel
    StartContainer --> ExecBazel
    ExecBazel --> BazelBuild
    BazelBuild --> BazelCache
    BazelBuild --> Artifacts
```
**Sources**: [tools/bazel.mk:69-72](), [tools/bazel.mk:127-149](), [tools/bazel.mk:225-292]()

Container configuration includes volume mounts for source code, Bazel cache, and credentials. It also maps the `UID`/`GID` of the host user to the container user to avoid permission issues [tools/bazel.mk:127-135]().

### Bazel Configuration

Bazel configuration in `.bazelrc` and `tools/bazel.mk` controls build behavior:
- **Architecture targets**: Managed via `ARCH` variable [tools/bazel.mk:69]().
- **Race detection**: `RACE_FLAGS` set to `--config=race` [tools/bazel.mk:54]().
- **Network plugins**: `PLUGIN_STACK_FLAGS` set to `--config=plugin-tldk` [tools/bazel.mk:55]().

**Sources**: [tools/bazel.mk:50-56](), [tools/bazel.mk:113-124]()

## Static Analysis and Code Generation

gVisor employs custom static analysis and code generation tools integrated into the Bazel build flow via `tools/defs.bzl`.

### Nogo Static Analysis
Nogo is a static analysis tool for Go that runs during compilation. It is configured via `nogo.yaml` [nogo.yaml:1-15]() and integrated into the `go_library` and `go_binary` macros [tools/defs.bzl:92-110]().

Key custom analyzers include:
- **checklocks**: Validates that mutexes are held when accessing protected fields. It is enabled for internal packages [nogo.yaml:123-126](). Implementation is found in `tools/checklocks/checklocks.go`.
- **checkescape**: Analyzes pointer escape behavior to optimize performance and safety. Integrated via `nogo` in `tools/defs.bzl:133-134]().
- **Standard Library Analysis**: `nogo_stdlib` performs analysis on the Go standard library to provide facts for downstream package analysis [tools/nogo/defs.bzl:68-101]().

### Code Generators
- **go_marshal**: Generates binary Marshalling/Unmarshalling methods for structs. It is enabled via the `marshal` attribute in `go_library` [tools/defs.bzl:141-171](). Implementation is in `tools/go_marshal/gomarshal/generator.go`.
- **go_stateify**: Generates state saving and restoration logic for checkpoint/restore functionality, enabled via the `stateify` attribute [tools/defs.bzl:140-165](). Implementation is in `tools/go_stateify/`.

**Sources**: [tools/defs.bzl:74-171](), [nogo.yaml:1-150](), [tools/nogo/defs.bzl:1-124](), [tools/checklocks/checklocks.go:1-50]()

## CI/CD Pipeline Architecture

The CI/CD pipeline runs on Buildkite and is defined in `.buildkite/pipeline.yaml`. 

**Pipeline Stages**
```mermaid
graph TB
    subgraph "Pipeline Triggers"
        PreSubmit["Presubmit (branch != master)"]
        Continuous["Continuous (branch == master)"]
        Release["Release (tags)"]
    end
    
    subgraph "Smoke Tests"
        SmokeAMD64["make smoke-tests (AMD64)"]
        SmokeARM64["make smoke-tests (ARM64)"]
        SmokeRace["make smoke-race-tests"]
    end
    
    subgraph "Build Validation"
        BuildRunsc["Build runsc + pkg"]
        BuildAll["Build everything (//...)"]
    end
    
    subgraph "Integration Tests"
        NetstackTests["Netstack on Mac/Win/BSD"]
        GPUQueue["GPU Tests (queue: gpu)"]
        L4GPU["L4 GPU Tests"]
    end
    
    PreSubmit --> SmokeAMD64
    PreSubmit --> SmokeARM64
    PreSubmit --> SmokeRace
    Continuous --> BuildAll
    PreSubmit --> BuildRunsc
    
    SmokeAMD64 --> NetstackTests
    SmokeAMD64 --> GPUQueue
    Continuous --> L4GPU
```
**Sources**: [.buildkite/pipeline.yaml:1-122](), [.buildkite/pipeline.yaml:135-214]()

### Buildkite Hooks

**Pre-command hook** (`.buildkite/hooks/pre-command`):
- Sets up Bazel remote cache using Google Cloud Storage, with a TTL-aware per-day cache bucket [buildkite/hooks/pre-command:12]().
- Installs necessary system packages like `make`, `gcc`, and `linux-libc-dev` [buildkite/hooks/pre-command:47-49]().
- Installs the gVisor runtime (`runsc`) into the host Docker daemon for integration testing using `make sudo TARGETS=//runsc:runsc ARGS="install ..."` [buildkite/hooks/pre-command:105-107]().
- Implements path-based skipping to avoid running GPU tests if irrelevant files (defined in `gpu_paths`) were changed [buildkite/hooks/pre-command:165-179]().

**Sources**: [.buildkite/hooks/pre-command:1-180]()

### Test Matrix Configuration

Tests run across multiple dimensions. Sharding is controlled via `BUILDKITE_PARALLEL_JOB` environment variables [buildkite/hooks/pre-command:61-63]().

| Dimension | Variants | Agent Selector |
|-----------|----------|----------------|
| Architecture | `amd64`, `arm64` | `arch: "amd64"` / `arch: "arm64"` |
| Cgroup version | `v2` (modern) | `cgroup: "v2"` |
| KVM Support | `true` | `kvm: "true"` |
| GPU Support | `gpu`, `l4-gpu` | `queue: gpu` |

**Sources**: [.buildkite/pipeline.yaml:22-46](), [.buildkite/hooks/pre-command:60-63]()

## GPU Testing Infrastructure

GPU testing requires specialized infrastructure to install drivers and run CUDA workloads.

The pipeline uses the `//tools/gpu:main` tool to install drivers on Buildkite agents before running tests [buildkite/pipeline.yaml:181](). Specific targets like `gpu-smoke-tests` [buildkite/pipeline.yaml:182]() and `gpu-all-tests` [buildkite/pipeline.yaml:198]() validate the `nvproxy` implementation.

**Sources**: [.buildkite/pipeline.yaml:177-214](), [.buildkite/release.yaml:63-98]()

## Release Process

The release pipeline (`.buildkite/release.yaml`) performs the following:
1. **Binary builds**: Builds optimized artifacts for `x86_64` and `aarch64` using `compilation_mode=opt` [buildkite/release.yaml:50-51]().
2. **Artifact upload**: Copies binaries and packages to Google Cloud Storage (`gs://gvisor/releases/`) [buildkite/release.yaml:53]().
3. **Image Push**: Pushes container images to `gcr.io/gvisor-presubmit` and other registries [buildkite/release.yaml:27-36]().
4. **Website Deploy**: Deploys the documentation website using `website-deploy` target [buildkite/release.yaml:59]().
5. **Go Branch**: A separate script `tools/go_branch.sh` is used to maintain a synthetic branch compatible with standard Go tools [buildkite/pipeline.yaml:130]().

**Sources**: [.buildkite/release.yaml:1-110](), [Makefile:136-142](), [tools/go_branch.sh:1-20]()

---

# Page: Syscall Testing Framework

# Syscall Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/basic/integrationtest/Dockerfile](images/basic/integrationtest/Dockerfile)
- [images/basic/integrationtest/tcp_loopback.c](images/basic/integrationtest/tcp_loopback.c)
- [images/basic/integrationtest/tcp_server.c](images/basic/integrationtest/tcp_server.c)
- [images/basic/integrationtest/tcp_stress_server.c](images/basic/integrationtest/tcp_stress_server.c)
- [images/systemd-integ/Dockerfile](images/systemd-integ/Dockerfile)
- [pkg/abi/linux/BUILD](pkg/abi/linux/BUILD)
- [pkg/sentry/fsimpl/testutil/BUILD](pkg/sentry/fsimpl/testutil/BUILD)
- [pkg/sentry/fsimpl/testutil/kernel.go](pkg/sentry/fsimpl/testutil/kernel.go)
- [pkg/sentry/kernel/BUILD](pkg/sentry/kernel/BUILD)
- [pkg/sentry/kernel/kernel.go](pkg/sentry/kernel/kernel.go)
- [pkg/sentry/kernel/task.go](pkg/sentry/kernel/task.go)
- [pkg/sentry/kernel/task_clone.go](pkg/sentry/kernel/task_clone.go)
- [pkg/sentry/kernel/task_exec.go](pkg/sentry/kernel/task_exec.go)
- [pkg/sentry/kernel/task_exit.go](pkg/sentry/kernel/task_exit.go)
- [pkg/sentry/kernel/task_start.go](pkg/sentry/kernel/task_start.go)
- [pkg/sentry/kernel/thread_group.go](pkg/sentry/kernel/thread_group.go)
- [pkg/sentry/kernel/threads.go](pkg/sentry/kernel/threads.go)
- [pkg/sentry/syscalls/linux/BUILD](pkg/sentry/syscalls/linux/BUILD)
- [pkg/sentry/syscalls/linux/linux64.go](pkg/sentry/syscalls/linux/linux64.go)
- [pkg/sentry/vfs/debug_testonly.go](pkg/sentry/vfs/debug_testonly.go)
- [pkg/tcpip/link/fdbased/mmap_nonlinux.go](pkg/tcpip/link/fdbased/mmap_nonlinux.go)
- [pkg/test/criutil/BUILD](pkg/test/criutil/BUILD)
- [pkg/test/dockerutil/BUILD](pkg/test/dockerutil/BUILD)
- [pkg/test/dockerutil/container.go](pkg/test/dockerutil/container.go)
- [pkg/test/dockerutil/dockerutil.go](pkg/test/dockerutil/dockerutil.go)
- [pkg/test/dockerutil/exec.go](pkg/test/dockerutil/exec.go)
- [pkg/test/dockerutil/network.go](pkg/test/dockerutil/network.go)
- [pkg/test/dockerutil/profile.go](pkg/test/dockerutil/profile.go)
- [pkg/test/dockerutil/profile_test.go](pkg/test/dockerutil/profile_test.go)
- [pkg/test/testutil/testutil.go](pkg/test/testutil/testutil.go)
- [test/benchmarks/README.md](test/benchmarks/README.md)
- [test/benchmarks/base/BUILD](test/benchmarks/base/BUILD)
- [test/benchmarks/base/base.go](test/benchmarks/base/base.go)
- [test/benchmarks/base/size_test.go](test/benchmarks/base/size_test.go)
- [test/benchmarks/base/startup_test.go](test/benchmarks/base/startup_test.go)
- [test/benchmarks/base/sysbench_test.go](test/benchmarks/base/sysbench_test.go)
- [test/benchmarks/base/usage_test.go](test/benchmarks/base/usage_test.go)
- [test/benchmarks/database/BUILD](test/benchmarks/database/BUILD)
- [test/benchmarks/database/database.go](test/benchmarks/database/database.go)
- [test/benchmarks/database/redis_test.go](test/benchmarks/database/redis_test.go)
- [test/benchmarks/defs.bzl](test/benchmarks/defs.bzl)
- [test/benchmarks/fs/BUILD](test/benchmarks/fs/BUILD)
- [test/benchmarks/fs/bazel_test.go](test/benchmarks/fs/bazel_test.go)
- [test/benchmarks/fs/fio_test.go](test/benchmarks/fs/fio_test.go)
- [test/benchmarks/fs/fsbench/BUILD](test/benchmarks/fs/fsbench/BUILD)
- [test/benchmarks/fs/fsbench/fsbench.go](test/benchmarks/fs/fsbench/fsbench.go)
- [test/benchmarks/fs/rubydev_test.go](test/benchmarks/fs/rubydev_test.go)
- [test/benchmarks/harness/BUILD](test/benchmarks/harness/BUILD)
- [test/benchmarks/harness/harness.go](test/benchmarks/harness/harness.go)
- [test/benchmarks/harness/machine.go](test/benchmarks/harness/machine.go)
- [test/benchmarks/harness/util.go](test/benchmarks/harness/util.go)
- [test/benchmarks/media/BUILD](test/benchmarks/media/BUILD)
- [test/benchmarks/media/ffmpeg_test.go](test/benchmarks/media/ffmpeg_test.go)
- [test/benchmarks/media/media.go](test/benchmarks/media/media.go)
- [test/benchmarks/ml/BUILD](test/benchmarks/ml/BUILD)
- [test/benchmarks/ml/ml.go](test/benchmarks/ml/ml.go)
- [test/benchmarks/ml/tensorflow_test.go](test/benchmarks/ml/tensorflow_test.go)
- [test/benchmarks/network/BUILD](test/benchmarks/network/BUILD)
- [test/benchmarks/network/httpd_test.go](test/benchmarks/network/httpd_test.go)
- [test/benchmarks/network/iperf_test.go](test/benchmarks/network/iperf_test.go)
- [test/benchmarks/network/network.go](test/benchmarks/network/network.go)
- [test/benchmarks/network/nginx_test.go](test/benchmarks/network/nginx_test.go)
- [test/benchmarks/network/node_test.go](test/benchmarks/network/node_test.go)
- [test/benchmarks/network/ruby_test.go](test/benchmarks/network/ruby_test.go)
- [test/benchmarks/tools/BUILD](test/benchmarks/tools/BUILD)
- [test/benchmarks/tools/ab.go](test/benchmarks/tools/ab.go)
- [test/benchmarks/tools/fio.go](test/benchmarks/tools/fio.go)
- [test/benchmarks/tools/hey.go](test/benchmarks/tools/hey.go)
- [test/benchmarks/tools/iperf.go](test/benchmarks/tools/iperf.go)
- [test/benchmarks/tools/meminfo.go](test/benchmarks/tools/meminfo.go)
- [test/benchmarks/tools/redis.go](test/benchmarks/tools/redis.go)
- [test/benchmarks/tools/rubydev.go](test/benchmarks/tools/rubydev.go)
- [test/e2e/BUILD](test/e2e/BUILD)
- [test/e2e/integration_runtime_test.go](test/e2e/integration_runtime_test.go)
- [test/e2e/integration_test.go](test/e2e/integration_test.go)
- [test/e2e/systemd_test.go](test/e2e/systemd_test.go)
- [test/packetimpact/dut/posix_server.cc](test/packetimpact/dut/posix_server.cc)
- [test/packetimpact/proto/posix_server.proto](test/packetimpact/proto/posix_server.proto)
- [test/packetimpact/runner/BUILD](test/packetimpact/runner/BUILD)
- [test/packetimpact/runner/defs.bzl](test/packetimpact/runner/defs.bzl)
- [test/packetimpact/testbench/BUILD](test/packetimpact/testbench/BUILD)
- [test/packetimpact/testbench/connections.go](test/packetimpact/testbench/connections.go)
- [test/packetimpact/testbench/dut.go](test/packetimpact/testbench/dut.go)
- [test/packetimpact/testbench/layers.go](test/packetimpact/testbench/layers.go)
- [test/packetimpact/testbench/layers_test.go](test/packetimpact/testbench/layers_test.go)
- [test/packetimpact/testbench/rawsockets.go](test/packetimpact/testbench/rawsockets.go)
- [test/packetimpact/testbench/testbench.go](test/packetimpact/testbench/testbench.go)
- [test/packetimpact/tests/BUILD](test/packetimpact/tests/BUILD)
- [test/packetimpact/tests/fin_wait2_timeout_test.go](test/packetimpact/tests/fin_wait2_timeout_test.go)
- [test/packetimpact/tests/ipv6_fragment_icmp_error_test.go](test/packetimpact/tests/ipv6_fragment_icmp_error_test.go)
- [test/packetimpact/tests/tcp_fin_retransmission_test.go](test/packetimpact/tests/tcp_fin_retransmission_test.go)
- [test/packetimpact/tests/tcp_linger_test.go](test/packetimpact/tests/tcp_linger_test.go)
- [test/packetimpact/tests/tcp_outside_the_window_test.go](test/packetimpact/tests/tcp_outside_the_window_test.go)
- [test/packetimpact/tests/tcp_unacc_seq_ack_test.go](test/packetimpact/tests/tcp_unacc_seq_ack_test.go)
- [test/packetimpact/tests/udp_discard_mcast_source_addr_test.go](test/packetimpact/tests/udp_discard_mcast_source_addr_test.go)
- [test/perf/BUILD](test/perf/BUILD)
- [test/perf/linux/BUILD](test/perf/linux/BUILD)
- [test/perf/linux/clock_getres_benchmark.cc](test/perf/linux/clock_getres_benchmark.cc)
- [test/perf/linux/clock_gettime_benchmark.cc](test/perf/linux/clock_gettime_benchmark.cc)
- [test/perf/linux/death_benchmark.cc](test/perf/linux/death_benchmark.cc)
- [test/perf/linux/epoll_benchmark.cc](test/perf/linux/epoll_benchmark.cc)
- [test/perf/linux/getdents_benchmark.cc](test/perf/linux/getdents_benchmark.cc)
- [test/perf/linux/getpid_benchmark.cc](test/perf/linux/getpid_benchmark.cc)
- [test/perf/linux/poll_benchmark.cc](test/perf/linux/poll_benchmark.cc)
- [test/perf/linux/select_benchmark.cc](test/perf/linux/select_benchmark.cc)
- [test/runner/BUILD](test/runner/BUILD)
- [test/runner/defs.bzl](test/runner/defs.bzl)
- [test/runner/gtest/gtest.go](test/runner/gtest/gtest.go)
- [test/runner/main.go](test/runner/main.go)
- [test/runtimes/BUILD](test/runtimes/BUILD)
- [test/runtimes/README.md](test/runtimes/README.md)
- [test/runtimes/defs.bzl](test/runtimes/defs.bzl)
- [test/runtimes/proctor/lib/java.go](test/runtimes/proctor/lib/java.go)
- [test/runtimes/proctor/main.go](test/runtimes/proctor/main.go)
- [test/runtimes/runner/BUILD](test/runtimes/runner/BUILD)
- [test/runtimes/runner/lib/BUILD](test/runtimes/runner/lib/BUILD)
- [test/runtimes/runner/lib/exclude_test.go](test/runtimes/runner/lib/exclude_test.go)
- [test/runtimes/runner/lib/go_test_dependency_go118.go](test/runtimes/runner/lib/go_test_dependency_go118.go)
- [test/runtimes/runner/lib/go_test_dependency_not_go118.go](test/runtimes/runner/lib/go_test_dependency_not_go118.go)
- [test/runtimes/runner/lib/lib.go](test/runtimes/runner/lib/lib.go)
- [test/runtimes/runner/main.go](test/runtimes/runner/main.go)
- [test/syscalls/BUILD](test/syscalls/BUILD)
- [test/syscalls/linux/BUILD](test/syscalls/linux/BUILD)
- [tools/bazeldefs/tags.bzl](tools/bazeldefs/tags.bzl)

</details>



The Syscall Testing Framework is a comprehensive testing infrastructure for verifying the correctness and performance of system call implementations in gVisor. It provides a structured way to test system calls against expected behaviors, comparing results between gVisor's sandboxed environment and native Linux execution.

## Overview

The framework handles the orchestration of test binaries across multiple execution environments (variants). It ensures that gVisor's kernel emulation remains compatible with standard Linux behavior by running the same test suite against both the Sentry and the host Linux kernel.

Title: Syscall Test Infrastructure Architecture
```mermaid
graph TD
    subgraph "Test Definition"
        TestFiles["Test Source Files (.cc)"] --> TestTargets["Test Targets (linux/BUILD)"]
    end
    
    subgraph "Test Orchestration"
        TestTargets --> Macro["syscall_test Macro (defs.bzl)"]
        Macro --> Runner["Test Runner (main.go)"]
    end

    subgraph "Execution Variants"
        Runner --> Native["Native Execution"]
        Runner --> Sandbox["Sandbox Execution"]
        
        subgraph "Platform Support"
            Sandbox --> Ptrace["runsc_ptrace"]
            Sandbox --> KVM["runsc_kvm"]
            Sandbox --> Systrap["runsc_systrap"]
        end
        
        subgraph "Filesystem & Network"
            Sandbox --> FsVariants["FS: Overlay, FUSE, DirectFS"]
            Sandbox --> NetVariants["Net: Sandbox, Host, None"]
        end
    end
    
    subgraph "Lifecycle Validation"
        Runner --> SR["Save/Restore Iteration"]
        Runner --> Leak["Leak Checking"]
    end
```

Sources:
- [test/syscalls/BUILD:11-313]()
- [test/runner/main.go:15-33]()
- [test/runner/defs.bzl:62-86]()

## Test Runner and Variants

The `syscall_test_runner` is a Go binary that manages the lifecycle of a syscall test. It is responsible for configuring the environment, launching `runsc`, and optionally performing save/restore cycles.

### The `syscall_test` Bazel Macro
The primary entry point for defining tests is the `syscall_test` macro in `test/runner/defs.bzl`. This macro generates multiple test targets for a single source file, covering different platforms and filesystem modes.

Key parameters include:
- `test`: The C++ test binary target [test/runner/defs.bzl:63]().
- `overlay`: Wrap filesystem mounts with a writable tmpfs overlay [test/runner/defs.bzl:70]().
- `fusefs`: Mounts a FUSE filesystem for `/tmp` [test/runner/defs.bzl:78]().
- `save`: Enables save/restore testing [test/runner/defs.bzl:81]().
- `directfs`: Enables directfs mode for gofer mounts [test/runner/defs.bzl:79]().

### Variant Matrix
The framework automatically generates combinations of:
1. **Platforms**: `ptrace`, `kvm`, `systrap` [test/runner/defs.bzl:89]().
2. **File Access**: `exclusive` vs `shared` [test/runner/defs.bzl:69]().
3. **Network**: `none`, `sandbox`, `host` [test/runner/defs.bzl:68]().

Sources:
- [test/runner/main.go:52-81]()
- [test/runner/defs.bzl:87-110]()
- [test/runner/defs.bzl:160-185]()

## C++ Test Utilities

Tests are typically written in C++ using Google Test. The `test/util` library provides abstractions to make syscall testing more robust.

### Key Matchers and Helpers
- `SyscallSucceeds()`: Matches if the return value is not -1.
- `SyscallFailsWithErrno(m)`: Matches if the syscall fails with a specific errno.
- `RetryEINTR(f)`: Automatically retries syscalls interrupted by signals.
- `FileDescriptor`: A RAII wrapper for file descriptors to prevent leaks during tests [test/syscalls/linux/BUILD:135]().

Title: Syscall Test Code Entities
```mermaid
classDiagram
    class PosixError {
        +int errno_
        +IsContext()
        +Message()
    }
    class FileDescriptor {
        +int fd_
        +get()
        +reset()
        +release()
    }
    class TestUtil {
        +TestInit(argc, argv)
        +IsRunningOnGvisor()
        +GvisorPlatform()
    }
    class SyscallMatchers {
        +SyscallSucceeds()
        +SyscallFailsWithErrno(errno)
        +SyscallSucceedsWithValue(value)
    }
    FileDescriptor ..> PosixError : uses
    TestUtil ..> SyscallMatchers : provides
```

Sources:
- [test/syscalls/linux/BUILD:114-192]()
- [test/syscalls/linux/BUILD:131-141]()

## Network Testing

### Packetimpact
`packetimpact` is a specialized framework for testing gVisor's network stack (`netstack`) by sending raw packets and verifying the stack's response against expected behavior.

- **Testbench**: A Go-based test that controls a "Tester" and a "DUT" (Device Under Test) [test/packetimpact/tests/BUILD:9-17]().
- **DUT (Device Under Test)**: The instance of gVisor or native Linux being tested.
- **Layers**: Abstractions for Ethernet, IPv4, TCP, etc., used to construct and match packets.

### Packetdrill
gVisor integrates `packetdrill` to run standard TCP/IP protocol tests. These tests use a specific scripting language to describe packets sent/received and the expected state of the socket.

Sources:
- [test/packetimpact/tests/BUILD:1-258]()
- [test/packetimpact/runner/defs.bzl:1-20]()

## Save/Restore and State Validation

A unique feature of the gVisor test suite is the ability to trigger checkpoints during syscall execution.

1. **Iteration**: The runner can be configured to save the state of a test at arbitrary points and then restore it to ensure the syscall state is correctly serialized [test/runner/main.go:75-76]().
2. **Stateify**: Uses the `go_stateify` tool to generate code for saving/restoring Go objects in the Sentry [pkg/sentry/kernel/kernel.go:148-149]().
3. **Validation**: Tests often perform a syscall, save/restore, and then verify the syscall's side effects (e.g., file offsets, socket states).

Sources:
- [test/runner/main.go:75-77]()
- [test/runner/defs.bzl:121-128]()
- [pkg/sentry/kernel/kernel.go:127-143]()

## Runtime Compatibility Tests

Beyond individual syscall tests, gVisor runs "Runtime Tests" which execute the test suites of major language runtimes (Go, Python, Node.js, Java) inside the sandbox.

- **Integration Tests**: End-to-end tests using `dockerutil` to validate container lifecycles and OCI compliance [test/e2e/integration_test.go:76-110]().
- **Checkpoint/Restore**: Specific integration tests for verifying that complex applications (like Python or Nginx) can be checkpointed and restored [test/e2e/integration_test.go:195-240]().

Sources:
- [test/e2e/integration_test.go:15-46]()
- [test/e2e/integration_test.go:128-193]()
- [test/runtimes/BUILD:1-20]()

## Performance Benchmarking

Syscall performance is tracked using benchmarks that compare gVisor's overhead against native execution for critical paths.

Sources:
- [test/perf/BUILD:1-20]()
- [test/perf/linux/BUILD:1-20]()

---

# Page: Observability and Debugging

# Observability and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/seccheck/BUILD](examples/seccheck/BUILD)
- [examples/seccheck/pod_init.json](examples/seccheck/pod_init.json)
- [examples/seccheck/server.cc](examples/seccheck/server.cc)
- [pkg/abi/sentry/BUILD](pkg/abi/sentry/BUILD)
- [pkg/abi/sentry/sentry.go](pkg/abi/sentry/sentry.go)
- [pkg/abi/sentry/syscall.go](pkg/abi/sentry/syscall.go)
- [pkg/metric/BUILD](pkg/metric/BUILD)
- [pkg/metric/metric.go](pkg/metric/metric.go)
- [pkg/metric/metric.proto](pkg/metric/metric.proto)
- [pkg/metric/metric_custom.go](pkg/metric/metric_custom.go)
- [pkg/metric/metric_test.go](pkg/metric/metric_test.go)
- [pkg/metric/metric_unsafe.go](pkg/metric/metric_unsafe.go)
- [pkg/metric/profiling_metric.go](pkg/metric/profiling_metric.go)
- [pkg/metric/utils_test.go](pkg/metric/utils_test.go)
- [pkg/prometheus/BUILD](pkg/prometheus/BUILD)
- [pkg/prometheus/prometheus.go](pkg/prometheus/prometheus.go)
- [pkg/prometheus/prometheus_test.go](pkg/prometheus/prometheus_test.go)
- [pkg/prometheus/prometheus_verify.go](pkg/prometheus/prometheus_verify.go)
- [pkg/sentry/control/metrics.go](pkg/sentry/control/metrics.go)
- [pkg/sentry/fsimpl/eventfd/BUILD](pkg/sentry/fsimpl/eventfd/BUILD)
- [pkg/sentry/fsimpl/eventfd/eventfd.go](pkg/sentry/fsimpl/eventfd/eventfd.go)
- [pkg/sentry/fsimpl/eventfd/eventfd_test.go](pkg/sentry/fsimpl/eventfd/eventfd_test.go)
- [pkg/sentry/fsimpl/eventfd/save_restore.go](pkg/sentry/fsimpl/eventfd/save_restore.go)
- [pkg/sentry/fsimpl/timerfd/BUILD](pkg/sentry/fsimpl/timerfd/BUILD)
- [pkg/sentry/fsimpl/timerfd/timerfd.go](pkg/sentry/fsimpl/timerfd/timerfd.go)
- [pkg/sentry/kernel/posixtimer.go](pkg/sentry/kernel/posixtimer.go)
- [pkg/sentry/kernel/seccheck.go](pkg/sentry/kernel/seccheck.go)
- [pkg/sentry/kernel/syscalls.go](pkg/sentry/kernel/syscalls.go)
- [pkg/sentry/kernel/table_test.go](pkg/sentry/kernel/table_test.go)
- [pkg/sentry/kernel/task_acct.go](pkg/sentry/kernel/task_acct.go)
- [pkg/sentry/kernel/task_sched.go](pkg/sentry/kernel/task_sched.go)
- [pkg/sentry/kernel/task_syscall.go](pkg/sentry/kernel/task_syscall.go)
- [pkg/sentry/kernel/timekeeper.go](pkg/sentry/kernel/timekeeper.go)
- [pkg/sentry/kernel/timekeeper_state.go](pkg/sentry/kernel/timekeeper_state.go)
- [pkg/sentry/kernel/timekeeper_test.go](pkg/sentry/kernel/timekeeper_test.go)
- [pkg/sentry/ktime/BUILD](pkg/sentry/ktime/BUILD)
- [pkg/sentry/ktime/ktime.go](pkg/sentry/ktime/ktime.go)
- [pkg/sentry/seccheck/metadata.go](pkg/sentry/seccheck/metadata.go)
- [pkg/sentry/seccheck/metadata_amd64.go](pkg/sentry/seccheck/metadata_amd64.go)
- [pkg/sentry/seccheck/metadata_arm64.go](pkg/sentry/seccheck/metadata_arm64.go)
- [pkg/sentry/seccheck/points/BUILD](pkg/sentry/seccheck/points/BUILD)
- [pkg/sentry/seccheck/points/common.proto](pkg/sentry/seccheck/points/common.proto)
- [pkg/sentry/seccheck/points/container.proto](pkg/sentry/seccheck/points/container.proto)
- [pkg/sentry/seccheck/points/sentry.proto](pkg/sentry/seccheck/points/sentry.proto)
- [pkg/sentry/seccheck/points/syscall.proto](pkg/sentry/seccheck/points/syscall.proto)
- [pkg/sentry/seccheck/seccheck.go](pkg/sentry/seccheck/seccheck.go)
- [pkg/sentry/seccheck/sinks/remote/remote.go](pkg/sentry/seccheck/sinks/remote/remote.go)
- [pkg/sentry/seccheck/syscall.go](pkg/sentry/seccheck/syscall.go)
- [pkg/sentry/syscalls/linux/error.go](pkg/sentry/syscalls/linux/error.go)
- [pkg/sentry/syscalls/linux/linux64_test.go](pkg/sentry/syscalls/linux/linux64_test.go)
- [pkg/sentry/syscalls/linux/points.go](pkg/sentry/syscalls/linux/points.go)
- [pkg/sentry/syscalls/syscalls.go](pkg/sentry/syscalls/syscalls.go)
- [pkg/sentry/time/calibrated_clock.go](pkg/sentry/time/calibrated_clock.go)
- [pkg/sentry/watchdog/BUILD](pkg/sentry/watchdog/BUILD)
- [pkg/sentry/watchdog/watchdog.go](pkg/sentry/watchdog/watchdog.go)
- [pkg/sentry/watchdog/watchdog_test.go](pkg/sentry/watchdog/watchdog_test.go)
- [runsc/metricserver/BUILD](runsc/metricserver/BUILD)
- [runsc/metricserver/containermetrics/BUILD](runsc/metricserver/containermetrics/BUILD)
- [runsc/metricserver/containermetrics/containermetrics.go](runsc/metricserver/containermetrics/containermetrics.go)
- [runsc/metricserver/metricserver.go](runsc/metricserver/metricserver.go)
- [runsc/metricserver/metricserver_http.go](runsc/metricserver/metricserver_http.go)
- [runsc/metricserver/metricserver_lifecycle.go](runsc/metricserver/metricserver_lifecycle.go)
- [runsc/metricserver/metricserver_metrics.go](runsc/metricserver/metricserver_metrics.go)
- [runsc/metricserver/metricserver_profile.go](runsc/metricserver/metricserver_profile.go)
- [runsc/metricserver/metricserver_test.go](runsc/metricserver/metricserver_test.go)
- [test/trace/BUILD](test/trace/BUILD)
- [test/trace/trace_amd64_test.go](test/trace/trace_amd64_test.go)
- [test/trace/trace_arm64_test.go](test/trace/trace_arm64_test.go)
- [test/trace/trace_test.go](test/trace/trace_test.go)
- [test/trace/workload/BUILD](test/trace/workload/BUILD)
- [test/trace/workload/workload.cc](test/trace/workload/workload.cc)
- [test/util/eventfd_util.h](test/util/eventfd_util.h)

</details>



gVisor provides a comprehensive suite of observability tools designed to monitor sandbox health, profile performance, and trace system execution. Because the Sentry emulates a Linux kernel in userspace, traditional tools like `strace` and `pprof` are implemented within the Sentry itself or via the `runsc` runtime.

## Monitoring and Metrics

gVisor features a built-in metric collection system that tracks internal state, such as syscall counts, networking statistics, and memory usage. These metrics are designed to be exported to Prometheus-compatible systems.

*   **Metric Framework**: Defined in `pkg/metric`, this system allows the Sentry to register `Uint64Metric` and `DistributionMetric` objects [pkg/metric/metric.go:145-154](). It uses an internal `allMetrics` set to manage registration [pkg/metric/metric.go:162-163]().
*   **Metric Server**: A standalone component in `runsc` that aggregates metrics from multiple sandboxes and serves them over HTTP in Prometheus format [runsc/metricserver/metricserver.go:15-16]().
*   **Profiling Metrics**: A specialized collection mechanism that records snapshots of metrics at high frequency (e.g., for performance analysis) and writes them to a sink, often with a `GVISOR_METRICS` prefix [pkg/metric/profiling_metric.go:49-64]().

For details, see [Metrics and Prometheus](#10.1).

## Tracing and Debugging

Debugging a sandboxed application requires visibility into the interaction between the application and the Sentry kernel.

*   **strace**: gVisor implements a native `strace` emulation that logs syscall arguments and return values directly from the Sentry. This is controlled via `StraceEnableBits` in the `SyscallFlagsTable` [pkg/sentry/kernel/syscalls.go:126-127]().
*   **seccheck**: A sophisticated tracing framework (security check points) that allows for schematized event collection. It supports "points" like `PointContainerStart` and `PointSyscallOpen` [pkg/sentry/seccheck/metadata.go:27-33](). Events are serialized as Protobufs and sent to `Sink` implementations [pkg/sentry/seccheck/metadata.go:122-134]().
*   **Watchdog**: A background thread that monitors for "stuck" tasks (tasks spending too much time in the kernel without blocking). It periodically queries tasks in states like `TaskGoroutineRunningSys` [pkg/sentry/watchdog/watchdog.go:19-22](). It can trigger `LogWarning` or `Panic` actions [pkg/sentry/watchdog/watchdog.go:87-93]().
*   **Profiling**: Integration with Go's `pprof` for CPU and memory profiling of the Sentry process.

For details, see [Tracing and Debugging Tools](#10.2).

## Architecture: Metric Collection Flow

The following diagram illustrates how metrics flow from the Sentry kernel to an external Prometheus scraper.

```mermaid
graph TD
    subgraph "Sentry_Process"
        T["pkg/sentry/kernel.Task"] -- "Updates" --> M["pkg/metric.Uint64Metric"]
        M -- "Registered in" --> MS["pkg/metric.allMetrics"]
        MS -- "Snapshot" --> PROM["pkg/prometheus.Snapshot"]
    end

    subgraph "Runsc_Metric_Server"
        DS["runsc/metricserver.metricServer"] -- "RPC/GetMetrics" --> MS
        HTTP["HTTP_Endpoint_/:metrics"] -- "Serves" --> DS
    end

    SCRAPER["Prometheus_Scraper"] -- "GET" --> HTTP
```
Sources: [pkg/metric/metric.go:145-163](), [pkg/prometheus/prometheus.go:57-66](), [runsc/metricserver/metricserver.go:15-46]()

## Architecture: Syscall Tracing Pipeline

This diagram shows how syscall execution in the Sentry kernel triggers both `strace` and `seccheck` points.

```mermaid
graph LR
    subgraph "Syscall_Entry"
        EX["Task.executeSyscall"] --> SFT["kernel.SyscallFlagsTable"]
        SFT -- "Word(sysno)" --> FE["Feature_Enable_Bits"]
    end

    subgraph "Tracing_Logic"
        FE -- "SecCheckEnter" --> SC["seccheck.Global.SentToSinks"]
        FE -- "StraceEnableBits" --> ST["SyscallTable.Stracer.SyscallEnter"]
    end

    subgraph "Sinks"
        SC -- "Protobuf" --> RS["seccheck/sinks/remote.RemoteSink"]
        ST -- "Log" --> LOG["pkg/log"]
    end
```
Sources: [pkg/sentry/kernel/task_syscall.go:84-130](), [pkg/sentry/kernel/syscalls.go:131-158](), [pkg/sentry/seccheck/metadata.go:122-134]()

## Key Debugging Components

| Component | Package | Role |
| :--- | :--- | :--- |
| **Metric** | `pkg/metric` | Defines `Uint64Metric` and `DistributionMetric` for telemetry [pkg/metric/metric.go:145](). |
| **SyscallFlagsTable** | `pkg/sentry/kernel` | Manages enable bits for strace, seccheck, and external hooks [pkg/sentry/kernel/syscalls.go:131](). |
| **Watchdog** | `pkg/sentry/watchdog` | Monitors `kernel.Task` goroutines for hangs [pkg/sentry/watchdog/watchdog.go:122](). |
| **Seccheck** | `pkg/sentry/seccheck` | Framework for structured security auditing and tracing [pkg/sentry/seccheck/metadata.go:15](). |
| **Prometheus** | `pkg/prometheus` | Utilities for exporting data in Prometheus exposition format [pkg/prometheus/prometheus.go:15](). |

## Specialized Tools

### metricsviz
A tool located in `test/metricsviz` that charts profiling metrics data and renders them to HTML for visual performance analysis.

### Watchdog Actions
The watchdog can be configured via `watchdog.Opts` to take specific actions when a task is deemed stuck [pkg/sentry/watchdog/watchdog.go:47-63]():
*   **LogWarning**: Logs a warning and a stack dump of all goroutines [pkg/sentry/watchdog/watchdog.go:88-89]().
*   **Panic**: Logs and then calls `panic()`, terminating the sandbox [pkg/sentry/watchdog/watchdog.go:91-92]().
*   **Weirdness Tracking**: Increments `WeirdnessMetric` with `WeirdnessTypeWatchdogStuckTasks` when issues occur [pkg/metric/metric.go:64](), [pkg/sentry/watchdog/watchdog.go:236]().

Sources: [pkg/metric/metric.go:15-109](), [pkg/sentry/kernel/task_syscall.go:84-207](), [pkg/sentry/watchdog/watchdog.go:15-125](), [pkg/sentry/seccheck/metadata.go:15-75]()

---

# Page: Metrics and Prometheus

# Metrics and Prometheus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [debian/BUILD](debian/BUILD)
- [pkg/abi/sentry/BUILD](pkg/abi/sentry/BUILD)
- [pkg/abi/sentry/sentry.go](pkg/abi/sentry/sentry.go)
- [pkg/abi/sentry/syscall.go](pkg/abi/sentry/syscall.go)
- [pkg/metric/BUILD](pkg/metric/BUILD)
- [pkg/metric/metric.go](pkg/metric/metric.go)
- [pkg/metric/metric.proto](pkg/metric/metric.proto)
- [pkg/metric/metric_custom.go](pkg/metric/metric_custom.go)
- [pkg/metric/metric_test.go](pkg/metric/metric_test.go)
- [pkg/metric/metric_unsafe.go](pkg/metric/metric_unsafe.go)
- [pkg/metric/profiling_metric.go](pkg/metric/profiling_metric.go)
- [pkg/metric/utils_test.go](pkg/metric/utils_test.go)
- [pkg/prometheus/BUILD](pkg/prometheus/BUILD)
- [pkg/prometheus/prometheus.go](pkg/prometheus/prometheus.go)
- [pkg/prometheus/prometheus_test.go](pkg/prometheus/prometheus_test.go)
- [pkg/prometheus/prometheus_verify.go](pkg/prometheus/prometheus_verify.go)
- [pkg/sentry/control/cgroups.go](pkg/sentry/control/cgroups.go)
- [pkg/sentry/control/metrics.go](pkg/sentry/control/metrics.go)
- [pkg/sentry/kernel/syscalls.go](pkg/sentry/kernel/syscalls.go)
- [pkg/sentry/kernel/table_test.go](pkg/sentry/kernel/table_test.go)
- [pkg/sentry/kernel/task_syscall.go](pkg/sentry/kernel/task_syscall.go)
- [pkg/sentry/seccheck/syscall.go](pkg/sentry/seccheck/syscall.go)
- [pkg/sentry/syscalls/linux/error.go](pkg/sentry/syscalls/linux/error.go)
- [pkg/sentry/syscalls/syscalls.go](pkg/sentry/syscalls/syscalls.go)
- [pkg/sentry/time/calibrated_clock.go](pkg/sentry/time/calibrated_clock.go)
- [runsc/cmd/metric_export.go](runsc/cmd/metric_export.go)
- [runsc/cmd/metric_server_elided.go](runsc/cmd/metric_server_elided.go)
- [runsc/cmd/metric_server_embedded.go](runsc/cmd/metric_server_embedded.go)
- [runsc/cmd/metricserver/BUILD](runsc/cmd/metricserver/BUILD)
- [runsc/cmd/metricserver/metricserver_main.go](runsc/cmd/metricserver/metricserver_main.go)
- [runsc/cmd/metricserver/metricservercmd/BUILD](runsc/cmd/metricserver/metricservercmd/BUILD)
- [runsc/cmd/metricserver/metricservercmd/metricservercmd.go](runsc/cmd/metricserver/metricservercmd/metricservercmd.go)
- [runsc/container/metric_server_test.go](runsc/container/metric_server_test.go)
- [runsc/metricserver/BUILD](runsc/metricserver/BUILD)
- [runsc/metricserver/containermetrics/BUILD](runsc/metricserver/containermetrics/BUILD)
- [runsc/metricserver/containermetrics/containermetrics.go](runsc/metricserver/containermetrics/containermetrics.go)
- [runsc/metricserver/metricserver.go](runsc/metricserver/metricserver.go)
- [runsc/metricserver/metricserver_http.go](runsc/metricserver/metricserver_http.go)
- [runsc/metricserver/metricserver_lifecycle.go](runsc/metricserver/metricserver_lifecycle.go)
- [runsc/metricserver/metricserver_metrics.go](runsc/metricserver/metricserver_metrics.go)
- [runsc/metricserver/metricserver_profile.go](runsc/metricserver/metricserver_profile.go)
- [runsc/metricserver/metricserver_test.go](runsc/metricserver/metricserver_test.go)
- [test/metricclient/BUILD](test/metricclient/BUILD)
- [test/metricclient/metricclient.go](test/metricclient/metricclient.go)
- [tools/bazeldefs/pkg.bzl](tools/bazeldefs/pkg.bzl)
- [tools/checkunsafe/check_unsafe.go](tools/checkunsafe/check_unsafe.go)

</details>



gVisor provides a comprehensive metrics collection system designed to monitor the health, performance, and security of sandboxed workloads. The system is built around a userspace implementation of Prometheus-compliant metrics, allowing for seamless integration with standard observability stacks.

## Architecture Overview

The metrics system follows a decoupled architecture where the **Sentry** (the kernel) defines and updates metrics, while an external **Metric Server** process collects and exports them.

### Data Flow Diagram

The following diagram illustrates the flow of metric data from the Sentry to a Prometheus scraper.

"Metric Data Flow"
```mermaid
graph TD
    subgraph "Sandbox (Sentry Process)"
        M["pkg/metric"]
        TS["Task Goroutines"] -->|Update| M
        WD["Watchdog"] -->|Update| M
        SC["executeSyscall"] -->|Update| M
    end

    subgraph "Metric Server (runsc process)"
        MS["metricserver.metricServer"]
        SV["servedSandbox"]
        PV["prometheus.Verifier"]
    end

    PROM(("Prometheus Scraper"))

    M -.->|UDS / RPC| MS
    MS -->|load| SV
    SV -->|verify| PV
    PROM -->|HTTP GET /metrics| MS
    MS -->|Format| PROM
```
Sources: [pkg/metric/metric.go:170-195](), [runsc/metricserver/metricserver.go:112-182](), [runsc/metricserver/metricserver.go:62-105]()

## Metric Types and Registration

Metrics in gVisor are defined using primitives in `pkg/metric`. All metrics must be registered before the system is initialized. Once initialized, no new metrics can be created to ensure data consistency.

### Key Metric Classes

| Class | Description | Implementation |
| :--- | :--- | :--- |
| `Uint64Metric` | A cumulative counter or gauge using atomic operations. | [pkg/metric/metric.go:145-154]() |
| `DistributionMetric` | Tracks the distribution of values (histograms) with configurable buckets. | [pkg/metric/metric.go:275-290]() |
| `ProfilingMetric` | High-frequency metrics collected for performance analysis. | [pkg/metric/profiling_metric.go:149-180]() |

### Metric Metadata
Every metric includes metadata defined in `pb.MetricMetadata`:
* **Name**: A unique path-like identifier (e.g., `/fs/opens`). [pkg/metric/metric.go:77-78]()
* **Cumulative**: Boolean indicating if the metric is a counter. [pkg/metric/metric.go:80]()
* **Fields**: Dimensionality labels (e.g., `weirdness_type`). [pkg/metric/metric.go:83-91]()
* **Units**: Measurement units like `UNITS_NANOSECONDS`. [pkg/metric/metric_test.go:193-195]()

Sources: [pkg/metric/metric.go:36-56](), [pkg/metric/metric.go:145-154](), [pkg/metric/metric_test.go:153-215]()

## The Metric Server

The `metricserver` is a component of `runsc` that implements a Prometheus-compliant HTTP server. It aggregates metrics from one or more sandboxes running on the host.

### Sandbox Discovery and Verification
The server discovers sandboxes by looking at the runtime root directory. For each sandbox, it creates a `servedSandbox` struct.
1. **Loading**: It loads the sandbox state using `container.LoadSandbox` to identify the root container and metric configuration. [runsc/metricserver/metricserver.go:112-140]()
2. **Verification**: It uses a `prometheus.Verifier` to ensure that the metrics received from the Sentry match the registered metadata. [runsc/metricserver/metricserver.go:183-194]()
3. **Labels**: It automatically attaches sandbox-level labels like `sandbox`, `pod_name`, and `namespace_name`. [runsc/metricserver/metricserver.go:148-158]()

Sources: [runsc/metricserver/metricserver.go:62-105](), [runsc/metricserver/metricserver.go:112-198]()

## Prometheus Export Format

gVisor exports metrics in the Prometheus text-based exposition format.

### Implementation Space to Prometheus Mapping
"Metric Entity Mapping"
```mermaid
classDiagram
    class SentryMetric {
        +Name string "/fs/opens"
        +fields []atomicbitops.Uint64
        +fieldMapper fieldMapper
    }
    class PrometheusExporter {
        +ExporterPrefix string "gvisor_"
        +Write(w io.Writer, options ExportOptions)
    }
    class PrometheusSnapshot {
        +Timestamp time.Time
        +Data []*Data
    }
    class PrometheusOutput {
        <<text>>
        # HELP gvisor_fs_opens ...
        # TYPE gvisor_fs_opens counter
        gvisor_fs_opens{sandbox="abc"} 102
    }
    SentryMetric --> PrometheusSnapshot : "Captured in"
    PrometheusSnapshot --> PrometheusExporter : "Input"
    PrometheusExporter --> PrometheusOutput : "Generates"
```
Sources: [pkg/prometheus/prometheus.go:57-66](), [pkg/prometheus/prometheus.go:69-124](), [pkg/metric/metric.go:145-154]()

### Export Logic
* **Headers**: The exporter writes `# HELP` and `# TYPE` lines for every metric. [pkg/prometheus/prometheus.go:70-123]()
* **Numbers**: Prometheus uses `float64`, but gVisor supports `int64` internally for precision. [pkg/prometheus/prometheus.go:132-140]()
* **Escaping**: Metric names and label values are escaped to comply with Prometheus syntax. [pkg/prometheus/prometheus.go:85-87]()

Sources: [pkg/prometheus/prometheus.go:20-32](), [pkg/prometheus/prometheus.go:69-124]()

## Specialized Metrics

### Syscall Monitoring
The Sentry tracks syscall execution. This is integrated into the syscall dispatch loop.
* **Metric**: Syscall metrics are often used with `seccheck` to export schematized events. [pkg/sentry/kernel/task_syscall.go:113-129]()
* **Implementation**: The `SyscallFlagsTable` determines if metrics/tracing are enabled for a specific syscall via bitfields like `SecCheckEnter` or `SecCheckExit`. [pkg/sentry/kernel/syscalls.go:131-146]()

### Weirdness and Suspicious Operations
gVisor tracks "weird" occurrences that might indicate sandbox instability or internal errors.
* **WeirdnessMetric**: Tracks events like `time_fallback`, `partial_result`, and `watchdog_stuck_tasks`. [pkg/metric/metric.go:77-92]()
* **SuspiciousOperationsMetric**: Tracks potentially malicious behavior, such as `opened_write_execute_file`. [pkg/metric/metric.go:96-107]()
* **Partial Results**: The `HandleIOError` function increments the `WeirdnessTypePartialResult` field when an unknown error occurs during a partial I/O operation. [pkg/sentry/syscalls/linux/error.go:38-60]()

Sources: [pkg/metric/metric.go:73-107](), [pkg/sentry/kernel/syscalls.go:131-164](), [pkg/sentry/syscalls/linux/error.go:34-60]()

## Profiling Metrics

For high-frequency performance monitoring, gVisor supports `ProfilingMetric`. These are collected at a specific `Rate` and written to a `Sink` (e.g., a file or pipe).

### Collection Mechanism
* **Ring Buffer**: The collector uses a ring buffer to store snapshots before they are written, reducing context-switching overhead. [pkg/metric/profiling_metric.go:37-47]()
* **Stats**: `CollectionStats` tracks the quality of the collection, including `TotalSleepTimingErrorNanos` and `TotalCollectionTimingErrorNanos`. [pkg/metric/profiling_metric.go:68-111]()
* **Data Integrity**: For lossy sinks, data is prefixed with `GVISOR_METRICS` and followed by an `ADLER32` hash. [pkg/metric/profiling_metric.go:49-52]()

Sources: [pkg/metric/profiling_metric.go:37-64](), [pkg/metric/profiling_metric.go:68-111](), [pkg/metric/profiling_metric.go:164-180]()

---

# Page: Tracing and Debugging Tools

# Tracing and Debugging Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/seccheck/BUILD](examples/seccheck/BUILD)
- [examples/seccheck/pod_init.json](examples/seccheck/pod_init.json)
- [examples/seccheck/server.cc](examples/seccheck/server.cc)
- [pkg/abi/flag.go](pkg/abi/flag.go)
- [pkg/abi/linux/ptrace.go](pkg/abi/linux/ptrace.go)
- [pkg/hostarch/access_type.go](pkg/hostarch/access_type.go)
- [pkg/sentry/control/pprof.go](pkg/sentry/control/pprof.go)
- [pkg/sentry/kernel/seccheck.go](pkg/sentry/kernel/seccheck.go)
- [pkg/sentry/seccheck/metadata.go](pkg/sentry/seccheck/metadata.go)
- [pkg/sentry/seccheck/metadata_amd64.go](pkg/sentry/seccheck/metadata_amd64.go)
- [pkg/sentry/seccheck/metadata_arm64.go](pkg/sentry/seccheck/metadata_arm64.go)
- [pkg/sentry/seccheck/points/BUILD](pkg/sentry/seccheck/points/BUILD)
- [pkg/sentry/seccheck/points/common.proto](pkg/sentry/seccheck/points/common.proto)
- [pkg/sentry/seccheck/points/container.proto](pkg/sentry/seccheck/points/container.proto)
- [pkg/sentry/seccheck/points/sentry.proto](pkg/sentry/seccheck/points/sentry.proto)
- [pkg/sentry/seccheck/points/syscall.proto](pkg/sentry/seccheck/points/syscall.proto)
- [pkg/sentry/seccheck/seccheck.go](pkg/sentry/seccheck/seccheck.go)
- [pkg/sentry/seccheck/sinks/remote/remote.go](pkg/sentry/seccheck/sinks/remote/remote.go)
- [pkg/sentry/strace/BUILD](pkg/sentry/strace/BUILD)
- [pkg/sentry/strace/clone.go](pkg/sentry/strace/clone.go)
- [pkg/sentry/strace/futex.go](pkg/sentry/strace/futex.go)
- [pkg/sentry/strace/linux64_amd64.go](pkg/sentry/strace/linux64_amd64.go)
- [pkg/sentry/strace/linux64_arm64.go](pkg/sentry/strace/linux64_arm64.go)
- [pkg/sentry/strace/mmap.go](pkg/sentry/strace/mmap.go)
- [pkg/sentry/strace/open.go](pkg/sentry/strace/open.go)
- [pkg/sentry/strace/ptrace.go](pkg/sentry/strace/ptrace.go)
- [pkg/sentry/strace/signal.go](pkg/sentry/strace/signal.go)
- [pkg/sentry/strace/socket.go](pkg/sentry/strace/socket.go)
- [pkg/sentry/strace/strace.go](pkg/sentry/strace/strace.go)
- [pkg/sentry/strace/syscalls.go](pkg/sentry/strace/syscalls.go)
- [pkg/sentry/syscalls/linux/linux64_test.go](pkg/sentry/syscalls/linux/linux64_test.go)
- [pkg/sentry/syscalls/linux/points.go](pkg/sentry/syscalls/linux/points.go)
- [runsc/boot/procfs/BUILD](runsc/boot/procfs/BUILD)
- [runsc/boot/procfs/dump.go](runsc/boot/procfs/dump.go)
- [runsc/cmd/debug.go](runsc/cmd/debug.go)
- [runsc/cmd/delete.go](runsc/cmd/delete.go)
- [runsc/cmd/events.go](runsc/cmd/events.go)
- [runsc/cmd/kill.go](runsc/cmd/kill.go)
- [runsc/cmd/list.go](runsc/cmd/list.go)
- [runsc/cmd/pause.go](runsc/cmd/pause.go)
- [runsc/cmd/ps.go](runsc/cmd/ps.go)
- [runsc/cmd/resume.go](runsc/cmd/resume.go)
- [runsc/cmd/start.go](runsc/cmd/start.go)
- [runsc/cmd/state.go](runsc/cmd/state.go)
- [runsc/container/state_file.go](runsc/container/state_file.go)
- [runsc/container/trace_test.go](runsc/container/trace_test.go)
- [test/syscalls/linux/sigaction.cc](test/syscalls/linux/sigaction.cc)
- [test/trace/BUILD](test/trace/BUILD)
- [test/trace/trace_amd64_test.go](test/trace/trace_amd64_test.go)
- [test/trace/trace_arm64_test.go](test/trace/trace_arm64_test.go)
- [test/trace/trace_test.go](test/trace/trace_test.go)
- [test/trace/workload/BUILD](test/trace/workload/BUILD)
- [test/trace/workload/workload.cc](test/trace/workload/workload.cc)
- [test/util/eventfd_util.h](test/util/eventfd_util.h)

</details>



gVisor provides a suite of observability tools designed to inspect the internal state of the Sentry kernel and the sandboxed application. These range from standard Linux-compatible interfaces like `strace` and `pprof` to gVisor-specific frameworks like `seccheck` for structured event tracing.

## 1. Strace Emulation

gVisor implements an internal `strace` mechanism that intercepts system calls within the Sentry and logs them. Unlike host-level `strace`, this implementation has deep access to Sentry's memory management and filesystem context, allowing it to resolve file descriptors to paths and decode complex structures.

### Implementation Details
The `strace` package defines `SyscallInfo` which maps syscall numbers to their human-readable names and argument types using `FormatSpecifier` [pkg/sentry/strace/syscalls.go:25-254](). The `SyscallMap` provides the architecture-specific mapping, such as `linuxAMD64` for x86_64 systems [pkg/sentry/strace/linux64_amd64.go:27-157]().

Key formatting functions include:
*   **Path Resolution**: `path` copies strings from the task's memory using `t.CopyInString` [pkg/sentry/strace/strace.go:142-151]().
*   **FD Resolution**: `fd` uses the `FSContext` to find the `VirtualDentry` and resolve the full path even for deleted files using `vfsObj.PathnameWithDeleted` [pkg/sentry/strace/strace.go:153-175]().
*   **Buffer Dumping**: `dump` and `iovecs` extract data buffers for `read`/`write` operations, respecting `LogMaximumSize` [pkg/sentry/strace/strace.go:70-140]().
*   **Socket Decoding**: `SockAddr`, `SockFamily`, and `SockProtocol` specifiers allow the tracer to decode network-related structures into human-readable strings [pkg/sentry/strace/socket.go:34-158]().

### Data Flow: Syscall to Log
The following diagram illustrates how a syscall is processed by the strace subsystem.

**Syscall Strace Pipeline**
```mermaid
graph TD
    subgraph "Sentry Kernel"
        A["kernel.Task Goroutine"] -- "Syscall Triggered" --> B["Syscall Dispatcher"]
        B -- "Pre-Execution Trace" --> C["strace.Log()"]
        C -- "Lookup Info" --> D["strace.SyscallMap (linuxAMD64/linuxARM64)"]
        D -- "Format Args" --> E["strace.FormatSpecifier Logic"]
        E -- "Copy From Task" --> F["kernel.Task.CopyInBytes/String"]
        F --> G["Log Output"]
    end
```
Sources: [pkg/sentry/strace/strace.go:15-37](), [pkg/sentry/strace/linux64_amd64.go:27-157](), [pkg/sentry/strace/syscalls.go:252-256](), [pkg/sentry/strace/socket.go:17-31]()

## 2. Seccheck Trace Framework

`seccheck` is gVisor's structured tracing framework. It allows for the collection of high-performance, asynchronous events from "trace points" embedded throughout the Sentry.

### Configuration and Sessions
Tracing is organized into sessions. A `seccheck.SessionConfig` defines which `Points` are enabled and which `Sinks` (e.g., a remote socket or a file) receive the data [pkg/sentry/seccheck/seccheck.go:15-20]().

*   **Points**: Specific locations in code defined by `PointDesc` (e.g., `container/start`, `sentry/task_exit`) [pkg/sentry/seccheck/metadata.go:146-161](). Each point can include `ContextFields` like `container_id` or `credentials` [pkg/sentry/seccheck/metadata.go:78-119]().
*   **Sinks**: Destinations for trace data. The `remote` sink sends Protobuf-encoded messages over a Unix domain socket [pkg/sentry/seccheck/sinks/remote/remote.go:25-30]().

### Lifecycle Management
Sessions can be configured at startup via `boot.InitConfig` [runsc/container/trace_test.go:64-80]() or created dynamically using the `runsc debug` command which invokes `CreateTraceSession` on the sandbox [runsc/container/trace_test.go:154-156]().

**Trace Framework Components**
```mermaid
graph TD
    subgraph "seccheck Package"
        PC["seccheck.PointConfig"] --> SC["seccheck.SessionConfig"]
        SINC["seccheck.SinkConfig"] --> SC
        SC --> State["seccheck.State"]
    end
    
    subgraph "Trace Points"
        T1["PointContainerStart"]
        T2["PointSentryTaskExit"]
        T3["SyscallEnter/Exit"]
    end

    State -- "Dispatches to" --> Sink["seccheck.Sink (Remote/File)"]
    T1 -.-> State
    T2 -.-> State
    T3 -.-> State
```
Sources: [pkg/sentry/seccheck/metadata.go:27-51](), [pkg/sentry/seccheck/metadata.go:146-161](), [runsc/container/trace_test.go:64-74](), [pkg/sentry/seccheck/seccheck.go:15-40]()

## 3. Runtime Profiling (pprof)

gVisor exposes Go's standard profiling tools (`pprof`) via its control channel. This allows developers to collect CPU, heap, mutex, and block profiles from a running Sentry without restarting it.

### Supported Profiles
The `control.Profile` struct handles various profiling requests [pkg/sentry/control/pprof.go:50-68]():
| Profile Type | Function | Description |
| :--- | :--- | :--- |
| **CPU** | `CPU()` | Starts `pprof.StartCPUProfile` for a specified `Duration` [pkg/sentry/control/pprof.go:93-117](). |
| **Heap** | `Heap()` | Triggers `runtime.GC()` and writes the heap profile [pkg/sentry/control/pprof.go:131-150](). |
| **Goroutine** | `Goroutine()` | Dumps all current goroutine stack traces using `pprof.Lookup("goroutine")` [pkg/sentry/control/pprof.go:159-168](). |
| **Block** | `Block()` | Records goroutine blocking events based on `runtime.SetBlockProfileRate` [pkg/sentry/control/pprof.go:183-210](). |
| **Mutex** | `Mutex()` | Records contention on `sync.Mutex` via `runtime.SetMutexProfileFraction` [pkg/sentry/control/pprof.go:225-251](). |

Sources: [pkg/sentry/control/pprof.go:17-44](), [pkg/sentry/control/pprof.go:71-76]()

## 4. Runsc Debug Command

The `runsc debug` command is the primary CLI entry point for interacting with a running sandbox's observability features [runsc/cmd/debug.go:39-56]().

### Capabilities
*   **Signal Injection**: Sends signals to the sandbox process using `unix.Kill` [runsc/cmd/debug.go:159-165]().
*   **Stack Dumps**: Retrieves all goroutine stacks from the Sentry using `c.Sandbox.Stacks()` [runsc/cmd/debug.go:166-173]().
*   **Dynamic Strace**: Enables or disables strace for specific syscalls via `control.LoggingArgs` [runsc/cmd/debug.go:174-194]().
*   **Profile Collection**: Triggers the `pprof` collection described in the previous section via flags like `--profile-cpu` [runsc/cmd/debug.go:77-83]().

**Debug Command to Sentry RPC Mapping**
```mermaid
graph LR
    subgraph "runsc CLI"
        D["cmd.Debug.Execute"] -- "RPC: Logging.Configure" --> L["control.LoggingArgs"]
        D -- "RPC: Profile.CPU" --> P["control.CPUProfileOpts"]
        D -- "RPC: Sandbox.Stacks" --> S["Stack Request"]
    end

    subgraph "Sentry Process"
        L --> S1["pkg/sentry/control.Logging"]
        P --> S2["pkg/sentry/control.Profile"]
        S --> S3["kernel.Kernel.DumpStacks"]
    end
```
Sources: [runsc/cmd/debug.go:138-156](), [runsc/cmd/debug.go:174-206]()

## 5. Procfs Dump Utility

The `procfs` package provides a utility to generate a JSON representation of a sandboxed process's state, emulating the Linux `/proc` filesystem [runsc/boot/procfs/dump.go:15-17]().

### Data Structures
The `ProcessProcfsDump` struct aggregates various process attributes [runsc/boot/procfs/dump.go:83-110]():
*   **Memory Maps**: `Maps` field containing `Mapping` objects with address ranges and permissions [runsc/boot/procfs/dump.go:69-79]().
*   **File Descriptors**: `FDs` field containing `FDInfo` (number, path, and mode) [runsc/boot/procfs/dump.go:36-43]().
*   **Process Status**: `Status` and `Stat` fields containing PIDs, UIDs, GIDs, and memory usage [runsc/boot/procfs/dump.go:53-67]().

### State Inspection Logic
The dump utility accesses internal Sentry structures:
*   **MemoryManager**: Used to retrieve executable paths and memory mappings via `getMM` [runsc/boot/procfs/dump.go:115-124]().
*   **FDTable**: Iterated to resolve all open files for a task using `t.FDTable().GetFDs()` [runsc/boot/procfs/dump.go:171-193]().
*   **FSContext**: Used to determine the Current Working Directory (CWD) [runsc/boot/procfs/dump.go:149-169]().

Sources: [runsc/boot/procfs/dump.go:19-33](), [runsc/boot/procfs/dump.go:126-147](), [runsc/boot/procfs/dump.go:171-182]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/abi/linux/BUILD](pkg/abi/linux/BUILD)
- [pkg/abi/linux/file.go](pkg/abi/linux/file.go)
- [pkg/abi/nvgpu/classes.go](pkg/abi/nvgpu/classes.go)
- [pkg/abi/nvgpu/ctrl.go](pkg/abi/nvgpu/ctrl.go)
- [pkg/abi/nvgpu/frontend.go](pkg/abi/nvgpu/frontend.go)
- [pkg/abi/nvgpu/nvgpu.go](pkg/abi/nvgpu/nvgpu.go)
- [pkg/abi/nvgpu/uvm.go](pkg/abi/nvgpu/uvm.go)
- [pkg/sentry/devices/nvproxy/BUILD](pkg/sentry/devices/nvproxy/BUILD)
- [pkg/sentry/devices/nvproxy/frontend.go](pkg/sentry/devices/nvproxy/frontend.go)
- [pkg/sentry/devices/nvproxy/frontend_unsafe.go](pkg/sentry/devices/nvproxy/frontend_unsafe.go)
- [pkg/sentry/devices/nvproxy/nvproxy.go](pkg/sentry/devices/nvproxy/nvproxy.go)
- [pkg/sentry/devices/nvproxy/object.go](pkg/sentry/devices/nvproxy/object.go)
- [pkg/sentry/devices/nvproxy/save_restore.go](pkg/sentry/devices/nvproxy/save_restore.go)
- [pkg/sentry/devices/nvproxy/save_restore_unsafe.go](pkg/sentry/devices/nvproxy/save_restore_unsafe.go)
- [pkg/sentry/devices/nvproxy/seccomp_filters.go](pkg/sentry/devices/nvproxy/seccomp_filters.go)
- [pkg/sentry/devices/nvproxy/uvm.go](pkg/sentry/devices/nvproxy/uvm.go)
- [pkg/sentry/devices/nvproxy/uvm_unsafe.go](pkg/sentry/devices/nvproxy/uvm_unsafe.go)
- [pkg/sentry/devices/nvproxy/version.go](pkg/sentry/devices/nvproxy/version.go)
- [pkg/sentry/fsimpl/fsconfigfd/BUILD](pkg/sentry/fsimpl/fsconfigfd/BUILD)
- [pkg/sentry/fsimpl/fsconfigfd/fsconfigfd.go](pkg/sentry/fsimpl/fsconfigfd/fsconfigfd.go)
- [pkg/sentry/fsimpl/gofer/BUILD](pkg/sentry/fsimpl/gofer/BUILD)
- [pkg/sentry/fsimpl/gofer/directory.go](pkg/sentry/fsimpl/gofer/directory.go)
- [pkg/sentry/fsimpl/gofer/filesystem.go](pkg/sentry/fsimpl/gofer/filesystem.go)
- [pkg/sentry/fsimpl/gofer/gofer.go](pkg/sentry/fsimpl/gofer/gofer.go)
- [pkg/sentry/fsimpl/gofer/gofer_test.go](pkg/sentry/fsimpl/gofer/gofer_test.go)
- [pkg/sentry/fsimpl/gofer/handle.go](pkg/sentry/fsimpl/gofer/handle.go)
- [pkg/sentry/fsimpl/gofer/regular_file.go](pkg/sentry/fsimpl/gofer/regular_file.go)
- [pkg/sentry/fsimpl/gofer/revalidate.go](pkg/sentry/fsimpl/gofer/revalidate.go)
- [pkg/sentry/fsimpl/gofer/save_restore.go](pkg/sentry/fsimpl/gofer/save_restore.go)
- [pkg/sentry/fsimpl/gofer/special_file.go](pkg/sentry/fsimpl/gofer/special_file.go)
- [pkg/sentry/fsimpl/gofer/symlink.go](pkg/sentry/fsimpl/gofer/symlink.go)
- [pkg/sentry/fsimpl/kernfs/BUILD](pkg/sentry/fsimpl/kernfs/BUILD)
- [pkg/sentry/fsimpl/mountfd/BUILD](pkg/sentry/fsimpl/mountfd/BUILD)
- [pkg/sentry/fsimpl/mountfd/mountfd.go](pkg/sentry/fsimpl/mountfd/mountfd.go)
- [pkg/sentry/fsimpl/testutil/BUILD](pkg/sentry/fsimpl/testutil/BUILD)
- [pkg/sentry/fsimpl/testutil/kernel.go](pkg/sentry/fsimpl/testutil/kernel.go)
- [pkg/sentry/fsimpl/tmpfs/BUILD](pkg/sentry/fsimpl/tmpfs/BUILD)
- [pkg/sentry/fsimpl/tmpfs/device_file.go](pkg/sentry/fsimpl/tmpfs/device_file.go)
- [pkg/sentry/fsimpl/tmpfs/directory.go](pkg/sentry/fsimpl/tmpfs/directory.go)
- [pkg/sentry/fsimpl/tmpfs/filesystem.go](pkg/sentry/fsimpl/tmpfs/filesystem.go)
- [pkg/sentry/fsimpl/tmpfs/named_pipe.go](pkg/sentry/fsimpl/tmpfs/named_pipe.go)
- [pkg/sentry/fsimpl/tmpfs/regular_file.go](pkg/sentry/fsimpl/tmpfs/regular_file.go)
- [pkg/sentry/fsimpl/tmpfs/socket_file.go](pkg/sentry/fsimpl/tmpfs/socket_file.go)
- [pkg/sentry/fsimpl/tmpfs/symlink.go](pkg/sentry/fsimpl/tmpfs/symlink.go)
- [pkg/sentry/fsimpl/tmpfs/tar.go](pkg/sentry/fsimpl/tmpfs/tar.go)
- [pkg/sentry/fsimpl/tmpfs/tar_test.go](pkg/sentry/fsimpl/tmpfs/tar_test.go)
- [pkg/sentry/fsimpl/tmpfs/tmpfs.go](pkg/sentry/fsimpl/tmpfs/tmpfs.go)
- [pkg/sentry/fsimpl/tmpfs/tmpfs_test.go](pkg/sentry/fsimpl/tmpfs/tmpfs_test.go)
- [pkg/sentry/kernel/BUILD](pkg/sentry/kernel/BUILD)
- [pkg/sentry/kernel/kernel.go](pkg/sentry/kernel/kernel.go)
- [pkg/sentry/kernel/task.go](pkg/sentry/kernel/task.go)
- [pkg/sentry/kernel/task_clone.go](pkg/sentry/kernel/task_clone.go)
- [pkg/sentry/kernel/task_exec.go](pkg/sentry/kernel/task_exec.go)
- [pkg/sentry/kernel/task_exit.go](pkg/sentry/kernel/task_exit.go)
- [pkg/sentry/kernel/task_start.go](pkg/sentry/kernel/task_start.go)
- [pkg/sentry/kernel/thread_group.go](pkg/sentry/kernel/thread_group.go)
- [pkg/sentry/kernel/threads.go](pkg/sentry/kernel/threads.go)
- [pkg/sentry/platform/kvm/BUILD](pkg/sentry/platform/kvm/BUILD)
- [pkg/sentry/platform/kvm/address_space.go](pkg/sentry/platform/kvm/address_space.go)
- [pkg/sentry/platform/kvm/bluepill.go](pkg/sentry/platform/kvm/bluepill.go)
- [pkg/sentry/platform/kvm/bluepill_amd64.go](pkg/sentry/platform/kvm/bluepill_amd64.go)
- [pkg/sentry/platform/kvm/bluepill_amd64.s](pkg/sentry/platform/kvm/bluepill_amd64.s)
- [pkg/sentry/platform/kvm/bluepill_amd64_unsafe.go](pkg/sentry/platform/kvm/bluepill_amd64_unsafe.go)
- [pkg/sentry/platform/kvm/bluepill_arm64.go](pkg/sentry/platform/kvm/bluepill_arm64.go)
- [pkg/sentry/platform/kvm/bluepill_arm64.s](pkg/sentry/platform/kvm/bluepill_arm64.s)
- [pkg/sentry/platform/kvm/bluepill_arm64_unsafe.go](pkg/sentry/platform/kvm/bluepill_arm64_unsafe.go)
- [pkg/sentry/platform/kvm/bluepill_fault.go](pkg/sentry/platform/kvm/bluepill_fault.go)
- [pkg/sentry/platform/kvm/bluepill_unsafe.go](pkg/sentry/platform/kvm/bluepill_unsafe.go)
- [pkg/sentry/platform/kvm/kvm_const.go](pkg/sentry/platform/kvm/kvm_const.go)
- [pkg/sentry/platform/kvm/kvm_const_arm64.go](pkg/sentry/platform/kvm/kvm_const_arm64.go)
- [pkg/sentry/platform/kvm/kvm_test.go](pkg/sentry/platform/kvm/kvm_test.go)
- [pkg/sentry/platform/kvm/machine.go](pkg/sentry/platform/kvm/machine.go)
- [pkg/sentry/platform/kvm/machine_amd64.go](pkg/sentry/platform/kvm/machine_amd64.go)
- [pkg/sentry/platform/kvm/machine_amd64_unsafe.go](pkg/sentry/platform/kvm/machine_amd64_unsafe.go)
- [pkg/sentry/platform/kvm/machine_arm64.go](pkg/sentry/platform/kvm/machine_arm64.go)
- [pkg/sentry/platform/kvm/machine_arm64_unsafe.go](pkg/sentry/platform/kvm/machine_arm64_unsafe.go)
- [pkg/sentry/platform/kvm/machine_unsafe.go](pkg/sentry/platform/kvm/machine_unsafe.go)
- [pkg/sentry/platform/kvm/physical_map.go](pkg/sentry/platform/kvm/physical_map.go)
- [pkg/sentry/platform/kvm/physical_map_amd64.go](pkg/sentry/platform/kvm/physical_map_amd64.go)
- [pkg/sentry/platform/kvm/physical_map_arm64.go](pkg/sentry/platform/kvm/physical_map_arm64.go)
- [pkg/sentry/platform/systrap/BUILD](pkg/sentry/platform/systrap/BUILD)
- [pkg/sentry/platform/systrap/context_queue.go](pkg/sentry/platform/systrap/context_queue.go)
- [pkg/sentry/platform/systrap/metrics.go](pkg/sentry/platform/systrap/metrics.go)
- [pkg/sentry/platform/systrap/shared_context.go](pkg/sentry/platform/systrap/shared_context.go)
- [pkg/sentry/platform/systrap/stub_unsafe.go](pkg/sentry/platform/systrap/stub_unsafe.go)
- [pkg/sentry/platform/systrap/subprocess.go](pkg/sentry/platform/systrap/subprocess.go)
- [pkg/sentry/platform/systrap/subprocess_amd64.go](pkg/sentry/platform/systrap/subprocess_amd64.go)
- [pkg/sentry/platform/systrap/subprocess_arm64.go](pkg/sentry/platform/systrap/subprocess_arm64.go)
- [pkg/sentry/platform/systrap/subprocess_unsafe.go](pkg/sentry/platform/systrap/subprocess_unsafe.go)
- [pkg/sentry/platform/systrap/sysmsg/BUILD](pkg/sentry/platform/systrap/sysmsg/BUILD)
- [pkg/sentry/platform/systrap/sysmsg/sighandler_amd64.c](pkg/sentry/platform/systrap/sysmsg/sighandler_amd64.c)
- [pkg/sentry/platform/systrap/sysmsg/sighandler_arm64.c](pkg/sentry/platform/systrap/sysmsg/sighandler_arm64.c)
- [pkg/sentry/platform/systrap/sysmsg/syshandler_amd64.S](pkg/sentry/platform/systrap/sysmsg/syshandler_amd64.S)
- [pkg/sentry/platform/systrap/sysmsg/sysmsg.go](pkg/sentry/platform/systrap/sysmsg/sysmsg.go)
- [pkg/sentry/platform/systrap/sysmsg/sysmsg.h](pkg/sentry/platform/systrap/sysmsg/sysmsg.h)
- [pkg/sentry/platform/systrap/sysmsg/sysmsg_amd64.go](pkg/sentry/platform/systrap/sysmsg/sysmsg_amd64.go)
- [pkg/sentry/platform/systrap/sysmsg/sysmsg_arm64.go](pkg/sentry/platform/systrap/sysmsg/sysmsg_arm64.go)
- [pkg/sentry/platform/systrap/sysmsg/sysmsg_lib.c](pkg/sentry/platform/systrap/sysmsg/sysmsg_lib.c)
- [pkg/sentry/platform/systrap/sysmsg/sysmsg_offsets.h](pkg/sentry/platform/systrap/sysmsg/sysmsg_offsets.h)
- [pkg/sentry/platform/systrap/sysmsg/sysmsg_offsets_amd64.h](pkg/sentry/platform/systrap/sysmsg/sysmsg_offsets_amd64.h)
- [pkg/sentry/platform/systrap/sysmsg/sysmsg_unsafe.go](pkg/sentry/platform/systrap/sysmsg/sysmsg_unsafe.go)
- [pkg/sentry/platform/systrap/sysmsg_thread.go](pkg/sentry/platform/systrap/sysmsg_thread.go)
- [pkg/sentry/platform/systrap/sysmsg_thread_unsafe.go](pkg/sentry/platform/systrap/sysmsg_thread_unsafe.go)
- [pkg/sentry/platform/systrap/systrap.go](pkg/sentry/platform/systrap/systrap.go)
- [pkg/sentry/socket/netstack/netstack.go](pkg/sentry/socket/netstack/netstack.go)
- [pkg/sentry/syscalls/linux/BUILD](pkg/sentry/syscalls/linux/BUILD)
- [pkg/sentry/syscalls/linux/linux64.go](pkg/sentry/syscalls/linux/linux64.go)
- [pkg/sentry/syscalls/linux/sys_inotify.go](pkg/sentry/syscalls/linux/sys_inotify.go)
- [pkg/sentry/syscalls/linux/sys_mount.go](pkg/sentry/syscalls/linux/sys_mount.go)
- [pkg/sentry/syscalls/linux/sys_mount_fd.go](pkg/sentry/syscalls/linux/sys_mount_fd.go)
- [pkg/sentry/vfs/BUILD](pkg/sentry/vfs/BUILD)
- [pkg/sentry/vfs/anonfs.go](pkg/sentry/vfs/anonfs.go)
- [pkg/sentry/vfs/dentry.go](pkg/sentry/vfs/dentry.go)
- [pkg/sentry/vfs/file_description.go](pkg/sentry/vfs/file_description.go)
- [pkg/sentry/vfs/file_description_impl_util.go](pkg/sentry/vfs/file_description_impl_util.go)
- [pkg/sentry/vfs/file_description_impl_util_test.go](pkg/sentry/vfs/file_description_impl_util_test.go)
- [pkg/sentry/vfs/filesystem.go](pkg/sentry/vfs/filesystem.go)
- [pkg/sentry/vfs/filesystem_impl_util.go](pkg/sentry/vfs/filesystem_impl_util.go)
- [pkg/sentry/vfs/mount.go](pkg/sentry/vfs/mount.go)
- [pkg/sentry/vfs/namespace.go](pkg/sentry/vfs/namespace.go)
- [pkg/sentry/vfs/options.go](pkg/sentry/vfs/options.go)
- [pkg/sentry/vfs/pathname.go](pkg/sentry/vfs/pathname.go)
- [pkg/sentry/vfs/propagation.go](pkg/sentry/vfs/propagation.go)
- [pkg/sentry/vfs/resolving_path.go](pkg/sentry/vfs/resolving_path.go)
- [pkg/sentry/vfs/vfs.go](pkg/sentry/vfs/vfs.go)
- [pkg/tcpip/checker/checker.go](pkg/tcpip/checker/checker.go)
- [pkg/tcpip/network/arp/arp.go](pkg/tcpip/network/arp/arp.go)
- [pkg/tcpip/network/arp/arp_test.go](pkg/tcpip/network/arp/arp_test.go)
- [pkg/tcpip/network/ip_test.go](pkg/tcpip/network/ip_test.go)
- [pkg/tcpip/network/ipv4/BUILD](pkg/tcpip/network/ipv4/BUILD)
- [pkg/tcpip/network/ipv4/icmp.go](pkg/tcpip/network/ipv4/icmp.go)
- [pkg/tcpip/network/ipv4/ipv4.go](pkg/tcpip/network/ipv4/ipv4.go)
- [pkg/tcpip/network/ipv4/ipv4_test.go](pkg/tcpip/network/ipv4/ipv4_test.go)
- [pkg/tcpip/network/ipv6/BUILD](pkg/tcpip/network/ipv6/BUILD)
- [pkg/tcpip/network/ipv6/icmp.go](pkg/tcpip/network/ipv6/icmp.go)
- [pkg/tcpip/network/ipv6/icmp_test.go](pkg/tcpip/network/ipv6/icmp_test.go)
- [pkg/tcpip/network/ipv6/ipv6.go](pkg/tcpip/network/ipv6/ipv6.go)
- [pkg/tcpip/network/ipv6/ipv6_test.go](pkg/tcpip/network/ipv6/ipv6_test.go)
- [pkg/tcpip/network/ipv6/ndp.go](pkg/tcpip/network/ipv6/ndp.go)
- [pkg/tcpip/network/ipv6/ndp_test.go](pkg/tcpip/network/ipv6/ndp_test.go)
- [pkg/tcpip/socketops.go](pkg/tcpip/socketops.go)
- [pkg/tcpip/stack/ndp_test.go](pkg/tcpip/stack/ndp_test.go)
- [pkg/tcpip/stack/nic.go](pkg/tcpip/stack/nic.go)
- [pkg/tcpip/stack/registration.go](pkg/tcpip/stack/registration.go)
- [pkg/tcpip/stack/route.go](pkg/tcpip/stack/route.go)
- [pkg/tcpip/stack/stack.go](pkg/tcpip/stack/stack.go)
- [pkg/tcpip/stack/stack_test.go](pkg/tcpip/stack/stack_test.go)
- [pkg/tcpip/stack/transport_test.go](pkg/tcpip/stack/transport_test.go)
- [pkg/tcpip/tcpip.go](pkg/tcpip/tcpip.go)
- [pkg/tcpip/transport/icmp/endpoint.go](pkg/tcpip/transport/icmp/endpoint.go)
- [pkg/tcpip/transport/packet/endpoint.go](pkg/tcpip/transport/packet/endpoint.go)
- [pkg/tcpip/transport/raw/endpoint.go](pkg/tcpip/transport/raw/endpoint.go)
- [pkg/tcpip/transport/tcp/BUILD](pkg/tcpip/transport/tcp/BUILD)
- [pkg/tcpip/transport/tcp/accept.go](pkg/tcpip/transport/tcp/accept.go)
- [pkg/tcpip/transport/tcp/connect.go](pkg/tcpip/transport/tcp/connect.go)
- [pkg/tcpip/transport/tcp/dispatcher.go](pkg/tcpip/transport/tcp/dispatcher.go)
- [pkg/tcpip/transport/tcp/endpoint.go](pkg/tcpip/transport/tcp/endpoint.go)
- [pkg/tcpip/transport/tcp/endpoint_state.go](pkg/tcpip/transport/tcp/endpoint_state.go)
- [pkg/tcpip/transport/tcp/forwarder.go](pkg/tcpip/transport/tcp/forwarder.go)
- [pkg/tcpip/transport/tcp/protocol.go](pkg/tcpip/transport/tcp/protocol.go)
- [pkg/tcpip/transport/tcp/rack.go](pkg/tcpip/transport/tcp/rack.go)
- [pkg/tcpip/transport/tcp/rcv.go](pkg/tcpip/transport/tcp/rcv.go)
- [pkg/tcpip/transport/tcp/segment.go](pkg/tcpip/transport/tcp/segment.go)
- [pkg/tcpip/transport/tcp/snd.go](pkg/tcpip/transport/tcp/snd.go)
- [pkg/tcpip/transport/tcp/test/e2e/tcp_test.go](pkg/tcpip/transport/tcp/test/e2e/tcp_test.go)
- [pkg/tcpip/transport/tcp/testing/context/context.go](pkg/tcpip/transport/tcp/testing/context/context.go)
- [pkg/tcpip/transport/udp/endpoint.go](pkg/tcpip/transport/udp/endpoint.go)
- [pkg/tcpip/transport/udp/udp_test.go](pkg/tcpip/transport/udp/udp_test.go)
- [runsc/boot/BUILD](runsc/boot/BUILD)
- [runsc/boot/controller.go](runsc/boot/controller.go)
- [runsc/boot/loader.go](runsc/boot/loader.go)
- [runsc/boot/loader_test.go](runsc/boot/loader_test.go)
- [runsc/boot/nvproxy.go](runsc/boot/nvproxy.go)
- [runsc/boot/restore.go](runsc/boot/restore.go)
- [runsc/boot/vfs.go](runsc/boot/vfs.go)
- [runsc/cmd/BUILD](runsc/cmd/BUILD)
- [runsc/cmd/boot.go](runsc/cmd/boot.go)
- [runsc/cmd/gofer.go](runsc/cmd/gofer.go)
- [runsc/config/config.go](runsc/config/config.go)
- [runsc/config/config_test.go](runsc/config/config_test.go)
- [runsc/config/flags.go](runsc/config/flags.go)
- [runsc/container/BUILD](runsc/container/BUILD)
- [runsc/container/console_test.go](runsc/container/console_test.go)
- [runsc/container/container.go](runsc/container/container.go)
- [runsc/container/container_test.go](runsc/container/container_test.go)
- [runsc/container/multi_container_test.go](runsc/container/multi_container_test.go)
- [runsc/container/shared_volume_test.go](runsc/container/shared_volume_test.go)
- [runsc/sandbox/BUILD](runsc/sandbox/BUILD)
- [runsc/sandbox/sandbox.go](runsc/sandbox/sandbox.go)
- [runsc/specutils/BUILD](runsc/specutils/BUILD)
- [runsc/specutils/specutils.go](runsc/specutils/specutils.go)
- [runsc/specutils/specutils_test.go](runsc/specutils/specutils_test.go)
- [test/runner/BUILD](test/runner/BUILD)
- [test/runner/defs.bzl](test/runner/defs.bzl)
- [test/runner/main.go](test/runner/main.go)
- [test/syscalls/BUILD](test/syscalls/BUILD)
- [test/syscalls/linux/BUILD](test/syscalls/linux/BUILD)
- [test/syscalls/linux/mount.cc](test/syscalls/linux/mount.cc)
- [test/syscalls/linux/mount_fd.cc](test/syscalls/linux/mount_fd.cc)
- [test/syscalls/linux/unlink.cc](test/syscalls/linux/unlink.cc)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the gVisor repository. It is intended to help onboarding engineers navigate the architectural layers of the system.

## Core Architectural Components

### Sentry
The **Sentry** is the heart of gVisor. It is a user-space kernel that emulates the Linux kernel ABI. It handles system calls, manages memory, and implements process lifecycles.
*   **Implementation**: Defined primarily in `pkg/sentry/kernel` [pkg/sentry/kernel/kernel.go:149-160]().
*   **Data Flow**: Intercepts application system calls and translates them into operations against the Sentry's internal state or host resources.

### Loader
The **Loader** is responsible for booting the Sentry and starting the initial container process. It sets up the environment, loads the ELF binary, and configures the stack.
*   **Implementation**: `runsc/boot/loader.go` [runsc/boot/loader.go:16-17]().
*   **Key Function**: `Loader.Run()` initializes the kernel and starts the application [runsc/boot/loader.go:15-16]().

### Gofer
A **Gofer** is a helper process that provides filesystem access to the Sentry. Because the Sentry is sandboxed and cannot open host files directly, it communicates with a Gofer via a protocol (9P or Lisafs) to perform file operations.
*   **Implementation**: `pkg/sentry/fsimpl/gofer` [pkg/sentry/fsimpl/gofer/gofer.go:15-16]().
*   **Security**: The Gofer runs in a separate isolation domain, often with restricted permissions to only the container's rootfs.

---

## Domain Concepts

### Sandbox
In gVisor, a **Sandbox** represents an isolation boundary. It typically corresponds to a single Sentry instance and can contain one or more containers (e.g., a Kubernetes Pod).
*   **Code Entity**: `Sandbox` struct in `runsc/sandbox/sandbox.go` [runsc/sandbox/sandbox.go:154-160]().
*   **Lifecycle**: Managed by the `runsc` command-line tool.

### Platform
The **Platform** is the abstraction layer that allows the Sentry to execute sandboxed code. It provides mechanisms for memory mapping and CPU execution interception.
*   **Implementations**: `ptrace`, `KVM`, and `systrap` [runsc/boot/loader.go:55-56]().
*   **Code Entity**: `platform.Platform` interface [pkg/sentry/kernel/kernel.go:168-168]().

### Netstack
**Netstack** is gVisor's user-space networking stack, written in Go. It provides a complete implementation of TCP, UDP, IP, and other protocols, allowing sandboxed applications to have network connectivity without direct host socket access.
*   **Implementation**: `pkg/tcpip/stack` [pkg/tcpip/stack/stack.go:74-80]().
*   **Key Entity**: `stack.Stack` [pkg/tcpip/stack/stack.go:74-74]().

### nvproxy
**nvproxy** is a proxying layer for NVIDIA GPU drivers. It intercepts `ioctl` calls to `/dev/nvidia*` and `/dev/nvidia-uvm` to ensure safety and ABI compatibility between the sandboxed application and the host driver.
*   **Implementation**: `pkg/sentry/devices/nvproxy` [pkg/sentry/devices/nvproxy/version.go:91-98]().
*   **ABI Mapping**: Maps specific driver versions to supported ioctls [pkg/sentry/devices/nvproxy/version.go:133-134]().

---

## System Interaction Diagram

The following diagram illustrates how high-level concepts map to specific code entities and their interactions during a system call.

**System Call Interception Flow**
```mermaid
graph TD
    subgraph "Application Space"
        "App[Application]" -- "SYSCALL" --> "Platform[platform.Platform]"
    end

    subgraph "Sentry Kernel (pkg/sentry/kernel)"
        "Platform" -- "Intercept" --> "Task[kernel.Task]"
        "Task" -- "Dispatch" --> "SyscallTable[kernel.SyscallTable]"
        "SyscallTable" -- "Execute" --> "VFS[vfs.VirtualFilesystem]"
    end

    subgraph "Filesystem Access (pkg/sentry/fsimpl)"
        "VFS" -- "Read/Write" --> "GoferClient[gofer.filesystem]"
        "GoferClient" -- "Lisafs/9P" --> "GoferProcess[runsc/cmd/gofer]"
    end

    subgraph "Networking (pkg/tcpip/stack)"
        "SyscallTable" -- "SocketOps" --> "Netstack[stack.Stack]"
        "Netstack" -- "PacketOut" --> "NIC[stack.nic]"
    end
```
**Sources**: [pkg/sentry/kernel/kernel.go:15-35](), [runsc/boot/loader.go:42-64](), [pkg/tcpip/stack/stack.go:74-90](), [pkg/sentry/fsimpl/gofer/gofer.go:15-20]().

---

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Dentry** | A directory entry in the VFS layer representing a file or directory. | `pkg/sentry/vfs/dentry.go` |
| **FD** | File Descriptor. In gVisor, this can refer to a host FD or a sandboxed application FD. | `pkg/fd/fd.go` |
| **Lisafs** | A high-performance file system protocol used for Sentry-to-Gofer communication. | `pkg/lisafs/lisafs.go` |
| **NIC** | Network Interface Card. Represents a logical network interface in Netstack. | [pkg/tcpip/stack/nic.go:41-45]() |
| **PID** | Process ID. The Sentry maintains its own internal PID namespace. | [runsc/sandbox/sandbox.go:116-128]() |
| **S/R** | Save/Restore. Refers to the mechanism for checkpointing and resuming a sandbox. | [runsc/boot/loader.go:172-188]() |
| **UDS** | Unix Domain Socket. Used for control communication between `runsc` and the sandbox. | [runsc/sandbox/sandbox.go:93-98]() |
| **VFS** | Virtual File System. The abstraction layer for all filesystem operations. | [pkg/sentry/kernel/kernel.go:83-83]() |

---

## Networking Entity Mapping

This diagram bridges the natural language networking concepts to the specific code structs used in the `netstack` implementation.

**Networking Code Entity Mapping**
```mermaid
graph LR
    subgraph "Logical Concept"
        "NetStack[Networking Stack]"
        "Interface[Network Interface]"
        "Protocol[IP Protocol]"
        "Endpoint[Addressable Point]"
    end

    subgraph "Code Entity Space"
        "NetStack" --- "StackStruct[stack.Stack]"
        "Interface" --- "NICStruct[stack.nic]"
        "Protocol" --- "IPv4Struct[ipv4.protocol]"
        "Protocol" --- "IPv6Struct[ipv6.protocol]"
        "Endpoint" --- "IPv4EP[ipv4.endpoint]"
        "Endpoint" --- "IPv6EP[ipv6.endpoint]"
    end

    "StackStruct" --> "NICStruct"
    "NICStruct" --> "IPv4EP"
    "NICStruct" --> "IPv6EP"
    "IPv4EP" --> "IPv4Struct"
    "IPv6EP" --> "IPv6Struct"
```
**Sources**: [pkg/tcpip/stack/stack.go:74-100](), [pkg/tcpip/stack/nic.go:41-50](), [pkg/tcpip/network/ipv4/ipv4.go:1-50](), [pkg/tcpip/network/ipv6/ipv6.go:1-50]().

---

## Container States

 gVisor containers follow a state machine similar to OCI-compliant runtimes, managed within the `Loader`.

*   **Creating**: The container is being initialized but the init process has not started [runsc/boot/loader.go:106-108]().
*   **Running**: The init process is active [runsc/boot/loader.go:109-110]().
*   **Stopped**: The init process has exited and resources are being cleaned up [runsc/boot/loader.go:111-112]().

**Sources**: [runsc/boot/loader.go:103-113](), [runsc/container/container.go:117-118]().