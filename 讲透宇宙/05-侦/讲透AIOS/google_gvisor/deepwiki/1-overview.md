<!-- source: DeepWiki mcp.deepwiki.com · repo google/gvisor · page 1 Overview · fetched 2026-11-16 -->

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

