<!-- source: DeepWiki mcp.deepwiki.com · repo nolabs-ai/nono · page 2 Core Sandbox Engine · fetched 2026-11-16 -->

# Core Sandbox Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/src/capability_ext.rs](crates/nono-cli/src/capability_ext.rs)
- [crates/nono-cli/src/output.rs](crates/nono-cli/src/output.rs)
- [crates/nono-cli/src/tool-sandbox/dynamic_providers.rs](crates/nono-cli/src/tool-sandbox/dynamic_providers.rs)
- [crates/nono-cli/src/trust_keystore.rs](crates/nono-cli/src/trust_keystore.rs)
- [crates/nono-cli/src/url_open.rs](crates/nono-cli/src/url_open.rs)
- [crates/nono/src/broker_path.rs](crates/nono/src/broker_path.rs)
- [crates/nono/src/capability.rs](crates/nono/src/capability.rs)
- [crates/nono/src/keystore.rs](crates/nono/src/keystore.rs)
- [crates/nono/src/lib.rs](crates/nono/src/lib.rs)
- [crates/nono/src/sandbox/macos.rs](crates/nono/src/sandbox/macos.rs)

</details>



The `nono` core library (`crates/nono`) is the central engine responsible for defining, validating, and enforcing the sandbox lifecycle. It provides a platform-agnostic capability model that is then translated into OS-specific primitives: Landlock and Seccomp on Linux, and Seatbelt on macOS [crates/nono/src/lib.rs:1-4]().

