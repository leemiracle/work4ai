<!-- source: DeepWiki mcp.deepwiki.com · repo arcboxlabs/arcbox · page 11 Migration & Data Directories · fetched 2026-11-16 -->

# Migration & Data Directories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/arcbox-helper/src/error.rs](app/arcbox-helper/src/error.rs)
- [app/arcbox-helper/src/main.rs](app/arcbox-helper/src/main.rs)
- [app/arcbox-helper/src/server.rs](app/arcbox-helper/src/server.rs)
- [app/arcbox-helper/src/server/mutations/cli.rs](app/arcbox-helper/src/server/mutations/cli.rs)
- [app/arcbox-helper/src/server/mutations/dns.rs](app/arcbox-helper/src/server/mutations/dns.rs)
- [app/arcbox-helper/src/server/mutations/route.rs](app/arcbox-helper/src/server/mutations/route.rs)
- [app/arcbox-helper/src/server/mutations/socket.rs](app/arcbox-helper/src/server/mutations/socket.rs)
- [app/arcbox-helper/src/validate/mod.rs](app/arcbox-helper/src/validate/mod.rs)
- [app/arcbox-helper/tests/socket_test.rs](app/arcbox-helper/tests/socket_test.rs)
- [bundle/com.arcboxlabs.desktop.helper.plist](bundle/com.arcboxlabs.desktop.helper.plist)
- [common/arcbox-constants/src/lib.rs](common/arcbox-constants/src/lib.rs)
- [common/arcbox-constants/src/paths.rs](common/arcbox-constants/src/paths.rs)
- [docs/data-directories.md](docs/data-directories.md)

</details>



ArcBox provides a robust migration system to facilitate the transition from other Docker Desktop alternatives and a structured filesystem layout to ensure data persistence, security, and easy maintenance. This page provides a high-level overview of how ArcBox handles external data imports and where it stores its internal state on the host and guest systems.

## Migration from Docker Desktop & OrbStack

The migration system is designed to lower the barrier to entry for users moving from existing container solutions. It uses a planning and execution model to safely move images, containers, volumes, and network configurations into the ArcBox environment.

The core logic resides in the `arcbox-migration` crate, which identifies source installations (such as Docker Desktop or OrbStack) and generates a structured `MigrationPlan`.

### Migration Workflow
1.  **Source Detection**: The system identifies existing container runtimes using `DockerDesktopSource` or `OrbStackSource`.
2.  **Planning**: A `MigrationPlanner` analyzes the source and generates a plan containing `ImagePlan`, `ContainerPlan`, `VolumePlan`, and `NetworkPlan`.
3.  **Execution**: The `MigrationExecutor` processes the plan, utilizing a `DockerCliRunner` to perform the actual data transfer and registration within ArcBox.
4.  **Reporting**: Progress is streamed back to the user via `MigrationStage` updates, which can be monitored through the CLI or Desktop UI.

