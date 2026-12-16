<!-- source: DeepWiki mcp.deepwiki.com · repo DeusData/codebase-memory-mcp · extra page Daemon IPC and Bootstrap · fetched 2026-11-19 -->

# 5.6.1 Daemon IPC and Bootstrap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [scripts/test-windows.ps1](scripts/test-windows.ps1)
- [src/cli/activation_transaction.c](src/cli/activation_transaction.c)
- [src/cli/activation_transaction.h](src/cli/activation_transaction.h)
- [src/daemon/bootstrap.c](src/daemon/bootstrap.c)
- [src/daemon/bootstrap.h](src/daemon/bootstrap.h)
- [src/daemon/host.c](src/daemon/host.c)
- [src/daemon/ipc.c](src/daemon/ipc.c)
- [src/daemon/ipc.h](src/daemon/ipc.h)
- [src/daemon/ipc_internal.h](src/daemon/ipc_internal.h)
- [src/foundation/private_file_lock.c](src/foundation/private_file_lock.c)
- [tests/test_activation_diagnostic_contract.sh](tests/test_activation_diagnostic_contract.sh)
- [tests/test_activation_transaction.c](tests/test_activation_transaction.c)
- [tests/test_daemon_bootstrap.c](tests/test_daemon_bootstrap.c)
- [tests/test_daemon_ipc.c](tests/test_daemon_ipc.c)
- [tests/test_watcher_disabled.sh](tests/test_watcher_disabled.sh)

</details>



This page documents the low-level daemon inter-process communication (IPC) protocol, startup and bootstrap procedures, private file locking mechanisms, frontend request handling, and the lifecycle of the daemon across different platforms in the `codebase-memory-mcp` project. It explains the design and implementation details of `ipc.c`, bootstrap routines, and the platform-specific handling for secure lifetime management and connectivity. 

---

## Purpose and Scope

The coordination daemon in `codebase-memory-mcp` provides a mandatory per-user background service managing indexing jobs, watch subsystems, session management, and optional UI serving. This daemon uses a secure, authenticated IPC transport uniquely scoped to each user account instance. The IPC subsystem ensures safe concurrent access, reliable startup sequencing, and peer-to-peer communication between clients and the daemon.

This page provides a technical, in-depth description of:

- **IPC Endpoint Protocol**: The core local transport mechanisms implementing owner-scoped communication with authentication and session management.
- **Daemon Bootstrap and Host Startup**: How the daemon process role is determined and enforced, with startup synchronization and conflicts.
- **Private File Locks**: Owner-only locking strategies ensuring no rogue processes interfere with the runtime directory or daemon state.
- **Frontend Request Handling**: Mechanisms to handle client requests via named pipes (Windows) or Unix sockets (POSIX), with timeout and retry behavior.
- **Daemon Lifecycle by Platform**: Platform-specific details including Windows named pipes with ACLs and Unix domain sockets with private namespaces.

---

## 1. IPC Endpoint Protocol

### Overview

The daemon IPC subsystem, primarily implemented in `src/daemon/ipc.c` and publicly exposed via `ipc.h`, establishes an authenticated, owner-scoped local transport for IPC with clients. The transport differs based on the platform:

- **POSIX (Linux/macOS)**: Uses *owner-only Unix domain sockets* and *advisory file locks*.
- **Windows**: Uses *generation-random current-user named pipes* combined with private file locks in an owner-only runtime directory.

This design ensures security by binding IPC communication to the local user account and forbidding external access or spoofing.

### Key Concepts and Data Flow

- **Endpoint (`cbm_daemon_ipc_endpoint_t`)**: Represents the daemon's unique local namespace for IPC. Created for an exact 16-lowercase-hexadecimal instance key. On POSIX, the endpoint address and runtime directory are deterministic paths under a secure parent directory. On Windows, runtime directories contain randomized names including a private nonce.
- **Listener (`cbm_daemon_ipc_listener_t`)**: Acts as the server socket or pipe name listening for incoming client connections.
- **Connection (`cbm_daemon_ipc_connection_t`)**: Represents an authenticated, on-the-wire session with a client over the endpoint.
- **Private Lock Directory**: A private directory with strong OS-level ACL restrictions that guards runtime artifacts such as sockets, named pipes, and lock files.

