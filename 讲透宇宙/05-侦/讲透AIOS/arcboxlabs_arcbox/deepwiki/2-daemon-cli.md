<!-- source: DeepWiki mcp.deepwiki.com · repo arcboxlabs/arcbox · page 2 Daemon & CLI · fetched 2026-11-16 -->

# Daemon & CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/arcbox-cli/Cargo.toml](app/arcbox-cli/Cargo.toml)
- [app/arcbox-cli/src/commands/daemon.rs](app/arcbox-cli/src/commands/daemon.rs)
- [app/arcbox-cli/src/commands/disk.rs](app/arcbox-cli/src/commands/disk.rs)
- [app/arcbox-cli/src/commands/docker.rs](app/arcbox-cli/src/commands/docker.rs)
- [app/arcbox-cli/src/commands/internal.rs](app/arcbox-cli/src/commands/internal.rs)
- [app/arcbox-cli/src/commands/mod.rs](app/arcbox-cli/src/commands/mod.rs)
- [app/arcbox-cli/src/commands/setup.rs](app/arcbox-cli/src/commands/setup.rs)
- [app/arcbox-cli/src/commands/symlink.rs](app/arcbox-cli/src/commands/symlink.rs)
- [app/arcbox-cli/src/commands/top.rs](app/arcbox-cli/src/commands/top.rs)
- [app/arcbox-cli/src/main.rs](app/arcbox-cli/src/main.rs)
- [app/arcbox-core/src/config.rs](app/arcbox-core/src/config.rs)
- [app/arcbox-daemon/Cargo.toml](app/arcbox-daemon/Cargo.toml)
- [app/arcbox-daemon/src/context.rs](app/arcbox-daemon/src/context.rs)
- [app/arcbox-daemon/src/main.rs](app/arcbox-daemon/src/main.rs)
- [app/arcbox-daemon/src/self_setup/cli_tools.rs](app/arcbox-daemon/src/self_setup/cli_tools.rs)
- [app/arcbox-daemon/src/shutdown.rs](app/arcbox-daemon/src/shutdown.rs)
- [app/arcbox-daemon/src/startup/assets.rs](app/arcbox-daemon/src/startup/assets.rs)
- [app/arcbox-daemon/src/startup/lock.rs](app/arcbox-daemon/src/startup/lock.rs)
- [app/arcbox-daemon/src/startup/mod.rs](app/arcbox-daemon/src/startup/mod.rs)
- [app/arcbox-daemon/src/startup/pipeline.rs](app/arcbox-daemon/src/startup/pipeline.rs)
- [app/arcbox-daemon/src/startup/resource_cleanup.rs](app/arcbox-daemon/src/startup/resource_cleanup.rs)
- [docs/daemon-lifecycle.md](docs/daemon-lifecycle.md)

</details>



The ArcBox host-side architecture is comprised of two primary components: the `arcbox-daemon`, which orchestrates the virtualization and networking stack, and `abctl`, the unified command-line interface for user interaction. These components communicate over a gRPC API layer to manage the lifecycle of machines, sandboxes, and Docker integrations.

## Components Overview

The following diagram illustrates the relationship between the user-facing CLI, the background daemon, and the privileged helper.

### Host Component Architecture
```mermaid
graph TD
    subgraph "User_Space"
        [abctl_CLI] -- "gRPC (Unix Socket)" --> [arcbox-daemon_Process]
        [Docker-CLI] -- "HTTP (Unix Socket)" --> [arcbox-daemon_Process]
    end

    subgraph "Daemon_Process"
        [arcbox-daemon_Process] --> [arcbox_api::MachineServiceImpl]
        [arcbox-daemon_Process] --> [arcbox_docker::DockerApiServer]
        [arcbox-daemon_Process] --> [arcbox_core::Runtime]
    end

    subgraph "Privileged_Execution"
        [arcbox-daemon_Process] -- "tarpc (Unix Socket)" --> [arcbox-helper_Daemon]
        [arcbox-helper_Daemon] --> [Route/DNS/Symlink_Mutations]
    end

    style [arcbox-daemon_Process] stroke-width:2px
```
**Sources:** [app/arcbox-daemon/src/main.rs:134-161](), [app/arcbox-cli/src/main.rs:68-95](), [app/arcbox-daemon/src/startup/pipeline.rs:68-80]()

---

## arcbox-daemon: The Orchestrator

The `arcbox-daemon` is a long-running background process responsible for the entire ArcBox runtime. It manages the Virtualization.framework VM, provides the Docker-compatible API socket, and handles DNS/networking reconciliation.

### Startup Lifecycle
The daemon follows a strict multi-phase startup sequence implemented as a typed pipeline in `startup::pipeline` [app/arcbox-daemon/src/startup/pipeline.rs:1-30]().