For details, see [Migration from Docker Desktop & OrbStack](#11.1).

### Migration System Architecture

This diagram illustrates the relationship between the migration logic and the underlying gRPC service.

```mermaid
graph TD
    subgraph "abctl"["abctl (CLI)"]
        CLI_M["migrate subcommand"]
    end

    subgraph "arcbox-api"["arcbox-api (MigrationServiceImpl)"]
        MS["MigrationService"]
        MP["MigrationPlanner"]
        ME["MigrationExecutor"]
    end

    subgraph "ExternalSources"["External Sources"]
        DD["DockerDesktopSource"]
        OS["OrbStackSource"]
    end

    CLI_M --> MS
    MS --> MP
    MP -.-> DD
    MP -.-> OS
    MS --> ME
    ME --> DD
    ME --> OS
```
Sources: [docs/data-directories.md:7-9](), [app/arcbox-api/src/lib.rs:33-33]() (Note: Migration implementation details are encapsulated in the `arcbox-migration` crate referenced by the API layer).

---

## Data Directories & Filesystem Layout

ArcBox follows a strict organizational structure for its files, separating user data, runtime state, and privileged system components. The primary root for user-specific data is `~/.arcbox/`, which is resolved based on the current `ArcboxProfile` [common/arcbox-constants/src/paths.rs:112-120]().

### Host Filesystem Layout (`~/.arcbox/`)

| Directory | Purpose | Creator |
| :--- | :--- | :--- |
| `run/` | Volatile runtime state (Unix sockets, PID files) | `arcbox-daemon` [docs/data-directories.md:22-31]() |
| `log/` | Component logs (JSON for host, text for guest) | `arcbox-logging` [docs/data-directories.md:32-45]() |
| `data/` | Persistent VM images, container metadata, and volumes | `arcbox-core` [docs/data-directories.md:49-61]() |
| `boot/` | Cached kernel and EROFS rootfs assets | `arcbox-daemon` [docs/data-directories.md:62-71]() |
| `runtime/` | Guest binaries (dockerd, containerd) exposed via VirtioFS | `arcbox-daemon` [docs/data-directories.md:76-84]() |
| `bin/` | User executables and symlinks (abctl, arcbox-agent) | `abctl setup` [docs/data-directories.md:85-94]() |

### Privileged and System Paths
Beyond the home directory, ArcBox manages several paths that require root privileges, handled by the `arcbox-helper` [common/arcbox-constants/src/paths.rs:40-49]():
*   **Helper Binary**: `/usr/local/libexec/arcbox-helper` [common/arcbox-constants/src/paths.rs:42-42]()
*   **LaunchDaemon**: `/Library/LaunchDaemons/com.arcboxlabs.desktop.helper.plist` [common/arcbox-constants/src/paths.rs:44-44]()
*   **Docker Socket**: `/var/run/docker.sock` (Symlink to user's `run/docker.sock`) [app/arcbox-helper/src/server/mutations/socket.rs:13-18]()
*   **DNS Resolver**: `/etc/resolver/arcbox.local` [app/arcbox-helper/src/server/mutations/dns.rs:11-16]()

For details, see [Data Directories & Filesystem Layout](#11.2).

### Filesystem Entity Mapping

This diagram bridges the natural language directory names to the constant definitions and resolution logic used in the code.

```mermaid
graph LR
    subgraph "CodeEntities"["Code Entities (arcbox-constants)"]
        AP["ArcboxProfile::default_data_dir()"]
        P_PRIV_H["privileged::HELPER_BINARY"]
        P_PRIV_S["privileged::DOCKER_SOCKET"]
        P_GUEST_D["DOCKER_DATA_MOUNT_POINT"]
    end

    subgraph "FilesystemSpace"["Filesystem Space"]
        DIR_ROOT["~/.arcbox/"]
        FILE_HELP["/usr/local/libexec/arcbox-helper"]
        FILE_SOCK["/var/run/docker.sock"]
        DIR_GUEST["/var/lib/docker (Guest)"]
    end

    AP --> DIR_ROOT
    P_PRIV_H --- FILE_HELP
    P_PRIV_S --- FILE_SOCK
    P_GUEST_D --- DIR_GUEST
```
Sources: [common/arcbox-constants/src/paths.rs:4-4](), [common/arcbox-constants/src/paths.rs:42-48](), [common/arcbox-constants/src/paths.rs:112-120](), [docs/data-directories.md:13-17]()

---

## Component Lifecycle & Cleanup

The filesystem layout is central to the uninstallation and maintenance processes. The `abctl uninstall` command performs a sequenced teardown of these directories, including stopping LaunchAgents and removing privileged symlinks.

### Security and Validation
The `arcbox-helper` performs strict validation on all paths before mutation to prevent symbolic link attacks or unauthorized file access. It uses specialized types like `CliTarget` and `SocketTarget` to ensure that targets are "ArcBox-owned" [app/arcbox-helper/src/validate/mod.rs:7-16](). For instance, it will refuse to replace a symlink at `/usr/local/bin/docker` if it does not point to a valid ArcBox app bundle [app/arcbox-helper/src/server/mutations/cli.rs:71-76]().

### Guest Persistence
Inside the Linux guest VM, persistent data is stored on dedicated Btrfs subvolumes on the secondary disk (`/dev/vdb`), which are mounted at standard locations like `/var/lib/docker` and `/var/lib/containerd` [common/arcbox-constants/src/paths.rs:1-18]().

Sources: [app/arcbox-helper/src/server/mutations/cli.rs:24-27](), [app/arcbox-helper/src/server/mutations/socket.rs:20-23](), [docs/data-directories.md:1-10](), [common/arcbox-constants/src/paths.rs:1-18]()

---

