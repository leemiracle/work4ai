<!-- source: DeepWiki mcp.deepwiki.com · repo omnigent-ai/omnigent · extra page Hosts, Host Daemon & Managed Sandboxes · fetched 2026-11-19 -->

# Hosts, Host Daemon & Managed Sandboxes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/kubernetes/overlays/sandbox-runners/README.md](deploy/kubernetes/overlays/sandbox-runners/README.md)
- [deploy/kubernetes/overlays/sandbox-runners/role.yaml](deploy/kubernetes/overlays/sandbox-runners/role.yaml)
- [deploy/kubernetes/overlays/sandbox-runners/sandbox-config.yaml](deploy/kubernetes/overlays/sandbox-runners/sandbox-config.yaml)
- [docs/extending/sandbox_providers.md](docs/extending/sandbox_providers.md)
- [feature-map/remote-agent-launch.md](feature-map/remote-agent-launch.md)
- [omnigent/cli_auth.py](omnigent/cli_auth.py)
- [omnigent/cli_sandbox.py](omnigent/cli_sandbox.py)
- [omnigent/db/migrations/versions/za2b3c4d5e6f_add_task_summary_to_conversation_metadata.py](omnigent/db/migrations/versions/za2b3c4d5e6f_add_task_summary_to_conversation_metadata.py)
- [omnigent/host/connect.py](omnigent/host/connect.py)
- [omnigent/host/daemon_launch.py](omnigent/host/daemon_launch.py)
- [omnigent/host/frames.py](omnigent/host/frames.py)
- [omnigent/host/harness_startup.py](omnigent/host/harness_startup.py)
- [omnigent/host/launch_audit.py](omnigent/host/launch_audit.py)
- [omnigent/host/local_server.py](omnigent/host/local_server.py)
- [omnigent/models/model_catalog_store.py](omnigent/models/model_catalog_store.py)
- [omnigent/onboarding/sandboxes/__init__.py](omnigent/onboarding/sandboxes/__init__.py)
- [omnigent/onboarding/sandboxes/base.py](omnigent/onboarding/sandboxes/base.py)
- [omnigent/onboarding/sandboxes/kubernetes.py](omnigent/onboarding/sandboxes/kubernetes.py)
- [omnigent/onboarding/sandboxes/openshell.py](omnigent/onboarding/sandboxes/openshell.py)
- [omnigent/onboarding/sandboxes/registry.py](omnigent/onboarding/sandboxes/registry.py)
- [omnigent/remote_launch.py](omnigent/remote_launch.py)
- [omnigent/server/host_registry.py](omnigent/server/host_registry.py)
- [omnigent/server/managed_hosts.py](omnigent/server/managed_hosts.py)
- [omnigent/server/performance_metrics.py](omnigent/server/performance_metrics.py)
- [omnigent/server/routes/harness_startup.py](omnigent/server/routes/harness_startup.py)
- [omnigent/server/routes/host_tunnel.py](omnigent/server/routes/host_tunnel.py)
- [omnigent/server/routes/hosts.py](omnigent/server/routes/hosts.py)
- [omnigent/session_host.py](omnigent/session_host.py)
- [tests/cli/test_cli_auth.py](tests/cli/test_cli_auth.py)
- [tests/cli/test_host_daemon_env.py](tests/cli/test_host_daemon_env.py)
- [tests/cli/test_session_host.py](tests/cli/test_session_host.py)
- [tests/db/test_migration_task_summary_preexisting.py](tests/db/test_migration_task_summary_preexisting.py)
- [tests/e2e/omnigent/test_host_daemon_gcloud_adc_env_e2e.py](tests/e2e/omnigent/test_host_daemon_gcloud_adc_env_e2e.py)
- [tests/e2e/omnigent/test_host_daemon_lifecycle_lock_e2e.py](tests/e2e/omnigent/test_host_daemon_lifecycle_lock_e2e.py)
- [tests/e2e/omnigent/test_host_daemon_telemetry_env_e2e.py](tests/e2e/omnigent/test_host_daemon_telemetry_env_e2e.py)
- [tests/e2e/omnigent/test_host_idle_timeout_env_e2e.py](tests/e2e/omnigent/test_host_idle_timeout_env_e2e.py)
- [tests/e2e/test_claude_native_broken_pyexpat_e2e.py](tests/e2e/test_claude_native_broken_pyexpat_e2e.py)
- [tests/e2e/test_local_server_installed_runtime_e2e.py](tests/e2e/test_local_server_installed_runtime_e2e.py)
- [tests/e2e/test_local_server_lifecycle_e2e.py](tests/e2e/test_local_server_lifecycle_e2e.py)
- [tests/e2e/test_openshell_sandbox_create_upload_e2e.py](tests/e2e/test_openshell_sandbox_create_upload_e2e.py)
- [tests/e2e/test_remote_url_chat_fresh_session_2437.py](tests/e2e/test_remote_url_chat_fresh_session_2437.py)
- [tests/harnesses/claude_native/test_claude_native_daemon.py](tests/harnesses/claude_native/test_claude_native_daemon.py)
- [tests/host/test_connect.py](tests/host/test_connect.py)
- [tests/host/test_daemon_launch.py](tests/host/test_daemon_launch.py)
- [tests/host/test_frames.py](tests/host/test_frames.py)
- [tests/host/test_harness_startup.py](tests/host/test_harness_startup.py)
- [tests/host/test_local_server.py](tests/host/test_local_server.py)
- [tests/onboarding/sandboxes/test_base.py](tests/onboarding/sandboxes/test_base.py)
- [tests/onboarding/sandboxes/test_kubernetes.py](tests/onboarding/sandboxes/test_kubernetes.py)
- [tests/onboarding/sandboxes/test_openshell.py](tests/onboarding/sandboxes/test_openshell.py)
- [tests/onboarding/sandboxes/test_registry.py](tests/onboarding/sandboxes/test_registry.py)
- [tests/onboarding/test_harness_probe_terminal.py](tests/onboarding/test_harness_probe_terminal.py)
- [tests/repl/test_repl_remote_agent_lookup.py](tests/repl/test_repl_remote_agent_lookup.py)
- [tests/server/helpers.py](tests/server/helpers.py)
- [tests/server/integration/test_host_session_binding.py](tests/server/integration/test_host_session_binding.py)
- [tests/server/integration/test_host_tunnel_route.py](tests/server/integration/test_host_tunnel_route.py)
- [tests/server/integration/test_session_host_launch.py](tests/server/integration/test_session_host_launch.py)
- [tests/server/test_audit_logging_middleware.py](tests/server/test_audit_logging_middleware.py)
- [tests/server/test_host_registry.py](tests/server/test_host_registry.py)
- [tests/server/test_managed_hosts.py](tests/server/test_managed_hosts.py)
- [tests/server/test_performance_metrics.py](tests/server/test_performance_metrics.py)
- [tests/test_host_daemon_telemetry_helpers.py](tests/test_host_daemon_telemetry_helpers.py)