1.  **Early Init (`init_early`):** Resolves the `HostLayout`, initializes directories, and prepares the `EarlyContext` [app/arcbox-daemon/src/startup/mod.rs:37-87]().
2.  **Lock Acquisition (`acquire_lock`):** Acquires an exclusive `flock` on `daemon.lock` via `DaemonLock` to prevent concurrent instances and terminate stale processes [app/arcbox-daemon/src/startup/mod.rs:96-124]().
3.  **Control Plane (`start_control_plane`):** Starts the gRPC server so clients can observe the `SetupState` phase progression [app/arcbox-daemon/src/startup/pipeline.rs:69-80]().
4.  **Resource Cleanup (`wait_for_resources`):** On macOS, ensures orphaned Virtualization.framework XPC helpers from previous crashes have released disk images like `docker.img` [app/arcbox-daemon/src/startup/mod.rs:141-180]().
5.  **Asset Preparation (`prepare_assets`):** Reconciles bundle-provided binaries with downloaded boot assets (kernel, rootfs) [app/arcbox-daemon/src/startup/assets.rs:40-61]().
6.  **Runtime Boot (`boot_runtime`):** Initializes the `arcbox_core::Runtime` and starts the primary Linux VM [app/arcbox-daemon/src/startup/pipeline.rs:125-132]().
7.  **Service Start (`start_runtime_services`):** Finalizes networking, mounts NFS exports, and opens the Docker API socket [app/arcbox-daemon/src/startup/pipeline.rs:143-158]().

For a deep dive into the state machine and recovery logic, see [arcbox-daemon: Lifecycle & Startup](#2.1).

**Sources:** [app/arcbox-daemon/src/main.rs:163-181](), [app/arcbox-daemon/src/startup/pipeline.rs:32-202](), [app/arcbox-daemon/src/startup/mod.rs:1-124]()

---

## abctl: Command-Line Interface

`abctl` (ArcBox Control) is the primary entry point for users. It is a multi-call binary that handles everything from daemon management to Kubernetes orchestration. It uses `clap` for command parsing and `tonic` for gRPC communication [app/arcbox-cli/src/commands/mod.rs:72-115]().

### Key Subcommands
| Command | Description |
| :--- | :--- |
| `daemon` | Controls the background process: `start`, `stop`, and `status` [app/arcbox-cli/src/commands/daemon.rs:75-80](). |
| `machine` | Lifecycle management for the primary Linux VM [app/arcbox-cli/src/commands/mod.rs:118](). |
| `sandbox` | Firecracker-based microVM management [app/arcbox-cli/src/commands/mod.rs:131](). |
| `docker` | Manages Docker CLI context and tool integration [app/arcbox-cli/src/commands/mod.rs:135](). |
| `setup` | Installs shell integration (PATH, completions, profile) [app/arcbox-cli/src/commands/setup.rs:17-29](). |
| `migrate` | Imports workloads from Docker Desktop or OrbStack [app/arcbox-cli/src/commands/mod.rs:127](). |
| `system` | Configures the hypervisor backend (VZ vs HV) [app/arcbox-cli/src/commands/mod.rs:141](). |

For detailed command usage and shell integration mechanics, see [abctl: Command-Line Interface](#2.2).

**Sources:** [app/arcbox-cli/src/main.rs:68-95](), [app/arcbox-cli/src/commands/mod.rs:115-194](), [app/arcbox-cli/src/commands/daemon.rs:25-72]()

---

## arcbox-helper: Privileged Operations

The `arcbox-helper` is a privileged daemon that performs system-level mutations that `arcbox-daemon` cannot do as a standard user. It is typically installed via `abctl _install` [app/arcbox-cli/src/commands/mod.rs:175-177]().

### Responsibilities
*   **Networking:** Management of L3 routes and bridge interfaces.
*   **DNS:** Integration with the macOS resolver system (`/etc/resolver/`).
*   **Filesystem:** Creating symlinks in `/usr/local/bin` for `docker` and `docker-compose` to point to ArcBox binaries [app/arcbox-cli/src/commands/setup.rs:142-165]().

For details on the RPC interface and installation process, see [arcbox-helper: Privileged Operations](#2.3).

**Sources:** [app/arcbox-cli/src/commands/setup.rs:114-175](), [app/arcbox-daemon/Cargo.toml:19]()

---

## Filesystem Layout

ArcBox organizes its state using the `HostLayout` abstraction, which resolves paths based on the `ArcboxProfile` (Production vs Development) [app/arcbox-daemon/src/startup/mod.rs:38-41]().

### Host Directory Structure
```mermaid
graph TD
    [HostLayout] --> [data_dir]
    [data_dir] --> [run_dir]
    [data_dir] --> [log_dir]
    [data_dir] --> [data_subdir]
    [data_dir] --> [bin_dir]
    
    [run_dir] --> ["lock_file (daemon.lock)"]
    [run_dir] --> ["grpc_socket (arcbox.sock)"]
    [run_dir] --> ["docker_socket (docker.sock)"]
    
    [log_dir] --> ["daemon.log"]
    
    [bin_dir] --> ["abctl (symlink)"]
    [bin_dir] --> ["arcbox-agent (binary)"]
```

| Path Component | Code Reference | Purpose |
| :--- | :--- | :--- |
| `run/` | `layout.run_dir` | Unix sockets and lock files [app/arcbox-daemon/src/startup/mod.rs:52]() |
| `log/` | `layout.log_dir` | Host daemon and guest console logs [app/arcbox-daemon/src/main.rs:86]() |
| `data/` | `layout.data_subdir` | Persistent VM disk images (`docker.img`) [app/arcbox-core/src/config.rs:137-140]() |
| `bin/` | `bin_dir()` | Staged binaries for the guest agent [app/arcbox-daemon/src/startup/assets.rs:181-182]() |

**Sources:** [app/arcbox-daemon/src/startup/mod.rs:37-65](), [app/arcbox-core/src/config.rs:135-191](), [app/arcbox-cli/src/commands/setup.rs:77-91]()

---