For detailed child topics, refer to the following guides:
- **[Capability Model](#2.1)** — Deep dive into `CapabilitySet`, `FsCapability`, `UnixSocketCapability`, `AccessMode`, and `CapabilitySource`.
- **[Linux Sandbox Backend (Landlock + Seccomp)](#2.2)** — Covers Landlock ABI versions, seccomp-notify loops, and AF_UNIX mediation.
- **[macOS Sandbox Backend (Seatbelt)](#2.3)** — Covers Seatbelt profile generation and sandbox extensions.
- **[Redaction and Output Hygiene](#2.4)** — Explains `ScrubPolicy`, diagnostic codes, and formatters.
- **[Supervisor IPC and URL Open Brokering](#2.5)** — Covers socket protocols, URL brokering, and PTY proxies.

---

## Capability Model

The sandbox is built around a "default-deny" capability model. Access must be explicitly granted through a `CapabilitySet` [crates/nono/src/lib.rs:18-26](). Capabilities are granular and categorized by resource type:

*   **Filesystem (`FsCapability`)**: Grants access to specific paths with an `AccessMode` (`Read`, `Write`, or `ReadWrite`), tracking its `CapabilitySource` [crates/nono/src/capability.rs:51-93](), [crates/nono/src/capability.rs:121-134]().
*   **Unix Sockets (`UnixSocketCapability`)**: Mediates `AF_UNIX` socket operations, distinguishing between `Connect` and `ConnectBind` modes [crates/nono/src/capability.rs:73-77]().
*   **Network (`NetworkMode`)**: Controls network access modes [crates/nono/src/lib.rs:73-77]().
*   **Resource Limits (`ResourceLimits`)**: Enforces hard caps on memory usage and process counts [crates/nono/src/lib.rs:95-95]().

### Capability Construction Pipeline

The following diagram illustrates how user intent (manifests/CLI) is transformed into the internal `CapabilitySet` structures.

**Intent to Capability Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        UI_FLAGS["--allow /tmp"]
        UI_PROF["Manifest: filesystem.grants"]
        UI_SOCK["--allow-unix-socket /var/run/docker.sock"]
    end

    subgraph "Code Entity Space (crates/nono)"
        direction LR
        CAP_SET["CapabilitySet"]
        FS_CAP["FsCapability"]
        UNIX_CAP["UnixSocketCapability"]
        
        UI_FLAGS -->|"FsCapability::new_dir()"| FS_CAP
        UI_PROF -->|"CapabilitySet::new()"| CAP_SET
        UI_SOCK -->|"UnixSocketCapability::new_file()"| UNIX_CAP
        
        FS_CAP -->|"caps.add_fs()"| CAP_SET
        UNIX_CAP -->|"caps.add_unix_socket()"| CAP_SET
    end

    subgraph "Platform Enforcement"
        CAP_SET -->|"Sandbox::apply_auto()"| BACKEND["Linux/macOS Backend"]
    end
```
**Sources:** [crates/nono/src/capability.rs:157-181](), [crates/nono/src/lib.rs:18-36]()

For a deep dive into deduplication, path validation, and protected paths, see **[Capability Model](#2.1)**.

---

## Sandbox Application Lifecycle

The sandbox lifecycle is designed to be irreversible. Once a process enters the sandbox, it cannot elevate its privileges or escape the restricted environment.

| Phase | Entity | Description |
| :--- | :--- | :--- |
| **Preparation** | `CapabilitySet` | Collects all `FsCapability`, `NetworkMode`, and `UnixSocketCapability` objects [crates/nono/src/capability.rs:121-122](). |
| **Validation** | `validate()` | Performs semantic checks on capability configurations [crates/nono/src/error.rs:1-15](). |
| **Activation** | `Sandbox::apply_auto` | Dispatches to the platform-specific implementation [crates/nono/src/lib.rs:34-36](). |
| **Supervision** | `SupervisorListener` | Handles process monitoring and brokered IPC requests [crates/nono/src/supervisor.rs:1-110](). |

**Sources:** [crates/nono/src/error.rs:1-15](), [crates/nono/src/lib.rs:34-36](), [crates/nono/src/supervisor.rs:1-110]()

---

## Platform Backends

`nono` abstracts the complexities of different OS sandboxing technologies into a unified interface [crates/nono/src/lib.rs:1-4]().

### Linux Sandbox Backend
On Linux, `nono` uses **Landlock LSM** for filesystem isolation and **Seccomp** (via `seccomp-notify`) for mediating network calls and `AF_UNIX` sockets [crates/nono/src/lib.rs:44-44](). For details, see **[Linux Sandbox Backend (Landlock + Seccomp)](#2.2)**.

### macOS Sandbox Backend
On macOS, `nono` leverages **Seatbelt** to generate S-expression rules and supports **Sandbox Extensions** (`extension_issue_file` / `extension_consume`) for runtime capability expansion [crates/nono/src/lib.rs:45-45](), [crates/nono/src/sandbox/macos.rs:34-40](). For details, see **[macOS Sandbox Backend (Seatbelt)](#2.3)**.

**Backend Dispatch Logic**
```mermaid
graph TD
    subgraph "Platform Agnostic"
        S_AUTO["Sandbox::apply_auto"]
    end

    subgraph "Platform Specific (crates/nono/src/sandbox/)"
        direction TB
        
        S_AUTO -->|cfg(target_os = 'linux')| LINUX["linux.rs"]
        S_AUTO -->|cfg(target_os = 'macos')| MACOS["macos.rs"]
        
        LINUX -->|"detect_abi()"| LANDLOCK["Landlock LSM"]
        LINUX -->|"install_seccomp_notify()"| SECCOMP["Seccomp Notify"]
        MACOS -->|"sandbox_init()"| SEATBELT["Seatbelt (XNU)"]
    end

    subgraph "Kernel Primitives"
        LANDLOCK -->|"sys_landlock_create_ruleset"| K_LL["Landlock LSM"]
        SECCOMP -->|"SECCOMP_RET_USER_NOTIF"| K_SC["User Notification"]
        SEATBELT -->|"sandbox_extension_consume"| K_EXT["Kernel Extensions"]
    end
```
**Sources:** [crates/nono/src/sandbox/macos.rs:24-43](), [crates/nono/src/lib.rs:97-100]()

---

## Redaction and Output Hygiene

A core responsibility of the engine is ensuring that sensitive data does not leak into logs or audit trails.

*   **Redaction**: The `ScrubPolicy` system identifies and replaces sensitive values in environment variables and headers [crates/nono/src/scrub.rs:1-105]().
*   **Audit Logging**: The `audit` module tracks all capability grants and violations [crates/nono/src/audit.rs:1-20]().
*   **Diagnostics**: Diagnostic codes and remediation details are structured via the `diagnostic` module [crates/nono/src/diagnostic.rs:1-83]().

For details, see **[Redaction and Output Hygiene](#2.4)**.

**Sources:** [crates/nono/src/audit.rs:1-20](), [crates/nono/src/diagnostic.rs:1-83](), [crates/nono/src/scrub.rs:1-105]()

---

## Supervisor IPC and URL Open Brokering

When sandboxed child processes need to perform privileged actions (such as opening authorized URLs or acquiring temporary secrets), they communicate with the host-side supervisor through secure IPC mechanisms [crates/nono/src/supervisor.rs:1-110]().

For details, see **[Supervisor IPC and URL Open Brokering](#2.5)**.

**Sources:** [crates/nono/src/supervisor.rs:1-110]()

---