</details>



## Purpose & Scope
This page details the architecture and implementation of Omnigent's host abstraction layer. Hosts represent execution environments—either physical developer machines, remote servers, or server-provisioned cloud sandboxes—where the `omnigent host` daemon runs to spawn and supervise agent runner subprocesses. We examine the host daemon lifecycle, the WebSocket host tunnel protocol and frame definitions, the in-memory host registry, server-side REST routes, local server loopback mode, and server-provisioned managed sandboxes across multiple backend providers.

Sources: [omnigent/host/connect.py:1-35](), [omnigent/server/managed_hosts.py:1-30]()

---

## 1. Host Daemon Lifecycle & Connection Flow

The host daemon is initiated via the CLI command `omnigent host`, managed by the `HostProcess` class in `omnigent/host/connect.py`. Upon startup, the daemon loads or provisions its cryptographic identity (`HostIdentity`), evaluates harness availability, prewarms the runner execution zygote for low-latency process spawning, and opens an outbound WebSocket connection to the Omnigent server.

### Host Process Startup and Connection Flow
```mermaid
sequenceDiagram
    participant HostProcess as "HostProcess (omnigent/host/connect.py)"
    participant HostIdentity as "load_or_create_host_identity (omnigent/host/identity.py)"
    participant ZygoteManager as "ZygoteManager (omnigent/host/runner_zygote.py)"
    participant HostTunnelRoute as "HostTunnelRoute (omnigent/server/routes/host_tunnel.py)"

    HostProcess->>HostIdentity: "load_or_create_host_identity()"
    HostIdentity-->>HostProcess: "identity (id, name, token)"
    HostProcess->>ZygoteManager: "prewarm()"
    ZygoteManager-->>HostProcess: "zygote ready"
    HostProcess->>HostTunnelRoute: "connect(/v1/hosts/{id}/tunnel)"
    HostTunnelRoute-->>HostProcess: "WebSocket Handshake Accepted"
    HostProcess->>HostTunnelRoute: "send(HostHelloFrame)"
    Note over HostProcess,HostTunnelRoute: "Tunnel active, listening for control frames"
```
Sources: [omnigent/host/connect.py:1-50](), [omnigent/host/identity.py:1-40](), [omnigent/host/runner_zygote.py:1-30]()