Clients open connections by resolving the endpoint address and authenticating locally via OS owner permissions. The listener publishes a private generation anchor file to enable robust connection retries and conflict detection.

### Owner-Only Validation and Locks

`ipc.c` validates and enforces the *private namespace* requirements:

- Ancestor directories are verified to be owned exclusively by the current user.
- Group and world writable permissions are disallowed.
- Nonce-anchored private runtime directories provide isolation between daemon instances.

On POSIX, `flock()` advisory locks are used on files within the private directory to guarantee exclusive ownership of resources.

On Windows, private file locks are implemented through handle-anchored locking APIs combined with restrictive ACLs to prevent access beyond the current user.

### Failure Diagnosis

IPC-related failures are logged with detailed contextual diagnostics:

- The code tracks the last validation refusal with a named rule and object (`ipc_validation_detail_buffer`).
- Listener publication failures capture the failing stage, errno, and the path.
- These diagnostics appear in the daemon logs under `daemon.ipc.listen_failed` events.

The IPC implementation provides test seams for injecting failures and measuring robustness.

---

## 2. Daemon Bootstrap and Host Startup

### Process Role Determination

The daemon executable is multipurpose: it behaves differently depending on the command-line arguments and environment:

- **Daemon Role**: When launched with the marker argument (e.g., `--cbm-daemon-internal`), the process initializes the daemon coordination host.
- **Worker Role**: When launched as an indexer worker with dedicated indexing arguments.
- **CLI Role**: For stateless commands or local CLI commands from users.

The function responsible for process role classification is `cbm_daemon_process_role(int argc, char *const argv[])` in `src/daemon/bootstrap.c`. It strictly matches expected argument patterns to avoid argument smuggling and ensure proper role enforcement.

### Bootstrap Policy

The bootstrap logic ensures:

- Only one daemon instance owns a given user-level namespace.
- Restarting the daemon enforces version compatibility and safely handles conflicts.
- A *start failure* log is maintained for diagnostics if the daemon cannot start.
- Idle or conflicting daemons are detected and handled gracefully.

The bootstrap procedures perform:

- Endpoint creation with private directories.
- Startup lock acquisition.
- Coordination of lifetime reservation and activation.
- Timeouts and retries for connection attempts.

### Lifecycle and Synchronization

The daemon startup uses file locks and atomic filesystem operations ("atomic rename" or "link" on POSIX, equivalent Windows APIs) to establish exclusive use of runtime IPC namespace artifacts.

The bootstrap logic retries on transient failures and logs error details. It supports cross-process coordination to detect a conflicting running daemon or an incompatible binary.

---

## 3. Private File Locks

### Purpose and Implementation

Private file locks prevent multiple daemon instances or external processes from conflicting over the runtime namespace and IPC communication artifacts.

- Locks are *handle-anchored*: the file descriptor or handle owning the lock keeps it active.
- Locked files lie inside the owner-only runtime directory, ensuring strong access control.
- The system avoids symlink, reparse-point, or foreign-owner scenarios to close security gaps.

The implementation in `foundation/private_file_lock.c` handles these platform specifics robustly.

### Fork and Thread Safety

- On POSIX platforms, locks are carefully managed across forks to avoid inherited descriptors causing inconsistent lock states.
- Mutexes and condition variables protect internal lock state.
- Tests verify that locks are held persistently during critical sections.

---

## 4. Frontend Request Handling and Daemon Lifecycle

### Client Connections

Clients communicate with the daemon over the IPC endpoint using JSON-RPC 2.0 messages framed and parsed by the IPC layer.

