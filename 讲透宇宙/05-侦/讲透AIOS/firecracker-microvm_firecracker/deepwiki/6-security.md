<!-- source: DeepWiki mcp.deepwiki.com · repo firecracker-microvm/firecracker · page 6 Security · fetched 2026-11-16 -->

# Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [FAQ.md](FAQ.md)
- [README.md](README.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/jailer.md](docs/jailer.md)
- [docs/kernel-policy.md](docs/kernel-policy.md)
- [docs/network-setup.md](docs/network-setup.md)
- [docs/rootfs-and-kernel-setup.md](docs/rootfs-and-kernel-setup.md)
- [docs/snapshotting/snapshot-support.md](docs/snapshotting/snapshot-support.md)
- [src/jailer/src/cgroup.rs](src/jailer/src/cgroup.rs)
- [src/jailer/src/chroot.rs](src/jailer/src/chroot.rs)
- [src/jailer/src/env.rs](src/jailer/src/env.rs)
- [src/jailer/src/main.rs](src/jailer/src/main.rs)
- [src/jailer/src/resource_limits.rs](src/jailer/src/resource_limits.rs)
- [src/utils/src/arg_parser.rs](src/utils/src/arg_parser.rs)
- [src/utils/src/time.rs](src/utils/src/time.rs)
- [src/utils/src/validators.rs](src/utils/src/validators.rs)

</details>



## Purpose and Scope

This document provides an overview of Firecracker's comprehensive security model and isolation mechanisms. It covers the architectural components that implement security boundaries, process isolation, resource controls, and attack surface reduction. Firecracker is purpose-built for multi-tenant workloads, combining the security of hardware virtualization with the speed of containers [README.md:7-19]().