The connection lifecycle incorporates keepalive pings (`PingFrame` / `PongFrame`), periodic quick-probes for installed harness readiness, and graceful exit handlers that terminate active runner subprocesses (`_RunnerHandle`) before closing the WebSocket connection.

Sources: [omnigent/host/connect.py:170-205](), [omnigent/runner/transports/ws_tunnel/frames.py:140-160]()

### Host Daemon Management via CLI
The `omnigent` CLI provides commands to manage the host daemon. The `omnigent host` command starts the daemon, which then connects to the configured Omnigent server. The daemon's lifecycle is managed by `omnigent.cli._ensure_host_daemon` [omnigent/cli_auth.py:102-107](), which handles spawning, reusing, and stopping daemon processes. Daemon records are stored in a registry directory, managed by `omnigent.host.daemon_lifecycle` [omnigent/host/daemon_lifecycle.py:1-30]().

### CLI Interaction with Host Daemon Lifecycle
```mermaid
graph TD
    User[("User CLI: omnigent run / omnigent host")] --> CliEntrypoint["omnigent.cli.cli()"]
    CliEntrypoint --> EnsureHostDaemon["_ensure_host_daemon()"]
    EnsureHostDaemon -- "Check existing daemon" --> DaemonRegistry["daemon_registry_dir (filesystem)"]
    DaemonRegistry -- "DaemonRecord" --> EnsureHostDaemon
    EnsureHostDaemon -- "No daemon or invalid" --> SpawnDaemon["subprocess.Popen(omnigent host)"]
    SpawnDaemon --> HostDaemonProcess["Host Daemon Process"]
    EnsureHostDaemon -- "Daemon running" --> HostDaemonProcess
    HostDaemonProcess -- "Connects to" --> OmnigentServer["Omnigent Server"]
```
Sources: [omnigent/cli_auth.py:71-96](), [omnigent/host/daemon_lifecycle.py:71-96](), [tests/cli/test_host_daemon_env.py:1-10]()

---

## 2. Host Tunnel WebSocket Protocol & Frames

Communication between the Omnigent server and the host daemon occurs over a dedicated WebSocket tunnel at `/v1/hosts/{host_id}/tunnel`. Unlike runner tunnels which stream conversation sessions and direct tool execution, host tunnels carry purely control-plane messages encapsulated as structured JSON frames.

### Protocol Specification and Versioning
The server enforces strict major version-skew checking using `SUPPORTED_FRAME_PROTOCOL_MAJOR` [omnigent/server/routes/host_tunnel.py:97](). When a host connects, it transmits a `HostHelloFrame` [omnigent/host/frames.py:153]() containing its software version, protocol major version, host name, active live runner IDs, and an inventory of configured harnesses and gateway inference capabilities.