- The listener accepts connections and authenticates using OS-level ownership bindings.
- Requests are handled with timeouts and cancellation support.
- The IPC transport is interruptible and supports long-lived idle connections.

### Platform-Specific Details

- On **Windows**:

  - Named pipes are named with generation-random tokens derived from the user SID and random nonces.
  - Private lock files and mutexes ensure exclusive startup.
  - Windows ACLs explicitly allow only current user, SYSTEM, and trusted installers.

- On **POSIX**:

  - Unix domain sockets are placed in deterministic paths secured with strict mode bits.
  - The runtime namespace is validated to prevent access from unauthorized users.
  - `flock()` is used for advisory locking.

---

## 5. Diagrams

### Diagram 1: IPC Endpoint and Runtime Directory Namespace Entities

```mermaid
graph LR
  subgraph IPC Entities
    Endpoint[cbm_daemon_ipc_endpoint_t]
    Listener[cbm_daemon_ipc_listener_t]
    Connection[cbm_daemon_ipc_connection_t]
    Reservation[cbm_daemon_ipc_lifetime_reservation_t]
    PrivateLockDir[cbm_private_lock_directory_t]
  end

  Endpoint -->|owns| Listener
  Listener -->|accepts| Connection
  Endpoint -->|handles| Reservation
  Endpoint -->|owns| PrivateLockDir

  classDef codeEntity fill:#eee,stroke:#333,stroke-width:1px;
  class Endpoint,Listener,Connection,Reservation,PrivateLockDir codeEntity;
```

### Diagram 2: Daemon Bootstrap and Launch Role Classification

```mermaid
graph TD
  Start[Process Start\n(argv, env)]

  Start -->|Has '--cbm-daemon-internal'| DaemonRole[Daemon Process\n(cbm_daemon_process_role)]
  Start -->|Has '--index-worker'| WorkerRole[Index Worker Process]
  Start -->|Has 'cli' and help args| StatelessCmd[Stateless CLI Process]
  Start -->|Has 'cli' (no help)| LocalCLI[Local CLI Process]
  Start -->|Other args| InvalidRole[Invalid Process Role]

  classDef codeEntity fill:#eee,stroke:#333,stroke-width:1px;
  class DaemonRole,WorkerRole,StatelessCmd,LocalCLI,InvalidRole codeEntity;
```

---

## 6. Summary and Usage Notes

- The **IPC subsystem** in `ipc.c` underpins secure local client-to-daemon communication, adapting for platform-specific channel types and owner-only scoping.
- The **bootstrap subsystem** ensures only one instance of the daemon is active per account per machine, mediating concurrent startups and version conflicts.
- **Private file locks** grant exclusive access to runtime directories and prevent collisions during daemon lifecycle operations.
- The **host lifecycle** manages daemon logging, request timeouts, graceful shutdown, and restart logic.
- The entire IPC and bootstrap design prioritizes **security**, **robustness**, and **diagnosability**.

---

## References to Source Files and Line Ranges

- **IPC Core and Endpoint Protocol:** `src/daemon/ipc.c` [1-193]() (full file available, extensive implementation)
- **IPC Header Definitions:** `src/daemon/ipc.h` [1-127]()
- **Daemon Bootstrap and Process Role:** `src/daemon/bootstrap.c` [1-191]()
- **Daemon Host Lifecycle:** `src/daemon/host.c` [1-192]()
- **Private File Lock Implementation:** `src/foundation/private_file_lock.c` [1-202]()
- **IPC Internal Definitions and Test Seams:** `src/daemon/ipc_internal.h` [1-124]()
- **Activation Transaction (Bootstrap subcomponent):** `src/cli/activation_transaction.c` [1-202]()
- **Daemon Bootstrap Tests (contract validation):** `tests/test_daemon_bootstrap.c` [1-175]()

---

# End of 5.6.1 Daemon IPC and Bootstrap

---