For detailed implementation of process isolation and sandboxing, see [Jailer](#6.1). For the layered security model and trust boundaries, see [Security Architecture and Threat Model](#6.2). For system call filtering policies, see [Seccomp Filtering](#6.3). For resource exhaustion prevention, see [Rate Limiting and Resource Control](#6.4).

## Security Architecture Overview

Firecracker implements a multi-layered security model centered around the `jailer` binary, which provides comprehensive isolation for the Firecracker VMM process. The security architecture combines several Linux security primitives—including cgroups, namespaces, and seccomp—to create strong isolation boundaries before executing the `firecracker` binary [docs/jailer.md:109-155]().

**Diagram: Multi-Layer Security Architecture**

```mermaid
graph TB
    subgraph HOST["Host Environment"]
        HOST_KERNEL["Linux Kernel<br/>KVM, cgroups, namespaces, seccomp"]
    end
    
    subgraph JAILER_PROC["jailer binary"]
        JAILER_MAIN["main() in src/jailer/src/main.rs"]
        ENV_STRUCT["Env struct in src/jailer/src/env.rs"]
        ENV_RUN["Env::run()"]
    end
    
    subgraph ISOLATION["Isolation Layer"]
        CHROOT_MOD["chroot() / pivot_root()<br/>src/jailer/src/chroot.rs"]
        CGROUP_MOD["CgroupConfiguration<br/>src/jailer/src/cgroup.rs"]
        RLIMITS_MOD["ResourceLimits::install()<br/>src/jailer/src/resource_limits.rs"]
        NETNS_JOIN["Env::join_netns()<br/>CLONE_NEWNET"]
    end
    
    subgraph FC_PROC["firecracker binary"]
        FC_BIN["firecracker process<br/>uid/gid dropped"]
        SECCOMP_FILTERS["apply_filter()<br/>src/vmm/src/seccomp.rs"]
    end
    
    subgraph DEVICES["Device Nodes"]
        DEV_KVM["/dev/kvm"]
        DEV_TUN["/dev/net/tun"]
    end
    
    subgraph GUEST["Guest VM"]
        GUEST_OS["Guest OS<br/>isolated via KVM"]
    end
    
    JAILER_MAIN --> ENV_STRUCT
    ENV_STRUCT --> ENV_RUN
    ENV_RUN --> CHROOT_MOD
    ENV_RUN --> CGROUP_MOD
    ENV_RUN --> RLIMITS_MOD
    ENV_RUN --> NETNS_JOIN
    ENV_RUN --> FC_BIN
    
    FC_BIN --> SECCOMP_FILTERS
    SECCOMP_FILTERS --> GUEST_OS
    
    HOST_KERNEL -.->|enforces| CHROOT_MOD
    HOST_KERNEL -.->|enforces| CGROUP_MOD
    HOST_KERNEL -.->|enforces| SECCOMP_FILTERS
```

Sources: [docs/jailer.md:109-155](), [README.md:125-132](), [src/jailer/src/env.rs:158-170]()

## Key Security Components

### Jailer Process Isolation

The `jailer` binary serves as the primary security enforcement mechanism. It sets up a restricted environment before `exec`-ing the Firecracker VMM [docs/jailer.md:5-9](). It enforces a strict folder hierarchy, drops privileges to a dedicated non-privileged UID/GID, and ensures that only necessary device nodes (like `/dev/kvm` and `/dev/net/tun`) are available within the jail [src/jailer/src/env.rs:30-48]().

**Diagram: Jailer Execution Flow and Code Entities**

```mermaid
flowchart TB
    START["main() in src/jailer/src/main.rs"]
    ENV_NEW["Env::new() in src/jailer/src/env.rs"]
    
    subgraph ENV_RUN_DETAILS["Env::run() Logic"]
        INSTALL_RLIMITS["ResourceLimits::install()<br/>src/jailer/src/resource_limits.rs"]
        SETUP_CGROUPS["CgroupConfigurationBuilder::new()<br/>src/jailer/src/cgroup.rs"]
        CHROOT_CALL["chroot() in src/jailer/src/chroot.rs"]
        EXEC_CMD["Command::exec()<br/>Drop privileges"]
    end
    
    START --> ENV_NEW
    ENV_NEW --> ENV_RUN_DETAILS
```

For detailed information on the jailer's implementation, including the TOCTOU race fix for aarch64 CPU cache files [CHANGELOG.md:82-84](), see [Jailer](#6.1).

Sources: [docs/jailer.md:109-155](), [src/jailer/src/main.rs:159-175](), [src/jailer/src/env.rs:158-170]()

### System Call Filtering (Seccomp)

Firecracker uses advanced, thread-specific seccomp-bpf filters to minimize the host attack surface [README.md:128-128](). Filters are applied to the API thread, the VMM thread, and each vCPU thread independently. This ensures that if one thread is compromised, its ability to interact with the host kernel is strictly limited to the required minimum.

**Table: Seccomp Thread Categories**

| Thread Category | Responsibility |
| :--- | :--- |
| **API Thread** | Handles RESTful HTTP requests via Unix Socket [README.md:93-96](). |
| **VMM Thread** | Manages device emulation, metrics, and event handling. |
| **vCPU Thread** | Executes guest code via KVM; considered untrusted [FAQ.md:104-107](). |

For details on how filters are generated and applied via the `seccompiler` tool, see [Seccomp Filtering](#6.3).

Sources: [README.md:128-128](), [src/firecracker/src/main.rs:1-20](), [Cargo.toml:12-12]()

### Resource Controls and Rate Limiting

To prevent Denial of Service (DoS) attacks and ensure fair resource sharing, Firecracker implements:

1.  **Cgroups**: The jailer places the process into `cgroup v1` or `v2` hierarchies to bound memory and CPU usage [docs/jailer.md:39-51]().
2.  **Resource Limits**: Enforced via `setrlimit`, including `fsize` (maximum file size) and `no-file` (maximum file descriptors) [src/jailer/src/resource_limits.rs:1-20]().
3.  **VirtIO Rate Limiters**: Implemented using a token bucket algorithm to throttle bandwidth and operations for Net, Block, Pmem, and Serial devices [README.md:110-111]().
4.  **Logging Throttling**: Supports per-callsite rate limiting for log messages to prevent log-induced resource exhaustion [CHANGELOG.md:15-19]().

For documentation on rate limiter configuration, see [Rate Limiting and Resource Control](#6.4).

Sources: [docs/jailer.md:79-93](), [src/jailer/src/cgroup.rs:134-152](), [CHANGELOG.md:107-115]()

## Security Boundaries

Firecracker identifies critical trust boundaries in its threat model:

*   **Guest-to-VMM**: The primary boundary. Firecracker minimizes guest-facing functionality (only ~6 emulated devices) to reduce attack surface [FAQ.md:53-66]().
*   **VMM-to-Host**: The secondary boundary. The VMM is restricted by the jailer's sandbox and seccomp filters.
*   **Snapshot Integrity**: Firecracker performs basic sanity checks (64-bit CRC) on VM state files but assumes the host environment and snapshot files are trusted [docs/snapshotting/snapshot-support.md:93-108]().

For a deep dive into the threat containment model, see [Security Architecture and Threat Model](#6.2).

Sources: [FAQ.md:53-66](), [docs/snapshotting/snapshot-support.md:93-108](), [README.md:21-31]()

---