### Host Tunnel Frames
| Frame Kind | Direction | Purpose |
| :--- | :--- | :--- |
| `host.hello` | Host → Server | Initial handshake advertising version, runners, and harness readiness. |
| `host.connection_error` | Host → Server | Reports connection-level errors from the host. |
| `host.harness_readiness` | Host → Server | Dynamic update when harness installations or authentications change. |
| `host.launch_runner` | Server → Host | Command to spawn a new runner subprocess for a session. |
| `host.launch_runner_result` | Host → Server | Response reporting runner process startup status or refusal codes. |
| `host.stop_runner` | Server → Host | Command to terminate an active runner subprocess. |
| `host.stop_runner_result` | Host → Server | Response reporting runner termination status. |
| `host.runner_exited` | Host → Server | Unsolicited notification that a spawned runner died unexpectedly. |
| `host.runner_status` | Server → Host | Request for status of a specific runner. |
| `host.runner_status_result` | Host → Server | Response with runner status. |
| `host.stat` | Server → Host | Request for file system stat information. |
| `host.stat_result` | Host → Server | Response with file system stat information. |
| `host.list_dir` | Server → Host | Request to list directory contents. |
| `host.list_dir_result` | Host → Server | Response with directory contents. |
| `host.create_worktree` | Server → Host | Request to create a Git worktree. |
| `host.create_worktree_result` | Host → Server | Response for Git worktree creation. |
| `host.remove_worktree` | Server → Host | Request to remove a Git worktree. |
| `host.remove_worktree_result` | Host → Server | Response for Git worktree removal. |
| `host.list_worktrees` | Server → Host | Request to list Git worktrees. |
| `host.list_worktrees_result` | Host → Server | Response with list of Git worktrees. |
| `host.create_dir` | Server → Host | Request to create a directory. |
| `host.create_dir_result` | Host → Server | Response for directory creation. |
| `host.install_harness` | Server → Host | Request to install a harness. |
| `host.install_harness_result` | Host → Server | Response for harness installation. |
| `host.refresh_harnesses` | Server → Host | Request to refresh harness configurations. |
| `host.refresh_harnesses_result` | Host → Host | Response for harness refresh. |
| `host.detect_credentials` | Server → Host | Request to detect ambient credentials. |
| `host.detect_credentials_result` | Host → Host | Response with detected credentials. |
| `host.store_secret` | Server → Host | Request to store a secret. |
| `host.store_secret_result` | Host → Host | Response for secret storage. |
| `host.harness_startup` | Server → Host | Request to start a harness. |
| `host.harness_startup_result` | Host → Host | Response for harness startup. |
| `host.model_options` | Server → Host | Request for model options. |
| `host.model_options_result` | Host → Host | Response with model options. |
| `host.mcp_servers` | Server → Host | Request for MCP server information. |
| `host.mcp_servers_result` | Host → Host | Response with MCP server information. |
| `host.mcp_tools` | Server → Host | Request for MCP tool information. |
| `host.mcp_tools_result` | Host → Host | Response with MCP tool information. |
| `host.plugins` | Server → Host | Request for plugin information. |
| `host.plugins_result` | Host → Host | Response with plugin information. |
| `host.skills` | Server → Host | Request for skill information. |
| `host.skills_result` | Host → Host | Response with skill information. |
| `host.skill_content` | Server → Host | Request for skill content. |
| `host.skill_content_result` | Host → Host | Response with skill content. |
| `host.import_local` | Server → Host | Request to import a local session. |
| `host.import_local_by_id` | Server → Host | Request to import a local session by ID. |
| `host.import_local_session_chunk` | Host → Server | Chunk of local session data during import. |
| `host.imported_local_session` | Server → Host | Notification that a local session was imported. |
| `host.import_local_done` | Host → Server | Notification that local session import is complete. |

Sources: [omnigent/host/frames.py:150-3638](), [omnigent/server/routes/host_tunnel.py:35-75]()

---

## 3. Host Registry & Database Layer

The server tracks connected hosts via a dual-layer architecture combining an in-memory replica registry (`HostRegistry`) with a persistent database store (`HostStore`).

### Host Registry and Persistent Store Architecture
```mermaid
graph TD
    subgraph CodeEntitySpace ["Code Entity Space"]
    HostTunnelRoute["host_tunnel_ws (omnigent/server/routes/host_tunnel.py)"]
    HostRegistry["HostRegistry (omnigent/server/host_registry.py)"]
    HostStore["HostStore (omnigent/stores/host_store.py)"]
    SqlHost[(SqlHost Table)]
    end

    HostTunnelRoute -->|"Upsert and Register"| HostRegistry
    HostTunnelRoute -->|"Persist Status"| HostStore
    HostStore -->|"SQLAlchemy ORM"| SqlHost
    HostRegistry -.->|"In-Memory Replica Sync"| HostTunnelRoute
```
Sources: [omnigent/server/routes/host_tunnel.py:149-181](), [omnigent/server/host_registry.py:1-67](), [omnigent/stores/host_store.py:1-50]()

### Host Registry Implementation
`HostRegistry` maintains an active mapping of `HostConnection` instances on the local server replica. It handles connection registration, lookup by host ID, and tracks asynchronous runner exit reports via `RunnerExitReports`. When a host disconnects, the registry marks its connected runners as disconnected and triggers cleanup hooks such as `_fail_pending_harness_startup` [omnigent/server/host_registry.py:100-106]() and `_fail_pending_imports` [omnigent/server/host_registry.py:109-125]().

