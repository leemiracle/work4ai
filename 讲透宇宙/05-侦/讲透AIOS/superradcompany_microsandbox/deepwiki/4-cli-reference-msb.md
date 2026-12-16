<!-- source: DeepWiki mcp.deepwiki.com · repo superradcompany/microsandbox · page 4 CLI Reference (msb) · fetched 2026-11-16 -->

# CLI Reference (msb)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/bin/main.rs](crates/cli/bin/main.rs)
- [crates/cli/lib/commands/common.rs](crates/cli/lib/commands/common.rs)
- [crates/cli/lib/commands/self_cmd.rs](crates/cli/lib/commands/self_cmd.rs)
- [crates/db/lib/entity/maintenance_lease.rs](crates/db/lib/entity/maintenance_lease.rs)
- [crates/migration/lib/lib.rs](crates/migration/lib/lib.rs)
- [crates/migration/lib/schema_metadata.rs](crates/migration/lib/schema_metadata.rs)
- [crates/runtime/lib/maintenance.rs](crates/runtime/lib/maintenance.rs)
- [docs/cli/overview.mdx](docs/cli/overview.mdx)
- [docs/cli/sandbox-commands.mdx](docs/cli/sandbox-commands.mdx)
- [docs/sandboxes/overview.mdx](docs/sandboxes/overview.mdx)
- [docs/troubleshooting/linux.mdx](docs/troubleshooting/linux.mdx)
- [docs/troubleshooting/macos.mdx](docs/troubleshooting/macos.mdx)
- [docs/troubleshooting/windows.mdx](docs/troubleshooting/windows.mdx)
- [scripts/install.sh](scripts/install.sh)
- [sdk/node-ts/scripts/prepare-platform-package.mjs](sdk/node-ts/scripts/prepare-platform-package.mjs)
- [sdk/rust/lib/setup/download.rs](sdk/rust/lib/setup/download.rs)

</details>



The `msb` command-line interface is the primary entry point for managing the microsandbox ecosystem. It provides a unified toolset for sandbox lifecycle management, OCI image handling, volume orchestration, and SSH connectivity. Unlike traditional container runtimes, `msb` operates without a persistent background daemon, instead utilizing an embedded runtime model where the CLI process directly manages the MicroVM lifecycle or connects to an existing agent relay.

## Installation & Requirements

The CLI can be installed via a shell script that detects the host platform and architecture.

```bash
curl -fsSL https://install.microsandbox.dev | sh
```

