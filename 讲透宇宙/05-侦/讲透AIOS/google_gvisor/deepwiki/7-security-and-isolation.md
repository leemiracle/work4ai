<!-- source: DeepWiki mcp.deepwiki.com · repo google/gvisor · page 7 Security and Isolation · fetched 2026-11-16 -->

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