Sources: [omnigent/server/host_registry.py:1-178](), [omnigent/server/routes/host_tunnel.py:77-130]()

---

## 4. REST Host Routes

The server exposes management REST endpoints under `/v1/hosts` implemented in `omnigent/server/routes/hosts.py`. These routes enable clients and operators to:
* List registered hosts and inspect their online/offline presence status.
* Query active runner subprocesses associated with a specific host.
* Trigger remote harness installations (`HostInstallHarnessFrame`) or secret stores (`HostStoreSecretFrame`).
* Initiate managed sandbox provisioning and lifecycle teardown.

Sources: [omnigent/server/routes/hosts.py:1-100](), [omnigent/host/frames.py:112-117]()

---

## 5. Local Server Mode

When running Omnigent in local single-user mode (`omnigent server --local` or via `local_server.py`), the server automatically spins up a local host daemon loopback binding. This bypasses external network handshakes while utilizing the exact same WebSocket tunnel and frame abstractions. It supports single-user privilege elevation and fallback loopback authentication flags (`OMNIGENT_LOCAL_SINGLE_USER`).

The `omnigent.cli.ensure_local_omnigent_server` function [omnigent/cli_auth.py:102]() is responsible for starting and managing the local server process. It checks for an existing healthy local server, starts a new one if needed, and ensures its configuration signature matches the current CLI context.

Sources: [omnigent/host/local_server.py:1-80](), [omnigent/server/routes/host_tunnel.py:119-135](), [omnigent/cli_auth.py:97-108]()

---

## 6. Managed & Server-Provisioned Sandbox Hosts

When a session is created with `host_type="managed"`, Omnigent replaces the external user-operated daemon with a server-provisioned cloud sandbox. The server instantiates a container or microVM, injects a dedicated one-time launch token, and commands the sandbox to run `omnigent host`.

### Sandbox Providers & Launcher Architecture
Managed sandbox providers implement the provider-agnostic `SandboxLauncher` interface in `omnigent/onboarding/sandboxes/base.py`. Supported backends include Modal, Daytona, Kubernetes, E2B, Blaxel, OpenShell, Boxlite, Microsandbox, Islo, and Gensee. The configuration for these providers is parsed from the server's YAML configuration via `omnigent.server.managed_hosts.parse_sandbox_config` [omnigent/server/managed_hosts.py:179]().

### Managed Sandbox Provisioning Flow
```mermaid
sequenceDiagram
    participant APIClient as "API Client"
    participant ManagedHostOrchestrator as "launch_managed_host (omnigent/server/managed_hosts.py)"
    participant SandboxLauncher as "SandboxHostLauncher (omnigent/onboarding/sandboxes/base.py)"
    participant HostStore as "HostStore (omnigent/stores/host_store.py)"
    participant HostTunnelRoute as "host_tunnel_ws (omnigent/server/routes/host_tunnel.py)"

    APIClient->>ManagedHostOrchestrator: "Create Session (host_type=managed)"
    ManagedHostOrchestrator->>HostStore: "register_managed_host()"
    HostStore-->>ManagedHostOrchestrator: "host_id & launch_token"
    ManagedHostOrchestrator->>SandboxLauncher: "provision() & start_host()"
    SandboxLauncher-->>HostTunnelRoute: "Sandbox connects via WebSocket"
    HostTunnelRoute->>HostStore: "Mark Host Active"
    HostTunnelRoute-->>APIClient: "Session Ready"
```
Sources: [omnigent/server/managed_hosts.py:1-55](), [omnigent/onboarding/sandboxes/base.py:1-50](), [omnigent/onboarding/sandboxes/kubernetes.py:1-45]()

### Kubernetes Entrypoint-as-Host Model
The Kubernetes launcher (`omnigent/onboarding/sandboxes/kubernetes.py`) treats the Pod container command directly as `omnigent host`. An init container provisions the workspace (`mkdir` and optional git clone), while a PID-1 supervisor wraps the main host process to ensure graceful termination and child process reaping. Launch tokens and credentials are securely injected via Kubernetes Secrets (`secretKeyRef`) rather than environment command strings.

Sources: [omnigent/onboarding/sandboxes/kubernetes.py:1-50](), [tests/onboarding/sandboxes/test_kubernetes.py:1-97]()

---