Microsandbox requires hardware virtualization support:
*   **Linux**: KVM must be enabled and accessible. Requires glibc 2.39+ [scripts/install.sh:16-18]().
*   **macOS**: Requires Apple Silicon (M-series chips) for HVF support [scripts/install.sh:236-239]().
*   **Windows**: Requires Windows Hypervisor Platform (WHP) enabled (separate from WSL2's Virtual Machine Platform) [docs/troubleshooting/windows.mdx:25-33]().

The installer writes the runtime to `~/.microsandbox/` and creates command links in `~/.local/bin/` [scripts/install.sh:10-14]().

**Sources:**
- [docs/cli/overview.mdx:10-28]() (Installation and requirements)
- [docs/troubleshooting/windows.mdx:7-23]() (Windows virtualization requirements and `msb doctor`)
- [scripts/install.sh:220-242]() (Platform detection logic)

## Global Options

The following flags are available globally across all `msb` subcommands to control logging verbosity and command discovery.

| Flag | Description |
| :--- | :--- |
| `--tree` | Display the complete command tree with descriptions for all subcommands and flags [crates/cli/bin/main.rs:62-64](). |
| `--error` | Show only error logs. |
| `--warn` | Show warnings and errors. |
| `--info` | Show info, warnings, and errors (default). |
| `--debug` | Show debug output for troubleshooting. |
| `--trace` | Show all output including low-level trace data. |

The CLI uses auto-TTY detection to determine if ANSI color codes and interactive features should be enabled [crates/cli/bin/main.rs:3-6]().

**Sources:**
- [docs/cli/overview.mdx:95-105]() (Global flags list)
- [crates/cli/bin/main.rs:54-71]() (`Cli` struct definition)

## Command Taxonomy

The `msb` CLI organizes functionality into specialized groups. The entry point routes commands to their respective handlers defined in the `Commands` enum [crates/cli/bin/main.rs:74-195]().

### 1. Sandbox Lifecycle
These commands manage the creation, execution, and termination of MicroVMs.
*   **`msb run`**: Creates and runs a command. Without `--name`, the sandbox is ephemeral and removed on exit [docs/cli/sandbox-commands.mdx:8-10]().
*   **`msb create`**: Prepares and boots a sandbox without running a command [docs/cli/sandbox-commands.mdx:130-132]().
*   **`msb start` / `msb stop`**: Resumes or gracefully shuts down sandboxes. `msb stop` defaults to a 10s grace period [docs/cli/sandbox-commands.mdx:141-160]().
*   **`msb exec`**: Runs additional processes inside a running sandbox [crates/cli/bin/main.rs:129-129]().
*   **`msb metrics`**: Shows live resource usage for a running sandbox [crates/cli/bin/main.rs:121-121]().
*   **`msb ps`**: Lists running sandboxes (alias for `msb status`) [crates/cli/bin/main.rs:118-119]().
*   **`msb logs`**: Displays captured stdout/stderr from current or previous sessions [crates/cli/bin/main.rs:135-135]().

For details, see [Sandbox Commands (run, create, exec, start, stop, ls, ps, metrics, inspect, logs, snapshot, rm)](#4.1).

### 2. Image & Volume Management
Handles the local OCI image cache and persistent storage.
*   **`msb pull`**: Downloads images from a registry to the local cache [crates/cli/bin/main.rs:141-142]().
*   **`msb image`**: Subcommands for `ls`, `inspect`, and `rm` on cached images [crates/cli/bin/main.rs:138-139]().
*   **`msb volume`**: Manages named volumes (`create`, `ls`, `rm`) [crates/cli/bin/main.rs:168-170]().
*   **`msb snapshot`**: Manages disk snapshots and state capture [crates/cli/bin/main.rs:172-174]().

For details, see [Image & Volume Commands](#4.2).

### 3. SSH Commands
Microsandbox includes a native SSH subsystem that allows connecting to sandboxes without an SSH daemon inside the guest.
*   **`msb ssh <sandbox>`**: Connects to a sandbox shell [crates/cli/bin/main.rs:153-156]().
*   **`msb ssh authorize`**: Adds public keys to the host-side authorized keys store.
*   **`msb ssh serve`**: Starts a TCP listener for external SSH/SFTP clients.

For details, see [SSH Commands](#4.3).

### 4. System & Self-Management
*   **`msb doctor`**: Checks host virtualization prerequisites (KVM/WHP) [crates/cli/bin/main.rs:182-183]().
*   **`msb self update`**: Updates the `msb` binary and `libkrunfw` to the latest release [crates/cli/lib/commands/self_cmd.rs:72-74]().
*   **`msb self downgrade`**: Reverts to an older release and rolls back local state [crates/cli/lib/commands/self_cmd.rs:76-77]().
*   **`msb self uninstall`**: Removes the installation, including images and database [crates/cli/lib/commands/self_cmd.rs:79-80]().

**Sources:**
- [crates/cli/bin/main.rs:20-47]() (Command group taxonomy)
- [crates/cli/lib/commands/self_cmd.rs:66-81]() (Self subcommands)

## System Component Mapping

The following diagrams bridge the CLI command space to the underlying code entities and internal management modules.

### CLI Command to Code Entity Mapping
This diagram maps user-facing commands to the internal Rust modules and functions that implement them.

```mermaid
graph TD
    subgraph "CLI Layer (crates/cli)"
        MSB_BIN["msb (bin/main.rs)"]
        CMD_RUN["commands::run::RunArgs"]
        CMD_EXEC["commands::exec::ExecArgs"]
        CMD_COMMON["commands::common::resolve_local_backend()"]
    end

    subgraph "Core Logic (microsandbox)"
        SB_BUILDER["microsandbox::sandbox::SandboxBuilder"]
        SB_HANDLE["microsandbox::sandbox::SandboxHandle"]
        LOCAL_BACKEND["microsandbox::backend::LocalBackend"]
    end

    subgraph "Runtime Layer (crates/runtime)"
        MAINTENANCE["maintenance::run_startup_maintenance()"]
    end

    MSB_BIN -->|resolves backend| CMD_COMMON
    CMD_COMMON -->|accesses| LOCAL_BACKEND
    MSB_BIN -->|dispatches| CMD_RUN
    MSB_BIN -->|dispatches| CMD_EXEC
    
    CMD_RUN -->|uses| SB_BUILDER
    SB_BUILDER -->|triggers| MAINTENANCE
    
    CMD_EXEC -->|resolves handle| SB_HANDLE
    SB_HANDLE -->|connects via| AGENT_RELAY["Agent Relay (Serial/Unix Socket)"]
```
**Sources:**
- [crates/cli/lib/commands/common.rs:28-36]() (Backend resolution logic)
- [crates/cli/bin/main.rs:89-93]() (Run and Create command dispatch)
- [crates/runtime/lib/maintenance.rs:159-170]() (Startup maintenance sweep)

### Self-Management & Migration Flow
The `msb self` commands interact with the database migrator and versioned metadata to handle updates and downgrades safely.

```mermaid
graph TD
    subgraph "Self Commands"
        UPDATE["msb self update"]
        DOWNGRADE["msb self downgrade"]
    end

    subgraph "Migration Logic (crates/migration)"
        MIGRATOR["Migrator::migrations()"]
        METADATA["schema_metadata::MIGRATION_METADATA"]
    end

    subgraph "Persistence"
        SQLITE["SQLite (microsandbox.db)"]
    end

    UPDATE -->|checks latest| GITHUB["GitHub Releases"]
    DOWNGRADE -->|inspects| METADATA
    DOWNGRADE -->|plans| ROLLBACK["RollbackPlan"]
    ROLLBACK -->|executes| MIGRATOR
    MIGRATOR -->|modifies| SQLITE
```
**Sources:**
- [crates/cli/lib/commands/self_cmd.rs:91-112]() (Downgrade arguments and plan)
- [crates/migration/lib/lib.rs:35-66]() (Migrator definition and list)
- [crates/migration/lib/schema_metadata.rs:54-181]() (Migration metadata for downgrades)

## Maintenance & Cleanup
Microsandbox uses an embedded runtime model, meaning the CLI process is responsible for its own cleanup.
*   **Startup Maintenance**: On startup, `msb` performs a bounded sweep to clean up leftovers from previous crashed runs [crates/runtime/lib/maintenance.rs:3-7]().
*   **Lease Coordination**: Maintenance uses a `maintenance_lease` table in the SQLite DB to ensure only one process performs a sweep at a time [crates/runtime/lib/maintenance.rs:9-15]().
*   **Ephemeral Cleanup**: Unnamed sandboxes are marked ephemeral; the runtime removes their persisted state automatically on exit [crates/cli/lib/commands/common.rs:51-54]().

**Sources:**
- [crates/runtime/lib/maintenance.rs:35-64]() (Maintenance limits and logic)
- [crates/runtime/lib/maintenance.rs:127-134]() (`InstallExclusiveLease` definition)
- [crates/migration/lib/schema_metadata.rs:18-19]() (Maintenance lease migration ID)

---

