<!-- source: DeepWiki mcp.deepwiki.com · repo opensandbox-group/OpenSandbox · page 4 Sandbox Data Plane Components · fetched 2026-11-16 -->

# Sandbox Data Plane Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/execd-test.yml](.github/workflows/execd-test.yml)
- [components/egress/Dockerfile](components/egress/Dockerfile)
- [components/egress/build.sh](components/egress/build.sh)
- [components/egress/requirements-mitmproxy.txt](components/egress/requirements-mitmproxy.txt)
- [components/egress/scripts/test_dockerfile_build_overrides.py](components/egress/scripts/test_dockerfile_build_overrides.py)
- [components/execd/Dockerfile](components/execd/Dockerfile)
- [components/execd/Makefile](components/execd/Makefile)
- [components/execd/build.sh](components/execd/build.sh)
- [components/execd/pkg/ebpf/prog/audit.bpf.c](components/execd/pkg/ebpf/prog/audit.bpf.c)
- [components/execd/pkg/web/controller/file_owner_other.go](components/execd/pkg/web/controller/file_owner_other.go)
- [components/execd/pkg/web/controller/file_owner_unix.go](components/execd/pkg/web/controller/file_owner_unix.go)
- [components/execd/pkg/web/controller/filesystem.go](components/execd/pkg/web/controller/filesystem.go)
- [components/execd/pkg/web/controller/filesystem_created_at_linux_test.go](components/execd/pkg/web/controller/filesystem_created_at_linux_test.go)
- [components/execd/pkg/web/controller/filesystem_download.go](components/execd/pkg/web/controller/filesystem_download.go)
- [components/execd/pkg/web/controller/filesystem_test.go](components/execd/pkg/web/controller/filesystem_test.go)
- [components/execd/pkg/web/controller/filesystem_upload.go](components/execd/pkg/web/controller/filesystem_upload.go)
- [components/execd/pkg/web/controller/filesystem_upload_atomic_test.go](components/execd/pkg/web/controller/filesystem_upload_atomic_test.go)
- [components/execd/pkg/web/controller/filesystem_windows.go](components/execd/pkg/web/controller/filesystem_windows.go)
- [components/execd/pkg/web/controller/isolated_session_controller_test.go](components/execd/pkg/web/controller/isolated_session_controller_test.go)
- [components/execd/pkg/web/controller/isolated_session_files.go](components/execd/pkg/web/controller/isolated_session_files.go)
- [components/execd/pkg/web/controller/syscall_linux.go](components/execd/pkg/web/controller/syscall_linux.go)
- [components/execd/pkg/web/controller/syscall_others.go](components/execd/pkg/web/controller/syscall_others.go)
- [components/execd/pkg/web/controller/utils.go](components/execd/pkg/web/controller/utils.go)
- [components/execd/pkg/web/controller/utils_test.go](components/execd/pkg/web/controller/utils_test.go)
- [components/execd/pkg/web/controller/utils_windows.go](components/execd/pkg/web/controller/utils_windows.go)
- [components/execd/tests/init_container.sh](components/execd/tests/init_container.sh)
- [components/ingress/Dockerfile](components/ingress/Dockerfile)
- [components/ingress/Makefile](components/ingress/Makefile)
- [components/ingress/build.sh](components/ingress/build.sh)
- [docs/architecture/data-plane/execd.md](docs/architecture/data-plane/execd.md)
- [kubernetes/build.sh](kubernetes/build.sh)
- [kubernetes/docs/BUILD-IMAGES.md](kubernetes/docs/BUILD-IMAGES.md)
- [server/Dockerfile](server/Dockerfile)
- [server/build.sh](server/build.sh)

</details>



The purpose of this page is to provide a high-level overview of the OpenSandbox **data plane** components that execute inside or alongside the sandbox container or pod [.github/workflows/execd-test.yml:1-25](). These components handle execution control, network egress security, ingress proxying, pre-configured runtimes, and node-level log shipping.

As a parent page, this section introduces each subsystem briefly. For comprehensive technical reference, configuration options, and API contracts, follow the links to each child page:

- **[execd — Execution Daemon](#4.1)** — Reference for the `execd` Go daemon: API surface, `bootstrap.sh`, CA injection, signal forwarding, config flags, cross-platform support, OSEP-0018 init mode, and lifecycle hooks [components/execd/Dockerfile:1-50]()
- **[Egress Sidecar](#4.2)** — Reference for the egress Go sidecar: DNS proxy, `nftables` enforcement, policy API, always-rules, Broadcaster, `mitmproxy` transparent mode, enforcement modes, Credential Vault, and fleet profile [components/egress/Dockerfile:1-46]()
- **[Ingress Gateway](#4.3)** — The ingress reverse proxy: routing modes, BatchSandbox/AgentSandbox/fleets providers, secure access token verification, auto-renew-on-access, WebSocket proxying, and health check [server/Dockerfile:1-30]()
- **[Code Interpreter Sandbox Image](#4.4)** — The `opensandbox/code-interpreter` Docker image: multi-language support, Jupyter kernel setup, version switching, clone3-workaround, and startup script [components/execd/Dockerfile:100-142]()
- **[Node Agent (OSEP-0019)](#4.5)** — The `opensandbox-node-agent` DaemonSet: CRI log collection, sandbox identity enrichment, file/OSS sinks, pipeline architecture, checkpoint durability, and Helm deployment [server/Dockerfile:1-30]()

Sources:
- [.github/workflows/execd-test.yml:1-25]()
- [components/execd/Dockerfile:1-50]()
- [components/egress/Dockerfile:1-46]()
- [server/Dockerfile:1-30]()

---

## Data Plane Architecture Overview

The data plane employs a cooperative sidecar and daemon topology running within the sandbox container or pod network namespace [components/execd/Dockerfile:142-154](). This architecture cleanly separates the lifecycle control plane from runtime execution and security enforcement, utilizing shared telemetry and supervision modules [components/execd/Dockerfile:47-55]().

### Data Plane Component Topology and Code Entities

```mermaid
graph TD
    subgraph "SandboxPodNamespace"
        EXECD["execd"___components/execd/main.go]
        EGRESS["egress"___components/egress/main.go]
        SUPERVISOR["opensandbox-supervisor"___components/internal/cmd/supervisor]
        WORKLOAD["WorkloadProcess"]
    end

    subgraph "HostInfrastructure"
        NODE_AGENT["node-agent"]
    end

    INGRESS["ingress"___components/ingress/Dockerfile]
    CLIENT["ClientSDK"]

    CLIENT -->|"POST /v1/sandboxes"| INGRESS
    INGRESS -->|"Proxy / Token Verify"| EXECD
    SUPERVISOR -->|"Process supervision"| EXECD
    EXECD -->|"runCommand"| WORKLOAD
    WORKLOAD -->|"Outbound Traffic"| EGRESS
```

Sources:
- [components/execd/Dockerfile:47-55]()
- [components/egress/Dockerfile:1-46]()
- [components/execd/Dockerfile:142-154]()

---

## Core Components Overview

### 4.1 execd — Execution Daemon

`execd` is the primary runtime daemon operating inside every sandbox container [components/execd/Dockerfile:56-68](). It serves as the main in-sandbox execution API surface for commands, code, terminals, files, and metrics. Built on the Gin HTTP framework, `execd` exposes a comprehensive HTTP/REST and WebSocket API on port `44772`, enforcing shared access tokens (`EXECD_ACCESS_TOKEN`) [components/execd/Dockerfile:56-68]().

Capabilities include command execution, persistent Jupyter-backed code contexts, interactive PTY terminal sessions over WebSocket, full filesystem scripting APIs, and isolated sessions using Bubblewrap namespaces [components/execd/Dockerfile:77-98]().

For details, see [execd — Execution Daemon](#4.1).

Sources:
- [components/execd/Dockerfile:56-98]()
- [components/execd/Makefile:36-45]()

### PTY Terminal Session Model

The `execd` PTY subsystem implemented over WebSocket enforces a single writer with exclusive keyboard control, while any number of read-only viewers can join and replay historical output with live follow.

```mermaid
graph LR
    WRITER["HolderReadWrite"]
    SESSION["PTYSessionShell"]
    VIEWER_A["ViewerAReadOnly"]
    VIEWER_B["ViewerBReadOnly"]

    WRITER -->|"stdin, resize, signals"| SESSION
    SESSION -->|"stdout/stderr"| WRITER
    SESSION -->|"replay + live"| VIEWER_A
    SESSION -->|"replay + live"| VIEWER_B
```

Sources:
- [components/execd/Makefile:36-45]()

### 4.2 Egress Sidecar

The egress sidecar runs adjacent to the workload in the pod/container namespace to enforce outbound network policies [components/egress/Dockerfile:1-46](). It combines a custom DNS proxy with `nftables` firewall enforcement, supports policy APIs and always-rules for baseline network access, operates in transparent proxy mode using `mitmproxy` for TLS interception, and integrates a Credential Vault for secure credentials management.

For details, see [Egress Sidecar](#4.2).

Sources:
- [components/egress/Dockerfile:1-46]()

### 4.3 Ingress Gateway

The ingress gateway is the perimeter proxy that routes all inbound client traffic securely to sandbox instances [server/Dockerfile:1-30](). It verifies access tokens for authentication and supports multiple routing modes including BatchSandbox and AgentSandbox fleet providers.

For details, see [Ingress Gateway](#4.3).

Sources:
- [server/Dockerfile:1-30]()

### 4.4 Code Interpreter Sandbox Image

OpenSandbox provides a prebuilt `opensandbox/code-interpreter` Docker image that bundles `execd` with configured multi-language runtimes, Jupyter kernels, and a startup script to configure and launch multi-language interactive code sessions [components/execd/Dockerfile:111-141]().

For details, see [Code Interpreter Sandbox Image](#4.4).

Sources:
- [components/execd/Dockerfile:111-141]()

### 4.5 Node Agent (OSEP-0019)

The node agent runs as a Kubernetes DaemonSet, complementing sandbox pods by collecting CRI container logs from the node host environment [server/Dockerfile:1-30](). It enriches sandbox logs with OpenSandbox metadata and supports reliable shipping to both file and Object Storage Service (OSS) sinks.

For details, see [Node Agent (OSEP-0019)](#4.5).

Sources:
- [server/Dockerfile:1-30]()

---

## Component-to-Code Mapping

The following diagrams map high-level data plane subsystems directly to their underlying Go packages, initialization entrypoints, and core route handlers in the codebase.

### Data Plane Code Entity Space Mapping

```mermaid
graph LR
    subgraph "GoCodeEntitySpace"
        EXECD_MAIN["main.go"___components/execd/main.go]
        EGRESS_MAIN["main.go"___components/egress/main.go]
        INGRESS_MAIN["Dockerfile"___components/ingress/Dockerfile]
        SUPERVISOR_CMD["supervisor"___components/internal/cmd/supervisor]
    end

    subgraph "SubsystemRoles"
        EXEC["Command Execution & PTY API"]
        NET["DNS & nftables Policy Enforcement"]
        PROXY["Reverse Proxy & Routing"]
        SUP["Process Supervision"]
    end

    EXEC --- EXECD_MAIN
    NET --- EGRESS_MAIN
    PROXY --- INGRESS_MAIN
    SUP --- SUPERVISOR_CMD
```

Sources:
- [components/execd/Dockerfile:47-68]()
- [components/egress/Dockerfile:1-46]()

### Execd Runtime Bootstrap Mapping

```mermaid
graph TD
    subgraph "BootstrapCodeEntities"
        PARSER["InitFlags"___components/execd/Dockerfile]
        EXEC_CLIENT["NewClient"___components/execd/Dockerfile]
        FLAGS_CFG["ServerAccessToken"___components/execd/Dockerfile]
    end

    subgraph "FunctionsAndRoles"
        FLAG_PARSE["Parse CLI Flags & Env Overrides"]
        JUPYTER_EXEC["Jupyter WebSocket Execution Client"]
        CONFIG_VAL["Global Configuration Flags"]
    end

    FLAG_PARSE --- PARSER
    JUPYTER_EXEC --- EXEC_CLIENT
    CONFIG_VAL --- FLAGS_CFG
```

Sources:
- [components/execd/Dockerfile:56-98]()

---

## Further Reading

- [execd — Execution Daemon](#4.1) — [components/execd/Dockerfile:1-50]()
- [Egress Sidecar](#4.2) — [components/egress/Dockerfile:1-46]()
- [Ingress Gateway](#4.3) — [server/Dockerfile:1-30]()
- [Code Interpreter Sandbox Image](#4.4) — [components/execd/Dockerfile:100-142]()
- [Node Agent (OSEP-0019)](#4.5) — [server/Dockerfile:1-30]()

Sources:
- [components/execd/Dockerfile:1-142]()
- [components/egress/Dockerfile:1-46]()
- [server/Dockerfile:1-30]()

---

